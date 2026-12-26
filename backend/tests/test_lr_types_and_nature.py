"""Regression tests for Transport, Packing, and Warehouse LR types."""
from datetime import date
from decimal import Decimal
import pytest
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.control.models import ControlBase
from app.modules.transport.router import _build_lr_response
from app.modules.transport.schemas import LRCreate, LRUpdate
from app.modules.transport.service import create_lr, update_lr
from app.tenant_db.models import (
    TenantBase,
    Branch,
    SeriesMaster,
    BillingClient,
    Consigner,
    Consignee,
    Location,
    MarketVehicle,
)


@pytest.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
        await conn.run_sync(ControlBase.metadata.create_all)

    session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False, autoflush=True)
    async with session_maker() as session:
        session.add(Branch(id=1, name="Delhi Hub", code="DEL-01", is_active=True, is_head_office=True))
        session.add(
            SeriesMaster(
                id=1,
                document_type="LR",
                series_name="Default LR",
                prefix="LR-",
                starting_number=1,
                current_number=1,
                is_active=True,
                issuing_office_id=1,
            )
        )
        session.add(MarketVehicle(id=1, vehicle_number="MH12ZZ0001", vehicle_type="19ft Open Truck", capacity_mt=Decimal("10.000")))
        session.add(BillingClient(id=1, name="Rajasthan Logistics", code="RL01", is_active=True))
        session.add(Consigner(id=1, name="Consigner A", code="CA", is_active=True))
        session.add(Consignee(id=1, name="Consignee B", code="CB", is_active=True))
        session.add(Location(id=1, city_name="Delhi", state="Delhi", is_active=True))
        await session.commit()
        yield session

    await engine.dispose()


def test_transport_lr_still_requires_vehicle_number():
    with pytest.raises(ValidationError, match="Truck No."):
        LRCreate(
            lr_type="TRANSPORT",
            billing_customer_id=1,
            consigner_id=1,
            consignee_id=1,
            vehicle_number="",
        )


@pytest.mark.asyncio
async def test_packing_lr_submits_without_vehicle_or_driver(db_session: AsyncSession):
    data = LRCreate(
        lr_type="PACKING",
        billing_customer_id=1,
        consigner_id=1,
        consignee_id=1,
        origin_location_id=1,
        destination_location_id=1,
        vehicle_number="",
        package_count=25,
        space_sqft=Decimal("999.00"),  # Should be ignored/cleared for non-warehouse LR
        dispatch_date=date(2026, 12, 26),
    )
    lr = await create_lr(db_session, data, user_id=1, office_id=1)
    assert lr.lr_type == "PACKING"
    assert lr.vehicle_number is None
    assert lr.driver_name is None
    assert lr.package_count == 25
    assert lr.space_sqft is None

    resp = _build_lr_response(lr)
    assert resp.lr_type == "PACKING"
    assert resp.space_sqft is None
    assert resp.vehicle_number is None


@pytest.mark.asyncio
async def test_warehouse_lr_optional_space_sqft_and_no_packages_or_vehicle(db_session: AsyncSession):
    data_with_space = LRCreate(
        lr_type="WAREHOUSE",
        billing_customer_id=1,
        consigner_id=1,
        consignee_id=1,
        origin_location_id=1,
        destination_location_id=1,
        package_count=40,
        space_sqft=Decimal("1450.50"),
        dispatch_date=date(2026, 12, 26),
    )
    lr = await create_lr(db_session, data_with_space, user_id=1, office_id=1)
    assert lr.lr_type == "WAREHOUSE"
    assert lr.vehicle_number is None
    assert lr.package_count == 0
    assert lr.space_sqft == Decimal("1450.50")

    data_without_space = LRCreate(
        lr_type="WAREHOUSE",
        billing_customer_id=1,
        consigner_id=1,
        consignee_id=1,
        dispatch_date=date(2026, 12, 26),
    )
    lr_no_space = await create_lr(db_session, data_without_space, user_id=1, office_id=1)
    assert lr_no_space.lr_type == "WAREHOUSE"
    assert lr_no_space.space_sqft is None

    updated = await update_lr(db_session, lr_no_space.id, LRUpdate(space_sqft=Decimal("800.00")))
    assert updated.space_sqft == Decimal("800.00")
