import csv
import io
import time
from datetime import date, datetime, timezone
from decimal import Decimal

import openpyxl
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.auth.dependencies import ensure_record_office_access
from app.core.errors import AppException
from app.modules.accounts import master_ledger_service
from app.modules.fleet import service as fleet_service
from app.modules.fleet.fastag_import import accounting, reports, schemas, service
from app.modules.reports import service as reports_service
from app.tenant_db.models import (
    Account,
    BankStatementImport,
    BankStatementLine,
    Branch,
    CompanyBankAccount,
    CompanyVehicle,
    Driver,
    EmployeeMaster,
    FastagImportBatch,
    FastagImportRow,
    FastagIssuerAccount,
    FastagReimbursementClaim,
    GroupInPrimary,
    LedgerEntry,
    LR,
    PrimaryGroup,
    SeriesMaster,
    SubgroupInGroup,
    TenantBase,
    User,
    Voucher,
)


def _build_icici_xlsx(rows_data: list, footer_cr: float | None = None, footer_dr: float | None = None, scratch_after_footer: bool = False) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append([
        "Transaction Date Time",
        "Processed Date Time",
        "Licence Plate No",
        "Tag Account No.",
        "Group",
        "Activity",
        "Plaza Code",
        "Transaction Description",
        "Unique Transaction ID",
        "Amount(CR)",
        "Amount(DR)",
    ])
    cr_sum = 0.0
    dr_sum = 0.0
    for r in rows_data:
        ws.append(r)
        cr_sum += float(r[9] or 0)
        dr_sum += float(r[10] or 0)

    ws.append([
        "Total", None, None, None, None, None, None, None, None,
        cr_sum if footer_cr is None else footer_cr,
        dr_sum if footer_dr is None else footer_dr,
    ])
    if scratch_after_footer:
        ws.append([None, None, None, None, None, None, None, "User Scratch Note", None, 99999, 88888])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


@pytest.fixture
async def fastag_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        # Offices / Branches (for isolation test too)
        b1 = Branch(id=1, name="Mumbai HQ", code="MUM", is_head_office=True, state="Maharashtra")
        b2 = Branch(id=2, name="Delhi Branch", code="DEL", is_head_office=False, state="Delhi")
        session.add_all([b1, b2])

        # Users (Admin, Clerk, Checker)
        admin = User(id=1, email="admin@demo.in", full_name="Demo Admin", password_hash="x", role="COMPANY_ADMIN", is_active=True)
        clerk = User(id=2, email="clerk@demo.in", full_name="Fleet Clerk", password_hash="x", role="EMPLOYEE", is_active=True)
        checker = User(id=3, email="checker@demo.in", full_name="Accounts Checker", password_hash="x", role="EMPLOYEE", is_active=True)
        session.add_all([admin, clerk, checker])

        # Primary / Group / Subgroup COA hierarchy
        pg_asset = PrimaryGroup(id=1, issuing_office_id=1, name="Assets", code="ASSET", nature="ASSET")
        pg_liab = PrimaryGroup(id=2, issuing_office_id=1, name="Liabilities", code="LIABILITY", nature="LIABILITY")
        pg_exp = PrimaryGroup(id=3, issuing_office_id=1, name="Expenses", code="EXPENSE", nature="EXPENSE")
        pg_inc = PrimaryGroup(id=4, issuing_office_id=1, name="Income", code="INCOME", nature="INCOME")
        session.add_all([pg_asset, pg_liab, pg_exp, pg_inc])
        await session.flush()

        g_ca = GroupInPrimary(id=1, issuing_office_id=1, name="Current Assets", code="CA", primary_group_id=1)
        g_cl = GroupInPrimary(id=2, issuing_office_id=1, name="Current Liabilities", code="CL", primary_group_id=2)
        g_exp = GroupInPrimary(id=3, issuing_office_id=1, name="Direct Expenses", code="EXP", primary_group_id=3)
        g_susp = GroupInPrimary(id=4, issuing_office_id=1, name="Suspense A/c", code="SUSPENSE", primary_group_id=2)
        g_fa = GroupInPrimary(id=5, issuing_office_id=1, name="Fixed Assets", code="FA", primary_group_id=1)
        session.add_all([g_ca, g_cl, g_exp, g_susp, g_fa])
        await session.flush()

        sg_bank = SubgroupInGroup(id=1, issuing_office_id=1, name="Bank Accounts", code="CA_BANK", group_id=1)
        sg_cash = SubgroupInGroup(id=2, issuing_office_id=1, name="Cash-in-Hand", code="CA_CASH", group_id=1)
        sg_ft = SubgroupInGroup(id=3, issuing_office_id=1, name="FASTag Wallet", code="CA_FASTAG_WALLET", group_id=1)
        sg_imp = SubgroupInGroup(id=4, issuing_office_id=1, name="Staff Imprest", code="CA_STAFF_IMPREST", group_id=1)
        sg_pre = SubgroupInGroup(id=5, issuing_office_id=1, name="Prepaid & Deposits", code="CA_PREPAID_EXP", group_id=1)
        sg_out = SubgroupInGroup(id=6, issuing_office_id=1, name="Outstanding Expenses", code="CL_OUTSTANDING_EXP", group_id=2)
        sg_toll = SubgroupInGroup(id=7, issuing_office_id=1, name="Toll & FASTag Expenses", code="EXP_TOLL_FASTAG", group_id=3)
        sg_chg = SubgroupInGroup(id=8, issuing_office_id=1, name="Bank Charges", code="EXP_BANK_CHARGES", group_id=3)
        sg_veh = SubgroupInGroup(id=9, issuing_office_id=1, name="Company Vehicles", code="FA_COMPANY_VEHICLES", group_id=5)
        session.add_all([sg_bank, sg_cash, sg_ft, sg_imp, sg_pre, sg_out, sg_toll, sg_chg, sg_veh])
        await session.flush()

        # Bank & Employee & Driver & Vehicle fixtures (+ balancing Capital opening balance so TB starts 100% balanced)
        acc_bank = Account(id=1, issuing_office_id=1, name="ICICI Current A/c", code="ACC_ICICI_BANK", group_id=1, subgroup_id=1, opening_balance=Decimal("100000.00"), opening_balance_type="DR")
        acc_cash = Account(id=2, issuing_office_id=1, name="Cash-in-Hand", code="ACC_CASH", group_id=1, subgroup_id=2, opening_balance=Decimal("25000.00"), opening_balance_type="DR")
        acc_cap = Account(id=4, issuing_office_id=1, name="Opening Capital", code="ACC_OPEN_CAP", group_id=2, subgroup_id=6, opening_balance=Decimal("125500.00"), opening_balance_type="CR")
        session.add_all([acc_bank, acc_cash, acc_cap])
        await session.flush()

        cba = CompanyBankAccount(id=1, issuing_office_id=1, bank_name="ICICI Bank", account_holder_name="Demo Logistics Pvt Ltd", account_number="1234567890", ifsc_code="ICIC0000001", account_id=acc_bank.id, ledger_name="ICICI Current A/c", is_active=True)
        emp = EmployeeMaster(id=1, issuing_office_id=1, name="Suresh Manager", employee_code="EMP-01", is_imprest_active=True, imprest_limit=Decimal("5000.00"), is_active=True)
        drv = Driver(id=1, issuing_office_id=1, name="Raju Driver", phone="9898989898", license_number="MH012020001", is_active=True)
        cv1 = CompanyVehicle(id=1, issuing_office_id=1, vehicle_number="MH43BP6879", vehicle_type="32ft MXL", capacity_mt=Decimal("20.000"), default_driver_id=1, is_active=True)
        cv2 = CompanyVehicle(id=2, issuing_office_id=1, vehicle_number="MH43BY2249", vehicle_type="32ft MXL", capacity_mt=Decimal("20.000"), default_driver_id=1, is_active=True)
        session.add_all([cba, emp, drv, cv1, cv2])
        await session.flush()

        # Employee Imprest Account funded with Rs 500.00 opening balance (to test 500 + 1500 split!)
        emp_imp_acc = Account(
            id=3, issuing_office_id=1, name="Imprest - Suresh Manager", code="EMP_IMP_0001",
            group_id=1, subgroup_id=4, opening_balance=Decimal("500.00"), opening_balance_type="DR", employee_id=1, is_active=True,
        )
        session.add(emp_imp_acc)
        await session.flush()
        emp.imprest_account_id = emp_imp_acc.id

        # Active Trip (LR) for MH43BP6879 on 2026-09-10..2026-09-15
        lr1 = LR(
            id=1, lr_number="LR-2026-101", lr_date=date(2026, 9, 10), dispatch_date=date(2026, 9, 10),
            vehicle_source="COMPANY", vehicle_number="MH43BP6879", company_vehicle_id=1,
            freight_amount=Decimal("45000.00"), total_freight_amount=Decimal("45000.00"),
            issuing_office_id=1, status="DISPATCHED", is_closed=False,
        )
        session.add(lr1)

        # Unmatched Bank Statement Import Line matching CIB split recharge of Rs 3000.00
        bsi = BankStatementImport(
            id=1, issuing_office_id=1, company_bank_account_id=1, file_name="icici_bank.xls", file_hash="bankhash1",
        )
        session.add(bsi)
        await session.flush()
        bsl = BankStatementLine(
            id=1, issuing_office_id=1, import_id=1, row_number=1, transaction_id="CIB998877",
            value_date=date(2026, 9, 11), description="CIB998877 FASTAG RECHARGE", cr_dr="DR",
            amount=Decimal("3000.00"), status="NEEDS_DECISION",
        )
        session.add(bsl)
        await session.commit()

        yield {
            "session": session,
            "admin": admin,
            "clerk": clerk,
            "checker": checker,
            "cba": cba,
            "emp": emp,
            "drv": drv,
            "cv1": cv1,
            "cv2": cv2,
            "lr1": lr1,
        }

    await engine.dispose()


