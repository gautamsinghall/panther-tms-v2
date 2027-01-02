import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.auth.dependencies import get_current_office, get_current_user
from app.control.models import Tenant
from app.control.service import initialize_tenant_schema_and_admin
from app.core.config import settings
from app.core.errors import register_error_handlers
from app.modules.general import router as general_router
from app.modules.transport import router as transport_router
from app.tenant_db.models import Branch, Location, User, Vendor
from app.tenant_db.session import get_current_tenant, get_tenant_db


@pytest.mark.asyncio
async def test_vendor_and_vehicle_owner_multiple_route_lanes(tmp_path, monkeypatch):
    sqlite_url = f"sqlite+aiosqlite:///{(tmp_path / 'route_lanes.db').as_posix()}"
    engine = create_async_engine(sqlite_url, echo=False)
    sm = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    monkeypatch.setattr(type(settings), "get_tenant_db_async_url", lambda _s, _db: sqlite_url)
    monkeypatch.setattr("app.control.service.get_tenant_session_maker", lambda _db: sm)

    await initialize_tenant_schema_and_admin(
        db_name="panther_route_lanes_test",
        company_name="Demo Logistics Pvt Ltd",
        admin_email="admin@demo.com",
        admin_password="Password123!",
        admin_full_name="Demo Admin",
    )

    async with sm() as s:
        hq = (await s.execute(select(Branch).where(Branch.is_head_office == True))).scalar_one()
        admin = (await s.execute(select(User).limit(1))).scalar_one()
        loc_mum = Location(country="India", state="Maharashtra", city_name="Mumbai", location_code="BOM", issuing_office_id=hq.id, is_active=True)
        loc_del = Location(country="India", state="Delhi", city_name="New Delhi", location_code="DEL", issuing_office_id=hq.id, is_active=True)
        loc_amd = Location(country="India", state="Gujarat", city_name="Ahmedabad", location_code="AMD", issuing_office_id=hq.id, is_active=True)
        s.add_all([loc_mum, loc_del, loc_amd])
        await s.commit()
        loc_ids = (loc_mum.id, loc_del.id, loc_amd.id)

    tenant = Tenant(
        id=1,
        tenant_id="demo123456",
        company_code="DEMOLOGISTICS",
        company_name="Demo Logistics Pvt Ltd",
        db_name="panther_route_lanes_test",
        status="ACTIVE",
    )
    app = FastAPI()
    register_error_handlers(app)
    app.include_router(general_router.router, prefix="/api/v1")
    app.include_router(transport_router.router, prefix="/api/v1")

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

    mum_id, del_id, amd_id = loc_ids
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Create Vendor with multiple route lanes (including a duplicate pair to verify deduplication)
        v_resp = await ac.post(
            "/api/v1/general/vendors",
            json={
                "name": "Highway Star Carriers",
                "phone": "9876500001",
                "route_lanes": [
                    {"from_location_id": mum_id, "to_location_id": del_id},
                    {"from_location_id": mum_id, "to_location_id": amd_id},
                    {"from_location_id": mum_id, "to_location_id": del_id},
                ],
            },
        )
        assert v_resp.status_code == 201, v_resp.text
        v_data = v_resp.json()
        assert len(v_data["route_lanes"]) == 2
        assert v_data["route_lanes"][0] == {
            "from_location_id": mum_id,
            "from_location_name": "Mumbai, Maharashtra",
            "to_location_id": del_id,
            "to_location_name": "New Delhi, Delhi",
        }
        assert v_data["route_lanes"][1]["to_location_name"] == "Ahmedabad, Gujarat"

        # Update Vendor route lanes
        v_upd = await ac.put(
            f"/api/v1/general/vendors/{v_data['id']}",
            json={
                "route_lanes": [
                    {"from_location_id": amd_id, "to_location_id": del_id},
                ],
            },
        )
        assert v_upd.status_code == 200, v_upd.text
        assert v_upd.json()["route_lanes"] == [
            {
                "from_location_id": amd_id,
                "from_location_name": "Ahmedabad, Gujarat",
                "to_location_id": del_id,
                "to_location_name": "New Delhi, Delhi",
            }
        ]

        # 2. Create Vehicle Owner with multiple route lanes
        vo_resp = await ac.post(
            "/api/v1/transport/vehicle-owners",
            json={
                "name": "Rathore Fleet Owner",
                "phone": "9829011223",
                "route_lanes": [
                    {"from_location_id": del_id, "to_location_id": mum_id},
                    {"from_location_id": amd_id, "to_location_id": mum_id},
                ],
            },
        )
        assert vo_resp.status_code == 201, vo_resp.text
        vo_data = vo_resp.json()
        assert len(vo_data["route_lanes"]) == 2
        assert vo_data["route_lanes"][0]["from_location_name"] == "New Delhi, Delhi"
        assert vo_data["route_lanes"][0]["to_location_name"] == "Mumbai, Maharashtra"

        # Update Vehicle Owner route lanes
        vo_upd = await ac.put(
            f"/api/v1/transport/vehicle-owners/{vo_data['id']}",
            json={
                "route_lanes": [
                    {"from_location_id": mum_id, "to_location_id": del_id},
                    {"from_location_id": del_id, "to_location_id": amd_id},
                ],
            },
        )
        assert vo_upd.status_code == 200, vo_upd.text
        assert len(vo_upd.json()["route_lanes"]) == 2

        # 3. Validation rejects same from/to or invalid location ID
        bad_same = await ac.post(
            "/api/v1/general/vendors",
            json={
                "name": "Bad Lane Vendor",
                "route_lanes": [{"from_location_id": mum_id, "to_location_id": mum_id}],
            },
        )
        assert bad_same.status_code == 400

        bad_loc = await ac.post(
            "/api/v1/transport/vehicle-owners",
            json={
                "name": "Bad Loc Owner",
                "phone": "9811112222",
                "route_lanes": [{"from_location_id": mum_id, "to_location_id": 999999}],
            },
        )
        assert bad_loc.status_code == 400

    # Verify auto-created Vendor from VehicleOwner also received initial route_lanes
    async with sm() as s:
        auto_vendor = (await s.execute(select(Vendor).where(Vendor.name == "Rathore Fleet Owner"))).scalar_one()
        assert len(auto_vendor.route_lanes) == 2

    await engine.dispose()
