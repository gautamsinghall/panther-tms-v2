from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, date
from decimal import Decimal
from fastapi import APIRouter, Depends, status, UploadFile, File, Query, Form, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, inspect as sa_inspect
from sqlalchemy.orm import selectinload
from app.core.cache import cached_tenant_call
from app.core.errors import AppException, ForbiddenException, ResourceNotFoundException as NotFoundException
from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.auth.dependencies import (
    require_permission,
    get_current_user,
    check_entitlement_limit,
    get_current_office,
    get_effective_role,
    is_admin_user,
    _matches_permission,
    resolve_office_scope,
    resolve_write_office_id,
    ensure_record_office_access,
)
from app.control.models import Tenant
from app.tenant_db.models import User, Branch, LR, Job, Voucher, ArrivalReport
from app.modules.transport import service
from app.services.activity_logger import log_activity
from app.modules.transport.excel_import import (
    generate_job_import_template,
    import_jobs_from_excel,
    generate_lr_import_template,
    import_lrs_from_excel,
)
from app.modules.transport.schemas import (
    VehicleOwnerCreate, VehicleOwnerUpdate, VehicleOwnerResponse,
    DriverCreate, DriverUpdate, DriverResponse,
    MarketVehicleCreate, MarketVehicleUpdate, MarketVehicleResponse,
    CompanyVehicleCreate, CompanyVehicleUpdate, CompanyVehicleResponse,
    JobCreate, JobUpdate, JobResponse, JobStatusTransitionRequest,
    LRCreate, LRUpdate, LRResponse, LRStatusTransitionRequest, LRSearchResult,
    LRShipmentStatusUpdateRequest, LRShipmentStatusRecipientsResponse,
    HireChallanCreate, HireChallanUpdate, HireChallanResponse, HireChallanSettleRequest,
    OwnTruckChallanCreate, OwnTruckChallanUpdate, OwnTruckChallanCloseRequest, OwnTruckChallanResponse,
    LRCloseRequest,
    ArrivalReportCreate, ArrivalReportResponse, ArrivalReportUpdate,
    PODRecordCreate, PODRecordVerifyRequest, PODRecordResponse,
    LoadingSlipCreate, LoadingSlipUpdate, LoadingSlipResponse,
    EWayBillCreate, EWayBillResponse,
    TrackingPingCreate, TrackingPingResponse,
    SIMTripCreate, SIMTripUpdate, SIMTripCommentCreate, SIMTripClose, SIMConsentSimulate, SIMTripResponse, SIMTrackingSyncResponse,
    FastagTripCreate, FastagTripUpdate, FastagTripResponse,
    FastagTrackResponse, FastagConfigResponse, TollLogResponse,
    GPSConfigResponse, GPSFleetResponse, GPSTrackResponse, GPSHistoryResponse,
    Consignment360SearchResult, Consignment360Response,
)

router = APIRouter(prefix="/transport", tags=["Transport"])


def _ensure_lr_view_access(current_user: User, office_id: Optional[int] = None) -> None:
    """Keep LR list and global LR search on the same existing permission boundary."""
    if is_admin_user(current_user):
        return
    eff_role = get_effective_role(current_user, office_id)
    if not eff_role or not eff_role.permissions:
        raise ForbiddenException(
            message="Access denied. Missing permission: transport.lr_booking.view",
            details={"required": "transport.lr_booking.view"},
        )
    transport_features = (
        "lr_booking",
        "jobs",
        "hire_challan",
        "loading_slip",
        "truck_hiring_note",
        "consignment_360",
    )
    has_perm = any(
        any(
            _matches_permission("transport", feat, "view", p.module, p.feature, p.permission, p.is_allowed)
            for feat in transport_features
        )
        or (
            p.is_allowed
            and (
                (p.module == "accounts" and p.feature == "transport_invoice" and p.permission in ("view", "create", "all"))
                or (
                    p.module.replace("-", "_") == "transport_reports"
                    and p.feature in ("lr_register", "unbilled")
                    and p.permission in ("view", "all")
                )
            )
        )
        for p in eff_role.permissions
    )
    if not has_perm:
        raise ForbiddenException(
            message="Access denied. Missing permission: transport.lr_booking.view",
            details={"required": "transport.lr_booking.view"},
        )

