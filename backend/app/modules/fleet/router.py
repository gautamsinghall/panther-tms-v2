import csv
import io
from datetime import date
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.cache import cached_tenant_call

from app.auth.dependencies import (
    get_current_user,
    get_current_office,
    require_permission,
    resolve_office_scope,
    resolve_write_office_id,
    ensure_record_office_access,
)
from app.tenant_db.session import get_tenant_db
from app.tenant_db.models import (
    User,
    Branch,
    LR,
    HireChallan,
    OwnTruckChallan,
    TripExpense,
    TripAdvance,
    VehicleDocument,
    VehicleHealthRecord,
    TyreRecord,
    RepairServiceRecord,
    FastagExpense,
    CompanyVehicle,
    MarketVehicle,
    DriverSettlement,
)
from app.core.errors import ForbiddenException
import app.modules.fleet.service as fleet_service
from app.modules.fleet.schemas import (
    TripExpenseCreate,
    TripExpenseUpdate,
    TripExpenseResponse,
    TripAdvanceCreate,
    TripAdvanceUpdate,
    TripAdvanceSettle,
    TripAdvanceResponse,
    TripVoidRequest,
    TripContextByLRResponse,
    TripContextByHCResponse,
    VehicleDocumentCreate,
    VehicleDocumentUpdate,
    VehicleDocumentResponse,
    VehicleHealthUpdate,
    VehicleHealthResponse,
    VehicleCurrentStatusResponse,
    TyreCreate,
    TyreUpdate,
    TyreResponse,
    RepairServiceCreate,
    RepairServiceUpdate,
    RepairServiceResponse,
    TruckPnLResponse,
    TripExpenseRegisterResponse,
    FastagExpenseCreate,
    FastagExpenseUpdate,
    FastagExpenseResponse,
    FastagEligibleHCResponse,
    DriverSettlementCreate,
    DriverSettlementPreviewResponse,
    DriverSettlementResponse,
    CompanyVehicleAccountingCreate,
    CompanyVehicleAccountingSummary,
    DriverLedgerReportResponse,
    TripProfitabilityResponse,
)

router = APIRouter(
    prefix="/fleet",
    tags=["Fleet Management"],
    dependencies=[Depends(require_permission("fleet", "general", "view"))],
)


# ==============================================================================
# Trip Context Lookup Endpoints (LR <-> HC <-> Advances <-> FASTag)
# ==============================================================================

