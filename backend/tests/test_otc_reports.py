import pytest
from datetime import date
from decimal import Decimal
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.auth.dependencies import get_current_office, get_current_user
from app.auth.navigation import ALL_NAVIGATION_MODULES, build_user_navigation
from app.control.models import Plan, Tenant
from app.control.service import initialize_tenant_schema_and_admin
from app.core.config import settings
from app.core.errors import register_error_handlers
from app.modules.transport import router as transport_router, schemas as tr_schemas, service as tr_svc
from app.modules.transport_reports import router as tr_reports_router
from app.tenant_db.models import Branch, CompanyVehicle, Driver, OwnTruckChallanStatus, User
from app.tenant_db.session import get_current_tenant, get_tenant_db


@pytest.mark.asyncio
async def test_otc_register_and_pending_otc_report(tmp_path, monkeypatch):
    tr_mod = next(m for m in ALL_NAVIGATION_MODULES if m["id"] == "transport-reports")
    assert any(it["href"] == "/transport-reports/otc-register" and it["feature"] == "otc_register" for it in tr_mod["items"])
    assert any(it["href"] == "/transport-reports/pending-otc" and it["feature"] == "pending_otc" for it in tr_mod["items"])

    sqlite_url = f"sqlite+aiosqlite:///{(tmp_path / 'otc_reports.db').as_posix()}"
    engine = create_async_engine(sqlite_url, echo=False)
    sm = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    monkeypatch.setattr(type(settings), "get_tenant_db_async_url", lambda _s, _db: sqlite_url)
    monkeypatch.setattr("app.control.service.get_tenant_session_maker", lambda _db: sm)

    await initialize_tenant_schema_and_admin(
        db_name="panther_otc_reports_test",
        company_name="Demo Logistics Pvt Ltd",
        admin_email="admin@demo.com",
        admin_password="Password123!",
        admin_full_name="Demo Admin",
    )

    async with sm() as s:
        hq = (await s.execute(select(Branch).where(Branch.is_head_office == True))).scalar_one()
        admin = (await s.execute(select(User).limit(1))).scalar_one()

        cv1 = CompanyVehicle(vehicle_number="MH12AA1111", vehicle_type="32 FT", issuing_office_id=hq.id, is_active=True)
        cv2 = CompanyVehicle(vehicle_number="MH12BB2222", vehicle_type="20 FT", issuing_office_id=hq.id, is_active=True)
        drv = Driver(name="Ramesh Kumar", phone="9876543210", issuing_office_id=hq.id, is_active=True)
        s.add_all([cv1, cv2, drv])
        await s.flush()

        otc_open = await tr_svc.create_own_truck_challan(
            s,
            tr_schemas.OwnTruckChallanCreate(
                otc_number="OTC-2027-0001",
                otc_date=date(2027, 1, 2),
                company_vehicle_id=cv1.id,
                vehicle_number=cv1.vehicle_number,
                driver_id=drv.id,
                driver_name=drv.name,
                driver_phone=drv.phone,
                from_location="Mumbai",
                to_location="Delhi",
                opening_odometer_km=10000,
                market_hire_benchmark=Decimal("45000.00"),
            ),
            office_id=hq.id,
            current_user=admin,
        )
        otc_closed = await tr_svc.create_own_truck_challan(
            s,
            tr_schemas.OwnTruckChallanCreate(
                otc_number="OTC-2027-0002",
                otc_date=date(2027, 1, 2),
                company_vehicle_id=cv2.id,
                vehicle_number=cv2.vehicle_number,
                driver_id=drv.id,
                driver_name=drv.name,
                driver_phone=drv.phone,
                from_location="Pune",
                to_location="Surat",
                opening_odometer_km=5000,
                market_hire_benchmark=Decimal("22000.00"),
            ),
            office_id=hq.id,
            current_user=admin,
        )
        otc_closed.closing_odometer_km = 5420
        otc_closed.total_km = 420
        otc_closed.status = OwnTruckChallanStatus.CLOSED.value

        otc_cancelled = await tr_svc.create_own_truck_challan(
            s,
            tr_schemas.OwnTruckChallanCreate(
                otc_number="OTC-2027-0003",
                otc_date=date(2027, 1, 2),
                company_vehicle_id=cv1.id,
                vehicle_number=cv1.vehicle_number,
                driver_id=drv.id,
                driver_name=drv.name,
                from_location="Mumbai",
                to_location="Jaipur",
                market_hire_benchmark=Decimal("30000.00"),
            ),
            office_id=hq.id,
            current_user=admin,
        )
        otc_cancelled.status = OwnTruckChallanStatus.CANCELLED.value
        await s.commit()

    plan = Plan(code="PRO", name="Pro", price_monthly=0)
    tenant = Tenant(
        id=1,
        tenant_id="demo123456",
        company_code="DEMOLOGISTICS",
        company_name="Demo Logistics Pvt Ltd",
        db_name="panther_otc_reports_test",
        status="ACTIVE",
        plan=plan,
    )
    app = FastAPI()
    register_error_handlers(app)
    app.include_router(transport_router.router, prefix="/api/v1")
    app.include_router(tr_reports_router.router, prefix="/api/v1")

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
    tr_nav = next(g for g in nav if g["id"] == "transport-reports")
    assert any(it["href"] == "/transport-reports/otc-register" for it in tr_nav["items"])
    assert any(it["href"] == "/transport-reports/pending-otc" for it in tr_nav["items"])

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Full OTC Register returns all 3 OTCs with computed fields
        reg_res = await ac.get("/api/v1/transport-reports/otc-register?from_date=2027-01-01&to_date=2027-01-31")
        assert reg_res.status_code == 200, reg_res.text
        reg_rows = reg_res.json()
        assert len(reg_rows) == 3
        closed_row = next(r for r in reg_rows if r["otc_number"] == "OTC-2027-0002")
        assert closed_row["total_km"] == 420
        assert Decimal(str(closed_row["market_hire_benchmark"])) == Decimal("22000.00")
        assert Decimal(str(closed_row["own_vs_market_variance"])) == Decimal("22000.00")

        # 2. Register filter by vehicle_number and status
        veh_res = await ac.get("/api/v1/transport-reports/otc-register?vehicle_number=MH12BB2222&status=CLOSED")
        assert veh_res.status_code == 200
        assert [r["otc_number"] for r in veh_res.json()] == ["OTC-2027-0002"]

        # 3. Pending OTC Report excludes CLOSED and CANCELLED
        pend_res = await ac.get("/api/v1/transport-reports/pending-otc")
        assert pend_res.status_code == 200, pend_res.text
        pend_rows = pend_res.json()
        assert len(pend_rows) == 1
        assert pend_rows[0]["otc_number"] == otc_open.otc_number
        assert "Closing odometer reading pending." in pend_rows[0]["closure_blockers"]

    await engine.dispose()
