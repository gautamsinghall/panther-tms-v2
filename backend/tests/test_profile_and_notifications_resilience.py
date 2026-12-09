"""
Regression tests for profile settings, FASTag wallet isolation, and home/notifications resilience.
"""
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.tenant_db.base import TenantBase
import app.tenant_db.models  # noqa: F401
from app.tenant_db.models import Branch, LR, FastagWalletTransaction
from app.modules.profile import service as profile_service
from app.modules.home import service as home_service


@pytest.mark.asyncio
async def test_notifications_isolates_section_error_without_500():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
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
async def test_fastag_wallet_strictly_isolates_by_office():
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
            FastagWalletTransaction(issuing_office_id=mum.id, transaction_type="DEBIT", vehicle_number="MH02CC3333", description="Mumbai fetch", balance_after=7),
        ])
        await db.commit()

        hq_wallet = await profile_service.get_fastag_wallet_info(tenant_db=db, office_id=hq.id)
        vehicles = {tx.vehicle_number for tx in hq_wallet.transactions}
        assert vehicles == {"DL01AA1111"}

    await engine.dispose()
