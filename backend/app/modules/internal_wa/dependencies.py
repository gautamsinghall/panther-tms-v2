"""
Service-token authentication and tenant/branch/role enforcement for the
internal WhatsApp AI read-only API.

Strictly fail-closed:
- Disabled unless WA_INTERNAL_API_ENABLED is truthy.
- Requires HS256 service JWT signed with WA_SERVICE_SECRET from env.
- Enforces tenant validity, user active status, branch assignment, and RBAC/Admin checks.
"""
import os
import re
from typing import List, Optional, Tuple
from urllib.parse import urlsplit
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import raiseload, selectinload
import jwt

from app.auth.dependencies import (
    _matches_permission,
    get_effective_role,
    is_admin_user,
)
from app.control.models import Tenant
from app.core.config import settings
from app.core.errors import ForbiddenException, UnauthorizedException
from app.services.activity_logger import current_request_office_id, current_request_user
from app.tenant_db.models import Branch, Role, User, UserOfficeAssignment
from app.tenant_db.session import get_current_tenant, get_tenant_db


def is_wa_internal_enabled() -> bool:
    raw = os.environ.get("WA_INTERNAL_API_ENABLED")
    if raw is not None:
        return raw.lower().strip() in ("1", "true", "yes", "on")
    return bool(settings.WA_INTERNAL_API_ENABLED)


def get_wa_service_secret() -> str:
    raw = os.environ.get("WA_SERVICE_SECRET")
    val = raw if raw is not None else (settings.WA_SERVICE_SECRET or "")
    return val.strip()


def get_wa_public_base_url() -> str:
    raw = os.environ.get("WA_PUBLIC_BASE_URL")
    val = raw if raw is not None else settings.WA_PUBLIC_BASE_URL
    return (val or "https://parthai-api.panthertms.com").strip().rstrip("/")


def is_allowed_wa_callback(raw_url: Optional[str]) -> bool:
    if not raw_url:
        return False
    try:
        expected = urlsplit(get_wa_public_base_url())
        parsed = urlsplit(raw_url.strip())
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False
    if parsed.scheme != expected.scheme or parsed.netloc.lower() != expected.netloc.lower():
        return False
    expected_prefix = f"{expected.path.rstrip('/')}/link/"
    return parsed.path.startswith(expected_prefix) and ".." not in parsed.path.split("/")


def require_wa_internal_enabled() -> None:
    if not is_wa_internal_enabled():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="WhatsApp internal API is disabled.",
        )


def _extract_service_token(request: Request) -> str:
    hdr = request.headers.get("X-WA-Service-Token")
    if hdr and hdr.strip():
        return hdr.strip()
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth.split(" ", 1)[1].strip()
    raise UnauthorizedException("Missing signed WhatsApp service token.")


def _decode_wa_service_jwt(request: Request) -> dict:
    secret = get_wa_service_secret()
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="WA_SERVICE_SECRET is not configured.",
        )

    token = _extract_service_token(request)
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            options={"require": ["exp", "iss", "type"]},
        )
    except jwt.PyJWTError:
        raise UnauthorizedException("Invalid or expired WhatsApp service token.")

    if payload.get("iss") != "panther-whatsapp-ai" or payload.get("type") != "wa_service":
        raise UnauthorizedException("Invalid service token issuer or type.")
    return payload


async def verify_wa_service_jwt_only(
    request: Request,
    _: None = Depends(require_wa_internal_enabled),
) -> dict:
    """Validate service JWT without requiring a single X-Tenant-ID (used by platform tenant list)."""
    payload = _decode_wa_service_jwt(request)
    if payload.get("scope") != "list_tenants":
        raise ForbiddenException("Service token lacks list_tenants scope.")
    return payload


async def verify_wa_service_token(
    request: Request,
    _: None = Depends(require_wa_internal_enabled),
    tenant: Tenant = Depends(get_current_tenant),
) -> dict:
    payload = _decode_wa_service_jwt(request)

    token_tid = str(payload.get("tenant_id") or "").strip().lower()
    if token_tid:
        tenant_tid = (tenant.tenant_id or "").strip().lower()
        tenant_cc = (tenant.company_code or "").strip().lower()
        if token_tid not in (tenant_tid, tenant_cc):
            raise ForbiddenException("Service token tenant mismatch.")

    return payload


