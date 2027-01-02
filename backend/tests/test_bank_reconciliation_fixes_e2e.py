import pytest
from datetime import date
from decimal import Decimal
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.auth.dependencies import get_current_office, get_current_user
from app.control.models import Tenant
from app.control.service import initialize_tenant_schema_and_admin
from app.core.config import settings
from app.core.errors import register_error_handlers
from app.modules.accounts import master_ledger_service, router as accounts_router, schemas as acc_schemas, service as acc_svc
from app.modules.reports import router as reports_router, service as rep_svc
from app.tenant_db.models import Account, BillingClient, Branch, LedgerEntry, User, UserActivity, Vendor, Voucher
from app.tenant_db.session import get_current_tenant, get_tenant_db


@pytest.fixture
async def recon_env(tmp_path, monkeypatch):
    sqlite_url = f"sqlite+aiosqlite:///{(tmp_path / 'recon_test.db').as_posix()}"
    engine = create_async_engine(sqlite_url, echo=False)
    sm = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    monkeypatch.setattr(type(settings), "get_tenant_db_async_url", lambda _s, _db: sqlite_url)
    monkeypatch.setattr("app.control.service.get_tenant_session_maker", lambda _db: sm)

    await initialize_tenant_schema_and_admin(
        db_name="panther_recon_test",
        company_name="Demo Logistics Pvt Ltd",
        admin_email="admin@demo.com",
        admin_password="Password123!",
        admin_full_name="Demo Admin",
    )

    async with sm() as s:
        hq = (await s.execute(select(Branch).where(Branch.is_head_office == True))).scalar_one()
        other_branch = Branch(name="Mumbai Branch", code="MUM", is_head_office=False, state="Maharashtra", is_active=True)
        s.add(other_branch)
        await s.flush()

        admin = (await s.execute(select(User).limit(1))).scalar_one()
        cash_acc = (await s.execute(select(Account).where(Account.code == "ACC_CASH"))).scalar_one()
        cash_acc.opening_balance = Decimal("16500.00")
        cash_acc.opening_balance_type = "DR"
        cap_acc = (await s.execute(select(Account).where(Account.code == "ACC_CAPITAL"))).scalar_one()
        cap_acc.opening_balance = Decimal("16500.00")
        cap_acc.opening_balance_type = "CR"

        client = BillingClient(name="Aster Trade Solutions", state="Maharashtra", issuing_office_id=hq.id, is_active=True)
        vendor = Vendor(name="TEST Vendor Co", state="Maharashtra", issuing_office_id=hq.id, is_active=True)
        s.add_all([client, vendor])
        await s.flush()

        ba_hdfc = await acc_svc.create_company_bank_account(
            s,
            acc_schemas.CompanyBankAccountCreate(
                bank_name="HDFC Bank",
                custom_bank_name="HDFC Bank (TEST)",
                account_holder_name="Demo Logistics",
                account_number="50200012341234",
                account_type="Current",
                ifsc_code="HDFC0000123",
                issuing_office_id=hq.id,
                is_default=True,
            ),
            user_id=admin.id,
        )
        ba_icici = await acc_svc.create_company_bank_account(
            s,
            acc_schemas.CompanyBankAccountCreate(
                bank_name="ICICI Bank",
                custom_bank_name="ICICI Bank (TEST)",
                account_holder_name="Demo Logistics",
                account_number="001100556677",
                account_type="Current",
                ifsc_code="ICIC0000011",
                issuing_office_id=hq.id,
                is_default=False,
            ),
            user_id=admin.id,
        )
        ba_mum = await acc_svc.create_company_bank_account(
            s,
            acc_schemas.CompanyBankAccountCreate(
                bank_name="Axis Bank",
                custom_bank_name="Axis Mumbai (TEST)",
                account_holder_name="Demo Logistics",
                account_number="998877665544",
                account_type="Current",
                ifsc_code="UTIB0000100",
                issuing_office_id=other_branch.id,
                is_default=True,
            ),
            user_id=admin.id,
        )

        # Legacy pre-migration entry (is_cleared=None) to prove we don't bulk-flip existing records
        legacy_v = Voucher(
            voucher_number="LEGACY-RV-0001",
            voucher_type="RECEIPT_VOUCHER",
            voucher_date=date(2026, 12, 1),
            party_name="Legacy Customer",
            total_amount=Decimal("100.00"),
            net_amount=Decimal("100.00"),
            paid_amount=Decimal("100.00"),
            balance_amount=Decimal("0.00"),
            payment_status="PAID",
            issuing_office_id=hq.id,
            company_bank_account_id=ba_hdfc.id,
            tax_breakup={"payment_mode": "BANK", "clearance_status": "CLEARED"},
        )
        s.add(legacy_v)
        await s.flush()
        debtors = (await s.execute(select(Account).where(Account.code == "ACC_SUNDRY_DEBTORS", Account.issuing_office_id == hq.id))).scalar_one()
        s.add_all([
            LedgerEntry(
                voucher_id=legacy_v.id,
                issuing_office_id=hq.id,
                account_id=ba_hdfc.account_id,
                entry_date=date(2026, 12, 1),
                debit_amount=Decimal("100.00"),
                credit_amount=Decimal("0.00"),
                is_cleared=None,
            ),
            LedgerEntry(
                voucher_id=legacy_v.id,
                issuing_office_id=hq.id,
                account_id=debtors.id,
                entry_date=date(2026, 12, 1),
                debit_amount=Decimal("0.00"),
                credit_amount=Decimal("100.00"),
                is_cleared=None,
            ),
        ])
        await s.flush()
        await s.execute(
            text("UPDATE accounts_ledger_entries SET is_cleared = NULL WHERE voucher_id = :vid"),
            {"vid": legacy_v.id},
        )
        await s.commit()

        state = {
            "sm": sm,
            "hq": hq,
            "other_branch": other_branch,
            "admin": admin,
            "client": client,
            "vendor": vendor,
            "ba_hdfc": ba_hdfc,
            "ba_icici": ba_icici,
            "ba_mum": ba_mum,
            "cash_acc": cash_acc,
            "active_office": hq,
        }

    app = FastAPI()
    register_error_handlers(app)
    app.include_router(accounts_router.router, prefix="/api/v1")
    app.include_router(reports_router.router, prefix="/api/v1")

    tenant = Tenant(id=1, tenant_id="demo123456", company_code="DEMOLOGISTICS", company_name="Demo Logistics Pvt Ltd", db_name="panther_recon_test", status="ACTIVE")

    async def override_db():
        async with sm() as session:
            yield session

    app.dependency_overrides[get_tenant_db] = override_db
    app.dependency_overrides[get_current_tenant] = lambda: tenant
    app.dependency_overrides[get_current_user] = lambda: state["admin"]
    app.dependency_overrides[get_current_office] = lambda: state["active_office"]

    state["app"] = app
    yield state
    await engine.dispose()


