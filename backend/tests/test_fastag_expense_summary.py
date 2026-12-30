"""Tests for FASTag Expense summary endpoint used to autofill Trip Expense FASTag Toll Amount."""
from datetime import date
from decimal import Decimal
import os
import sys

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.auth.dependencies import get_current_office, get_current_user
from app.control.models import Tenant
from app.core.errors import register_error_handlers
from app.modules.fleet import router as fleet_router
from app.tenant_db.models import Branch, FastagExpense, TenantBase, User
from app.tenant_db.session import get_current_tenant, get_tenant_db


@pytest.mark.asyncio
async def test_fastag_expense_summary_filters_vehicle_date_and_office():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        b1 = Branch(id=1, name="Mumbai HQ", code="MUM", is_head_office=True, state="Maharashtra")
        b2 = Branch(id=2, name="Delhi Branch", code="DEL", is_head_office=False, state="Delhi")
        admin = User(id=1, email="admin@demo.in", full_name="Admin", password_hash="x", role="COMPANY_ADMIN", is_active=True)
        session.add_all([b1, b2, admin])
        await session.flush()

        session.add_all([
            FastagExpense(expense_number="FE-1", expense_date=date(2026, 9, 10), issuing_office_id=1, vehicle_number="MH43BP6879", amount=Decimal("320.50"), status="POSTED", is_void=False),
            FastagExpense(expense_number="FE-2", expense_date=date(2026, 9, 12), issuing_office_id=1, vehicle_number="MH-43 BP 6879", amount=Decimal("180.00"), status="POSTED", is_void=False),
            FastagExpense(expense_number="FE-3", expense_date=date(2026, 9, 11), issuing_office_id=1, vehicle_number="MH43BP6879", amount=Decimal("999.00"), status="VOIDED", is_void=True),
            FastagExpense(expense_number="FE-4", expense_date=date(2026, 9, 15), issuing_office_id=1, vehicle_number="MH43BP6879", amount=Decimal("500.00"), status="POSTED", is_void=False),
            FastagExpense(expense_number="FE-5", expense_date=date(2026, 9, 11), issuing_office_id=1, vehicle_number="MH43BY2249", amount=Decimal("400.00"), status="POSTED", is_void=False),
            FastagExpense(expense_number="FE-6", expense_date=date(2026, 9, 11), issuing_office_id=2, vehicle_number="MH43BP6879", amount=Decimal("250.00"), status="POSTED", is_void=False),
        ])
        await session.commit()

        app = FastAPI()
        register_error_handlers(app)
        app.include_router(fleet_router.router, prefix="/api/v1")
        app.dependency_overrides[get_current_user] = lambda: admin
        app.dependency_overrides[get_current_office] = lambda: b1
        app.dependency_overrides[get_current_tenant] = lambda: Tenant(
            id=1, tenant_id="demo123456", company_code="DEMOLOGISTICS", company_name="Demo", db_name="demo", status="ACTIVE"
        )

        async def _override_db():
            yield session

        app.dependency_overrides[get_tenant_db] = _override_db

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.get(
                "/api/v1/fleet/fastag-expenses/summary",
                params={"vehicle_number": "MH43BP6879", "from_date": "2026-09-10", "to_date": "2026-09-12"},
            )
            assert res.status_code == 200, res.text
            assert res.json() == {"total_amount": "500.50", "count": 2}

            res_empty = await client.get(
                "/api/v1/fleet/fastag-expenses/summary",
                params={"vehicle_number": "MH43BP6879", "from_date": "2026-09-14", "to_date": "2026-09-12"},
            )
            assert res_empty.status_code == 200
            assert res_empty.json() == {"total_amount": "0.00", "count": 0}

    await engine.dispose()
