import pytest
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from app.tenant_db.models import (
    TenantBase,
    Branch,
    SeriesMaster,
    BillingClient,
    Consigner,
    Consignee,
    LR,
    LRStatus,
    Location,
    TaxCategory,
    ChargeHead,
    Voucher,
    VoucherType,
    BillAllocation,
    LedgerEntry,
)
from app.modules.accounts import service as accounts_service, master_ledger_service
from app.modules.accounts.schemas import (
    TransportInvoiceCreate,
    ReceiptAgainstInvoiceCreate,
    VoidVoucherRequest,
)
from app.modules.transport_reports import service as reports_service
from app.modules.statements import service as statements_service


@pytest.fixture
async def e2e_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        # 1. Issuing Branch in Maharashtra
        branch_ho = Branch(
            id=1,
            code="MH-HO",
            name="Mumbai Central Office",
            city="Mumbai",
            state="Maharashtra",
            gstin="27AAACP0123M1Z1",
            is_head_office=True,
            is_active=True,
        )
        session.add(branch_ho)

        # Document Series Masters for Auto-numbering
        series_ti = SeriesMaster(
            id=1,
            document_type="TRANSPORT_INVOICE",
            prefix="TI-2026-",
            suffix="",
            starting_number=1,
            current_number=0,
            financial_year="2026-2027",
            series_mode="AUTOMATIC",
            series_name="Default Transport Invoice Series",
            issuing_office_id=1,
            is_default=True,
            is_active=True,
        )
        series_rcpt = SeriesMaster(
            id=2,
            document_type="RECEIPT_VOUCHER",
            prefix="RCPT-2026-",
            suffix="",
            starting_number=1,
            current_number=0,
            financial_year="2026-2027",
            series_mode="AUTOMATIC",
            series_name="Default Receipt Voucher Series",
            issuing_office_id=1,
            is_default=True,
            is_active=True,
        )
        session.add_all([series_ti, series_rcpt])

        # 2. Tax Categories: GST 12% (FCM), GST 5% (GTA RCM), Exempt
        tc_12 = TaxCategory(
            id=1,
            name="GST 12% (Forward Charge)",
            code="GST_12",
            igst_rate=Decimal("12.00"),
            cgst_rate=Decimal("6.00"),
            sgst_rate=Decimal("6.00"),
            is_rcm=False,
            is_active=True,
        )
        tc_rcm = TaxCategory(
            id=2,
            name="GST 5% (GTA RCM)",
            code="GTA_RCM_5",
            igst_rate=Decimal("5.00"),
            cgst_rate=Decimal("2.50"),
            sgst_rate=Decimal("2.50"),
            is_rcm=True,
            is_active=True,
        )
        tc_exempt = TaxCategory(
            id=3,
            name="GST Exempt (Agri/Food Grain)",
            code="EXEMPT",
            igst_rate=Decimal("0.00"),
            cgst_rate=Decimal("0.00"),
            sgst_rate=Decimal("0.00"),
            is_rcm=False,
            is_active=True,
        )
        session.add_all([tc_12, tc_rcm, tc_exempt])

        # 3. Billing Clients:
        # Client A: Intra-state (Maharashtra)
        client_intra = BillingClient(
            id=1,
            code="BC-MUMBAI-01",
            name="Tata Steel Logistics Ltd",
            company_name="Tata Steel Ltd",
            gstin="27AABCT1332L1Z4",
            state="Maharashtra",
            credit_period_days=30,
            issuing_office_id=1,
            is_active=True,
        )
        # Client B: Inter-state (Gujarat)
        client_inter = BillingClient(
            id=2,
            code="BC-GUJ-02",
            name="Adani Ports & SEZ Ltd",
            company_name="Adani Logistics",
            gstin="24AAACA0001A1Z8",
            state="Gujarat",
            credit_period_days=45,
            issuing_office_id=1,
            is_active=True,
        )
        session.add_all([client_intra, client_inter])

        # 4. Consigner & Consignee
        consigner = Consigner(
            id=1,
            name="Tata Steel Stockyard",
            gstin="27AABCT1332L1Z4",
            state="Maharashtra",
            city="Mumbai",
            is_active=True,
        )
        consignee_pune = Consignee(
            id=1,
            name="Automotive Stampings Pune",
            gstin="27AABCA9999P1Z2",
            state="Maharashtra",
            city="Pune",
            is_active=True,
        )
        consignee_surat = Consignee(
            id=2,
            name="Hazira Port Plant",
            gstin="24AAACA0001A1Z8",
            state="Gujarat",
            city="Surat",
            is_active=True,
        )
        session.add_all([consigner, consignee_pune, consignee_surat])

        # 5. Consignment LRs
        # LR 1: Intra-state delivery (Mumbai -> Pune)
        lr1 = LR(
            id=1,
            lr_number="LR-2026-0001",
            lr_date=date(2026, 4, 10),
            consigner_id=1,
            consignee_id=1,
            billing_customer_id=1,
            vehicle_number="MH-04-GP-1234",
            package_count=50,
            chargeable_weight_mt=Decimal("20.00"),
            freight_rate=Decimal("2000.00"),
            freight_amount=Decimal("40000.00"),
            loading_charges=Decimal("1500.00"),
            unloading_charges=Decimal("1000.00"),
            other_charges=Decimal("500.00"),
            total_freight_amount=Decimal("43000.00"),
            status=LRStatus.POD_VERIFIED.value,
            issuing_office_id=1,
            is_billed=False,
        )
        # LR 2: Inter-state delivery (Mumbai -> Surat)
        lr2 = LR(
            id=2,
            lr_number="LR-2026-0002",
            lr_date=date(2026, 4, 12),
            consigner_id=1,
            consignee_id=2,
            billing_customer_id=2,
            vehicle_number="GJ-05-XX-9876",
            package_count=100,
            chargeable_weight_mt=Decimal("25.00"),
            freight_rate=Decimal("2000.00"),
            freight_amount=Decimal("50000.00"),
            total_freight_amount=Decimal("50000.00"),
            status=LRStatus.POD_VERIFIED.value,
            issuing_office_id=1,
            is_billed=False,
        )
        # LR 3: GTA RCM delivery
        lr3 = LR(
            id=3,
            lr_number="LR-2026-0003",
            lr_date=date(2026, 4, 15),
            consigner_id=1,
            consignee_id=1,
            billing_customer_id=1,
            vehicle_number="MH-12-PQ-5555",
            package_count=40,
            chargeable_weight_mt=Decimal("15.00"),
            freight_rate=Decimal("2000.00"),
            freight_amount=Decimal("30000.00"),
            total_freight_amount=Decimal("30000.00"),
            status=LRStatus.POD_VERIFIED.value,
            issuing_office_id=1,
            is_billed=False,
        )
        session.add_all([lr1, lr2, lr3])
        await session.commit()

        # Seed standard accounting chart
        await accounts_service.ensure_standard_accounts(session)

        yield session


