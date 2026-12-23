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
    BillingClient,
    Consigner,
    Consignee,
    Vendor,
    Driver,
    CompanyVehicle,
    MarketVehicle,
    LR,
    LRStatus,
    HireChallan,
    OwnTruckChallan,
    OwnTruckChallanStatus,
    DriverSettlement,
    CompanyBankAccount,
    Account,
    Voucher,
    LedgerEntry,
)
from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts
from app.modules.transport import service as transport_service
from app.modules.transport.schemas import (
    CompanyVehicleCreate,
    DriverCreate,
    LRCreate,
    HireChallanCreate,
    OwnTruckChallanCreate,
    OwnTruckChallanCloseRequest,
    LRCloseRequest,
)
from app.modules.accounts import service as accounts_service
from app.modules.accounts import master_ledger_service
from app.modules.accounts.schemas import (
    TransportInvoiceCreate,
    ATHPaymentCreate,
    BTHPaymentCreate,
    PurchaseBillCreate,
    PurchaseBillItemCreate,
)
from app.modules.fleet import service as fleet_service
from app.modules.fleet.schemas import (
    TripAdvanceCreate,
    TripExpenseCreate,
    DriverSettlementCreate,
    CompanyVehicleAccountingCreate,
)
from app.modules.reports import service as reports_service


@pytest.fixture
async def e2e_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        branch = Branch(
            id=1, code="DEL", name="Delhi HQ", city="Delhi", state="Delhi",
            is_head_office=True, is_active=True,
        )
        loc_from = Location(id=1, city_name="Delhi", state="Delhi")
        loc_to = Location(id=2, city_name="Mumbai", state="Maharashtra")
        client = BillingClient(
            id=1, name="Acme Steel Ltd", city="Mumbai", state="Maharashtra",
            issuing_office_id=1, is_active=True,
        )
        consigner = Consigner(id=1, name="Delhi Dispatch Depot", city="Delhi", state="Delhi", issuing_office_id=1, is_active=True)
        consignee = Consignee(id=1, name="Mumbai Steel Yard", city="Mumbai", state="Maharashtra", issuing_office_id=1, is_active=True)
        vendor = Vendor(
            id=1, name="Shivaay Transporters", phone="9999999999",
            city="Delhi", issuing_office_id=1, is_active=True,
        )
        market_veh = MarketVehicle(
            id=1, vehicle_number="MH12MV9999", vehicle_type="32 FT MXL",
            issuing_office_id=1, is_active=True,
        )
        session.add_all([branch, loc_from, loc_to, client, consigner, consignee, vendor, market_veh])
        await session.flush()

        await seed_indian_accounting_chart_of_accounts(session)
        await accounts_service.ensure_standard_accounts(session)
        from app.modules.settings.series_service import initialize_all_standard_series
        await initialize_all_standard_series(session, financial_year="2026-2027", exclude_manual=False, office_id=1)

        # Ensure a Bank account exists linked to BANK group
        from app.tenant_db.models import GroupInPrimary
        acc_bank = (
            await session.execute(select(Account).where(Account.code == "ACC_BANK"))
        ).scalar_one_or_none()
        if not acc_bank:
            grp_bank = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "BANK"))).scalar_one()
            acc_bank = Account(
                name="HDFC Corporate Bank",
                code="ACC_BANK",
                group_id=grp_bank.id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="DR",
                is_active=True,
            )
            session.add(acc_bank)
            await session.flush()
        session.add(
            CompanyBankAccount(
                id=1, bank_name="HDFC Corporate Bank", account_holder_name="Panther Logistics",
                account_number="0011223344", ifsc_code="HDFC0000123", branch_name="Delhi Main",
                ledger_name="HDFC Corporate Bank",
                account_id=acc_bank.id, issuing_office_id=1, is_default=True, is_active=True,
            )
        )
        await session.flush()
        await session.commit()

        yield session

    await engine.dispose()


async def _assert_trial_balance_zero_diff(session: AsyncSession):
    tb = await reports_service.get_trial_balance(session)
    diff = abs(Decimal(str(tb.total_debit)) - Decimal(str(tb.total_credit)))
    assert diff < Decimal("0.05"), f"Trial balance unbalanced: Dr={tb.total_debit} Cr={tb.total_credit}"


