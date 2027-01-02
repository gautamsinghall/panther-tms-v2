from datetime import date
from decimal import Decimal
import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.modules.accounts import service as accounts_service
from app.modules.accounts.schemas import (
    CreditDebitNoteCreate,
    GeneralInvoiceCreate,
    GeneralInvoiceItemCreate,
    PurchaseBillCreate,
    PurchaseBillItemCreate,
    PurchasePaymentCreate,
)
from app.modules.misc import schemas as misc_schemas, service as misc_service
from app.modules.reports import service as reports_service
from app.modules.statements import service as statements_service
from app.tenant_db.base import TenantBase
from app.tenant_db.models import (
    Account,
    BillingClient,
    Branch,
    SeriesMaster,
    TaxCategory,
    Vendor,
)


@pytest.fixture
async def compliance_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with sm() as session:
        session.add(Branch(id=1, name="Mumbai HQ", code="MUM", state="Maharashtra", is_head_office=True, is_active=True))
        session.add(BillingClient(id=1, name="Acme Logistics", gstin="27AAACA1234A1Z5", state="Maharashtra", is_active=True))
        session.add(Vendor(id=1, name="Landlord NoPAN", pan=None, state="Maharashtra", issuing_office_id=1, is_active=True))
        session.add(TaxCategory(id=1, name="GST 18%", code="GST_18", cgst_rate=Decimal("9.00"), sgst_rate=Decimal("9.00"), igst_rate=Decimal("18.00"), is_active=True))
        session.add_all([
            SeriesMaster(id=1, document_type="GENERAL_INVOICE", prefix="GI-2026-", starting_number=1, current_number=0, financial_year="2026-2027", series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True),
            SeriesMaster(id=2, document_type="NORMAL_PURCHASE", prefix="NP-2026-", starting_number=1, current_number=0, financial_year="2026-2027", series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True),
            SeriesMaster(id=3, document_type="GENERAL_PURCHASE", prefix="GP-2026-", starting_number=1, current_number=0, financial_year="2026-2027", series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True),
            SeriesMaster(id=4, document_type="CREDIT_NOTE", prefix="CN-2026-", starting_number=1, current_number=0, financial_year="2026-2027", series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True),
            SeriesMaster(id=5, document_type="DEBIT_NOTE", prefix="DN-2026-", starting_number=1, current_number=0, financial_year="2026-2027", series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True),
            SeriesMaster(id=6, document_type="PAYMENT_VOUCHER", prefix="PV-2026-", starting_number=1, current_number=0, financial_year="2026-2027", series_mode="AUTOMATIC", issuing_office_id=1, is_default=True, is_active=True),
        ])
        await session.commit()
        await accounts_service.ensure_standard_accounts(session, office_id=1)
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_gst_output_and_input_compliance(compliance_session: AsyncSession):
    session = compliance_session

    # 1. Sales Invoice (10,000 + 18% GST = 11,800) minus Sales Credit Note (2,000 + 18% = 2,360)
    gi = await accounts_service.create_general_invoice(
        session,
        GeneralInvoiceCreate(
            billing_client_id=1,
            voucher_date=date(2026, 5, 10),
            items=[GeneralInvoiceItemCreate(description="Freight service", rate=Decimal("10000.00"), tax_category_id=1)],
        ),
        office_id=1,
    )
    await accounts_service.create_credit_debit_note(
        session,
        CreditDebitNoteCreate(
            note_type="CREDIT_NOTE",
            note_category="SALES_CREDIT_NOTE",
            voucher_date=date(2026, 5, 12),
            is_gst_note=True,
            party_type="CUSTOMER",
            billing_client_id=1,
            against_voucher_id=gi.id,
            place_of_supply="Maharashtra",
            total_taxable_amount=Decimal("2000.00"),
            tax_rate=Decimal("18.00"),
            tax_amount=Decimal("360.00"),
            net_amount=Decimal("2360.00"),
        ),
        office_id=1,
    )
    # Purchase Debit Note must NOT appear in GST Output
    await accounts_service.create_credit_debit_note(
        session,
        CreditDebitNoteCreate(
            note_type="DEBIT_NOTE",
            note_category="PURCHASE_DEBIT_NOTE",
            voucher_date=date(2026, 5, 13),
            is_gst_note=True,
            party_type="VENDOR",
            vendor_id=1,
            place_of_supply="Maharashtra",
            total_taxable_amount=Decimal("1000.00"),
            tax_rate=Decimal("18.00"),
            tax_amount=Decimal("180.00"),
            net_amount=Decimal("1180.00"),
        ),
        office_id=1,
    )

    gsto = await statements_service.get_gst_output(session, office_id=1)
    assert gsto.total_taxable == Decimal("8000.00")
    assert gsto.total_tax == Decimal("1440.00")
    assert gsto.total_invoice_value == Decimal("9440.00")
    assert all(r.invoice_type != "DEBIT_NOTE" for r in gsto.records)

    # 2. GST Input excludes Blocked u/s 17(5), flags RCM, and subtracts Purchase Debit Note
    await accounts_service.create_purchase_bill(
        session,
        PurchaseBillCreate(
            vendor_id=1,
            purchase_category="SPARES",
            purchase_type="NORMAL_PURCHASE",
            voucher_date=date(2026, 5, 14),
            bill_number="ELIG-1",
            gst_treatment="FCM",
            itc_eligibility="ELIGIBLE",
            place_of_supply="Maharashtra",
            items=[PurchaseBillItemCreate(description="Spares", rate=Decimal("5000.00"), tax_category_id=1)],
        ),
        office_id=1,
    )
    await accounts_service.create_purchase_bill(
        session,
        PurchaseBillCreate(
            vendor_id=1,
            purchase_category="OFFICE_ADMIN",
            purchase_type="GENERAL_PURCHASE",
            voucher_date=date(2026, 5, 14),
            bill_number="BLK-1",
            gst_treatment="FCM",
            itc_eligibility="INELIGIBLE",
            place_of_supply="Maharashtra",
            items=[PurchaseBillItemCreate(description="Catering", rate=Decimal("3000.00"), tax_category_id=1)],
        ),
        office_id=1,
    )

    gsti = await statements_service.get_gst_input(session, office_id=1)
    # Eligible 900.00 minus Purchase Debit Note 180.00 = 720.00 (Blocked 540.00 excluded!)
    assert gsti.total_itc_eligible == Decimal("720.00")
    blk_row = next(r for r in gsti.records if r.reference_number == "BLK-1")
    assert blk_row.itc_eligible is False