@pytest.mark.asyncio
async def test_intra_state_transport_invoice_fcm(e2e_session: AsyncSession):
    """
    Scenario 1: Intra-state Transport Invoice (Forward Charge 12%)
    Supplier: Maharashtra, Recipient: Maharashtra
    Base Freight: 40,000 + Loading: 1,500 + Detention: 2,500 - Discount: 1,000 = Taxable: 43,000
    Intra-state Tax: CGST 6% (2,580) + SGST 6% (2,580) = Total Tax: 5,160
    Total Net Receivable: 48,160.00
    Double-Entry:
      Debtor A/c Dr. 48,160
      Freight Revenue Cr. 43,000
      GST Output CGST Cr. 2,580
      GST Output SGST Cr. 2,580
    """
    session = e2e_session

    ti_create = TransportInvoiceCreate(
        lr_id=1,
        voucher_number="TI-2026-0001",
        voucher_date=date(2026, 4, 11),
        tax_category_id=1,  # 12%
        gst_treatment="FCM",
        place_of_supply="Maharashtra",
        basic_freight=Decimal("40000.00"),
        loading_charges=Decimal("1500.00"),
        unloading_charges=Decimal("0.00"),
        detention_charges=Decimal("2500.00"),
        other_charges=Decimal("0.00"),
        discount_amount=Decimal("1000.00"),
        narration="Freight for Steel Coils Mumbai to Pune",
    )

    voucher = await accounts_service.create_transport_invoice_from_lr(session, ti_create, office_id=1)

    assert voucher.voucher_number == "TI-2026-0001"
    assert voucher.voucher_type == VoucherType.TRANSPORT_INVOICE.value
    assert voucher.total_amount == Decimal("43000.00")  # 40k + 1.5k + 2.5k - 1k
    assert voucher.tax_amount == Decimal("5160.00")
    assert voucher.net_amount == Decimal("48160.00")
    assert voucher.balance_amount == Decimal("48160.00")
    assert voucher.paid_amount == Decimal("0.00")
    assert voucher.payment_status == "UNPAID"
    assert voucher.gst_treatment == "FCM"
    assert voucher.place_of_supply == "Maharashtra"

    # Verify Double-Entry Postings
    entries = voucher.ledger_entries
    assert len(entries) >= 4, f"Expected at least 4 ledger entries (Debtor, Revenue, CGST, SGST), got {len(entries)}"

    total_dr = sum(e.debit_amount for e in entries)
    total_cr = sum(e.credit_amount for e in entries)
    assert total_dr == total_cr == Decimal("48160.00"), f"Double entry unbalanced! Dr={total_dr}, Cr={total_cr}"

    # Verify specific debits & credits
    dr_entry = next(e for e in entries if e.debit_amount > 0)
    assert dr_entry.account_id == voucher.account_id
    assert dr_entry.debit_amount == Decimal("48160.00")

    cgst_cr = next(e for e in entries if "CGST" in (e.narration or ""))
    assert cgst_cr.credit_amount == Decimal("2580.00")

    sgst_cr = next(e for e in entries if "SGST" in (e.narration or ""))
    assert sgst_cr.credit_amount == Decimal("2580.00")

    # Verify LR is now marked as billed
    lr = (await session.execute(select(LR).where(LR.id == 1))).scalar_one()
    assert lr.is_billed is True


