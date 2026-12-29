"""
Read-only internal API router for Panther WhatsApp AI.
Prefix: /api/v1/internal/wa (GET-only, no writes, no deletes).
"""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
import jwt
from pydantic import BaseModel
from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import raiseload, selectinload

from app.auth.dependencies import get_current_office, get_current_user, get_effective_role, is_admin_user, resolve_office_scope
from app.auth.navigation import build_user_navigation
from app.control.models import Tenant
from app.core.database import get_control_db
from app.core.errors import ForbiddenException
from app.core.security import create_access_token
from app.modules.internal_wa.dependencies import (
    get_wa_acting_office,
    get_wa_acting_user,
    get_wa_service_secret,
    is_allowed_wa_callback,
    normalize_phone_last10,
    require_wa_internal_enabled,
    require_wa_permission,
    resolve_wa_office_ids,
    verify_wa_service_jwt_only,
    verify_wa_service_token,
)
from app.tenant_db.models import Branch, Driver, LR, LoadingSlip, PODRecord, Role, User, UserOfficeAssignment
from app.tenant_db.session import get_current_tenant, get_tenant_db

router = APIRouter(prefix="/internal/wa", tags=["Internal WhatsApp AI"])


@router.get("/context/tenants")
async def list_tenants_for_wa_admin(
    _token: dict = Depends(verify_wa_service_jwt_only),
    control_db: AsyncSession = Depends(get_control_db),
) -> Dict[str, Any]:
    """Read-only tenant directory for the separate WhatsApp AI Admin Portal."""
    rows = (
        await control_db.execute(
            select(Tenant).where(Tenant.status != "DELETED").order_by(Tenant.id.asc())
        )
    ).scalars().all()
    return {
        "tenants": [
            {
                "tenant_id": t.tenant_id,
                "company_code": t.company_code,
                "company_name": t.company_name,
                "status": t.status,
            }
            for t in rows
        ]
    }


def _serialize_offices(user: User, all_branches: List[Branch]) -> List[Dict[str, Any]]:
    if is_admin_user(user):
        return [
            {
                "id": b.id,
                "code": b.code,
                "name": b.name,
                "city": b.city,
                "is_head_office": bool(b.is_head_office),
                "is_default": bool(b.is_head_office),
            }
            for b in all_branches
            if b.is_active
        ]
    out: List[Dict[str, Any]] = []
    for oa in user.office_assignments or []:
        if oa.office and oa.office.is_active:
            out.append(
                {
                    "id": oa.office.id,
                    "code": oa.office.code,
                    "name": oa.office.name,
                    "city": oa.office.city,
                    "is_head_office": bool(oa.office.is_head_office),
                    "is_default": bool(oa.is_default),
                }
            )
    return out


@router.get("/context/users")
async def list_tenant_users_for_linking(
    _token: dict = Depends(verify_wa_service_token),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
) -> Dict[str, Any]:
    """List active tenant users and their branch scopes for Admin Portal linking."""
    branches_res = await db.execute(
        select(Branch).options(raiseload("*")).where(Branch.is_active == True).order_by(Branch.id.asc())
    )
    all_branches = list(branches_res.scalars().all())

    users_res = await db.execute(
        select(User)
        .options(
            raiseload("*"),
            selectinload(User.custom_role).options(raiseload("*")),
            selectinload(User.office_assignments).options(
                raiseload("*"),
                selectinload(UserOfficeAssignment.office).options(raiseload("*")),
            ),
        )
        .where(User.is_active == True)
        .order_by(User.id.asc())
    )
    users = list(users_res.scalars().all())

    return {
        "tenant_id": tenant.tenant_id,
        "company_code": tenant.company_code,
        "company_name": tenant.company_name,
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "custom_role_name": u.custom_role.name if u.custom_role else None,
                "is_admin": is_admin_user(u),
                "is_active": bool(u.is_active),
                "assigned_offices": _serialize_offices(u, all_branches),
            }
            for u in users
        ],
    }