@pytest.mark.asyncio
async def test_tds_194i_206aa_double_deduction_and_charge_head_mapping(compliance_session: AsyncSession):
    session = compliance_session

    # 1. Rent bill to vendor with NO PAN + tds_section=194I => Sec 206AA 20% -> ACC_RENT_EXP & ACC_TDS_PAYABLE_194I
    rent_bill = await accounts_service.create_purchase_bill(
        session,
        PurchaseBillCreate(
            vendor_id=1,
            purchase_category="RENT",
            purchase_type="GENERAL_PURCHASE",
            voucher_date=date(2026, 5, 15),
            bill_number="RENT-01",
            gst_treatment="EXEMPT",
            tds_section="194I",
            items=[PurchaseBillItemCreate(description="Godown Rent", rate=Decimal("10000.00"))],
        ),
        office_id=1,
    )
    entry_codes = {e.account.code: (e.debit_amount, e.credit_amount) for e in rent_bill.ledger_entries}
    assert entry_codes["ACC_RENT_EXP"] == (Decimal("10000.00"), Decimal("0.00"))
    assert entry_codes["ACC_TDS_PAYABLE_194I"] == (Decimal("0.00"), Decimal("2000.00"))

    # 2. Prevent deducting TDS again on payment against this bill
    with pytest.raises(HTTPException) as exc:
        await accounts_service.create_payment_against_purchase(
            session,
            rent_bill.id,
            PurchasePaymentCreate(amount=Decimal("7000.00"), tds_amount=Decimal("1000.00"), payment_mode="CASH"),
            office_id=1,
        )
    assert exc.value.status_code == 400

    # 3. Charge Head must reject Balance Sheet account and split mapped Income account on General Invoice
    cash_acc = (await session.execute(select(Account).where(Account.code == "ACC_CASH", Account.issuing_office_id == 1))).scalar_one()
    with pytest.raises(HTTPException) as ch_exc:
        await misc_service.create_charge_head(
            session,
            misc_schemas.ChargeHeadCreate(name="Bad Cash Charge", code="BAD_CASH", account_id=cash_acc.id),
            office_id=1,
        )
    assert ch_exc.value.status_code == 400

    wh_acc = (await session.execute(select(Account).where(Account.code == "ACC_WAREHOUSE_REV", Account.issuing_office_id == 1))).scalar_one()
    ch_wh = await misc_service.create_charge_head(
        session,
        misc_schemas.ChargeHeadCreate(name="Storage Fee", code="WH_FEE", account_id=wh_acc.id),
        office_id=1,
    )
    gi = await accounts_service.create_general_invoice(
        session,
        GeneralInvoiceCreate(
            billing_client_id=1,
            voucher_date=date(2026, 5, 16),
            gst_treatment="EXEMPT",
            items=[GeneralInvoiceItemCreate(charge_head_id=ch_wh.id, description="Godown Storage", rate=Decimal("4000.00"))],
        ),
        office_id=1,
    )
    assert any(e.account.code == "ACC_WAREHOUSE_REV" and e.credit_amount == Decimal("4000.00") for e in gi.ledger_entries)

    # 4. Missing standard account code raises 500 instead of arbitrary .limit(1) fallback
    with pytest.raises(HTTPException) as fb_exc:
        await accounts_service.get_fallback_account_id(session, "ACC_NON_EXISTENT_CODE", "TAX", office_id=1)
    assert fb_exc.value.status_code == 500


