import pytest
from datetime import date
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.errors import AppException
from app.tenant_db.models import (
    TenantBase,
    Branch,
    Location,
    Vendor,
    Driver,
    CompanyVehicle,
    MarketVehicle,
    LR,
    HireChallan,
    PrimaryGroup,
    GroupInPrimary,
    SubgroupInGroup,
    Account,
    SeriesCategory,
    SeriesMaster,
    Voucher,
    LedgerEntry,
)
from app.modules.fleet import service as fleet_service
from app.modules.fleet.schemas import (
    FastagExpenseCreate,
    FastagExpenseLineInput,
    FastagExpenseUpdate,
    TripExpenseCreate,
    TripExpenseLineInput,
)


@pytest.fixture
async def fastag_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        branch = Branch(id=1, code="DEL", name="Delhi HQ", city="Delhi", state="Delhi", is_head_office=True, is_active=True)
        loc_from = Location(id=1, city_name="Delhi", state="Delhi")
        loc_to = Location(id=2, city_name="Mumbai", state="Maharashtra")
        session.add_all([branch, loc_from, loc_to])
        await session.flush()

        cat_acc = SeriesCategory(id=1, name="Accounting Vouchers", code="ACCOUNTS", is_active=True)
        session.add(cat_acc)
        await session.flush()
        session.add_all([
            SeriesMaster(
                id=1, category_id=1, document_type="FASTAG_EXPENSE", series_name="DEL FE",
                prefix="DEL-FE-", suffix="", starting_number=1, current_number=0,
                series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True,
            ),
            SeriesMaster(
                id=2, category_id=1, document_type="TRIP_EXPENSE", series_name="DEL TEXP",
                prefix="DEL-EXP-", suffix="", starting_number=1, current_number=0,
                series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True,
            ),
        ])

        pg_asset = PrimaryGroup(id=1, name="Assets", code="ASSET", nature="DEBIT")
        pg_exp = PrimaryGroup(id=2, name="Expenses", code="EXPENSE", nature="DEBIT")
        pg_liab = PrimaryGroup(id=3, name="Liabilities", code="LIABILITY", nature="CREDIT")
        session.add_all([pg_asset, pg_exp, pg_liab])
        await session.flush()

        grp_bank = GroupInPrimary(id=1, name="Bank Accounts", code="BANK", primary_group_id=1)
        grp_exp = GroupInPrimary(id=2, name="Direct Expenses", code="EXP_DIRECT", primary_group_id=2)
        grp_cl = GroupInPrimary(id=3, name="Current Liabilities", code="CL", primary_group_id=3)
        session.add_all([grp_bank, grp_exp, grp_cl])
        await session.flush()

        acc_dr_truck = Account(id=1, name="Truck Pur DL1GE0874", code="TP_0874", group_id=2, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_cr_fastag = Account(id=2, name="IDFC FASTag DL1GE0874", code="FT_0874", group_id=1, opening_balance=Decimal("50000.00"), opening_balance_type="DR")
        acc_cr_bank = Account(id=3, name="HDFC Bank", code="ACC_HDFC_BANK", group_id=1, opening_balance=Decimal("100000.00"), opening_balance_type="DR")
        acc_toll = Account(id=4, name="Toll Expense", code="ACC_TOLL_EXP", group_id=2, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_fuel = Account(id=5, name="Diesel & Fuel Expense", code="ACC_FUEL_EXP", group_id=2, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_out = Account(id=6, name="Outstanding Expenses", code="ACC_OUTSTANDING_EXP", group_id=3, opening_balance=Decimal("0.00"), opening_balance_type="CR")
        session.add_all([acc_dr_truck, acc_cr_fastag, acc_cr_bank, acc_toll, acc_fuel, acc_out])

        vendor = Vendor(id=1, name="Self Fleet", phone="9999999999", issuing_office_id=1, is_active=True)
        driver = Driver(id=1, name="Ramesh Kumar", phone="9876543210", license_number="DL012020001", is_active=True)
        cv = CompanyVehicle(id=1, vehicle_number="DL1GE0874", vehicle_type="32ft MXL", capacity_mt=Decimal("18.000"), is_active=True)
        mv = MarketVehicle(id=1, vehicle_number="MH12MK9999", vehicle_type="32ft MXL", capacity_mt=Decimal("18.000"), is_active=True)
        session.add_all([vendor, driver, cv, mv])
        await session.flush()

        lr1 = LR(
            id=1, lr_number="LR-2026-0001", lr_date=date(2026, 4, 10),
            origin_location_id=1, destination_location_id=2,
            vehicle_source="COMPANY", vehicle_number="DL1GE0874",
            driver_name="Ramesh Kumar", total_freight_amount=Decimal("80000.00"),
            issuing_office_id=1, status="DISPATCHED",
        )
        lr2 = LR(
            id=2, lr_number="LR-2026-0002", lr_date=date(2026, 4, 11),
            origin_location_id=1, destination_location_id=2,
            vehicle_source="MARKET", vehicle_number="MH12MK9999",
            driver_name="Market Driver", total_freight_amount=Decimal("60000.00"),
            issuing_office_id=1, status="DISPATCHED",
        )
        session.add_all([lr1, lr2])
        await session.flush()

        hc_company = HireChallan(
            id=1, challan_number="HC-2026-0001", challan_date=date(2026, 4, 10),
            lr_id=1, vehicle_number="DL1GE0874", vendor_id=1, driver_id=1, driver_name="Ramesh Kumar",
            from_location="Delhi", to_location="Mumbai", hire_rate=Decimal("0.00"),
            issuing_office_id=1, status="ISSUED",
        )
        hc_market = HireChallan(
            id=2, challan_number="HC-2026-0002", challan_date=date(2026, 4, 11),
            lr_id=2, vehicle_number="MH12MK9999", vendor_id=1, driver_name="Market Driver",
            from_location="Delhi", to_location="Mumbai", hire_rate=Decimal("40000.00"),
            issuing_office_id=1, status="ISSUED",
        )
        session.add_all([hc_company, hc_market])
        await session.commit()

        yield {
            "session": session,
            "hc_company": hc_company,
            "hc_market": hc_market,
            "acc_dr_truck": acc_dr_truck,
            "acc_cr_fastag": acc_cr_fastag,
            "acc_cr_bank": acc_cr_bank,
        }


@pytest.mark.asyncio
async def test_fastag_expense_full_lifecycle(fastag_session):
    session: AsyncSession = fastag_session["session"]
    hc_company = fastag_session["hc_company"]
    acc_dr_truck = fastag_session["acc_dr_truck"]
    acc_cr_fastag = fastag_session["acc_cr_fastag"]
    acc_cr_bank = fastag_session["acc_cr_bank"]

    # 1. Eligible HCs only include company vehicle HC, with suggested DR/CR accounts
    eligible = await fleet_service.list_eligible_hcs_for_fastag(session, office_id=1)
    assert len(eligible) == 1
    assert eligible[0].challan_number == "HC-2026-0001"
    assert eligible[0].suggested_dr_account_id == acc_dr_truck.id
    assert eligible[0].suggested_cr_account_id == acc_cr_fastag.id

    # 2. Unbalanced lines must fail
    with pytest.raises(AppException) as exc:
        await fleet_service.create_fastag_expense(
            session,
            FastagExpenseCreate(
                expense_date=date(2026, 4, 12),
                hire_challan_id=hc_company.id,
                lines=[
                    FastagExpenseLineInput(account_id=acc_dr_truck.id, dr_cr="DR", amount=Decimal("2500.00")),
                    FastagExpenseLineInput(account_id=acc_cr_fastag.id, dr_cr="CR", amount=Decimal("2000.00")),
                ],
            ),
            office_id=1,
        )
    assert exc.value.error_code == "UNBALANCED_FASTAG_EXPENSE"

    # 3. End date before start date must fail
    with pytest.raises(AppException) as exc_date:
        await fleet_service.create_fastag_expense(
            session,
            FastagExpenseCreate(
                expense_date=date(2026, 4, 12),
                hire_challan_id=hc_company.id,
                from_date=date(2026, 4, 10),
                to_date=date(2026, 4, 9),
                lines=[
                    FastagExpenseLineInput(account_id=acc_dr_truck.id, dr_cr="DR", amount=Decimal("2500.00")),
                    FastagExpenseLineInput(account_id=acc_cr_fastag.id, dr_cr="CR", amount=Decimal("2500.00")),
                ],
            ),
            office_id=1,
        )
    assert exc_date.value.error_code == "INVALID_DATE_RANGE"

    # 4. Create valid FASTag Expense with split CR rows
    created = await fleet_service.create_fastag_expense(
        session,
        FastagExpenseCreate(
            expense_date=date(2026, 4, 12),
            hire_challan_id=hc_company.id,
            to_date=date(2026, 4, 14),
            remarks="Delhi-Mumbai Toll",
            lines=[
                FastagExpenseLineInput(account_id=acc_dr_truck.id, ref_no="HC-1", dr_cr="DR", amount=Decimal("3200.00")),
                FastagExpenseLineInput(account_id=acc_cr_fastag.id, ref_no="TAG-1", dr_cr="CR", amount=Decimal("2200.00")),
                FastagExpenseLineInput(account_id=acc_cr_bank.id, ref_no="UTR-99", dr_cr="CR", amount=Decimal("1000.00")),
            ],
        ),
        office_id=1,
        user_id=1,
    )
    assert created.expense_number == "DEL-FE-0001"
    assert created.vehicle_number == "DL1GE0874"
    assert created.from_location == "Delhi"
    assert created.to_location == "Mumbai"
    assert created.from_date == date(2026, 4, 10)
    assert created.to_date == date(2026, 4, 14)
    assert created.amount == Decimal("3200.00")
    assert created.voucher_id is not None

    # Verify balanced ledger entries
    le_rows = (
        await session.execute(
            select(LedgerEntry).where(LedgerEntry.voucher_id == created.voucher_id, LedgerEntry.is_reversal == False)
        )
    ).scalars().all()
    assert len(le_rows) == 3
    assert sum(r.debit_amount for r in le_rows) == Decimal("3200.00")
    assert sum(r.credit_amount for r in le_rows) == Decimal("3200.00")

    # 5. HC is no longer eligible & duplicate creation is blocked
    assert await fleet_service.list_eligible_hcs_for_fastag(session, office_id=1) == []
    with pytest.raises(AppException) as exc_dup:
        await fleet_service.create_fastag_expense(
            session,
            FastagExpenseCreate(
                expense_date=date(2026, 4, 12),
                hire_challan_id=hc_company.id,
                lines=[
                    FastagExpenseLineInput(account_id=acc_dr_truck.id, dr_cr="DR", amount=Decimal("500.00")),
                    FastagExpenseLineInput(account_id=acc_cr_fastag.id, dr_cr="CR", amount=Decimal("500.00")),
                ],
            ),
            office_id=1,
        )
    assert exc_dup.value.error_code == "HC_ALREADY_BOOKED"

    # 6. Trip context picks up recorded FASTag toll amount from FastagExpense
    hc_ctx = await fleet_service.get_trip_context_by_hc(session, hc_company.id)
    assert hc_ctx.recorded_fastag_toll_amount == Decimal("3200.00")

    # 7. Create a TripExpense settlement for same HC -> FASTag list shows linked Trip Exp, Trip Date & Total Expense
    te = await fleet_service.create_trip_expense(
        session,
        TripExpenseCreate(
            hire_challan_id=hc_company.id,
            vehicle_number="DL1GE0874",
            expense_date=date(2026, 4, 15),
            fastag_amount=Decimal("3200.00"),
            is_settlement=True,
            lines=[
                TripExpenseLineInput(expense_category="DIESEL", amount_release=Decimal("12000.00")),
            ],
        ),
        office_id=1,
    )
    fe_list = await fleet_service.list_fastag_expenses(session)
    assert len(fe_list) == 1
    assert fe_list[0].trip_expense_number == te.expense_number
    assert fe_list[0].trip_expense_date == date(2026, 4, 15)
    assert fe_list[0].trip_expense_total == Decimal("15200.00")

    # Truck P&L must not double-count fastag_amount
    pnl = await fleet_service.get_truck_pnl(session, vehicle_number="DL1GE0874")
    assert pnl.vehicles[0].toll_cost == Decimal("3200.00")

    # 8. Edit FASTag Expense -> resyncs Voucher amount
    updated = await fleet_service.update_fastag_expense(
        session,
        created.id,
        FastagExpenseUpdate(
            remarks="Updated Toll",
            lines=[
                FastagExpenseLineInput(account_id=acc_dr_truck.id, ref_no="HC-1", dr_cr="DR", amount=Decimal("3500.00")),
                FastagExpenseLineInput(account_id=acc_cr_fastag.id, ref_no="TAG-1", dr_cr="CR", amount=Decimal("3500.00")),
            ],
        ),
    )
    assert updated.amount == Decimal("3500.00")
    voucher = await session.get(Voucher, updated.voucher_id)
    assert voucher.total_amount == Decimal("3500.00")

    # 9. Void FASTag Expense -> reverses ledger and makes HC eligible again
    voided = await fleet_service.void_fastag_expense(session, created.id, reason="Duplicate")
    assert voided.is_void is True
    assert voided.status == "VOIDED"
    reversals = (
        await session.execute(
            select(LedgerEntry).where(LedgerEntry.voucher_id == created.voucher_id, LedgerEntry.is_reversal == True)
        )
    ).scalars().all()
    assert len(reversals) == 2

    eligible_after_void = await fleet_service.list_eligible_hcs_for_fastag(session, office_id=1)
    assert len(eligible_after_void) == 1
    assert eligible_after_void[0].id == hc_company.id
