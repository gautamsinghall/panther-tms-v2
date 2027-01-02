from typing import List, Any, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.auth.dependencies import (
    require_any_permission,
    require_permission,
    check_entitlement_limit,
    get_current_user,
    get_current_office,
    is_admin_user,
    get_effective_role,
    _matches_permission,
    resolve_office_scope,
    resolve_write_office_id,
    ensure_record_office_access,
)
from app.core.cache import cached_tenant_call
from app.core.errors import ForbiddenException
from app.control.models import Tenant
from app.tenant_db.models import User, Branch
from app.modules.misc import schemas, service

router = APIRouter(prefix="/misc", tags=["Misc Masters"])

# ------------------------------------------------------------------------------
# Primary Group Endpoints
# ------------------------------------------------------------------------------
@router.get("/primary-groups", response_model=List[schemas.PrimaryGroupResponse])
async def list_primary_groups(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "primary_group", "view")),
):
    office_id = resolve_office_scope(current_office, current_user)
    items = await service.get_primary_groups(session, office_id=office_id)
    return [schemas.PrimaryGroupResponse.model_validate(i) for i in items]

@router.get("/primary-groups/{item_id}", response_model=schemas.PrimaryGroupResponse)
async def get_primary_group(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "primary_group", "view")),
):
    item = await service.get_primary_group_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    return schemas.PrimaryGroupResponse.model_validate(item)

@router.post("/primary-groups", response_model=schemas.PrimaryGroupResponse, status_code=status.HTTP_201_CREATED)
async def create_primary_group(
    data: schemas.PrimaryGroupCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "primary_group", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_primary_group(session, data, office_id=office_id)
    return schemas.PrimaryGroupResponse.model_validate(item)

@router.put("/primary-groups/{item_id}", response_model=schemas.PrimaryGroupResponse)
async def update_primary_group(
    item_id: int,
    data: schemas.PrimaryGroupUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "primary_group", "edit")),
):
    existing = await service.get_primary_group_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_primary_group(session, item_id, data)
    return schemas.PrimaryGroupResponse.model_validate(item)

@router.delete("/primary-groups/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_primary_group(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "primary_group", "delete")),
):
    existing = await service.get_primary_group_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_primary_group(session, item_id)


# ------------------------------------------------------------------------------
# Group In Primary Endpoints
# ------------------------------------------------------------------------------
@router.get("/groups-in-primary", response_model=List[schemas.GroupInPrimaryResponse])
async def list_groups_in_primary(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "group_in_primary", "view")),
):
    office_id = resolve_office_scope(current_office, current_user)
    items = await service.get_groups_in_primary(session, office_id=office_id)
    result = []
    for i in items:
        resp = schemas.GroupInPrimaryResponse.model_validate(i)
        resp.primary_group_name = i.primary_group.name if i.primary_group else None
        result.append(resp)
    return result

@router.get("/groups-in-primary/{item_id}", response_model=schemas.GroupInPrimaryResponse)
async def get_group_in_primary(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "group_in_primary", "view")),
):
    item = await service.get_group_in_primary_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    resp = schemas.GroupInPrimaryResponse.model_validate(item)
    resp.primary_group_name = item.primary_group.name if item.primary_group else None
    return resp

@router.post("/groups-in-primary", response_model=schemas.GroupInPrimaryResponse, status_code=status.HTTP_201_CREATED)
async def create_group_in_primary(
    data: schemas.GroupInPrimaryCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "group_in_primary", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_group_in_primary(session, data, office_id=office_id)
    resp = schemas.GroupInPrimaryResponse.model_validate(item)
    resp.primary_group_name = item.primary_group.name if item.primary_group else None
    return resp

@router.put("/groups-in-primary/{item_id}", response_model=schemas.GroupInPrimaryResponse)
async def update_group_in_primary(
    item_id: int,
    data: schemas.GroupInPrimaryUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "group_in_primary", "edit")),
):
    existing = await service.get_group_in_primary_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_group_in_primary(session, item_id, data)
    resp = schemas.GroupInPrimaryResponse.model_validate(item)
    resp.primary_group_name = item.primary_group.name if item.primary_group else None
    return resp