def _serialize_user_permissions(
    user: User,
    tenant: Tenant,
    active_office_id: Optional[int],
) -> Dict[str, Any]:
    admin = is_admin_user(user)
    eff_role = get_effective_role(user, active_office_id)
    role_name = eff_role.name if eff_role else ("Company Admin" if admin else None)
    raw_perms: List[Dict[str, Any]] = []
    if not admin and eff_role and getattr(eff_role, "permissions", None):
        for p in eff_role.permissions:
            raw_perms.append(
                {
                    "module": str(getattr(p, "module", "") or "").lower(),
                    "feature": str(getattr(p, "feature", "") or "").lower(),
                    "permission": str(getattr(p, "permission", "") or "").lower(),
                    "is_allowed": bool(getattr(p, "is_allowed", False)),
                }
            )
    allowed_modules: List[str] = []
    allowed_features: List[str] = []
    try:
        nav = build_user_navigation(current_user=user, tenant=tenant, active_office_id=active_office_id)
        for mod in nav:
            mod_id = str(mod.get("id") or "")
            if mod.get("is_locked"):
                continue
            allowed_modules.append(mod_id)
            for item in mod.get("items") or []:
                if not item.get("is_locked") and item.get("feature"):
                    allowed_features.append(f"{mod_id}.{item['feature']}")
    except Exception:
        pass
    return {
        "custom_role_name": role_name,
        "permissions": raw_perms,
        "allowed_modules": allowed_modules,
        "allowed_features": allowed_features,
    }


@router.get("/context/user/{user_id}")
async def get_user_context(
    user_id: int,
    user: User = Depends(get_wa_acting_user),
    tenant: Tenant = Depends(get_current_tenant),
    current_office: Optional[Branch] = Depends(get_wa_acting_office),
    db: AsyncSession = Depends(get_tenant_db),
) -> Dict[str, Any]:
    """Validate acting user, return branch/role/permission context and a short-lived scoped TMS JWT."""
    if user.id != user_id:
        raise ForbiddenException("Requested user_id does not match X-TMS-User-ID.")

    branches_res = await db.execute(
        select(Branch).options(raiseload("*")).where(Branch.is_active == True).order_by(Branch.id.asc())
    )
    all_branches = list(branches_res.scalars().all())
    offices = _serialize_offices(user, all_branches)
    all_branches_access = is_admin_user(user) or (bool(all_branches) and len(offices) >= len(all_branches))
    perm_info = _serialize_user_permissions(user, tenant, current_office.id if current_office else None)

    short_jwt = create_access_token(
        subject=str(user.id),
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        role=user.role,
        expires_delta=timedelta(minutes=5),
    )

    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "custom_role_name": perm_info["custom_role_name"],
            "is_admin": is_admin_user(user),
            "is_active": bool(user.is_active),
            "all_branches_access": all_branches_access,
            "allowed_office_ids": [o["id"] for o in offices],
            "assigned_offices": offices,
            "permissions": perm_info["permissions"],
            "allowed_modules": perm_info["allowed_modules"],
            "allowed_features": perm_info["allowed_features"],
        },
        "active_office": (
            {
                "id": current_office.id,
                "code": current_office.code,
                "name": current_office.name,
                "city": current_office.city,
            }
            if current_office
            else None
        ),
        "tenant": {
            "tenant_id": tenant.tenant_id,
            "company_code": tenant.company_code,
            "company_name": tenant.company_name,
            "branches": [
                {"id": b.id, "code": b.code, "name": b.name, "city": b.city}
                for b in all_branches
                if b.is_active
            ],
        },
        "tms_access_token": short_jwt,
    }


class LinkHandoffRequest(BaseModel):
    wa_link_token: str
    wa_callback: Optional[str] = None