@pytest.mark.asyncio
async def test_market_vehicle_full_workflow_and_guards(e2e_session: AsyncSession):
    db = e2e_session

    # 1. LR Booking for Market Vehicle
    lr = await transport_service.create_lr(
        db,
        LRCreate(
            lr_number="DEL/26-27/0001",
            lr_date=date(2026, 5, 10),
            billing_customer_id=1,
            consigner_id=1,
            consignee_id=1,
            origin_location_id=1,
            destination_location_id=2,
            vehicle_source="MARKET",
            vehicle_number="MH12MV9999",
            freight_amount=Decimal("65000.00"),
            issuing_office_id=1,
        ),
        office_id=1,
    )
    assert lr.vehicle_source == "MARKET"
    assert lr.financial_year == "2026-2027"

    # Guard: Cannot create Own Truck Challan (OTC) for a Market Vehicle LR
    drv = await transport_service.create_driver(db, DriverCreate(name="Mahesh", phone="9988776655"), office_id=1)
    # Needs a dummy CV if testing LR mismatch, wait - create CV first to trigger MARKET_VEHICLE_USE_HC
    cv = await transport_service.create_company_vehicle(
        db, CompanyVehicleCreate(vehicle_number="DL01DUMMY1", vehicle_type="32FT"), office_id=1
    )
    with pytest.raises(AppException) as otc_err:
        await transport_service.create_own_truck_challan(
            db,
            OwnTruckChallanCreate(
                otc_date=date(2026, 5, 10),
                lr_id=lr.id,
                company_vehicle_id=cv.id,
                vehicle_number="DL01DUMMY1",
                driver_id=drv.id,
                from_location="Delhi",
                to_location="Mumbai",
            ),
            office_id=1,
        )
    assert otc_err.value.error_code == "MARKET_VEHICLE_USE_HC"

    # 2. Create Hire Challan (HC) -> creates Truck Hire Expense Dr & Vendor Creditor Cr
    hc = await transport_service.create_hire_challan(
        db,
        HireChallanCreate(
            challan_number="DEL-HC-0001",
            challan_date=date(2026, 5, 10),
            lr_id=lr.id,
            vehicle_number="MH12MV9999",
            vendor_id=1,
            driver_id=drv.id,
            driver_name="Mahesh",
            from_location="Delhi",
            to_location="Mumbai",
            hire_rate=Decimal("50000.00"),
            advance_amount=Decimal("0.00"),
            issuing_office_id=1,
        ),
        office_id=1,
    )
    assert hc.voucher_id is not None
    assert hc.balance_amount == Decimal("50000.00")
    assert hc.financial_year == "2026-2027"

    # Guard: Duplicate Normal Purchase against same HC must be blocked
    with pytest.raises(Exception):
        await accounts_service.create_purchase_bill(
            db,
            PurchaseBillCreate(
                vendor_id=1,
                bill_date=date(2026, 5, 11),
                hire_challan_id=hc.id,
                items=[PurchaseBillItemCreate(description="Duplicate HC", rate=Decimal("50000.00"), total_amount=Decimal("50000.00"))],
            ),
            office_id=1,
        )

    # Check vendor payable is 50,000 Cr
    v_led = await master_ledger_service.get_vendor_ledger_detail(db, 1, office_id=1)
    assert Decimal(str(v_led.closing_balance)) == Decimal("50000.00")
    assert v_led.closing_balance_type == "CR"

    # 3. ATH (Advance to Hire Payment Voucher) = Rs 20,000
    ath_v = await accounts_service.create_ath_payment(
        db,
        ATHPaymentCreate(
            hire_challan_id=hc.id,
            voucher_date=date(2026, 5, 11),
            amount=Decimal("20000.00"),
            payment_mode="BANK",
            bank_account_id=1,
        ),
        office_id=1,
    )
    assert ath_v.total_amount == Decimal("20000.00")
    await db.refresh(hc)
    assert hc.advance_amount == Decimal("20000.00")
    assert hc.balance_amount == Decimal("30000.00")

    v_led_after_ath = await master_ledger_service.get_vendor_ledger_detail(db, 1, office_id=1)
    assert Decimal(str(v_led_after_ath.closing_balance)) == Decimal("30000.00")

    # 4. Customer Billing (Transport Invoice from LR = Rs 65,000)
    inv = await accounts_service.create_transport_invoice_from_lr(
        db,
        TransportInvoiceCreate(
            lr_id=lr.id,
            invoice_date=date(2026, 5, 12),
            freight_amount=Decimal("65000.00"),
        ),
        office_id=1,
    )
    assert inv.total_amount == Decimal("65000.00")
    await db.refresh(lr)
    assert lr.is_billed is True

    # Guard: Overpayment on BTH (> remaining 30,000) must fail
    with pytest.raises(Exception):
        await accounts_service.create_bth_payment(
            db,
            BTHPaymentCreate(
                hire_challan_id=hc.id,
                voucher_date=date(2026, 5, 15),
                amount=Decimal("35000.00"),
                payment_mode="BANK",
                bank_account_id=1,
            ),
            office_id=1,
        )

    # 5. BTH (Balance to Hire Payment Voucher) = Rs 30,000
    await accounts_service.create_bth_payment(
        db,
        BTHPaymentCreate(
            hire_challan_id=hc.id,
            voucher_date=date(2026, 5, 15),
            amount=Decimal("30000.00"),
            payment_mode="BANK",
            bank_account_id=1,
        ),
        office_id=1,
    )
    await db.refresh(hc)
    assert hc.status == "SETTLED"
    assert hc.balance_amount == Decimal("0.00")

    v_led_final = await master_ledger_service.get_vendor_ledger_detail(db, 1, office_id=1)
    assert Decimal(str(v_led_final.closing_balance)) == Decimal("0.00")

    # Verify Market Hire Challan, ATH, and BTH NEVER post to Driver Account / Driver Ledger
    hc_v = await db.get(Voucher, hc.voucher_id)
    assert hc_v is not None and hc_v.driver_id is None
    assert ath_v.driver_id is None
    drv_led = await master_ledger_service.get_driver_ledger_detail(db, drv.id, office_id=1)
    assert Decimal(str(drv_led.closing_balance)) == Decimal("0.00")
    assert len(drv_led.transactions) == 0
    drv_list = await master_ledger_service.list_driver_ledgers(db, office_id=1)
    mahesh_row = next(r for r in drv_list if r.id == drv.id)
    assert mahesh_row.transaction_count == 0
    assert mahesh_row.current_balance == Decimal("0.00")

    # 6. Deliver LR and Close Market Workflow
    lr.status = LRStatus.DELIVERED
    await db.flush()
    closed_lr = await transport_service.close_lr_workflow(
        db, lr.id, closure_remarks="BTH settled & billed"
    )
    assert closed_lr.status == LRStatus.CLOSED

    await _assert_trial_balance_zero_diff(db)


