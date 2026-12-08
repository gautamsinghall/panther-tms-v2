from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.control.models import Tenant
from app.tenant_db.models import User, Branch
from app.tenant_db.session import get_current_tenant, get_tenant_db
from app.core.database import get_tenant_session_maker
from app.core.errors import UnauthorizedException
from app.core.tenancy import get_tenant_by_company_code, get_tenant_by_id, get_tenant_id_from_request
from app.auth.dependencies import get_current_user, get_current_office, get_effective_role
from app.auth.schemas import (
    LoginRequest, TokenResponse, RefreshTokenRequest,
    UserResponse, TenantContextResponse
)
from app.auth.service import authenticate_user, refresh_user_token, get_user_office_context
from app.auth.navigation import (
    ALL_NAVIGATION_MODULES,
    PLAN_TIERS,
    MODULE_MIN_TIERS,
    FEATURE_MIN_TIERS,
    build_user_navigation,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse, summary="Login to tenant account")
async def login(
    request: Request,
    login_data: LoginRequest,
):
    # Resolve tenant: from company_code in body, header, or query/token
    company_code = login_data.company_code or request.headers.get("X-Company-Code")
    tenant_id = request.headers.get("X-Tenant-ID")
    
    tenant: Optional[Tenant] = None
    if company_code:
        tenant = await get_tenant_by_company_code(company_code)
    elif tenant_id:
        try:
            tenant = await get_tenant_by_id(tenant_id)
        except Exception:
            tenant = await get_tenant_by_company_code(tenant_id)
    else:
        tid = get_tenant_id_from_request(request)
        if tid:
            try:
                tenant = await get_tenant_by_id(tid)
            except Exception:
                tenant = await get_tenant_by_company_code(tid)
        else:
            raise UnauthorizedException("Company code is required to sign in.")

    session_maker = get_tenant_session_maker(tenant.db_name)
    async with session_maker() as db:
        return await authenticate_user(db=db, tenant=tenant, login_data=login_data)

@router.post("/refresh", response_model=TokenResponse, summary="Refresh access token")
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await refresh_user_token(db=db, tenant=tenant, refresh_data=refresh_data)

@router.get("/me", response_model=UserResponse, summary="Get current logged in user & tenant context")
async def get_me(
    current_user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    offices_list, active_summary = await get_user_office_context(db, current_user)
    if current_office is not None:
        matched = next((o for o in offices_list if o.id == current_office.id), None)
        if matched:
            active_summary = matched
    eff_role = get_effective_role(current_user, current_office.id if current_office else None)
    custom_role_name = eff_role.name if eff_role else None
    display_designation = custom_role_name or ("Company Admin" if current_user.role == "COMPANY_ADMIN" else "Employee")
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        designation=display_designation,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        tenant=TenantContextResponse(
            tenant_id=tenant.tenant_id,
            company_code=tenant.company_code,
            company_name=tenant.company_name,
            status=tenant.status,
        ),
        assigned_offices=offices_list,
        active_office=active_summary,
    )

@router.get("/navigation", summary="Get data-driven permitted navigation tree for current user")
async def get_user_navigation(
    current_user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    """
    Returns data-driven sidebar navigation filtered by both tenant plan entitlements
    and user's active RBAC permissions per rules.md §5 and architecture.md §5–6.
    Includes plan tier hierarchy so higher-tier plans (Enterprise / Business) inherit
    lower-tier (Pro) features.
    """
    from app.core.cache import cache_get, cache_set, get_tenant_cache_version

    scope = tenant.db_name or tenant.tenant_id
    ver = await get_tenant_cache_version(scope)
    office_key = current_office.id if current_office else "all"
    plan_key = tenant.plan.code if getattr(tenant, "plan", None) else "none"
    cache_key = f"panther:{scope}:v{ver}:nav:{current_user.id}:{office_key}:{plan_key}"
    cached = await cache_get(cache_key)
    if cached is not None:
        return cached

    nav = build_user_navigation(
        current_user=current_user,
        tenant=tenant,
        active_office_id=current_office.id if current_office else None,
    )
    await cache_set(cache_key, nav, ttl_seconds=60)
    return nav


@router.post("/logout", status_code=status.HTTP_200_OK, summary="Logout user")
async def logout(
    current_user: User = Depends(get_current_user)
):
    return {"message": "Successfully logged out"}
