from datetime import datetime, timezone
from typing import Callable, Optional, List
from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select, func
from sqlalchemy.orm import load_only, raiseload, selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.cache import cache_get, cache_set, get_tenant_cache_version
from app.core.config import settings
from app.core.errors import (
    AppException, UnauthorizedException, ForbiddenException,
    EntitlementLockedException, QuotaExceededException
)
from app.core.security import decode_token
from app.control.models import Tenant
from app.tenant_db.models import User, Role, RolePermission, Branch, UserOfficeAssignment
from app.tenant_db.session import get_current_tenant, get_tenant_db
from app.services.activity_logger import current_request_user, current_request_office_id

security_scheme = HTTPBearer(auto_error=False)

def _serialize_auth_user(u: User) -> dict:
    def _ser_role(r: Optional[Role]) -> Optional[dict]:
        if not r:
            return None
        return {
            "id": r.id, "name": r.name, "description": r.description, "is_active": r.is_active,
            "permissions": [
                {"id": p.id, "role_id": p.role_id, "module": p.module, "feature": p.feature, "permission": p.permission, "is_allowed": p.is_allowed}
                for p in (r.permissions or [])
            ],
        }
    return {
        "id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role,
        "custom_role_id": u.custom_role_id, "is_active": u.is_active,
        "created_at": u.created_at.isoformat() if u.created_at else None,
        "custom_role": _ser_role(u.custom_role),
        "office_assignments": [
            {
                "id": oa.id, "user_id": oa.user_id, "office_id": oa.office_id,
                "role_id": oa.role_id, "is_default": oa.is_default,
                "office": (
                    {
                        "id": oa.office.id, "code": oa.office.code, "name": oa.office.name,
                        "city": oa.office.city, "state": oa.office.state, "gstin": oa.office.gstin,
                        "is_head_office": oa.office.is_head_office, "is_active": oa.office.is_active,
                    } if oa.office else None
                ),
                "role": _ser_role(oa.role),
            }
            for oa in (u.office_assignments or [])
        ],
    }


def _deserialize_auth_user(d: dict) -> User:
    def _deser_role(rd: Optional[dict]) -> Optional[Role]:
        if not rd:
            return None
        perms = [RolePermission(**p) for p in rd.get("permissions", [])]
        return Role(id=rd["id"], name=rd["name"], description=rd.get("description"), is_active=rd.get("is_active", True), permissions=perms)

    created_at = datetime.fromisoformat(d["created_at"]) if d.get("created_at") else None
    assignments = []
    for oad in d.get("office_assignments", []):
        off_d = oad.get("office")
        off_obj = Branch(**off_d) if off_d else None
        assignments.append(
            UserOfficeAssignment(
                id=oad["id"], user_id=oad["user_id"], office_id=oad["office_id"],
                role_id=oad.get("role_id"), is_default=oad.get("is_default", False),
                office=off_obj, role=_deser_role(oad.get("role")),
            )
        )
    return User(
        id=d["id"], email=d["email"], full_name=d["full_name"], role=d["role"],
        custom_role_id=d.get("custom_role_id"), is_active=d.get("is_active", True),
        created_at=created_at, custom_role=_deser_role(d.get("custom_role")),
        office_assignments=assignments,
    )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
) -> User:
    if not credentials:
        raise UnauthorizedException("Missing authentication token.")

    token = credentials.credentials
    try:
        payload = decode_token(token)
    except Exception:
        raise UnauthorizedException("Invalid or expired authentication token.")

    if payload.get("type") != "access":
        raise UnauthorizedException("Invalid token type.")

    token_tenant_id = str(payload.get("tenant_id") or "").strip().lower()
    token_company_code = str(payload.get("company_code") or "").strip().upper()

    tenant_tid = (tenant.tenant_id or "").strip().lower()
    tenant_cc = (tenant.company_code or "").strip().upper()

    matches = False
    if token_tenant_id and (token_tenant_id == tenant_tid or token_tenant_id == tenant_cc.lower()):
        matches = True
    elif token_company_code and token_company_code == tenant_cc:
        matches = True

    if not matches:
        raise UnauthorizedException(
            message="Token was issued for a different tenant.",
            details={
                "token_tenant_id": token_tenant_id,
                "token_company_code": token_company_code,
                "request_tenant_id": tenant_tid,
                "request_company_code": tenant_cc,
            }
        )

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise UnauthorizedException("Token missing subject.")

    try:
        user_id = int(user_id_str)
    except ValueError:
        raise UnauthorizedException("Invalid subject format.")

    scope = getattr(getattr(db.get_bind(), "url", None), "database", None) or tenant.db_name or "default"
    cache_key = None
    if scope != ":memory:":
        ver = await get_tenant_cache_version(scope)
        cache_key = f"panther:{scope}:v{ver}:auth_u:{user_id}"
        cached = await cache_get(cache_key)
        if cached is not None:
            deser_user = _deserialize_auth_user(cached)
            current_request_user.set(deser_user)
            return deser_user

    # Eager load ONLY role, permissions, and office assignments (block Branch->company_bank_accounts cascade)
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
                selectinload(UserOfficeAssignment.office).options(
                    raiseload("*"),
                ),
                selectinload(UserOfficeAssignment.role).options(
                    raiseload("*"),
                    selectinload(Role.permissions).options(raiseload("*")),
                ),
            ),
        )
        .where(User.id == user_id)
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise UnauthorizedException("User not found.")

    if not user.is_active:
        if user.email and user.email.lower().strip() == settings.DEMO_ADMIN_EMAIL.lower().strip():
            user.is_active = True
            await db.commit()
            await db.refresh(user)
        else:
            raise UnauthorizedException("User account is inactive.")

    if cache_key:
        try:
            await cache_set(cache_key, _serialize_auth_user(user), ttl_seconds=60)
        except Exception:
            pass

    current_request_user.set(user)
    return user

