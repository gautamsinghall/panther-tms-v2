"""Tests for auto-seeding preloaded billing Charge Heads under Misc Masters."""
import os
import sys

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.modules.misc import schemas, service
from app.tenant_db.models import Branch, TenantBase


@pytest.mark.asyncio
async def test_preloaded_charge_heads_seeded_and_deletable():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        b1 = Branch(id=1, name="Mumbai HQ", code="MUM", is_head_office=True, state="Maharashtra")
        b2 = Branch(id=2, name="Delhi Branch", code="DEL", is_head_office=False, state="Delhi")
        session.add_all([b1, b2])
        await session.commit()

        # 1. Existing custom charge head on office 1 should still allow preloaded defaults to seed
        await service.create_charge_head(
            session,
            schemas.ChargeHeadCreate(name="Custom Wharfage", code="CUSTOM_WHF", charge_type="ADDITION"),
            office_id=1,
        )

        items = await service.get_charge_heads(session, office_id=1)
        codes = {c.code for c in items}
        names = {c.name for c in items}
        assert "CUSTOM_WHF" in codes
        assert service.DEFAULT_CHARGE_HEAD_CODES.issubset(codes)
        assert {"Basic Freight", "Hamali / Loading Charges", "Unloading Charges", "Detention / Halting Charges", "Toll Charges", "Discount"}.issubset(names)

        # 2. Deleting a preloaded charge head keeps it deleted on subsequent reads
        toll_item = next(c for c in items if c.code == "TOLL")
        await service.delete_charge_head(session, toll_item.id)
        items_after_del = await service.get_charge_heads(session, office_id=1)
        assert all(c.code != "TOLL" for c in items_after_del)
        assert "FREIGHT" in {c.code for c in items_after_del}

        # 3. Office 2 gets its own isolated preloaded charge heads on first read
        items_b2 = await service.get_charge_heads(session, office_id=2)
        assert service.DEFAULT_CHARGE_HEAD_CODES.issubset({c.code for c in items_b2})

    await engine.dispose()