@pytest.mark.asyncio
async def test_inter_state_transport_invoice_and_bill_wise_receipts(e2e_session: AsyncSession):
    """
    Scenario 2: Inter-state Transport Invoice (Surat to Mumbai)
    Supplier: Maharashtra, Recipient: Gujarat (Adani Ports)
    Base Freight: 50,000. Tax 12% IGST: 6,000. Total Invoice: 56,000.
    Followed by:
    - Partial payment: 30,000 NEFT + 1,000 TDS u/s 194C = 31,000 settled -> Balance: 25,000
    - Full payment: Remaining 25,000 settled -> Balance: 0, status: PAID
    """
    session = e2e_session

    ti_create = TransportInvoiceCreate(
        lr_id=2,
        voucher_number="TI-2026-0002",
        voucher_date=date(2026, 4, 13),
        tax_category_id=1,  # 12%
        gst_treatment="FCM",
        place_of_supply="Gujarat",
        basic_freight=Decimal("50000.00"),
        narration="Container haulage Mumbai to Hazira",
    )

    invoice = await accounts_service.create_transport_invoice_from_lr(session, ti_create, office_id=1)

    assert invoice.net_amount == Decimal("56000.00")
    assert invoice.tax_amount == Decimal("6000.00")
    assert invoice.balance_amount == Decimal("56000.00")
    assert invoice.payment_status == "UNPAID"

    # Verify IGST posted
    igst_cr = next(e for e in invoice.ledger_entries if "IGST" in (e.narration or ""))
    assert igst_cr.credit_amount == Decimal("6000.00")

    # 1. Partial Payment with Sec 194C TDS deduction
    # Client pays 30,000 in bank, deducts 1,000 TDS
    rcpt1_data = ReceiptAgainstInvoiceCreate(
        invoice_id=invoice.id,
        amount=Decimal("30000.00"),
        tds_amount=Decimal("1000.00"),
        discount_amount=Decimal("0.00"),
        payment_mode="BANK",
        reference_number="NEFT-TATA-998877",
        narration="Partial payment received with 2% TDS on freight",
    )

    rcpt1 = await accounts_service.create_receipt_against_invoice(session, rcpt1_data, office_id=1)

    assert rcpt1.voucher_type == VoucherType.RECEIPT_VOUCHER.value
    assert rcpt1.net_amount == Decimal("31000.00")

    # Double-entry check for Receipt 1:
    # Dr. Bank: 30,000
    # Dr. TDS Receivable: 1,000
    # Cr. Debtor: 31,000
    r1_dr = sum(e.debit_amount for e in rcpt1.ledger_entries)
    r1_cr = sum(e.credit_amount for e in rcpt1.ledger_entries)
    assert r1_dr == r1_cr == Decimal("31000.00")

    bank_dr = next(e for e in rcpt1.ledger_entries if e.debit_amount == Decimal("30000.00"))
    assert bank_dr is not None

    tds_dr = next(e for e in rcpt1.ledger_entries if e.debit_amount == Decimal("1000.00"))
    assert "TDS" in tds_dr.narration

    debtor_cr = next(e for e in rcpt1.ledger_entries if e.credit_amount == Decimal("31000.00"))
    assert debtor_cr.account_id == invoice.account_id

    # Refresh invoice state
    inv_refreshed = await accounts_service.get_voucher_by_id(session, invoice.id)
    assert inv_refreshed.paid_amount == Decimal("31000.00")
    assert inv_refreshed.balance_amount == Decimal("25000.00")
    assert inv_refreshed.payment_status == "PARTIALLY_PAID"

    # 2. Final Payment: Settle remaining 25,000
    rcpt2_data = ReceiptAgainstInvoiceCreate(
        invoice_id=invoice.id,
        amount=Decimal("25000.00"),
        tds_amount=Decimal("0.00"),
        discount_amount=Decimal("0.00"),
        payment_mode="BANK",
        reference_number="NEFT-TATA-998899",
        narration="Final settlement of balance",
    )
    rcpt2 = await accounts_service.create_receipt_against_invoice(session, rcpt2_data, office_id=1)

    inv_final = await accounts_service.get_voucher_by_id(session, invoice.id)
    assert inv_final.paid_amount == Decimal("56000.00")
    assert inv_final.balance_amount == Decimal("0.00")
    assert inv_final.payment_status == "PAID"

    # Bill allocations recorded
    assert len(inv_final.bill_allocations) == 2