@router.delete("/groups-in-primary/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group_in_primary(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "group_in_primary", "delete")),
):
    existing = await service.get_group_in_primary_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_group_in_primary(session, item_id)


# ------------------------------------------------------------------------------
# Subgroup In Group Endpoints
# ------------------------------------------------------------------------------
@router.get("/subgroups", response_model=List[schemas.SubgroupInGroupResponse])
async def list_subgroups(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "subgroup", "view")),
):
    office_id = resolve_office_scope(current_office, current_user)
    items = await service.get_subgroups(session, office_id=office_id)
    result = []
    for i in items:
        resp = schemas.SubgroupInGroupResponse.model_validate(i)
        resp.group_name = i.group.name if i.group else None
        result.append(resp)
    return result

@router.get("/subgroups/{item_id}", response_model=schemas.SubgroupInGroupResponse)
async def get_subgroup(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "subgroup", "view")),
):
    item = await service.get_subgroup_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    resp = schemas.SubgroupInGroupResponse.model_validate(item)
    resp.group_name = item.group.name if item.group else None
    return resp

@router.post("/subgroups", response_model=schemas.SubgroupInGroupResponse, status_code=status.HTTP_201_CREATED)
async def create_subgroup(
    data: schemas.SubgroupInGroupCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "subgroup", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_subgroup(session, data, office_id=office_id)
    resp = schemas.SubgroupInGroupResponse.model_validate(item)
    resp.group_name = item.group.name if item.group else None
    return resp

@router.put("/subgroups/{item_id}", response_model=schemas.SubgroupInGroupResponse)
async def update_subgroup(
    item_id: int,
    data: schemas.SubgroupInGroupUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "subgroup", "edit")),
):
    existing = await service.get_subgroup_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_subgroup(session, item_id, data)
    resp = schemas.SubgroupInGroupResponse.model_validate(item)
    resp.group_name = item.group.name if item.group else None
    return resp

@router.delete("/subgroups/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subgroup(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "subgroup", "delete")),
):
    existing = await service.get_subgroup_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_subgroup(session, item_id)


# ------------------------------------------------------------------------------
# Account Endpoints
# ------------------------------------------------------------------------------
@router.get("/accounts", response_model=List[schemas.AccountResponse])
async def list_accounts(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: User = Depends(require_any_permission(("misc", "account", "view"), ("accounts", "*", "view"), ("fleet", "*", "view"))),
):
    office_id = resolve_office_scope(current_office, current_user)
    async def _load_accs():
        items = await service.get_accounts(session, office_id=office_id)
        result = []
        for i in items:
            resp = schemas.AccountResponse.model_validate(i)
            resp.group_name = i.group.name if i.group else None
            resp.group_code = i.group.code if i.group else None
            resp.primary_group_code = (
                i.group.primary_group.code if (i.group and i.group.primary_group) else None
            )
            resp.subgroup_name = i.subgroup.name if i.subgroup else None
            result.append(resp)
        return result

    return await cached_tenant_call(
        session,
        f"misc:accs:{office_id if office_id is not None else 'all'}",
        60,
        _load_accs,
    )

@router.get("/accounts/{item_id}", response_model=schemas.AccountResponse)
async def get_account(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: User = Depends(require_any_permission(("misc", "account", "view"), ("accounts", "*", "view"), ("fleet", "*", "view"))),
):
    item = await service.get_account_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    resp = schemas.AccountResponse.model_validate(item)
    resp.group_name = item.group.name if item.group else None
    resp.subgroup_name = item.subgroup.name if item.subgroup else None
    return resp

@router.post("/accounts", response_model=schemas.AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    data: schemas.AccountCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "account", "create")),
):
    await check_entitlement_limit(tenant, session, "max_ledgers")
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_account(session, data, office_id=office_id)
    resp = schemas.AccountResponse.model_validate(item)
    resp.group_name = item.group.name if item.group else None
    resp.subgroup_name = item.subgroup.name if item.subgroup else None
    return resp

