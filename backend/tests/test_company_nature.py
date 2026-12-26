"""Tests for Company Nature defaults and update rules."""
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.control.models import ControlBase
from app.modules.profile.schemas import CompanySettingUpdate
from app.modules.profile.service import get_company_setting, update_company_setting
from app.tenant_db.models import TenantBase, Branch


@pytest.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
        await conn.run_sync(ControlBase.metadata.create_all)

    session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False, autoflush=True)
    async with session_maker() as session:
        session.add(Branch(id=1, name="Delhi Hub", code="DEL", is_active=True, is_head_office=True))
        await session.commit()
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_company_nature_defaults_and_transport_locked(db_session: AsyncSession):
    initial = await get_company_setting(db_session, office_id=1)
    assert initial.nature_transport is True
    assert initial.nature_packing is False
    assert initial.nature_warehouse is False

    # Attempt to untick Transport while enabling Packing & Warehouse
    updated = await update_company_setting(
        db_session,
        CompanySettingUpdate(nature_transport=False, nature_packing=True, nature_warehouse=True),
        office_id=1,
    )
    assert updated.nature_transport is True
    assert updated.nature_packing is True
    assert updated.nature_warehouse is True

    # Deselect Packing and Warehouse
    toggled_off = await update_company_setting(
        db_session,
        CompanySettingUpdate(nature_packing=False, nature_warehouse=False),
        office_id=1,
    )
    assert toggled_off.nature_transport is True
    assert toggled_off.nature_packing is False
    assert toggled_off.nature_warehouse is False