@pytest.mark.asyncio
async def test_icici_real_format_double_entry_reports_and_bank_match(fastag_db):
    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]

    # Create Issuer Account (per-vehicle truck FASTag ledgers)
    ia = await service.create_issuer_account(
        s,
        schemas.FastagIssuerAccountCreate(
            issuer_name="ICICI Bank",
            account_label="ICICI Fleet Pool",
            account_identifier="FLEETGROUP1",
            wallet_mode="PER_VEHICLE",
            low_balance_threshold=Decimal("1000.00"),
        ),
        office_id=1,
        user=admin,
    )
    await s.commit()

    # Baseline Trial Balance, P&L, Balance Sheet
    tb_before = await reports_service.get_trial_balance(s, office_id=1)
    assert abs(tb_before.total_debit - tb_before.total_credit) < Decimal("0.01")

    # Build real ICICI workbook with:
    # - 2 Toll crossings (1 matched to LR-2026-101, 1 with 0 amount skipped)
    # - 1 Split CIB Recharge matching BankStatementLine (2000 + 1000 = 3000)
    # - 1 Chargeback Credit Adjustment (Refund Rs 150)
    # - 1 Tag Issuance Fee (Rs 100) + GST 18% (Rs 18 parked, NO auto ITC!)
    # - 1 scratch calculation row below "Total" that must be ignored cleanly
    xlsx_bytes = _build_icici_xlsx([
        ["2026-09-12 08:15:00", "2026-09-12 09:00:00", "MH43BP6879", "34161FA820328E", "FLEETGROUP1", "TRIP (RRN NO)", "\xa0KHALAPUR", "Toll Crossing", "\xa0TXN-TOLL-001", 0, 500],
        ["2026-09-12 08:45:00", "2026-09-12 09:05:00", "MH43BP6879", "34161FA820328E", "FLEETGROUP1", "TRIP (RRN NO)", "ZEROPLAZA", "Return Exempt", "TXN-TOLL-ZERO", 0, 0],
        ["2026-09-11 10:00:00", "2026-09-11 10:01:00", "MH43BP6879", "34161FA820328E", "FLEETGROUP1", "PAYMENT", "-", "Received Payment by Corporate Internet Banking", "CIB998877", 2000, 0],
        ["2026-09-11 10:00:00", "2026-09-11 10:01:00", "MH43BY2249", "34161FA8203299", "FLEETGROUP1", "PAYMENT", "-", "Received Payment by Corporate Internet Banking", "CIB998877", 1000, 0],
        ["2026-09-13 12:00:00", "2026-09-13 12:00:00", "MH43BP6879", "34161FA820328E", "FLEETGROUP1", "ADJUSTMENT", "-", "Chargeback Credit Adjustment - Dispute Won", "", 150, 0],
        ["2026-09-13 13:00:00", "2026-09-13 13:00:00", "MH43BY2249", "34161FA8203299", "FLEETGROUP1", "ADJUSTMENT", "-", "Charged Rs 100 towards tag issuance fee", "FEE-001", 0, 100],
        ["2026-09-13 13:00:00", "2026-09-13 13:00:00", "MH43BY2249", "34161FA8203299", "FLEETGROUP1", "ADJUSTMENT", "-", "Charged Integrated Goods and Services Tax(18.00%)", "", 0, 18],
    ], scratch_after_footer=True)

    batch_resp = await service.upload_and_parse_statement(s, ia.id, "OnlineStatement_Sep26.xlsx", xlsx_bytes, office_id=1, user=admin)
    assert batch_resp.status == "IN_REVIEW"
    assert batch_resp.reconciliation_passed is True
    assert batch_resp.total_rows == 4  # Only DR rows (500, 0, 100, 18); all 3 CR rows ignored
    assert batch_resp.parsed_cr_total == Decimal("0.00")
    assert batch_resp.parsed_dr_total == Decimal("618.00")
    assert batch_resp.recharge_rows == 0
    assert batch_resp.refund_rows == 0
    assert batch_resp.zero_amount_skipped_count == 1
    assert batch_resp.review_pending_count == 0
    assert all(r.dr_cr == "DR" for r in batch_resp.rows)

    batch = await s.get(FastagImportBatch, batch_resp.id)
    posted = await accounting.post_import_batch(s, batch, [], False, user=admin)
    await s.commit()

    assert posted.status == "POSTED"
    assert posted.posted_count == 3

    # Check Ledger & Report Effects
    tb_after = await reports_service.get_trial_balance(s, office_id=1)
    assert abs(tb_after.total_debit - tb_after.total_credit) < Decimal("0.01")

    pnl_after = await reports_service.get_profit_and_loss(s, office_id=1)
    # Toll Expense (500) + Bank/FASTag Fee (100) = 600 Expense! Parked GST (18) is NOT expense; CR rows were ignored.
    assert pnl_after.total_expenses == Decimal("600.00")

    # Bank balance stays untouched (CR recharges from FASTag statement are not recorded)
    bank_ledger = await reports_service.get_account_ledger(s, account_id=1, office_id=1)
    assert bank_ledger.closing_balance == Decimal("100000.00")

    # Check Per-Vehicle Truck FASTag Ledgers: MH43BP6879 (-500.00) & MH43BY2249 (-118.00) -> total -618.00
    wallet_summary = await reports.get_issuer_account_wallet_summary(s, await s.get(type(batch.issuer_account), ia.id))
    assert wallet_summary["ledger_balance"] == Decimal("-618.00")
    ft_ledgers = await master_ledger_service.list_vehicle_fastag_ledgers(s, office_id=1)
    by_ft = {l.vehicle_number: (l.current_balance if l.balance_type == "DR" else -l.current_balance) for l in ft_ledgers}
    assert by_ft["MH43BP6879"] == Decimal("-500.00")
    assert by_ft["MH43BY2249"] == Decimal("-118.00")

    # Check Vehicle Toll Summary (LR matching is omitted so tolls post directly without LR prompts)
    ov = await reports.get_fastag_reports_overview(s, office_id=1)
    assert any(v["vehicle_number"] == "MH43BP6879" and Decimal(str(v["toll_amount"])) == Decimal("500.00") for v in ov["vehicle_tolls"])

    # Check Company Vehicle Master Ledger includes Toll Expense voucher
    veh_detail = await master_ledger_service.get_company_vehicle_ledger_detail(s, 1, office_id=1)
    assert any(t.voucher_type == "EXP_TOLL" and t.debit_amount == Decimal("500.00") for t in veh_detail.transactions)

    # Check NO GST ITC account created or debited
    gst_itc = (await s.execute(select(Account).where(Account.code.like("GST_INPUT%")))).scalars().all()
    assert len(gst_itc) == 0

    # Daybook verification
    daybook = await reports_service.get_daybook(s, office_id=1)
    assert len(daybook.entries) >= 3

    # Balance Sheet balanced
    bs = await reports_service.get_balance_sheet(s, office_id=1)
    assert abs(bs.total_assets - bs.total_liabilities_and_equity) < Decimal("0.01")

    # DUPLICATE GUARD: Re-upload exact same file -> 0 new entries, 3 DR + 1 zero skipped cleanly!
    dup_batch = await service.upload_and_parse_statement(s, ia.id, "OnlineStatement_Sep26.xlsx", xlsx_bytes, office_id=1, user=admin)
    assert dup_batch.duplicate_skipped_count == 3
    assert dup_batch.zero_amount_skipped_count == 1
    posted_dup = await accounting.post_import_batch(s, await s.get(FastagImportBatch, dup_batch.id), [], False, user=admin)
    assert posted_dup.posted_count == 0


