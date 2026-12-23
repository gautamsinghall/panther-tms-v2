import pytest
from datetime import date
from decimal import Decimal
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.errors import AppException
from app.tenant_db.models import TenantBase, Branch, BillingClient, Consigner, Consignee, Location
from app.modules.settings.service import create_series_master, delete_series_master
from app.modules.settings.schemas import SeriesMasterCreate
from app.modules.settings.series_service import check_series_status, initialize_all_standard_series
from app.modules.general.service import list_vehicle_types, create_vehicle_type, update_vehicle_type
from app.modules.general.schemas import VehicleTypeCreate, VehicleTypeUpdate
from app.modules.transport.service import create_job, update_job, get_all_jobs, create_lr
from app.modules.transport.schemas import JobCreate, JobUpdate, LRCreate


@pytest.mark.asyncio
async def test_packing_job_series_branch_isolation_no_lr_and_vehicle_types():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            b1 = Branch(id=1, code="DEL", name="Delhi", is_head_office=True, is_active=True)
            b2 = Branch(id=2, code="BOM", name="Mumbai", is_head_office=False, is_active=True)
            bc = BillingClient(id=1, name="SolarGrid India Pvt Ltd", is_active=True, issuing_office_id=1)
            consigner = Consigner(id=1, name="Factory Alpha", is_active=True, issuing_office_id=1)
            consignee = Consignee(id=1, name="Port Terminal", is_active=True, issuing_office_id=1)
            loc_pack = Location(id=1, city_name="Noida", state="Uttar Pradesh", is_active=True)
            loc_pick = Location(id=2, city_name="Mundra", state="Gujarat", is_active=True)
            session.add_all([b1, b2, bc, consigner, consignee, loc_pack, loc_pick])
            await session.commit()

            # 1. Vehicle Types master auto-populates default truck types and allows adding custom ones
            vtypes = await list_vehicle_types(session, office_id=1)
            vt_names = {v.name for v in vtypes}
            assert {"32 FT MXL", "20 FT", "22 FT"}.issubset(vt_names)
            custom_vt = await create_vehicle_type(
                session,
                VehicleTypeCreate(name="32 FT HQ Container", code="32FT-HQ"),
                office_id=1,
            )
            updated_vt = await update_vehicle_type(session, custom_vt.id, VehicleTypeUpdate(description="High cube"))
            assert updated_vt.description == "High cube"

            # 2. Automatic standard initialization must NOT generate a PACKING_JOB series
            await initialize_all_standard_series(session, office_id=1, exclude_manual=True)
            pkg_check = await check_series_status(session, "PACKING_JOB", office_id=1)
            assert pkg_check["configured"] is False
            assert pkg_check["series_options"] == []

            # Creating a Packing Job without a configured PACKING_JOB series must fail
            with pytest.raises(AppException) as no_series_err:
                await create_job(
                    session,
                    JobCreate(
                        job_type="PACKING",
                        job_date=date(2026, 12, 23),
                        billing_client_id=1,
                        packing_pcs=100,
                    ),
                    office_id=1,
                )
            assert no_series_err.value.error_code == "SERIES_NOT_CONFIGURED"

            # 3. Create branch-specific PACKING_JOB series in Delhi (branch 1) and Mumbai (branch 2)
            del_pkg_series = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="PACKING_JOB",
                    issuing_office_id=1,
                    series_name="Delhi Packing Booklet",
                    prefix="DEL-PKG-",
                    starting_number=1,
                    end_number=500,
                    financial_year="2026-2027",
                    series_mode="MANUAL",
                    is_default=True,
                    is_active=True,
                ),
            )
            bom_pkg_series = await create_series_master(
                session,
                SeriesMasterCreate(
                    document_type="PACKING_JOB",
                    issuing_office_id=2,
                    series_name="Mumbai Packing Booklet",
                    prefix="BOM-PKG-",
                    starting_number=101,
                    end_number=300,
                    financial_year="2026-2027",
                    series_mode="MANUAL",
                    is_default=True,
                    is_active=True,
                ),
            )

            # Cross-branch series misuse must be blocked
            with pytest.raises(AppException) as cross_err:
                await create_job(
                    session,
                    JobCreate(
                        job_type="PACKING",
                        job_series_id=del_pkg_series["id"],
                        job_date=date(2026, 12, 23),
                        billing_client_id=1,
                    ),
                    office_id=2,
                )
            assert cross_err.value.error_code == "INVALID_PACKING_SERIES"

            # 4. Create Packing Jobs independently in both branches without Consigner/Consignee
            del_pkg = await create_job(
                session,
                JobCreate(
                    job_type="PACKING",
                    job_series_id=del_pkg_series["id"],
                    job_date=date(2026, 12, 23),
                    billing_client_id=1,
                    packing_pcs=500,
                    expected_pallets=20,
                    module_product="Mono PERC Solar Modules",
                    module_dimensions="2278 x 1134 x 30 mm",
                    pallet_dimensions="1200 x 1000 x 150 mm",
                    special_instructions="Moisture barrier wrap required",
                    packing_location_id=1,
                    packing_address="Sector 63, Noida",
                    packing_contact_person="Ramesh",
                    packing_mobile="9876543210",
                    pickup_location_id=2,
                    pickup_address="Gate 4, Mundra",
                    pickup_contact_person="Suresh",
                    pickup_mobile="9811223344",
                    vehicle_type="32 FT MXL",
                ),
                office_id=1,
            )
            assert del_pkg.job_type == "PACKING"
            assert del_pkg.job_number == "DEL-PKG-0001"
            assert del_pkg.consigner_id is None
            assert del_pkg.consignee_id is None
            assert del_pkg.packing_pcs == 500
            assert del_pkg.expected_pallets == 20
            assert del_pkg.vehicle_type == "32 FT MXL"

            bom_pkg = await create_job(
                session,
                JobCreate(
                    job_type="PACKING",
                    job_series_id=bom_pkg_series["id"],
                    job_date=date(2026, 12, 23),
                    billing_client_id=1,
                    module_product="Inverter Racks",
                    vehicle_type="22 FT",
                ),
                office_id=2,
            )
            assert bom_pkg.job_number == "BOM-PKG-0101"

            # Used PACKING_JOB series cannot be deleted (delete rule still enforced)
            with pytest.raises(AppException) as del_used_err:
                await delete_series_master(session, del_pkg_series["id"])
            assert del_used_err.value.error_code == "SERIES_IN_USE"

            # 5. Packing Job must NOT be linkable to an LR and must not interfere with Transport Jobs
            with pytest.raises(AppException) as lr_err:
                await create_lr(
                    session,
                    LRCreate(
                        job_id=del_pkg.id,
                        billing_customer_id=1,
                        consigner_id=1,
                        consignee_id=1,
                        vehicle_source="MARKET",
                        vehicle_number="DL01AB1234",
                    ),
                    office_id=1,
                )
            assert lr_err.value.error_code == "PACKING_JOB_NO_LR"

            updated_pkg = await update_job(session, del_pkg.id, JobUpdate(expected_pallets=24, vehicle_type="20 FT"))
            assert updated_pkg.expected_pallets == 24
            assert updated_pkg.vehicle_type == "20 FT"

            # Regular Transport Job creation continues working unchanged
            tr_job = await create_job(
                session,
                JobCreate(
                    job_type="TRANSPORT",
                    job_date=date(2026, 12, 23),
                    billing_client_id=1,
                    consigner_id=1,
                    consignee_id=1,
                    origin_location_id=1,
                    destination_location_id=2,
                    estimated_weight_mt=Decimal("18.500"),
                ),
                office_id=1,
            )
            assert tr_job.job_type == "TRANSPORT"
            assert tr_job.job_number == "DEL-JOB-0001"

            del_tr_list = await get_all_jobs(session, office_id=1, job_type="TRANSPORT")
            del_pkg_list = await get_all_jobs(session, office_id=1, job_type="PACKING")
            assert [j.id for j in del_tr_list] == [tr_job.id]
            assert [j.id for j in del_pkg_list] == [del_pkg.id]
    finally:
        await engine.dispose()
