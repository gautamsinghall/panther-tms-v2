import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.tenant_db.models import TenantBase, Branch, Location, User
from app.control.service import normalize_tenant_locations
from app.modules.general.service import list_locations_page
from app.modules.general.router import search_locations, get_location
from app.modules.ai.job_draft_service import resolve_or_create_job_location
from app.modules.ai.lr_draft_service import resolve_or_create_location


@pytest.mark.asyncio
async def test_preloaded_locations_constant_across_branches_and_normalized():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            b1 = Branch(id=1, code="DEL", name="Delhi", is_head_office=True, is_active=True)
            b2 = Branch(id=2, code="BOM", name="Mumbai", is_head_office=False, is_active=True)
            admin = User(id=1, email="admin@test.com", password_hash="x", full_name="Admin", role="COMPANY_ADMIN", is_active=True)

            # Simulate previously seeded default locations stamped with HQ office_id=1
            pre1 = Location(city_name="Kothimir", state="Telangana", pincode="504273", country="India", is_active=True, issuing_office_id=1)
            pre2 = Location(city_name="NDC Barkatpura", state="NA", pincode="500927", country="India", is_active=True, issuing_office_id=1)
            pre_del = Location(city_name="New Delhi", state="Delhi", pincode="110001", country="India", is_active=True, issuing_office_id=1)
            # Custom branch-scoped locations
            custom_b1 = Location(city_name="Delhi Yard", state="Delhi", location_code="DYD1", country="India", is_active=True, issuing_office_id=1)
            custom_b2 = Location(city_name="Navi Terminal", state="Maharashtra", location_code="NVT2", country="India", is_active=True, issuing_office_id=2)
            session.add_all([b1, b2, admin, pre1, pre2, pre_del, custom_b1, custom_b2])
            await session.commit()

            # Startup normalizer clears HQ office stamp on preloaded rows only
            await normalize_tenant_locations(session)

            refreshed_pre = (await session.execute(select(Location).where(Location.pincode == "110001"))).scalar_one()
            refreshed_b1 = (await session.execute(select(Location).where(Location.location_code == "DYD1"))).scalar_one()
            refreshed_b2 = (await session.execute(select(Location).where(Location.location_code == "NVT2"))).scalar_one()
            assert refreshed_pre.issuing_office_id is None
            assert refreshed_b1.issuing_office_id == 1
            assert refreshed_b2.issuing_office_id == 2

            # Listing under Branch 2 includes preloaded rows + Branch 2 custom (excludes Branch 1 custom)
            b2_items, b2_total = await list_locations_page(
                session, office_id=2, include_unassigned=True, page=1, page_size=50
            )
            b2_cities = {loc.city_name for loc in b2_items}
            assert b2_total == 4
            assert {"Kothimir", "NDC Barkatpura", "New Delhi", "Navi Terminal"} == b2_cities
            assert "Delhi Yard" not in b2_cities

            # Search endpoint under Branch 2 finds preloaded New Delhi
            hits = await search_locations(q="New Delhi", limit=20, current_user=admin, current_office=b2, db=session)
            assert any(loc.id == refreshed_pre.id for loc in hits)

            # Viewing a shared preloaded location is allowed under Branch 2
            got = await get_location(id=refreshed_pre.id, current_user=admin, current_office=b2, db=session)
            assert got.id == refreshed_pre.id

            # AI location resolvers under Branch 2 reuse preloaded location without duplicating
            job_loc = await resolve_or_create_job_location(session, "New Delhi", office_id=2)
            lr_loc = await resolve_or_create_location(session, "New Delhi", office_id=2)
            assert job_loc.id == refreshed_pre.id
            assert lr_loc.id == refreshed_pre.id
    finally:
        await engine.dispose()
