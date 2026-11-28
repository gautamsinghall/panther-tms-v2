import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.tenant_db.models import (
    TenantBase,
    Job,
    LR,
    HireChallan,
    ArrivalReport,
    Branch,
    Location,
    BillingClient,
    Consigner,
    Consignee,
    SeriesCategory,
    SeriesMaster,
    Vendor,
    Account,
    Voucher,
    LedgerEntry,
    VoucherType,
)
from app.modules.transport import service as transport_service
from app.modules.transport.schemas import ArrivalReportCreate, ArrivalReportUpdate
from app.modules.accounts import master_ledger_service


@pytest.fixture
async def test_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        # 1. Setup Branch
        branch = Branch(id=1, name="Delhi Head Office", code="DEL", is_active=True, is_head_office=True)
        session.add(branch)

        # 2. Setup Series Category & Automatic Series for AR, DN, CN
        cat = SeriesCategory(id=1, name="Transport Documents", code="TRANSPORT", is_active=True)
        cat_acc = SeriesCategory(id=2, name="Accounting Vouchers", code="ACCOUNTS", is_active=True)
        session.add_all([cat, cat_acc])
        await session.flush()

        series_ar = SeriesMaster(
            id=1,
            category_id=cat.id,
            document_type="ARRIVAL_REPORT",
            series_name="Standard Arrival Report Series",
            prefix="AR-",
            suffix="",
            starting_number=1,
            current_number=0,
            series_mode="AUTOMATIC",
            financial_year="2026-2027",
            is_active=True,
            is_default=True,
            issuing_office_id=branch.id,
        )
        series_dn = SeriesMaster(
            id=2,
            category_id=cat_acc.id,
            document_type="DEBIT_NOTE",
            series_name="Standard Debit Note Series",
            prefix="DN-",
            suffix="",
            starting_number=1,
            current_number=0,
            series_mode="AUTOMATIC",
            financial_year="2026-2027",
            is_active=True,
            is_default=True,
            issuing_office_id=branch.id,
        )
        series_cn = SeriesMaster(
            id=3,
            category_id=cat_acc.id,
            document_type="CREDIT_NOTE",
            series_name="Standard Credit Note Series",
            prefix="CN-",
            suffix="",
            starting_number=1,
            current_number=0,
            series_mode="AUTOMATIC",
            financial_year="2026-2027",
            is_active=True,
            is_default=True,
            issuing_office_id=branch.id,
        )
        session.add_all([series_ar, series_dn, series_cn])

        # 3. Locations
        loc_del = Location(id=1, city_name="Delhi", state="Delhi", is_active=True)
        loc_mum = Location(id=2, city_name="Mumbai", state="Maharashtra", is_active=True)
        session.add_all([loc_del, loc_mum])

        # 4. Vendor (Transporter)
        vendor = Vendor(
            id=1,
            name="Sharma Logistics Fleet",
            pan="ABCDE1234F",
            is_active=True,
            issuing_office_id=branch.id,
        )
        session.add(vendor)

        # 5. Billing Client, Consigner, Consignee & Job
        client = BillingClient(id=1, name="Tata Steel Ltd", is_active=True)
        consigner = Consigner(id=1, name="Tata Consigner", is_active=True)
        consignee = Consignee(id=1, name="Tata Consignee", is_active=True)
        session.add_all([client, consigner, consignee])
        await session.flush()

        job1 = Job(
            id=1,
            job_number="JOB-2026-0001",
            job_date=date(2026, 11, 20),
            consigner_id=consigner.id,
            consignee_id=consignee.id,
            billing_client_id=client.id,
            status="DISPATCHED",
            issuing_office_id=branch.id,
        )
        session.add(job1)
        await session.flush()

        # 6. LR 1
        lr1 = LR(
            id=1,
            lr_number="LR-2026-0001",
            lr_date=date(2026, 11, 20),
            job_id=job1.id,
            billing_customer_id=client.id,
            origin_location_id=loc_del.id,
            destination_location_id=loc_mum.id,
            eta="2026-11-25",
            package_count=100,
            actual_weight_mt=Decimal("12.000"),
            chargeable_weight_mt=Decimal("12.000"),
            vehicle_number="MH12AB9999",
            status="IN_TRANSIT",
            issuing_office_id=branch.id,
        )
        session.add(lr1)

        # 7. Hire Challan 1 tagged with vendor
        hc1 = HireChallan(
            id=1,
            challan_number="HC-2026-0001",
            challan_date=date(2026, 11, 20),
            lr_id=lr1.id,
            vehicle_number="MH12AB9999",
            vendor_id=vendor.id,
            driver_name="Ramesh Singh",
            driver_phone="9876543210",
            created_by_user_id=1,
            created_by_user_name="Vijay Sharma",
            issuing_office_id=branch.id,
        )
        session.add(hc1)
        await session.commit()

        yield session


