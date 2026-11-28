import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.tenant_db.base import TenantBase
from app.tenant_db.models import Consignee, Consigner, Location, Branch
from app.modules.general.schemas import (
    ConsigneeCreate, ConsigneeUpdate, ConsigneeResponse,
    ConsignerCreate, ConsignerUpdate, ConsignerResponse,
)
from app.modules.general import service

@pytest.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session

    await engine.dispose()

@pytest.mark.asyncio
async def test_consignee_location_sync(db_session: AsyncSession):
    # 1. Create a Location
    loc = Location(
        country="India",
        state="Maharashtra",
        city_name="Pune",
        pincode="410501",
        is_active=True,
    )
    db_session.add(loc)
    await db_session.commit()
    await db_session.refresh(loc)

    # 2. Create Consignee with location_id
    data = ConsigneeCreate(
        name="Tata Motors",
        location_id=loc.id,
        address="Plot 42 MIDC",
    )
    consignee = await service.create_consignee(db_session, data)
    assert consignee.id is not None
    assert consignee.location_id == loc.id
    assert consignee.city == "Pune"
    assert consignee.state == "Maharashtra"
    assert consignee.pincode == "410501"
    assert consignee.location_name == "Pune, Maharashtra"
    assert "Pune, Maharashtra, 410501" in consignee.location_display

    # Verify Pydantic response serialization
    resp = ConsigneeResponse.model_validate(consignee)
    assert resp.location_id == loc.id
    assert resp.location_name == "Pune, Maharashtra"
    assert resp.city == "Pune"

    # 3. Create another Location and update consignee
    loc2 = Location(
        country="India",
        state="Gujarat",
        city_name="Ahmedabad",
        pincode="380001",
        is_active=True,
    )
    db_session.add(loc2)
    await db_session.commit()
    await db_session.refresh(loc2)

    update_data = ConsigneeUpdate(location_id=loc2.id)
    updated = await service.update_consignee(db_session, consignee.id, update_data)
    assert updated.location_id == loc2.id
    assert updated.city == "Ahmedabad"
    assert updated.state == "Gujarat"
    assert updated.pincode == "380001"

@pytest.mark.asyncio
async def test_consigner_location_sync(db_session: AsyncSession):
    loc = Location(
        country="India",
        state="Chhattisgarh",
        city_name="Raigarh",
        pincode="496001",
        is_active=True,
    )
    db_session.add(loc)
    await db_session.commit()
    await db_session.refresh(loc)

    data = ConsignerCreate(
        name="Jindal Steel",
        location_id=loc.id,
        address="Industrial Area",
    )
    consigner = await service.create_consigner(db_session, data)
    assert consigner.id is not None
    assert consigner.location_id == loc.id
    assert consigner.city == "Raigarh"
    assert consigner.state == "Chhattisgarh"
    assert consigner.pincode == "496001"

    resp = ConsignerResponse.model_validate(consigner)
    assert resp.location_id == loc.id
    assert resp.city == "Raigarh"