@pytest.mark.asyncio
async def test_issues_1_to_5_end_to_end(recon_env):
    app = recon_env["app"]
    sm = recon_env["sm"]
    hq = recon_env["hq"]
    other_branch = recon_env["other_branch"]
    client = recon_env["client"]
    vendor = recon_env["vendor"]
    ba_hdfc = recon_env["ba_hdfc"]
    ba_icici = recon_env["ba_icici"]
    ba_mum = recon_env["ba_mum"]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # --- Issue 1: Receipt, Payment, Contra default UNCLEARED on bank legs ---
        rv_res = await ac.post(
            "/api/v1/accounts/receipt-vouchers",
            json={
                "billing_client_id": client.id,
                "receipt_type": "ADVANCE",
                "payment_mode": "BANK",
                "bank_account_id": ba_hdfc.id,
                "voucher_date": "2027-01-02",
                "reference_number": "TESTUTR20270102",
                "amount": 1.0,
            },
        )
        assert rv_res.status_code == 201, rv_res.text
        rv = rv_res.json()
        assert rv["payment_status"] == "UNCLEARED"
        assert rv["tax_breakup"]["clearance_status"] == "UNCLEARED"

        pv_res = await ac.post(
            "/api/v1/accounts/payment-vouchers",
            json={
                "vendor_id": vendor.id,
                "payment_type": "ADVANCE",
                "payment_mode": "BANK",
                "bank_account_id": ba_hdfc.id,
                "voucher_date": "2027-01-02",
                "reference_number": "TESTPAY01",
                "amount": 10.0,
            },
        )
        assert pv_res.status_code == 201, pv_res.text
        pv = pv_res.json()
        assert pv["payment_status"] == "UNCLEARED"

        cv_res = await ac.post(
            "/api/v1/accounts/contra-vouchers",
            json={
                "contra_type": "BANK_TO_BANK",
                "source_account_id": ba_hdfc.account_id,
                "destination_account_id": ba_icici.account_id,
                "amount": 25.0,
                "voucher_date": "2027-01-02",
                "reference_number": "TESTCONTRA01",
            },
        )
        assert cv_res.status_code == 201, cv_res.text
        cv = cv_res.json()
        assert cv["payment_status"] == "UNCLEARED"

        # Cash receipt should be CLEARED / PAID
        cash_rv_res = await ac.post(
            "/api/v1/accounts/receipt-vouchers",
            json={
                "billing_client_id": client.id,
                "receipt_type": "ADVANCE",
                "payment_mode": "CASH",
                "voucher_date": "2027-01-02",
                "amount": 5.0,
            },
        )
        assert cash_rv_res.status_code == 201, cash_rv_res.text
        assert cash_rv_res.json()["payment_status"] == "PAID"

        # BRS on primary account (HDFC): legacy 100 cleared, RV(+1), PV(-10), CV(-25) uncleared
        brs_hdfc = (await ac.get("/api/v1/reports/bank-reconciliation?as_of_date=2027-01-02")).json()
        assert brs_hdfc["company_bank_account_id"] == ba_hdfc.id
        assert Decimal(str(brs_hdfc["balance_as_per_books"])) == Decimal("66.00")  # 100 + 1 - 10 - 25
        assert Decimal(str(brs_hdfc["uncredited_cheques"])) == Decimal("1.00")
        assert Decimal(str(brs_hdfc["unpresented_cheques"])) == Decimal("35.00")
        assert Decimal(str(brs_hdfc["computed_bank_statement_balance"])) == Decimal("100.00")  # Legacy cleared only
        assert brs_hdfc["uncleared_count"] == 3
        assert brs_hdfc["cleared_count"] == 1

        # Issue 3: Selector options scoped to HQ (excludes Axis Mumbai), switching to ICICI works
        bank_ids = {b["id"] for b in brs_hdfc["bank_accounts"]}
        assert bank_ids == {ba_hdfc.id, ba_icici.id}
        assert ba_mum.id not in bank_ids

        brs_icici = (await ac.get(f"/api/v1/reports/bank-reconciliation?company_bank_account_id={ba_icici.id}&as_of_date=2027-01-02")).json()
        assert brs_icici["company_bank_account_id"] == ba_icici.id
        assert Decimal(str(brs_icici["balance_as_per_books"])) == Decimal("25.00")
        assert Decimal(str(brs_icici["uncredited_cheques"])) == Decimal("25.00")
        assert Decimal(str(brs_icici["computed_bank_statement_balance"])) == Decimal("0.00")
        assert len(brs_icici["transactions"]) == 1

        # Cross-office access blocked
        mum_res = await ac.get(f"/api/v1/reports/bank-reconciliation?company_bank_account_id={ba_mum.id}")
        assert mum_res.status_code == 403

        # Mark RV cleared + Contra ICICI leg cleared (Contra HDFC leg stays uncleared -> PARTIALLY_CLEARED)
        rv_tx = next(t for t in brs_hdfc["transactions"] if t["voucher_number"] == rv["voucher_number"])
        clr_rv = await ac.post(f"/api/v1/reports/bank-reconciliation/entries/{rv_tx['id']}/clear", json={"clearance_date": "2027-01-03"})
        assert clr_rv.status_code == 200, clr_rv.text
        assert clr_rv.json()["is_cleared"] is True
        assert clr_rv.json()["clearance_date"] == "2027-01-03"

        cv_icici_tx = brs_icici["transactions"][0]
        clr_cv_leg = await ac.post(f"/api/v1/reports/bank-reconciliation/entries/{cv_icici_tx['id']}/clear", json={"clearance_date": "2027-01-04"})
        assert clr_cv_leg.status_code == 200

        async with sm() as s:
            cv_db = await s.get(Voucher, cv["id"])
            assert cv_db.payment_status == "PARTIALLY_CLEARED"
            audits = (await s.execute(select(UserActivity).where(UserActivity.action == "BANK_ENTRY_MARKED_CLEARED"))).scalars().all()
            assert len(audits) == 2

        # Re-check HDFC BRS after clearing RV (+1): cleared balance becomes 101.00
        brs_hdfc_after = (await ac.get("/api/v1/reports/bank-reconciliation?as_of_date=2027-01-02")).json()
        assert Decimal(str(brs_hdfc_after["computed_bank_statement_balance"])) == Decimal("101.00")

        # Unmark RV cleared -> returns to UNCLEARED & audit entry recorded and visible in BRS
        unclr_rv = await ac.post(f"/api/v1/reports/bank-reconciliation/entries/{rv_tx['id']}/unclear", json={"reason": "TEST unmark"})
        assert unclr_rv.status_code == 200
        assert unclr_rv.json()["is_cleared"] is False
        brs_hdfc_unmarked = (await ac.get("/api/v1/reports/bank-reconciliation?as_of_date=2027-01-02")).json()
        rv_tx_unmarked = next(t for t in brs_hdfc_unmarked["transactions"] if t["voucher_number"] == rv["voucher_number"])
        assert rv_tx_unmarked["is_cleared"] is False
        assert len(rv_tx_unmarked["audit_trail"]) == 2
        assert rv_tx_unmarked["audit_trail"][0]["action"] == "BANK_ENTRY_MARKED_UNCLEARED"
        assert rv_tx_unmarked["audit_trail"][0]["actor_name"] == "Demo Admin"
        assert rv_tx_unmarked["audit_trail"][1]["action"] == "BANK_ENTRY_MARKED_CLEARED"
        async with sm() as s:
            unclr_audits = (await s.execute(select(UserActivity).where(UserActivity.action == "BANK_ENTRY_MARKED_UNCLEARED"))).scalars().all()
            assert len(unclr_audits) == 1

        # --- Issue 2: Master Ledger View Ledger agrees with Reports > Ledger ---
        ml_det_res = await ac.get(f"/api/v1/accounts/master-ledger/company-bank-accounts/{ba_hdfc.id}")
        assert ml_det_res.status_code == 200, ml_det_res.text
        ml_det = ml_det_res.json()
        rep_led = (await ac.get(f"/api/v1/reports/ledger?account_id={ba_hdfc.account_id}")).json()
        assert Decimal(str(ml_det["closing_balance"])) == Decimal(str(rep_led["closing_balance"])) == Decimal("66.00")
        assert ml_det["closing_balance_type"] == rep_led["closing_balance_type"] == "DR"
        assert ml_det["total_transactions"] == len(rep_led["transactions"]) == 4

        # --- Issue 4: Cash-in-hand excluded from Bank Accounts, listed under Cash Accounts ---
        bank_dir = (await ac.get("/api/v1/accounts/master-ledger/company-bank-accounts")).json()
        assert all(b["account_type"] != "CASH" and b["account_number"] != "CASH" for b in bank_dir)
        cash_dir = (await ac.get("/api/v1/accounts/master-ledger/cash-accounts")).json()
        assert any(c["code"] == "ACC_CASH" and Decimal(str(c["current_balance"])) == Decimal("16505.00") for c in cash_dir)
        ml_sum = (await ac.get("/api/v1/accounts/master-ledger/summary")).json()
        assert ml_sum["company_bank_accounts"]["total_accounts"] == 2
        assert Decimal(str(ml_sum["company_bank_accounts"]["total_outstanding"])) == Decimal("91.00")  # 66 + 25
        assert Decimal(str(ml_sum["cash_accounts"]["total_outstanding"])) == Decimal("16505.00")

        # --- Issue 5: Debit/Credit Notes balance & unbalanced posting rejected ---
        dn_ok = await ac.post(
            "/api/v1/accounts/credit-debit-notes",
            json={
                "note_type": "DEBIT_NOTE",
                "note_category": "SALES_DEBIT_NOTE",
                "billing_client_id": client.id,
                "voucher_date": "2027-01-02",
                "is_gst_note": True,
                "total_taxable_amount": 1000.0,
                "tax_rate": 18.0,
                "tax_amount": 180.0,
                "cgst_amount": 90.0,
                "sgst_amount": 90.0,
                "igst_amount": 0.0,
                "net_amount": 1180.0,
                "narration": "TEST Balanced DN",
            },
        )
        assert dn_ok.status_code == 201, dn_ok.text

        dn_bad_split = await ac.post(
            "/api/v1/accounts/credit-debit-notes",
            json={
                "note_type": "DEBIT_NOTE",
                "note_category": "SALES_DEBIT_NOTE",
                "billing_client_id": client.id,
                "voucher_date": "2027-01-02",
                "is_gst_note": True,
                "total_taxable_amount": 1000.0,
                "tax_rate": 18.0,
                "tax_amount": 180.0,
                "cgst_amount": 90.0,
                "sgst_amount": 0.0,
                "igst_amount": 0.0,
                "net_amount": 1180.0,
                "narration": "TEST Bad GST Split",
            },
        )
        assert dn_bad_split.status_code == 400

        v_bad = await ac.post(
            "/api/v1/accounts/vouchers",
            json={
                "voucher_type": "DEBIT_NOTE",
                "voucher_date": "2027-01-02",
                "party_name": "TEST Unbalanced",
                "total_amount": 500.0,
                "tax_amount": 0.0,
                "net_amount": 1111.0,
            },
        )
        assert v_bad.status_code == 400

        tb = (await ac.get("/api/v1/reports/trial-balance?as_of_date=2027-01-02")).json()
        assert tb["is_balanced"] is True
        assert Decimal(str(tb["difference"])) == Decimal("0.00")

        async with sm() as s:
            unbal = await acc_svc.find_unbalanced_vouchers(s, office_id=hq.id)
            assert unbal == []