@router.put("/accounts/{item_id}", response_model=schemas.AccountResponse)
async def update_account(
    item_id: int,
    data: schemas.AccountUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "account", "edit")),
):
    existing = await service.get_account_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_account(session, item_id, data)
    resp = schemas.AccountResponse.model_validate(item)
    resp.group_name = item.group.name if item.group else None
    resp.subgroup_name = item.subgroup.name if item.subgroup else None
    return resp

@router.delete("/accounts/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "account", "delete")),
):
    existing = await service.get_account_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_account(session, item_id)


# ------------------------------------------------------------------------------
# Employee Master Endpoints
# ------------------------------------------------------------------------------
def _format_employee_response(item: Any) -> schemas.EmployeeMasterResponse:
    resp = schemas.EmployeeMasterResponse.model_validate(item)
    if getattr(item, "imprest_account", None):
        resp.imprest_account_name = item.imprest_account.name
        resp.imprest_account_code = item.imprest_account.code
    resp.current_imprest_balance = getattr(item, "current_imprest_balance", Decimal("0.00"))
    resp.imprest_balance_type = getattr(item, "imprest_balance_type", "NIL")
    return resp

@router.get("/employees", response_model=List[schemas.EmployeeMasterResponse])
async def list_employees(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: User = Depends(require_any_permission(("misc", "employee_master", "view"), ("employee_management", "*", "view"), ("accounts", "*", "view"), ("fleet", "*", "view"))),
):
    office_id = resolve_office_scope(current_office, current_user)
    items = await service.get_employees(session, office_id=office_id)
    return [_format_employee_response(i) for i in items]

@router.get("/employees/{item_id}", response_model=schemas.EmployeeMasterResponse)
async def get_employee(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: User = Depends(require_any_permission(("misc", "employee_master", "view"), ("employee_management", "*", "view"), ("accounts", "*", "view"), ("fleet", "*", "view"))),
):
    item = await service.get_employee_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    return _format_employee_response(item)

@router.post("/employees", response_model=schemas.EmployeeMasterResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
    data: schemas.EmployeeMasterCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "employee_master", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_employee(session, data, office_id=office_id)
    return _format_employee_response(item)

@router.put("/employees/{item_id}", response_model=schemas.EmployeeMasterResponse)
async def update_employee(
    item_id: int,
    data: schemas.EmployeeMasterUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "employee_master", "edit")),
):
    existing = await service.get_employee_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_employee(session, item_id, data)
    return _format_employee_response(item)

@router.post("/employees/{item_id}/activate-imprest", response_model=schemas.EmployeeMasterResponse)
async def activate_employee_imprest_endpoint(
    item_id: int,
    data: schemas.EmployeeImprestActivationRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "employee_master", "edit")),
):
    existing = await service.get_employee_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.activate_employee_imprest(
        session,
        item_id,
        imprest_limit=data.imprest_limit,
        opening_balance=data.opening_balance,
        opening_balance_type=data.opening_balance_type,
    )
    return _format_employee_response(item)

@router.post("/employees/{item_id}/deactivate-imprest", response_model=schemas.EmployeeMasterResponse)
async def deactivate_employee_imprest_endpoint(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "employee_master", "edit")),
):
    existing = await service.get_employee_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.deactivate_employee_imprest(session, item_id)
    return _format_employee_response(item)

@router.delete("/employees/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "employee_master", "delete")),
):
    existing = await service.get_employee_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_employee(session, item_id)


# ------------------------------------------------------------------------------
# Charge Head Endpoints
# ------------------------------------------------------------------------------
def _format_charge_head(item: Any) -> schemas.ChargeHeadResponse:
    resp = schemas.ChargeHeadResponse.model_validate(item)
    resp.tax_category_name = item.tax_category.name if item.tax_category else None
    resp.account_name = item.account.name if getattr(item, "account", None) else None
    resp.account_code = item.account.code if getattr(item, "account", None) else None
    return resp