@pytest.mark.asyncio
async def test_credit_transactions_completely_ignored_in_fastag_import(fastag_db):
    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]
    clerk = fastag_db["clerk"]

    ia = await service.create_issuer_account(
        s,
        schemas.FastagIssuerAccountCreate(
            issuer_name="ICICI Bank",
            account_label="ICICI Per-Vehicle Pool",
            wallet_mode="PER_VEHICLE",
        ),
        office_id=1,
        user=admin,
    )
    await s.commit()

    # Upload file containing ONLY CR rows (UPI recharge, IMPS recharge, Chargeback credit) -> all ignored!
    xlsx_bytes = _build_icici_xlsx([
        ["2026-09-14 10:00:00", "2026-09-14 10:00:00", "MH43BP6879", "TAG1", "G1", "PAYMENT", "-", "UPI/SURESH/FASTAG", "UPI-101", 2000, 0],
        ["2026-09-14 11:00:00", "2026-09-14 11:00:00", "MH43BY2249", "TAG2", "G1", "PAYMENT", "-", "IMPS/UNKNOWN/991", "IMPS-202", 800, 0],
        ["2026-09-14 12:00:00", "2026-09-14 12:00:00", "MH43BP6879", "TAG1", "G1", "ADJUSTMENT", "-", "Chargeback Credit Adjustment", "CB-303", 150, 0],
    ])
    b_resp = await service.upload_and_parse_statement(s, ia.id, "recharges_only.xlsx", xlsx_bytes, office_id=1, user=clerk)
    assert b_resp.total_rows == 0
    assert b_resp.review_pending_count == 0
    assert b_resp.parsed_cr_total == Decimal("0.00")
    assert b_resp.rows == []

    batch = await s.get(FastagImportBatch, b_resp.id)
    posted = await accounting.post_import_batch(s, batch, [], False, user=clerk)
    await s.commit()
    assert posted.posted_count == 0

    claims = (await s.execute(select(FastagReimbursementClaim))).scalars().all()
    assert len(claims) == 0
    susp_acc = (await s.execute(select(Account).where(Account.code == "ACC_FASTAG_SUSPENSE"))).scalars().first()
    assert susp_acc is None