async def get_wa_acting_user(
    request: Request,
    token_payload: dict = Depends(verify_wa_service_token),
    db: AsyncSession = Depends(get_tenant_db),
) -> User:
    raw_uid = request.headers.get("X-TMS-User-ID")
    if not raw_uid:
        raise UnauthorizedException("Missing X-TMS-User-ID header.")
    try:
        user_id = int(str(raw_uid).strip())
    except ValueError:
        raise UnauthorizedException("Invalid X-TMS-User-ID header.")

    token_uid = token_payload.get("user_id")
    if token_uid is not None and int(token_uid) != user_id:
        raise ForbiddenException("Service token user mismatch.")

    stmt = (
        select(User)
        .options(
            raiseload("*"),
            selectinload(User.custom_role).options(
                raiseload("*"),
                selectinload(Role.permissions).options(raiseload("*")),
            ),
            selectinload(User.office_assignments).options(
                raiseload("*"),
                selectinload(UserOfficeAssignment.office).options(raiseload("*")),
                selectinload(UserOfficeAssignment.role).options(
                    raiseload("*"),
                    selectinload(Role.permissions).options(raiseload("*")),
                ),
            ),
        )
        .where(User.id == user_id)
    )
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user:
        raise UnauthorizedException("TMS user not found.")
    if not user.is_active:
        raise ForbiddenException("TMS user account is inactive.")

    current_request_user.set(user)
    return user


async def get_wa_acting_office(
    request: Request,
    user: User = Depends(get_wa_acting_user),
    db: AsyncSession = Depends(get_tenant_db),
) -> Optional[Branch]:
    header_val = request.headers.get("X-Office-ID")
    query_val = request.query_params.get("office_id") or request.query_params.get("issuing_office_id")
    target_str = query_val or header_val

    is_all_requested = False
    target_office_id: Optional[int] = None
    if target_str:
        cleaned = str(target_str).strip()
        if cleaned.lower() in ("all", "consolidated", "0"):
            is_all_requested = True
        elif cleaned.lower() == "multi":
            target_office_id = None
        else:
            try:
                target_office_id = int(cleaned)
            except ValueError:
                raise ForbiddenException("Invalid issuing office identifier.")

    res = await db.execute(
        select(Branch)
        .options(raiseload("*"))
        .where(Branch.is_active == True)
        .order_by(Branch.is_head_office.desc(), Branch.id.asc())
    )
    all_branches: List[Branch] = list(res.scalars().all())
    if not all_branches:
        request.state.office = None
        request.state.office_id = None
        current_request_office_id.set(None)
        return None

    default_office = next((b for b in all_branches if b.is_head_office), all_branches[0])

    if is_admin_user(user):
        if is_all_requested:
            request.state.office = None
            request.state.office_id = None
            current_request_office_id.set(None)
            return None
        if target_office_id is not None:
            matched = next((b for b in all_branches if b.id == target_office_id), None)
            if not matched:
                raise ForbiddenException(f"Issuing office {target_office_id} not found or inactive.")
            request.state.office = matched
            request.state.office_id = matched.id
            current_request_office_id.set(matched.id)
            return matched
        request.state.office = default_office
        request.state.office_id = default_office.id
        current_request_office_id.set(default_office.id)
        return default_office

    if is_all_requested:
        raise ForbiddenException("Consolidated multi-office access is restricted to Company Administrators.")

    assignments = user.office_assignments or []
    allowed_map = {a.office_id: a.office for a in assignments if a.office and a.office.is_active}
    if not allowed_map:
        raise ForbiddenException("User is not assigned to any active issuing office.")

    if target_office_id is not None:
        if target_office_id not in allowed_map:
            raise ForbiddenException(f"Access to issuing office {target_office_id} is forbidden for this user.")
        chosen = allowed_map[target_office_id]
        request.state.office = chosen
        request.state.office_id = chosen.id
        current_request_office_id.set(chosen.id)
        return chosen

    default_assign = next((a for a in assignments if a.is_default and a.office_id in allowed_map), None)
    chosen = default_assign.office if default_assign else next(iter(allowed_map.values()))
    request.state.office = chosen
    request.state.office_id = chosen.id
    current_request_office_id.set(chosen.id)
    return chosen


def normalize_phone_last10(raw: Optional[str]) -> str:
    digits = re.sub(r"\D+", "", str(raw or ""))
    if len(digits) > 10:
        return digits[-10:]
    return digits


