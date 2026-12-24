import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from app.modules.home.service import get_business_overview
from app.modules.home.schemas import BusinessOverviewData, RecentOperationItem, MonthlyTrendPoint


@pytest.mark.asyncio
async def test_business_overview_handles_db_exception():
    mock_session = AsyncMock()
    mock_session.execute.side_effect = Exception("Database connection failure")
    res = await get_business_overview(mock_session, office_id=1, include_unassigned=True)
    assert isinstance(res, BusinessOverviewData)
    assert res.total_movements == 0
    assert res.net_billed_revenue == Decimal("0.00")
    assert len(res.monthly_trends) == 1


def test_business_overview_schema_null_resilience():
    # Verify that RecentOperationItem accepts null dates and vehicle numbers without 500 crashes
    item = RecentOperationItem(
        id=99,
        lr_number="LR-TEST-01",
        lr_date=None,
        consigner_name=None,
        consignee_name=None,
        origin_city=None,
        destination_city=None,
        vehicle_number=None,
        freight_amount=Decimal("0.00"),
        status=None,
    )
    assert item.lr_date is None
    assert item.vehicle_number is None
    assert item.lr_number == "LR-TEST-01"

    trend = MonthlyTrendPoint(period=None, revenue=Decimal("0.00"), trips=0, invoices=0)
    assert trend.period is None or trend.period == "N/A"


@pytest.mark.asyncio
async def test_business_overview_distinguishes_invoiced_sales_from_booked_lr_freight():
    """
    When LRs exist with freight > 0 but no Transport/General Invoices exist,
    net_billed_revenue must remain 0.00 while booked_freight_value captures LR freight.
    """
    from datetime import date
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker
    from app.tenant_db.models import TenantBase, Branch, Consigner, Consignee, LR, LRStatus

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)
        async with async_session() as session:
            session.add(Branch(id=1, code="DL", name="Delhi", is_head_office=True, is_active=True))
            session.add(Consigner(id=1, name="Shipper", is_active=True, issuing_office_id=1))
            session.add(Consignee(id=1, name="Receiver", is_active=True, issuing_office_id=1))
            await session.flush()
            session.add(
                LR(
                    lr_number="DL-LR-0001",
                    lr_date=date(2026, 9, 15),
                    consigner_id=1,
                    consignee_id=1,
                    vehicle_number="DL01AA1111",
                    freight_amount=Decimal("25000.00"),
                    total_freight_amount=Decimal("25000.00"),
                    status=LRStatus.BOOKED.value,
                    issuing_office_id=1,
                )
            )
            await session.commit()

            overview = await get_business_overview(session, office_id=1)
            assert overview.net_billed_revenue == Decimal("0.00")
            assert overview.invoice_count == 0
            assert overview.booked_freight_value == Decimal("25000.00")
            assert overview.monthly_trends[-1].revenue == Decimal("0.00")
            assert overview.monthly_trends[-1].booked_freight == Decimal("25000.00")
    finally:
        await engine.dispose()

