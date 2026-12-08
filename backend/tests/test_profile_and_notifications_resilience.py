"""
Regression tests for production 500 fixes:
- company_settings auto-migration including issuing_office_id & aborted-tx recovery
- Fastag/counter queries rolling back on error before calling get_company_setting
- home/notifications isolating per-section query errors without 500ing
- company_isolation_migration covering all office-scoped tables
"""
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.tenant_db.base import TenantBase
import app.tenant_db.models  # noqa: F401
from app.tenant_db.models import Branch, LR, FastagWalletTransaction
from app.tenant_db.migrations.company_isolation_migration import (
    NEW_OFFICE_SCOPED_TABLES,
    ensure_company_isolation_schema,
)
from app.modules.profile import service as profile_service
from app.modules.home import service as home_service


@pytest.mark.asyncio
async def test_company_setting_auto_heals_missing_issuing_office_id():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.execute(text(
            "CREATE TABLE profile_branches (id INTEGER PRIMARY KEY, code VARCHAR(50), name VARCHAR(150), "
            "city VARCHAR(100), state VARCHAR(100), address TEXT, is_head_office BOOLEAN, is_active BOOLEAN)"
        ))
        # Legacy company_settings without issuing_office_id or API Center overrides
        await conn.execute(text(
            "CREATE TABLE company_settings (id INTEGER PRIMARY KEY, company_name VARCHAR(255) NOT NULL, "
            "gstin VARCHAR(15), pan VARCHAR(10), address TEXT, city VARCHAR(100), state VARCHAR(100), "
            "pincode VARCHAR(20), phone VARCHAR(50), email VARCHAR(255), bank_name VARCHAR(150), "
            "bank_account_no VARCHAR(50), bank_ifsc VARCHAR(20), bank_branch VARCHAR(150), "
            "website VARCHAR(255), logo_url TEXT, signature_url TEXT, signing_authority_name VARCHAR(255), "
            "signing_authority_designation VARCHAR(255), created_at DATETIME, updated_at DATETIME)"
        ))
        await conn.execute(text(
            "CREATE TABLE tax_api_transactions (id INTEGER PRIMARY KEY, issuing_office_id INTEGER, "
            "api_type VARCHAR(10), query_value VARCHAR(50), state_code VARCHAR(10), trade_name VARCHAR(255), "
            "legal_name VARCHAR(255), status VARCHAR(20), source VARCHAR(50), description VARCHAR(255), "
            "credits_deducted INTEGER, balance_after INTEGER, counter_after INTEGER, created_at DATETIME)"
        ))
        await conn.execute(text("INSERT INTO company_settings (id, company_name) VALUES (1, 'Legacy Co')"))

    Session = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with Session() as db:
        cs = await profile_service.get_company_setting(db)
        assert cs.company_name == "Legacy Co"
        api_cfg = await profile_service.get_api_center_setting(db)
        assert api_cfg.id == 1
        for counter_fn in (
            profile_service.get_gst_counter_info,
            profile_service.get_pan_counter_info,
            profile_service.get_rc_counter_info,
            profile_service.get_dl_counter_info,
        ):
            res = await counter_fn(db)
            assert res.total_lookups == 0

    await engine.dispose()


@pytest.mark.asyncio
async def test_fastag_wallet_rolls_back_before_company_setting(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    Session = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with Session() as db:
        # Simulate fastag_wallet_transactions missing issuing_office_id by dropping & recreating without it
        await db.execute(text("DROP TABLE fastag_wallet_transactions"))
        await db.execute(text(
            "CREATE TABLE fastag_wallet_transactions (id INTEGER PRIMARY KEY, transaction_type VARCHAR(20), "
            "api_calls_count INTEGER, rate_per_call NUMERIC, amount NUMERIC, vehicle_number VARCHAR(30), "
            "description VARCHAR(255), balance_after INTEGER, created_at DATETIME)"
        ))
        await db.commit()

        rollback_called = False
        orig_rollback = db.rollback

        async def spy_rollback():
            nonlocal rollback_called
            rollback_called = True
            await orig_rollback()

        monkeypatch.setattr(db, "rollback", spy_rollback)

        wallet = await profile_service.get_fastag_wallet_info(tenant_db=db, office_id=1)
        assert rollback_called is True
        assert wallet.cooldown_minutes == 10

    await engine.dispose()


@pytest.mark.asyncio
async def test_notifications_isolates_missing_column_without_500():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
        # Drop issuing_office_id on fleet_vehicle_documents to simulate un-migrated table
        await conn.execute(text("DROP TABLE fleet_vehicle_documents"))
        await conn.execute(text(
            "CREATE TABLE fleet_vehicle_documents (id INTEGER PRIMARY KEY, vehicle_number VARCHAR(30), "
            "doc_type VARCHAR(50), valid_till DATE)"
        ))

    Session = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with Session() as db:
        br = Branch(code="HQ", name="Head Office", is_head_office=True, is_active=True)
        db.add(br)
        await db.flush()
        db.add(LR(lr_number="LR-001", issuing_office_id=br.id, status="IN_TRANSIT", vehicle_number="DL01AA1111"))
        await db.commit()

        items = await home_service.get_real_notifications(session=db, office_id=br.id)
        assert any(item.id.startswith("lr-") for item in items)

    await engine.dispose()


@pytest.mark.asyncio
async def test_company_isolation_schema_covers_all_office_tables():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
        await ensure_company_isolation_schema(conn)
        for tbl in ("company_settings", "fastag_wallet_transactions", "fleet_vehicle_documents", "transport_fastag_trips"):
            assert tbl in NEW_OFFICE_SCOPED_TABLES
            cols = {r[1] for r in (await conn.execute(text(f"PRAGMA table_info({tbl})"))).fetchall()}
            assert "issuing_office_id" in cols

    await engine.dispose()


@pytest.mark.asyncio
async def test_fastag_wallet_shows_office_and_legacy_unassigned_history():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    Session = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with Session() as db:
        hq = Branch(code="HQ", name="Head Office", is_head_office=True, is_active=True)
        mum = Branch(code="MUM", name="Mumbai", is_head_office=False, is_active=True)
        db.add_all([hq, mum])
        await db.flush()

        db.add_all([
            FastagWalletTransaction(issuing_office_id=hq.id, transaction_type="DEBIT", vehicle_number="DL01AA1111", description="HQ fetch", balance_after=9),
            FastagWalletTransaction(issuing_office_id=None, transaction_type="DEBIT", vehicle_number="MH01BB2222", description="Legacy fetch", balance_after=8),
            FastagWalletTransaction(issuing_office_id=mum.id, transaction_type="DEBIT", vehicle_number="MH02CC3333", description="Mumbai fetch", balance_after=7),
        ])
        await db.commit()

        hq_wallet = await profile_service.get_fastag_wallet_info(tenant_db=db, office_id=hq.id)
        vehicles = {tx.vehicle_number for tx in hq_wallet.transactions}
        assert vehicles == {"DL01AA1111", "MH01BB2222"}

    await engine.dispose()
