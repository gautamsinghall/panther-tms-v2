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
    LR,
    HireChallan,
    PrimaryGroup,
    GroupInPrimary,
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
        session.add_all([vendor, driver, cv])
        await session.flush()

        lr1 = LR(
            id=1, lr_number="LR-2026-0001", lr_date=date(2026, 4, 10),
            origin_location_id=1, destination_location_id=2,
            vehicle_source="COMPANY", vehicle_number="DL1GE0874",
            driver_name="Ramesh Kumar", total_freight_amount=Decimal("80000.00"),
            issuing_office_id=1, status="DISPATCHED",
        )
        session.add(lr1)
        await session.flush()

        hc_company = HireChallan(
            id=1, challan_number="HC-2026-0001", challan_date=date(2026, 4, 10),
            lr_id=1, vehicle_number="DL1GE0874", vendor_id=1, driver_id=1, driver_name="Ramesh Kumar",
            from_location="Delhi", to_location="Mumbai", hire_rate=Decimal("0.00"),
            issuing_office_id=1, status="ISSUED",
        )
        session.add(hc_company)
        await session.commit()

        yield {
            "session": session,
            "lr1": lr1,
            "hc_company": hc_company,
            "acc_dr_truck": acc_dr_truck,
            "acc_cr_fastag": acc_cr_fastag,
            "acc_cr_bank": acc_cr_bank,
        }