@router.post("/link-handoff")
async def create_wa_link_handoff(
    body: LinkHandoffRequest,
    _: None = Depends(require_wa_internal_enabled),
    current_user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
    current_office: Optional[Branch] = Depends(get_current_office),
) -> Dict[str, Any]:
    """Issue a short-lived signed handoff JWT for an authenticated TMS web user linking WhatsApp."""
    secret = get_wa_service_secret()
    if not secret:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="WA_SERVICE_SECRET is not configured.")
    if not current_user.is_active:
        raise ForbiddenException("User account is inactive.")

    wa_link_token = body.wa_link_token.strip()
    if not wa_link_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="wa_link_token is required.")
    if body.wa_callback is not None and not is_allowed_wa_callback(body.wa_callback):
        raise ForbiddenException("WhatsApp callback URL is not allowed.")

    payload = {
        "iss": "panther-tms-login",
        "type": "wa_login_handoff",
        "wa_link_token": wa_link_token,
        "tenant_id": tenant.tenant_id,
        "company_code": tenant.company_code,
        "company_name": tenant.company_name,
        "user_id": current_user.id,
        "office_id": current_office.id if current_office else None,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    handoff_jwt = jwt.encode(payload, secret, algorithm="HS256")
    return {"handoff_token": handoff_jwt, "tenant_id": tenant.tenant_id, "user_id": current_user.id}


@router.get("/driver-trips")
async def get_driver_own_trips(
    phone: str = Query(..., min_length=6),
    user: User = Depends(get_wa_acting_user),
    db: AsyncSession = Depends(get_tenant_db),
) -> Dict[str, Any]:
    """Match a Driver strictly by normalized phone against transport_drivers and return only their assigned vehicle/LRs."""
    norm_target = normalize_phone_last10(phone)
    if len(norm_target) < 10:
        return {"matched": False, "reason": "NO_MATCH", "trips": []}

    drv_rows = list(
        (
            await db.execute(
                select(Driver)
                .options(raiseload("*"))
                .where(Driver.is_active == True)
            )
        ).scalars().all()
    )
    matched_drivers = [
        d for d in drv_rows
        if normalize_phone_last10(d.phone) == norm_target
    ]
    if len(matched_drivers) == 0:
        return {"matched": False, "reason": "NO_MATCH", "trips": []}
    if len(matched_drivers) > 1:
        return {"matched": False, "reason": "DUPLICATE_PHONE", "trips": []}

    drv = matched_drivers[0]
    drv_ids = [drv.id]
    lrs_res = await db.execute(
        select(LR)
        .options(
            raiseload("*"),
            selectinload(LR.origin_location).options(raiseload("*")),
            selectinload(LR.destination_location).options(raiseload("*")),
        )
        .where(
            or_(LR.status.is_(None), LR.status != "CANCELLED"),
            or_(LR.driver_id.in_(drv_ids), LR.driver_phone.is_not(None)),
        )
        .order_by(desc(LR.lr_date), desc(LR.id))
        .limit(30)
    )
    own_lrs = []
    for lr in lrs_res.scalars().all():
        if lr.driver_id == drv.id or normalize_phone_last10(lr.driver_phone) == norm_target:
            own_lrs.append(
                {
                    "lr_number": lr.lr_number,
                    "lr_date": lr.lr_date.isoformat() if lr.lr_date else None,
                    "vehicle_number": lr.vehicle_number,
                    "origin": lr.origin_location.city_name if lr.origin_location else None,
                    "destination": lr.destination_location.city_name if lr.destination_location else None,
                    "booking_status": lr.booking_status or "Booked",
                }
            )
    assigned_vehicle = own_lrs[0]["vehicle_number"] if own_lrs else None
    return {
        "matched": True,
        "driver": {"id": drv.id, "name": drv.name, "phone": drv.phone, "license_number": drv.license_number},
        "assigned_vehicle": assigned_vehicle,
        "trips": own_lrs[:10],
    }


@router.get("/lr-count")
async def get_lr_count(
    request: Request,
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    branch_wise: bool = Query(True),
    user: User = Depends(require_wa_permission("transport", "lr_booking", "view")),
    db: AsyncSession = Depends(get_tenant_db),
) -> Dict[str, Any]:
    """Return LR counts for today or a date range, broken down by booking_status and authorized branches."""
    allowed_ids, _, _ = await resolve_wa_office_ids(request, user, db)
    start_d = from_date or date.today()
    end_d = to_date or start_d

    stmt = (
        select(
            LR.issuing_office_id,
            Branch.code.label("office_code"),
            Branch.name.label("office_name"),
            LR.booking_status,
            func.count(LR.id).label("cnt"),
        )
        .outerjoin(Branch, LR.issuing_office_id == Branch.id)
        .where(
            or_(LR.status.is_(None), LR.status != "CANCELLED"),
            LR.lr_date >= start_d,
            LR.lr_date <= end_d,
        )
        .group_by(LR.issuing_office_id, Branch.code, Branch.name, LR.booking_status)
    )
    if allowed_ids is not None:
        stmt = stmt.where(LR.issuing_office_id.in_(allowed_ids))

    rows = (await db.execute(stmt)).all()

    total = 0
    by_booking_status: Dict[str, int] = {}
    branch_map: Dict[str, Dict[str, Any]] = {}

    for oid, ocode, oname, b_status, cnt in rows:
        count_val = int(cnt or 0)
        status_key = b_status or "Booked"
        total += count_val
        by_booking_status[status_key] = by_booking_status.get(status_key, 0) + count_val

        if branch_wise:
            bkey = str(oid) if oid is not None else "unassigned"
            if bkey not in branch_map:
                branch_map[bkey] = {
                    "office_id": oid,
                    "office_code": ocode,
                    "office_name": oname or "Unassigned",
                    "count": 0,
                    "by_booking_status": {},
                }
            branch_map[bkey]["count"] += count_val
            branch_map[bkey]["by_booking_status"][status_key] = (
                branch_map[bkey]["by_booking_status"].get(status_key, 0) + count_val
            )

    return {
        "from_date": start_d.isoformat(),
        "to_date": end_d.isoformat(),
        "office_scope_id": allowed_ids[0] if (allowed_ids and len(allowed_ids) == 1) else None,
        "office_scope_ids": allowed_ids,
        "total": total,
        "by_booking_status": by_booking_status,
        "by_branch": list(branch_map.values()) if branch_wise else [],
    }


@router.get("/pending-pods")
async def get_pending_pods(
    request: Request,
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(require_wa_permission("transport", "pod_records", "view")),
    db: AsyncSession = Depends(get_tenant_db),
) -> Dict[str, Any]:
    """Return LRs without a verified POD scoped strictly to authorized branches."""
    allowed_ids, _, _ = await resolve_wa_office_ids(request, user, db)

    base_filter = [
        or_(LR.status.is_(None), LR.status != "CANCELLED"),
        or_(PODRecord.id.is_(None), PODRecord.verification_status != "VERIFIED"),
    ]
    if allowed_ids is not None:
        base_filter.append(LR.issuing_office_id.in_(allowed_ids))

    count_stmt = (
        select(func.count(func.distinct(LR.id)))
        .select_from(LR)
        .outerjoin(PODRecord, LR.id == PODRecord.lr_id)
        .where(*base_filter)
    )
    total_pending = int((await db.execute(count_stmt)).scalar() or 0)

    stmt = (
        select(LR)
        .options(
            raiseload("*"),
            selectinload(LR.consignee).options(raiseload("*")),
            selectinload(LR.origin_location).options(raiseload("*")),
            selectinload(LR.destination_location).options(raiseload("*")),
            selectinload(LR.issuing_office).options(raiseload("*")),
            selectinload(LR.pod_record).options(raiseload("*")),
        )
        .outerjoin(PODRecord, LR.id == PODRecord.lr_id)
        .where(*base_filter)
        .order_by(desc(LR.lr_date), desc(LR.id))
        .limit(limit)
    )
    lrs_pending = list((await db.execute(stmt)).scalars().unique().all())

    today = date.today()
    items = []
    for lr in lrs_pending:
        pod = lr.pod_record
        days_pending = (today - lr.lr_date).days if lr.lr_date else None
        items.append(
            {
                "lr_id": lr.id,
                "lr_number": lr.lr_number,
                "lr_date": lr.lr_date.isoformat() if lr.lr_date else None,
                "origin_city": lr.origin_location.city_name if lr.origin_location else None,
                "destination_city": lr.destination_location.city_name if lr.destination_location else None,
                "consignee_name": lr.consignee.name if lr.consignee else None,
                "vehicle_number": lr.vehicle_number,
                "booking_status": lr.booking_status or "Booked",
                "pod_status": pod.verification_status if pod else "NOT_UPLOADED",
                "days_pending": days_pending,
                "issuing_office_id": lr.issuing_office_id,
                "issuing_office_name": lr.issuing_office.name if lr.issuing_office else None,
            }
        )

    return {
        "office_scope_id": allowed_ids[0] if (allowed_ids and len(allowed_ids) == 1) else None,
        "office_scope_ids": allowed_ids,
        "total_pending": total_pending,
        "returned": len(items),
        "items": items,
    }


@router.get("/loading-slips")
async def get_loading_slips_by_date(
    request: Request,
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    user: User = Depends(require_wa_permission("transport", "loading_slip", "view")),
    db: AsyncSession = Depends(get_tenant_db),
) -> Dict[str, Any]:
    """Return loading slips filtered by slip_date range and authorized office scope."""
    allowed_ids, _, _ = await resolve_wa_office_ids(request, user, db)
    start_d = from_date or date.today()
    end_d = to_date or start_d

    filters = [
        LoadingSlip.slip_date >= start_d,
        LoadingSlip.slip_date <= end_d,
    ]
    if allowed_ids is not None:
        filters.append(LoadingSlip.issuing_office_id.in_(allowed_ids))

    count_stmt = select(func.count(LoadingSlip.id)).where(*filters)
    total = int((await db.execute(count_stmt)).scalar() or 0)

    sum_stmt = select(func.coalesce(func.sum(LoadingSlip.total_freight), 0)).where(*filters)
    total_freight = Decimal(str((await db.execute(sum_stmt)).scalar() or "0.00"))

    stmt = (
        select(LoadingSlip)
        .options(
            raiseload("*"),
            selectinload(LoadingSlip.origin_location).options(raiseload("*")),
            selectinload(LoadingSlip.destination_location).options(raiseload("*")),
            selectinload(LoadingSlip.lr).options(raiseload("*")),
            selectinload(LoadingSlip.issuing_office).options(raiseload("*")),
        )
        .where(*filters)
        .order_by(desc(LoadingSlip.slip_date), desc(LoadingSlip.id))
        .limit(limit)
    )
    slips = list((await db.execute(stmt)).scalars().all())

    items = [
        {
            "id": s.id,
            "slip_number": s.slip_number,
            "slip_date": s.slip_date.isoformat() if s.slip_date else None,
            "vehicle_number": s.vehicle_number,
            "lr_number": s.lr.lr_number if s.lr else None,
            "loading_point": s.loading_point or (s.origin_location.city_name if s.origin_location else None),
            "unloading_point": s.unloading_point or (s.destination_location.city_name if s.destination_location else None),
            "total_freight": str(s.total_freight or Decimal("0.00")),
            "advance_amount": str(s.advance_amount or Decimal("0.00")),
            "issuing_office_id": s.issuing_office_id,
            "issuing_office_name": s.issuing_office.name if s.issuing_office else None,
        }
        for s in slips
    ]

    return {
        "from_date": start_d.isoformat(),
        "to_date": end_d.isoformat(),
        "office_scope_id": allowed_ids[0] if (allowed_ids and len(allowed_ids) == 1) else None,
        "office_scope_ids": allowed_ids,
        "total": total,
        "total_freight": str(total_freight),
        "returned": len(items),
        "items": items,
    }
