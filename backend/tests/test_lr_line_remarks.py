"""Regression tests for LR Line Remarks / Special Notes persistence."""
from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.control.models import ControlBase
from app.modules.transport.schemas import LRCreate, LRUpdate
from app.modules.transport.service import create_lr, update_lr, _serialize_lr_invoice_items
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


def test_serialize_lr_invoice_items_keeps_remarks_and_excludes_blank_rows():
    items = _serialize_lr_invoice_items(
        [
            {"invoice_no": "", "eway_bill_number": "", "invoice_value": 0, "particulars": "Empty row", "remarks": ""},
            {"invoice_no": "", "eway_bill_number": "", "invoice_value": 0, "remarks": "Unload at Gate 2"},
        ]
    )
    assert len(items) == 1
    assert items[0]["remarks"] == "Unload at Gate 2"


@pytest.mark.asyncio
async def test_lr_line_remarks_persist_on_create_and_update(db_session: AsyncSession):
    data = LRCreate(
        billing_customer_id=1,
        consigner_id=1,
        consignee_id=1,
        origin_location_id=1,
        destination_location_id=1,
        vehicle_number="MH12ZZ0001",
        package_count=0,
        actual_weight_mt=Decimal("0.000"),
        chargeable_weight_mt=Decimal("0.000"),
        dispatch_date=date(2026, 12, 24),
        invoice_items=[
            {
                "invoice_no": "",
                "invoice_value": 0.0,
                "eway_bill_number": "",
                "remarks": "Unload before 5 PM at Gate 2",
            }
        ],
    )
    lr = await create_lr(db_session, data, user_id=1, office_id=1)
    assert len(lr.invoice_items) == 1
    assert lr.invoice_items[0]["remarks"] == "Unload before 5 PM at Gate 2"

    updated = await update_lr(
        db_session,
        lr.id,
        LRUpdate(
            invoice_items=[
                {
                    "invoice_no": "",
                    "invoice_value": 0.0,
                    "eway_bill_number": "",
                    "remarks": "Updated gate delivery note",
                }
            ]
        ),
    )
    assert len(updated.invoice_items) == 1
    assert updated.invoice_items[0]["remarks"] == "Updated gate delivery note"