@pytest.mark.asyncio
async def test_gta_rcm_transport_invoice(e2e_session: AsyncSession):
    """
    Scenario 3: Goods Transport Agency under Reverse Charge Mechanism (GTA RCM 5%)
    Section 9(3) CGST Act: Tax is paid directly by the service recipient.
    GTA does NOT add tax to debtor receivable and does NOT credit output GST in books.
    Base Freight: 30,000. Net Receivable: 30,000.
    Double-Entry:
      Debtor Dr. 30,000
      Freight Revenue Cr. 30,000
    """
    session = e2e_session

    ti_create = TransportInvoiceCreate(
        lr_id=3,
        voucher_number="TI-2026-0003",
        voucher_date=date(2026, 4, 16),
        tax_category_id=2,  # GTA RCM 5%
        gst_treatment="RCM",
        basic_freight=Decimal("30000.00"),
        narration="GTA corridor consignment under RCM",
    )

    voucher = await accounts_service.create_transport_invoice_from_lr(session, ti_create, office_id=1)

    assert voucher.gst_treatment == "RCM"
    assert voucher.total_amount == Decimal("30000.00")
    assert voucher.tax_amount == Decimal("0.00")  # No tax added to customer bill
    assert voucher.net_amount == Decimal("30000.00")
    assert voucher.balance_amount == Decimal("30000.00")

    # Double entry check: Exactly 2 entries (Debtor Dr 30,000, Revenue Cr 30,000)
    entries = voucher.ledger_entries
    assert len(entries) == 2
    assert sum(e.debit_amount for e in entries) == sum(e.credit_amount for e in entries) == Decimal("30000.00")


