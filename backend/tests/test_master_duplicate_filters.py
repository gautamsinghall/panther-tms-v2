import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.errors import AppException
from app.modules.general import service as general_service
from app.modules.general.schemas import (
    BillingClientCreate,
    BillingClientUpdate,
    ConsigneeCreate,
    ConsigneeUpdate,
    ConsignerCreate,
    ConsignerUpdate,
    LocationCreate,
    LocationUpdate,
    VendorCreate,
    VendorUpdate,
)
from app.modules.transport import service as transport_service
from app.modules.transport.schemas import (
    CompanyVehicleCreate,
    CompanyVehicleUpdate,
    MarketVehicleCreate,
    MarketVehicleUpdate,
)
from app.tenant_db.base import TenantBase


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
async def test_location_duplicate_filters(db_session: AsyncSession):
    loc1 = await general_service.create_location(
        db_session,
        LocationCreate(country="India", state="Maharashtra", city_name="Mumbai", pincode="400001"),
        office_id=1,
    )
    assert loc1.id is not None

    # Exact duplicate (case + whitespace insensitive)
    with pytest.raises(AppException) as exc:
        await general_service.create_location(
            db_session,
            LocationCreate(country="India", state=" maharashtra ", city_name="  mumbai ", pincode="400001"),
            office_id=1,
        )
    assert exc.value.status_code == 409
    assert "already exists" in exc.value.message.lower()

    # City + state without pincode when city+state already exists
    with pytest.raises(AppException) as exc_nop:
        await general_service.create_location(
            db_session,
            LocationCreate(country="India", state="Maharashtra", city_name="Mumbai"),
            office_id=1,
        )
    assert exc_nop.value.status_code == 409

    # Different pincode in same city is allowed
    loc2 = await general_service.create_location(
        db_session,
        LocationCreate(country="India", state="Maharashtra", city_name="Mumbai", pincode="400050"),
        office_id=1,
    )
    assert loc2.id != loc1.id

    # Update to colliding pincode fails
    with pytest.raises(AppException) as exc_upd:
        await general_service.update_location(db_session, loc2.id, LocationUpdate(pincode="400001"))
    assert exc_upd.value.status_code == 409

    # Activate/deactivate without changing location key succeeds
    deactivated = await general_service.update_location(db_session, loc2.id, LocationUpdate(is_active=False))
    assert deactivated.is_active is False


@pytest.mark.asyncio
async def test_party_duplicate_filters(db_session: AsyncSession):
    # Customer / Billing Client
    bc1 = await general_service.create_billing_client(db_session, BillingClientCreate(name="Tata Motors Ltd"), office_id=1)
    bc2 = await general_service.create_billing_client(db_session, BillingClientCreate(name="Reliance Logistics"), office_id=1)
    with pytest.raises(AppException) as exc_bc:
        await general_service.create_billing_client(db_session, BillingClientCreate(name="  tata motors ltd "), office_id=1)
    assert exc_bc.value.status_code == 409
    assert "already exists" in exc_bc.value.message.lower()
    with pytest.raises(AppException) as exc_bc_upd:
        await general_service.update_billing_client(db_session, bc2.id, BillingClientUpdate(name="TATA MOTORS LTD"))
    assert exc_bc_upd.value.status_code == 409
    bc_toggled = await general_service.update_billing_client(db_session, bc1.id, BillingClientUpdate(is_active=False))
    assert bc_toggled.is_active is False

    # Vendor
    v1 = await general_service.create_vendor(db_session, VendorCreate(name="ABC Fleet Carriers"), office_id=1)
    v2 = await general_service.create_vendor(db_session, VendorCreate(name="XYZ Roadlines"), office_id=1)
    with pytest.raises(AppException) as exc_v:
        await general_service.create_vendor(db_session, VendorCreate(name="abc fleet carriers"), office_id=1)
    assert exc_v.value.status_code == 409
    with pytest.raises(AppException) as exc_v_upd:
        await general_service.update_vendor(db_session, v2.id, VendorUpdate(name="ABC Fleet Carriers"))
    assert exc_v_upd.value.status_code == 409
    v_toggled = await general_service.update_vendor(db_session, v1.id, VendorUpdate(is_active=False))
    assert v_toggled.is_active is False

    # Consignee
    ce1 = await general_service.create_consignee(db_session, ConsigneeCreate(name="BlueDart Hub"), office_id=1)
    ce2 = await general_service.create_consignee(db_session, ConsigneeCreate(name="Delhivery Depot"), office_id=1)
    with pytest.raises(AppException) as exc_ce:
        await general_service.create_consignee(db_session, ConsigneeCreate(name="bluedart hub"), office_id=1)
    assert exc_ce.value.status_code == 409
    with pytest.raises(AppException):
        await general_service.update_consignee(db_session, ce2.id, ConsigneeUpdate(name="BlueDart Hub"))
    assert ce1.id is not None

    # Consigner (Consignor)
    cr1 = await general_service.create_consigner(db_session, ConsignerCreate(name="Jindal Steel"), office_id=1)
    cr2 = await general_service.create_consigner(db_session, ConsignerCreate(name="JSW Steel"), office_id=1)
    with pytest.raises(AppException) as exc_cr:
        await general_service.create_consigner(db_session, ConsignerCreate(name=" jindal steel "), office_id=1)
    assert exc_cr.value.status_code == 409
    with pytest.raises(AppException):
        await general_service.update_consigner(db_session, cr2.id, ConsignerUpdate(name="Jindal Steel"))
    assert cr1.id is not None


