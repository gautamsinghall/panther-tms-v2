import pytest
from datetime import date
from decimal import Decimal
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.tenant_db.models import (
    TenantBase,
    CompanyVehicle,
    Driver,
    Account,
    PrimaryGroup,
    GroupInPrimary,
    SubgroupInGroup,
    TripExpense,
)
from app.modules.accounts import master_ledger_service
from app.modules.transport import service as transport_service
from app.modules.transport.schemas import CompanyVehicleCreate, CompanyVehicleUpdate


@pytest.fixture
async def test_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        # 1. Primary Groups
        pg_asset = PrimaryGroup(id=1, name="Assets", code="ASSET", nature="DEBIT")
        pg_liab = PrimaryGroup(id=2, name="Liabilities", code="LIABILITY", nature="CREDIT")
        session.add_all([pg_asset, pg_liab])
        await session.flush()

        # 2. Groups in Primary
        grp_fa = GroupInPrimary(id=1, name="Fixed Assets", code="FA", primary_group_id=pg_asset.id)
        session.add(grp_fa)
        await session.flush()

        # 3. Subgroups in Group
        sg_comp = SubgroupInGroup(id=1, name="Company Owned Fleet Vehicles", code="FA_COMPANY_VEHICLES", group_id=grp_fa.id)
        sg_hcv = SubgroupInGroup(id=2, name="Heavy Commercial Vehicles (HCV)", code="FA_HEAVY_VEHICLES", group_id=grp_fa.id)
        session.add_all([sg_comp, sg_hcv])
        await session.flush()

        # 4. Default Driver
        driver = Driver(id=1, name="Ramesh Kumar", phone="9876543210", license_number="DL0420110012345")
        session.add(driver)
        await session.commit()

        yield session


@pytest.mark.asyncio
async def test_company_vehicle_automatic_ledger_creation(test_session: AsyncSession):
    session = test_session

    # 1. Create a Company Vehicle via transport service
    veh_create = CompanyVehicleCreate(
        vehicle_number="MH12AB1234",
        vehicle_type="HCV Multi-Axle 40ft",
        capacity_mt=Decimal("25.000"),
        chassis_number="MB1234567890CHAS",
        engine_number="ENG987654321",
        default_driver_id=1,
        current_odometer_km=45000,
    )

    vehicle = await transport_service.create_company_vehicle(session, veh_create)
    assert vehicle.id is not None
    assert vehicle.vehicle_number == "MH12AB1234"
    assert vehicle.account_id is not None

    # 2. Verify leaf ledger Account was automatically created and bound
    acc = await session.get(Account, vehicle.account_id)
    assert acc is not None
    assert acc.name == "Vehicle - MH12AB1234"
    assert acc.code == f"VEH_{vehicle.id:04d}"
    assert acc.opening_balance_type == "DR"
    assert acc.company_vehicle_id == vehicle.id

    # 3. Verify Indian Accounting Hierarchy: Primary Group -> Group -> Subgroup
    assert acc.group_id == 1  # Fixed Assets (FA)
    assert acc.subgroup_id in (1, 2)  # FA_COMPANY_VEHICLES or FA_HEAVY_VEHICLES


@pytest.mark.asyncio
async def test_company_vehicle_master_ledger_listing_and_summary(test_session: AsyncSession):
    session = test_session

    # Create two company vehicles
    v1 = await transport_service.create_company_vehicle(
        session,
        CompanyVehicleCreate(
            vehicle_number="DL01XY9999",
            vehicle_type="Heavy Commercial Truck",
            capacity_mt=Decimal("30.000"),
            default_driver_id=1,
        )
    )

    v2 = await transport_service.create_company_vehicle(
        session,
        CompanyVehicleCreate(
            vehicle_number="HR55ZZ1111",
            vehicle_type="Light Commercial Vehicle",
            capacity_mt=Decimal("4.500"),
        )
    )

    # Add a trip expense for v1
    exp = TripExpense(
        expense_number="EXP-2026-0001",
        vehicle_number="DL01XY9999",
        expense_category="DIESEL",
        amount=Decimal("12500.00"),
        payment_mode="PETROCARD",
        status="APPROVED",
    )
    session.add(exp)
    await session.commit()

    # Test list_company_vehicle_ledgers
    ledgers = await master_ledger_service.list_company_vehicle_ledgers(session)
    assert len(ledgers) == 2

    dl_item = next(item for item in ledgers if item.vehicle_number == "DL01XY9999")
    assert dl_item.primary_group_code == "ASSET"
    assert dl_item.group_code == "FA"
    assert dl_item.group_name == "Fixed Assets"
    assert dl_item.total_diesel_expense == Decimal("12500.00")
    assert dl_item.total_operational_expense == Decimal("12500.00")
    assert dl_item.ledger_code == f"VEH_{v1.id:04d}"

    # Test get_company_vehicle_ledger_detail
    detail = await master_ledger_service.get_company_vehicle_ledger_detail(session, v1.id)
    assert detail.category == "COMPANY_VEHICLE"
    assert detail.party.vehicle_number == "DL01XY9999"
    assert detail.party.primary_group_name == "Assets"
    assert detail.party.group_name == "Fixed Assets"
    assert detail.total_transactions >= 1

    # Test get_master_ledger_summary includes company_vehicles
    summary = await master_ledger_service.get_master_ledger_summary(session)
    assert summary.company_vehicles is not None
    assert summary.company_vehicles.total_accounts == 2
    assert summary.company_vehicles.settled_count == 2
    assert summary.vehicle_fastag_ledgers is not None
    assert summary.vehicle_fastag_ledgers.total_accounts == 2