@pytest.mark.asyncio
async def test_voiding_protection_and_reversal(e2e_session: AsyncSession):
    """
    Scenario 4: Voiding safety & Audit trail
    - Cannot void invoice with active receipts.
    - Voiding receipt restores invoice balance.
    - Voiding invoice restores LR to unbilled status.
    """
    session = e2e_session

    # Create new invoice
    lr = LR(
        id=4,
        lr_number="LR-2026-0004",
        lr_date=date(2026, 4, 18),
        consigner_id=1,
        consignee_id=1,
        billing_customer_id=1,
        vehicle_number="MH-04-AB-1111",
        freight_amount=Decimal("20000.00"),
        total_freight_amount=Decimal("20000.00"),
        status=LRStatus.POD_VERIFIED.value,
        issuing_office_id=1,
        is_billed=False,
    )
    session.add(lr)
    await session.commit()

    inv = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(lr_id=4, basic_freight=Decimal("20000.00")),
        office_id=1,
    )

    # Receive payment of 10,000
    rcpt = await accounts_service.create_receipt_against_invoice(
        session,
        ReceiptAgainstInvoiceCreate(invoice_id=inv.id, amount=Decimal("10000.00")),
        office_id=1,
    )

    # Try to void the invoice while receipt is active -> Must fail!
    with pytest.raises(Exception) as excinfo:
        await accounts_service.void_voucher(session, inv.id, VoidVoucherRequest(void_reason="Cancelled order"))
    assert "active receipts" in str(excinfo.value)

    # Void the receipt voucher first
    void_rcpt = await accounts_service.void_voucher(
        session, rcpt.id, VoidVoucherRequest(void_reason="Cheque bounced by bank")
    )
    assert void_rcpt.is_void is True

    # Invoice balance is restored
    inv_restored = await accounts_service.get_voucher_by_id(session, inv.id)
    assert inv_restored.paid_amount == Decimal("0.00")
    assert inv_restored.payment_status == "UNPAID"

    # Now void the invoice
    void_inv = await accounts_service.void_voucher(
        session, inv.id, VoidVoucherRequest(void_reason="Client cancelled consignment billing")
    )
    assert void_inv.is_void is True
    assert void_inv.payment_status == "VOID"

    # LR unbilled status is restored
    lr_restored = (await session.execute(select(LR).where(LR.id == 4))).scalar_one()
    assert lr_restored.is_billed is False


@pytest.mark.asyncio
async def test_unbilled_and_invoice_register_reports(e2e_session: AsyncSession):
    """
    Scenario 5: Report Integration
    - Unbilled report shows only non-invoiced LRs.
    - Invoicing an LR excludes it from unbilled LRs.
    - Invoice register shows real invoices with accurate GST and balances.
    """
    session = e2e_session

    # 1. Before invoicing: LRs 1, 2, 3 are in unbilled report
    unbilled_initial = await reports_service.get_unbilled_lrs(session, office_id=1)
    initial_ids = [u.id for u in unbilled_initial]
    assert 1 in initial_ids
    assert 2 in initial_ids
    assert 3 in initial_ids

    # 2. Invoice LR 1 and LR 2
    inv1 = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(lr_id=1, voucher_number="TI-2026-0001", basic_freight=Decimal("40000.00")),
        office_id=1,
    )
    inv2 = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(lr_id=2, voucher_number="TI-2026-0002", basic_freight=Decimal("50000.00")),
        office_id=1,
    )

    # 3. After invoicing: LR 1 & 2 must NOT be in unbilled, LR 3 remains unbilled
    unbilled_after = await reports_service.get_unbilled_lrs(session, office_id=1)
    after_ids = [u.id for u in unbilled_after]
    assert 1 not in after_ids
    assert 2 not in after_ids
    assert 3 in after_ids

    # 4. Query Invoice Register
    inv_reg = await reports_service.get_invoice_register(session, office_id=1)
    assert len(inv_reg) == 2
    inv_numbers = [r.invoice_number for r in inv_reg]
    assert "TI-2026-0001" in inv_numbers
    assert "TI-2026-0002" in inv_numbers