@pytest.mark.asyncio
async def test_own_company_vehicle_full_workflow_and_reports(e2e_session: AsyncSession):
    db = e2e_session

    # 1. Create Driver & Company Vehicle -> auto-creates Truck Asset, Loan, Accum Dep & Driver Ledgers
    driver = await transport_service.create_driver(
        db, DriverCreate(name="Ramesh", phone="9876543210"), office_id=1
    )
    veh = await transport_service.create_company_vehicle(
        db,
        CompanyVehicleCreate(
            vehicle_number="DL01AB1234",
            vehicle_type="32 FT MXL",
            default_driver_id=driver.id,
        ),
        office_id=1,
    )

    acc_asset = (await db.execute(select(Account).where(Account.code == f"VEH_{veh.id:04d}"))).scalar_one_or_none()
    acc_fastag = (await db.execute(select(Account).where(Account.fastag_vehicle_id == veh.id))).scalar_one_or_none()
    acc_loan = (await db.execute(select(Account).where(Account.code == f"VLOAN_{veh.id:04d}"))).scalar_one_or_none()
    acc_dep = (await db.execute(select(Account).where(Account.code == f"VDEP_{veh.id:04d}"))).scalar_one_or_none()
    acc_drv = (await db.execute(select(Account).where(Account.driver_id == driver.id))).scalar_one_or_none()
    assert acc_asset is not None
    assert acc_fastag is not None
    assert acc_loan is not None
    assert acc_dep is not None
    assert acc_drv is not None

    # 2. Company Vehicle Ownership & Loan Accounting (Balance Sheet + Non-Trip Overheads)
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="VEHICLE_PURCHASE", voucher_date=date(2026, 4, 5),
            total_amount=Decimal("2500000.00"), payable_amount=Decimal("2500000.00"),
            payment_mode="PAYABLE",
        ),
        office_id=1,
    )
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="PURCHASE_PAYABLE_PAYMENT", voucher_date=date(2026, 4, 6),
            total_amount=Decimal("500000.00"), payment_mode="BANK", company_bank_account_id=1,
        ),
        office_id=1,
    )
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="VEHICLE_LOAN_RECEIPT", voucher_date=date(2026, 4, 7),
            total_amount=Decimal("2000000.00"), payment_mode="PAYABLE",
        ),
        office_id=1,
    )
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="LOAN_EMI_REPAYMENT", voucher_date=date(2026, 5, 1),
            total_amount=Decimal("55000.00"),
            principal_amount=Decimal("40000.00"),
            interest_amount=Decimal("15000.00"),
            payment_mode="BANK", company_bank_account_id=1,
        ),
        office_id=1,
    )
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="VEHICLE_DEPRECIATION", voucher_date=date(2026, 5, 31),
            total_amount=Decimal("25000.00"),
        ),
        office_id=1,
    )
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="VEHICLE_INSURANCE", voucher_date=date(2026, 4, 15),
            total_amount=Decimal("30000.00"), payment_mode="BANK", company_bank_account_id=1,
        ),
        office_id=1,
    )
    await fleet_service.post_company_vehicle_accounting_entry(
        db, veh.id,
        CompanyVehicleAccountingCreate(
            entry_type="VEHICLE_REPAIR", voucher_date=date(2026, 5, 20),
            total_amount=Decimal("8000.00"), payment_mode="BANK", company_bank_account_id=1,
        ),
        office_id=1,
    )

    veh_sum = await fleet_service.get_company_vehicle_accounting_summary(
        db, veh.id, office_id=1, financial_year="2026-2027"
    )
    assert veh_sum.asset_gross_cost == Decimal("2500000.00")
    assert veh_sum.accumulated_depreciation == Decimal("25000.00")
    assert veh_sum.net_book_value == Decimal("2475000.00")
    assert veh_sum.purchase_payable_outstanding == Decimal("0.00")
    assert veh_sum.loan_outstanding == Decimal("1960000.00")
    assert veh_sum.total_interest_paid == Decimal("15000.00")
    assert veh_sum.total_insurance_cost == Decimal("30000.00")
    assert veh_sum.total_repair_cost == Decimal("8000.00")

    # 3. LR Booking for Own Company Truck -> auto-sets vehicle_source=COMPANY
    lr = await transport_service.create_lr(
        db,
        LRCreate(
            lr_number="DEL/26-27/0002",
            lr_date=date(2026, 6, 1),
            billing_customer_id=1,
            consigner_id=1,
            consignee_id=1,
            origin_location_id=1,
            destination_location_id=2,
            vehicle_source="COMPANY",
            vehicle_number="DL01AB1234",
            driver_id=driver.id,
            freight_amount=Decimal("70000.00"),
            issuing_office_id=1,
        ),
        office_id=1,
    )
    assert lr.company_vehicle_id == veh.id
    assert lr.driver_id == driver.id

    # Guard: Hire Challan MUST be blocked on Company Vehicle
    with pytest.raises(AppException) as hc_err:
        await transport_service.create_hire_challan(
            db,
            HireChallanCreate(
                challan_number="DEL-HC-ERR",
                challan_date=date(2026, 6, 1),
                lr_id=lr.id,
                vehicle_number="DL01AB1234",
                vendor_id=1,
                from_location="Delhi",
                to_location="Mumbai",
                hire_rate=Decimal("48000.00"),
                issuing_office_id=1,
            ),
            office_id=1,
        )
    assert hc_err.value.error_code == "OWN_VEHICLE_USE_OTC"

    # 4. Create Own Truck Challan (OTC) with Market Hire Rate Benchmark = Rs 48,000
    voucher_count_before = len((await db.execute(select(Voucher))).scalars().all())
    otc = await transport_service.create_own_truck_challan(
        db,
        OwnTruckChallanCreate(
            otc_date=date(2026, 6, 1),
            lr_id=lr.id,
            company_vehicle_id=veh.id,
            vehicle_number="DL01AB1234",
            driver_id=driver.id,
            from_location="Delhi",
            to_location="Mumbai",
            opening_odometer_km=100000,
            market_hire_benchmark=Decimal("48000.00"),
            benchmark_notes="Market benchmark quote Delhi-Mumbai",
        ),
        office_id=1,
    )
    assert otc.financial_year == "2026-2027"
    assert otc.market_hire_benchmark == Decimal("48000.00")
    voucher_count_after_otc = len((await db.execute(select(Voucher))).scalars().all())
    # Benchmark must NOT create any accounting voucher or vendor payable!
    assert voucher_count_after_otc == voucher_count_before

    # 5. ATD (Advance to Driver Payment Voucher) = Rs 15,000 — must follow SeriesMaster prefix & postfix
    from app.tenant_db.models import SeriesMaster
    from app.modules.settings.series_service import check_series_status
    adv_series = (
        await db.execute(
            select(SeriesMaster).where(
                SeriesMaster.document_type == "TRIP_ADVANCE",
                SeriesMaster.issuing_office_id == 1,
            )
        )
    ).scalar_one()
    adv_series.suffix = "/26-27"
    await db.flush()

    atd = await fleet_service.create_trip_advance(
        db,
        TripAdvanceCreate(
            advance_date=date(2026, 6, 1),
            transaction_type="BANK_PAYMENT",
            payment_type="TRIP_ADVANCE",
            voucher_type="PAYMENT_ATD",
            advance_amount=Decimal("15000.00"),
            payment_mode="BANK_TRANSFER",
            vehicle_number="DL01AB1234",
            lr_id=lr.id,
            own_truck_challan_id=otc.id,
            driver_id=driver.id,
            company_bank_account_id=1,
            issuing_office_id=1,
        ),
        office_id=1,
    )
    assert atd.advance_number == "DEL-ADV-0001/26-27"
    atd_status = await check_series_status(db, "PAYMENT_ATD", issuing_office_id=1)
    assert atd_status["next_number_formatted"] == "DEL-ADV-0002/26-27"
    atd_v = await db.get(Voucher, atd.voucher_id)
    assert atd_v is not None
    assert atd_v.voucher_type == "PAYMENT_ATD"
    assert atd_v.company_vehicle_id == veh.id
    assert atd_v.financial_year == "2026-2027"
    assert atd.otc_number == otc.otc_number

    # Verify Trip Expense Step 4 OTC Context loads the ATD advance automatically
    otc_ctx = await fleet_service.get_trip_context_by_otc(db, otc.id)
    assert otc_ctx.challan_number == otc.otc_number
    assert otc_ctx.total_advance_amount == Decimal("15000.00")
    assert len(otc_ctx.advances) == 1
    assert otc_ctx.advances[0].id == atd.id

    # Guard: Unlinked trip expense (no LR/OTC/HC) must be blocked
    with pytest.raises(AppException) as unlinked_err:
        await fleet_service.create_trip_expense(
            db,
            TripExpenseCreate(
                expense_date=date(2026, 6, 2),
                vehicle_number="DL01AB1234",
                expense_category="DIESEL",
                amount=Decimal("5000.00"),
                payment_mode="CASH",
            ),
            office_id=1,
        )
    assert unlinked_err.value.error_code == "UNLINKED_EXPENSE"

    # 6. Post Trip Expenses (Driver-Paid = 14,500; Company Direct = 5,000; Total = 19,500)
    await fleet_service.create_trip_expense(
        db,
        TripExpenseCreate(
            expense_date=date(2026, 6, 2),
            vehicle_number="DL01AB1234",
            lr_id=lr.id, own_truck_challan_id=otc.id, driver_id=driver.id,
            expense_category="DIESEL", amount=Decimal("12000.00"),
            payment_mode="CASH", paid_by="DRIVER", issuing_office_id=1,
        ),
        office_id=1,
    )
    await fleet_service.create_trip_expense(
        db,
        TripExpenseCreate(
            expense_date=date(2026, 6, 3),
            vehicle_number="DL01AB1234",
            lr_id=lr.id, own_truck_challan_id=otc.id, driver_id=driver.id,
            expense_category="DRIVER_ALLOWANCE", amount=Decimal("2000.00"),
            payment_mode="CASH", paid_by="DRIVER", issuing_office_id=1,
        ),
        office_id=1,
    )
    await fleet_service.create_trip_expense(
        db,
        TripExpenseCreate(
            expense_date=date(2026, 6, 3),
            vehicle_number="DL01AB1234",
            lr_id=lr.id, own_truck_challan_id=otc.id, driver_id=driver.id,
            expense_category="PARKING", amount=Decimal("500.00"),
            payment_mode="CASH", paid_by="DRIVER", issuing_office_id=1,
        ),
        office_id=1,
    )
    await fleet_service.create_trip_expense(
        db,
        TripExpenseCreate(
            expense_date=date(2026, 6, 3),
            vehicle_number="DL01AB1234",
            lr_id=lr.id, own_truck_challan_id=otc.id, driver_id=driver.id,
            expense_category="TOLL", amount=Decimal("3500.00"),
            payment_mode="FASTAG", paid_by="COMPANY", issuing_office_id=1,
        ),
        office_id=1,
    )
    await fleet_service.create_trip_expense(
        db,
        TripExpenseCreate(
            expense_date=date(2026, 6, 4),
            vehicle_number="DL01AB1234",
            lr_id=lr.id, own_truck_challan_id=otc.id, driver_id=driver.id,
            expense_category="LOADING_UNLOADING", amount=Decimal("1500.00"),
            payment_mode="BANK", paid_by="COMPANY", issuing_office_id=1,
        ),
        office_id=1,
    )

    # Guard: Premature Closure blocked before Customer Billing & Driver Settlement
    with pytest.raises(AppException) as close_err:
        await transport_service.close_own_truck_challan(
            db, otc.id, OwnTruckChallanCloseRequest()
        )
    assert close_err.value.error_code == "PREMATURE_CLOSURE_BLOCKED"

    # 7. Customer Billing (Transport Invoice = Rs 70,000)
    await accounts_service.create_transport_invoice_from_lr(
        db,
        TransportInvoiceCreate(
            lr_id=lr.id, invoice_date=date(2026, 6, 5), freight_amount=Decimal("70000.00")
        ),
        office_id=1,
    )

    # 8. Driver Settlement Preview & Voucher (Advance 15,000 vs Driver Expenses 14,500 -> Refund Rs 500)
    prev = await fleet_service.preview_driver_settlement(db, driver.id, own_truck_challan_id=otc.id, office_id=1)
    assert prev.total_advance == Decimal("15000.00")
    assert prev.total_driver_expenses == Decimal("14500.00")
    assert prev.suggested_refund_received == Decimal("500.00")

    ds = await fleet_service.create_driver_settlement(
        db,
        DriverSettlementCreate(
            settlement_date=date(2026, 6, 6),
            driver_id=driver.id,
            own_truck_challan_id=otc.id,
            lr_id=lr.id,
            refund_received_amount=Decimal("500.00"),
            payment_mode="CASH",
        ),
        office_id=1,
    )
    assert ds.outstanding_after_settlement == Decimal("0.00")

    # Verify Driver Ledger Report shows settled 0.00 closing balance
    drv_rep = await fleet_service.get_driver_ledger_report(
        db, driver_id=driver.id, financial_year="2026-2027", office_id=1
    )
    assert len(drv_rep.items) == 1
    d_row = drv_rep.items[0]
    assert d_row.advances_paid == Decimal("15000.00")
    assert d_row.expenses_adjusted == Decimal("14500.00")
    assert d_row.refunds_received == Decimal("500.00")
    assert d_row.closing_balance == Decimal("0.00")

    # 9. Deliver LR & Close Own Truck Challan + LR cleanly
    lr.status = LRStatus.DELIVERED
    await db.flush()
    closed_otc = await transport_service.close_own_truck_challan(
        db,
        otc.id,
        OwnTruckChallanCloseRequest(closing_odometer_km=101200, closure_remarks="All settled"),
    )
    assert closed_otc.status == OwnTruckChallanStatus.CLOSED.value
    await db.refresh(lr)
    assert lr.status == LRStatus.CLOSED

    # 10. Truck-Wise P&L Report Accuracy Check (no duplicate trip expenses from purchase/loan principal/benchmark)
    pnl = await fleet_service.get_truck_pnl(
        db, vehicle_number="DL01AB1234", financial_year="2026-27", office_id=1
    )
    assert len(pnl.vehicles) == 1
    v_pnl = pnl.vehicles[0]
    assert v_pnl.total_revenue == Decimal("70000.00")
    assert v_pnl.fuel_cost == Decimal("12000.00")
    assert v_pnl.toll_cost == Decimal("3500.00")
    assert v_pnl.driver_cost == Decimal("2000.00")
    assert v_pnl.loading_unloading_cost == Decimal("1500.00")
    assert v_pnl.other_cost == Decimal("500.00")
    assert v_pnl.maintenance_cost == Decimal("8000.00")
    assert v_pnl.insurance_cost == Decimal("30000.00")
    assert v_pnl.depreciation_cost == Decimal("25000.00")
    assert v_pnl.loan_interest_cost == Decimal("15000.00")
    assert v_pnl.hire_cost == Decimal("0.00")
    # Total Operating & Ownership = 12000+3500+2000+1500+500+8000+30000+25000+15000 = 97,500
    assert v_pnl.total_operating_cost == Decimal("97500.00")
    assert v_pnl.net_profit == Decimal("-27500.00")
    assert v_pnl.market_hire_benchmark_total == Decimal("48000.00")

    # 11. Trip/LR Profitability & Market Benchmark Comparison
    prof = await fleet_service.get_trip_profitability_report(
        db, vehicle_number="DL01AB1234", financial_year="2026-2027", office_id=1
    )
    assert prof.total_trips == 1
    t_row = prof.items[0]
    assert t_row.customer_freight_revenue == Decimal("70000.00")
    assert t_row.actual_trip_cost == Decimal("19500.00")
    assert t_row.actual_trip_profit == Decimal("50500.00")
    assert t_row.saved_market_hire_rate == Decimal("48000.00")
    assert t_row.benchmark_profit == Decimal("22000.00")
    assert t_row.own_vs_market_difference == Decimal("28500.00")

    # 12. Verify get_all_lrs / get_all_jobs / response builders handle raiseload("*") & empty LRs cleanly
    from app.modules.transport.router import _build_lr_response, _build_hire_challan_response, _build_job_response
    from app.modules.transport.schemas import JobCreate
    empty_job = await transport_service.create_job(
        db,
        JobCreate(
            job_date=date(2026, 6, 1),
            consigner_id=1, consignee_id=1, origin_location_id=1, destination_location_id=2,
            billing_client_id=1, issuing_office_id=1,
        ),
        office_id=1,
    )
    all_jobs = await transport_service.get_all_jobs(db, office_id=1)
    assert len(all_jobs) >= 1
    built_jobs = [_build_job_response(j) for j in all_jobs]
    assert any(bj.id == empty_job.id and bj.own_truck_challan_id is None for bj in built_jobs)
    all_lrs = await transport_service.get_all_lrs(db, office_id=1)
    assert len(all_lrs) >= 1
    built_lrs = [_build_lr_response(item) for item in all_lrs]
    assert any(b.own_truck_challan_id == otc.id and b.otc_number == otc.otc_number for b in built_lrs)
    all_hcs = await transport_service.get_all_hire_challans(db, office_id=1)
    built_hcs = [_build_hire_challan_response(item) for item in all_hcs]
    assert isinstance(built_hcs, list)

    # 13. Overall Double-Entry Trial Balance Check
    await _assert_trial_balance_zero_diff(db)


