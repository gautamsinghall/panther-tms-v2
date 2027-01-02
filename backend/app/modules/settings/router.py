from typing import List, Optional, Union
from datetime import date
from fastapi import APIRouter, Depends, status, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.auth.dependencies import (
    require_any_permission,
    require_permission,
    get_current_company_admin,
    check_entitlement_limit,
    get_current_office,
    resolve_office_scope,
    resolve_write_office_id,
    ensure_record_office_access,
    is_admin_user,
)
from app.core.errors import ForbiddenException
from app.control.models import Tenant
from app.tenant_db.models import User, Branch, SeriesMaster, StaffEmailRecipient
from app.modules.settings.schemas import (
    RoleCreate, RoleUpdate, RoleResponse, ModuleSchema,
    UserCreate, UserUpdate, UserListItem, AssignedOfficeInfo, PermissionItem,
    SeriesCategoryCreate, SeriesCategoryUpdate, SeriesCategoryResponse,
    SeriesMasterCreate, SeriesMasterUpdate, SeriesMasterResponse, SeriesCheckResponse,
    AdminSettingItem, AdminSettingsBulkUpdate, AdminSettingResponse, UserActivityResponse,
    ActivityStatsResponse, ActivityFiltersResponse,
    EmailSettingUpdate, EmailSettingResponse, EmailTestRequest, EmailTestResponse,
    StaffRecipientCreate, StaffRecipientUpdate, StaffRecipientResponse
)
from app.modules.settings import service
from app.auth.navigation import get_permissions_schema


router = APIRouter(prefix="/settings", tags=["Settings & RBAC"])