@pytest.mark.asyncio
async def test_update_transport_invoice_only_when_unpaid_and_not_settled(e2e_session: AsyncSession):
    """
    Scenario 6: Edit Transport Invoice Rules
    - Unpaid / unsettled invoice can be edited; voucher_number is preserved and ledger entries are regenerated cleanly.
    - Partially paid invoice CANNOT be edited.
    - Fully settled (0 outstanding / PAID) invoice CANNOT be edited.
    - Voided invoice CANNOT be edited.
    - Voiding the linked receipt restores UNPAID status so the invoice can be edited again.
    """
    from fastapi import HTTPException

    session = e2e_session

    inv = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(
            lr_id=1,
            voucher_number="TI-2026-0001",
            voucher_date=date(2026, 4, 20),
            tax_category_id=1,
            gst_treatment="FCM",
            place_of_supply="Maharashtra",
            basic_freight=Decimal("40000.00"),
            loading_charges=Decimal("1000.00"),
            unloading_charges=Decimal("0.00"),
            other_charges=Decimal("0.00"),
            narration="Initial freight invoice",
            print_narration="Steel Coils Mumbai to Pune",
        ),
        office_id=1,
    )
    assert inv.voucher_number == "TI-2026-0001"
    assert inv.net_amount == Decimal("45920.00")  # 41,000 + 12% GST (4,920)
    assert inv.payment_status == "UNPAID"
    assert inv.tax_breakup["print_narration"] == "Steel Coils Mumbai to Pune"

    # 1. Edit while UNPAID -> succeeds, preserves voucher_number, switches to inter-state IGST
    updated = await accounts_service.update_transport_invoice(
        session,
        inv.id,
        TransportInvoiceCreate(
            lr_id=1,
            tax_category_id=1,
            gst_treatment="FCM",
            place_of_supply="Gujarat",
            basic_freight=Decimal("45000.00"),
            loading_charges=Decimal("2000.00"),
            unloading_charges=Decimal("1000.00"),
            detention_charges=Decimal("500.00"),
            toll_charges=Decimal("500.00"),
            other_charges=Decimal("1000.00"),
            discount_amount=Decimal("0.00"),
            credit_period_days=45,
            narration="Revised freight charges",
            print_narration="Revised Steel Coils Delivery",
        ),
        office_id=1,
    )
    assert updated.voucher_number == "TI-2026-0001"
    assert updated.voucher_date == date(2026, 4, 20)
    assert updated.total_amount == Decimal("50000.00")
    assert updated.tax_amount == Decimal("6000.00")
    assert updated.net_amount == Decimal("56000.00")
    assert updated.balance_amount == Decimal("56000.00")
    assert updated.payment_status == "UNPAID"
    assert updated.place_of_supply == "Gujarat"
    assert updated.tax_breakup["basic_freight"] == 45000.0
    assert updated.tax_breakup["other_charges"] == 1000.0
    assert updated.tax_breakup["print_narration"] == "Revised Steel Coils Delivery"
    assert sum(e.debit_amount for e in updated.ledger_entries) == Decimal("56000.00")
    assert sum(e.credit_amount for e in updated.ledger_entries) == Decimal("56000.00")
    assert any("IGST" in (e.narration or "") for e in updated.ledger_entries)

    # 2. Partial payment -> edit must be blocked
    rcpt1 = await accounts_service.create_receipt_against_invoice(
        session,
        ReceiptAgainstInvoiceCreate(invoice_id=inv.id, amount=Decimal("20000.00")),
        office_id=1,
    )
    with pytest.raises(HTTPException) as exc_partial:
        await accounts_service.update_transport_invoice(
            session,
            inv.id,
            TransportInvoiceCreate(lr_id=1, basic_freight=Decimal("48000.00")),
            office_id=1,
        )
    assert exc_partial.value.status_code == 400
    assert "paid or settled" in exc_partial.value.detail.lower()

    # 3. Full settlement (0 outstanding) -> edit must still be blocked
    rcpt2 = await accounts_service.create_receipt_against_invoice(
        session,
        ReceiptAgainstInvoiceCreate(invoice_id=inv.id, amount=Decimal("36000.00")),
        office_id=1,
    )
    inv_paid = await accounts_service.get_voucher_by_id(session, inv.id)
    assert inv_paid.balance_amount == Decimal("0.00")
    assert inv_paid.payment_status == "PAID"

    with pytest.raises(HTTPException) as exc_paid:
        await accounts_service.update_transport_invoice(
            session,
            inv.id,
            TransportInvoiceCreate(lr_id=1, basic_freight=Decimal("48000.00")),
            office_id=1,
        )
    assert exc_paid.value.status_code == 400
    assert "paid or settled" in exc_paid.value.detail.lower()

    # 4. Void both receipts -> invoice is UNPAID again -> edit succeeds!
    await accounts_service.void_voucher(session, rcpt1.id, VoidVoucherRequest(void_reason="Reversing partial receipt"))
    await accounts_service.void_voucher(session, rcpt2.id, VoidVoucherRequest(void_reason="Reversing final receipt"))

    re_edited = await accounts_service.update_transport_invoice(
        session,
        inv.id,
        TransportInvoiceCreate(
            lr_id=1,
            tax_category_id=1,
            gst_treatment="FCM",
            place_of_supply="Maharashtra",
            basic_freight=Decimal("42000.00"),
            loading_charges=Decimal("0.00"),
            unloading_charges=Decimal("0.00"),
            other_charges=Decimal("0.00"),
        ),
        office_id=1,
    )
    assert re_edited.net_amount == Decimal("47040.00")

    # 5. Void invoice -> edit must be blocked
    await accounts_service.void_voucher(session, inv.id, VoidVoucherRequest(void_reason="Testing void edit guard"))
    with pytest.raises(HTTPException) as exc_void:
        await accounts_service.update_transport_invoice(
            session,
            inv.id,
            TransportInvoiceCreate(lr_id=1, basic_freight=Decimal("40000.00")),
            office_id=1,
        )
    assert exc_void.value.status_code == 400
    assert "void" in exc_void.value.detail.lower()