async def resolve_wa_office_ids(
    request: Request,
    user: User,
    db: AsyncSession,
) -> Tuple[Optional[List[int]], bool, List[Branch]]:
    """
    Resolve allowed issuing office IDs for read queries:
    - Returns (None, True, all_branches) when Admin requests 'all'
    - Returns ([id], all_branches_access, allowed_branches) for single branch
    - Returns (allowed_ids, all_branches_access, allowed_branches) for 'multi' (or Admin/all-branch staff)
    Raises 403 if requesting an unauthorized branch or unauthorized 'all'.
    """
    res = await db.execute(
        select(Branch)
        .options(raiseload("*"))
        .where(Branch.is_active == True)
        .order_by(Branch.is_head_office.desc(), Branch.id.asc())
    )
    all_branches: List[Branch] = list(res.scalars().all())
    header_val = request.headers.get("X-Office-ID")
    query_val = request.query_params.get("office_id") or request.query_params.get("issuing_office_id")
    multi_param = request.query_params.get("office_ids")
    target_str = (query_val or header_val or "").strip()

    if is_admin_user(user):
        if target_str.lower() in ("all", "consolidated", "0", "multi"):
            return None, True, all_branches
        if multi_param:
            req_ids = [int(x.strip()) for x in multi_param.split(",") if x.strip().isdigit()]
            valid_ids = {b.id for b in all_branches}
            if any(oid not in valid_ids for oid in req_ids):
                raise ForbiddenException("One or more requested branches not found or inactive.")
            return req_ids or None, True, all_branches
        if target_str:
            try:
                tid = int(target_str)
            except ValueError:
                raise ForbiddenException("Invalid issuing office identifier.")
            if not any(b.id == tid for b in all_branches):
                raise ForbiddenException(f"Issuing office {tid} not found or inactive.")
            return [tid], True, all_branches
        default_office = next((b for b in all_branches if b.is_head_office), all_branches[0] if all_branches else None)
        return ([default_office.id] if default_office else None), True, all_branches

    assignments = user.office_assignments or []
    allowed_branches = [a.office for a in assignments if a.office and a.office.is_active]
    allowed_map = {b.id: b for b in allowed_branches}
    if not allowed_map:
        raise ForbiddenException("User is not assigned to any active issuing office.")

    all_branches_access = bool(all_branches) and len(allowed_map) >= len(all_branches)

    if multi_param:
        req_ids = [int(x.strip()) for x in multi_param.split(",") if x.strip().isdigit()]
        if not req_ids or any(oid not in allowed_map for oid in req_ids):
            raise ForbiddenException("Access to one or more requested branches is forbidden.")
        return req_ids, all_branches_access, allowed_branches

    if target_str.lower() in ("all", "consolidated", "0"):
        if not all_branches_access:
            raise ForbiddenException("Consolidated multi-office access is restricted to Company Administrators.")
        return list(allowed_map.keys()), True, allowed_branches

    if target_str.lower() == "multi":
        return list(allowed_map.keys()), all_branches_access, allowed_branches

    if target_str:
        try:
            tid = int(target_str)
        except ValueError:
            raise ForbiddenException("Invalid issuing office identifier.")
        if tid not in allowed_map:
            raise ForbiddenException(f"Access to issuing office {tid} is forbidden for this user.")
        return [tid], all_branches_access, allowed_branches

    default_assign = next((a for a in assignments if a.is_default and a.office_id in allowed_map), None)
    chosen = default_assign.office if default_assign else allowed_branches[0]
    return [chosen.id], all_branches_access, allowed_branches


def require_wa_permission(module: str, feature: str, permission: str = "view"):
    async def _check(
        user: User = Depends(get_wa_acting_user),
        tenant: Tenant = Depends(get_current_tenant),
        current_office: Optional[Branch] = Depends(get_wa_acting_office),
    ) -> User:
        if is_admin_user(user):
            return user

        from sqlalchemy import inspect as sa_inspect
        t_state = sa_inspect(tenant)
        plan_obj = None if "plan" in t_state.unloaded else getattr(tenant, "plan", None)
        if plan_obj is not None:
            p_state = sa_inspect(plan_obj)
            ents = [] if "entitlements" in p_state.unloaded else (getattr(plan_obj, "entitlements", None) or [])
            mod_key = f"module_{module}"
            for ent in ents:
                if ent.feature_key == mod_key and (not ent.is_enabled or str(ent.limit_value).lower() == "false"):
                    raise ForbiddenException(f"Module '{module}' is not enabled on this tenant plan.")

        eff_role = get_effective_role(user, current_office.id if current_office else None)
        if not eff_role or not eff_role.permissions:
            raise ForbiddenException(f"Missing permission: {module}.{feature}.{permission}")

        has_perm = any(
            _matches_permission(
                req_mod=module,
                req_feat=feature,
                req_perm=permission,
                p_mod=getattr(p, "module", "") or "",
                p_feat=getattr(p, "feature", "") or "",
                p_perm=getattr(p, "permission", "") or "",
                p_allowed=bool(getattr(p, "is_allowed", False)),
            )
            for p in eff_role.permissions
        )
        if not has_perm:
            raise ForbiddenException(f"Missing permission: {module}.{feature}.{permission}")
        return user

    return _check