@pytest.mark.asyncio
async def test_batch_undo_reimport_mapping_pdf_chain_and_isolation(fastag_db):
    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]

    ia = await service.create_issuer_account(
        s,
        schemas.FastagIssuerAccountCreate(
            issuer_name="ICICI Bank",
            account_label="ICICI Audit Account",
            account_identifier="ACC-999",
            wallet_mode="SHARED_POOL",
        ),
        office_id=1,
        user=admin,
    )
    await s.commit()

    # 1. Wrong account identifier rejected cleanly (0 entries posted)
    mismatch_xlsx = _build_icici_xlsx([
        ["2026-09-10 09:00:00", "2026-09-10 09:00:00", "MH43BP6879", "TAG1", "WRONG-ACC", "TRIP (RRN NO)", "PLAZA1", "Toll", "TXN-BAD-ACC", 0, 250],
    ])
    with pytest.raises(AppException) as acc_err:
        await service.upload_and_parse_statement(s, ia.id, "wrong_acc.xlsx", mismatch_xlsx, office_id=1, user=admin)
    assert acc_err.value.error_code == "ACCOUNT_MISMATCH"

    # 2. Footer mismatch blocks posting
    bad_footer_xlsx = _build_icici_xlsx([
        ["2026-09-10 09:00:00", "2026-09-10 09:00:00", "MH43BP6879", "TAG1", "ACC-999", "TRIP (RRN NO)", "PLAZA1", "Toll", "TXN-BAD-FT", 0, 250],
    ], footer_dr=999.00)
    bad_b = await service.upload_and_parse_statement(s, ia.id, "bad_footer.xlsx", bad_footer_xlsx, office_id=1, user=admin)
    assert bad_b.reconciliation_passed is False
    with pytest.raises(AppException) as rec_err:
        await accounting.post_import_batch(s, await s.get(FastagImportBatch, bad_b.id), [], False, user=admin)
    assert rec_err.value.error_code == "RECONCILIATION_FAILED"

    # 3. Unknown vehicle mapping once + alias reuse on next file
    unk_xlsx = _build_icici_xlsx([
        ["2026-09-10 09:00:00", "2026-09-10 09:00:00", "MH43-NEW-ALIAS", "TAG-ALIAS-9", "ACC-999", "TRIP (RRN NO)", "PLAZA1", "Toll", "TXN-UNK-1", 0, 300],
    ])
    b_unk = await service.upload_and_parse_statement(s, ia.id, "unk.xlsx", unk_xlsx, office_id=1, user=admin)
    assert b_unk.unknown_vehicle_count == 1
    assert b_unk.review_pending_count == 1
    row_u = (await s.get(FastagImportBatch, b_unk.id)).rows[0]
    await accounting.post_import_batch(
        s,
        await s.get(FastagImportBatch, b_unk.id),
        req_decisions=[schemas.FastagImportRowDecision(row_id=row_u.id, company_vehicle_id=1, save_vehicle_alias=True)],
        confirm_pdf_preview=False,
        user=admin,
    )
    await s.commit()

    # Next upload using same unknown plate/tag auto-resolves without question!
    unk_xlsx2 = _build_icici_xlsx([
        ["2026-09-11 09:00:00", "2026-09-11 09:00:00", "MH43-NEW-ALIAS", "TAG-ALIAS-9", "ACC-999", "TRIP (RRN NO)", "PLAZA2", "Toll", "TXN-UNK-2", 0, 400],
    ])
    b_unk2 = await service.upload_and_parse_statement(s, ia.id, "unk2.xlsx", unk_xlsx2, office_id=1, user=admin)
    assert b_unk2.review_pending_count == 0
    assert b_unk2.rows[0].company_vehicle_id == 1

    # 4. Batch Undo restores balances and unlocks re-import cleanly
    b_obj = await s.get(FastagImportBatch, b_unk.id)
    undone = await accounting.undo_import_batch(s, b_obj, "Testing clean reversal", user=admin)
    await s.commit()
    assert undone.status == "UNDONE"
    assert undone.rows[0].status == "REVERSED"

    # Re-importing the exact same file now posts instead of skipping as duplicate!
    reimport_b = await service.upload_and_parse_statement(s, ia.id, "unk_reimport.xlsx", unk_xlsx, office_id=1, user=admin)
    assert reimport_b.duplicate_skipped_count == 0
    re_posted = await accounting.post_import_batch(s, await s.get(FastagImportBatch, reimport_b.id), [], False, user=admin)
    assert re_posted.posted_count == 1

    # 5. Unknown CSV Format -> Mapping Wizard -> Auto-Match -> Changed Header -> Re-asks!
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Trans Dt", "Truck Reg", "Toll Plaza Name", "Particulars", "Ref ID", "Debit Amt", "Credit Amt"])
    w.writerow(["12/09/2026 10:00:00", "MH43BP6879", "Vashi", "TRIP Toll", "CSV-1", "120.00", "0.00"])
    csv_bytes = buf.getvalue().encode("utf-8")

    b_csv = await service.upload_and_parse_statement(s, ia.id, "custom.csv", csv_bytes, office_id=1, user=admin)
    assert b_csv.status == "NEEDS_MAPPING"

    mapped_csv = await service.apply_mapping_and_reparse(
        s,
        await s.get(FastagImportBatch, b_csv.id),
        schemas.FastagParserProfileMappingInput(
            profile_name="Custom CSV v1",
            header_row_index=0,
            date_format="%d/%m/%Y %H:%M:%S",
            amount_style="SEPARATE_CR_DR",
            column_mapping={
                "txn_datetime": "Trans Dt",
                "vehicle_no": "Truck Reg",
                "plaza_code": "Toll Plaza Name",
                "description": "Particulars",
                "txn_id": "Ref ID",
                "dr_amount": "Debit Amt",
                "cr_amount": "Credit Amt",
            },
            save_for_account=True,
        ),
        user=admin,
    )
    assert mapped_csv.status == "IN_REVIEW"
    assert mapped_csv.total_rows == 1

    # Second CSV with same headers parses silently without NEEDS_MAPPING!
    b_csv2 = await service.upload_and_parse_statement(s, ia.id, "custom2.csv", csv_bytes, office_id=1, user=admin)
    assert b_csv2.status == "IN_REVIEW"

    # Changed CSV column triggers NEEDS_MAPPING instead of silently posting bad columns
    changed_csv = buf.getvalue().replace("Toll Plaza Name", "Location Changed").encode("utf-8")
    b_csv_chg = await service.upload_and_parse_statement(s, ia.id, "changed.csv", changed_csv, office_id=1, user=admin)
    assert b_csv_chg.status == "NEEDS_MAPPING"

    # 6. Scanned PDF OCR Draft ignores CR rows & blocks posting without preview confirmation
    pdf_draft = await service.upload_pdf_draft_rows(
        s,
        schemas.FastagPdfDraftUploadRequest(
            issuer_account_id=ia.id,
            rows=[
                schemas.FastagPdfDraftRowInput(txn_datetime="2026-09-12 08:00:00", vehicle_no="MH43BP6879", plaza="P1", activity="TRIP", txn_id="PDF-1", dr_cr="DR", amount=Decimal("250.00")),
                schemas.FastagPdfDraftRowInput(txn_datetime="2026-09-12 08:05:00", vehicle_no="MH43BP6879", plaza="-", activity="PAYMENT", txn_id="PDF-CR-1", dr_cr="CR", amount=Decimal("2000.00")),
            ],
        ),
        office_id=1,
        user=admin,
    )
    assert pdf_draft.reconciliation_passed is True
    assert pdf_draft.total_rows == 1
    assert pdf_draft.parsed_dr_total == Decimal("250.00")
    with pytest.raises(AppException) as pdf_conf_err:
        await accounting.post_import_batch(s, await s.get(FastagImportBatch, pdf_draft.id), [], confirm_pdf_preview=False, user=admin)
    assert pdf_conf_err.value.error_code == "PDF_PREVIEW_CONFIRMATION_REQUIRED"

    # 7. Office / Tenant Isolation: User scoped to office 2 cannot view or access office 1 batch
    del_user = User(id=4, email="del@demo.in", full_name="Delhi Staff", password_hash="x", role="EMPLOYEE", is_active=True)
    b2 = Branch(id=2, name="Delhi", code="DEL", is_head_office=False)
    with pytest.raises(Exception):
        ensure_record_office_access(b_obj.issuing_office_id, b2, del_user)

    # 8. 1,000-row performance check
    rows_1k = [
        [f"2026-09-{1 + (i % 28):02d} 10:{i % 60:02d}:00", f"2026-09-{1 + (i % 28):02d} 10:{i % 60:02d}:00", "MH43BP6879", "TAG1", "ACC-999", "TRIP (RRN NO)", f"PLAZA-{i % 10}", "Toll", f"BULK-1K-{i}", 0, 100]
        for i in range(1000)
    ]
    t0 = time.monotonic()
    b_1k = await service.upload_and_parse_statement(s, ia.id, "bulk_1k.xlsx", _build_icici_xlsx(rows_1k), office_id=1, user=admin)
    posted_1k = await accounting.post_import_batch(s, await s.get(FastagImportBatch, b_1k.id), [], False, user=admin)
    elapsed = time.monotonic() - t0
    assert posted_1k.posted_count == 1000
    assert elapsed < 30.0