@pytest.mark.asyncio
async def test_vehicle_duplicate_filters(db_session: AsyncSession):
    mv1 = await transport_service.create_market_vehicle(
        db_session,
        MarketVehicleCreate(vehicle_number="MH12AB1234", vehicle_type="32 FT MXL", capacity_mt=15),
        office_id=1,
    )
    mv2 = await transport_service.create_market_vehicle(
        db_session,
        MarketVehicleCreate(vehicle_number="GJ01CD5678", vehicle_type="32 FT MXL", capacity_mt=15),
        office_id=1,
    )

    # Space + case insensitive duplicate in same table
    with pytest.raises(AppException) as exc_mv:
        await transport_service.create_market_vehicle(
            db_session,
            MarketVehicleCreate(vehicle_number="mh 12 ab 1234", vehicle_type="20 FT", capacity_mt=10),
            office_id=1,
        )
    assert exc_mv.value.status_code == 409
    assert "already exists" in exc_mv.value.message.lower()

    # Active market vehicle blocks creating company vehicle with same truck no
    with pytest.raises(AppException) as exc_cross:
        await transport_service.create_company_vehicle(
            db_session,
            CompanyVehicleCreate(vehicle_number="MH12AB1234", vehicle_type="32 FT MXL", capacity_mt=15),
            office_id=1,
        )
    assert exc_cross.value.status_code == 409

    # Update rename conflict blocked
    with pytest.raises(AppException):
        await transport_service.update_market_vehicle(db_session, mv2.id, MarketVehicleUpdate(vehicle_number="MH12AB1234"))

    # Deactivated market vehicle does NOT block creating Company Vehicle
    await transport_service.delete_market_vehicle(db_session, mv1.id)
    cv1 = await transport_service.create_company_vehicle(
        db_session,
        CompanyVehicleCreate(vehicle_number="MH12AB1234", vehicle_type="32 FT MXL", capacity_mt=15),
        office_id=1,
    )
    assert cv1.id is not None

    # Duplicate inside CompanyVehicle blocked
    with pytest.raises(AppException) as exc_cv:
        await transport_service.create_company_vehicle(
            db_session,
            CompanyVehicleCreate(vehicle_number="mh12 ab 1234", vehicle_type="32 FT MXL", capacity_mt=15),
            office_id=1,
        )
    assert exc_cv.value.status_code == 409

    # Sibling update conflict blocked
    cv2 = await transport_service.create_company_vehicle(
        db_session,
        CompanyVehicleCreate(vehicle_number="DL01XY9999", vehicle_type="20 FT", capacity_mt=10),
        office_id=1,
    )
    with pytest.raises(AppException):
        await transport_service.update_company_vehicle(db_session, cv2.id, CompanyVehicleUpdate(vehicle_number="MH12AB1234"))