def map_user_to_list_item(u: User, all_branches: Optional[List[Branch]] = None) -> UserListItem:
    is_admin = (u.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER")
    if is_admin and all_branches:
        def_id = next((a.office_id for a in (u.office_assignments or []) if a.is_default), (all_branches[0].id if all_branches else None))
        assigned_offices = [
            AssignedOfficeInfo(
                office_id=b.id,
                office_code=b.code,
                office_name=b.name,
                is_default=(b.id == def_id),
            )
            for b in all_branches
        ]
    else:
        assigned_offices = [
            AssignedOfficeInfo(
                office_id=a.office.id,
                office_code=a.office.code,
                office_name=a.office.name,
                is_default=a.is_default,
            )
            for a in (u.office_assignments or [])
            if a.office
        ]
        def_id = next((a.office_id for a in (u.office_assignments or []) if a.is_default), (assigned_offices[0].office_id if assigned_offices else None))

    return UserListItem(
        id=u.id,
        email=u.email,
        full_name=u.full_name,
        role=u.role,
        role_id=u.role_id,
        role_name=u.custom_role.name if u.custom_role else ("Company Admin" if is_admin else None),
        is_active=u.is_active,
        created_at=u.created_at,
        updated_at=u.updated_at,
        assigned_offices=assigned_offices,
        default_office_id=def_id,
    )

# --- Roles Management Endpoints ---

@router.get(
    "/roles",
    response_model=List[RoleResponse],
    summary="List all tenant roles and permissions"
)
async def list_roles(
    current_user: User = Depends(require_permission("settings", "roles", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    roles = await service.get_all_roles(db)
    result = []
    for r in roles:
        result.append(
            RoleResponse(
                id=r.id,
                name=r.name,
                description=r.description,
                is_system=r.is_system,
                created_at=r.created_at,
                updated_at=r.updated_at,
                permissions=[
                    PermissionItem(
                        module=p.module,
                        feature=p.feature,
                        permission=p.permission,
                        is_allowed=p.is_allowed,
                    )
                    for p in (r.permissions or [])
                ],
            )
        )
    return result

@router.get(
    "/roles/permissions-schema",
    response_model=List[ModuleSchema],
    summary="Get dynamic permissions matrix schema derived directly from navigation modules"
)
async def get_permissions_schema_endpoint(
    current_user: User = Depends(require_permission("settings", "roles", "view")),
):
    return get_permissions_schema()

@router.post(
    "/roles",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a custom role with permissions"
)
async def create_role(
    data: RoleCreate,
    current_user: User = Depends(require_permission("settings", "roles", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    role = await service.create_new_role(db, data)
    await service.log_user_activity(
        db, current_user, "ROLE_CREATED", "settings", "role", str(role.id), f"Created role '{role.name}'",
        entity_identifier=role.name,
        details_json={"name": role.name, "description": role.description}
    )
    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        is_system=role.is_system,
        created_at=role.created_at,
        updated_at=role.updated_at,
        permissions=[
            PermissionItem(
                module=p.module,
                feature=p.feature,
                permission=p.permission,
                is_allowed=p.is_allowed,
            )
            for p in (role.permissions or [])
        ],
    )

@router.put(
    "/roles/{role_id}",
    response_model=RoleResponse,
    summary="Update an existing role and permissions"
)
async def update_role(
    role_id: int,
    data: RoleUpdate,
    current_user: User = Depends(require_permission("settings", "roles", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    role = await service.update_existing_role(db, role_id, data)
    await service.log_user_activity(
        db, current_user, "ROLE_UPDATED", "settings", "role", str(role.id), f"Updated role '{role.name}'",
        entity_identifier=role.name,
        details_json={"name": role.name}
    )
    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        is_system=role.is_system,
        created_at=role.created_at,
        updated_at=role.updated_at,
        permissions=[
            PermissionItem(
                module=p.module,
                feature=p.feature,
                permission=p.permission,
                is_allowed=p.is_allowed,
            )
            for p in (role.permissions or [])
        ],
    )

@router.delete(
    "/roles/{role_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a custom role"
)
async def delete_role(
    role_id: int,
    current_user: User = Depends(require_permission("settings", "roles", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    await service.delete_existing_role(db, role_id)
    await service.log_user_activity(
        db, current_user, "ROLE_DELETED", "settings", "role", str(role_id), f"Deleted role ID {role_id}",
        entity_identifier=f"Role #{role_id}"
    )
    return {"message": "Role deleted successfully."}

# --- Users / Employees Management Endpoints ---

@router.get(
    "/users",
    response_model=List[UserListItem],
    summary="List all tenant users"
)
async def list_users(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "users", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    branches = (await db.execute(select(Branch).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.name))).scalars().all()
    users = await service.get_all_users(db)
    if not is_admin_user(current_user) and current_office is not None:
        users = [
            u for u in users
            if any(oa.office_id == current_office.id for oa in (u.office_assignments or []))
        ]
    return [map_user_to_list_item(u, all_branches=branches) for u in users]

@router.post(
    "/users",
    response_model=UserListItem,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new employee user"
)
async def create_user(
    data: UserCreate,
    current_user: User = Depends(require_permission("settings", "users", "create")),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    # Enforce plan entitlement quota on max users
    await check_entitlement_limit(tenant, db, "max_users")
    user = await service.create_new_user(db, data)
    await service.log_user_activity(
        db=db,
        user=current_user,
        action="USER_CREATED",
        module="settings",
        entity_type="user",
        entity_id=str(user.id),
        details=f"Created user {user.email} ({user.role})"
    )
    branches = (await db.execute(select(Branch).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.name))).scalars().all()
    return map_user_to_list_item(user, all_branches=branches)

@router.put(
    "/users/{user_id}",
    response_model=UserListItem,
    summary="Update an employee user"
)
async def update_user(
    user_id: int,
    data: UserUpdate,
    current_user: User = Depends(require_permission("settings", "users", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    user = await service.update_existing_user(db, user_id, data, current_user=current_user)
    await service.log_user_activity(
        db=db,
        user=current_user,
        action="USER_UPDATED",
        module="settings",
        entity_type="user",
        entity_id=str(user.id),
        entity_identifier=user.email,
        details=f"Updated user {user.email} ({user.role})"
    )
    branches = (await db.execute(select(Branch).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.name))).scalars().all()
    return map_user_to_list_item(user, all_branches=branches)


# --- Series Categories Endpoints ---

@router.get(
    "/series-categories",
    response_model=List[SeriesCategoryResponse],
    summary="List all document series categories"
)
async def list_series_categories(
    current_user: User = Depends(require_permission("settings", "series_master", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.get_all_series_categories(db)

@router.post(
    "/series-categories",
    response_model=SeriesCategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new document series category"
)
async def create_series_category(
    data: SeriesCategoryCreate,
    current_user: User = Depends(require_permission("settings", "series_master", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    cat = await service.create_series_category(db, data)
    await service.log_user_activity(db, current_user, "SERIES_CAT_CREATED", "settings", "series_category", str(cat.id), f"Created {cat.code}")
    return cat

@router.put(
    "/series-categories/{cat_id}",
    response_model=SeriesCategoryResponse,
    summary="Update a document series category"
)
async def update_series_category(
    cat_id: int,
    data: SeriesCategoryUpdate,
    current_user: User = Depends(require_permission("settings", "series_master", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    cat = await service.update_series_category(db, cat_id, data)
    await service.log_user_activity(
        db, current_user, "SERIES_CAT_UPDATED", "settings", "series_category", str(cat.id), f"Updated series category {cat.code}",
        entity_identifier=cat.code
    )
    return cat

@router.delete(
    "/series-categories/{cat_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document series category"
)
async def delete_series_category(
    cat_id: int,
    current_user: User = Depends(require_permission("settings", "series_master", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    await service.delete_series_category(db, cat_id)
    await service.log_user_activity(
        db, current_user, "SERIES_CAT_DELETED", "settings", "series_category", str(cat_id), f"Deleted series category ID {cat_id}",
        entity_identifier=f"Category #{cat_id}"
    )

# --- Series Masters Endpoints ---

@router.get(
    "/series",
    response_model=List[SeriesMasterResponse],
    summary="List all document series numbering masters"
)
async def list_series_masters(
    request: Request,
    office_id: Optional[int] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_any_permission(("settings", "series_master", "view"), ("accounts", "*", "view"), ("transport", "*", "view"), ("fleet", "*", "view"))),
    db: AsyncSession = Depends(get_tenant_db),
):
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None:
        ensure_record_office_access(office_id, current_office, current_user)
        effective_office_id = office_id
    else:
        effective_office_id = scoped_office_id
    return await service.get_all_series_masters(
        db,
        office_id=effective_office_id,
        company_code=getattr(request.state, "company_code", None),
    )

@router.post(
    "/series",
    response_model=SeriesMasterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new document numbering series"
)
async def create_series_master(
    data: SeriesMasterCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "series_master", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    data.issuing_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    series = await service.create_series_master(db, data)
    await service.log_user_activity(
        db, current_user, "SERIES_CREATED", "settings", "series_master", str(series["id"]),
        f"Created series {series['prefix']} ({series['document_type']})",
        entity_identifier=series.get("series_name") or series.get("prefix"),
        office_id=series.get("issuing_office_id"),
        office_name=series.get("issuing_office_name"),
    )
    return series

@router.put(
    "/series/{series_id}",
    response_model=SeriesMasterResponse,
    summary="Update a document numbering series"
)
async def update_series_master(
    series_id: int,
    data: SeriesMasterUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "series_master", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(SeriesMaster, series_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    series = await service.update_series_master(db, series_id, data)
    await service.log_user_activity(
        db, current_user, "SERIES_UPDATED", "settings", "series_master", str(series["id"]),
        f"Updated series {series.get('prefix', '')} ({series.get('document_type', '')})",
        entity_identifier=series.get("series_name") or series.get("prefix"),
        office_id=series.get("issuing_office_id"),
        office_name=series.get("issuing_office_name")
    )
    return series

@router.delete(
    "/series/{series_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document numbering series"
)
async def delete_series_master(
    series_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "series_master", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(SeriesMaster, series_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    del_office_id = existing.issuing_office_id if existing else None
    await service.delete_series_master(db, series_id)
    await service.log_user_activity(
        db, current_user, "SERIES_DELETED", "settings", "series_master", str(series_id), f"Deleted series ID {series_id}",
        entity_identifier=f"Series #{series_id}",
        office_id=del_office_id,
    )

@router.post(
    "/series/initialize",
    summary="Initialize default voucher series across Panther TMS"
)
async def initialize_standard_series(
    request: Request,
    office_id: Optional[int] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "series_master", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_write_office_id(current_office, office_id, current_user)
    created = await service.initialize_all_standard_series(
        db,
        office_id=target_office_id,
        company_code=getattr(request.state, "company_code", None),
    )
    return {"message": f"Successfully ensured all standard document series are configured.", "initialized_count": len(created), "series": created}

@router.post(
    "/series/import-template",
    summary="Import default template for all 17 automatic vouchers for an issuing office"
)
async def import_default_series_template(
    request: Request,
    office_id: Optional[int] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "series_master", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_write_office_id(current_office, office_id, current_user)
    created = await service.initialize_all_standard_series(
        db,
        office_id=target_office_id,
        company_code=getattr(request.state, "company_code", None),
    )
    return {
        "message": f"Successfully imported default series templates ({len(created)} vouchers configured).",
        "initialized_count": len(created),
        "series": created,
    }

@router.get(
    "/series/check/{document_type}",
    response_model=SeriesCheckResponse,
    summary="Check status and get next sequence for a voucher document type"
)
async def check_series(
    request: Request,
    document_type: str,
    office_id: Optional[int] = Query(None),
    series_id: Optional[int] = Query(None),
    voucher_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_any_permission(("settings", "series_master", "view"), ("accounts", "*", "view"), ("transport", "*", "view"), ("fleet", "*", "view"))),
    db: AsyncSession = Depends(get_tenant_db),
):
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None:
        ensure_record_office_access(office_id, current_office, current_user)
        target_office_id = office_id
    else:
        target_office_id = scoped_office_id
    return await service.check_series_status(
        db,
        document_type,
        office_id=target_office_id,
        series_id=series_id,
        company_code=getattr(request.state, "company_code", None),
        voucher_date=voucher_date,
    )

@router.get(
    "/series/manual-ranges/{document_type}",
    summary="Get all configured manual series ranges and unused available voucher numbers for a document type"
)
async def get_manual_series_ranges(
    document_type: str,
    office_id: Optional[int] = Query(None),
    voucher_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_any_permission(("settings", "series_master", "view"), ("accounts", "*", "view"), ("transport", "*", "view"), ("fleet", "*", "view"))),
    db: AsyncSession = Depends(get_tenant_db),
):
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None:
        ensure_record_office_access(office_id, current_office, current_user)
        target_office_id = office_id
    else:
        target_office_id = scoped_office_id
    return await service.get_manual_series_ranges(db, document_type, office_id=target_office_id, voucher_date=voucher_date)

@router.post(
    "/series/{series_id}/set-default",
    summary="Set this series range as the current active/default series"
)
async def set_default_series(
    series_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "series_master", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(SeriesMaster, series_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    res = await service.set_default_series(db, series_id)
    await service.log_user_activity(
        db, current_user, "SERIES_DEFAULT_SET", "settings", "series_master", str(series_id), f"Set series ID {series_id} as default",
        entity_identifier=f"Series #{series_id}",
        office_id=existing.issuing_office_id if existing else None,
    )
    return res


# --- Admin Settings Endpoints ---

@router.get(
    "/admin-settings",
    response_model=List[AdminSettingResponse],
    summary="List all operational admin settings"
)
async def list_admin_settings(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "admin_setting", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_admin_settings(db, office_id=office_id)

@router.post(
    "/admin-settings",
    response_model=List[AdminSettingResponse],
    summary="Create or update operational admin settings"
)
@router.put(
    "/admin-settings",
    response_model=List[AdminSettingResponse],
    summary="Bulk update operational admin settings"
)
async def update_admin_settings(
    data: Union[AdminSettingsBulkUpdate, AdminSettingItem],
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "admin_setting", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    if isinstance(data, AdminSettingItem):
        items = [data]
    else:
        items = data.settings
    office_id = resolve_write_office_id(current_office, None, current_user)
    updated = await service.update_admin_settings(db, items, office_id=office_id)
    await service.log_user_activity(db, current_user, "ADMIN_SETTINGS_UPDATED", "settings", "admin_setting", "bulk", f"Updated {len(items)} settings", office_id=office_id)
    return updated


# --- User Activity (Audit Log) Endpoints ---

@router.get(
    "/activity",
    response_model=List[UserActivityResponse],
    summary="List user activity audit logs"
)
async def list_activity_logs(
    request: Request,
    response: Response,
    limit: int = 100,
    offset: int = 0,
    office_id: Optional[str] = Query(None),
    module: Optional[str] = Query(None),
    user_email: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    entity_type: Optional[str] = Query(None),
    entity_identifier: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    current_user: User = Depends(require_permission("settings", "activity", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    header_office = request.headers.get("X-Office-ID")
    records, total_count = await service.get_activity_logs(
        db,
        current_user=current_user,
        office_id=office_id,
        header_office_id=header_office,
        limit=limit,
        offset=offset,
        module=module,
        user_email=user_email,
        action=action,
        entity_type=entity_type,
        entity_identifier=entity_identifier,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )
    response.headers["X-Total-Count"] = str(total_count)
    return records


@router.get(
    "/activity/stats",
    response_model=ActivityStatsResponse,
    summary="Get user activity audit summary statistics"
)
async def get_activity_stats(
    request: Request,
    office_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("settings", "activity", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    header_office = request.headers.get("X-Office-ID")
    return await service.get_activity_stats_service(
        db,
        current_user=current_user,
        office_id=office_id,
        header_office_id=header_office,
    )


@router.get(
    "/activity/filters",
    response_model=ActivityFiltersResponse,
    summary="Get available filter options for activity logs"
)
async def get_activity_filters(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "activity", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_activity_filters_service(db, current_user=current_user, office_id=office_id)


# ==========================================================================
# Email Settings & Staff Notification Recipients Endpoints
# ==========================================================================

@router.get(
    "/email-settings",
    response_model=EmailSettingResponse,
    summary="Get tenant outbound email gateway configuration"
)
async def get_email_settings(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    row = await service.get_email_setting(db, office_id=office_id)
    return EmailSettingResponse.from_orm_model(row)


@router.put(
    "/email-settings",
    response_model=EmailSettingResponse,
    summary="Update tenant outbound email gateway configuration"
)
async def update_email_settings(
    data: EmailSettingUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    row = await service.update_email_setting(db, data, office_id=office_id)
    return EmailSettingResponse.from_orm_model(row)


@router.post(
    "/email-settings/test",
    response_model=EmailTestResponse,
    summary="Send a test email to verify SMTP gateway connection"
)
async def test_email_gateway(
    data: EmailTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    success, message = await service.send_test_email_service(db, data, office_id=office_id)
    if not success:
        return EmailTestResponse(success=False, message=message)
    return EmailTestResponse(success=True, message=message)


@router.get(
    "/email-recipients",
    response_model=List[StaffRecipientResponse],
    summary="List all staff notification recipients"
)
async def list_staff_recipients(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.list_staff_recipients(db, office_id=office_id)


@router.post(
    "/email-recipients",
    response_model=StaffRecipientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new staff email recipient for alert routing"
)
async def create_staff_recipient(
    data: StaffRecipientCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    return await service.create_staff_recipient(db, data, office_id=office_id)


@router.put(
    "/email-recipients/{recipient_id}",
    response_model=StaffRecipientResponse,
    summary="Update a staff email recipient"
)
async def update_staff_recipient(
    recipient_id: int,
    data: StaffRecipientUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(StaffEmailRecipient, recipient_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    return await service.update_staff_recipient(db, recipient_id, data)


@router.delete(
    "/email-recipients/{recipient_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a staff email recipient"
)
async def delete_staff_recipient(
    recipient_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("settings", "email_settings", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await db.get(StaffEmailRecipient, recipient_id)
    if existing:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_staff_recipient(db, recipient_id)
    return {"message": "Staff email recipient removed successfully."}



