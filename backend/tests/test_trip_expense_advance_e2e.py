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
    VehicleHealthRecord,
    LR,
    HireChallan,
    FastagTripRecord,
    PrimaryGroup,
    GroupInPrimary,
    SubgroupInGroup,
    Account,
    CompanyBankAccount,
    EmployeeMaster,
    SeriesCategory,
    SeriesMaster,
    Voucher,
    LedgerEntry,
    TripAdvance,
    TripExpense,
)
from app.modules.fleet import service as fleet_service
from app.modules.fleet.schemas import (
    TripAdvanceCreate,
    TripAdvanceLineInput,
    TripAdvanceUpdate,
    TripExpenseCreate,
    TripExpenseLineInput,
    TripExpenseUpdate,
)
from app.modules.accounts import master_ledger_service


@pytest.fixture
async def fleet_session():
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

        # Series
        cat_acc = SeriesCategory(id=1, name="Accounting Vouchers", code="ACCOUNTS", is_active=True)
        session.add(cat_acc)
        await session.flush()
        session.add_all([
            SeriesMaster(
                id=1, category_id=1, document_type="TRIP_ADVANCE", series_name="DEL TADV",
                prefix="DEL-ADV-", suffix="", starting_number=1, current_number=0,
                series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True,
            ),
            SeriesMaster(
                id=2, category_id=1, document_type="TRIP_EXPENSE", series_name="DEL TEXP",
                prefix="DEL-EXP-", suffix="", starting_number=1, current_number=0,
                series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True,
            ),
        ])

        # Chart of Accounts
        pg_asset = PrimaryGroup(id=1, name="Assets", code="ASSET", nature="ASSET")
        pg_liab = PrimaryGroup(id=2, name="Liabilities", code="LIABILITY", nature="LIABILITY")
        pg_exp = PrimaryGroup(id=3, name="Expenses", code="EXPENSE", nature="EXPENSE")
        session.add_all([pg_asset, pg_liab, pg_exp])
        await session.flush()

        grp_bank = GroupInPrimary(id=1, name="Bank Accounts", code="BANK", primary_group_id=1)
        grp_cash = GroupInPrimary(id=2, name="Cash-in-hand", code="CASH", primary_group_id=1)
        grp_adv = GroupInPrimary(id=3, name="Loans & Advances", code="LOANS_ADV_ASSET", primary_group_id=1)
        grp_cred = GroupInPrimary(id=4, name="Sundry Creditors", code="CREDITORS", primary_group_id=2)
        grp_exp = GroupInPrimary(id=5, name="Direct Expenses", code="EXP_DIRECT", primary_group_id=3)
        grp_cl = GroupInPrimary(id=6, name="Current Liabilities", code="CL", primary_group_id=2)
        session.add_all([grp_bank, grp_cash, grp_adv, grp_cred, grp_exp, grp_cl])
        await session.flush()

        sub_drv_adv = SubgroupInGroup(id=1, name="Driver Trip Advances", code="ADV_DRIVER_TRIP", group_id=3)
        session.add(sub_drv_adv)
        await session.flush()

        acc_bank = Account(id=1, name="HDFC Bank", code="ACC_HDFC_BANK", group_id=1, opening_balance=Decimal("500000.00"), opening_balance_type="DR")
        acc_cash = Account(id=2, name="Cash-in-hand Account", code="ACC_CASH", group_id=2, opening_balance=Decimal("50000.00"), opening_balance_type="DR")
        acc_drv_adv = Account(id=3, name="Driver Trip Advances", code="ACC_DRIVER_ADVANCES", group_id=3, subgroup_id=1, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_fuel = Account(id=4, name="Diesel & Fuel Expense", code="ACC_FUEL_EXP", group_id=5, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_toll = Account(id=5, name="Toll Expense", code="ACC_TOLL_EXP", group_id=5, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_hire = Account(id=6, name="Truck Hire Expense", code="ACC_TRUCK_HIRE_EXP", group_id=5, opening_balance=Decimal("0.00"), opening_balance_type="DR")
        acc_out = Account(id=7, name="Outstanding Expenses", code="ACC_OUTSTANDING_EXP", group_id=6, opening_balance=Decimal("0.00"), opening_balance_type="CR")
        acc_imp = Account(id=8, name="Imprest - Field Staff", code="EMP_IMP_0001", group_id=3, employee_id=1, opening_balance=Decimal("20000.00"), opening_balance_type="DR")
        session.add_all([acc_bank, acc_cash, acc_drv_adv, acc_fuel, acc_toll, acc_hire, acc_out, acc_imp])
        await session.flush()

        bank = CompanyBankAccount(
            id=1, bank_name="HDFC Bank", account_holder_name="Panther Logistics",
            account_number="1234567890", ifsc_code="HDFC0000001",
            issuing_office_id=1, account_id=1, ledger_name="HDFC Bank", is_default=True, is_active=True,
        )
        emp = EmployeeMaster(id=1, name="Field Staff", employee_code="EMP01", is_imprest_active=True, imprest_account_id=8, is_active=True)
        session.add_all([bank, emp])

        # Masters & Trip
        vendor = Vendor(id=1, name="Truck Pur Fleet", phone="9999999999", issuing_office_id=1, is_active=True)
        driver = Driver(id=1, name="Suresh Yadav", phone="9876543210", license_number="DL012020001", is_active=True)
        veh = CompanyVehicle(id=1, vehicle_number="DL1GE0874", vehicle_type="32ft MXL", capacity_mt=Decimal("18.000"), current_odometer_km=42000, is_active=True)
        vh = VehicleHealthRecord(id=1, vehicle_number="DL1GE0874", odometer_km=42000)
        session.add_all([vendor, driver, veh, vh])
        await session.flush()

        drv_acc = await master_ledger_service.get_or_create_party_account(session, "DRIVER", driver.id, driver.name, "DRV_0001")

        lr = LR(
            id=1, lr_number="LR-2026-0001", lr_date=date(2026, 4, 10),
            origin_location_id=1, destination_location_id=2,
            vehicle_source="COMPANY", vehicle_number="DL1GE0874",
            driver_name="Suresh Yadav", total_freight_amount=Decimal("85000.00"),
            issuing_office_id=1, status="DISPATCHED",
        )
        session.add(lr)
        await session.flush()

        hc = HireChallan(
            id=1, challan_number="HC-2026-0001", challan_date=date(2026, 4, 10),
            lr_id=1, vehicle_number="DL1GE0874", vendor_id=1, driver_id=1, driver_name="Suresh Yadav",
            from_location="Delhi", to_location="Mumbai", hire_rate=Decimal("45000.00"),
            issuing_office_id=1, status="ISSUED",
        )
        ft = FastagTripRecord(
            id=1, trip_number="FT-001", vehicle_number="DL1GE0874", lr_id=1, lr_number="LR-2026-0001",
            origin_name="Delhi", destination_name="Mumbai", toll_count=6, status="ACTIVE",
        )
        session.add_all([hc, ft])
        await session.commit()

        yield {
            "session": session,
            "driver": driver,
            "drv_acc": drv_acc,
            "vendor": vendor,
            "lr": lr,
            "hc": hc,
        }


@pytest.mark.asyncio
async def test_trip_advance_and_expense_settlement_lifecycle(fleet_session):
    session: AsyncSession = fleet_session["session"]
    driver = fleet_session["driver"]
    drv_acc = fleet_session["drv_acc"]
    lr = fleet_session["lr"]
    hc = fleet_session["hc"]

    # 1. Context lookup by LR -> finds HC
    lr_ctx = await fleet_service.get_trip_context_by_lr(session, lr.id)
    assert len(lr_ctx.hire_challans) == 1
    assert lr_ctx.hire_challans[0].challan_number == "HC-2026-0001"

    # 2. Unbalanced Trip Advance must fail
    with pytest.raises(AppException) as exc_info:
        await fleet_service.create_trip_advance(
            session,
            TripAdvanceCreate(
                vehicle_number="DL1GE0874",
                hire_challan_id=hc.id,
                advance_amount=Decimal("10000.00"),
                lines=[
                    TripAdvanceLineInput(account_id=drv_acc.id, dr_cr="DR", amount=Decimal("10000.00")),
                    TripAdvanceLineInput(account_id=1, dr_cr="CR", amount=Decimal("8000.00")),
                ],
            ),
            office_id=1,
        )
    assert exc_info.value.error_code == "UNBALANCED_ADVANCE"

    # 3. Create balanced split Trip Advance (₹12,000 via Bank ₹10,000 + Cash ₹2,000)
    adv = await fleet_service.create_trip_advance(
        session,
        TripAdvanceCreate(
            advance_date=date(2026, 4, 10),
            hire_challan_id=hc.id,
            lr_id=lr.id,
            vendor_id=1,
            vehicle_number="DL1GE0874",
            driver_id=driver.id,
            driver_account_id=drv_acc.id,
            debit_account_id=drv_acc.id,
            transaction_type="BANK_PAYMENT",
            payment_type="TRIP_ADVANCE",
            instrument_type="NEFT",
            instrument_number="UTR998877",
            advance_amount=Decimal("12000.00"),
            remarks="Delhi-Mumbai trip advance",
            lines=[
                TripAdvanceLineInput(account_id=drv_acc.id, ref_no="HC-2026-0001", dr_cr="DR", amount=Decimal("12000.00")),
                TripAdvanceLineInput(account_id=1, ref_no="UTR998877", dr_cr="CR", amount=Decimal("10000.00")),
                TripAdvanceLineInput(account_id=2, ref_no="CASH-BP", dr_cr="CR", amount=Decimal("2000.00")),
            ],
        ),
        office_id=1,
    )
    assert adv.advance_number == "DEL-ADV-0001"
    assert adv.advance_amount == Decimal("12000.00")
    assert adv.balance_due == Decimal("12000.00")
    assert adv.voucher_id is not None

    # Verify balanced ledger entries for Trip Advance voucher
    adv_le = (await session.execute(select(LedgerEntry).where(LedgerEntry.voucher_id == adv.voucher_id))).scalars().all()
    assert sum(e.debit_amount for e in adv_le) == Decimal("12000.00")
    assert sum(e.credit_amount for e in adv_le) == Decimal("12000.00")

    # 4. Context lookup by HC shows the advance, LRs, FASTag, and last odometer
    hc_ctx = await fleet_service.get_trip_context_by_hc(session, hc.id)
    assert hc_ctx.total_advance_amount == Decimal("12000.00")
    assert len(hc_ctx.advances) == 1
    assert len(hc_ctx.lrs) == 1
    assert len(hc_ctx.fastag_trips) == 1
    assert hc_ctx.last_odometer_km == 42000

    # 5. Create Trip Expense Settlement Sheet (Diesel ₹11,000 + Fooding ₹2,500 + FASTag ₹1,800 = ₹15,300)
    #    Driver spent ₹13,500 against ₹12,000 advance -> Net Payable to Driver ₹1,500
    exp = await fleet_service.create_trip_expense(
        session,
        TripExpenseCreate(
            expense_date=date(2026, 4, 14),
            from_date=date(2026, 4, 10),
            to_date=date(2026, 4, 14),
            hire_challan_id=hc.id,
            lr_id=lr.id,
            vendor_id=1,
            vehicle_number="DL1GE0874",
            driver_id=driver.id,
            driver_account_id=drv_acc.id,
            fastag_amount=Decimal("1800.00"),
            is_settlement=True,
            auto_settle_advances=True,
            settle_advance_ids=[adv.id],
            remarks="Mumbai round trip settlement",
            lines=[
                TripExpenseLineInput(
                    lr_id=lr.id, expense_category="DIESEL", particulars="HPCL Diesel Jaipur",
                    amount_release=Decimal("11000.00"), opening_km=42000, closing_km=42900,
                ),
                TripExpenseLineInput(
                    lr_id=lr.id, expense_category="DRIVER_ALLOWANCE", particulars="Bata & Fooding",
                    amount_release=Decimal("2500.00"), opening_km=42900, closing_km=43450,
                ),
            ],
        ),
        office_id=1,
    )
    assert exp.expense_number == "DEL-EXP-0001"
    assert exp.total_km == 1450
    assert exp.advance_total == Decimal("12000.00")
    assert exp.driver_expense_total == Decimal("13500.00")
    assert exp.fastag_amount == Decimal("1800.00")
    assert exp.amount == Decimal("15300.00")
    assert exp.net_settlement_amount == Decimal("1500.00")
    assert exp.voucher_id is not None

    # Advance should now be SETTLED
    adv_refreshed = await fleet_service.get_trip_advance(session, adv.id)
    assert adv_refreshed.status == "SETTLED"
    assert adv_refreshed.settled_amount == Decimal("12000.00")
    assert adv_refreshed.balance_due == Decimal("0.00")
    assert adv_refreshed.trip_expense_id == exp.id

    # Duplicate settlement on same HC must be blocked
    with pytest.raises(AppException) as dup_exc:
        await fleet_service.create_trip_expense(
            session,
            TripExpenseCreate(
                hire_challan_id=hc.id, vehicle_number="DL1GE0874", is_settlement=True,
                lines=[TripExpenseLineInput(expense_category="MISC", amount_release=Decimal("500.00"))],
            ),
            office_id=1,
        )
    assert dup_exc.value.error_code == "HC_ALREADY_SETTLED"

    # Vehicle odometer updated to 43450
    vh_row = (await session.execute(select(VehicleHealthRecord).where(VehicleHealthRecord.vehicle_number == "DL1GE0874"))).scalar_one()
    assert vh_row.odometer_km == 43450

    # Driver Ledger must show ₹12,000 DR (Advance) and ₹13,500 CR (Driver Expense) -> ₹1,500 CR (Payable to driver), NO double counting!
    d_list = await master_ledger_service.list_driver_ledgers(session)
    assert len(d_list) == 1
    assert d_list[0].total_advances == Decimal("12000.00")
    assert d_list[0].total_expenses == Decimal("13500.00")
    assert d_list[0].current_balance == Decimal("1500.00")
    assert d_list[0].balance_type == "CR"

    d_detail = await master_ledger_service.get_driver_ledger_detail(session, driver.id)
    assert len(d_detail.transactions) == 2
    assert d_detail.closing_balance == Decimal("1500.00")
    assert d_detail.closing_balance_type == "CR"

    # Truck-Wise P&L & Trip Expense Register reflect accurate category breakdown
    pnl = await fleet_service.get_truck_pnl(session, vehicle_number="DL1GE0874")
    v_pnl = pnl.vehicles[0]
    assert v_pnl.fuel_cost == Decimal("11000.00")
    assert v_pnl.driver_cost == Decimal("2500.00")
    assert v_pnl.toll_cost == Decimal("1800.00")

    reg = await fleet_service.get_trip_expense_register(session, vehicle_number="DL1GE0874")
    assert reg.total_amount == Decimal("15300.00")
    assert reg.fuel_total == Decimal("11000.00")
    assert reg.toll_total == Decimal("1800.00")
    assert reg.driver_allowance_total == Decimal("2500.00")
    assert reg.total_km_sum == 1450

    # 6. Voiding settled Trip Advance must fail while Trip Expense is active
    with pytest.raises(AppException) as void_adv_exc:
        await fleet_service.void_trip_advance(session, adv.id, "Mistake")
    assert void_adv_exc.value.error_code == "ADVANCE_ALREADY_SETTLED"

    # 7. Void Trip Expense -> reverses advance settlement AND ledger voucher
    voided_exp = await fleet_service.void_trip_expense(session, exp.id, "Re-entry needed")
    assert voided_exp.is_void is True
    assert voided_exp.status == "VOIDED"

    adv_restored = await fleet_service.get_trip_advance(session, adv.id)
    assert adv_restored.status == "OPEN"
    assert adv_restored.settled_amount == Decimal("0.00")
    assert adv_restored.balance_due == Decimal("12000.00")

    # Now voiding the Trip Advance succeeds and reverses its ledger entries
    voided_adv = await fleet_service.void_trip_advance(session, adv.id, "Cancelled trip")
    assert voided_adv.is_void is True
    assert voided_adv.status == "VOIDED"
    adv_v = await session.get(Voucher, adv.voucher_id)
    assert adv_v.is_void is True


@pytest.mark.asyncio
async def test_trip_advance_staff_imprest_and_expense_edit_resettlement(fleet_session):
    session: AsyncSession = fleet_session["session"]
    driver = fleet_session["driver"]
    drv_acc = fleet_session["drv_acc"]
    lr = fleet_session["lr"]
    hc = fleet_session["hc"]

    # 1. Staff Imprest Payment advance (₹8,000) without explicit lines -> auto-builds Dr Driver / Cr Staff Imprest
    adv = await fleet_service.create_trip_advance(
        session,
        TripAdvanceCreate(
            advance_date=date(2026, 4, 11),
            hire_challan_id=hc.id,
            lr_id=lr.id,
            vehicle_number="DL1GE0874",
            driver_id=driver.id,
            driver_account_id=drv_acc.id,
            debit_account_id=drv_acc.id,
            employee_id=1,
            transaction_type="STAFF_PAYMENT",
            payment_type="DRIVER_FOODING",
            payment_mode="STAFF_IMPREST",
            advance_amount=Decimal("8000.00"),
            remarks="Imprest cash given by field executive",
        ),
        office_id=1,
    )
    assert adv.transaction_type == "STAFF_PAYMENT"
    assert len(adv.lines) == 2
    cr_line = [l for l in adv.lines if l.dr_cr == "CR"][0]
    assert cr_line.account_id == 8  # Imprest - Field Staff

    # 2. Trip Expense settlement for ₹5,000 -> partially settles advance (₹3,000 due)
    exp = await fleet_service.create_trip_expense(
        session,
        TripExpenseCreate(
            expense_date=date(2026, 4, 12),
            hire_challan_id=hc.id,
            lr_id=lr.id,
            vehicle_number="DL1GE0874",
            driver_id=driver.id,
            driver_account_id=drv_acc.id,
            is_settlement=True,
            auto_settle_advances=True,
            lines=[
                TripExpenseLineInput(
                    lr_id=lr.id, expense_category="DIESEL", particulars="Fuel",
                    amount_release=Decimal("5000.00"), opening_km=42000, closing_km=42400,
                ),
            ],
        ),
        office_id=1,
    )
    adv_mid = await fleet_service.get_trip_advance(session, adv.id)
    assert adv_mid.status == "PARTIALLY_SETTLED"
    assert adv_mid.settled_amount == Decimal("5000.00")
    assert adv_mid.balance_due == Decimal("3000.00")

    # 3. Edit Trip Expense to ₹9,000 -> fully settles advance (₹8,000) and ₹1,000 payable to driver
    exp_upd = await fleet_service.update_trip_expense(
        session,
        exp.id,
        TripExpenseUpdate(
            lines=[
                TripExpenseLineInput(
                    lr_id=lr.id, expense_category="DIESEL", particulars="Fuel",
                    amount_release=Decimal("7000.00"), opening_km=42000, closing_km=42400,
                ),
                TripExpenseLineInput(
                    lr_id=lr.id, expense_category="TOLL", particulars="Cash Toll",
                    amount_release=Decimal("2000.00"),
                ),
            ],
        ),
    )
    assert exp_upd.driver_expense_total == Decimal("9000.00")
    assert exp_upd.net_settlement_amount == Decimal("1000.00")
    adv_final = await fleet_service.get_trip_advance(session, adv.id)
    assert adv_final.status == "SETTLED"
    assert adv_final.settled_amount == Decimal("8000.00")
    assert adv_final.balance_due == Decimal("0.00")

    # 4. Quick single-line on-road expense (backward compatibility)
    quick = await fleet_service.create_trip_expense(
        session,
        TripExpenseCreate(
            lr_id=lr.id,
            vehicle_number="DL1GE0874",
            driver_name="Suresh Yadav",
            expense_category="MAINTENANCE",
            amount=Decimal("1200.00"),
            payment_mode="CASH",
            receipt_number="REP-101",
            status="APPROVED",
        ),
        office_id=1,
    )
    assert quick.expense_category == "MAINTENANCE"
    assert quick.amount == Decimal("1200.00")


@pytest.mark.asyncio
async def test_trip_advance_vendor_payment_direct_to_driver(fleet_session):
    session: AsyncSession = fleet_session["session"]
    driver = fleet_session["driver"]
    drv_acc = fleet_session["drv_acc"]
    lr = fleet_session["lr"]

    vendor = Vendor(id=2, name="HPCL Highway Pump", phone="9111122222", issuing_office_id=1, is_active=True)
    session.add(vendor)
    await session.flush()

    # 1. Missing vendor_id on VENDOR_PAYMENT must be rejected
    with pytest.raises(AppException) as exc_info:
        await fleet_service.create_trip_advance(
            session,
            TripAdvanceCreate(
                advance_date=date(2026, 4, 15),
                lr_id=lr.id,
                vehicle_number="DL1GE0874",
                driver_id=driver.id,
                driver_account_id=drv_acc.id,
                debit_account_id=drv_acc.id,
                transaction_type="VENDOR_PAYMENT",
                payment_type="OWNED_VEHICLE_FUEL",
                advance_amount=Decimal("5000.00"),
            ),
            office_id=1,
        )
    assert exc_info.value.error_code == "VENDOR_REQUIRED"

    # 2. Vendor pays ₹5,000 diesel directly to driver -> Cr Vendor, Dr Driver, zero Bank/Cash entry
    adv = await fleet_service.create_trip_advance(
        session,
        TripAdvanceCreate(
            advance_date=date(2026, 4, 15),
            lr_id=lr.id,
            vendor_id=vendor.id,
            vehicle_number="DL1GE0874",
            driver_id=driver.id,
            driver_account_id=drv_acc.id,
            debit_account_id=drv_acc.id,
            transaction_type="VENDOR_PAYMENT",
            payment_type="OWNED_VEHICLE_FUEL",
            advance_amount=Decimal("5000.00"),
            remarks="Diesel filled directly at vendor fuel pump",
        ),
        office_id=1,
    )
    assert adv.transaction_type == "VENDOR_PAYMENT"
    assert adv.payment_mode == "VENDOR_DIRECT"
    assert adv.company_bank_account_id is None
    assert adv.vendor_id == vendor.id
    assert len(adv.lines) == 2

    dr_line = next(l for l in adv.lines if l.dr_cr == "DR")
    cr_line = next(l for l in adv.lines if l.dr_cr == "CR")
    assert dr_line.account_id == drv_acc.id
    assert dr_line.amount == Decimal("5000.00")
    assert cr_line.account_id not in (1, 2, 8)  # Must NOT hit Bank, Cash, or Staff Imprest
    assert cr_line.amount == Decimal("5000.00")

    # Verify balanced Voucher LedgerEntry rows
    le_rows = (await session.execute(select(LedgerEntry).where(LedgerEntry.voucher_id == adv.voucher_id))).scalars().all()
    assert len(le_rows) == 2
    assert sum(e.debit_amount for e in le_rows) == Decimal("5000.00")
    assert sum(e.credit_amount for e in le_rows) == Decimal("5000.00")

    # Verify Vendor Ledger summary & detail show ₹5,000 CR (Payable to Vendor)
    v_list = await master_ledger_service.list_vendor_ledgers(session, office_id=1)
    v_row = next(v for v in v_list if v.id == vendor.id)
    assert v_row.total_credit == Decimal("5000.00")
    assert v_row.outstanding_payable == Decimal("5000.00")
    assert v_row.balance_type == "CR"

    v_detail = await master_ledger_service.get_vendor_ledger_detail(session, vendor.id, office_id=1)
    assert v_detail.closing_balance == Decimal("5000.00")
    assert v_detail.closing_balance_type == "CR"
    assert len(v_detail.transactions) == 1
    assert v_detail.transactions[0].credit_amount == Decimal("5000.00")

    # Verify Driver Ledger summary & detail show ₹5,000 DR (Advance to Driver)
    d_list = await master_ledger_service.list_driver_ledgers(session)
    d_row = next(d for d in d_list if d.id == driver.id)
    assert d_row.total_advances == Decimal("5000.00")
    assert d_row.current_balance == Decimal("5000.00")
    assert d_row.balance_type == "DR"

    d_detail = await master_ledger_service.get_driver_ledger_detail(session, driver.id)
    assert d_detail.closing_balance == Decimal("5000.00")
    assert d_detail.closing_balance_type == "DR"
    assert vendor.name in d_detail.transactions[0].particulars

    # 3. Voiding reverses both Driver and Vendor effects
    await fleet_service.void_trip_advance(session, adv.id, "Duplicate entry")
    v_list_after = await master_ledger_service.list_vendor_ledgers(session, office_id=1)
    v_row_after = next(v for v in v_list_after if v.id == vendor.id)
    assert v_row_after.outstanding_payable == Decimal("0.00")
    d_list_after = await master_ledger_service.list_driver_ledgers(session)
    d_row_after = next(d for d in d_list_after if d.id == driver.id)
    assert d_row_after.current_balance == Decimal("0.00")