@router.get("/charge-heads", response_model=List[schemas.ChargeHeadResponse])
async def list_charge_heads(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
):
    if not is_admin_user(current_user):
        effective_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException("Access denied to misc.charge_head.view")
        has_perm = any(
            _matches_permission("misc", "charge_head", "view", p.module, p.feature, p.permission, p.is_allowed)
            or _matches_permission("accounts", "*", "view", p.module, p.feature, p.permission, p.is_allowed)
            or _matches_permission("transport", "*", "view", p.module, p.feature, p.permission, p.is_allowed)
            for p in effective_role.permissions
        )
        if not has_perm:
            raise ForbiddenException("Access denied. Missing permission: misc.charge_head.view")

    office_id = resolve_office_scope(current_office, current_user)
    items = await service.get_charge_heads(session, office_id=office_id)
    return [_format_charge_head(i) for i in items]

@router.post("/charge-heads/sync-defaults", response_model=List[schemas.ChargeHeadResponse])
async def sync_default_charge_heads_endpoint(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "charge_head", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    items = await service.ensure_default_charge_heads(session, office_id=office_id, auto_commit=True, sync_missing=True)
    return [_format_charge_head(i) for i in items]

@router.get("/charge-heads/{item_id}", response_model=schemas.ChargeHeadResponse)
async def get_charge_head(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "charge_head", "view")),
):
    item = await service.get_charge_head_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    return _format_charge_head(item)

@router.post("/charge-heads", response_model=schemas.ChargeHeadResponse, status_code=status.HTTP_201_CREATED)
async def create_charge_head(
    data: schemas.ChargeHeadCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "charge_head", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_charge_head(session, data, office_id=office_id)
    return _format_charge_head(item)

@router.put("/charge-heads/{item_id}", response_model=schemas.ChargeHeadResponse)
async def update_charge_head(
    item_id: int,
    data: schemas.ChargeHeadUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "charge_head", "edit")),
):
    existing = await service.get_charge_head_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_charge_head(session, item_id, data)
    return _format_charge_head(item)

@router.delete("/charge-heads/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_charge_head(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "charge_head", "delete")),
):
    existing = await service.get_charge_head_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_charge_head(session, item_id)


# ------------------------------------------------------------------------------
# Tax Category Endpoints
# ------------------------------------------------------------------------------
@router.get("/tax-categories", response_model=List[schemas.TaxCategoryResponse])
async def list_tax_categories(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
):
    office_id = resolve_office_scope(current_office, current_user)
    items = await service.get_tax_categories(session, office_id=office_id)
    return [schemas.TaxCategoryResponse.model_validate(i) for i in items]

@router.get("/tax-categories/{item_id}", response_model=schemas.TaxCategoryResponse)
async def get_tax_category(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "tax_category", "view")),
):
    item = await service.get_tax_category_by_id(session, item_id)
    ensure_record_office_access(item.issuing_office_id, current_office, current_user)
    return schemas.TaxCategoryResponse.model_validate(item)

@router.post("/tax-categories", response_model=schemas.TaxCategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_tax_category(
    data: schemas.TaxCategoryCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "tax_category", "create")),
):
    office_id = resolve_write_office_id(current_office, None, current_user)
    item = await service.create_tax_category(session, data, office_id=office_id)
    return schemas.TaxCategoryResponse.model_validate(item)

@router.put("/tax-categories/{item_id}", response_model=schemas.TaxCategoryResponse)
async def update_tax_category(
    item_id: int,
    data: schemas.TaxCategoryUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "tax_category", "edit")),
):
    existing = await service.get_tax_category_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    item = await service.update_tax_category(session, item_id, data)
    return schemas.TaxCategoryResponse.model_validate(item)

@router.delete("/tax-categories/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tax_category(
    item_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "tax_category", "delete")),
):
    existing = await service.get_tax_category_by_id(session, item_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    await service.delete_tax_category(session, item_id)


# ------------------------------------------------------------------------------
# Tally Prime & Indian Accounting Chart of Accounts Synchronization
# ------------------------------------------------------------------------------
@router.post("/seed-default-groups", summary="Seed / Synchronize Indian Accounting & Tally Prime Default Groups")
async def seed_default_chart_of_accounts_endpoint(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: bool = Depends(require_permission("misc", "primary_group", "create")),
):
    from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts
    office_id = resolve_write_office_id(current_office, None, current_user)
    return await seed_indian_accounting_chart_of_accounts(session, office_id=office_id)

