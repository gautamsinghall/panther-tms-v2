import asyncio
import pytest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.auth.dependencies import get_current_office, get_current_user
from app.auth.navigation import ALL_NAVIGATION_MODULES, build_user_navigation
from app.control.models import Tenant
from app.control.service import initialize_tenant_schema_and_admin
from app.core.config import settings
from app.core.errors import register_error_handlers
from app.modules.accounts import router as accounts_router, schemas as acc_schemas, service as acc_svc
from app.tenant_db.models import BillingClient, Branch, User, Vendor
from app.tenant_db.session import get_current_tenant, get_tenant_db


@pytest.mark.asyncio
async def test_home_ledger_nav_and_combined_recently_updated_order(tmp_path, monkeypatch):
    # 1. Navigation includes Home -> Ledger (/ledger)
    home_mod = next(m for m in ALL_NAVIGATION_MODULES if m["id"] == "home")
    assert any(it["href"] == "/ledger" and it["title"] == "Ledger" for it in home_mod["items"])

    sqlite_url = f"sqlite+aiosqlite:///{(tmp_path / 'home_ledger.db').as_posix()}"
    engine = create_async_engine(sqlite_url, echo=False)
    sm = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    monkeypatch.setattr(type(settings), "get_tenant_db_async_url", lambda _s, _db: sqlite_url)
    monkeypatch.setattr("app.control.service.get_tenant_session_maker", lambda _db: sm)

    await initialize_tenant_schema_and_admin(
        db_name="panther_home_ledger_test",
        company_name="Demo Logistics Pvt Ltd",
        admin_email="admin@demo.com",
        admin_password="Password123!",
        admin_full_name="Demo Admin",
    )

    async with sm() as s:
        hq = (await s.execute(select(Branch).where(Branch.is_head_office == True))).scalar_one()
        admin = (await s.execute(select(User).limit(1))).scalar_one()

        c1 = BillingClient(name="Alpha Logistics Client", state="Maharashtra", issuing_office_id=hq.id, is_active=True)
        c2 = BillingClient(name="Zeta Freight Client", state="Maharashtra", issuing_office_id=hq.id, is_active=True)
        v1 = Vendor(name="Latest Vendor Fleet", state="Maharashtra", issuing_office_id=hq.id, is_active=True)
        s.add_all([c1, c2, v1])
        await s.flush()

        # Stagger timestamps cleanly so recent update ordering is deterministic
        t_old = datetime.now(timezone.utc) - timedelta(hours=2)
        t_mid = datetime.now(timezone.utc) - timedelta(hours=1)
        t_new = datetime.now(timezone.utc)
        c1.updated_at = t_old
        c2.updated_at = t_mid
        v1.updated_at = t_old

        bank = await acc_svc.create_company_bank_account(
            s,
            acc_schemas.CompanyBankAccountCreate(
                bank_name="HDFC Bank",
                custom_bank_name="HDFC Primary",
                account_holder_name="Demo Logistics",
                account_number="50200012349999",
                account_type="Current",
                ifsc_code="HDFC0000123",
                issuing_office_id=hq.id,
                is_default=True,
            ),
            user_id=admin.id,
        )
        await s.commit()

        # Create a receipt on c1 -> updates c1 & bank ledger more recently, then update v1 even later
        await asyncio.sleep(0.02)
        await acc_svc.create_receipt_voucher(
            s,
            acc_schemas.ReceiptVoucherCreate(
                voucher_date=date(2027, 1, 2),
                billing_client_id=c1.id,
                amount=Decimal("500.00"),
                payment_mode="BANK",
                company_bank_account_id=bank.id,
                reference_number="UTR9988",
            ),
            user_id=admin.id,
            office_id=hq.id,
        )
        await asyncio.sleep(0.02)
        v1.updated_at = datetime.now(timezone.utc)
        await s.commit()

    tenant = Tenant(id=1, tenant_id="demo123456", company_code="DEMOLOGISTICS", company_name="Demo Logistics Pvt Ltd", db_name="panther_home_ledger_test", status="ACTIVE")
    app = FastAPI()
    register_error_handlers(app)
    app.include_router(accounts_router.router, prefix="/api/v1")

    async def override_db():
        async with sm() as s:
            yield s

    async def override_user():
        async with sm() as s:
            return (await s.execute(select(User).where(User.id == admin.id))).scalar_one()

    async def override_office():
        async with sm() as s:
            return (await s.execute(select(Branch).where(Branch.id == hq.id))).scalar_one()

    app.dependency_overrides[get_tenant_db] = override_db
    app.dependency_overrides[get_current_tenant] = lambda: tenant
    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_current_office] = override_office

    nav = build_user_navigation(admin, tenant, hq.id)
    home_nav = next(g for g in nav if g["id"] == "home")
    assert any(it["href"] == "/ledger" for it in home_nav["items"])

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/accounts/master-ledger/combined")
        assert resp.status_code == 200, resp.text
        rows = resp.json()

    categories_present = {r["category"] for r in rows}
    assert {"BILLING_CLIENT", "VENDOR", "COMPANY_BANK_ACCOUNT", "CASH_ACCOUNT", "DUTIES_AND_TAXES"}.issubset(categories_present)

    # First row must be the most recently updated ledger (Latest Vendor Fleet), followed by receipt-updated client/bank
    assert rows[0]["name"] == "Latest Vendor Fleet"
    top_names = [r["name"] for r in rows[:4]]
    assert "Alpha Logistics Client" in top_names
    assert rows.index(next(r for r in rows if r["name"] == "Alpha Logistics Client")) < rows.index(
        next(r for r in rows if r["name"] == "Zeta Freight Client")
    )

    await engine.dispose()