async def get_current_company_admin(
    user: User = Depends(get_current_user)
) -> User:
    role_upper = (user.role or "").upper().strip()
    if role_upper not in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
        raise ForbiddenException("Company Admin privileges required.")
    return user

async def get_current_office(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
) -> Optional[Branch]:
    """
    Enforces tamper-proof issuing office authorization:
    1. Extracts requested office ID from:
       - Query parameter: office_id (or issuing_office_id) [takes precedence for specific endpoint calls]
       - Header: X-Office-ID
    2. Company Admin: Has universal access across all offices of the company.
       - If 'all' is requested, returns None (consolidated cross-office view).
       - If specific office ID is requested, validates and returns it (raises 404 if office ID doesn't exist).
       - If none requested, defaults to Head Office.
    3. Employee:
       - Fetches user's assigned active offices.
       - If user tries to access an office they are NOT assigned to -> RAISE 403 Forbidden.
       - If 'all' requested by employee -> RAISE 403 Forbidden.
       - If no office is requested, returns their primary/default office.
    """
    header_val = request.headers.get("X-Office-ID")
    query_val = request.query_params.get("office_id") or request.query_params.get("issuing_office_id")
    target_office_id_str = query_val or header_val

    is_all_requested = False
    target_office_id: Optional[int] = None
    if target_office_id_str:
        val_str = str(target_office_id_str).strip()
        if val_str.lower() in ("all", "consolidated", "0"):
            is_all_requested = True
        else:
            try:
                target_office_id = int(val_str)
            except ValueError:
                target_office_id = None

    # Load all active branches (cached per tenant cache version, blocking Branch.company_bank_accounts cascade)
    db_name = getattr(getattr(db.get_bind(), "url", None), "database", None) or "default"
    all_branches: Optional[List[Branch]] = None
    if db_name != ":memory:":
        ver = await get_tenant_cache_version(db_name)
        b_cache_key = f"panther:{db_name}:v{ver}:active_branches"
        cached_rows = await cache_get(b_cache_key)
        if isinstance(cached_rows, list):
            all_branches = [Branch(**row) for row in cached_rows]

    if all_branches is None:
        branches_res = await db.execute(
            select(Branch)
            .options(raiseload("*"))
            .where(Branch.is_active == True)
            .order_by(Branch.is_head_office.desc(), Branch.id.asc())
        )
        all_branches = list(branches_res.scalars().all())
        if db_name != ":memory:":
            ver = await get_tenant_cache_version(db_name)
            b_cache_key = f"panther:{db_name}:v{ver}:active_branches"
            await cache_set(
                b_cache_key,
                [
                    {
                        "id": b.id,
                        "code": b.code,
                        "name": b.name,
                        "city": b.city,
                        "state": b.state,
                        "address": b.address,
                        "pincode": b.pincode,
                        "phone": b.phone,
                        "email": b.email,
                        "gstin": b.gstin,
                        "pan": b.pan,
                        "bank_name": b.bank_name,
                        "bank_account_no": b.bank_account_no,
                        "bank_ifsc": b.bank_ifsc,
                        "bank_branch": b.bank_branch,
                        "document_notes": b.document_notes,
                        "is_head_office": bool(b.is_head_office),
                        "is_active": bool(b.is_active),
                    }
                    for b in all_branches
                ],
                ttl_seconds=60,
            )

    if not all_branches:
        request.state.office = None
        request.state.office_id = None
        current_request_office_id.set(None)
        return None

    default_company_office = next((b for b in all_branches if b.is_head_office), all_branches[0])

    is_admin = (user.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER")
    if is_admin:
        if is_all_requested:
            request.state.is_all_offices = True
            if request.method in ("POST", "PUT", "PATCH", "DELETE"):
                path = request.url.path.rstrip("/")
                if path != "/api/v1/ai/chat":
                    raise ForbiddenException(
                        "All Issuing Offices is in View-Only Mode. Please select a specific issuing office to create, edit, or delete records."
                    )
            request.state.office = None
            request.state.office_id = None
            current_request_office_id.set(None)
            return None
        if target_office_id is not None:
            matched = next((b for b in all_branches if b.id == target_office_id), None)
            if not matched:
                raise AppException(
                    status_code=404,
                    error_code="OFFICE_NOT_FOUND",
                    message=f"Issuing office {target_office_id} not found."
                )
            request.state.office = matched
            request.state.office_id = matched.id
            current_request_office_id.set(matched.id)
            return matched
        request.state.office = default_company_office
        request.state.office_id = default_company_office.id
        current_request_office_id.set(default_company_office.id)
        return default_company_office

    # For employees: enforce assigned offices
    if is_all_requested:
        raise ForbiddenException("Consolidated multi-office access is restricted to Company Administrators.")

    assigned_records = user.office_assignments or []
    if not assigned_records:
        raise ForbiddenException("User is not assigned to any active issuing office.")

    allowed_offices_map = {
        a.office_id: a.office for a in assigned_records if a.office and a.office.is_active
    }
    if not allowed_offices_map:
        raise ForbiddenException("User is not assigned to any active issuing office.")

    if target_office_id is not None:
        if target_office_id not in allowed_offices_map:
            raise ForbiddenException(
                message=f"Access to issuing office ID {target_office_id} is forbidden for this user.",
                details={"attempted_office_id": target_office_id}
            )
        chosen = allowed_offices_map[target_office_id]
        request.state.office = chosen
        request.state.office_id = chosen.id
        current_request_office_id.set(chosen.id)
        return chosen

    # Default to user's designated primary office, or first assigned office
    default_assignment = next((a for a in assigned_records if a.is_default and a.office_id in allowed_offices_map), None)
    chosen = default_assignment.office if default_assignment else next(iter(allowed_offices_map.values()))
    request.state.office = chosen
    request.state.office_id = chosen.id
    current_request_office_id.set(chosen.id)
    return chosen

def is_admin_user(user: Optional[User]) -> bool:
    if not user:
        return False
    return (getattr(user, "role", None) or "").upper().strip() in (
        "COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"
    )


def get_user_assigned_office_ids(user: Optional[User]) -> list[int]:
    """Safely returns assigned issuing_office_ids without triggering async lazy-loads."""
    if not user:
        return []
    try:
        from sqlalchemy import inspect as sa_inspect
        state = sa_inspect(user)
        if "office_assignments" in state.unloaded:
            assigns = []
        else:
            assigns = getattr(user, "office_assignments", None) or []
    except Exception:
        assigns = getattr(user, "office_assignments", None) or []

    ids: list[int] = []
    for assign in assigns:
        oid = getattr(assign, "office_id", None)
        if oid is not None and oid not in ids:
            ids.append(oid)
    legacy_oid = getattr(user, "issuing_office_id", None)
    if legacy_oid is not None and not ids:
        ids.append(legacy_oid)
    return ids


def get_effective_role(user: Optional[User], office_id: Optional[int] = None) -> Optional[Role]:
    """Resolves active Role for a user: prefers per-office assignment role, falls back to user.custom_role."""
    if not user:
        return None
    if office_id is not None:
        try:
            from sqlalchemy import inspect as sa_inspect
            state = sa_inspect(user)
            assigns = [] if "office_assignments" in state.unloaded else (getattr(user, "office_assignments", None) or [])
        except Exception:
            assigns = getattr(user, "office_assignments", None) or []
        for assign in assigns:
            if getattr(assign, "office_id", None) == office_id:
                try:
                    from sqlalchemy import inspect as sa_inspect
                    r = None if "role" in sa_inspect(assign).unloaded else getattr(assign, "role", None)
                except Exception:
                    r = getattr(assign, "role", None)
                if r is not None:
                    return r
    return getattr(user, "custom_role", None)


def resolve_office_scope(current_office: Optional[Branch], user: User) -> Optional[int]:
    """Returns active issuing_office_id for queries; non-admins must always have a concrete office."""
    if current_office is not None:
        return current_office.id
    if is_admin_user(user):
        return None
    raise ForbiddenException("User is not assigned to any active issuing office.")


def resolve_write_office_id(
    current_office: Optional[Branch],
    requested_office_id: Optional[int],
    user: User,
) -> int:
    """
    Validates target issuing_office_id on create/import writes.
    Never trusts arbitrary frontend body IDs when they contradict the authorized active office.
    """
    if current_office is not None:
        if requested_office_id is not None and requested_office_id != current_office.id:
            raise ForbiddenException(
                message="Requested issuing_office_id does not match your active issuing office context.",
                details={"active_office_id": current_office.id, "requested_office_id": requested_office_id},
            )
        return current_office.id

    if is_admin_user(user) and requested_office_id is not None:
        return requested_office_id

    raise AppException(
        status_code=400,
        error_code="OFFICE_REQUIRED",
        message="Please select a specific issuing office before creating or modifying records.",
    )


def ensure_record_office_access(
    record_office_id: Optional[int],
    current_office: Optional[Branch],
    user: User,
) -> None:
    """Enforces single-record issuing_office_id ownership on GET/PUT/DELETE/POST actions."""
    if current_office is None:
        if is_admin_user(user):
            return
        raise ForbiddenException("User is not assigned to any active issuing office.")

    if record_office_id != current_office.id:
        raise ForbiddenException(
            message="Access denied: record belongs to another issuing office.",
            details={"active_office_id": current_office.id, "record_office_id": record_office_id},
        )


def _matches_permission(
    req_mod: str,
    req_feat: str,
    req_perm: str,
    p_mod: str,
    p_feat: str,
    p_perm: str,
    p_allowed: bool,
) -> bool:
    if not p_allowed:
        return False

    # Action checking: exact match, wildcard, or view subsumed by edit/create/delete/approve
    perm_match = (
        p_perm == req_perm
        or p_perm == "all"
        or req_perm == "all"
        or (req_perm == "view" and p_perm in ("edit", "create", "delete", "approve"))
        or (req_perm == "edit" and p_perm in ("create", "all"))
    )
    if not perm_match:
        return False

    # Module normalization
    m_req = req_mod.replace("-", "_").lower().strip()
    m_p = p_mod.replace("-", "_").lower().strip()

    # Feature normalization
    f_req = req_feat.replace("-", "_").lower().strip()
    f_p = p_feat.replace("-", "_").lower().strip()

    if f_req in ("*", "all", "general", "any") or f_p in ("*", "all", "general", "any"):
        return m_req == m_p or m_req in ("*", "all") or m_p in ("*", "all")

    # Direct exact match
    if m_req == m_p and f_req == f_p:
        return True

    # 1. Company Details: (profile, company) <-> (company, company_details)
    if (m_req in ("profile", "company") and f_req in ("company", "company_details")) and \
       (m_p in ("profile", "company") and f_p in ("company", "company_details")):
        return True

    # 2. Branch: (profile, branch) <-> (company, branch)
    if (m_req in ("profile", "company") and f_req == "branch") and \
       (m_p in ("profile", "company") and f_p == "branch"):
        return True

    # 3. Users & Roles: (company, feat) <-> (settings, feat) for feat in ('users', 'roles')
    if (m_req in ("company", "settings") and f_req in ("users", "roles")) and \
       (m_p in ("company", "settings") and f_p in ("users", "roles")):
        return f_req == f_p

    # 4. API Center:
    # E-Way Bill, GST & PAN: across api_center / api-center / company
    if (m_req in ("api_center", "api-center", "company") and f_req in ("eway_bill_api", "eway_bill", "ewb", "gst_api", "pan_api", "gst", "pan")) and \
       (m_p in ("api_center", "api-center", "company") and f_p in ("eway_bill_api", "eway_bill", "ewb", "gst_api", "pan_api", "gst", "pan")):
        return True

    # FASTag API: fastag_tracking_api, fastag_tracking, fastag across api_center / api-center / company
    if (m_req in ("api_center", "api-center", "company") and f_req in ("fastag_tracking_api", "fastag_tracking", "fastag")) and \
       (m_p in ("api_center", "api-center", "company") and f_p in ("fastag_tracking_api", "fastag_tracking", "fastag")):
        return True

    # SIM API: sim_tracking_api, sim_tracking, sim across api_center / api-center / company
    if (m_req in ("api_center", "api-center", "company") and f_req in ("sim_tracking_api", "sim_tracking", "sim")) and \
       (m_p in ("api_center", "api-center", "company") and f_p in ("sim_tracking_api", "sim_tracking", "sim")):
        return True

    # 5. Tracking telemetry:
    # SIM tracking: tracking, sim_tracking, sim across tracking / transport
    if (m_req in ("tracking", "transport") and f_req in ("tracking", "sim_tracking", "sim")) and \
       (m_p in ("tracking", "transport") and f_p in ("tracking", "sim_tracking", "sim")):
        return True

    # FASTag tracking: fastag, fastag_tracking across tracking / transport
    if (m_req in ("tracking", "transport") and f_req in ("fastag", "fastag_tracking")) and \
       (m_p in ("tracking", "transport") and f_p in ("fastag", "fastag_tracking")):
        return True

    # 6. Email settings: (profile, email) <-> (settings, admin_setting)
    if (m_req in ("profile", "settings") and f_req in ("email", "admin_setting")) and \
       (m_p in ("profile", "settings") and f_p in ("email", "admin_setting")):
        return True

    # 7. Monthly P&L: (profile, monthly_pnl) <-> (reports, profit_loss)
    if (m_req in ("profile", "reports") and f_req in ("monthly_pnl", "profit_loss")) and \
       (m_p in ("profile", "reports") and f_p in ("monthly_pnl", "profit_loss")):
        return True

    # 8. Reports: transport_reports <-> transport-reports
    if m_req in ("transport_reports", "transport-reports") and m_p in ("transport_reports", "transport-reports") and f_req == f_p:
        return True

    # 9. Employee Management: employee_management <-> misc for employee_master / employee_imprest
    if (m_req in ("employee_management", "misc") and f_req in ("employee_master", "employee_imprest")) and \
       (m_p in ("employee_management", "misc") and f_p in ("employee_master", "employee_imprest")):
        return True

    # 10. Loading Slip: loading_slip <-> truck_hiring_note legacy permission compatibility
    if m_req == "transport" and m_p == "transport" and \
       f_req in ("loading_slip", "truck_hiring_note") and f_p in ("loading_slip", "truck_hiring_note"):
        return True

    return False


def require_permission(module: str, feature: str, permission: str) -> Callable:
    """
    Unified authorization dependency per rules.md §5 and architecture.md §6:
    1. Layer 1: Entitlement locking (plan-level) - checks if tenant's subscription
       and plan allow the requested module.
    2. Layer 2: RBAC locking (employee-level) - Company Admin has full access to
       entitled features; Employees are checked against their assigned role permissions.
    """
    async def _check_permission(
        user: User = Depends(get_current_user),
        tenant: Tenant = Depends(get_current_tenant),
        current_office: Optional[Branch] = Depends(get_current_office),
    ) -> User:
        # 1. Check tenant subscription status
        now = datetime.now(timezone.utc)
        if tenant.status == "SUSPENDED":
            raise ForbiddenException(
                message="Tenant subscription is suspended. Please renew to resume access.",
                details={"error_code": "SUBSCRIPTION_SUSPENDED", "company_code": tenant.company_code}
            )
        if tenant.status == "PAST_DUE" and tenant.grace_period_until and now > tenant.grace_period_until:
            raise ForbiddenException(
                message="Subscription grace period has expired. Please update payment to resume access.",
                details={"error_code": "GRACE_PERIOD_EXPIRED", "company_code": tenant.company_code}
            )

        # 2. Check Module & Feature Entitlements (plan-based)
        norm_mod = module.replace("-", "_").lower()
        module_key = f"module_{norm_mod}"
        feat_key = f"feature_{feature.replace('-', '_').lower()}"

        if tenant.plan and tenant.plan.entitlements:
            is_entitled = False
            # Core tenant modules are built-in and always entitled
            if norm_mod in ("home", "profile", "company", "api_center", "api-center", "settings", "employee_management"):
                is_entitled = True
            else:
                for ent in tenant.plan.entitlements:
                    if ent.feature_key in (module_key, "module_all") and ent.is_enabled:
                        if ent.limit_value.lower() in ("true", "1", "yes"):
                            is_entitled = True
                            break
            if not is_entitled:
                raise EntitlementLockedException(
                    module=module,
                    plan_name=tenant.plan.name,
                    details={"module": module, "plan": tenant.plan.code}
                )

            # Check individual feature restriction (e.g., feature_eway_bill = false)
            if feature not in ("*", "all", "general", "any"):
                for ent in tenant.plan.entitlements:
                    if ent.feature_key == feat_key and ent.is_enabled:
                        if ent.limit_value.lower() in ("false", "0", "no"):
                            raise EntitlementLockedException(
                                module=feature.replace("_", " ").title(),
                                plan_name=tenant.plan.name,
                                details={"module": module, "feature": feature, "plan": tenant.plan.code}
                            )

        # 3. Check Employee RBAC (employee-based) - Admin has all rights by default
        if is_admin_user(user):
            return user

        effective_role = get_effective_role(user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException(
                message=f"Access denied. Missing permission: {module}.{feature}.{permission}",
                details={"required": f"{module}.{feature}.{permission}"}
            )

        has_perm = any(
            _matches_permission(
                req_mod=module,
                req_feat=feature,
                req_perm=permission,
                p_mod=p.module,
                p_feat=p.feature,
                p_perm=p.permission,
                p_allowed=p.is_allowed,
            )
            for p in effective_role.permissions
        )

        if not has_perm:
            raise ForbiddenException(
                message=f"Access denied. Missing permission: {module}.{feature}.{permission}",
                details={"required": f"{module}.{feature}.{permission}"}
            )

        return user

    return _check_permission


def require_any_permission(*requirements: tuple[str, str, str]) -> Callable:
    """Allow access when user is admin or holds at least one of the listed (module, feature, permission) tuples."""
    async def _check_any(
        user: User = Depends(get_current_user),
        tenant: Tenant = Depends(get_current_tenant),
        current_office: Optional[Branch] = Depends(get_current_office),
    ) -> User:
        if tenant.status == "SUSPENDED":
            raise ForbiddenException(
                message="Tenant subscription is suspended. Please renew to resume access.",
                details={"error_code": "SUBSCRIPTION_SUSPENDED", "company_code": tenant.company_code},
            )
        if is_admin_user(user):
            return user

        effective_role = get_effective_role(user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            mod, feat, perm = requirements[0]
            raise ForbiddenException(
                message=f"Access denied. Missing permission: {mod}.{feat}.{perm}",
                details={"required": f"{mod}.{feat}.{perm}"},
            )

        has_perm = any(
            _matches_permission(
                req_mod=mod,
                req_feat=feat,
                req_perm=perm,
                p_mod=p.module,
                p_feat=p.feature,
                p_perm=p.permission,
                p_allowed=p.is_allowed,
            )
            for mod, feat, perm in requirements
            for p in effective_role.permissions
        )
        if not has_perm:
            mod, feat, perm = requirements[0]
            raise ForbiddenException(
                message=f"Access denied. Missing permission: {mod}.{feat}.{perm}",
                details={"required": f"{mod}.{feat}.{perm}"},
            )
        return user

    return _check_any


async def check_entitlement_limit(tenant: Tenant, db: AsyncSession, limit_key: str) -> None:
    """
    Enforces numerical plan quotas (monthly LRs, HCs, Vouchers, overall Ledgers, Masters, Vehicles, Users).
    """
    if not tenant.plan or not tenant.plan.entitlements:
        return

    limit_val = None
    for ent in tenant.plan.entitlements:
        if ent.feature_key == limit_key and ent.is_enabled:
            limit_val = ent.limit_value
            break

    if not limit_val or limit_val.lower() in ("unlimited", "infinite", "-1"):
        return

    try:
        max_allowed = int(limit_val)
    except ValueError:
        return

    now = datetime.now(timezone.utc)
    month_start = datetime(now.year, now.month, 1, 0, 0, 0, tzinfo=timezone.utc)

    if limit_key == "max_users":
        count_stmt = select(func.count()).select_from(User).where(User.is_active == True)
        current_count = (await db.execute(count_stmt)).scalar() or 0
        if current_count >= max_allowed:
            raise QuotaExceededException(limit_key="Users", current_limit=str(max_allowed))

    elif limit_key == "max_vehicles":
        from app.tenant_db.models import CompanyVehicle
        count_stmt = select(func.count()).select_from(CompanyVehicle).where(CompanyVehicle.is_active == True)
        current_count = (await db.execute(count_stmt)).scalar() or 0
        if current_count >= max_allowed:
            raise QuotaExceededException(limit_key="Company Vehicles", current_limit=f"{max_allowed} overall")

    elif limit_key == "max_lrs_per_month":
        from app.tenant_db.models import LR
        count_stmt = select(func.count()).select_from(LR).where(LR.created_at >= month_start)
        current_count = (await db.execute(count_stmt)).scalar() or 0
        if current_count >= max_allowed:
            raise QuotaExceededException(limit_key="LRs", current_limit=f"{max_allowed} per month")

    elif limit_key == "max_hire_challans_per_month":
        from app.tenant_db.models import HireChallan
        count_stmt = select(func.count()).select_from(HireChallan).where(HireChallan.created_at >= month_start)
        current_count = (await db.execute(count_stmt)).scalar() or 0
        if current_count >= max_allowed:
            raise QuotaExceededException(limit_key="Hire Challans", current_limit=f"{max_allowed} per month")

    elif limit_key == "max_vouchers_per_month":
        from app.tenant_db.models import Voucher
        count_stmt = select(func.count()).select_from(Voucher).where(Voucher.created_at >= month_start)
        current_count = (await db.execute(count_stmt)).scalar() or 0
        if current_count >= max_allowed:
            raise QuotaExceededException(limit_key="Vouchers & Entries", current_limit=f"{max_allowed} per month")

    elif limit_key == "max_ledgers":
        from app.tenant_db.models import Account
        count_stmt = select(func.count()).select_from(Account).where(Account.is_active == True)
        current_count = (await db.execute(count_stmt)).scalar() or 0
        if current_count >= max_allowed:
            raise QuotaExceededException(limit_key="Ledgers", current_limit=f"{max_allowed} overall")

    elif limit_key == "max_masters":
        from app.tenant_db.models import Consignee, Consigner, Location, Driver, VehicleOwner
        c_cnt = (await db.execute(select(func.count()).select_from(Consignee).where(Consignee.is_active == True))).scalar() or 0
        cn_cnt = (await db.execute(select(func.count()).select_from(Consigner).where(Consigner.is_active == True))).scalar() or 0
        l_cnt = (await db.execute(select(func.count()).select_from(Location).where(Location.is_active == True))).scalar() or 0
        d_cnt = (await db.execute(select(func.count()).select_from(Driver).where(Driver.is_active == True))).scalar() or 0
        vo_cnt = (await db.execute(select(func.count()).select_from(VehicleOwner).where(VehicleOwner.is_active == True))).scalar() or 0
        total_masters = c_cnt + cn_cnt + l_cnt + d_cnt + vo_cnt
        if total_masters >= max_allowed:
            raise QuotaExceededException(limit_key="Master Records", current_limit=f"{max_allowed} overall")