@pytest.mark.asyncio
async def test_arrival_report_vendor_posting_and_ledger(test_session: AsyncSession):
    # 1. Verify get_arrival_lr_options includes vendor information
    lr_opts = await transport_service.get_arrival_lr_options(test_session, office_id=1)
    assert len(lr_opts) >= 1
    opt = next(o for o in lr_opts if o["id"] == 1)
    assert opt["vendor_id"] == 1
    assert opt["vendor_name"] == "Sharma Logistics Fleet"
    assert len(opt["hcs"]) == 1
    assert opt["hcs"][0]["vendor_id"] == 1
    assert opt["hcs"][0]["vendor_name"] == "Sharma Logistics Fleet"

    # 2. Create Arrival Report with Vendor, delivery date & time, goods condition, and deductions & additions
    create_payload = ArrivalReportCreate(
        lr_id=1,
        hire_challan_id=1,
        arrival_date=date(2026, 11, 26),
        delivered_date=date(2026, 11, 26),
        delivered_time="15:30",
        goods_condition="SHORTAGE",
        vendor_id=1,
        # Cargo counts
        delivered_packages=95,
        delivered_weight=Decimal("11.400"),
        shortage_packages=5,
        shortage_weight=Decimal("0.600"),
        damage_packages=0,
        # Deductions (Shortage 1500, Delay 500 -> total 2000)
        deduction_shortage=Decimal("1500.00"),
        deduction_delay=Decimal("500.00"),
        # Additions (Detention 1200, Labour 300 -> total 1500)
        payable_detention=Decimal("1200.00"),
        payable_labour=Decimal("300.00"),
    )

    ar = await transport_service.create_arrival_report(test_session, create_payload, office_id=1)

    # Assert AR Fields
    assert ar.vendor_id == 1
    assert ar.vendor_name == "Sharma Logistics Fleet"
    assert ar.delivered_time == "15:30"
    assert ar.goods_condition == "SHORTAGE"
    assert ar.total_deductions == Decimal("2000.00")
    assert ar.total_additional_payable == Decimal("1500.00")
    assert ar.net_amount == Decimal("-500.00")

    # Both vouchers should have been generated
    assert ar.debit_note_voucher_id is not None
    assert ar.credit_note_voucher_id is not None

    # 3. Check Debit Note Voucher & Balanced Double-Entry Ledgers
    dn = await test_session.get(Voucher, ar.debit_note_voucher_id)
    assert dn is not None
    assert dn.voucher_type == VoucherType.DEBIT_NOTE.value
    assert dn.note_category == "PURCHASE_DEBIT_NOTE"
    assert dn.net_amount == Decimal("2000.00")
    assert dn.vendor_id == 1
    assert dn.party_name == "Sharma Logistics Fleet"
    assert dn.party_type == "VENDOR"
    assert dn.is_void is False

    dn_entries = (await test_session.execute(
        select(LedgerEntry).where(LedgerEntry.voucher_id == dn.id)
    )).scalars().all()
    assert len(dn_entries) == 2
    total_dn_dr = sum(e.debit_amount for e in dn_entries)
    total_dn_cr = sum(e.credit_amount for e in dn_entries)
    assert total_dn_dr == Decimal("2000.00")
    assert total_dn_cr == Decimal("2000.00")

    # Vendor account was debited
    vendor_dn_entry = next(e for e in dn_entries if e.account_id == dn.account_id)
    assert vendor_dn_entry.debit_amount == Decimal("2000.00")
    assert vendor_dn_entry.credit_amount == Decimal("0.00")

    # 4. Check Credit Note Voucher & Balanced Double-Entry Ledgers
    cn = await test_session.get(Voucher, ar.credit_note_voucher_id)
    assert cn is not None
    assert cn.voucher_type == VoucherType.CREDIT_NOTE.value
    assert cn.note_category == "PURCHASE_CREDIT_NOTE"
    assert cn.net_amount == Decimal("1500.00")
    assert cn.vendor_id == 1
    assert cn.party_name == "Sharma Logistics Fleet"
    assert cn.party_type == "VENDOR"
    assert cn.is_void is False

    cn_entries = (await test_session.execute(
        select(LedgerEntry).where(LedgerEntry.voucher_id == cn.id)
    )).scalars().all()
    assert len(cn_entries) == 2
    total_cn_dr = sum(e.debit_amount for e in cn_entries)
    total_cn_cr = sum(e.credit_amount for e in cn_entries)
    assert total_cn_dr == Decimal("1500.00")
    assert total_cn_cr == Decimal("1500.00")

    # Vendor account was credited
    vendor_cn_entry = next(e for e in cn_entries if e.account_id == cn.account_id)
    assert vendor_cn_entry.credit_amount == Decimal("1500.00")
    assert vendor_cn_entry.debit_amount == Decimal("0.00")

    # 5. Check Vendor Ledger reflection
    ledger_detail = await master_ledger_service.get_vendor_ledger_detail(test_session, vendor_id=1)
    txs = ledger_detail.transactions
    # Verify both DN and CN are in the vendor's ledger
    dn_tx = next(t for t in txs if t.voucher_id == dn.id)
    assert dn_tx.voucher_type == "DEBIT_NOTE"
    assert dn_tx.debit_amount == Decimal("2000.00")
    assert dn_tx.credit_amount == Decimal("0.00")

    cn_tx = next(t for t in txs if t.voucher_id == cn.id)
    assert cn_tx.voucher_type == "CREDIT_NOTE"
    assert cn_tx.credit_amount == Decimal("1500.00")
    assert cn_tx.debit_amount == Decimal("0.00")

    # 6. Test Updating Arrival Report: Clear payables and update deductions
    update_payload = ArrivalReportUpdate(
        deduction_shortage=Decimal("2500.00"),
        deduction_delay=Decimal("0.00"),
        payable_detention=Decimal("0.00"),
        payable_labour=Decimal("0.00"),
    )
    ar_updated = await transport_service.update_arrival_report(test_session, ar.id, update_payload)
    assert ar_updated.total_deductions == Decimal("2500.00")
    assert ar_updated.total_additional_payable == Decimal("0.00")

    # DN updated
    dn_reloaded = await test_session.get(Voucher, ar.debit_note_voucher_id)
    assert dn_reloaded.net_amount == Decimal("2500.00")
    dn_entries_updated = (await test_session.execute(
        select(LedgerEntry).where(LedgerEntry.voucher_id == dn.id)
    )).scalars().all()
    assert sum(e.debit_amount for e in dn_entries_updated) == Decimal("2500.00")

    # CN voided because payable is now 0
    cn_reloaded = await test_session.get(Voucher, ar.credit_note_voucher_id)
    assert cn_reloaded.is_void is True

    # 7. Test Deleting Arrival Report voids all linked vouchers
    await transport_service.delete_arrival_report(test_session, ar.id)
    dn_final = await test_session.get(Voucher, dn.id)
    assert dn_final.is_void is True