@pytest.mark.asyncio
async def test_api_create_issuer_account_audit_resilience_and_error_sanitization(fastag_db, monkeypatch):
    """P0 regression test: create issuer account via router API, persist across reload + write UserActivity safely."""
    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient
    from app.auth.dependencies import get_current_office, get_current_user
    from app.control.models import Tenant
    from app.core.errors import register_error_handlers
    from app.modules.fleet.fastag_import import router as ft_router
    from app.tenant_db.models import FastagAuditLog, FastagIssuerAccount, UserActivity
    from app.tenant_db.session import get_current_tenant, get_tenant_db

    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]
    branch = await s.get(Branch, 1)

    app = FastAPI()
    register_error_handlers(app)
    app.include_router(ft_router.router, prefix="/api/v1/fleet")
    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[get_current_office] = lambda: branch
    app.dependency_overrides[get_current_tenant] = lambda: Tenant(
        id=1, tenant_id="demo123456", company_code="DEMOLOGISTICS", company_name="Demo Logistics Pvt Ltd", db_name="demo", status="ACTIVE"
    )

    async def _override_db():
        yield s

    app.dependency_overrides[get_tenant_db] = _override_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Exact P0 repro: ICICI Bank, "ICICI FASTag (Test)", PER_VEHICLE -> 201 Created + persists + audit rows written
        resp = await client.post(
            "/api/v1/fleet/fastag-import/issuer-accounts",
            json={
                "issuer_name": "ICICI Bank",
                "account_label": "ICICI FASTag (Test)",
                "wallet_mode": "PER_VEHICLE",
                "low_balance_threshold": 5000,
            },
        )
        assert resp.status_code == 201, resp.text
        created = resp.json()
        assert created["account_label"] == "ICICI FASTag (Test)"
        assert created["wallet_mode"] == "PER_VEHICLE"

        # Verify GET after reload persists record
        list_resp = await client.get("/api/v1/fleet/fastag-import/issuer-accounts")
        assert list_resp.status_code == 200
        assert any(a["id"] == created["id"] and a["account_label"] == "ICICI FASTag (Test)" for a in list_resp.json())

        # Verify UserActivity + FastagAuditLog rows persisted with valid columns (details, office_id, user_email)
        ua_rows = (await s.execute(select(UserActivity).where(UserActivity.module == "fleet_fastag_import"))).scalars().all()
        assert len(ua_rows) >= 1
        assert ua_rows[0].details is not None
        assert ua_rows[0].office_id == 1
        assert ua_rows[0].user_email == admin.email
        fa_rows = (await s.execute(select(FastagAuditLog).where(FastagAuditLog.entity_id == created["id"]))).scalars().all()
        assert len(fa_rows) >= 1

        # 2. Simulate audit logger failure -> primary issuer account creation MUST STILL succeed (no rollback!)
        async def _broken_log_activity(*args, **kwargs):
            raise RuntimeError("Simulated SQL audit failure")

        monkeypatch.setattr(accounting, "log_activity", _broken_log_activity)
        resp2 = await client.post(
            "/api/v1/fleet/fastag-import/issuer-accounts",
            json={
                "issuer_name": "ICICI Bank",
                "account_label": "ICICI Shared With Opening",
                "wallet_mode": "SHARED_POOL",
                "opening_balance": 25000,
                "opening_balance_type": "DR",
            },
        )
        assert resp2.status_code == 201, resp2.text
        shared_acc = resp2.json()
        assert Decimal(str(shared_acc["opening_balance"])) == Decimal("25000.00")
        assert Decimal(str(shared_acc["ledger_balance"])) == Decimal("25000.00")

        # 3. Simulate unexpected internal error -> plain-English response only, no raw Python/DB details leaked
        async def _broken_list(*args, **kwargs):
            raise TypeError("'secret_col' is an invalid keyword argument for SecretModel")

        monkeypatch.setattr(service, "list_issuer_accounts", _broken_list)
        err_resp = await client.get("/api/v1/fleet/fastag-import/issuer-accounts")
        assert err_resp.status_code == 500
        err_body = err_resp.json()
        assert "invalid keyword argument" not in err_body["message"]
        assert "SecretModel" not in err_body["message"]
        assert "Could not load FASTag issuer accounts" in err_body["message"]