@pytest.mark.asyncio
async def test_vehicle_fastag_ledger_auto_sync_and_manual_creation(test_session: AsyncSession):
    from sqlalchemy import select
    from app.modules.accounts.schemas import VehicleFastagLedgerCreate, VehicleFastagLedgerUpdate
    from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts

    session = test_session
    await seed_indian_accounting_chart_of_accounts(session)

    # 1. Pre-existing CompanyVehicle without a FASTag ledger (simulates already-existing vehicles)
    legacy_veh = CompanyVehicle(
        vehicle_number="GJ01OLD1001",
        vehicle_type="32ft MXL",
        capacity_mt=Decimal("18.000"),
        is_active=True,
    )
    session.add(legacy_veh)
    await session.commit()

    # 2. Creating a new CompanyVehicle automatically creates "Fastag {vehicle_number}"
    new_veh = await transport_service.create_company_vehicle(
        session,
        CompanyVehicleCreate(
            vehicle_number="MH14FT2026",
            vehicle_type="HCV 40ft",
            capacity_mt=Decimal("25.000"),
        ),
    )

    # 3. Listing Vehicle FASTag ledgers auto-provisions existing vehicles and returns both
    ft_ledgers = await master_ledger_service.list_vehicle_fastag_ledgers(session)
    names = {item.name for item in ft_ledgers}
    assert "Fastag GJ01OLD1001" in names
    assert "Fastag MH14FT2026" in names

    mh_ft = next(item for item in ft_ledgers if item.name == "Fastag MH14FT2026")
    assert mh_ft.ledger_type == "VEHICLE_FASTAG_LEDGER"
    assert mh_ft.source_type == "DEFAULT"
    assert mh_ft.primary_group_code == "ASSET"
    assert mh_ft.group_code == "CA"
    assert mh_ft.subgroup_code == "CA_FASTAG_WALLET"

    # 4. Updating CompanyVehicle.vehicle_number keeps Fastag ledger name in sync
    await transport_service.update_company_vehicle(
        session,
        new_veh.id,
        CompanyVehicleUpdate(vehicle_number="MH14FT9999"),
    )
    updated_acc = (
        await session.execute(select(Account).where(Account.fastag_vehicle_id == new_veh.id))
    ).scalar_one()
    assert updated_acc.name == "Fastag MH14FT9999"

    # 5. Creating a manual FASTag ledger with minimum details (misc hierarchy defaulted)
    manual_ft = await master_ledger_service.create_manual_fastag_ledger(
        session,
        VehicleFastagLedgerCreate(
            name="IDFC Parent FASTag Wallet",
            opening_balance=Decimal("25000.00"),
            opening_balance_type="DR",
        ),
    )
    assert manual_ft.name == "IDFC Parent FASTag Wallet"
    assert manual_ft.source_type == "MANUAL"
    assert manual_ft.ledger_type == "VEHICLE_FASTAG_LEDGER"
    assert manual_ft.primary_group_code == "ASSET"
    assert manual_ft.group_code == "CA"
    assert manual_ft.subgroup_code == "CA_FASTAG_WALLET"
    assert manual_ft.opening_balance == Decimal("25000.00")

    # 6. Updating manual FASTag ledger opening balance & detail view
    edited_ft = await master_ledger_service.update_manual_fastag_ledger(
        session,
        manual_ft.id,
        VehicleFastagLedgerUpdate(opening_balance=Decimal("30000.00")),
    )
    assert edited_ft.opening_balance == Decimal("30000.00")

    detail = await master_ledger_service.get_generic_account_ledger_detail(session, mh_ft.id)
    assert detail.category == "VEHICLE_FASTAG"
    assert detail.party.vehicle_number == "MH14FT9999"

