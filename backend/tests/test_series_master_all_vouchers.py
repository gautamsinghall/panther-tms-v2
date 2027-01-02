import pytest
from app.core.errors import AppException
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.tenant_db.models import TenantBase, SeriesMaster
from app.modules.settings.series_service import (
    STANDARD_VOUCHER_METADATA,
    allocate_or_validate_voucher_number,
    compute_series_display_data,
    initialize_all_standard_series,
    check_series_status,
)


@pytest.mark.asyncio
async def test_standard_vouchers_catalog_and_mandatory_rules():
    # 1. Total standard vouchers should be 20 (including LOADING_SLIP, ARRIVAL_REPORT, TRIP_ADVANCE, TRIP_EXPENSE)
    assert len(STANDARD_VOUCHER_METADATA) == 20
    doc_types = {m["document_type"] for m in STANDARD_VOUCHER_METADATA}
    assert "LOADING_SLIP" in doc_types
    assert "ARRIVAL_REPORT" in doc_types
    assert "TRIP_ADVANCE" in doc_types
    assert "TRIP_EXPENSE" in doc_types

    for meta in STANDARD_VOUCHER_METADATA:
        assert meta["series_mode"] == "AUTOMATIC", f"{meta['document_type']} should default to AUTOMATIC"
        assert meta["is_mandatory_manual"] is False


@pytest.mark.asyncio
async def test_series_allocation_and_manual_enforcement():
    # Setup in-memory sqlite async db
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        # Case 1: Mandatory Manual Voucher (LR) without series configured
        with pytest.raises(AppException) as exc_info:
            await allocate_or_validate_voucher_number(
                db=session,
                document_type="LR",
                manual_number=None,
                financial_year="2026-2027",
            )
        assert exc_info.value.status_code == 400
        assert "No active series configured" in exc_info.value.message

        # Case 2: Configure LR series as MANUAL with valid range
        lr_series = SeriesMaster(
            document_type="LR",
            prefix="LR-2026-",
            suffix="-DEL",
            starting_number=1,
            end_number=1000,
            current_number=0,
            financial_year="2026-2027",
            series_mode="MANUAL",
            is_active=True,
        )
        session.add(lr_series)
        await session.commit()

        # Check status
        status = await check_series_status(session, "LR")
        assert status["configured"] is True
        assert status["series_mode"] == "MANUAL"
        assert status["prefix"] == "LR-2026-"
        assert status["suffix"] == "-DEL"
        assert status["next_number"] == 1
        assert status["next_number_formatted"] == "LR-2026-0001-DEL"

        # With series configured: creating without manual voucher number defaults to configured next number
        auto_assigned = await allocate_or_validate_voucher_number(
            db=session,
            document_type="LR",
            manual_number=None,
            financial_year="2026-2027",
        )
        assert auto_assigned == "LR-2026-0001-DEL"
        assert lr_series.current_number == 1

        # Valid manual voucher creation with user-specified sequence (e.g., physical book page "0005")
        assigned = await allocate_or_validate_voucher_number(
            db=session,
            document_type="LR",
            manual_number="0005",
            financial_year="2026-2027",
        )
        assert assigned == "LR-2026-0005-DEL"
        assert lr_series.current_number == 5

        # Case 3: Automatic Series (e.g., PAYMENT_VOUCHER)
        pv_series = SeriesMaster(
            document_type="PAYMENT_VOUCHER",
            prefix="PV/26/",
            suffix="/HO",
            starting_number=100,
            current_number=0,
            financial_year="2026-2027",
            series_mode="AUTOMATIC",
            is_active=True,
        )
        session.add(pv_series)
        await session.commit()

        # Display data computation
        pv_display = compute_series_display_data(pv_series)
        assert pv_display["last_used_formatted"] is None
        assert pv_display["next_number"] == 100
        assert pv_display["next_number_formatted"] == "PV/26/0100/HO"
        assert pv_display["is_mandatory_manual"] is False

        # First allocation
        num1 = await allocate_or_validate_voucher_number(
            db=session,
            document_type="PAYMENT_VOUCHER",
            manual_number=None,
            financial_year="2026-2027",
        )
        assert num1 == "PV/26/0100/HO"
        assert pv_series.current_number == 100

        # Second allocation
        num2 = await allocate_or_validate_voucher_number(
            db=session,
            document_type="PAYMENT_VOUCHER",
            manual_number=None,
            financial_year="2026-2027",
        )
        assert num2 == "PV/26/0101/HO"
        assert pv_series.current_number == 101

        pv_display2 = compute_series_display_data(pv_series)
        assert pv_display2["last_used_formatted"] == "PV/26/0101/HO"
        assert pv_display2["next_number"] == 102
        assert pv_display2["next_number_formatted"] == "PV/26/0102/HO"

        # Case 4: Auto-provisioning TRIP_ADVANCE and TRIP_EXPENSE uses ADV- and EXP- prefixes
        ta_status = await check_series_status(session, "TRIP_ADVANCE")
        assert ta_status["configured"] is True
        assert ta_status["prefix"] == "ADV-"
        assert ta_status["next_number_formatted"] == "ADV-0001"

        te_status = await check_series_status(session, "TRIP_EXPENSE")
        assert te_status["configured"] is True
        assert te_status["prefix"] == "EXP-"
        assert te_status["next_number_formatted"] == "EXP-0001"

        # Case 5: get_all_series_masters ensures TRIP_ADVANCE and TRIP_EXPENSE appear automatically
        from app.modules.settings.service import get_all_series_masters
        all_masters = await get_all_series_masters(session)
        master_types = {m["document_type"] for m in all_masters}
        assert "TRIP_ADVANCE" in master_types
        assert "TRIP_EXPENSE" in master_types

    await engine.dispose()