# ==============================================================================
# 1. Vehicle Owners
# ==============================================================================
@router.get("/vehicle-owners", response_model=List[VehicleOwnerResponse])
async def list_vehicle_owners(
    current_user: User = Depends(require_permission("transport", "vehicle_owners", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    off_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"tr:vo:{off_id if off_id is not None else 'all'}",
        60,
        lambda: service.get_all_vehicle_owners(db, office_id=off_id),
        schema=VehicleOwnerResponse,
    )

@router.post("/vehicle-owners", response_model=VehicleOwnerResponse, status_code=status.HTTP_201_CREATED)
async def create_vehicle_owner(
    data: VehicleOwnerCreate,
    current_user: User = Depends(require_permission("transport", "vehicle_owners", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    owner = await service.create_vehicle_owner(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="VEHICLE_OWNER_CREATED",
        module="transport",
        entity_type="VehicleOwner",
        entity_id=str(owner.id),
        entity_identifier=owner.name,
        details_json={"name": owner.name, "pan": owner.pan, "phone": owner.phone},
    )
    return owner

@router.put("/vehicle-owners/{id}", response_model=VehicleOwnerResponse)
async def update_vehicle_owner(
    id: int,
    data: VehicleOwnerUpdate,
    current_user: User = Depends(require_permission("transport", "vehicle_owners", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import VehicleOwner
    existing = await db.get(VehicleOwner, id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    owner = await service.update_vehicle_owner(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="VEHICLE_OWNER_UPDATED",
        module="transport",
        entity_type="VehicleOwner",
        entity_id=str(owner.id),
        entity_identifier=owner.name,
        details_json=data.model_dump(exclude_unset=True),
    )
    return owner

@router.delete("/vehicle-owners/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_vehicle_owner(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="VehicleOwner",
        entity_id=str(id),
        details=f"Blocked attempt to delete vehicle owner ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this vehicle owner. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this vehicle owner needs correction or cancellation.",
    )

# ==============================================================================
# 2. Drivers
# ==============================================================================
@router.get("/drivers", response_model=List[DriverResponse])
async def list_drivers(
    current_user: User = Depends(require_permission("transport", "drivers", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    off_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"tr:drv:{off_id if off_id is not None else 'all'}",
        60,
        lambda: service.get_all_drivers(db, office_id=off_id),
        schema=DriverResponse,
    )

@router.post("/drivers", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
async def create_driver(
    data: DriverCreate,
    current_user: User = Depends(require_permission("transport", "drivers", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    drv = await service.create_driver(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="DRIVER_CREATED",
        module="transport",
        entity_type="Driver",
        entity_id=str(drv.id),
        entity_identifier=drv.name,
        details_json={"name": drv.name, "phone": drv.phone, "license_number": drv.license_number},
    )
    return drv

@router.put("/drivers/{id}", response_model=DriverResponse)
async def update_driver(
    id: int,
    data: DriverUpdate,
    current_user: User = Depends(require_permission("transport", "drivers", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import Driver
    existing = await db.get(Driver, id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    drv = await service.update_driver(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="DRIVER_UPDATED",
        module="transport",
        entity_type="Driver",
        entity_id=str(drv.id),
        entity_identifier=drv.name,
        details_json=data.model_dump(exclude_unset=True),
    )
    return drv

@router.delete("/drivers/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_driver(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="Driver",
        entity_id=str(id),
        details=f"Blocked attempt to delete driver ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this driver. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this driver needs correction or cancellation.",
    )


# --- Vehicle & Driver Verification Proxies ---

@router.get("/verify-rc", summary="Verify vehicle RC number and autofill technical specs")
async def transport_verify_rc(
    vehicle_number: str = Query(..., description="Vehicle Registration Number"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.modules.profile.service import lookup_rc
    return await lookup_rc(
        db,
        vehicle_number=vehicle_number,
        source="VEHICLE_FORM",
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=resolve_office_scope(current_office, current_user),
    )


@router.get("/verify-dl", summary="Verify driver license and autofill coverage & validity")
async def transport_verify_dl(
    dlnumber: str = Query(..., description="Driving License Number"),
    dob: str = Query(..., description="Date of Birth"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.modules.profile.service import lookup_dl
    return await lookup_dl(
        db,
        dlnumber=dlnumber,
        dob=dob,
        source="DRIVER_FORM",
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=resolve_office_scope(current_office, current_user),
    )

# ==============================================================================
# 3. Market Vehicles
# ==============================================================================
@router.get("/market-vehicles", response_model=List[MarketVehicleResponse])
async def list_market_vehicles(
    current_user: User = Depends(require_permission("transport", "market_vehicles", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    off_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"tr:mv:{off_id if off_id is not None else 'all'}",
        60,
        lambda: service.get_all_market_vehicles(db, office_id=off_id),
        schema=MarketVehicleResponse,
    )

@router.get("/market-vehicles/{id}", response_model=MarketVehicleResponse)
async def get_market_vehicle(
    id: int,
    current_user: User = Depends(require_permission("transport", "market_vehicles", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    mv = await service.get_market_vehicle(db, id)
    ensure_record_office_access(mv.issuing_office_id, current_office, current_user)
    return mv

@router.post("/market-vehicles", response_model=MarketVehicleResponse, status_code=status.HTTP_201_CREATED)
async def create_market_vehicle(
    data: MarketVehicleCreate,
    current_user: User = Depends(require_permission("transport", "market_vehicles", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    v = await service.create_market_vehicle(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="MARKET_VEHICLE_CREATED",
        module="transport",
        entity_type="Vehicle",
        entity_id=str(v.id),
        entity_identifier=v.vehicle_number,
        details_json={"vehicle_number": v.vehicle_number, "vehicle_type": v.vehicle_type},
    )
    return v

@router.put("/market-vehicles/{id}", response_model=MarketVehicleResponse)
async def update_market_vehicle(
    id: int,
    data: MarketVehicleUpdate,
    current_user: User = Depends(require_permission("transport", "market_vehicles", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_market_vehicle(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    v = await service.update_market_vehicle(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="MARKET_VEHICLE_UPDATED",
        module="transport",
        entity_type="Vehicle",
        entity_id=str(v.id),
        entity_identifier=v.vehicle_number,
        details_json=data.model_dump(exclude_unset=True),
    )
    return v

@router.delete("/market-vehicles/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_market_vehicle(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="Vehicle",
        entity_id=str(id),
        details=f"Blocked attempt to delete market vehicle ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this vehicle. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this vehicle needs correction or cancellation.",
    )

# ==============================================================================
# 4. Company Vehicles
# ==============================================================================
@router.get("/company-vehicles", response_model=List[CompanyVehicleResponse])
async def list_company_vehicles(
    current_user: User = Depends(require_permission("transport", "company_vehicles", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    off_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"tr:cv:{off_id if off_id is not None else 'all'}",
        60,
        lambda: service.get_all_company_vehicles(db, office_id=off_id),
        schema=CompanyVehicleResponse,
    )

@router.post("/company-vehicles", response_model=CompanyVehicleResponse, status_code=status.HTTP_201_CREATED)
async def create_company_vehicle(
    data: CompanyVehicleCreate,
    current_user: User = Depends(require_permission("transport", "company_vehicles", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_vehicles")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    v = await service.create_company_vehicle(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="COMPANY_VEHICLE_CREATED",
        module="transport",
        entity_type="Vehicle",
        entity_id=str(v.id),
        entity_identifier=v.vehicle_number,
        details_json={"vehicle_number": v.vehicle_number, "vehicle_type": v.vehicle_type},
    )
    return v


@router.put("/company-vehicles/{id}", response_model=CompanyVehicleResponse)
async def update_company_vehicle(
    id: int,
    data: CompanyVehicleUpdate,
    current_user: User = Depends(require_permission("transport", "company_vehicles", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import CompanyVehicle
    existing = await db.get(CompanyVehicle, id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    v = await service.update_company_vehicle(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="COMPANY_VEHICLE_UPDATED",
        module="transport",
        entity_type="Vehicle",
        entity_id=str(v.id),
        entity_identifier=v.vehicle_number,
        details=f"Updated company vehicle {v.vehicle_number}",
        details_json=data.model_dump(exclude_unset=True),
    )
    return v

@router.delete("/company-vehicles/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_company_vehicle(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="Vehicle",
        entity_id=str(id),
        details=f"Blocked attempt to delete company vehicle ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this vehicle. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this vehicle needs correction or cancellation.",
    )

# ==============================================================================
# 5. Jobs & Workflow Transitions
# ==============================================================================
@router.get("/jobs/excel-template")
async def download_job_excel_template(
    current_user: User = Depends(require_permission("transport", "jobs", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Generates and downloads the official Job Order Excel Import Template
    with styled header row, sample data, and reference master lists.
    """
    excel_stream = await generate_job_import_template(db)
    return StreamingResponse(
        excel_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=PantherTMS_Job_Orders_Import_Template.xlsx"
        }
    )

@router.post("/jobs/import-excel")
async def import_jobs_excel(
    file: UploadFile = File(...),
    apply_series_prefix_suffix: Optional[bool] = Query(None),
    apply_series_prefix_suffix_form: Optional[str] = Form(None, alias="apply_series_prefix_suffix"),
    office_id: Optional[int] = Query(None),
    office_id_form: Optional[str] = Form(None, alias="office_id"),
    current_user: User = Depends(require_permission("transport", "jobs", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Mass imports Job Orders from an Excel (.xlsx/.xls) or CSV file.
    Enforces comprehensive 2-level deduplication:
    - Within Excel: catches duplicated job numbers and duplicated trip order rows.
    - Against Database: catches existing job numbers and active identical trip orders.
    - Resolves and auto-creates sub-fields (Billing Client, Origin/Destination Location, Consigner, Consignee).
    - Supports importing with or without configured series prefix/postfix.
    - Accurately links imported jobs to the active issuing office.
    """
    if not file.filename.lower().endswith((".xlsx", ".xls", ".csv")):
        raise AppException(
            status_code=400,
            error_code="INVALID_FILE_FORMAT",
            message="Only Excel (.xlsx, .xls) and CSV (.csv) files are supported for mass import."
        )

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise AppException(
            status_code=400,
            error_code="EMPTY_FILE",
            message="The uploaded file is empty."
        )

    should_apply_series = True
    if apply_series_prefix_suffix is not None:
        should_apply_series = bool(apply_series_prefix_suffix)
    elif apply_series_prefix_suffix_form is not None:
        should_apply_series = str(apply_series_prefix_suffix_form).strip().lower() in ("true", "1", "yes")

    requested_office_id = None
    if office_id is not None and office_id > 0:
        requested_office_id = office_id
    elif office_id_form is not None:
        try:
            val = int(str(office_id_form).strip())
            if val > 0:
                requested_office_id = val
        except (ValueError, TypeError):
            pass

    target_office_id = resolve_write_office_id(current_office, requested_office_id, current_user)

    res = await import_jobs_from_excel(
        db=db,
        file_bytes=file_bytes,
        filename=file.filename,
        user_id=current_user.id,
        apply_series_prefix_suffix=should_apply_series,
        office_id=target_office_id,
    )
    await log_activity(
        db=db,
        user=current_user,
        action="JOBS_EXCEL_IMPORTED",
        module="transport",
        entity_type="Job",
        office_id=target_office_id,
        details=f"Imported {getattr(res, 'imported_count', 0)} jobs from {file.filename}",
        details_json={"filename": file.filename, "imported_count": getattr(res, "imported_count", 0)},
    )
    return res

def _build_job_response(job: Job, invoice_map: Optional[Dict[int, Any]] = None) -> JobResponse:
    job_d = job.__dict__
    lrs = job_d.get("lrs") or []
    linked_lr = lrs[0] if (lrs and len(lrs) > 0) else None
    lr_numbers = [l.lr_number for l in lrs if getattr(l, "lr_number", None)]
    lr_number_str = ", ".join(lr_numbers) if lr_numbers else (linked_lr.lr_number if linked_lr else None)
    issuing_office = job_d.get("issuing_office")
    consigner = job_d.get("consigner")
    consignee = job_d.get("consignee")
    billing_client = job_d.get("billing_client")
    origin_loc = job_d.get("origin_location")
    dest_loc = job_d.get("destination_location")
    packing_loc = job_d.get("packing_location")
    pickup_loc = job_d.get("pickup_location")

    hc = None
    otc = None
    inv_id = None
    inv_num = None
    is_invoiced = False
    for l in lrs:
        lr_unloaded = sa_inspect(l).unloaded
        if not hc and "hire_challan" not in lr_unloaded and getattr(l, "hire_challan", None):
            hc = l.hire_challan
        if not otc and "own_truck_challan" not in lr_unloaded and getattr(l, "own_truck_challan", None):
            cand_otc = l.own_truck_challan
            if cand_otc.status != "CANCELLED":
                otc = cand_otc
        if getattr(l, "is_billed", False):
            is_invoiced = True
        if invoice_map and l.id in invoice_map:
            mapping = invoice_map[l.id]
            if isinstance(mapping, tuple):
                inv_id, inv_num = mapping
            else:
                inv_num = mapping
            is_invoiced = True

    return JobResponse(
        id=job.id,
        job_type=getattr(job, "job_type", "TRANSPORT") or "TRANSPORT",
        job_number=job.job_number,
        issuing_office_id=job.issuing_office_id,
        issuing_office_name=issuing_office.name if issuing_office else None,
        job_date=job.job_date,
        consigner_id=job.consigner_id,
        consignee_id=job.consignee_id,
        origin_location_id=job.origin_location_id,
        destination_location_id=job.destination_location_id,
        billing_client_id=job.billing_client_id,
        billing_party=job.billing_party or (billing_client.name if billing_client else None),
        expected_dispatch_date=job.expected_dispatch_date,
        cargo_description=job.cargo_description,
        estimated_weight_mt=job.estimated_weight_mt,
        estimated_packages=job.estimated_packages,
        packing_pcs=getattr(job, "packing_pcs", None),
        expected_pallets=getattr(job, "expected_pallets", None),
        module_product=getattr(job, "module_product", None),
        module_dimensions=getattr(job, "module_dimensions", None),
        pallet_dimensions=getattr(job, "pallet_dimensions", None),
        packing_location_id=getattr(job, "packing_location_id", None),
        packing_address=getattr(job, "packing_address", None),
        packing_contact_person=getattr(job, "packing_contact_person", None),
        packing_mobile=getattr(job, "packing_mobile", None),
        pickup_location_id=getattr(job, "pickup_location_id", None),
        pickup_address=getattr(job, "pickup_address", None),
        pickup_contact_person=getattr(job, "pickup_contact_person", None),
        pickup_mobile=getattr(job, "pickup_mobile", None),
        vehicle_type=getattr(job, "vehicle_type", None),
        packing_location_name=packing_loc.city_name if packing_loc else None,
        pickup_location_name=pickup_loc.city_name if pickup_loc else None,
        status=job.status,
        special_instructions=job.special_instructions,
        created_by_user_id=job.created_by_user_id,
        consigner_name=consigner.name if consigner else None,
        consigner_code=consigner.code if consigner else None,
        consignee_name=consignee.name if consignee else None,
        consignee_code=consignee.code if consignee else None,
        billing_client_name=billing_client.name if billing_client else (job.billing_party or None),
        origin_city=origin_loc.city_name if origin_loc else None,
        destination_city=dest_loc.city_name if dest_loc else None,
        lr_id=linked_lr.id if linked_lr else None,
        lr_number=lr_number_str,
        linked_lrs=lr_numbers if lr_numbers else None,
        vehicle_number=linked_lr.vehicle_number if linked_lr else None,
        driver_name=linked_lr.driver_name if linked_lr else None,
        driver_phone=linked_lr.driver_phone if linked_lr else None,
        total_freight_amount=linked_lr.total_freight_amount if linked_lr else None,
        challan_id=hc.id if hc else None,
        challan_number=hc.challan_number if hc else None,
        own_truck_challan_id=otc.id if otc else None,
        otc_number=otc.otc_number if otc else None,
        is_closed=bool(getattr(linked_lr, "is_closed", False)) if linked_lr else False,
        closed_at=getattr(linked_lr, "closed_at", None) if linked_lr else None,
        invoice_id=inv_id,
        is_invoiced=is_invoiced,
        invoice_number=inv_num,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )

@router.get("/jobs", response_model=List[JobResponse])
async def list_jobs(
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    search: Optional[str] = Query(default=None),
    job_type: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permission("transport", "jobs", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    jobs = await service.get_all_jobs(
        db,
        office_id=target_office_id,
        include_unassigned=include_unassigned,
        limit=limit,
        offset=offset,
        search=search,
        job_type=job_type,
    )
    lr_ids = [l.id for j in jobs for l in (getattr(j, "lrs", []) or []) if l.id]
    invoice_map: Dict[int, Any] = {}
    if lr_ids:
        v_stmt = (
            select(Voucher.lr_id, Voucher.id, Voucher.voucher_number)
            .where(
                Voucher.lr_id.in_(lr_ids),
                Voucher.is_void == False,
                Voucher.voucher_type.ilike("%INVOICE%")
            )
        )
        v_res = await db.execute(v_stmt)
        for row in v_res.all():
            invoice_map[row[0]] = (row[1], row[2])

    return [_build_job_response(j, invoice_map) for j in jobs]

@router.get("/jobs/{id}", response_model=JobResponse)
async def get_job(
    id: int,
    current_user: User = Depends(require_permission("transport", "jobs", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    job = await service.get_job_by_id(db, id)
    ensure_record_office_access(job.issuing_office_id, current_office, current_user)
    lr_ids = [l.id for l in (getattr(job, "lrs", []) or []) if l.id]
    invoice_map: Dict[int, Any] = {}
    if lr_ids:
        v_stmt = (
            select(Voucher.lr_id, Voucher.id, Voucher.voucher_number)
            .where(
                Voucher.lr_id.in_(lr_ids),
                Voucher.is_void == False,
                Voucher.voucher_type.ilike("%INVOICE%")
            )
        )
        v_res = await db.execute(v_stmt)
        for row in v_res.all():
            invoice_map[row[0]] = (row[1], row[2])
    return _build_job_response(job, invoice_map)

@router.post("/jobs", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    data: JobCreate,
    current_user: User = Depends(require_permission("transport", "jobs", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    eff_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    job = await service.create_job(db, data, user_id=current_user.id, office_id=eff_office_id)
    target_office_id = job.issuing_office_id or eff_office_id
    office_name = job.issuing_office.name if getattr(job, "issuing_office", None) else (current_office.name if current_office else None)
    office_code = job.issuing_office.code if getattr(job, "issuing_office", None) else (current_office.code if current_office else None)
    response = _build_job_response(job)
    await log_activity(
        db=db,
        user=current_user,
        action="JOB_CREATED",
        module="transport",
        entity_type="Job",
        entity_id=str(job.id),
        entity_identifier=job.job_number,
        office_id=target_office_id,
        office_name=office_name,
        office_code=office_code,
        details_json={
            "job_number": job.job_number,
            "job_date": str(job.job_date) if job.job_date else None,
            "billing_party": job.billing_party,
            "consigner_name": response.consigner_name,
            "consignee_name": response.consignee_name,
            "status": job.status,
            "cargo_description": job.cargo_description,
            "estimated_packages": job.estimated_packages,
            "estimated_weight_mt": float(job.estimated_weight_mt) if job.estimated_weight_mt else None,
        },
    )
    return response

@router.put("/jobs/{id}", response_model=JobResponse)
async def update_job(
    id: int,
    data: JobUpdate,
    current_user: User = Depends(require_permission("transport", "jobs", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_job_by_id(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    job = await service.update_job(db, id, data)
    response = _build_job_response(job)
    await log_activity(
        db=db,
        user=current_user,
        action="JOB_UPDATED",
        module="transport",
        entity_type="Job",
        entity_id=str(job.id),
        entity_identifier=job.job_number,
        office_id=job.issuing_office_id,
        details=f"Updated Job {job.job_number}",
        details_json=data.model_dump(exclude_unset=True),
    )
    return response

@router.post("/jobs/{id}/transition", response_model=JobResponse)
async def transition_job_status(
    id: int,
    req: JobStatusTransitionRequest,
    current_user: User = Depends(require_permission("transport", "jobs", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_job_by_id(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    job = await service.transition_job_status(db, id, req.target_status, req.remarks)
    response = _build_job_response(job)
    await log_activity(
        db=db,
        user=current_user,
        action="JOB_STATUS_CHANGED",
        module="transport",
        entity_type="Job",
        entity_id=str(job.id),
        entity_identifier=job.job_number,
        office_id=job.issuing_office_id,
        details=f"Transitioned Job {job.job_number} status to {req.target_status.value}" + (f" ({req.remarks})" if req.remarks else ""),
        details_json={"target_status": req.target_status.value, "remarks": req.remarks},
    )
    return response

# ==============================================================================
# 6. GR / LR Booking & Transitions
# ==============================================================================
def _location_display(location: Any) -> Optional[str]:
    if not location:
        return None
    return ", ".join(part for part in [location.address, location.city_name, location.state, location.pincode] if part)


def _build_lr_response(l: LR, invoice_map: Optional[Dict[int, Any]] = None) -> LRResponse:
    consigner_addr_parts = []
    if l.consigner:
        consigner_addr_parts = [p for p in [l.consigner.address, l.consigner.city, l.consigner.state, l.consigner.pincode] if p]
    consignee_addr_parts = []
    if l.consignee:
        consignee_addr_parts = [p for p in [l.consignee.address, l.consignee.city, l.consignee.state, l.consignee.pincode] if p]

    unloaded = sa_inspect(l).unloaded
    hc = None if "hire_challan" in unloaded else getattr(l, "hire_challan", None)
    otc = None if "own_truck_challan" in unloaded else getattr(l, "own_truck_challan", None)
    if otc and otc.status == "CANCELLED":
        otc = None
    inv_num = None
    inv_id = None
    is_invoiced = False
    if invoice_map and l.id in invoice_map:
        mapping = invoice_map[l.id]
        if isinstance(mapping, tuple):
            inv_id, inv_num = mapping
        else:
            inv_num = mapping
        is_invoiced = True
    elif getattr(l, "is_billed", False):
        is_invoiced = True

    billed_flag = bool(getattr(l, "is_billed", False) or is_invoiced)

    return LRResponse(
        id=l.id,
        lr_number=l.lr_number,
        issuing_office_id=l.issuing_office_id,
        issuing_office_name=l.issuing_office.name if l.issuing_office else None,
        issuing_office_code=l.issuing_office.code if l.issuing_office else None,
        lr_date=l.lr_date,
        job_id=l.job_id,
        booking_status=l.booking_status or "Booked",
        lr_type=(getattr(l, "lr_type", None) or "TRANSPORT").upper(),
        space_sqft=getattr(l, "space_sqft", None),
        dispatch_date=l.dispatch_date or l.lr_date,
        appointment_date=l.appointment_date,
        billing_customer_id=l.billing_customer_id,
        billing_customer_name=l.billing_customer.name if l.billing_customer else None,
        consigner_id=l.consigner_id,
        consigner_name=l.consigner.name if l.consigner else None,
        consigner_address=", ".join(consigner_addr_parts) if consigner_addr_parts else None,
        consignee_id=l.consignee_id,
        consignee_name=l.consignee.name if l.consignee else None,
        consignee_address=", ".join(consignee_addr_parts) if consignee_addr_parts else None,
        origin_location_id=l.origin_location_id,
        origin_city=l.origin_location.city_name if l.origin_location else None,
        origin_state=l.origin_location.state if l.origin_location else None,
        origin_location_display=_location_display(l.origin_location),
        destination_location_id=l.destination_location_id,
        destination_city=l.destination_location.city_name if l.destination_location else None,
        destination_location_display=_location_display(l.destination_location),
        via=l.via,
        vehicle_source=l.vehicle_source,
        vehicle_number=l.vehicle_number,
        company_vehicle_id=getattr(l, "company_vehicle_id", None),
        market_vehicle_id=getattr(l, "market_vehicle_id", None),
        driver_id=getattr(l, "driver_id", None),
        vehicle_type=l.vehicle_type,
        driver_name=l.driver_name,
        driver_phone=l.driver_phone,
        financial_year=getattr(l, "financial_year", None),
        eway_bill_number=l.eway_bill_number,
        eway_bill_date=l.eway_bill_date,
        eway_bill_expiry=l.eway_bill_expiry,
        invoice_no=l.invoice_no,
        invoice_date=l.invoice_date,
        invoice_value=l.invoice_value,
        cha_job_number=l.cha_job_number,
        unit_id=l.unit_id,
        packing_method_id=l.packing_method_id,
        packing_method_name=l.packing_method.name if l.packing_method else None,
        package_count=l.package_count,
        actual_weight_mt=l.actual_weight_mt,
        chargeable_weight_mt=l.chargeable_weight_mt,
        bill_of_entry=l.bill_of_entry,
        container_no=l.container_no,
        seal_no=l.seal_no,
        load_type_id=l.load_type_id,
        load_type=l.load_type,
        load_type_name=l.load_type_rel.name if l.load_type_rel else l.load_type,
        payment_type=l.payment_type or "To Be Billed",
        show_amounts_in_print=l.show_amounts_in_print,
        eta=l.eta,
        particulars=l.particulars,
        lr_series_id=l.lr_series_id,
        freight_rate=l.freight_rate,
        freight_amount=l.freight_amount,
        loading_charges=l.loading_charges,
        unloading_charges=l.unloading_charges,
        other_charges=l.other_charges,
        total_freight_amount=l.total_freight_amount,
        advance_amount=l.advance_amount,
        balance_amount=l.balance_amount,
        is_billed=billed_flag,
        shipment_status=getattr(l, "shipment_status", None) or "Pending",
        shipment_status_history=getattr(l, "shipment_status_history", None) or [],
        billing_customer_email=l.billing_customer.email if getattr(l, "billing_customer", None) else None,
        status=l.status,
        remarks=l.remarks,
        created_by_user_id=l.created_by_user_id,
        invoice_items=l.invoice_items or [],
        job_number=l.job.job_number if l.job else None,
        challan_id=hc.id if hc else None,
        challan_number=hc.challan_number if hc else None,
        own_truck_challan_id=otc.id if otc else None,
        otc_number=otc.otc_number if otc else None,
        is_closed=bool(getattr(l, "is_closed", False)),
        closed_at=getattr(l, "closed_at", None),
        invoice_id=inv_id,
        is_invoiced=billed_flag,
        invoice_number=inv_num,
        created_at=l.created_at,
        updated_at=l.updated_at,
    )

@router.get("/lrs/excel-template")
async def download_lr_excel_template(
    current_user: User = Depends(require_permission("transport", "lr_booking", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Generates and downloads the official LR Booking Excel Import Template
    with styled header row and clean input columns matching the real LR form.
    """
    excel_stream = await generate_lr_import_template(db)
    return StreamingResponse(
        excel_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=PantherTMS_LR_Booking_Import_Template.xlsx"
        }
    )

@router.post("/lrs/import-excel")
async def import_lrs_excel(
    file: UploadFile = File(...),
    apply_series_prefix_suffix: Optional[bool] = Query(None),
    apply_series_prefix_suffix_form: Optional[str] = Form(None, alias="apply_series_prefix_suffix"),
    office_id: Optional[int] = Query(None),
    office_id_form: Optional[str] = Form(None, alias="office_id"),
    current_user: User = Depends(require_permission("transport", "lr_booking", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Mass imports Lorry Receipts (LR/GR) from an Excel (.xlsx/.xls) or CSV file.
    - Chronologically sorts records by date (oldest date gets next available series number,
      first-come first-served for same date).
    - Automatically creates and links corresponding Job Order for each imported LR.
    - Enforces 2-level deduplication: within Excel and against database.
    - Resolves and auto-creates sub-fields (Billing Customer, Origin/Dest Locations, Consignor, Consignee).
    - Accurately assigns records to the target office.
    """
    if not file.filename.lower().endswith((".xlsx", ".xls", ".csv")):
        raise AppException(
            status_code=400,
            error_code="INVALID_FILE_FORMAT",
            message="Only Excel (.xlsx, .xls) and CSV (.csv) files are supported for mass import."
        )

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise AppException(
            status_code=400,
            error_code="EMPTY_FILE",
            message="The uploaded file is empty."
        )

    should_apply_series = True
    if apply_series_prefix_suffix is not None:
        should_apply_series = bool(apply_series_prefix_suffix)
    elif apply_series_prefix_suffix_form is not None:
        should_apply_series = str(apply_series_prefix_suffix_form).strip().lower() in ("true", "1", "yes")

    requested_office_id = None
    if office_id is not None and office_id > 0:
        requested_office_id = office_id
    elif office_id_form is not None:
        try:
            val = int(str(office_id_form).strip())
            if val > 0:
                requested_office_id = val
        except (ValueError, TypeError):
            pass

    target_office_id = resolve_write_office_id(current_office, requested_office_id, current_user)

    res = await import_lrs_from_excel(
        db=db,
        file_bytes=file_bytes,
        filename=file.filename,
        user_id=current_user.id,
        apply_series_prefix_suffix=should_apply_series,
        office_id=target_office_id,
    )
    imported_count = res.get("imported_count", 0) if isinstance(res, dict) else getattr(res, "imported_count", 0)
    await log_activity(
        db=db,
        user=current_user,
        action="LRS_EXCEL_IMPORTED",
        module="transport",
        entity_type="LR",
        office_id=target_office_id,
        details=f"Imported {imported_count} LRs from {file.filename}",
        details_json={"filename": file.filename, "imported_count": imported_count},
    )
    return res

@router.get("/lrs", response_model=List[LRResponse])
async def list_lrs(
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    search: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_lr_view_access(current_user, current_office.id if current_office else None)

    target_office_id = resolve_office_scope(current_office, current_user)
    async def _load_lrs():
        lrs = await service.get_all_lrs(
            db,
            office_id=target_office_id,
            include_unassigned=False,
            limit=limit,
            offset=offset,
            search=search,
        )
        lr_ids = [l.id for l in lrs if l.id]
        invoice_map: Dict[int, Any] = {}
        if lr_ids:
            v_stmt = (
                select(Voucher.lr_id, Voucher.id, Voucher.voucher_number)
                .where(
                    Voucher.lr_id.in_(lr_ids),
                    Voucher.is_void == False,
                    Voucher.voucher_type.ilike("%INVOICE%")
                )
            )
            v_res = await db.execute(v_stmt)
            for row in v_res.all():
                invoice_map[row[0]] = (row[1], row[2])
        return [_build_lr_response(l, invoice_map) for l in lrs]

    return await cached_tenant_call(
        db,
        f"tr:lrs:{target_office_id if target_office_id is not None else 'all'}:{limit}:{offset}:{search or ''}",
        30,
        _load_lrs,
    )



@router.get("/lrs-search", response_model=List[LRSearchResult])
async def search_lrs(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(8, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_lr_view_access(current_user, current_office.id if current_office else None)
    target_office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    matches = await service.search_lrs(
        db,
        query=q,
        office_id=target_office_id,
        include_unassigned=include_unassigned,
        limit=limit,
    )
    return [
        LRSearchResult(
            id=lr.id,
            lr_number=lr.lr_number,
            lr_date=lr.lr_date,
            vehicle_number=lr.vehicle_number,
            status=lr.status,
            consigner_name=lr.consigner.name if lr.consigner else None,
            consignee_name=lr.consignee.name if lr.consignee else None,
            origin_city=lr.origin_location.city_name if lr.origin_location else None,
            destination_city=lr.destination_location.city_name if lr.destination_location else None,
        )
        for lr in matches
    ]

@router.post("/lrs/{id}/close", response_model=LRResponse)
async def close_lr(
    id: int,
    data: LRCloseRequest = LRCloseRequest(),
    current_user: User = Depends(require_permission("transport", "lr_booking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_lr_by_id(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    lr = await service.close_lr_workflow(
        db, id, allow_unbilled=data.allow_unbilled, closure_remarks=data.closure_remarks, user_id=current_user.id
    )
    await log_activity(
        db=db, user=current_user, action="LR_CLOSED", module="transport",
        entity_type="LR", entity_id=str(lr.id), entity_identifier=lr.lr_number,
        office_id=lr.issuing_office_id, details=f"Closed LR {lr.lr_number}",
    )
    return _build_lr_response(lr)


@router.get("/lrs/{id}", response_model=LRResponse)
async def get_lr(
    id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_lr_view_access(current_user, current_office.id if current_office else None)
    lr = await service.get_lr_by_id(db, id)
    ensure_record_office_access(lr.issuing_office_id, current_office, current_user)
    invoice_map: Dict[int, Any] = {}
    if lr.id:
        v_stmt = (
            select(Voucher.lr_id, Voucher.id, Voucher.voucher_number)
            .where(
                Voucher.lr_id == lr.id,
                Voucher.is_void == False,
                Voucher.voucher_type.ilike("%INVOICE%")
            )
        )
        v_res = await db.execute(v_stmt)
        for row in v_res.all():
            invoice_map[row[0]] = (row[1], row[2])
    return _build_lr_response(lr, invoice_map)

@router.post("/lrs", response_model=LRResponse, status_code=status.HTTP_201_CREATED)
async def create_lr(
    data: LRCreate,
    current_user: User = Depends(require_permission("transport", "lr_booking", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_lrs_per_month")
    eff_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    lr = await service.create_lr(db, data, user_id=current_user.id, office_id=eff_office_id)
    target_office_id = lr.issuing_office_id or eff_office_id
    office_name = lr.issuing_office.name if getattr(lr, "issuing_office", None) else (current_office.name if current_office else None)
    office_code = lr.issuing_office.code if getattr(lr, "issuing_office", None) else (current_office.code if current_office else None)
    await log_activity(
        db=db,
        user=current_user,
        action="LR_CREATED",
        module="transport",
        entity_type="LR",
        entity_id=str(lr.id),
        entity_identifier=lr.lr_number,
        office_id=target_office_id,
        office_name=office_name,
        office_code=office_code,
        details_json={
            "lr_number": lr.lr_number,
            "lr_date": str(lr.lr_date) if lr.lr_date else None,
            "vehicle_number": lr.vehicle_number,
            "booking_status": lr.booking_status,
            "consigner_id": lr.consigner_id,
            "consigner_name": lr.consigner.name if getattr(lr, "consigner", None) else None,
            "consignee_id": lr.consignee_id,
            "consignee_name": lr.consignee.name if getattr(lr, "consignee", None) else None,
            "total_freight_amount": float(lr.total_freight_amount or 0),
            "package_count": lr.package_count,
            "chargeable_weight_mt": float(lr.chargeable_weight_mt or 0) if lr.chargeable_weight_mt else None,
        },
    )
    return _build_lr_response(lr)

@router.put("/lrs/{id}", response_model=LRResponse)
async def update_lr(
    id: int,
    data: LRUpdate,
    current_user: User = Depends(require_permission("transport", "lr_booking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_lr_by_id(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    lr = await service.update_lr(db, id, data)
    response = _build_lr_response(lr)
    await log_activity(
        db=db,
        user=current_user,
        action="LR_UPDATED",
        module="transport",
        entity_type="LR",
        entity_id=str(lr.id),
        entity_identifier=lr.lr_number,
        office_id=lr.issuing_office_id,
        details=f"Updated LR {lr.lr_number}",
        details_json=data.model_dump(exclude_unset=True),
    )
    return response

@router.post("/lrs/{id}/transition", response_model=LRResponse)
async def transition_lr_status(
    id: int,
    req: LRStatusTransitionRequest,
    current_user: User = Depends(require_permission("transport", "lr_booking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_lr_by_id(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    lr = await service.transition_lr_status(db, id, req.target_status, req.remarks)
    await log_activity(
        db=db,
        user=current_user,
        action="LR_STATUS_CHANGED",
        module="transport",
        entity_type="LR",
        entity_id=str(lr.id),
        entity_identifier=lr.lr_number,
        office_id=lr.issuing_office_id,
        details=f"Transitioned LR {lr.lr_number} status to {req.target_status}" + (f" ({req.remarks})" if req.remarks else ""),
        details_json={"target_status": req.target_status, "remarks": req.remarks},
    )
    return _build_lr_response(lr)


def _build_shipment_status_email_html(lr: LR, new_status: str, remarks: str, eta: str, updated_by: str) -> str:
    status_lower = (new_status or "pending").strip().lower()
    if status_lower == "delivered":
        status_color = "#12B76A"
        status_bg = "#ECFDF3"
        status_text = "#027A48"
    elif status_lower == "in transit":
        status_color = "#2E90FA"
        status_bg = "#EFF8FF"
        status_text = "#175CD3"
    else:
        status_color = "#F79009"
        status_bg = "#FFFAEB"
        status_text = "#B54708"

    origin_display = lr.origin_location.city_name if lr.origin_location else "N/A"
    dest_display = lr.destination_location.city_name if lr.destination_location else "N/A"
    consigner_name = lr.consigner.name if lr.consigner else "N/A"
    consignee_name = lr.consignee.name if lr.consignee else "N/A"
    billing_client_name = lr.billing_customer.name if lr.billing_customer else "N/A"
    vehicle_num = lr.vehicle_number or "N/A"
    dispatch_dt = str(lr.dispatch_date or lr.lr_date or date.today())
    now_str = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    remarks_html = ""
    if remarks:
        remarks_html = f"""<div style="margin-top: 14px; padding: 12px 16px; background-color: #F8F9FB; border-left: 4px solid #4F46E5; border-radius: 4px;">
            <span style="font-size: 12px; font-weight: 600; color: #344054; display: block;">Milestone Remarks:</span>
            <span style="font-size: 14px; color: #101828; margin-top: 2px; display: block;">{remarks}</span>
          </div>"""

    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Shipment Status Update — LR #{lr.lr_number}</title>
</head>
<body style="margin: 0; padding: 24px; background-color: #F8F9FB; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #101828;">
  <table width="100%" border="0" cellspacing="0" cellpadding="0">
    <tr>
      <td align="center">
        <table width="600" border="0" cellspacing="0" cellpadding="0" style="max-width: 600px; width: 100%; background-color: #FFFFFF; border-radius: 12px; border: 1px solid #E4E7EC; overflow: hidden;">
          <tr>
            <td style="padding: 24px 32px; background: linear-gradient(135deg, #312E81 0%, #4338CA 50%, #4F46E5 100%);">
              <table width="100%" border="0" cellspacing="0" cellpadding="0">
                <tr>
                  <td>
                    <span style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: rgba(255,255,255,0.8);">PantherTMS Dispatch Alert</span>
                    <h1 style="margin: 6px 0 0 0; font-size: 22px; font-weight: 700; color: #FFFFFF;">Shipment Status Update</h1>
                  </td>
                  <td align="right">
                    <span style="padding: 6px 14px; background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.25); border-radius: 8px; font-family: monospace; font-size: 13px; font-weight: 700; color: #FFFFFF;">LR #{lr.lr_number}</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>
          <tr>
            <td style="padding: 28px 32px 20px 32px; border-bottom: 1px solid #E4E7EC;">
              <span style="font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: #667085; display: block; margin-bottom: 8px;">Current Transit Status</span>
              <div style="display: inline-block; padding: 8px 16px; border-radius: 9999px; background-color: {status_bg}; border: 1px solid {status_color};">
                <span style="font-size: 14px; font-weight: 700; color: {status_text}; text-transform: uppercase;">● {new_status}</span>
              </div>
              {remarks_html}
            </td>
          </tr>
          <tr>
            <td style="padding: 24px 32px;">
              <h2 style="margin: 0 0 16px 0; font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: #344054;">Consignment Specification</h2>
              <table width="100%" border="0" cellspacing="0" cellpadding="8" style="font-size: 13px;">
                <tr style="border-bottom: 1px solid #F1F3F6;">
                  <td width="35%" style="color: #667085; font-weight: 500;">Route (Origin → Destination)</td>
                  <td width="65%" style="color: #101828; font-weight: 600;">{origin_display} &rarr; {dest_display}</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F3F6;">
                  <td style="color: #667085; font-weight: 500;">Vehicle Registration</td>
                  <td style="color: #101828; font-weight: 600; font-family: monospace;">{vehicle_num}</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F3F6;">
                  <td style="color: #667085; font-weight: 500;">Dispatch Date</td>
                  <td style="color: #101828; font-weight: 600;">{dispatch_dt}</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F3F6;">
                  <td style="color: #667085; font-weight: 500;">Estimated Delivery (ETA)</td>
                  <td style="color: #101828; font-weight: 600;">{eta or 'As scheduled'}</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F3F6;">
                  <td style="color: #667085; font-weight: 500;">Consignor (Sender)</td>
                  <td style="color: #101828; font-weight: 500;">{consigner_name}</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F3F6;">
                  <td style="color: #667085; font-weight: 500;">Consignee (Recipient)</td>
                  <td style="color: #101828; font-weight: 500;">{consignee_name}</td>
                </tr>
                <tr>
                  <td style="color: #667085; font-weight: 500;">Billing Client</td>
                  <td style="color: #101828; font-weight: 600;">{billing_client_name}</td>
                </tr>
              </table>
            </td>
          </tr>
          <tr>
            <td style="padding: 20px 32px; background-color: #F8F9FB; border-top: 1px solid #E4E7EC; font-size: 11px; color: #667085; line-height: 1.5;">
              <table width="100%" border="0" cellspacing="0" cellpadding="0">
                <tr>
                  <td>
                    <span>Updated by: <strong>{updated_by}</strong> on {now_str}</span><br>
                    <span>This is an automated dispatch notification from PantherTMS.</span>
                  </td>
                  <td align="right" valign="middle">
                    <span style="font-weight: 700; color: #4F46E5;">PantherTMS &bull; Logistics OS</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


@router.get("/lrs/{id}/shipment-status-recipients", response_model=LRShipmentStatusRecipientsResponse)
async def get_lr_shipment_status_recipients(
    id: int,
    current_user: User = Depends(require_permission("transport", "lr_booking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    stmt = (
        select(LR)
        .where(LR.id == id)
        .options(
            selectinload(LR.billing_customer),
            selectinload(LR.consigner),
            selectinload(LR.consignee),
            selectinload(LR.origin_location),
            selectinload(LR.destination_location),
        )
    )
    lr = (await db.execute(stmt)).scalar_one_or_none()
    if not lr:
        raise NotFoundException(message=f"LR #{id} not found")
    ensure_record_office_access(lr.issuing_office_id, current_office, current_user)

    from app.modules.settings import service as settings_service
    email_setting = await settings_service.get_email_setting(db, office_id=lr.issuing_office_id)
    staff_list = await settings_service.list_staff_recipients(db, office_id=lr.issuing_office_id)
    active_staff = [s for s in staff_list if s.get("is_active")]

    return LRShipmentStatusRecipientsResponse(
        lr_id=lr.id,
        lr_number=lr.lr_number,
        billing_client_name=lr.billing_customer.name if lr.billing_customer else None,
        billing_client_email=lr.billing_customer.email if lr.billing_customer else None,
        staff_recipients=active_staff,
        smtp_configured=bool(email_setting and email_setting.smtp_host and email_setting.is_active),
        smtp_sender=email_setting.sender_email if email_setting else None,
    )


@router.post("/lrs/{id}/shipment-status", response_model=LRResponse)
async def update_lr_shipment_status(
    id: int,
    req: LRShipmentStatusUpdateRequest,
    current_user: User = Depends(require_permission("transport", "lr_booking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    stmt = (
        select(LR)
        .where(LR.id == id)
        .options(
            selectinload(LR.billing_customer),
            selectinload(LR.consigner),
            selectinload(LR.consignee),
            selectinload(LR.origin_location),
            selectinload(LR.destination_location),
            selectinload(LR.issuing_office),
            selectinload(LR.job),
            selectinload(LR.hire_challan),
            selectinload(LR.own_truck_challan),
            selectinload(LR.load_type_rel),
            selectinload(LR.packing_method),
        )
    )
    lr = (await db.execute(stmt)).scalar_one_or_none()
    if not lr:
        raise NotFoundException(message=f"LR #{id} not found")
    ensure_record_office_access(lr.issuing_office_id, current_office, current_user)

    clean_status = req.status.strip()
    lr.shipment_status = clean_status
    if req.remarks:
        lr.remarks = req.remarks.strip()
    if req.eta:
        lr.eta = req.eta.strip()
    if clean_status.lower() == "delivered" and lr.status not in ["DELIVERED", "BILLED", "CLOSED"]:
        lr.status = "DELIVERED"

    from app.modules.settings import service as settings_service
    from app.services.email_service import send_smtp_email
    import logging
    logger = logging.getLogger("panther.shipment_status")

    email_setting = await settings_service.get_email_setting(db, office_id=lr.issuing_office_id)
    recipients_to_send: List[Tuple[str, str]] = []

    if req.notify_billing_client and lr.billing_customer and lr.billing_customer.email:
        clean_email = str(lr.billing_customer.email).strip()
        if clean_email and "@" in clean_email:
            recipients_to_send.append((lr.billing_customer.name, clean_email))

    if req.notify_staff:
        staff_list = await settings_service.list_staff_recipients(db, office_id=lr.issuing_office_id)
        for s in staff_list:
            if s.get("is_active") and s.get("email"):
                st_email = str(s["email"]).strip()
                if st_email and "@" in st_email and not any(r[1] == st_email for r in recipients_to_send):
                    recipients_to_send.append((s.get("name") or "Staff", st_email))

    dispatched_to: List[str] = []
    if recipients_to_send and email_setting and email_setting.is_active and email_setting.smtp_host:
        subject = f"Shipment Update: LR #{lr.lr_number} is now {clean_status}"
        html_body = _build_shipment_status_email_html(
            lr=lr,
            new_status=clean_status,
            remarks=req.remarks or "",
            eta=req.eta or lr.eta or "",
            updated_by=current_user.full_name or current_user.email,
        )
        for rc_name, rc_email in recipients_to_send:
            try:
                ok, msg = await send_smtp_email(
                    smtp_host=email_setting.smtp_host,
                    smtp_port=email_setting.smtp_port,
                    sender_email=email_setting.sender_email or "notifications@panthertms.com",
                    to_email=rc_email,
                    subject=subject,
                    html_content=html_body,
                    text_content=f"Shipment Update for LR #{lr.lr_number}: Status is {clean_status}. Remarks: {req.remarks or 'N/A'}. ETA: {req.eta or lr.eta or 'N/A'}.",
                    sender_name=email_setting.sender_name or "PantherTMS Dispatch",
                    smtp_user=email_setting.smtp_user,
                    smtp_password=email_setting.smtp_password,
                    use_tls=email_setting.use_tls,
                    use_ssl=email_setting.use_ssl,
                    timeout=10,
                )
                if ok:
                    dispatched_to.append(rc_email)
                else:
                    logger.warning(f"SMTP delivery error for {rc_email}: {msg}")
            except Exception as exc:
                logger.warning(f"Failed to dispatch shipment status email to {rc_email}: {exc}")

    history = list(lr.shipment_status_history or [])
    new_entry = {
        "id": len(history) + 1,
        "status": clean_status,
        "remarks": req.remarks or "",
        "eta": req.eta or lr.eta or "",
        "dispatch_date": str(lr.dispatch_date or lr.lr_date or date.today()),
        "updated_at": datetime.now().strftime("%d-%m-%Y (%I:%M:%S %p)").lower(),
        "updated_by": current_user.full_name or current_user.email,
        "email_triggered": len(dispatched_to) > 0,
        "recipients": dispatched_to,
    }
    history.append(new_entry)
    lr.shipment_status_history = history
    await db.commit()
    await db.refresh(lr)

    await log_activity(
        db=db,
        user=current_user,
        action="LR_SHIPMENT_STATUS_UPDATED",
        module="transport",
        entity_type="LR",
        entity_id=str(lr.id),
        entity_identifier=lr.lr_number,
        office_id=lr.issuing_office_id,
        details=f"Updated shipment status for LR {lr.lr_number} to {clean_status}" + (f" ({req.remarks})" if req.remarks else ""),
        details_json={"status": clean_status, "remarks": req.remarks, "eta": req.eta, "emails_sent": dispatched_to},
    )

    return _build_lr_response(lr)

@router.delete("/lrs/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_lr(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    HARD RULE 0 — NO DELETION IN PANTHER TMS.
    Every delete request is blocked, logged for audit, and rejected with 403 Forbidden.
    """
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="LR",
        entity_id=str(id),
        details=f"Blocked attempt to delete LR ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this LR. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this LR needs correction or cancellation.",
    )

# ==============================================================================
# 7. Hire Challans
# ==============================================================================
def _build_hire_challan_response(c: Any) -> HireChallanResponse:
    return HireChallanResponse(
        id=c.id,
        challan_number=c.challan_number,
        issuing_office_id=c.issuing_office_id,
        issuing_office_name=c.issuing_office.name if c.issuing_office else None,
        issuing_office_code=c.issuing_office.code if c.issuing_office else None,
        hc_series_id=c.hc_series_id,
        challan_date=c.challan_date,
        lr_id=c.lr_id,
        vehicle_number=c.vehicle_number,
        market_vehicle_id=c.market_vehicle_id,
        owner_id=c.owner_id,
        vendor_id=c.vendor_id,
        driver_id=c.driver_id,
        driver_name=c.driver_name,
        driver_phone=c.driver_phone,
        from_location=c.from_location,
        to_location=c.to_location,
        hire_rate=c.hire_rate,
        advance_amount=c.advance_amount,
        balance_amount=c.balance_amount,
        tds_category=c.tds_category,
        tds_rate=c.tds_rate,
        tds_amount=c.tds_amount,
        vendor_ref_no=c.vendor_ref_no,
        detention_charge=c.detention_charge,
        mamul_charges=c.mamul_charges,
        net_payable_amount=c.net_payable_amount,
        loading_expenses=c.loading_expenses or [],
        unloading_expenses=c.unloading_expenses or [],
        status=c.status,
        voucher_id=getattr(c, "voucher_id", None),
        financial_year=getattr(c, "financial_year", None),
        remarks=c.remarks,
        lr_number=c.lr.lr_number if c.lr else None,
        owner_name=c.vendor.name if c.vendor else (c.owner.name if c.owner else None),
        vendor_name=c.vendor.name if c.vendor else (c.owner.name if c.owner else None),
        created_by_user_id=getattr(c, "created_by_user_id", None),
        created_by_user_name=getattr(c, "created_by_user_name", None),
        issued_by=getattr(c, "created_by_user_name", None),
        created_at=c.created_at,
        updated_at=c.updated_at,
    )

@router.get("/hire-challans", response_model=List[HireChallanResponse])
async def list_hire_challans(
    vendor_id: Optional[int] = Query(None),
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    if not is_admin_user(current_user):
        eff_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not eff_role or not eff_role.permissions:
            raise ForbiddenException(
                message="Access denied. Missing permission: transport.hire_challan.view",
                details={"required": "transport.hire_challan.view"}
            )
        has_perm = any(
            _matches_permission("transport", "hire_challan", "view", p.module, p.feature, p.permission, p.is_allowed)
            or (
                p.is_allowed
                and (
                    (p.module == "accounts" and p.feature in ("payment_voucher", "voucher", "general") and p.permission in ("view", "create", "all"))
                    or (p.module.replace("-", "_") == "transport_reports" and p.feature in ("hc_register", "pending_hc") and p.permission in ("view", "all"))
                )
            )
            for p in eff_role.permissions
        )
        if not has_perm:
            raise ForbiddenException(
                message="Access denied. Missing permission: transport.hire_challan.view",
                details={"required": "transport.hire_challan.view"}
            )

    target_office_id = resolve_office_scope(current_office, current_user)
    async def _load_hcs():
        challans = await service.get_all_hire_challans(
            db,
            office_id=target_office_id,
            include_unassigned=False,
            vendor_id=vendor_id,
            limit=limit,
            offset=offset,
        )
        return [_build_hire_challan_response(c) for c in challans]

    return await cached_tenant_call(
        db,
        f"tr:hcs:{target_office_id if target_office_id is not None else 'all'}:{vendor_id}:{limit}:{offset}",
        30,
        _load_hcs,
    )

@router.get("/hire-challans/{id}", response_model=HireChallanResponse)
async def get_hire_challan(
    id: int,
    current_user: User = Depends(require_permission("transport", "hire_challan", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import HireChallan
    hc = await db.get(HireChallan, id)
    if not hc:
        raise AppException(status_code=404, error_code="NOT_FOUND", message="Hire Challan not found.")
    ensure_record_office_access(hc.issuing_office_id, current_office, current_user)
    return _build_hire_challan_response(hc)

@router.post("/hire-challans", response_model=HireChallanResponse, status_code=status.HTTP_201_CREATED)
async def create_hire_challan(
    data: HireChallanCreate,
    current_user: User = Depends(require_permission("transport", "hire_challan", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_hire_challans_per_month")
    eff_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    hc = await service.create_hire_challan(db, data, office_id=eff_office_id, current_user=current_user)
    target_office_id = hc.issuing_office_id or eff_office_id
    office_name = hc.issuing_office.name if getattr(hc, "issuing_office", None) else (current_office.name if current_office else None)
    office_code = hc.issuing_office.code if getattr(hc, "issuing_office", None) else (current_office.code if current_office else None)
    await log_activity(
        db=db,
        user=current_user,
        action="HIRE_CHALLAN_CREATED",
        module="transport",
        entity_type="HireChallan",
        entity_id=str(hc.id),
        entity_identifier=hc.challan_number,
        office_id=target_office_id,
        office_name=office_name,
        office_code=office_code,
        details_json={
            "challan_number": hc.challan_number,
            "vehicle_number": hc.vehicle_number,
            "driver_name": hc.driver_name,
            "hire_rate": float(hc.hire_rate or 0),
            "advance_amount": float(hc.advance_amount or 0),
            "balance_amount": float(hc.balance_amount or 0),
            "status": hc.status,
        },
    )
    return _build_hire_challan_response(hc)

@router.put("/hire-challans/{id}", response_model=HireChallanResponse)
async def update_hire_challan(
    id: int,
    data: HireChallanUpdate,
    current_user: User = Depends(require_permission("transport", "hire_challan", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import HireChallan
    existing = await db.get(HireChallan, id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    hc = await service.update_hire_challan(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="HIRE_CHALLAN_UPDATED",
        module="transport",
        entity_type="HireChallan",
        entity_id=str(hc.id),
        entity_identifier=hc.challan_number,
        office_id=hc.issuing_office_id,
        details=f"Updated Hire Challan {hc.challan_number}",
        details_json=data.model_dump(exclude_unset=True),
    )
    return _build_hire_challan_response(hc)

@router.post("/hire-challans/{id}/settle", response_model=HireChallanResponse)
async def settle_hire_challan(
    id: int,
    req: HireChallanSettleRequest,
    current_user: User = Depends(require_permission("transport", "hire_challan", "approve")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import HireChallan
    existing = await db.get(HireChallan, id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    hc = await service.settle_hire_challan(db, id, req.settlement_notes)
    await log_activity(
        db=db,
        user=current_user,
        action="HIRE_CHALLAN_SETTLED",
        module="transport",
        entity_type="HireChallan",
        entity_id=str(hc.id),
        entity_identifier=hc.challan_number,
        office_id=hc.issuing_office_id,
        details=f"Settled Hire Challan {hc.challan_number}" + (f" ({req.settlement_notes})" if req.settlement_notes else ""),
        details_json={"settlement_notes": req.settlement_notes, "status": hc.status},
    )
    return _build_hire_challan_response(hc)


# ==============================================================================
# 7b. Own Truck Challans (OTC) for Company-Owned Vehicles
# ==============================================================================
def _build_otc_response_from_diag(otc: Any, diag: Dict[str, Any]) -> OwnTruckChallanResponse:
    return OwnTruckChallanResponse(
        id=otc.id,
        otc_number=otc.otc_number,
        otc_date=otc.otc_date,
        financial_year=otc.financial_year,
        issuing_office_id=otc.issuing_office_id,
        issuing_office_name=otc.issuing_office.name if getattr(otc, "issuing_office", None) else None,
        issuing_office_code=otc.issuing_office.code if getattr(otc, "issuing_office", None) else None,
        series_id=otc.series_id,
        lr_id=otc.lr_id,
        lr_number=otc.lr.lr_number if getattr(otc, "lr", None) else None,
        job_id=otc.job_id,
        job_number=otc.job.job_number if getattr(otc, "job", None) else None,
        trip_number=otc.trip_number,
        company_vehicle_id=otc.company_vehicle_id,
        vehicle_number=otc.vehicle_number,
        vehicle_type=otc.company_vehicle.vehicle_type if getattr(otc, "company_vehicle", None) else None,
        driver_id=otc.driver_id,
        driver_name=otc.driver_name or (otc.driver.name if getattr(otc, "driver", None) else None),
        driver_phone=otc.driver_phone,
        from_location=otc.from_location,
        to_location=otc.to_location,
        opening_odometer_km=otc.opening_odometer_km,
        closing_odometer_km=otc.closing_odometer_km,
        total_km=otc.total_km,
        market_hire_benchmark=otc.market_hire_benchmark or Decimal("0.00"),
        benchmark_notes=otc.benchmark_notes,
        status=otc.status,
        closed_at=otc.closed_at,
        closure_remarks=otc.closure_remarks,
        remarks=otc.remarks,
        total_advances=diag.get("total_advances", Decimal("0.00")),
        open_advance_balance=diag.get("open_advance_balance", Decimal("0.00")),
        total_trip_expenses=diag.get("total_trip_expenses", Decimal("0.00")),
        driver_paid_expenses=diag.get("driver_paid_expenses", Decimal("0.00")),
        company_paid_expenses=diag.get("company_paid_expenses", Decimal("0.00")),
        freight_revenue=diag.get("freight_revenue", Decimal("0.00")),
        is_billed=diag.get("is_billed", False),
        driver_settled=diag.get("driver_settled", False),
        closure_blockers=diag.get("closure_blockers", []),
        created_by_user_name=otc.created_by_user_name,
        created_at=otc.created_at,
        updated_at=otc.updated_at,
    )


async def _build_otc_response(db: AsyncSession, otc: Any) -> OwnTruckChallanResponse:
    diag = await service.compute_otc_closure_diagnostics(db, otc)
    return _build_otc_response_from_diag(otc, diag)


def _ensure_otc_permission(current_user: User, perm: str, office_id: Optional[int] = None) -> None:
    if is_admin_user(current_user):
        return
    eff_role = get_effective_role(current_user, office_id)
    if not eff_role or not eff_role.permissions:
        raise ForbiddenException(message=f"Access denied. Missing permission: transport.own_truck_challan.{perm}")
    ok = any(
        _matches_permission("transport", feat, perm, p.module, p.feature, p.permission, p.is_allowed)
        for feat in ("own_truck_challan", "hire_challan", "lr_booking")
        for p in eff_role.permissions
    ) or any(
        _matches_permission("fleet", "general", perm, p.module, p.feature, p.permission, p.is_allowed)
        or (
            perm == "view"
            and p.is_allowed
            and p.module.replace("-", "_") == "transport_reports"
            and p.feature in ("otc_register", "pending_otc")
            and p.permission in ("view", "all")
        )
        for p in eff_role.permissions
    )
    if not ok:
        raise ForbiddenException(message=f"Access denied. Missing permission: transport.own_truck_challan.{perm}")


@router.get("/own-truck-challans", response_model=List[OwnTruckChallanResponse])
async def list_own_truck_challans(
    vehicle_number: Optional[str] = Query(None),
    driver_id: Optional[int] = Query(None),
    lr_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_otc_permission(current_user, "view", current_office.id if current_office else None)
    off_id = resolve_office_scope(current_office, current_user)
    async def _load_otcs():
        rows = await service.list_own_truck_challans(
            db,
            office_id=off_id,
            vehicle_number=vehicle_number,
            driver_id=driver_id,
            lr_id=lr_id,
            status_filter=status_filter,
            financial_year=financial_year,
            from_date=from_date,
            to_date=to_date,
        )
        diag_map = await service.compute_otc_closure_diagnostics_batch(db, rows)
        return [_build_otc_response_from_diag(r, diag_map.get(r.id, {})) for r in rows]

    return await cached_tenant_call(
        db,
        f"tr:otc:{off_id if off_id is not None else 'all'}:{vehicle_number or ''}:{driver_id}:{lr_id}:{status_filter or ''}:{financial_year or ''}:{from_date}:{to_date}",
        30,
        _load_otcs,
    )


@router.get("/own-truck-challans/{id}", response_model=OwnTruckChallanResponse)
async def get_own_truck_challan(
    id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_otc_permission(current_user, "view", current_office.id if current_office else None)
    otc = await service.get_own_truck_challan(db, id)
    ensure_record_office_access(otc.issuing_office_id, current_office, current_user)
    return await _build_otc_response(db, otc)


@router.post("/own-truck-challans", response_model=OwnTruckChallanResponse, status_code=status.HTTP_201_CREATED)
async def create_own_truck_challan(
    data: OwnTruckChallanCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_otc_permission(current_user, "create", current_office.id if current_office else None)
    eff_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    otc = await service.create_own_truck_challan(db, data, office_id=eff_office_id, current_user=current_user)
    await log_activity(
        db=db, user=current_user, action="OTC_CREATED", module="transport",
        entity_type="OwnTruckChallan", entity_id=str(otc.id), entity_identifier=otc.otc_number,
        office_id=otc.issuing_office_id,
        details_json={"otc_number": otc.otc_number, "vehicle_number": otc.vehicle_number, "driver_name": otc.driver_name, "market_hire_benchmark": float(otc.market_hire_benchmark or 0)},
    )
    return await _build_otc_response(db, otc)


@router.put("/own-truck-challans/{id}", response_model=OwnTruckChallanResponse)
async def update_own_truck_challan(
    id: int,
    data: OwnTruckChallanUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_otc_permission(current_user, "edit", current_office.id if current_office else None)
    existing = await service.get_own_truck_challan(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    otc = await service.update_own_truck_challan(db, id, data)
    await log_activity(
        db=db, user=current_user, action="OTC_UPDATED", module="transport",
        entity_type="OwnTruckChallan", entity_id=str(otc.id), entity_identifier=otc.otc_number,
        office_id=otc.issuing_office_id, details=f"Updated OTC {otc.otc_number}",
    )
    return await _build_otc_response(db, otc)


@router.post("/own-truck-challans/{id}/close", response_model=OwnTruckChallanResponse)
async def close_own_truck_challan(
    id: int,
    data: OwnTruckChallanCloseRequest = OwnTruckChallanCloseRequest(),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_otc_permission(current_user, "edit", current_office.id if current_office else None)
    existing = await service.get_own_truck_challan(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    otc = await service.close_own_truck_challan(db, id, data, user_id=current_user.id)
    await log_activity(
        db=db, user=current_user, action="OTC_CLOSED", module="transport",
        entity_type="OwnTruckChallan", entity_id=str(otc.id), entity_identifier=otc.otc_number,
        office_id=otc.issuing_office_id, details=f"Closed OTC {otc.otc_number}",
    )
    return await _build_otc_response(db, otc)


@router.post("/own-truck-challans/{id}/cancel", response_model=OwnTruckChallanResponse)
async def cancel_own_truck_challan(
    id: int,
    reason: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    _ensure_otc_permission(current_user, "edit", current_office.id if current_office else None)
    existing = await service.get_own_truck_challan(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    otc = await service.cancel_own_truck_challan(db, id, reason=reason)
    await log_activity(
        db=db, user=current_user, action="OTC_CANCELLED", module="transport",
        entity_type="OwnTruckChallan", entity_id=str(otc.id), entity_identifier=otc.otc_number,
        office_id=otc.issuing_office_id, details=f"Cancelled OTC {otc.otc_number}",
    )
    return await _build_otc_response(db, otc)

@router.delete("/hire-challans/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_hire_challan(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    HARD RULE 0 — NO DELETION IN PANTHER TMS.
    Every delete request is blocked, logged for audit, and rejected with 403 Forbidden.
    """
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="HireChallan",
        entity_id=str(id),
        details=f"Blocked attempt to delete Hire Challan ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this challan. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this challan needs correction or cancellation.",
    )

# ==============================================================================
# 8. Arrival Reports
# ==============================================================================
def _build_arrival_report_response(r: ArrivalReport) -> ArrivalReportResponse:
    arr_date = r.arrival_date
    del_date = getattr(r, "delivered_date", None) or (arr_date.date() if isinstance(arr_date, datetime) else arr_date)
    # Safely extract relations from __dict__ to avoid async MissingGreenlet on unloaded relationships
    lr = r.__dict__.get("lr")
    hc = r.__dict__.get("hire_challan")
    vendor = r.__dict__.get("vendor")
    dn = r.__dict__.get("debit_note_voucher")
    cn = r.__dict__.get("credit_note_voucher")

    resolved_vendor_name = r.vendor_name or (getattr(vendor, "name", None) if vendor else None)
    if not resolved_vendor_name and hc:
        resolved_vendor_name = (getattr(hc, "created_by_user_name", None) if getattr(hc, "created_by_user_name", None) else None)
        if hasattr(hc, "vendor") and hc.vendor:
            resolved_vendor_name = hc.vendor.name
        elif hasattr(hc, "owner") and hc.owner:
            resolved_vendor_name = hc.owner.name

    return ArrivalReportResponse(
        id=r.id,
        report_number=r.report_number,
        series_id=r.series_id,
        arrival_date=arr_date,
        delivered_date=del_date,
        delivered_time=r.delivered_time,
        goods_condition=r.goods_condition or "CORRECT",
        vendor_id=r.vendor_id,
        vendor_name=resolved_vendor_name,
        debit_note_voucher_id=r.debit_note_voucher_id,
        credit_note_voucher_id=r.credit_note_voucher_id,
        debit_note_number=getattr(dn, "voucher_number", None) if dn else None,
        credit_note_number=getattr(cn, "voucher_number", None) if cn else None,
        lr_id=r.lr_id,
        hire_challan_id=r.hire_challan_id,
        job_id=r.job_id,
        issuing_office_id=r.issuing_office_id,
        customer_name=r.customer_name,
        from_location=r.from_location,
        to_location=r.to_location,
        lr_date=r.lr_date or (getattr(lr, "lr_date", None) if lr else None),
        transit_days=r.transit_days or 0,
        eta=r.eta or (getattr(lr, "eta", None) if lr else None),
        booked_packages=r.booked_packages or (getattr(lr, "package_count", 0) if lr else 0),
        booked_weight=r.booked_weight or (getattr(lr, "actual_weight_mt", Decimal("0.000")) if lr else Decimal("0.000")),
        issued_by=r.issued_by or (getattr(hc, "created_by_user_name", None) if hc else None),
        vehicle_number=r.vehicle_number or (getattr(hc, "vehicle_number", None) if hc else (getattr(lr, "vehicle_number", None) if lr else None)),
        delivered_packages=r.delivered_packages or r.packages_received or 0,
        delivered_weight=r.delivered_weight or Decimal("0.000"),
        shortage_packages=r.shortage_packages or r.packages_short or 0,
        shortage_weight=r.shortage_weight or Decimal("0.000"),
        damage_packages=r.damage_packages or r.packages_damaged or 0,
        damage_remarks=r.damage_remarks or r.condition_remarks,
        deduction_shortage=r.deduction_shortage or Decimal("0.00"),
        deduction_others=r.deduction_others or Decimal("0.00"),
        deduction_damage=r.deduction_damage or Decimal("0.00"),
        deduction_delay=r.deduction_delay or Decimal("0.00"),
        total_deductions=r.total_deductions or Decimal("0.00"),
        payable_detention=r.payable_detention or Decimal("0.00"),
        payable_mis_others=r.payable_mis_others or Decimal("0.00"),
        payable_labour=r.payable_labour or Decimal("0.00"),
        payable_border_expense=r.payable_border_expense or Decimal("0.00"),
        total_additional_payable=r.total_additional_payable or Decimal("0.00"),
        net_amount=r.net_amount or Decimal("0.00"),
        destination_hub=r.destination_hub,
        packages_received=r.delivered_packages or r.packages_received or 0,
        packages_damaged=r.damage_packages or r.packages_damaged or 0,
        packages_short=r.shortage_packages or r.packages_short or 0,
        condition_remarks=r.condition_remarks,
        unloaded_by=r.unloaded_by,
        receiver_name=r.receiver_name,
        status=r.status,
        lr_number=getattr(lr, "lr_number", None) if lr else None,
        challan_number=getattr(hc, "challan_number", None) if hc else None,
        created_at=r.created_at,
        updated_at=r.updated_at,
    )

@router.get("/arrival-reports/lr-options")
async def get_arrival_lr_options(
    current_user: User = Depends(require_permission("transport", "arrival_reports", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    return await service.get_arrival_lr_options(db, office_id=office_id, include_unassigned=include_unassigned)

@router.get("/arrival-reports/next-number")
async def get_arrival_report_next_number(
    series_id: Optional[int] = Query(None),
    current_user: User = Depends(require_permission("transport", "arrival_reports", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.modules.settings.series_service import check_series_status
    target_office_id = resolve_office_scope(current_office, current_user)
    return await check_series_status(db, "ARRIVAL_REPORT", office_id=target_office_id, series_id=series_id)

@router.get("/arrival-reports", response_model=List[ArrivalReportResponse])
async def list_arrival_reports(
    current_user: User = Depends(require_permission("transport", "arrival_reports", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    reports = await service.get_all_arrival_reports(db, office_id=office_id, include_unassigned=include_unassigned)
    return [_build_arrival_report_response(r) for r in reports]

@router.get("/arrival-reports/{id}", response_model=ArrivalReportResponse)
async def get_arrival_report(
    id: int,
    current_user: User = Depends(require_permission("transport", "arrival_reports", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    ar = await service.get_arrival_report_by_id(db, id)
    if not ar:
        raise HTTPException(status_code=404, detail="Arrival report not found.")
    ensure_record_office_access(ar.issuing_office_id, current_office, current_user)
    return _build_arrival_report_response(ar)

@router.post("/arrival-reports", response_model=ArrivalReportResponse, status_code=status.HTTP_201_CREATED)
async def create_arrival_report(
    data: ArrivalReportCreate,
    current_user: User = Depends(require_permission("transport", "arrival_reports", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    eff_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    ar = await service.create_arrival_report(db, data, current_user=current_user, office_id=eff_office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="ARRIVAL_REPORT_CREATED",
        module="transport",
        entity_type="ArrivalReport",
        entity_id=str(ar.id),
        entity_identifier=ar.report_number,
        details=f"Created Arrival Report {ar.report_number} for LR #{ar.lr_id}",
        details_json={
            "report_number": ar.report_number,
            "lr_id": ar.lr_id,
            "hire_challan_id": ar.hire_challan_id,
            "delivered_packages": ar.delivered_packages,
            "shortage_packages": ar.shortage_packages,
            "damage_packages": ar.damage_packages,
            "total_deductions": float(ar.total_deductions or 0),
            "total_additional_payable": float(ar.total_additional_payable or 0),
            "status": ar.status,
        },
    )
    return _build_arrival_report_response(ar)

@router.put("/arrival-reports/{id}", response_model=ArrivalReportResponse)
async def update_arrival_report(
    id: int,
    data: ArrivalReportUpdate,
    current_user: User = Depends(require_permission("transport", "arrival_reports", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_arrival_report_by_id(db, id)
    if not existing:
        raise HTTPException(status_code=404, detail="Arrival report not found.")
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    ar = await service.update_arrival_report(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="ARRIVAL_REPORT_UPDATED",
        module="transport",
        entity_type="ArrivalReport",
        entity_id=str(ar.id),
        entity_identifier=ar.report_number,
        details=f"Updated Arrival Report {ar.report_number}",
    )
    return _build_arrival_report_response(ar)

@router.delete("/arrival-reports/{id}")
async def delete_arrival_report(
    id: int,
    current_user: User = Depends(require_permission("transport", "arrival_reports", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    ar = await service.get_arrival_report_by_id(db, id)
    if not ar:
        raise HTTPException(status_code=404, detail="Arrival report not found.")
    ensure_record_office_access(ar.issuing_office_id, current_office, current_user)
    rep_num = ar.report_number
    await service.delete_arrival_report(db, id)
    await log_activity(
        db=db,
        user=current_user,
        action="ARRIVAL_REPORT_DELETED",
        module="transport",
        entity_type="ArrivalReport",
        entity_id=str(id),
        entity_identifier=rep_num,
        details=f"Deleted Arrival Report {rep_num}",
    )
    return {"message": f"Arrival report {rep_num} deleted successfully."}

# ==============================================================================
# 9. POD Records & Verification
# ==============================================================================
@router.get("/pod-records", response_model=List[PODRecordResponse])
async def list_pod_records(
    current_user: User = Depends(require_permission("transport", "pod_records", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    pods = await service.get_all_pod_records(db, office_id=office_id, include_unassigned=include_unassigned)
    return [
        PODRecordResponse(
            id=p.id,
            pod_number=p.pod_number,
            lr_id=p.lr_id,
            delivery_date=p.delivery_date,
            receiver_name=p.receiver_name,
            receiver_phone=p.receiver_phone,
            received_condition=p.received_condition,
            packages_delivered=p.packages_delivered,
            document_path=p.document_path,
            remarks=p.remarks,
            verification_status=p.verification_status,
            verified_by_user_id=p.verified_by_user_id,
            verified_at=p.verified_at,
            lr_number=p.lr.lr_number if p.lr else None,
            created_at=p.created_at,
            updated_at=p.updated_at,
        )
        for p in pods
    ]

@router.post("/pod-records", response_model=PODRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_pod_record(
    data: PODRecordCreate,
    current_user: User = Depends(require_permission("transport", "pod_records", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    ref_lr = await db.get(LR, data.lr_id)
    if ref_lr:
        ensure_record_office_access(ref_lr.issuing_office_id, current_office, current_user)
    pod = await service.create_pod_record(db, data)
    await log_activity(
        db=db,
        user=current_user,
        action="POD_UPLOADED",
        module="transport",
        entity_type="POD",
        entity_id=str(pod.id),
        entity_identifier=pod.pod_number or f"LR-{pod.lr_id}",
        details=f"Uploaded POD for LR ID {pod.lr_id}",
        details_json={"lr_id": pod.lr_id, "packages_delivered": pod.packages_delivered},
    )
    return PODRecordResponse(
        id=pod.id,
        pod_number=pod.pod_number,
        lr_id=pod.lr_id,
        delivery_date=pod.delivery_date,
        receiver_name=pod.receiver_name,
        receiver_phone=pod.receiver_phone,
        received_condition=pod.received_condition,
        packages_delivered=pod.packages_delivered,
        document_path=pod.document_path,
        remarks=pod.remarks,
        verification_status=pod.verification_status,
        verified_by_user_id=pod.verified_by_user_id,
        verified_at=pod.verified_at,
        lr_number=pod.lr.lr_number if pod.lr else None,
        created_at=pod.created_at,
        updated_at=pod.updated_at,
    )

@router.post("/pod-records/{id}/verify", response_model=PODRecordResponse)
async def verify_pod_record(
    id: int,
    req: PODRecordVerifyRequest,
    current_user: User = Depends(require_permission("transport", "pod_records", "approve")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    from app.tenant_db.models import PODRecord
    existing = await db.get(PODRecord, id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    pod = await service.verify_pod_record(db, id, req.verification_status, user_id=current_user.id, notes=req.verification_notes)
    await log_activity(
        db=db,
        user=current_user,
        action="POD_VERIFIED",
        module="transport",
        entity_type="POD",
        entity_id=str(pod.id),
        entity_identifier=pod.pod_number or f"LR-{pod.lr_id}",
        details=f"Verified POD for LR ID {pod.lr_id} (Status: {req.verification_status})",
        details_json={"lr_id": pod.lr_id, "verification_status": req.verification_status, "remarks": req.verification_notes},
    )
    return PODRecordResponse(
        id=pod.id,
        pod_number=pod.pod_number,
        lr_id=pod.lr_id,
        delivery_date=pod.delivery_date,
        receiver_name=pod.receiver_name,
        receiver_phone=pod.receiver_phone,
        received_condition=pod.received_condition,
        packages_delivered=pod.packages_delivered,
        document_path=pod.document_path,
        remarks=pod.remarks,
        verification_status=pod.verification_status,
        verified_by_user_id=pod.verified_by_user_id,
        verified_at=pod.verified_at,
        lr_number=pod.lr.lr_number if pod.lr else None,
        created_at=pod.created_at,
        updated_at=pod.updated_at,
    )

# ==============================================================================
# 10. Loading Slips
# ==============================================================================
def _build_loading_slip_response(s: Any) -> LoadingSlipResponse:
    cons = getattr(s, "consigner", None)
    orig = getattr(s, "origin_location", None)
    dest = getattr(s, "destination_location", None)
    lr = getattr(s, "lr", None)
    office = getattr(s, "issuing_office", None)
    return LoadingSlipResponse(
        id=s.id,
        slip_number=s.slip_number,
        slip_date=s.slip_date,
        slip_series_id=s.slip_series_id,
        issuing_office_id=s.issuing_office_id,
        issuing_office_name=office.name if office else None,
        issuing_office_code=office.code if office else None,
        vehicle_number=s.vehicle_number,
        consigner_id=s.consigner_id,
        consigner_name=s.consigner_name or (cons.name if cons else None),
        phone=s.phone,
        email=s.email,
        pan=s.pan,
        lorry_coordinator=s.lorry_coordinator,
        lorry_coordinator_phone=s.lorry_coordinator_phone,
        origin_location_id=s.origin_location_id,
        destination_location_id=s.destination_location_id,
        loading_point=s.loading_point or (orig.city_name if orig else None),
        unloading_point=s.unloading_point or (dest.city_name if dest else None),
        origin_city=orig.city_name if orig else s.loading_point,
        origin_location_display=_location_display(orig) or s.loading_point,
        destination_city=dest.city_name if dest else s.unloading_point,
        destination_location_display=_location_display(dest) or s.unloading_point,
        lr_id=s.lr_id,
        lr_number=lr.lr_number if lr else None,
        loading_date=s.loading_date,
        remark=s.remark,
        total_freight=s.total_freight,
        advance_amount=s.advance_amount,
        advance_diesel_slip=getattr(s, "advance_diesel_slip", Decimal("0.00")) or Decimal("0.00"),
        detention_charge=s.detention_charge,
        commission_amount=s.commission_amount,
        mamul_hammali=s.mamul_hammali,
        total_amount=s.total_amount,
        hire_challan_id=s.hire_challan_id,
        created_by_user_id=s.created_by_user_id,
        created_at=s.created_at,
        updated_at=s.updated_at,
    )


@router.get("/loading-slips", response_model=List[LoadingSlipResponse])
async def list_loading_slips(
    current_user: User = Depends(require_permission("transport", "loading_slip", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    slips = await service.get_all_loading_slips(db, office_id=target_office_id, include_unassigned=include_unassigned)
    return [_build_loading_slip_response(s) for s in slips]


@router.get("/loading-slips/{id}", response_model=LoadingSlipResponse)
async def get_loading_slip(
    id: int,
    current_user: User = Depends(require_permission("transport", "loading_slip", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    slip = await service.get_loading_slip_by_id(db, id)
    ensure_record_office_access(slip.issuing_office_id, current_office, current_user)
    return _build_loading_slip_response(slip)


@router.post("/loading-slips", response_model=LoadingSlipResponse, status_code=status.HTTP_201_CREATED)
async def create_loading_slip(
    data: LoadingSlipCreate,
    current_user: User = Depends(require_permission("transport", "loading_slip", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    eff_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    slip = await service.create_loading_slip(db, data, user_id=current_user.id, office_id=eff_office_id)
    target_office_id = slip.issuing_office_id or eff_office_id
    office_name = slip.issuing_office.name if getattr(slip, "issuing_office", None) else (current_office.name if current_office else None)
    office_code = slip.issuing_office.code if getattr(slip, "issuing_office", None) else (current_office.code if current_office else None)
    await log_activity(
        db=db,
        user=current_user,
        action="LOADING_SLIP_CREATED",
        module="transport",
        entity_type="LoadingSlip",
        entity_id=str(slip.id),
        entity_identifier=slip.slip_number,
        office_id=target_office_id,
        office_name=office_name,
        office_code=office_code,
        details=f"Created Loading Slip {slip.slip_number}",
        details_json={"slip_number": slip.slip_number, "vehicle_number": slip.vehicle_number, "total_amount": float(slip.total_amount or 0)},
    )
    return _build_loading_slip_response(slip)


@router.put("/loading-slips/{id}", response_model=LoadingSlipResponse)
async def update_loading_slip(
    id: int,
    data: LoadingSlipUpdate,
    current_user: User = Depends(require_permission("transport", "loading_slip", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_loading_slip_by_id(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    slip = await service.update_loading_slip(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="LOADING_SLIP_UPDATED",
        module="transport",
        entity_type="LoadingSlip",
        entity_id=str(slip.id),
        entity_identifier=slip.slip_number,
        office_id=slip.issuing_office_id,
        details=f"Updated Loading Slip {slip.slip_number}",
        details_json=data.model_dump(exclude_unset=True),
    )
    return _build_loading_slip_response(slip)


@router.delete("/loading-slips/{id}", status_code=status.HTTP_403_FORBIDDEN)
async def delete_loading_slip(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    """HARD RULE 0 — NO DELETION IN PANTHER TMS."""
    await log_activity(
        db=db,
        user=current_user,
        action="BLOCKED_DELETE_ATTEMPT",
        module="transport",
        entity_type="LoadingSlip",
        entity_id=str(id),
        details=f"Blocked attempt to delete Loading Slip ID {id}. Deletion is not allowed in Panther TMS.",
        status="BLOCKED",
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You cannot delete this loading slip. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this slip needs correction or cancellation.",
    )

# ==============================================================================
# 11. E-Way Bills (Manual Entry & Live Portal Fetch)
# ==============================================================================
@router.get("/eway-bill/fetch")
async def fetch_eway_bill_details(
    ewb_number: Optional[str] = Query(None, description="12-digit E-Way Bill Number"),
    ewbNo: Optional[str] = Query(None, description="Legacy ewbNo parameter matching ajax_get_ewb.php"),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target = ewb_number or ewbNo
    if not target or not target.strip():
        raise AppException(status_code=400, error_code="MISSING_EWB_PARAM", message="Please provide an E-Way Bill Number to fetch.")
    return await service.fetch_live_eway_bill(db, target.strip(), office_id=resolve_office_scope(current_office, current_user))


@router.get("/eway-bills", response_model=List[EWayBillResponse])
async def list_eway_bills(
    current_user: User = Depends(require_permission("transport", "eway_bill", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    bills = await service.get_all_eway_bills(db, office_id=target_office_id, include_unassigned=include_unassigned)
    return [
        EWayBillResponse(
            id=b.id,
            eway_bill_number=b.eway_bill_number,
            lr_id=b.lr_id,
            generated_date=b.generated_date,
            valid_until=b.valid_until,
            from_pincode=b.from_pincode,
            to_pincode=b.to_pincode,
            approx_distance_km=b.approx_distance_km,
            vehicle_number=b.vehicle_number,
            status=b.status,
            is_manual_entry=b.is_manual_entry,
            notes=b.notes,
            lr_number=b.lr.lr_number if b.lr else None,
            created_at=b.created_at,
            updated_at=b.updated_at,
        )
        for b in bills
    ]

@router.post("/eway-bills", response_model=EWayBillResponse, status_code=status.HTTP_201_CREATED)
async def create_eway_bill(
    data: EWayBillCreate,
    current_user: User = Depends(require_permission("transport", "eway_bill", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    b = await service.create_eway_bill(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="EWAY_BILL_CREATED",
        module="transport",
        entity_type="EWayBill",
        entity_id=str(b.id),
        entity_identifier=b.eway_bill_number,
        details=f"Generated E-Way Bill {b.eway_bill_number}",
        details_json={"eway_bill_number": b.eway_bill_number, "vehicle_number": b.vehicle_number},
    )
    return EWayBillResponse(
        id=b.id,
        eway_bill_number=b.eway_bill_number,
        lr_id=b.lr_id,
        generated_date=b.generated_date,
        valid_until=b.valid_until,
        from_pincode=b.from_pincode,
        to_pincode=b.to_pincode,
        approx_distance_km=b.approx_distance_km,
        vehicle_number=b.vehicle_number,
        status=b.status,
        is_manual_entry=b.is_manual_entry,
        notes=b.notes,
        created_at=b.created_at,
        updated_at=b.updated_at,
    )

# ==============================================================================
# 12. Tracking Telemetry (FASTag / GPS / SIM Telemetry Shell per Rules §2)
# ==============================================================================
@router.get("/tracking", response_model=List[TrackingPingResponse])
async def get_tracking_telemetry(
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.get_latest_tracking_pings(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/tracking", response_model=TrackingPingResponse, status_code=status.HTTP_201_CREATED)
async def record_tracking_ping(
    data: TrackingPingCreate,
    current_user: User = Depends(require_permission("transport", "tracking", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    return await service.record_tracking_ping(db, data, office_id=office_id)


# ==============================================================================
# 13. Freight Tiger SIM-Based Tracking (PRD §11 / FT Trip APIs)
# ==============================================================================

def _format_sim_trip(t: Any) -> SIMTripResponse:
    consignor_name = getattr(t, "consignor_name", None)
    consignee_name = getattr(t, "consignee_name", None)
    if not consignor_name and getattr(t, "lr", None) and getattr(t.lr, "consigner", None):
        consignor_name = t.lr.consigner.name
    if not consignee_name and getattr(t, "lr", None) and getattr(t.lr, "consignee", None):
        consignee_name = t.lr.consignee.name

    operator_name = getattr(t, "operator_name", None)
    if not operator_name and t.driver_phone:
        from app.integrations.freight_tiger import detect_telecom_operator
        operator_name = detect_telecom_operator(t.driver_phone)

    return SIMTripResponse(
        id=t.id,
        feed_unique_id=t.feed_unique_id,
        ft_trip_id=t.ft_trip_id,
        lr_id=t.lr_id,
        lr_number=t.lr.lr_number if getattr(t, "lr", None) else None,
        vehicle_number=t.vehicle_number,
        driver_name=t.driver_name,
        driver_phone=t.driver_phone,
        operator_name=operator_name or "Jio",
        consignor_name=consignor_name or "NA",
        consignee_name=consignee_name or "NA",
        milestone=getattr(t, "milestone", "In Transit") or "In Transit",
        trip_direction=getattr(t, "trip_direction", "Outbound") or "Outbound",
        is_delayed=bool(getattr(t, "is_delayed", False)),
        is_starred=bool(getattr(t, "is_starred", False)),
        ewb_number=getattr(t, "ewb_number", None),
        ewb_expiry=getattr(t, "ewb_expiry", None),
        comments=getattr(t, "comments", []) or [],
        consent_status=t.consent_status,
        is_consent_done=t.is_consent_done,
        status=t.status,
        status_code=t.status_code,
        share_url=t.share_url,
        last_latitude=t.last_latitude,
        last_longitude=t.last_longitude,
        last_location_address=t.last_location_address,
        recorded_at=t.recorded_at,
        eta=t.eta,
        eta_updated_at=t.eta_updated_at,
        distance_remaining_km=t.distance_remaining_km,
        total_distance_km=t.total_distance_km,
        origin_address=t.origin_address,
        destination_address=t.destination_address,
        route_code=t.route_code,
        last_synced_at=t.last_synced_at,
        last_billed_at=getattr(t, "last_billed_at", None),
        billing_cycles_charged=getattr(t, "billing_cycles_charged", 1) or 1,
        closed_at=t.closed_at,
        close_comment=t.close_comment,
        created_at=t.created_at,
        updated_at=t.updated_at,
    )


@router.get("/tracking/sim", response_model=List[SIMTripResponse])
async def list_sim_trips(
    status_filter: Optional[str] = None,
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Lists SIM-based trip tracking records for the active issuing office."""
    trips = await service.get_sim_trips(
        db,
        status_filter=status_filter,
        office_id=resolve_office_scope(current_office, current_user),
    )
    return [_format_sim_trip(t) for t in trips]


@router.post("/tracking/sim/start", response_model=SIMTripResponse, status_code=status.HTTP_201_CREATED)
async def start_sim_tracking(
    data: SIMTripCreate,
    current_user: User = Depends(require_permission("transport", "tracking", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Initiates Freight Tiger SIM-based tracking for a vehicle & driver.
    Queues telecom carrier driver consent SMS.
    Deducts ₹8.50 from SIM Tracking Wallet for initial 24 hours.
    """
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    trip = await service.create_sim_trip(
        db,
        data,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        office_id=office_id,
    )
    await log_activity(
        db=db,
        user=current_user,
        action="SIM_TRIP_STARTED",
        module="transport",
        entity_type="SIMTrip",
        entity_id=str(trip.id),
        entity_identifier=trip.vehicle_number,
        details=f"Started SIM tracking for {trip.vehicle_number} (Driver: {trip.driver_phone})",
        details_json={"vehicle_number": trip.vehicle_number, "driver_phone": trip.driver_phone, "ft_trip_id": trip.ft_trip_id},
    )
    return _format_sim_trip(trip)


@router.get("/tracking/sim/{trip_id}", response_model=SIMTripResponse)
async def get_sim_trip(
    trip_id: int,
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    trip = await service.get_sim_trip_by_id(db, trip_id)
    if not trip:
        raise NotFoundException("SIM Trip not found")
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    return _format_sim_trip(trip)


@router.post("/tracking/sim/{trip_id}/sync", response_model=SIMTripResponse)
async def sync_sim_trip(
    trip_id: int,
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Polls Freight Tiger for live GPS/cell-tower coordinates and consent status."""
    trip = await service.get_sim_trip_by_id(db, trip_id)
    if not trip:
        raise NotFoundException("SIM Trip not found")
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    updated_trip = await service.sync_sim_trip(
        db,
        trip,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
    )
    return _format_sim_trip(updated_trip)


@router.post("/tracking/sim/{trip_id}/close", response_model=SIMTripResponse)
async def close_sim_trip(
    trip_id: int,
    data: SIMTripClose,
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Terminates SIM-based tracking session via Freight Tiger CloseTrip API."""
    trip = await service.get_sim_trip_by_id(db, trip_id)
    if not trip:
        raise NotFoundException("SIM Trip not found")
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    updated_trip = await service.close_sim_trip(db, trip, comment=data.comment)
    await log_activity(
        db=db,
        user=current_user,
        action="SIM_TRIP_CLOSED",
        module="transport",
        entity_type="SIMTrip",
        entity_id=str(trip.id),
        entity_identifier=trip.vehicle_number,
        details=f"Closed SIM tracking for {trip.vehicle_number}",
        details_json={"vehicle_number": trip.vehicle_number, "comment": data.comment},
    )
    return _format_sim_trip(updated_trip)


@router.patch("/tracking/sim/{trip_id}", response_model=SIMTripResponse)
async def update_sim_trip(
    trip_id: int,
    data: SIMTripUpdate,
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Updates editable SIM trip parameters (driver details, star status, milestone, operator)."""
    trip = await service.get_sim_trip_by_id(db, trip_id)
    if not trip:
        raise NotFoundException("SIM Trip not found")
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    updated_trip = await service.update_sim_trip(db, trip, data)
    return _format_sim_trip(updated_trip)


@router.post("/tracking/sim/{trip_id}/comments", response_model=SIMTripResponse)
async def add_sim_trip_comment(
    trip_id: int,
    data: SIMTripCommentCreate,
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Appends an operational note or dispatcher comment to the trip record."""
    trip = await service.get_sim_trip_by_id(db, trip_id)
    if not trip:
        raise NotFoundException("SIM Trip not found")
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    author_name = current_user.full_name or current_user.email or "Dispatcher"
    updated_trip = await service.add_sim_trip_comment(db, trip, data.comment, author=author_name)
    return _format_sim_trip(updated_trip)


@router.post("/tracking/sim/{trip_id}/simulate-consent", response_model=SIMTripResponse)
async def simulate_sim_consent(
    trip_id: int,
    data: SIMConsentSimulate,
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Sandbox demonstration endpoint: simulates driver SMS reply accepting telecom consent."""
    trip = await service.get_sim_trip_by_id(db, trip_id)
    if not trip:
        raise NotFoundException("SIM Trip not found")
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    updated_trip = await service.simulate_sim_consent(
        db,
        trip,
        is_consent_done=data.is_consent_done,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
    )
    return _format_sim_trip(updated_trip)


@router.post("/tracking/sim/sync-all", response_model=SIMTrackingSyncResponse)
async def sync_all_sim_trips(
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Polls Freight Tiger for all open line-haul trips."""
    count = await service.sync_all_active_sim_trips(
        db,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        office_id=resolve_office_scope(current_office, current_user),
    )
    return SIMTrackingSyncResponse(trips_synced=count, message=f"Successfully synced {count} active SIM tracking trips.")



# ==============================================================================
# 14. FASTag Tracking Endpoints
# ==============================================================================

@router.get("/tracking/fastag/config", response_model=FastagConfigResponse)
async def get_fastag_config(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Returns whether FASTag API and Google Maps API are configured in the environment."""
    from app.core.config import settings
    from app.core.database import ControlSessionLocal
    from app.control.models import Tenant as ControlTenant
    from app.tenant_db.models import CompanySetting
    from sqlalchemy import select, inspect as sa_inspect

    credits_left = 0
    try:
        async with ControlSessionLocal() as session:
            stmt = select(ControlTenant.fastag_credits_left).where(
                ControlTenant.tenant_id == tenant.tenant_id
            )
            res = await session.execute(stmt)
            val = res.scalar_one_or_none()
            if val is not None:
                credits_left = int(val)
    except Exception:
        pass

    cooldown_minutes = 10
    try:
        office_id = resolve_office_scope(current_office, current_user)
        cs_stmt = select(CompanySetting.fastag_cooldown_minutes)
        if office_id is not None:
            cs_stmt = cs_stmt.where(CompanySetting.issuing_office_id == office_id)
        cs_res = await db.execute(cs_stmt.limit(1))
        cs_val = cs_res.scalar_one_or_none()
        if cs_val is not None:
            cooldown_minutes = int(cs_val)
    except Exception:
        pass

    return FastagConfigResponse(
        google_maps_configured=bool(settings.GOOGLE_MAPS_API_KEY),
        fastag_api_configured=bool(settings.FASTAG_API_KEY),
        default_map_engine="google" if settings.GOOGLE_MAPS_API_KEY else "leaflet",
        google_maps_api_key=settings.GOOGLE_MAPS_API_KEY or "",
        fastag_credits_left=credits_left,
        rate_per_fetch=1.50,
        cooldown_minutes=cooldown_minutes,
    )


@router.get("/tracking/fastag/track", response_model=FastagTrackResponse)
async def track_fastag_vehicle_endpoint(
    vehicle: str = Query(..., description="Vehicle registration number to track"),
    force: bool = Query(False, description="Bypass 1-hour cooldown and query live FASTag API"),
    manual_from: Optional[str] = Query(None, description="Manual origin location name"),
    manual_to: Optional[str] = Query(None, description="Manual destination location name"),
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Live FASTag vehicle tracking.
    Queries toll plaza logs, calculates highway progress & distances,
    and returns full route waypoints and timeline.
    Checks tenant API credit balance in panther_control and blocks live calls if 0.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.track_fastag_vehicle(
        db=db,
        vehicle_number=vehicle,
        force_sync=force,
        manual_from=manual_from,
        manual_to=manual_to,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        office_id=office_id,
    )


@router.post("/tracking/fastag/trips", response_model=FastagTripResponse, status_code=status.HTTP_201_CREATED)
async def create_fastag_trip_endpoint(
    data: FastagTripCreate,
    current_user: User = Depends(require_permission("transport", "tracking", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Saves a FASTag trip record with manual From/To waypoints or links to LR.
    Allows tracking vehicles independently from LR consignments.
    """
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    trip = await service.create_manual_fastag_trip(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="FASTAG_TRIP_STARTED",
        module="transport",
        entity_type="FastagTrip",
        entity_id=str(trip.id),
        entity_identifier=trip.vehicle_number,
        details=f"Started FASTag trip for vehicle {trip.vehicle_number}",
        details_json={"vehicle_number": trip.vehicle_number, "from_location": trip.from_location, "to_location": trip.to_location},
    )
    return trip


@router.get("/tracking/fastag/trips", response_model=List[FastagTripResponse])
async def list_fastag_trips_endpoint(
    status: Optional[str] = Query(None, description="Filter by status: ACTIVE, COMPLETED, CANCELLED"),
    vehicle: Optional[str] = Query(None, description="Filter by vehicle registration number"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Lists saved FASTag trips for the active issuing office."""
    return await service.list_fastag_trips(
        db,
        status_filter=status,
        vehicle=vehicle,
        skip=skip,
        limit=limit,
        office_id=resolve_office_scope(current_office, current_user),
    )


@router.get("/tracking/fastag/trips/{trip_id}", response_model=FastagTripResponse)
async def get_fastag_trip_endpoint(
    trip_id: int,
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Gets details of a specific saved FASTag trip."""
    trip = await service.get_fastag_trip_details(db, trip_id)
    if not trip:
        raise AppException("FASTag trip record not found.", status_code=status.HTTP_404_NOT_FOUND)
    ensure_record_office_access(trip.issuing_office_id, current_office, current_user)
    return trip


@router.patch("/tracking/fastag/trips/{trip_id}", response_model=FastagTripResponse)
async def update_fastag_trip_endpoint(
    trip_id: int,
    data: FastagTripUpdate,
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Updates a FASTag trip (e.g. mark status as COMPLETED, change notes, etc.)."""
    existing = await service.get_fastag_trip_details(db, trip_id)
    if not existing:
        raise AppException("FASTag trip record not found.", status_code=status.HTTP_404_NOT_FOUND)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    trip = await service.update_fastag_trip(db, trip_id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="FASTAG_TRIP_UPDATED",
        module="transport",
        entity_type="FastagTrip",
        entity_id=str(trip_id),
        entity_identifier=getattr(trip, "vehicle_number", str(trip_id)),
        details=f"Updated FASTag trip for vehicle {getattr(trip, 'vehicle_number', trip_id)}",
        details_json=data.model_dump(exclude_unset=True),
    )
    return trip


@router.delete("/tracking/fastag/trips/{trip_id}")
async def delete_fastag_trip_endpoint(
    trip_id: int,
    current_user: User = Depends(require_permission("transport", "tracking", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Deletes a saved FASTag trip record."""
    existing = await service.get_fastag_trip_details(db, trip_id)
    if not existing:
        raise AppException("FASTag trip record not found.", status_code=status.HTTP_404_NOT_FOUND)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_fastag_trip(db, trip_id)
    await log_activity(
        db=db,
        user=current_user,
        action="FASTAG_TRIP_DELETED",
        module="transport",
        entity_type="FastagTrip",
        entity_id=str(trip_id),
        details=f"Deleted FASTag trip record ID {trip_id}",
    )
    return {"message": "FASTag trip deleted successfully."}


@router.post("/tracking/fastag/auto-sync")
async def auto_sync_fastag_endpoint(
    current_user: User = Depends(require_permission("transport", "tracking", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    """
    Auto-syncs all vehicles that currently have an active FASTag trip or an in-transit LR.
    Equivalent to legacy action=auto_sync.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.auto_sync_all_in_transit_fastag(
        db,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        office_id=office_id,
    )


# ==============================================================================
# 15. WheelsEye GPS Tracking Endpoints
# ==============================================================================

@router.get("/tracking/gps/config", response_model=GPSConfigResponse)
async def get_gps_config_endpoint(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Returns GPS tracking configuration and Google Maps API key from project env."""
    return await service.get_gps_config(db, office_id=resolve_office_scope(current_office, current_user))


@router.get("/tracking/gps/vehicles", response_model=GPSFleetResponse)
async def get_gps_vehicles_endpoint(
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Fetches full vehicle list for the active office from WheelsEye and computes metrics."""
    return await service.get_gps_fleet(db, office_id=resolve_office_scope(current_office, current_user))


@router.get("/tracking/gps/track", response_model=GPSTrackResponse)
async def track_gps_vehicle_endpoint(
    vehicle: str = Query(..., description="Vehicle registration number to track"),
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Live GPS tracking for a single vehicle with active LR trip details."""
    return await service.track_gps_single_vehicle(db, vehicle, office_id=resolve_office_scope(current_office, current_user))


@router.get("/tracking/gps/history", response_model=GPSHistoryResponse)
async def get_gps_history_endpoint(
    vehicle: str = Query(..., description="Vehicle registration number"),
    date: str = Query("today", description="History period (today, yesterday, last_7_days)"),
    current_user: User = Depends(require_permission("transport", "tracking", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Retrieves movement vs stoppage timeline and coordinates trail for vehicle."""
    return await service.get_gps_history(db, vehicle, date, office_id=resolve_office_scope(current_office, current_user))


@router.get("/tracking/gps/geocode")
async def geocode_gps_endpoint(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    current_user: User = Depends(get_current_user),
):
    """Server-side reverse geocoding lookup."""
    addr = await service.reverse_geocode_point(lat, lng)
    if addr:
        return {"success": True, "address": addr, "latitude": lat, "longitude": lng}
    return {
        "success": False,
        "address": f"Near Lat: {round(lat, 4)}, Lng: {round(lng, 4)}",
        "latitude": lat,
        "longitude": lng,
    }


# ---------------------------------------------------------------------------
# Consignment 360° Traceability Endpoints
# ---------------------------------------------------------------------------
@router.get("/consignment-360/search", response_model=List[Consignment360SearchResult])
async def search_consignment_360_endpoint(
    q: str = Query("", description="LR, Job, or Challan search query"),
    limit: int = Query(8, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """Consignment 360 autocomplete and live suggestions across LR, Job, and Challan."""
    _ensure_lr_view_access(current_user, current_office.id if current_office else None)
    return await service.search_consignment_360_suggestions(
        db,
        query=q,
        limit=limit,
        office_id=resolve_office_scope(current_office, current_user),
    )


@router.get("/consignment-360", response_model=Optional[Consignment360Response])
async def get_consignment_360_endpoint(
    q: str = Query(..., description="LR number, Job number, or Challan number"),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    """360-degree complete traceability and lifecycle overview for a consignment."""
    _ensure_lr_view_access(current_user, current_office.id if current_office else None)
    data = await service.get_consignment_360(
        db,
        query=q,
        office_id=resolve_office_scope(current_office, current_user),
    )
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No consignment, job, or challan found matching '{q}'.",
        )
    return data

