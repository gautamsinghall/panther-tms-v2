from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db
from app.auth.dependencies import require_permission, get_current_office, resolve_office_scope
from app.tenant_db.models import User, Branch
from app.modules.transport_reports import service
from app.modules.transport_reports.schemas import (
    LRRegisterRow, LRClientWiseRow, HireChallanRegisterRow,
    PendingHCRow, OTCRegisterRow, PendingOTCRow, UnbilledLRRow, ArrivalRegisterRow,
    UnusedSeriesRow, InvoiceRegisterRow
)

router = APIRouter(prefix="/transport-reports", tags=["Transport Reports"])

@router.get("/lr-register", response_model=List[LRRegisterRow], summary="LR Booking Register")
async def get_lr_booking_register(
    from_date: Optional[date] = Query(None, description="Start date for LR filter"),
    to_date: Optional[date] = Query(None, description="End date for LR filter"),
    customer_id: Optional[int] = Query(None, description="Filter by customer / billing client ID"),
    current_user: User = Depends(require_permission("transport_reports", "lr_register", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_lr_booking_register(
        db,
        office_id=office_id,
        include_unassigned=False,
        from_date=from_date,
        to_date=to_date,
        customer_id=customer_id,
    )

@router.get("/lr-client-wise", response_model=List[LRClientWiseRow], summary="LR Client-Wise Summary")
async def get_lr_client_wise(
    from_date: Optional[date] = Query(None, description="Start date for LR filter"),
    to_date: Optional[date] = Query(None, description="End date for LR filter"),
    customer_id: Optional[int] = Query(None, description="Filter by customer / billing client ID"),
    current_user: User = Depends(require_permission("transport_reports", "lr_client_wise", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_lr_client_wise(
        db,
        office_id=office_id,
        include_unassigned=False,
        from_date=from_date,
        to_date=to_date,
        customer_id=customer_id,
    )

@router.get("/hc-register", response_model=List[HireChallanRegisterRow], summary="Hire Challan Register")
async def get_hc_register(
    from_date: Optional[date] = Query(None, description="Start date for Hire Challan filter"),
    to_date: Optional[date] = Query(None, description="End date for Hire Challan filter"),
    owner_id: Optional[int] = Query(None, description="Filter by vehicle owner / vendor ID"),
    current_user: User = Depends(require_permission("transport_reports", "hc_register", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_hire_challan_register(
        db,
        office_id=office_id,
        include_unassigned=False,
        from_date=from_date,
        to_date=to_date,
        owner_id=owner_id,
    )

@router.get("/pending-hc", response_model=List[PendingHCRow], summary="Pending Hire Challans")
async def get_pending_hc(
    current_user: User = Depends(require_permission("transport_reports", "pending_hc", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_pending_hire_challans(db, office_id=office_id, include_unassigned=False)


@router.get("/otc-register", response_model=List[OTCRegisterRow], summary="Own Truck Challan (OTC) Register")
async def get_otc_register(
    from_date: Optional[date] = Query(None, description="Start date for OTC filter"),
    to_date: Optional[date] = Query(None, description="End date for OTC filter"),
    vehicle_number: Optional[str] = Query(None, description="Filter by company vehicle number"),
    status: Optional[str] = Query(None, description="Filter by OTC status"),
    current_user: User = Depends(require_permission("transport_reports", "otc_register", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_otc_register(
        db,
        office_id=office_id,
        from_date=from_date,
        to_date=to_date,
        vehicle_number=vehicle_number,
        status_filter=status,
    )


@router.get("/pending-otc", response_model=List[PendingOTCRow], summary="Pending Own Truck Challans (OTC)")
async def get_pending_otc(
    current_user: User = Depends(require_permission("transport_reports", "pending_otc", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_pending_otcs(db, office_id=office_id)

@router.get("/unbilled", response_model=List[UnbilledLRRow], summary="Unbilled LRs Report")
async def get_unbilled(
    lifecycle_status: Optional[str] = Query(None, description="ALL, DELIVERED_ONLY, or IN_TRANSIT"),
    current_user: User = Depends(require_permission("transport_reports", "unbilled", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await service.get_unbilled_lrs(
        db,
        office_id=target_office_id,
        include_unassigned=False,
        lifecycle_status=lifecycle_status,
    )

@router.get("/arrival-register", response_model=List[ArrivalRegisterRow], summary="Arrival Report Register")
async def get_arrival_register(
    current_user: User = Depends(require_permission("transport_reports", "arrival_register", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_arrival_report_register(db, office_id=office_id, include_unassigned=False)

@router.get("/unused-series", response_model=List[UnusedSeriesRow], summary="Unused GR/LR Series")
async def get_unused_series(
    current_user: User = Depends(require_permission("transport_reports", "unused_series", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_unused_series(db, office_id=office_id)

@router.get("/invoice-register", response_model=List[InvoiceRegisterRow], summary="Invoice Register")
async def get_invoice_register(
    current_user: User = Depends(require_permission("transport_reports", "invoice_register", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_invoice_register(db, office_id=office_id, include_unassigned=False)