@pytest.mark.asyncio
async def test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(e2e_session: AsyncSession):
    """
    Scenario 7: Place of Supply (Origin Hub State) from LR
    - _build_lr_response exposes origin_state (state only).
    - create_transport_invoice_from_lr picks place_of_supply from lr.origin_location.state
      (authoritative over caller-provided place_of_supply).
    - Same state as issuing office -> CGST + SGST; different state -> IGST.
    """
    from app.modules.transport.router import _build_lr_response
    from app.modules.transport.service import get_lr_by_id

    session = e2e_session

    delhi_branch = Branch(
        id=2,
        code="DEL-01",
        name="Delhi Hub Office",
        city="New Delhi",
        state="Delhi",
        gstin="07AAACP0123M1Z9",
        is_head_office=False,
        is_active=True,
    )
    loc_delhi = Location(id=10, state="Delhi", city_name="New Delhi", address="Okhla Phase 2")
    loc_haryana = Location(id=11, state="Haryana", city_name="Gurugram", address="IMT Manesar")
    session.add_all([delhi_branch, loc_delhi, loc_haryana])

    lr_delhi = LR(
        id=10,
        lr_number="LR-2026-0010",
        lr_date=date(2026, 4, 21),
        consigner_id=1,
        consignee_id=1,
        billing_customer_id=1,
        origin_location_id=10,
        freight_amount=Decimal("20000.00"),
        total_freight_amount=Decimal("20000.00"),
        status=LRStatus.POD_VERIFIED.value,
        issuing_office_id=2,
        is_billed=False,
    )
    lr_haryana = LR(
        id=11,
        lr_number="LR-2026-0011",
        lr_date=date(2026, 4, 21),
        consigner_id=1,
        consignee_id=1,
        billing_customer_id=1,
        origin_location_id=11,
        freight_amount=Decimal("20000.00"),
        total_freight_amount=Decimal("20000.00"),
        status=LRStatus.POD_VERIFIED.value,
        issuing_office_id=2,
        is_billed=False,
    )
    session.add_all([lr_delhi, lr_haryana])
    await session.commit()

    lr_loaded = await get_lr_by_id(session, 11)
    lr_resp = _build_lr_response(lr_loaded)
    assert lr_resp.origin_state == "Haryana"
    assert lr_resp.origin_city == "Gurugram"

    # 1. Delhi Office + Delhi Origin Hub -> Intra-state CGST + SGST (even if caller passes Maharashtra)
    inv_intra = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(
            lr_id=10,
            voucher_number="TI-2026-0101",
            tax_category_id=1,
            gst_treatment="FCM",
            place_of_supply="Maharashtra",
            basic_freight=Decimal("20000.00"),
        ),
        office_id=2,
    )
    assert inv_intra.place_of_supply == "Delhi"
    assert inv_intra.tax_breakup["is_intra_state"] is True
    assert inv_intra.tax_breakup["cgst_amount"] == 1200.0
    assert inv_intra.tax_breakup["sgst_amount"] == 1200.0
    assert inv_intra.tax_breakup["igst_amount"] == 0.0
    assert any("CGST" in (e.narration or "") for e in inv_intra.ledger_entries)
    assert any("SGST" in (e.narration or "") for e in inv_intra.ledger_entries)

    # 2. Delhi Office + Haryana Origin Hub -> Inter-state IGST (even if caller passes Delhi)
    inv_inter = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(
            lr_id=11,
            voucher_number="TI-2026-0102",
            tax_category_id=1,
            gst_treatment="FCM",
            place_of_supply="Delhi",
            basic_freight=Decimal("20000.00"),
        ),
        office_id=2,
    )
    assert inv_inter.place_of_supply == "Haryana"
    assert inv_inter.tax_breakup["is_intra_state"] is False
    assert inv_inter.tax_breakup["igst_amount"] == 2400.0
    assert inv_inter.tax_breakup["cgst_amount"] == 0.0
    assert inv_inter.tax_breakup["sgst_amount"] == 0.0
    assert any("IGST" in (e.narration or "") for e in inv_inter.ledger_entries)