@pytest.mark.asyncio
async def test_balance_sheet_prior_fy_cutover_warning(compliance_session: AsyncSession):
    session = compliance_session

    # Post revenue in FY 2025-2026 and check Balance Sheet in FY 2026-2027 without closing snapshot
    await accounts_service.create_general_invoice(
        session,
        GeneralInvoiceCreate(
            billing_client_id=1,
            voucher_date=date(2026, 3, 20),  # Prior FY 2025-2026
            gst_treatment="EXEMPT",
            items=[GeneralInvoiceItemCreate(description="Prior FY service", rate=Decimal("5000.00"))],
        ),
        office_id=1,
    )
    bs = await reports_service.get_balance_sheet(session, as_of_date=date(2026, 5, 20), office_id=1)
    assert bs.is_balanced is True
    assert bs.financial_year == "2026-2027"
    assert bs.fy_cutover_warning is not None


@pytest.mark.asyncio
async def test_driver_salary_ledgers_seeded_and_account_group_metadata(compliance_session: AsyncSession):
    from app.modules.misc import schemas as misc_schemas, service as misc_service

    session = compliance_session
    await accounts_service.ensure_standard_accounts(session, office_id=1)

    accounts = await misc_service.get_accounts(session, office_id=1)
    by_code = {a.code: a for a in accounts}

    assert by_code["ACC_DRIVER_SALARY_EXP"].group.code == "EXP_DIRECT"
    assert by_code["ACC_DRIVER_SALARY_EXP"].subgroup.code == "EXP_DRIVER_SALARY"
    assert by_code["ACC_STAFF_SALARY_EXP"].group.code == "EXP_INDIRECT"
    assert by_code["ACC_STAFF_SALARY_EXP"].subgroup.code == "EXP_SALARIES"
    assert by_code["ACC_DRIVER_SALARY_PAYABLE"].group.code == "CL"
    assert by_code["ACC_DRIVER_SALARY_PAYABLE"].subgroup.code == "CL_OUTSTANDING_EXP"

    # Verify custom direct-expense ledger without "EXP" keyword exposes group/primary metadata
    await misc_service.create_account(
        session,
        misc_schemas.AccountCreate(
            name="Driver Trip Allowance",
            code="DRVSAL",
            group_id=by_code["ACC_DRIVER_SALARY_EXP"].group_id,
        ),
        office_id=1,
    )
    refreshed = {a.code: a for a in await misc_service.get_accounts(session, office_id=1)}
    custom = refreshed["DRVSAL"]
    assert custom.group is not None and custom.group.code == "EXP_DIRECT"
    assert custom.group.primary_group is not None and custom.group.primary_group.code == "EXPENSE"
