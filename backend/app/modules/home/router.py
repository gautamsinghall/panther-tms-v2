from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user, get_current_office, resolve_office_scope
from app.core.cache import cache_get, cache_set, get_tenant_cache_version
from app.tenant_db.session import get_tenant_db
from app.tenant_db.models import User, Branch
import app.modules.home.service as home_service
from app.modules.home.schemas import (
    BusinessOverviewData,
    FinancialAnalysisData,
    FleetOperationsData,
    OwnFleetData,
    NotificationItemSchema,
)

router = APIRouter(prefix="/home", tags=["Home Module Dashboards"])


def _home_scope(db: AsyncSession) -> str:
    return getattr(getattr(db.get_bind(), "url", None), "database", None) or "default"


async def _cached_home_call(db: AsyncSession, name: str, office_id: Optional[int], ttl: int, fn):
    scope = _home_scope(db)
    if scope == ":memory:":
        return await fn()
    ver = await get_tenant_cache_version(scope)
    key = f"panther:{scope}:v{ver}:home:{name}:{office_id if office_id is not None else 'all'}"
    cached = await cache_get(key)
    if cached is not None:
        return cached
    res = await fn()
    payload = [item.model_dump() for item in res] if isinstance(res, list) else res.model_dump()
    await cache_set(key, payload, ttl_seconds=ttl)
    return res


@router.get(
    "/business-overview",
    response_model=BusinessOverviewData,
    summary="Get real-data Business Overview dashboard metrics & revenue trends",
)
async def get_business_overview(
    fy: Optional[str] = Query(None, description="Optional Financial Year filter, e.g. 2026-2027"),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    fy_key = fy or "all"
    return await _cached_home_call(
        db,
        f"business_overview:{fy_key}",
        target_office_id,
        30,
        lambda: home_service.get_business_overview(
            session=db,
            office_id=target_office_id,
            include_unassigned=False,
            fy=fy,
        ),
    )


@router.get(
    "/financial-analysis",
    response_model=FinancialAnalysisData,
    summary="Get real-data Financial Analysis dashboard: operating margins, cost breakdown, receivables/payables",
)
async def get_financial_analysis(
    fy: Optional[str] = Query(None, description="Optional Financial Year filter, e.g. 2026-2027"),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    fy_key = fy or "all"
    return await _cached_home_call(
        db,
        f"financial_analysis:{fy_key}",
        target_office_id,
        30,
        lambda: home_service.get_financial_analysis(
            session=db,
            office_id=target_office_id,
            include_unassigned=False,
            fy=fy,
        ),
    )


@router.get(
    "/fleet-operations",
    response_model=FleetOperationsData,
    summary="Get real-data Fleet & Operations snapshot: active transit, compliance alerts, pending PODs",
)
async def get_fleet_operations(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await _cached_home_call(
        db,
        "fleet_operations",
        target_office_id,
        30,
        lambda: home_service.get_fleet_operations(
            session=db,
            office_id=target_office_id,
            include_unassigned=False,
        ),
    )


@router.get(
    "/own-fleet",
    response_model=OwnFleetData,
    summary="Get real-data Own Fleet snapshot: company vehicle health matrix, telemetry odometer, tyres",
)
async def get_own_fleet(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await _cached_home_call(
        db,
        "own_fleet",
        target_office_id,
        30,
        lambda: home_service.get_own_fleet(
            session=db,
            office_id=target_office_id,
            include_unassigned=False,
        ),
    )


@router.get(
    "/notifications",
    response_model=List[NotificationItemSchema],
    summary="Get real operational notifications synced strictly from live tenant DB data",
)
async def get_real_notifications(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await _cached_home_call(
        db,
        "notifications",
        target_office_id,
        30,
        lambda: home_service.get_real_notifications(
            session=db,
            office_id=target_office_id,
            include_unassigned=False,
        ),
    )