@pytest.mark.asyncio
async def test_transport_invoice_routes_tariff_fields_via_charge_head_accounts(e2e_session: AsyncSession):
    """
    When Hamali/Loading or Other Surcharges ChargeHeads map to specific ledgers,
    create_transport_invoice_from_lr credits those ledgers accurately even with discount.
    """
    from app.tenant_db.models import ChargeHead, Account

    session = e2e_session
    handling_acc = (
        await session.execute(select(Account).where(Account.code == "ACC_HANDLING_REV"))
    ).scalar_one_or_none()
    if not handling_acc:
        rev_acc = (await session.execute(select(Account).where(Account.code == "ACC_FREIGHT_REV"))).scalar_one()
        handling_acc = Account(
            code="ACC_HANDLING_REV",
            name="Loading & Handling Income",
            account_type="REVENUE",
            group_id=rev_acc.group_id,
            subgroup_id=rev_acc.subgroup_id,
            issuing_office_id=1,
            is_active=True,
        )
        session.add(handling_acc)
        await session.flush()

    session.add(
        ChargeHead(
            code="HAMALI_LOADING",
            name="Hamali / Loading Charges",
            charge_type="ADDITION",
            account_id=handling_acc.id,
            issuing_office_id=1,
            is_active=True,
        )
    )
    await session.commit()

    inv = await accounts_service.create_transport_invoice_from_lr(
        session,
        TransportInvoiceCreate(
            lr_id=1,
            voucher_number="TI-2026-0201",
            tax_category_id=1,
            gst_treatment="RCM",
            basic_freight=Decimal("10000.00"),
            loading_charges=Decimal("1500.00"),
            unloading_charges=Decimal("0.00"),
            other_charges=Decimal("500.00"),
            discount_amount=Decimal("200.00"),
        ),
        office_id=1,
    )

    assert inv.total_amount == Decimal("11800.00")
    cr_by_acc = {e.account_id: e.credit_amount for e in inv.ledger_entries if e.credit_amount > 0}
    assert cr_by_acc.get(handling_acc.id) == Decimal("1500.00")
    assert sum(e.debit_amount for e in inv.ledger_entries) == sum(e.credit_amount for e in inv.ledger_entries) == Decimal("11800.00")