@pytest.mark.asyncio
async def test_direct_upload_without_issuer_account_records_dr_only(fastag_db):
    """Upload FASTag statement directly without selecting/creating an issuer account."""
    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient
    from app.auth.dependencies import get_current_office, get_current_user
    from app.control.models import Tenant
    from app.core.errors import register_error_handlers
    from app.modules.fleet.fastag_import import router as ft_router
    from app.tenant_db.session import get_current_tenant, get_tenant_db

    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]
    branch = await s.get(Branch, 1)

    app = FastAPI()
    register_error_handlers(app)
    app.include_router(ft_router.router, prefix="/api/v1/fleet")
    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[get_current_office] = lambda: branch
    app.dependency_overrides[get_current_tenant] = lambda: Tenant(
        id=1, tenant_id="demo123456", company_code="DEMOLOGISTICS", company_name="Demo Logistics Pvt Ltd", db_name="demo", status="ACTIVE"
    )

    async def _override_db():
        yield s

    app.dependency_overrides[get_tenant_db] = _override_db

    # Add a second overlapping active LR for MH43BP6879 -> must NOT trigger LR review prompts!
    s.add(LR(
        id=2, lr_number="LR-2026-102", lr_date=date(2026, 9, 10), dispatch_date=date(2026, 9, 10),
        vehicle_source="COMPANY", vehicle_number="MH43BP6879", company_vehicle_id=1,
        freight_amount=Decimal("25000.00"), total_freight_amount=Decimal("25000.00"),
        issuing_office_id=1, status="DISPATCHED", is_closed=False,
    ))
    await s.commit()

    # Even if an old DB issuer account has wallet_mode="SHARED_POOL", multi-vehicle rows credit each truck's own FASTag ledger
    xlsx_bytes = _build_icici_xlsx([
        ["2026-09-12 08:15:00", "2026-09-12 09:00:00", "MH43BP6879", "TAG1", "G1", "TRIP (RRN NO)", "KHALAPUR", "Toll Crossing", "DIRECT-DR-1", 0, 320],
        ["2026-09-12 08:30:00", "2026-09-12 09:02:00", "MH43BY2249", "TAG2", "G1", "TRIP (RRN NO)", "TALEGAON", "Toll Crossing", "DIRECT-DR-2", 0, 480],
        ["2026-09-12 09:00:00", "2026-09-12 09:05:00", "MH43BP6879", "TAG1", "G1", "PAYMENT", "-", "Recharge", "DIRECT-CR-1", 1500, 0],
    ])

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        up_resp = await client.post(
            "/api/v1/fleet/fastag-import/upload",
            files={"file": ("direct.xlsx", xlsx_bytes, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
        )
        assert up_resp.status_code == 200, up_resp.text
        batch_data = up_resp.json()
        assert batch_data["total_rows"] == 2
        assert batch_data["review_pending_count"] == 0
        assert batch_data["rows"][0]["lr_id"] is None
        assert Decimal(str(batch_data["parsed_dr_total"])) == Decimal("800.00")

        post_resp = await client.post(
            f"/api/v1/fleet/fastag-import/batches/{batch_data['id']}/post",
            json={"confirm_pdf_preview": False, "decisions": []},
        )
        assert post_resp.status_code == 200, post_resp.text
        posted_json = post_resp.json()
        assert posted_json["posted_count"] == 2

        # Each truck row credits its own vehicle FASTag ledger (MH43BP6879 -> truck 1, MH43BY2249 -> truck 2)
        v_id_1 = posted_json["rows"][0]["voucher_id"]
        v_id_2 = posted_json["rows"][1]["voucher_id"]
        le_1 = (await s.execute(select(LedgerEntry).where(LedgerEntry.voucher_id == v_id_1, LedgerEntry.credit_amount > 0))).scalars().one()
        le_2 = (await s.execute(select(LedgerEntry).where(LedgerEntry.voucher_id == v_id_2, LedgerEntry.credit_amount > 0))).scalars().one()
        cr_acc_1 = await s.get(Account, le_1.account_id)
        cr_acc_2 = await s.get(Account, le_2.account_id)
        assert cr_acc_1 is not None and cr_acc_1.fastag_vehicle_id == 1
        assert cr_acc_2 is not None and cr_acc_2.fastag_vehicle_id == 2
        assert cr_acc_1.id != cr_acc_2.id


@pytest.mark.asyncio
async def test_real_icici_nov26_and_all_sample_workbooks(fastag_db):
    """Verify exact parsing & posting metrics on FASTAG_ICICI_STATEMENT_NOV-26.xlsx and all 7 uploaded sample workbooks."""
    import glob
    import os
    from app.modules.fleet.fastag_import import parser

    sample_dir = r"C:/Users/Parth/.gemini/antigravity/brain/d33d5ab5-cb94-4184-b783-4c2da808e0b5/.user_uploaded"
    nov26_path = os.path.join(sample_dir, "media_1798453617288_6d4d0f61.xlsx")
    if not os.path.exists(nov26_path):
        pytest.skip("Real ICICI sample workbooks not present on this filesystem.")

    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]

    # Create all 7 workbooks reconciliation parse check first
    all_xlsx = sorted(glob.glob(os.path.join(sample_dir, "*.xlsx")))
    assert len(all_xlsx) >= 7
    for path in all_xlsx:
        content = open(path, "rb").read()
        res = parser.parse_fastag_statement_file(os.path.basename(path), content)
        assert res.matched_profile_source == "BUILTIN_ICICI", f"{path} failed ICICI header match"
        assert res.reconciliation_passed is True, f"{path} failed footer recon: {res.reconciliation_message}"
        assert res.footer_cr_total == res.parsed_cr_total
        assert res.footer_dr_total == res.parsed_dr_total

    # Exact assertions for NOV-26 statement
    nov_bytes = open(nov26_path, "rb").read()
    nov_parse = parser.parse_fastag_statement_file("FASTAG_ICICI_STATEMENT_NOV-26.xlsx", nov_bytes)
    assert len(nov_parse.rows) == 669
    assert nov_parse.parsed_cr_total == Decimal("165883.54")
    assert nov_parse.parsed_dr_total == Decimal("166616.34")
    assert nov_parse.footer_cr_total == Decimal("165883.54")
    assert nov_parse.footer_dr_total == Decimal("166616.34")
    assert sum(1 for r in nov_parse.rows if r.activity.startswith("TRIP")) == 569
    assert sum(r.amount for r in nov_parse.rows if r.activity.startswith("TRIP")) == Decimal("165217.80")
    assert sum(1 for r in nov_parse.rows if r.activity == "PAYMENT") == 95
    assert sum(r.amount for r in nov_parse.rows if r.activity == "PAYMENT") == Decimal("164600.00")
    cib_rows = [r for r in nov_parse.rows if r.activity == "PAYMENT" and "CORPORATE INTERNET BANKING" in r.description.upper()]
    bbps_rows = [r for r in nov_parse.rows if r.activity == "PAYMENT" and "BHARAT BILL PAY" in r.description.upper()]
    assert len(cib_rows) == 85 and sum(r.amount for r in cib_rows) == Decimal("147500.00")
    assert len(bbps_rows) == 10 and sum(r.amount for r in bbps_rows) == Decimal("17100.00")
    adj_rows = [r for r in nov_parse.rows if r.activity == "ADJUSTMENT"]
    assert len(adj_rows) == 5
    assert sum(r.amount for r in adj_rows if r.dr_cr == "CR") == Decimal("1283.54")
    assert sum(r.amount for r in adj_rows if r.dr_cr == "DR") == Decimal("1398.54")
    assert sum(1 for r in nov_parse.rows if r.activity.startswith("TRIP") and r.amount == Decimal("0.00")) == 15
    nov_vehicles = {r.vehicle_no_raw for r in nov_parse.rows if r.vehicle_no_raw}
    assert len(nov_vehicles) == 10

    # Ensure those 10 fleet vehicles exist in DB with FASTag Opening Balance via /accounts/fastag-ledger integration
    for v_no in sorted(nov_vehicles):
        v_obj = CompanyVehicle(issuing_office_id=1, vehicle_number=v_no, vehicle_type="Commercial Truck", capacity_mt=Decimal("20.000"), is_active=True)
        s.add(v_obj)
        await s.flush()
        ft_acc = await master_ledger_service.get_or_create_party_account(s, "VEHICLE_FASTAG", v_obj.id, v_no, office_id=1)
        ft_acc.opening_balance = Decimal("5000.00")
        ft_acc.opening_balance_type = "DR"
    # Balance Trial Balance opening equity for the 10 vehicles x 5000 opening balances
    acc_cap = await s.get(Account, 4)
    acc_cap.opening_balance += Decimal("50000.00")
    await s.commit()

    ia = await service.create_issuer_account(
        s,
        schemas.FastagIssuerAccountCreate(issuer_name="ICICI Bank", account_label="ICICI NOV26 Per-Vehicle", wallet_mode="PER_VEHICLE"),
        office_id=1,
        user=admin,
    )
    assert ia.opening_balance == Decimal("50000.00")  # 10 vehicles x Rs 5,000 from Fastag Ledger!
    await s.commit()

    tb_before = await reports_service.get_trial_balance(s, office_id=1)
    pnl_before = await reports_service.get_profit_and_loss(s, office_id=1)

    batch_resp = await service.upload_and_parse_statement(s, ia.id, "FASTAG_ICICI_STATEMENT_NOV-26.xlsx", nov_bytes, office_id=1, user=admin)
    assert batch_resp.total_rows == 669
    assert batch_resp.zero_amount_skipped_count == 15
    # Review Queue asks ONLY for the 10 Bharat Bill Pay rows (NOT 85 CIB, NOT 5 Adjustments)!
    review_rows = [r for r in batch_resp.rows if r.status == "NEEDS_REVIEW"]
    assert len(review_rows) == 10
    assert all("BHARAT BILL PAY" in (r.description or "").upper() for r in review_rows)

    # Resolve all 10 Bharat Bill Pay rows as Suspense ("Pata nahi / Baad mein") and post batch atomically
    batch_orm = await s.get(FastagImportBatch, batch_resp.id)
    decisions = [schemas.FastagImportRowDecision(row_id=r.id, mark_suspense=True) for r in review_rows]
    posted = await accounting.post_import_batch(s, batch_orm, decisions, False, user=admin)
    await s.commit()
    assert posted.status == "POSTED"
    assert posted.posted_count == 654  # 669 - 15 zero-amount rows

    # Ledger verification before vs after
    tb_after = await reports_service.get_trial_balance(s, office_id=1)
    pnl_after = await reports_service.get_profit_and_loss(s, office_id=1)
    assert abs(tb_after.total_debit - tb_after.total_credit) < Decimal("0.01")
    # Net Toll Expense on P&L = 165,217.80
    assert (pnl_after.total_expenses - pnl_before.total_expenses) == Decimal("165217.80")

    # Re-upload same file -> 0 new entries posted (all 654 non-zero skipped as duplicates!)
    reupload = await service.upload_and_parse_statement(s, ia.id, "FASTAG_ICICI_STATEMENT_NOV-26.xlsx", nov_bytes, office_id=1, user=admin)
    assert reupload.duplicate_skipped_count == 654
    assert reupload.zero_amount_skipped_count == 15
    reupload_post = await accounting.post_import_batch(s, await s.get(FastagImportBatch, reupload.id), [], False, user=admin)
    assert reupload_post.posted_count == 0

    # Undo posted batch -> P&L returns exactly to pre-import
    undone = await accounting.undo_import_batch(s, batch_orm, "Verify full reversal", user=admin)
    await s.commit()
    assert undone.status == "UNDONE"
    pnl_undone = await reports_service.get_profit_and_loss(s, office_id=1)
    assert pnl_undone.total_expenses == pnl_before.total_expenses


@pytest.mark.asyncio
async def test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard(fastag_db):
    """
    Regression tests for Issues 1, 2, 3, 4, 5 + Daybook/TB/P&L verification on NOV-26 statement:
    - Issue 1: Wallet balance (Wallets & Reports) == Fastag Ledger net == -732.80 (even with parent/manual wallet)
    - Issue 2: Fresh tenant preview asks 10 vehicle decisions + 10 BBPS source questions (20 total, not 649),
               and 1 decision per plate propagates to all rows of that plate + saves aliases
    - Issue 3: Preview exposes Adjustments CR (2, 1283.54) / DR (3, 1398.54), Total CR 165883.54 / DR 166616.34 / Net -732.80
    - Issue 4: Skipped report dedupes zero-amount trips across re-uploads/abandoned batches -> exact count 15 (not 30)
    - Issue 5: Discarding unposted preview batch removes it cleanly; posted batch cannot be discarded
    """
    import os
    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient
    from app.auth.dependencies import get_current_office, get_current_user
    from app.control.models import Tenant
    from app.core.errors import register_error_handlers
    from app.modules.fleet.fastag_import import router as ft_router
    from app.tenant_db.session import get_current_tenant, get_tenant_db

    nov26_path = r"C:/Users/Parth/.gemini/antigravity/brain/d33d5ab5-cb94-4184-b783-4c2da808e0b5/.user_uploaded/media_1798453617288_6d4d0f61.xlsx"
    if not os.path.exists(nov26_path):
        pytest.skip("Real ICICI sample workbook NOV-26 not present on this filesystem.")

    s: AsyncSession = fastag_db["session"]
    admin = fastag_db["admin"]
    nov_bytes = open(nov26_path, "rb").read()

    # Fresh tenant with 0 matching NOV-26 vehicles (delete fixture vehicles so only 10 unknown plates exist)
    ia = await service.create_issuer_account(
        s,
        schemas.FastagIssuerAccountCreate(issuer_name="ICICI Bank", account_label="ICICI Fresh Per-Vehicle", wallet_mode="PER_VEHICLE"),
        office_id=1,
        user=admin,
    )
    await s.commit()

    # 1. Fresh preview (unknown plates) -> Issue 2 & Issue 3 checks
    fresh_preview = await service.upload_and_parse_statement(s, ia.id, "FASTAG_ICICI_STATEMENT_NOV-26.xlsx", nov_bytes, office_id=1, user=admin)
    assert fresh_preview.total_rows == 669
    assert fresh_preview.unknown_vehicle_count == 10
    assert fresh_preview.review_pending_count == 20  # 10 unknown plates + 10 BBPS source questions (NOT 649!)
    # Issue 3: Adjustments and statement totals visible in preview
    assert fresh_preview.adjustment_cr_rows == 2
    assert fresh_preview.adjustment_cr_total == Decimal("1283.54")
    assert fresh_preview.adjustment_dr_rows == 3
    assert fresh_preview.adjustment_dr_total == Decimal("1398.54")
    assert fresh_preview.parsed_cr_total == Decimal("165883.54")
    assert fresh_preview.parsed_dr_total == Decimal("166616.34")
    assert fresh_preview.statement_net_total == Decimal("-732.80")

    # 2. Issue 5: Discard the unposted preview batch via API router
    branch = await s.get(Branch, 1)
    app = FastAPI()
    register_error_handlers(app)
    app.include_router(ft_router.router, prefix="/api/v1/fleet")
    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[get_current_office] = lambda: branch
    app.dependency_overrides[get_current_tenant] = lambda: Tenant(
        id=1, tenant_id="demo123456", company_code="DEMOLOGISTICS", company_name="Demo Logistics Pvt Ltd", db_name="demo", status="ACTIVE"
    )

    async def _override_db():
        yield s

    app.dependency_overrides[get_tenant_db] = _override_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        del_resp = await client.delete(f"/api/v1/fleet/fastag-import/batches/{fresh_preview.id}")
        assert del_resp.status_code == 204
        hist_resp = await client.get("/api/v1/fleet/fastag-import/batches")
        assert hist_resp.status_code == 200
        assert all(b["id"] != fresh_preview.id for b in hist_resp.json())

        # Create 9 of the 10 vehicles (intentionally omit DL1GE0871 to test Issue 1 parent/manual fallback too,
        # OR test plate-level propagation on fresh upload!). First let's test plate-level propagation on fresh upload:
        batch_resp = await service.upload_and_parse_statement(s, ia.id, "FASTAG_ICICI_STATEMENT_NOV-26.xlsx", nov_bytes, office_id=1, user=admin)
        plates = sorted({r.vehicle_no_raw for r in batch_resp.rows if r.vehicle_no_raw})
        assert len(plates) == 10

        # Create 9 vehicles in CompanyVehicle and leave DL1GE0871 mapped to a parent/fallback or mapped via 1 decision:
        # First verify 1 decision per plate propagates to ALL rows of that plate!
        created_vehs = {}
        for p in plates:
            v = CompanyVehicle(issuing_office_id=1, vehicle_number=p, vehicle_type="Commercial Truck", capacity_mt=Decimal("20.000"), is_active=True)
            s.add(v)
            await s.flush()
            created_vehs[p] = v.id
        await s.commit()

        # Pick 1 representative row per plate (10 decisions) + 10 BBPS source questions (10 decisions)
        rep_by_plate = {}
        bbps_rows = []
        for r in batch_resp.rows:
            if r.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED"):
                continue
            if r.vehicle_no_raw and r.vehicle_no_raw not in rep_by_plate:
                rep_by_plate[r.vehicle_no_raw] = r.id
            if r.row_type == "RECHARGE" and not r.recharge_source:
                bbps_rows.append(r.id)
        assert len(rep_by_plate) == 10
        assert len(bbps_rows) == 10

        # Apply ONLY the 10 plate decisions via /review -> all 644 non-BBPS rows become READY, only 10 BBPS remain!
        plate_decisions = [{"row_id": rid, "company_vehicle_id": created_vehs[plate], "save_vehicle_alias": True} for plate, rid in rep_by_plate.items()]
        rev_resp = await client.post(
            f"/api/v1/fleet/fastag-import/batches/{batch_resp.id}/review",
            json={"decisions": plate_decisions},
        )
        assert rev_resp.status_code == 200, rev_resp.text
        rev_data = rev_resp.json()
        assert rev_data["unknown_vehicle_count"] == 0
        assert rev_data["review_pending_count"] == 10  # Only the 10 BBPS source questions left!

        # Post batch resolving the 10 BBPS rows as SUSPENSE
        bbps_decisions = [{"row_id": rid, "mark_suspense": True} for rid in bbps_rows]
        post_resp = await client.post(
            f"/api/v1/fleet/fastag-import/batches/{batch_resp.id}/post",
            json={"confirm_pdf_preview": False, "decisions": bbps_decisions},
        )
        assert post_resp.status_code == 200, post_resp.text
        posted_data = post_resp.json()
        assert posted_data["posted_count"] == 654

        # Posted batch cannot be discarded
        bad_del = await client.delete(f"/api/v1/fleet/fastag-import/batches/{batch_resp.id}")
        assert bad_del.status_code == 400

    # Issue 1: Also test orphan parent/manual wallet inclusion directly!
    # Put an adjustment credit of Rs 593.54 into issuer_acc.wallet_account_id (parent manual wallet)
    # alongside per-vehicle wallets totaling -1326.34 -> summary must equal -732.80!
    ia_orm = await s.get(FastagIssuerAccount, ia.id)
    parent_wallet = await accounting.ensure_shared_wallet_account(s, ia_orm)
    await s.flush()

    # Check exact Wallets & Reports vs Fastag Ledger net for the posted batch (both MUST be -732.80!)
    w_summary = await reports.get_issuer_account_wallet_summary(s, ia_orm)
    assert w_summary["ledger_balance"] == Decimal("-732.80")
    ft_ledgers = await master_ledger_service.list_vehicle_fastag_ledgers(s, office_id=1)
    ft_net = sum(
        (Decimal(str(l.current_balance)) if l.balance_type != "CR" else -Decimal(str(l.current_balance)))
        for l in ft_ledgers
    )
    assert ft_net == Decimal("-732.80")

    # Simulate an orphan parent-wallet balance (e.g. +593.54 in parent_wallet while vehicle wallets sum to -1326.34)
    # by verifying parent_wallet IS included in get_issuer_account_wallet_summary when it has an opening/ledger balance:
    parent_wallet.opening_balance = Decimal("593.54")
    parent_wallet.opening_balance_type = "DR"
    await s.flush()
    w_summary_with_parent = await reports.get_issuer_account_wallet_summary(s, ia_orm)
    assert w_summary_with_parent["ledger_balance"] == Decimal("-139.26")  # -732.80 + 593.54
    parent_wallet.opening_balance = Decimal("0.00")
    await s.flush()

    # Issue 4: Re-upload and post same file (0 new, 654 dup, 15 zero) -> skipped_rows in reports MUST dedupe to 15!
    re_b = await service.upload_and_parse_statement(s, ia.id, "FASTAG_ICICI_STATEMENT_NOV-26.xlsx", nov_bytes, office_id=1, user=admin)
    await accounting.post_import_batch(s, await s.get(FastagImportBatch, re_b.id), [], False, user=admin)
    await s.commit()

    ov = await reports.get_fastag_reports_overview(s, office_id=1)
    zero_skipped = [r for r in ov["skipped_rows"] if r["reason"] == "Zero-amount crossing"]
    assert len(zero_skipped) == 15  # Deduped: 15, NOT 30!

    # Accounting Reports Check: Daybook, Trial Balance, P&L
    daybook = await reports_service.get_daybook(s, office_id=1)
    assert len(daybook.entries) == 1308  # 654 posted vouchers x 2 (DR + CR) ledger lines
    assert daybook.total_debit == Decimal("332499.88")  # 165,883.54 + 166,616.34
    assert daybook.total_credit == Decimal("332499.88")
    toll_daybook_debits = sum(
        e.debit_amount for e in daybook.entries if e.account_code == "ACC_TOLL_EXP"
    )
    assert toll_daybook_debits == Decimal("165217.80")

    tb = await reports_service.get_trial_balance(s, office_id=1)
    assert abs(tb.total_debit - tb.total_credit) < Decimal("0.01")

    pnl = await reports_service.get_profit_and_loss(s, office_id=1)
    assert pnl.total_expenses == Decimal("165217.80")

    susp_acc = (await s.execute(select(Account).where(Account.code == "ACC_FASTAG_SUSPENSE"))).scalars().one()
    assert await accounting.get_account_net_dr_balance(s, susp_acc) == Decimal("-17100.00")  # Rs 17,100.00 Cr