@router.get(
    "/trip-context/by-lr/{lr_id}",
    response_model=TripContextByLRResponse,
    summary="Resolve Hire Challans and vehicle/driver info for a selected LR",
)
async def get_trip_context_by_lr(
    lr_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    lr_row = (await db.execute(select(LR.id, LR.issuing_office_id).where(LR.id == lr_id))).first()
    if lr_row:
        ensure_record_office_access(lr_row.issuing_office_id, current_office, current_user)
    return await fleet_service.get_trip_context_by_lr(session=db, lr_id=lr_id)


@router.get(
    "/trip-context/by-hc/{hc_id}",
    response_model=TripContextByHCResponse,
    summary="Resolve LRs, Vendor, Driver, Advances, FASTag Tolls, and Odometer for a Hire Challan",
)
async def get_trip_context_by_hc(
    hc_id: int,
    exclude_expense_id: Optional[int] = Query(None),
    lite: bool = Query(False),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    hc_row = (await db.execute(select(HireChallan.id, HireChallan.issuing_office_id).where(HireChallan.id == hc_id))).first()
    if hc_row:
        ensure_record_office_access(hc_row.issuing_office_id, current_office, current_user)
    return await fleet_service.get_trip_context_by_hc(
        session=db,
        hc_id=hc_id,
        exclude_expense_id=exclude_expense_id,
        lite=lite,
    )


@router.get(
    "/trip-context/by-otc/{otc_id}",
    response_model=TripContextByHCResponse,
    summary="Resolve LRs, Driver, ATD Advances, FASTag Tolls, and Odometer for an Own Truck Challan (OTC)",
)
async def get_trip_context_by_otc(
    otc_id: int,
    exclude_expense_id: Optional[int] = Query(None),
    lite: bool = Query(False),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    otc_row = (
        await db.execute(select(OwnTruckChallan.id, OwnTruckChallan.issuing_office_id).where(OwnTruckChallan.id == otc_id))
    ).first()
    if otc_row:
        ensure_record_office_access(otc_row.issuing_office_id, current_office, current_user)
    return await fleet_service.get_trip_context_by_otc(
        session=db,
        otc_id=otc_id,
        exclude_expense_id=exclude_expense_id,
        lite=lite,
    )


# ==============================================================================
# Trip Expense Endpoints
# ==============================================================================

@router.get(
    "/trip-expenses",
    response_model=List[TripExpenseResponse],
    summary="List on-road trip expense vouchers and settlement sheets with filters",
)
async def list_trip_expenses(
    lr_id: Optional[int] = Query(None),
    hire_challan_id: Optional[int] = Query(None),
    own_truck_challan_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    vehicle_number: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    paid_by: Optional[str] = Query(None),
    is_fastag: Optional[bool] = Query(None),
    is_pending: Optional[bool] = Query(None),
    is_settlement: Optional[bool] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    voucher_number: Optional[str] = Query(None),
    include_void: bool = Query(False),
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.list_trip_expenses(
        session=db,
        lr_id=lr_id,
        hire_challan_id=hire_challan_id,
        own_truck_challan_id=own_truck_challan_id,
        financial_year=financial_year,
        vehicle_number=vehicle_number,
        category=category,
        status=status,
        paid_by=paid_by,
        is_fastag=is_fastag,
        is_pending=is_pending,
        is_settlement=is_settlement,
        from_date=from_date,
        to_date=to_date,
        voucher_number=voucher_number,
        include_void=include_void,
        office_id=office_id,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/trip-expenses",
    response_model=TripExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record new trip expense voucher or HC trip settlement sheet",
)
async def create_trip_expense(
    data: TripExpenseCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    if hasattr(data, "issuing_office_id"):
        data.issuing_office_id = target_office_id
    return await fleet_service.create_trip_expense(
        session=db,
        data=data,
        office_id=target_office_id,
        user_id=current_user.id,
    )


@router.get(
    "/trip-expenses/{expense_id}",
    response_model=TripExpenseResponse,
    summary="Get single trip expense voucher",
)
async def get_trip_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    exp = await db.get(TripExpense, expense_id)
    if exp:
        ensure_record_office_access(exp.issuing_office_id, current_office, current_user)
    return await fleet_service.get_trip_expense(session=db, expense_id=expense_id)


@router.put(
    "/trip-expenses/{expense_id}",
    response_model=TripExpenseResponse,
    summary="Update or audit trip expense voucher",
)
async def update_trip_expense(
    expense_id: int,
    data: TripExpenseUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    exp = await db.get(TripExpense, expense_id)
    if exp:
        ensure_record_office_access(exp.issuing_office_id, current_office, current_user)
    return await fleet_service.update_trip_expense(session=db, expense_id=expense_id, data=data)


@router.post(
    "/trip-expenses/{expense_id}/void",
    response_model=TripExpenseResponse,
    summary="Void trip expense and reverse linked advance settlements and ledger entries",
)
async def void_trip_expense(
    expense_id: int,
    data: TripVoidRequest = TripVoidRequest(),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    exp = await db.get(TripExpense, expense_id)
    if exp:
        ensure_record_office_access(exp.issuing_office_id, current_office, current_user)
    return await fleet_service.void_trip_expense(session=db, expense_id=expense_id, reason=data.reason or "Voided by user")


@router.delete(
    "/trip-expenses/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete trip expense voucher",
)
async def delete_trip_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    exp = await db.get(TripExpense, expense_id)
    if exp:
        ensure_record_office_access(exp.issuing_office_id, current_office, current_user)
    await fleet_service.delete_trip_expense(session=db, expense_id=expense_id)


# ==============================================================================
# Trip Advance Endpoints
# ==============================================================================

@router.get(
    "/trip-advances",
    response_model=List[TripAdvanceResponse],
    summary="List driver trip advances",
)
async def list_trip_advances(
    vehicle_number: Optional[str] = Query(None),
    driver_id: Optional[int] = Query(None),
    hire_challan_id: Optional[int] = Query(None),
    own_truck_challan_id: Optional[int] = Query(None),
    lr_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None),
    payment_type: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    voucher_number: Optional[str] = Query(None),
    include_void: bool = Query(False),
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.list_trip_advances(
        session=db,
        vehicle_number=vehicle_number,
        driver_id=driver_id,
        hire_challan_id=hire_challan_id,
        own_truck_challan_id=own_truck_challan_id,
        lr_id=lr_id,
        financial_year=financial_year,
        status=status,
        transaction_type=transaction_type,
        payment_type=payment_type,
        from_date=from_date,
        to_date=to_date,
        voucher_number=voucher_number,
        include_void=include_void,
        office_id=office_id,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/trip-advances/{advance_id}",
    response_model=TripAdvanceResponse,
    summary="Get single trip advance voucher with Dr/Cr accounting lines",
)
async def get_trip_advance(
    advance_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    adv = await db.get(TripAdvance, advance_id)
    if adv:
        ensure_record_office_access(adv.issuing_office_id, current_office, current_user)
    return await fleet_service.get_trip_advance(session=db, advance_id=advance_id)


@router.post(
    "/trip-advances",
    response_model=TripAdvanceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Disburse new trip advance voucher (TADV) with balanced double-entry ledger lines",
)
async def create_trip_advance(
    data: TripAdvanceCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    if hasattr(data, "issuing_office_id"):
        data.issuing_office_id = target_office_id
    return await fleet_service.create_trip_advance(
        session=db,
        data=data,
        office_id=target_office_id,
        user_id=current_user.id,
    )


@router.put(
    "/trip-advances/{advance_id}",
    response_model=TripAdvanceResponse,
    summary="Update trip advance voucher and resync balanced double-entry ledger entries",
)
async def update_trip_advance(
    advance_id: int,
    data: TripAdvanceUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    adv = await db.get(TripAdvance, advance_id)
    if adv:
        ensure_record_office_access(adv.issuing_office_id, current_office, current_user)
    return await fleet_service.update_trip_advance(session=db, advance_id=advance_id, data=data)


@router.post(
    "/trip-advances/{advance_id}/void",
    response_model=TripAdvanceResponse,
    summary="Void an unsettled trip advance voucher and create reversing ledger entries",
)
async def void_trip_advance(
    advance_id: int,
    data: TripVoidRequest = TripVoidRequest(),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    adv = await db.get(TripAdvance, advance_id)
    if adv:
        ensure_record_office_access(adv.issuing_office_id, current_office, current_user)
    return await fleet_service.void_trip_advance(session=db, advance_id=advance_id, reason=data.reason or "Voided by user")


@router.post(
    "/trip-advances/{advance_id}/settle",
    response_model=TripAdvanceResponse,
    summary="Reconcile and settle trip advance against trip expenses",
)
async def settle_trip_advance(
    advance_id: int,
    data: TripAdvanceSettle,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    adv = await db.get(TripAdvance, advance_id)
    if adv:
        ensure_record_office_access(adv.issuing_office_id, current_office, current_user)
    return await fleet_service.settle_trip_advance(session=db, advance_id=advance_id, data=data)


# ==============================================================================
# Vehicle Documents & Compliance Endpoints
# ==============================================================================

@router.get(
    "/documents",
    response_model=List[VehicleDocumentResponse],
    summary="List vehicle compliance documents",
)
async def list_documents(
    vehicle_number: Optional[str] = Query(None),
    doc_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    docs = await fleet_service.list_documents(
        session=db,
        vehicle_number=vehicle_number,
        doc_type=doc_type,
        status=status,
        office_id=office_id,
    )
    today = date.today()
    results = []
    for d in docs:
        days = (d.valid_till - today).days
        resp = VehicleDocumentResponse.model_validate(d)
        resp.days_to_expire = days
        results.append(resp)
    return results


@router.post(
    "/documents",
    response_model=VehicleDocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload vehicle compliance document record",
)
async def create_document(
    data: VehicleDocumentCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    doc = await fleet_service.create_document(session=db, data=data, office_id=office_id)
    today = date.today()
    resp = VehicleDocumentResponse.model_validate(doc)
    resp.days_to_expire = (doc.valid_till - today).days
    return resp


@router.put(
    "/documents/{doc_id}",
    response_model=VehicleDocumentResponse,
    summary="Update vehicle document validity",
)
async def update_document(
    doc_id: int,
    data: VehicleDocumentUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(VehicleDocument, doc_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    doc = await fleet_service.update_document(session=db, doc_id=doc_id, data=data)
    today = date.today()
    resp = VehicleDocumentResponse.model_validate(doc)
    resp.days_to_expire = (doc.valid_till - today).days
    return resp


@router.delete(
    "/documents/{doc_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete vehicle document",
)
async def delete_document(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(VehicleDocument, doc_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await fleet_service.delete_document(session=db, doc_id=doc_id)


# ==============================================================================
# Vehicle Health & Current Status Endpoints
# ==============================================================================

@router.get(
    "/vehicle-health",
    response_model=List[VehicleHealthResponse],
    summary="List all vehicle telematics & health diagnostics",
)
async def list_vehicle_health(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    records = await fleet_service.list_all_vehicle_health(session=db, office_id=office_id)
    return [VehicleHealthResponse.model_validate(r) for r in records]


@router.get(
    "/vehicle-health/{vehicle_number}",
    response_model=VehicleHealthResponse,
    summary="Get vehicle telematics & diagnostics by vehicle number",
)
async def get_vehicle_health(
    vehicle_number: str,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None:
        v_clean = vehicle_number.strip().upper()
        cv = (await db.execute(select(CompanyVehicle).where(CompanyVehicle.vehicle_number == v_clean, CompanyVehicle.issuing_office_id == office_id))).scalar_one_or_none()
        mv = (await db.execute(select(MarketVehicle).where(MarketVehicle.vehicle_number == v_clean, MarketVehicle.issuing_office_id == office_id))).scalar_one_or_none()
        vh_other = (await db.execute(select(VehicleHealthRecord).where(VehicleHealthRecord.vehicle_number == v_clean, VehicleHealthRecord.issuing_office_id != office_id))).scalar_one_or_none()
        if not cv and not mv and vh_other:
            raise ForbiddenException("Vehicle belongs to another issuing office.")
    record = await fleet_service.get_vehicle_health(session=db, vehicle_number=vehicle_number, office_id=office_id)
    return VehicleHealthResponse.model_validate(record)


@router.put(
    "/vehicle-health/{vehicle_number}",
    response_model=VehicleHealthResponse,
    summary="Update vehicle diagnostic status, odometer, or operational state",
)
async def update_vehicle_health(
    vehicle_number: str,
    data: VehicleHealthUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    v_clean = vehicle_number.strip().upper()
    vh_other = (await db.execute(select(VehicleHealthRecord).where(VehicleHealthRecord.vehicle_number == v_clean, VehicleHealthRecord.issuing_office_id != office_id))).scalar_one_or_none()
    cv_own = (await db.execute(select(CompanyVehicle).where(CompanyVehicle.vehicle_number == v_clean, CompanyVehicle.issuing_office_id == office_id))).scalar_one_or_none()
    mv_own = (await db.execute(select(MarketVehicle).where(MarketVehicle.vehicle_number == v_clean, MarketVehicle.issuing_office_id == office_id))).scalar_one_or_none()
    if vh_other and not cv_own and not mv_own:
        raise ForbiddenException("Vehicle belongs to another issuing office.")
    record = await fleet_service.update_vehicle_health(session=db, vehicle_number=vehicle_number, data=data, office_id=office_id)
    return VehicleHealthResponse.model_validate(record)


@router.get(
    "/vehicle-status",
    response_model=List[VehicleCurrentStatusResponse],
    summary="Real-time operational status map of all fleet vehicles",
)
async def get_vehicle_status(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.get_all_vehicle_current_status(session=db, office_id=office_id)


# ==============================================================================
# Tyre Management Endpoints
# ==============================================================================

@router.get(
    "/tyres",
    response_model=List[TyreResponse],
    summary="List tyre inventory and axle fitments",
)
async def list_tyres(
    vehicle_number: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    records = await fleet_service.list_tyres(session=db, vehicle_number=vehicle_number, status=status, office_id=office_id)
    return [TyreResponse.model_validate(r) for r in records]


@router.post(
    "/tyres",
    response_model=TyreResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add new tyre to inventory or mount on vehicle",
)
async def create_tyre(
    data: TyreCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    record = await fleet_service.create_tyre(session=db, data=data, office_id=office_id)
    return TyreResponse.model_validate(record)


@router.put(
    "/tyres/{tyre_id}",
    response_model=TyreResponse,
    summary="Update tyre tread depth, position, or retread status",
)
async def update_tyre(
    tyre_id: int,
    data: TyreUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(TyreRecord, tyre_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    record = await fleet_service.update_tyre(session=db, tyre_id=tyre_id, data=data)
    return TyreResponse.model_validate(record)


@router.delete(
    "/tyres/{tyre_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete tyre record",
)
async def delete_tyre(
    tyre_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(TyreRecord, tyre_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await fleet_service.delete_tyre(session=db, tyre_id=tyre_id)


# ==============================================================================
# Workshop Repair & Service Endpoints
# ==============================================================================

@router.get(
    "/services",
    response_model=List[RepairServiceResponse],
    summary="List workshop repair and maintenance job cards",
)
async def list_services(
    vehicle_number: Optional[str] = Query(None),
    service_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    records = await fleet_service.list_services(
        session=db,
        vehicle_number=vehicle_number,
        service_type=service_type,
        status=status,
        office_id=office_id,
    )
    return [RepairServiceResponse.model_validate(r) for r in records]


@router.post(
    "/services",
    response_model=RepairServiceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create workshop repair job card",
)
async def create_service(
    data: RepairServiceCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    record = await fleet_service.create_service(session=db, data=data, office_id=office_id)
    return RepairServiceResponse.model_validate(record)


@router.put(
    "/services/{service_id}",
    response_model=RepairServiceResponse,
    summary="Update repair job card status or service costs",
)
async def update_service(
    service_id: int,
    data: RepairServiceUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(RepairServiceRecord, service_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    record = await fleet_service.update_service(session=db, service_id=service_id, data=data)
    return RepairServiceResponse.model_validate(record)


# ==============================================================================
# Derived Reporting Endpoints (Truck-Wise P&L, Trip Expense Register)
# ==============================================================================

@router.get(
    "/truck-pnl",
    response_model=TruckPnLResponse,
    summary="DERIVED REPORT: Truck-Wise Profit & Loss dynamically computed over revenues, fuel, tolls, maintenance, and ownership costs",
)
async def get_truck_pnl(
    vehicle_number: Optional[str] = Query(None),
    vehicle_source: Optional[str] = Query(None),
    driver_id: Optional[int] = Query(None),
    customer_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"fl:tpnl:{office_id if office_id is not None else 'all'}:{vehicle_number or ''}:{vehicle_source or ''}:{driver_id}:{customer_id}:{financial_year or ''}:{from_date}:{to_date}",
        30,
        lambda: fleet_service.get_truck_pnl(
            session=db,
            vehicle_number=vehicle_number,
            vehicle_source=vehicle_source,
            driver_id=driver_id,
            customer_id=customer_id,
            financial_year=financial_year,
            from_date=from_date,
            to_date=to_date,
            office_id=office_id,
        ),
    )


def _csv_response(filename: str, headers: List[str], rows: List[List[Any]]) -> StreamingResponse:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    writer.writerows(rows)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/reports/truck-pnl/export", summary="Export Truck-Wise P&L to CSV")
async def export_truck_pnl_csv(
    vehicle_number: Optional[str] = Query(None),
    vehicle_source: Optional[str] = Query(None),
    driver_id: Optional[int] = Query(None),
    customer_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    rep = await fleet_service.get_truck_pnl(
        session=db, vehicle_number=vehicle_number, vehicle_source=vehicle_source,
        driver_id=driver_id, customer_id=customer_id, financial_year=financial_year,
        from_date=from_date, to_date=to_date, office_id=office_id,
    )
    rows = [
        [
            v.vehicle_number, v.vehicle_type, v.model, v.total_trips,
            v.total_revenue, v.fuel_cost, v.toll_cost, v.driver_cost,
            v.loading_unloading_cost, v.maintenance_cost, v.other_cost,
            v.insurance_cost, v.depreciation_cost, v.loan_interest_cost,
            v.hire_cost, v.total_operating_cost, v.net_profit, v.profit_margin_pct,
            v.market_hire_benchmark_total, v.benchmark_comparison_diff,
        ]
        for v in rep.vehicles
    ]
    return _csv_response(
        f"truck_pnl_{date.today().isoformat()}.csv",
        [
            "Truck No", "Ownership", "Model", "Trips", "Freight Revenue",
            "Diesel", "Toll/FASTag", "Driver Exp", "Loading/Unloading",
            "Repairs & Maint", "Parking/Other", "Insurance", "Depreciation",
            "Loan Interest", "Market Hire", "Total Operating Cost", "Net Profit",
            "Margin %", "Market Hire Benchmark", "Own vs Market Variance",
        ],
        rows,
    )


# ==============================================================================
# Driver Settlement Voucher Endpoints (Own Vehicle Workflow)
# ==============================================================================

@router.get("/driver-settlements/preview", response_model=DriverSettlementPreviewResponse)
async def preview_driver_settlement(
    driver_id: int = Query(...),
    own_truck_challan_id: Optional[int] = Query(None),
    lr_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.preview_driver_settlement(
        session=db, driver_id=driver_id, own_truck_challan_id=own_truck_challan_id, lr_id=lr_id, office_id=office_id
    )


@router.get("/driver-settlements", response_model=List[DriverSettlementResponse])
async def list_driver_settlements(
    driver_id: Optional[int] = Query(None),
    own_truck_challan_id: Optional[int] = Query(None),
    vehicle_number: Optional[str] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    include_void: bool = Query(False),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.list_driver_settlements(
        session=db, driver_id=driver_id, own_truck_challan_id=own_truck_challan_id,
        vehicle_number=vehicle_number, financial_year=financial_year,
        from_date=from_date, to_date=to_date, include_void=include_void, office_id=office_id,
    )


@router.post("/driver-settlements", response_model=DriverSettlementResponse, status_code=status.HTTP_201_CREATED)
async def create_driver_settlement(
    data: DriverSettlementCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    data.issuing_office_id = target_office_id
    return await fleet_service.create_driver_settlement(session=db, data=data, office_id=target_office_id, user_id=current_user.id)


@router.get("/driver-settlements/{settlement_id}", response_model=DriverSettlementResponse)
async def get_driver_settlement(
    settlement_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    ds = await db.get(DriverSettlement, settlement_id)
    if ds:
        ensure_record_office_access(ds.issuing_office_id, current_office, current_user)
    return await fleet_service.get_driver_settlement(session=db, settlement_id=settlement_id)


@router.post("/driver-settlements/{settlement_id}/void", response_model=DriverSettlementResponse)
async def void_driver_settlement(
    settlement_id: int,
    data: TripVoidRequest = TripVoidRequest(),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    ds = await db.get(DriverSettlement, settlement_id)
    if ds:
        ensure_record_office_access(ds.issuing_office_id, current_office, current_user)
    return await fleet_service.void_driver_settlement(session=db, settlement_id=settlement_id, reason=data.reason or "Voided by user")


# ==============================================================================
# Company Vehicle Asset, Loan, Depreciation, Insurance & Repair Accounting
# ==============================================================================

@router.get("/company-vehicles/{vehicle_id}/accounting", response_model=CompanyVehicleAccountingSummary)
async def get_company_vehicle_accounting(
    vehicle_id: int,
    financial_year: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    veh = await db.get(CompanyVehicle, vehicle_id)
    if veh:
        ensure_record_office_access(veh.issuing_office_id, current_office, current_user)
    return await fleet_service.get_company_vehicle_accounting_summary(
        session=db, vehicle_id=vehicle_id, office_id=resolve_office_scope(current_office, current_user), financial_year=financial_year
    )


@router.post("/company-vehicles/{vehicle_id}/accounting", status_code=status.HTTP_201_CREATED)
async def post_company_vehicle_accounting(
    vehicle_id: int,
    data: CompanyVehicleAccountingCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    veh = await db.get(CompanyVehicle, vehicle_id)
    if veh:
        ensure_record_office_access(veh.issuing_office_id, current_office, current_user)
    target_office_id = resolve_write_office_id(current_office, veh.issuing_office_id if veh else None, current_user)
    return await fleet_service.post_company_vehicle_accounting_entry(
        session=db, vehicle_id=vehicle_id, data=data, office_id=target_office_id, user_id=current_user.id
    )


# ==============================================================================
# Driver-Wise Ledger Report & Trip/LR Profitability Comparison Reports + Exports
# ==============================================================================

@router.get("/reports/driver-ledger", response_model=DriverLedgerReportResponse)
async def get_driver_ledger_report(
    driver_id: Optional[int] = Query(None),
    vehicle_number: Optional[str] = Query(None),
    lr_id: Optional[int] = Query(None),
    own_truck_challan_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"fl:drvl:{office_id if office_id is not None else 'all'}:{driver_id}:{vehicle_number or ''}:{lr_id}:{own_truck_challan_id}:{financial_year or ''}:{from_date}:{to_date}",
        30,
        lambda: fleet_service.get_driver_ledger_report(
            session=db, driver_id=driver_id, vehicle_number=vehicle_number, lr_id=lr_id,
            own_truck_challan_id=own_truck_challan_id, financial_year=financial_year,
            from_date=from_date, to_date=to_date, office_id=office_id,
        ),
    )


@router.get("/reports/driver-ledger/export", summary="Export Driver-Wise Ledger Report to CSV")
async def export_driver_ledger_csv(
    driver_id: Optional[int] = Query(None),
    vehicle_number: Optional[str] = Query(None),
    lr_id: Optional[int] = Query(None),
    own_truck_challan_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    rep = await fleet_service.get_driver_ledger_report(
        session=db, driver_id=driver_id, vehicle_number=vehicle_number, lr_id=lr_id,
        own_truck_challan_id=own_truck_challan_id, financial_year=financial_year,
        from_date=from_date, to_date=to_date, office_id=office_id,
    )
    rows = [
        [
            i.driver_name, i.phone or "", i.license_number or "",
            f"{i.opening_balance} {i.opening_balance_type}", i.advances_paid,
            i.expenses_adjusted, i.additional_payments, i.refunds_received,
            i.settlement_count, f"{i.closing_balance} {i.closing_balance_type}", i.status,
        ]
        for i in rep.items
    ]
    return _csv_response(
        f"driver_ledger_report_{date.today().isoformat()}.csv",
        [
            "Driver", "Phone", "License", "Opening Balance", "Advances Paid (ATD)",
            "Expenses Adjusted", "Additional Payments", "Refunds Received",
            "Settlements", "Closing Balance", "Status",
        ],
        rows,
    )


@router.get("/reports/trip-profitability", response_model=TripProfitabilityResponse)
async def get_trip_profitability_report(
    vehicle_number: Optional[str] = Query(None),
    vehicle_source: Optional[str] = Query(None),
    driver_id: Optional[int] = Query(None),
    lr_number: Optional[str] = Query(None),
    challan_number: Optional[str] = Query(None),
    vendor_id: Optional[int] = Query(None),
    customer_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"fl:tprof:{office_id if office_id is not None else 'all'}:{vehicle_number or ''}:{vehicle_source or ''}:{driver_id}:{lr_number or ''}:{challan_number or ''}:{vendor_id}:{customer_id}:{financial_year or ''}:{from_date}:{to_date}",
        30,
        lambda: fleet_service.get_trip_profitability_report(
            session=db, vehicle_number=vehicle_number, vehicle_source=vehicle_source,
            driver_id=driver_id, lr_number=lr_number, challan_number=challan_number,
            vendor_id=vendor_id, customer_id=customer_id, financial_year=financial_year,
            from_date=from_date, to_date=to_date, office_id=office_id,
        ),
    )


@router.get("/reports/trip-profitability/export", summary="Export Trip/LR Profitability Comparison Report to CSV")
async def export_trip_profitability_csv(
    vehicle_number: Optional[str] = Query(None),
    vehicle_source: Optional[str] = Query(None),
    driver_id: Optional[int] = Query(None),
    lr_number: Optional[str] = Query(None),
    challan_number: Optional[str] = Query(None),
    vendor_id: Optional[int] = Query(None),
    customer_id: Optional[int] = Query(None),
    financial_year: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    rep = await fleet_service.get_trip_profitability_report(
        session=db, vehicle_number=vehicle_number, vehicle_source=vehicle_source,
        driver_id=driver_id, lr_number=lr_number, challan_number=challan_number,
        vendor_id=vendor_id, customer_id=customer_id, financial_year=financial_year,
        from_date=from_date, to_date=to_date, office_id=office_id,
    )
    rows = [
        [
            i.lr_number, str(i.lr_date), i.financial_year or "", i.vehicle_source,
            i.vehicle_number or "", i.challan_number or "", i.driver_name or "",
            i.vendor_name or "", i.customer_name or "",
            i.origin_city or "", i.destination_city or "",
            i.customer_freight_revenue, i.diesel_cost, i.toll_cost,
            i.driver_bata_cost, i.loading_unloading_cost, i.repairs_cost,
            i.parking_other_cost, i.market_hire_cost, i.actual_trip_cost,
            i.actual_trip_profit, i.saved_market_hire_rate, i.benchmark_profit,
            i.own_vs_market_difference, "YES" if i.is_billed else "NO",
            "CLOSED" if i.is_closed else "OPEN",
        ]
        for i in rep.items
    ]
    return _csv_response(
        f"trip_profitability_comparison_{date.today().isoformat()}.csv",
        [
            "LR/GR No", "Date", "FY", "Ownership", "Truck No", "OTC / HC No",
            "Driver", "Vendor", "Customer", "Origin", "Destination",
            "Freight Revenue", "Diesel", "Toll", "Driver Batta", "Loading/Unloading",
            "Repairs", "Parking/Other", "Market Hire", "Actual Trip Cost",
            "Actual Trip Profit", "Saved Market Hire Benchmark", "Benchmark Profit",
            "Own vs Market Variance", "Billed", "Closure",
        ],
        rows,
    )


@router.get(
    "/expense-register",
    response_model=TripExpenseRegisterResponse,
    summary="DERIVED REPORT: Trip Expense Register with category subtotals and filterable line items",
)
async def get_trip_expense_register(
    vehicle_number: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    paid_by: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"fl:expreg:{office_id if office_id is not None else 'all'}:{vehicle_number or ''}:{category or ''}:{status or ''}:{paid_by or ''}:{from_date}:{to_date}",
        30,
        lambda: fleet_service.get_trip_expense_register(
            session=db,
            vehicle_number=vehicle_number,
            category=category,
            status=status,
            paid_by=paid_by,
            from_date=from_date,
            to_date=to_date,
            office_id=office_id,
        ),
    )


# ==============================================================================
# FASTag Expense Endpoints
# ==============================================================================

@router.get(
    "/fastag-expenses/eligible-hcs",
    response_model=List[FastagEligibleHCResponse],
    summary="List eligible Company Vehicle Hire Challans without an active FASTag Expense",
)
async def list_eligible_fastag_hcs(
    exclude_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.list_eligible_hcs_for_fastag(
        session=db,
        office_id=target_office_id,
        include_unassigned=False,
        exclude_id=exclude_id,
    )


@router.get(
    "/fastag-expenses/hc-context/{hc_id}",
    response_model=FastagEligibleHCResponse,
    summary="Resolve auto-fill details and DR/CR ledger suggestions for a selected Hire Challan",
)
async def get_fastag_hc_context(
    hc_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    hc = await db.get(HireChallan, hc_id)
    if hc:
        ensure_record_office_access(hc.issuing_office_id, current_office, current_user)
    return await fleet_service.get_fastag_hc_context(session=db, hc_id=hc_id)


@router.get(
    "/fastag-expenses",
    response_model=List[FastagExpenseResponse],
    summary="List FASTag Expense vouchers with date and voucher filters",
)
async def list_fastag_expenses(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    voucher_number: Optional[str] = Query(None),
    vehicle_number: Optional[str] = Query(None),
    hire_challan_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    include_void: bool = Query(False),
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await fleet_service.list_fastag_expenses(
        session=db,
        from_date=from_date,
        to_date=to_date,
        voucher_number=voucher_number,
        vehicle_number=vehicle_number,
        hire_challan_id=hire_challan_id,
        status=status,
        include_void=include_void,
        office_id=office_id,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/fastag-expenses",
    response_model=FastagExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create FASTag Expense voucher with balanced Dr/Cr ledger postings",
)
async def create_fastag_expense(
    data: FastagExpenseCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    if hasattr(data, "issuing_office_id"):
        data.issuing_office_id = target_office_id
    return await fleet_service.create_fastag_expense(
        session=db,
        data=data,
        office_id=target_office_id,
        user_id=current_user.id,
    )


@router.get(
    "/fastag-expenses/{fastag_expense_id}",
    response_model=FastagExpenseResponse,
    summary="Get single FASTag Expense voucher",
)
async def get_fastag_expense(
    fastag_expense_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    fe = await db.get(FastagExpense, fastag_expense_id)
    if fe:
        ensure_record_office_access(fe.issuing_office_id, current_office, current_user)
    return await fleet_service.get_fastag_expense(session=db, fastag_expense_id=fastag_expense_id)


@router.put(
    "/fastag-expenses/{fastag_expense_id}",
    response_model=FastagExpenseResponse,
    summary="Update FASTag Expense voucher and resync ledger postings",
)
async def update_fastag_expense(
    fastag_expense_id: int,
    data: FastagExpenseUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    fe = await db.get(FastagExpense, fastag_expense_id)
    if fe:
        ensure_record_office_access(fe.issuing_office_id, current_office, current_user)
    return await fleet_service.update_fastag_expense(
        session=db,
        fastag_expense_id=fastag_expense_id,
        data=data,
    )


@router.post(
    "/fastag-expenses/{fastag_expense_id}/void",
    response_model=FastagExpenseResponse,
    summary="Void FASTag Expense voucher and post reversing ledger entries",
)
async def void_fastag_expense(
    fastag_expense_id: int,
    data: TripVoidRequest = TripVoidRequest(),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    fe = await db.get(FastagExpense, fastag_expense_id)
    if fe:
        ensure_record_office_access(fe.issuing_office_id, current_office, current_user)
    return await fleet_service.void_fastag_expense(
        session=db,
        fastag_expense_id=fastag_expense_id,
        reason=data.reason or "Voided by user",
    )


@router.delete(
    "/fastag-expenses/{fastag_expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete FASTag Expense voucher",
)
async def delete_fastag_expense(
    fastag_expense_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: bool = Depends(require_permission("fleet", "*", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    fe = await db.get(FastagExpense, fastag_expense_id)
    if fe:
        ensure_record_office_access(fe.issuing_office_id, current_office, current_user)
    await fleet_service.delete_fastag_expense(session=db, fastag_expense_id=fastag_expense_id)