@pytest.mark.asyncio
async def test_fastag_expense_full_lifecycle_without_hc(fastag_session):
    session: AsyncSession = fastag_session["session"]
    lr1 = fastag_session["lr1"]
    hc_company = fastag_session["hc_company"]
    acc_dr_truck = fastag_session["acc_dr_truck"]
    acc_cr_fastag = fastag_session["acc_cr_fastag"]
    acc_cr_bank = fastag_session["acc_cr_bank"]

    # 1. Vehicle number is required when no HC link exists
    with pytest.raises(AppException) as exc_veh:
        await fleet_service.create_fastag_expense(
            session,
            FastagExpenseCreate(
                expense_date=date(2026, 4, 12),
                lines=[
                    FastagExpenseLineInput(account_id=acc_dr_truck.id, dr_cr="DR", amount=Decimal("2500.00")),
                    FastagExpenseLineInput(account_id=acc_cr_fastag.id, dr_cr="CR", amount=Decimal("2500.00")),
                ],
            ),
            office_id=1,
        )
    assert exc_veh.value.error_code == "VEHICLE_REQUIRED"

    # 2. Unbalanced lines must fail
    with pytest.raises(AppException) as exc:
        await fleet_service.create_fastag_expense(
            session,
            FastagExpenseCreate(
                expense_date=date(2026, 4, 12),
                vehicle_number="DL1GE0874",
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
                vehicle_number="DL1GE0874",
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

    # 4. Create standalone FASTag Expense directly with vehicle_number & manual fields
    created = await fleet_service.create_fastag_expense(
        session,
        FastagExpenseCreate(
            expense_date=date(2026, 4, 12),
            vehicle_number="dl1ge0874",
            lr_id=lr1.id,
            trip_no="TRIP-001",
            from_location="Delhi",
            to_location="Mumbai",
            from_date=date(2026, 4, 10),
            to_date=date(2026, 4, 14),
            remarks="Delhi-Mumbai Toll",
            lines=[
                FastagExpenseLineInput(account_id=acc_dr_truck.id, ref_no="TAG-DR", dr_cr="DR", amount=Decimal("3200.00")),
                FastagExpenseLineInput(account_id=acc_cr_fastag.id, ref_no="TAG-1", dr_cr="CR", amount=Decimal("2200.00")),
                FastagExpenseLineInput(account_id=acc_cr_bank.id, ref_no="UTR-99", dr_cr="CR", amount=Decimal("1000.00")),
            ],
        ),
        office_id=1,
        user_id=1,
    )
    assert created.expense_number == "DEL-FE-0001"
    assert created.vehicle_number == "DL1GE0874"
    assert created.trip_no == "TRIP-001"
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

    # Multiple FASTag expenses for same truck / HC context work without blocking
    hc_ctx = await fleet_service.get_trip_context_by_hc(session, hc_company.id)
    assert hc_ctx.recorded_fastag_toll_amount == Decimal("0.00")

    # 5. Create TripExpense with fastag_amount on same LR -> Truck P&L & GL must not double-count or credit Driver/Credit with FASTag
    te_with_ft = await fleet_service.create_trip_expense(
        session,
        TripExpenseCreate(
            hire_challan_id=hc_company.id,
            lr_id=lr1.id,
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
    pnl = await fleet_service.get_truck_pnl(session, vehicle_number="DL1GE0874")
    assert pnl.vehicles[0].toll_cost == Decimal("3200.00")

    # Verify TripExpense GL voucher only posts ₹12,000 Diesel (since ₹3,200 FASTag is already booked by FastagExpense)
    te_le = (
        await session.execute(
            select(LedgerEntry).where(LedgerEntry.voucher_id == te_with_ft.voucher_id, LedgerEntry.is_reversal == False)
        )
    ).scalars().all()
    assert sum(r.debit_amount for r in te_le) == Decimal("12000.00")
    assert sum(r.credit_amount for r in te_le) == Decimal("12000.00")

    # 6. Edit FASTag Expense -> resyncs Voucher amount
    updated = await fleet_service.update_fastag_expense(
        session,
        created.id,
        FastagExpenseUpdate(
            remarks="Updated Toll",
            lines=[
                FastagExpenseLineInput(account_id=acc_dr_truck.id, ref_no="TAG-DR", dr_cr="DR", amount=Decimal("3500.00")),
                FastagExpenseLineInput(account_id=acc_cr_fastag.id, ref_no="TAG-1", dr_cr="CR", amount=Decimal("3500.00")),
            ],
        ),
    )
    assert updated.amount == Decimal("3500.00")
    voucher = await session.get(Voucher, updated.voucher_id)
    assert voucher.total_amount == Decimal("3500.00")

    # 7. Void FASTag Expense -> reverses ledger
    voided = await fleet_service.void_fastag_expense(session, created.id, reason="Duplicate")
    assert voided.is_void is True
    assert voided.status == "VOIDED"
    reversals = (
        await session.execute(
            select(LedgerEntry).where(LedgerEntry.voucher_id == created.voucher_id, LedgerEntry.is_reversal == True)
        )
    ).scalars().all()
    assert len(reversals) == 2


@pytest.mark.asyncio
async def test_trip_expense_fastag_never_credits_driver_account(fastag_session):
    """Per Indian accounting standards, FASTag tolls credit the truck's FASTag ledger and never the driver."""
    from app.modules.accounts import master_ledger_service

    session: AsyncSession = fastag_session["session"]
    lr1 = fastag_session["lr1"]
    hc_company = fastag_session["hc_company"]

    drv_acc = await master_ledger_service.get_or_create_party_account(
        session, "DRIVER", 1, "Ramesh Kumar", "DRV_0001", office_id=1
    )
    await session.commit()

    # Create TripExpense with ₹5,000 Diesel (driver-paid) + ₹1,800 FASTag (with NO prior FastagExpense)
    exp = await fleet_service.create_trip_expense(
        session,
        TripExpenseCreate(
            hire_challan_id=hc_company.id,
            lr_id=lr1.id,
            vehicle_number="DL1GE0874",
            driver_id=1,
            driver_account_id=drv_acc.id,
            expense_date=date(2026, 4, 16),
            fastag_amount=Decimal("1800.00"),
            is_settlement=True,
            lines=[TripExpenseLineInput(expense_category="DIESEL", amount_release=Decimal("5000.00"))],
        ),
        office_id=1,
    )

    le_rows = (
        await session.execute(
            select(LedgerEntry).where(LedgerEntry.voucher_id == exp.voucher_id, LedgerEntry.is_reversal == False)
        )
    ).scalars().all()
    assert sum(r.debit_amount for r in le_rows) == Decimal("6800.00")
    assert sum(r.credit_amount for r in le_rows) == Decimal("6800.00")

    # Driver Account gets credited ONLY ₹5,000 (not ₹6,800!)
    drv_cr = sum(r.credit_amount for r in le_rows if r.account_id == drv_acc.id)
    assert drv_cr == Decimal("5000.00")

    # Truck's FASTag ledger gets credited ₹1,800
    ft_acc = (
        await session.execute(select(Account).where(Account.fastag_vehicle_id == 1))
    ).scalars().first()
    assert ft_acc is not None
    ft_cr = sum(r.credit_amount for r in le_rows if r.account_id == ft_acc.id)
    assert ft_cr == Decimal("1800.00")

    # Driver Ledger & Balance API only see ₹5,000
    drv_list = await master_ledger_service.list_driver_ledgers(session)
    assert drv_list[0].total_expenses == Decimal("5000.00")

    # Misc Accounts API returns truck FASTag ledgers so Payment Voucher can recharge them directly
    from app.modules.misc import service as misc_service
    all_accs = await misc_service.get_accounts(session)
    assert any(a.fastag_vehicle_id == 1 for a in all_accs)