@pytest.mark.asyncio
async def test_hire_challan_tds_separate_ledger_entries_indian_as(e2e_session: AsyncSession):
    """
    Verify Indian Accounting Standards TDS ledger separation when booking a Hire Challan with TDS:
      Hire Rate ₹50,000 + 2% TDS (₹1,000) -> Net Payable ₹49,000:
      1) GL LedgerEntry posts 4 lines:
         - Dr Truck Hire Expense ₹50,000
         - Cr Vendor (Gross) ₹50,000
         - Dr Vendor (TDS Deducted u/s 194C) ₹1,000
         - Cr TDS Payable u/s 194C ₹1,000
      2) Vendor Account Ledger (Reports -> Ledger) shows Cr ₹50,000 & separate Dr ₹1,000 = ₹49,000 CR
      3) Vendor Master Ledger summary & statement show Gross Credit ₹50,000 & separate TDS_DEDUCTION Debit ₹1,000 = ₹49,000 CR
      4) BTH Payment settles ₹49,000 leaving Vendor ₹0.00 and Trial Balance balanced.
    """
    db = e2e_session

    lr = await transport_service.create_lr(
        db,
        LRCreate(
            lr_number="DEL/26-27/0099",
            lr_date=date(2026, 6, 15),
            billing_customer_id=1,
            consigner_id=1,
            consignee_id=1,
            origin_location_id=1,
            destination_location_id=2,
            vehicle_source="MARKET",
            vehicle_number="MH04TDS999",
            freight_amount=Decimal("65000.00"),
            issuing_office_id=1,
        ),
        office_id=1,
    )

    hc = await transport_service.create_hire_challan(
        db,
        HireChallanCreate(
            challan_number="HC-2026-TDS1",
            challan_date=date(2026, 6, 15),
            lr_id=lr.id,
            vehicle_number="MH04TDS999",
            vendor_id=1,
            from_location="Delhi",
            to_location="Mumbai",
            hire_rate=Decimal("50000.00"),
            tds_rate=Decimal("2.00"),
            tds_amount=Decimal("1000.00"),
            advance_amount=Decimal("0.00"),
            issuing_office_id=1,
        ),
        office_id=1,
    )
    assert hc.tds_amount == Decimal("1000.00")
    assert hc.net_payable_amount == Decimal("49000.00")
    assert hc.voucher_id is not None

    # 1. Verify GL Voucher LedgerEntry separation (4 rows)
    v_entries = (
        await db.execute(select(LedgerEntry).where(LedgerEntry.voucher_id == hc.voucher_id))
    ).scalars().all()
    assert len(v_entries) == 4
    vendor = await db.get(Vendor, 1)
    v_acc = await master_ledger_service.get_or_create_party_account(
        db, "VENDOR", vendor.id, vendor.name, vendor.pan, office_id=1
    )

    vendor_cr = next(e for e in v_entries if e.account_id == v_acc.id and e.credit_amount > 0)
    vendor_tds_dr = next(e for e in v_entries if e.account_id == v_acc.id and e.debit_amount > 0)
    assert vendor_cr.credit_amount == Decimal("50000.00")
    assert vendor_tds_dr.debit_amount == Decimal("1000.00")
    assert "TDS" in vendor_tds_dr.narration

    # 2. Verify Vendor Account Ledger statement shows separate Cr 50,000 and Dr 1,000 rows
    gl_ledger = await reports_service.get_account_ledger(db, v_acc.id, office_id=1)
    hc_rows = [t for t in gl_ledger.transactions if t.voucher_id == hc.voucher_id]
    assert len(hc_rows) == 2
    assert any(r.credit_amount == Decimal("50000.00") for r in hc_rows)
    assert any(r.debit_amount == Decimal("1000.00") for r in hc_rows)
    assert gl_ledger.closing_balance == Decimal("49000.00")
    assert gl_ledger.closing_balance_type == "CR"

    # 3. Verify Master Ledger -> Vendors summary & detail show separate TDS_DEDUCTION row
    v_summary = await master_ledger_service.list_vendor_ledgers(db, office_id=1)
    vl = next(x for x in v_summary if x.id == 1)
    assert vl.total_credit == Decimal("50000.00")
    assert vl.total_debit == Decimal("1000.00")
    assert vl.outstanding_payable == Decimal("49000.00")
    assert vl.balance_type == "CR"

    v_detail = await master_ledger_service.get_vendor_ledger_detail(db, 1, office_id=1)
    tds_txs = [t for t in v_detail.transactions if t.voucher_type == "TDS_DEDUCTION"]
    hc_txs = [t for t in v_detail.transactions if t.voucher_type == "HIRE_CHALLAN"]
    assert len(hc_txs) == 1 and hc_txs[0].credit_amount == Decimal("50000.00")
    assert len(tds_txs) == 1 and tds_txs[0].debit_amount == Decimal("1000.00")
    assert v_detail.closing_balance == Decimal("49000.00")
    assert v_detail.closing_balance_type == "CR"

    # 4. Settle Net Balance ₹49,000 via BTH & verify zero balance
    bth = await accounts_service.create_bth_payment(
        db,
        BTHPaymentCreate(
            hire_challan_id=hc.id,
            voucher_date=date(2026, 6, 16),
            amount=Decimal("49000.00"),
            payment_mode="BANK",
            bank_account_id=1,
        ),
        office_id=1,
    )
    assert bth.net_amount == Decimal("49000.00")
    gl_after = await reports_service.get_account_ledger(db, v_acc.id, office_id=1)
    assert gl_after.closing_balance == Decimal("0.00")
    v_detail_after = await master_ledger_service.get_vendor_ledger_detail(db, 1, office_id=1)
    assert v_detail_after.closing_balance == Decimal("0.00")
    await _assert_trial_balance_zero_diff(db)