@pytest.mark.asyncio
async def test_initialize_all_standard_series():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async with async_session() as session:
        created = await initialize_all_standard_series(session, financial_year="2026-2027", exclude_manual=False)
        assert len(created) == 20

        for item in created:
            assert item["series_mode"] == "AUTOMATIC"
            assert item["is_mandatory_manual"] is False
            assert "prefix" in item
            assert "next_number_formatted" in item

    await engine.dispose()


@pytest.mark.asyncio
async def test_update_series_master_with_category_and_office():
    from app.tenant_db.models import Branch
    from app.modules.settings.service import update_series_master
    from app.modules.settings.schemas import SeriesMasterUpdate

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=True)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            branch = Branch(id=1, code="DEL", name="DELHI", is_head_office=True, is_active=True)
            session.add(branch)
            await session.commit()

            created = await initialize_all_standard_series(session, financial_year="2026-2027", exclude_manual=False, office_id=1)
            lr_item = next(i for i in created if i["document_type"] == "LR")

            updated = await update_series_master(
                session,
                lr_item["id"],
                SeriesMasterUpdate(prefix="PLPL", suffix="/26-27", starting_number=70001),
            )
            assert updated["prefix"] == "PLPL"
            assert updated["suffix"] == "/26-27"
            assert updated["category_name"] == "Transport Documents"
            assert updated["issuing_office_name"] == "DELHI"
            assert updated["next_number_formatted"] == "PLPL70001/26-27"
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_delete_series_rules_used_and_automatic_replacement():
    from app.tenant_db.models import Branch
    from app.modules.settings.service import create_series_master, delete_series_master
    from app.modules.settings.schemas import SeriesMasterCreate
    from app.core.errors import AppException

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            session.add(Branch(id=1, code="DEL", name="DELHI", is_head_office=True, is_active=True))
            await session.commit()

            auto_lr = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="LR",
                    issuing_office_id=1,
                    prefix="AUTO-LR-",
                    starting_number=1,
                    financial_year="2026-2027",
                    series_mode="AUTOMATIC",
                    is_default=True,
                    is_active=True,
                ),
            )

            # Rule 2: Solo automatic series cannot be deleted without a sibling of same document category
            with pytest.raises(AppException) as solo_err:
                await delete_series_master(session, auto_lr["id"])
            assert solo_err.value.error_code == "AUTOMATIC_SERIES_REPLACEMENT_REQUIRED"

            # Create a manual replacement booklet for LR in the same office
            manual_lr = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="LR",
                    issuing_office_id=1,
                    prefix="MAN-LR-",
                    starting_number=70001,
                    end_number=70050,
                    financial_year="2026-2027",
                    series_mode="MANUAL",
                    is_default=False,
                    is_active=True,
                ),
            )

            # Rule 2 satisfied: Unused automatic series can now be deleted and promotes manual_lr to default
            await delete_series_master(session, auto_lr["id"])

            # Rule 1: Used series cannot be deleted
            await allocate_or_validate_voucher_number(
                db=session,
                document_type="LR",
                manual_number="70001",
                financial_year="2026-2027",
                issuing_office_id=1,
                series_id=manual_lr["id"],
            )
            with pytest.raises(AppException) as used_err:
                await delete_series_master(session, manual_lr["id"])
            assert used_err.value.error_code == "SERIES_IN_USE"
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_series_preview_and_allocation_prevent_unpadded_padded_collision():
    """
    If DEMOLOGISTICS-LR-89 already exists, check_series_status and allocate_or_validate_voucher_number
    must skip 89 (not preview or allocate DEMOLOGISTICS-LR-0089) and reject manual '0089'.
    """
    from datetime import date
    from app.tenant_db.models import Branch, Consigner, Consignee, LR, LRStatus

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)
        async with async_session() as session:
            session.add(Branch(id=1, code="DL", name="Delhi", is_head_office=True, is_active=True))
            session.add(Consigner(id=1, name="Shipper", is_active=True, issuing_office_id=1))
            session.add(Consignee(id=1, name="Receiver", is_active=True, issuing_office_id=1))
            series = SeriesMaster(
                document_type="LR",
                issuing_office_id=1,
                prefix="DEMOLOGISTICS-LR-",
                starting_number=1,
                current_number=88,
                financial_year="2026-2027",
                series_mode="MANUAL",
                is_default=True,
                is_active=True,
            )
            session.add(series)
            await session.flush()
            session.add(
                LR(
                    lr_number="DEMOLOGISTICS-LR-89",
                    lr_date=date(2026, 9, 10),
                    consigner_id=1,
                    consignee_id=1,
                    vehicle_number="DL01AA1234",
                    status=LRStatus.BOOKED.value,
                    issuing_office_id=1,
                )
            )
            session.add(
                LR(
                    lr_number="DEMOLOGISTICS-LR-0088",
                    lr_date=date(2026, 9, 11),
                    consigner_id=1,
                    consignee_id=1,
                    vehicle_number="DL01AA1235",
                    status=LRStatus.BOOKED.value,
                    issuing_office_id=1,
                )
            )
            await session.commit()

            status = await check_series_status(session, "LR", issuing_office_id=1)
            assert status["next_number_formatted"] == "DEMOLOGISTICS-LR-0090"

            with pytest.raises(AppException) as dup_err:
                await allocate_or_validate_voucher_number(
                    db=session,
                    document_type="LR",
                    manual_number="0089",
                    issuing_office_id=1,
                )
            assert dup_err.value.error_code == "VOUCHER_NUMBER_ALREADY_USED"

            allocated = await allocate_or_validate_voucher_number(
                db=session,
                document_type="LR",
                manual_number=None,
                issuing_office_id=1,
            )
            assert allocated == "DEMOLOGISTICS-LR-0090"
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_series_month_count_and_number_length():
    """
    Verify SeriesMaster defaults (include_month=False, number_length=4),
    and when include_month=True with custom length (e.g. 3 -> 001),
    voucher numbers format as Prefix + MM + zero-padded number + Suffix
    using voucher_date, without breaking sequential numbering across months.
    """
    from datetime import date
    from app.tenant_db.models import Branch, Consigner, Consignee, LR, LRStatus
    from app.modules.settings.schemas import SeriesMasterCreate, SeriesMasterUpdate
    from app.modules.settings.service import create_series_master, update_series_master

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            session.add(Branch(id=1, code="DEL", name="Delhi", is_head_office=True, is_active=True))
            session.add(Consigner(id=1, name="Shipper", is_active=True, issuing_office_id=1))
            session.add(Consignee(id=1, name="Receiver", is_active=True, issuing_office_id=1))
            await session.commit()

            # Default created series must have include_month=False and number_length=4
            default_created = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="PAYMENT_VOUCHER",
                    issuing_office_id=1,
                    prefix="PV-",
                    suffix="",
                    starting_number=1,
                    financial_year="2026-2027",
                    series_mode="AUTOMATIC",
                ),
            )
            assert default_created["include_month"] is False
            assert default_created["number_length"] == 4
            assert default_created["next_number_formatted"] == "PV-0001"

            # Activate month count and length=3 via update
            updated = await update_series_master(
                session,
                default_created["id"],
                SeriesMasterUpdate(include_month=True, number_length=3, suffix="/HO"),
            )
            assert updated["include_month"] is True
            assert updated["number_length"] == 3

            # December voucher date -> month 12, length 3 -> 001
            pv_dec = await allocate_or_validate_voucher_number(
                db=session,
                document_type="PAYMENT_VOUCHER",
                issuing_office_id=1,
                voucher_date=date(2026, 12, 20),
            )
            assert pv_dec == "PV-12001/HO"

            # January voucher date -> month 01, seq increments cleanly to 002
            pv_jan = await allocate_or_validate_voucher_number(
                db=session,
                document_type="PAYMENT_VOUCHER",
                issuing_office_id=1,
                voucher_date=date(2027, 1, 5),
            )
            assert pv_jan == "PV-01002/HO"

            # Real DB usage extraction with include_month=True & length=3 on LR
            lr_series = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="LR",
                    issuing_office_id=1,
                    prefix="LR-",
                    suffix="/26-27",
                    starting_number=1,
                    end_number=999,
                    include_month=True,
                    number_length=3,
                    financial_year="2026-2027",
                    series_mode="MANUAL",
                    is_default=True,
                ),
            )
            assert lr_series["include_month"] is True
            assert lr_series["number_length"] == 3

            lr1_num = await allocate_or_validate_voucher_number(
                db=session,
                document_type="LR",
                issuing_office_id=1,
                voucher_date=date(2026, 12, 10),
            )
            assert lr1_num == "LR-12001/26-27"
            session.add(
                LR(
                    lr_number=lr1_num,
                    lr_date=date(2026, 12, 10),
                    consigner_id=1,
                    consignee_id=1,
                    vehicle_number="DL01AA1111",
                    status=LRStatus.BOOKED.value,
                    issuing_office_id=1,
                )
            )
            await session.commit()

            # Real usage extracts seq=1 from LR-12001/26-27 and previews next for Jan as LR-01002/26-27
            jan_check = await check_series_status(
                session, "LR", issuing_office_id=1, voucher_date=date(2027, 1, 2)
            )
            assert jan_check["include_month"] is True
            assert jan_check["number_length"] == 3
            assert jan_check["current_number"] == 1
            assert jan_check["next_number"] == 2
            assert jan_check["next_number_formatted"] == "LR-01002/26-27"
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_purchase_and_voucher_schemas_support_selected_series_and_allocation():
    """
    Verify PurchaseBillCreate, ReceiptVoucherCreate, PaymentVoucherCreate, and ContraVoucherCreate
    support series_id & voucher_number and allocate against the selected SeriesMaster sequence.
    """
    from datetime import date
    from decimal import Decimal
    from app.tenant_db.models import Branch, Vendor
    from app.modules.accounts.schemas import (
        PurchaseBillCreate,
        PurchaseBillItemCreate,
        ReceiptVoucherCreate,
        PaymentVoucherCreate,
        ContraVoucherCreate,
    )
    from app.modules.accounts.service import create_purchase_bill
    from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts
    from app.modules.settings.schemas import SeriesMasterCreate
    from app.modules.settings.service import create_series_master

    for schema_cls in (PurchaseBillCreate, ReceiptVoucherCreate, PaymentVoucherCreate, ContraVoucherCreate):
        assert "series_id" in schema_cls.model_fields
        assert "voucher_number" in schema_cls.model_fields

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            await seed_indian_accounting_chart_of_accounts(session)
            session.add(Branch(id=1, code="HQ", name="Head Office", is_head_office=True, is_active=True))
            session.add(Vendor(id=1, name="Spares Depot", state="Delhi", issuing_office_id=1, is_active=True))
            await session.commit()

            default_np = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="NORMAL_PURCHASE",
                    issuing_office_id=1,
                    prefix="NP-DEF-",
                    starting_number=1,
                    financial_year="2026-2027",
                    series_mode="AUTOMATIC",
                    is_default=True,
                ),
            )
            custom_np = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="NORMAL_PURCHASE",
                    issuing_office_id=1,
                    series_name="Branch Fleet Spares Series",
                    prefix="NP-CUST-",
                    starting_number=50,
                    include_month=True,
                    number_length=3,
                    financial_year="2026-2027",
                    series_mode="AUTOMATIC",
                    is_default=False,
                ),
            )
            assert default_np["id"] != custom_np["id"]

            bill = await create_purchase_bill(
                session,
                PurchaseBillCreate(
                    vendor_id=1,
                    purchase_type="NORMAL_PURCHASE",
                    purchase_category="SPARES",
                    series_id=custom_np["id"],
                    voucher_date=date(2026, 12, 18),
                    bill_number="SUP-901",
                    bill_date=date(2026, 12, 18),
                    items=[
                        PurchaseBillItemCreate(
                            description="Brake Pads",
                            quantity=Decimal("1"),
                            rate=Decimal("1000.00"),
                        )
                    ],
                ),
                office_id=1,
            )
            assert bill.voucher_number == "NP-CUST-12050"
    finally:
        await engine.dispose()





