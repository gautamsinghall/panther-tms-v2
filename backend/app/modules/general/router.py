from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.auth.dependencies import (
    require_permission,
    check_entitlement_limit,
    get_current_user,
    get_current_office,
    resolve_office_scope,
    resolve_write_office_id,
    ensure_record_office_access,
)
from app.core.cache import cached_tenant_call
from app.control.models import Tenant
from app.tenant_db.models import User, Branch, Location
from app.modules.general import schemas, service
from app.services.activity_logger import log_activity

router = APIRouter(prefix="/general", tags=["General (Master Data)"])

# ==============================================================================
# 0. Billing Client
# ==============================================================================
@router.get("/billing-clients", response_model=List[schemas.BillingClientResponse], summary="List all billing clients")
async def list_billing_clients(
    current_user: User = Depends(require_permission("general", "billing_client", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"gen:bc:{target_office_id if target_office_id is not None else 'all'}",
        60,
        lambda: service.list_billing_clients(db, office_id=target_office_id, include_unassigned=False),
        schema=schemas.BillingClientResponse,
    )

@router.post("/billing-clients", response_model=schemas.BillingClientResponse, status_code=status.HTTP_201_CREATED, summary="Create a billing client")
async def create_billing_client(
    data: schemas.BillingClientCreate,
    current_user: User = Depends(require_permission("general", "billing_client", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    client = await service.create_billing_client(db, data, office_id=office_id)
    resp = schemas.BillingClientResponse.model_validate(client)
    await log_activity(
        db=db,
        user=current_user,
        action="CLIENT_CREATED",
        module="general",
        entity_type="BillingClient",
        entity_id=str(client.id),
        entity_identifier=client.name,
        office_id=office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={"name": client.name, "city": client.city, "gstin": client.gstin},
    )
    return resp

@router.get("/billing-clients/{id}", response_model=schemas.BillingClientResponse, summary="Get billing client by ID")
async def get_billing_client(
    id: int,
    current_user: User = Depends(require_permission("general", "billing_client", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    client = await service.get_billing_client(db, id)
    ensure_record_office_access(client.issuing_office_id, current_office, current_user)
    return schemas.BillingClientResponse.model_validate(client)

@router.put("/billing-clients/{id}", response_model=schemas.BillingClientResponse, summary="Update billing client")
async def update_billing_client(
    id: int,
    data: schemas.BillingClientUpdate,
    current_user: User = Depends(require_permission("general", "billing_client", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_billing_client(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    client = await service.update_billing_client(db, id, data)
    resp = schemas.BillingClientResponse.model_validate(client)
    await log_activity(
        db=db,
        user=current_user,
        action="CLIENT_UPDATED",
        module="general",
        entity_type="BillingClient",
        entity_id=str(client.id),
        entity_identifier=client.name,
        details_json=data.model_dump(mode="json", exclude_unset=True),
    )
    return resp


@router.delete("/billing-clients/{id}", response_model=schemas.BillingClientResponse, summary="Deactivate billing client")
async def delete_billing_client(
    id: int,
    current_user: User = Depends(require_permission("general", "billing_client", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_billing_client(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    client = await service.delete_billing_client(db, id)
    resp = schemas.BillingClientResponse.model_validate(client)
    await log_activity(
        db=db,
        user=current_user,
        action="CLIENT_DEACTIVATED",
        module="general",
        entity_type="BillingClient",
        entity_id=str(id),
        entity_identifier=getattr(client, "name", str(id)),
        details=f"Deactivated billing client {getattr(client, 'name', id)}",
    )
    return resp

# ==============================================================================
# 1. Consignee
# ==============================================================================
@router.get("/consignees", response_model=List[schemas.ConsigneeResponse], summary="List all consignees")
async def list_consignees(
    current_user: User = Depends(require_permission("general", "consignee", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"gen:cne:{target_office_id if target_office_id is not None else 'all'}",
        60,
        lambda: service.list_consignees(db, office_id=target_office_id, include_unassigned=False),
        schema=schemas.ConsigneeResponse,
    )

@router.post("/consignees", response_model=schemas.ConsigneeResponse, status_code=status.HTTP_201_CREATED, summary="Create a consignee")
async def create_consignee(
    data: schemas.ConsigneeCreate,
    current_user: User = Depends(require_permission("general", "consignee", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    consignee = await service.create_consignee(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="CONSIGNEE_CREATED",
        module="general",
        entity_type="Consignee",
        entity_id=str(consignee.id),
        entity_identifier=consignee.name,
        office_id=office_id,
        details_json=data.model_dump(exclude_unset=True),
    )
    return consignee

@router.get("/consignees/{id}", response_model=schemas.ConsigneeResponse, summary="Get consignee by ID")
async def get_consignee(
    id: int,
    current_user: User = Depends(require_permission("general", "consignee", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    entity = await service.get_consignee(db, id)
    ensure_record_office_access(entity.issuing_office_id, current_office, current_user)
    return entity

@router.put("/consignees/{id}", response_model=schemas.ConsigneeResponse, summary="Update consignee")
async def update_consignee(
    id: int,
    data: schemas.ConsigneeUpdate,
    current_user: User = Depends(require_permission("general", "consignee", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_consignee(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    consignee = await service.update_consignee(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="CONSIGNEE_UPDATED",
        module="general",
        entity_type="Consignee",
        entity_id=str(consignee.id),
        entity_identifier=consignee.name,
        details_json=data.model_dump(exclude_unset=True),
    )
    return consignee

@router.delete("/consignees/{id}", response_model=schemas.ConsigneeResponse, summary="Deactivate consignee")
async def delete_consignee(
    id: int,
    current_user: User = Depends(require_permission("general", "consignee", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_consignee(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    consignee = await service.delete_consignee(db, id)
    await log_activity(
        db=db,
        user=current_user,
        action="CONSIGNEE_DEACTIVATED",
        module="general",
        entity_type="Consignee",
        entity_id=str(id),
        entity_identifier=getattr(consignee, "name", str(id)),
        details=f"Deactivated consignee {getattr(consignee, 'name', id)}",
    )
    return consignee

# ==============================================================================
# 2. Consigner
# ==============================================================================
@router.get("/consigners", response_model=List[schemas.ConsignerResponse], summary="List all consigners")
async def list_consigners(
    current_user: User = Depends(require_permission("general", "consigner", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"gen:cng:{target_office_id if target_office_id is not None else 'all'}",
        60,
        lambda: service.list_consigners(db, office_id=target_office_id, include_unassigned=False),
        schema=schemas.ConsignerResponse,
    )

@router.post("/consigners", response_model=schemas.ConsignerResponse, status_code=status.HTTP_201_CREATED, summary="Create a consigner")
async def create_consigner(
    data: schemas.ConsignerCreate,
    current_user: User = Depends(require_permission("general", "consigner", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    consigner = await service.create_consigner(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="CONSIGNER_CREATED",
        module="general",
        entity_type="Consigner",
        entity_id=str(consigner.id),
        entity_identifier=consigner.name,
        office_id=office_id,
        details_json=data.model_dump(exclude_unset=True),
    )
    return consigner

@router.get("/consigners/{id}", response_model=schemas.ConsignerResponse, summary="Get consigner by ID")
async def get_consigner(
    id: int,
    current_user: User = Depends(require_permission("general", "consigner", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    entity = await service.get_consigner(db, id)
    ensure_record_office_access(entity.issuing_office_id, current_office, current_user)
    return entity

@router.put("/consigners/{id}", response_model=schemas.ConsignerResponse, summary="Update consigner")
async def update_consigner(
    id: int,
    data: schemas.ConsignerUpdate,
    current_user: User = Depends(require_permission("general", "consigner", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_consigner(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    consigner = await service.update_consigner(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="CONSIGNER_UPDATED",
        module="general",
        entity_type="Consigner",
        entity_id=str(consigner.id),
        entity_identifier=consigner.name,
        details_json=data.model_dump(exclude_unset=True),
    )
    return consigner

@router.delete("/consigners/{id}", response_model=schemas.ConsignerResponse, summary="Deactivate consigner")
async def delete_consigner(
    id: int,
    current_user: User = Depends(require_permission("general", "consigner", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_consigner(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    consigner = await service.delete_consigner(db, id)
    await log_activity(
        db=db,
        user=current_user,
        action="CONSIGNER_DEACTIVATED",
        module="general",
        entity_type="Consigner",
        entity_id=str(id),
        entity_identifier=getattr(consigner, "name", str(id)),
        details=f"Deactivated consigner {getattr(consigner, 'name', id)}",
    )
    return consigner

# ==============================================================================
# 3. Location
# ==============================================================================
@router.get("/locations", response_model=schemas.LocationListResponse, summary="List locations")
async def list_locations(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    search: Optional[str] = Query(None, min_length=2),
    active: Optional[bool] = None,
    current_user: User = Depends(require_permission("general", "location", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = True
    items, total = await service.list_locations_page(
        db, office_id=target_office_id, include_unassigned=include_unassigned,
        page=page, page_size=page_size, search=search, active=active,
    )
    return {"items": items, "page": page, "page_size": page_size, "total": total}

@router.get("/locations/search", response_model=List[schemas.LocationResponse], summary="Search locations for form fields")
async def search_locations(
    q: str = Query(..., min_length=2),
    limit: int = Query(50, ge=1, le=50),
    current_user: User = Depends(require_permission("general", "location", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    term = q.strip()
    if len(term) < 2:
        return []
    pattern = f"%{term}%"
    filters = [
        Location.is_active.is_(True),
        or_(
            Location.city_name.ilike(pattern),
            Location.state.ilike(pattern),
            Location.pincode.ilike(pattern),
        ),
    ]
    search_office_id = resolve_office_scope(current_office, current_user)
    if search_office_id is not None:
        filters.append(or_(Location.issuing_office_id == search_office_id, Location.issuing_office_id.is_(None)))
    result = await db.execute(
        select(Location)
        .where(*filters)
        .order_by(Location.city_name, Location.state, Location.id)
        .limit(limit)
    )
    return list(result.scalars().all())

@router.post("/locations", response_model=schemas.LocationResponse, status_code=status.HTTP_201_CREATED, summary="Create a location")
async def create_location(
    data: schemas.LocationCreate,
    current_user: User = Depends(require_permission("general", "location", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    loc = await service.create_location(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="LOCATION_CREATED",
        module="general",
        entity_type="Location",
        entity_id=str(loc.id),
        entity_identifier=loc.city_name,
        office_id=office_id,
        details_json=data.model_dump(exclude_unset=True),
    )
    return loc

@router.get("/locations/{id}", response_model=schemas.LocationResponse, summary="Get location by ID")
async def get_location(
    id: int,
    current_user: User = Depends(require_permission("general", "location", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    loc = await service.get_location(db, id)
    if loc.issuing_office_id is not None:
        ensure_record_office_access(loc.issuing_office_id, current_office, current_user)
    return loc

@router.put("/locations/{id}", response_model=schemas.LocationResponse, summary="Update location")
async def update_location(
    id: int,
    data: schemas.LocationUpdate,
    current_user: User = Depends(require_permission("general", "location", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_location(db, id)
    if existing.issuing_office_id is not None:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    loc = await service.update_location(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="LOCATION_UPDATED",
        module="general",
        entity_type="Location",
        entity_id=str(loc.id),
        entity_identifier=loc.city_name,
        details_json=data.model_dump(exclude_unset=True),
    )
    return loc

@router.delete("/locations/{id}", response_model=schemas.LocationResponse, summary="Deactivate location")
async def delete_location(
    id: int,
    current_user: User = Depends(require_permission("general", "location", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_location(db, id)
    if existing.issuing_office_id is not None:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    loc = await service.delete_location(db, id)
    await log_activity(
        db=db,
        user=current_user,
        action="LOCATION_DEACTIVATED",
        module="general",
        entity_type="Location",
        entity_id=str(id),
        entity_identifier=getattr(loc, "city_name", str(id)),
        details=f"Deactivated location {getattr(loc, 'city_name', id)}",
    )
    return loc

# ==============================================================================
# 4. Industry
# ==============================================================================
@router.get("/industries", response_model=List[schemas.IndustryResponse], summary="List all industries")
async def list_industries(
    current_user: User = Depends(require_permission("general", "industry", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_industries(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/industries", response_model=schemas.IndustryResponse, status_code=status.HTTP_201_CREATED, summary="Create an industry")
async def create_industry(
    data: schemas.IndustryCreate,
    current_user: User = Depends(require_permission("general", "industry", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    ind = await service.create_industry(db, data, office_id=office_id)
    await log_activity(db=db, user=current_user, action="INDUSTRY_CREATED", module="general", entity_type="Industry", entity_id=str(ind.id), entity_identifier=ind.name, office_id=office_id)
    return ind

@router.put("/industries/{id}", response_model=schemas.IndustryResponse, summary="Update industry")
async def update_industry(
    id: int,
    data: schemas.IndustryUpdate,
    current_user: User = Depends(require_permission("general", "industry", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_industry(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    ind = await service.update_industry(db, id, data)
    await log_activity(db=db, user=current_user, action="INDUSTRY_UPDATED", module="general", entity_type="Industry", entity_id=str(ind.id), entity_identifier=ind.name, office_id=existing.issuing_office_id)
    return ind

@router.delete("/industries/{id}", response_model=schemas.IndustryResponse, summary="Deactivate industry")
async def delete_industry(
    id: int,
    current_user: User = Depends(require_permission("general", "industry", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_industry(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    ind = await service.delete_industry(db, id)
    await log_activity(db=db, user=current_user, action="INDUSTRY_DEACTIVATED", module="general", entity_type="Industry", entity_id=str(id), entity_identifier=getattr(ind, "name", str(id)), office_id=existing.issuing_office_id)
    return ind

# ==============================================================================
# 5. Group Company
# ==============================================================================
@router.get("/group-companies/unassigned-clients", response_model=List[schemas.BillingClientResponse], summary="List billing clients not assigned to any group company")
async def list_unassigned_billing_clients(
    current_user: User = Depends(require_permission("general", "group_company", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_unassigned_billing_clients(db, office_id=resolve_office_scope(current_office, current_user))

@router.get("/group-companies", response_model=List[schemas.GroupCompanyResponse], summary="List all group companies")
async def list_group_companies(
    current_user: User = Depends(require_permission("general", "group_company", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_group_companies(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/group-companies", response_model=schemas.GroupCompanyResponse, status_code=status.HTTP_201_CREATED, summary="Create a group company")
async def create_group_company(
    data: schemas.GroupCompanyCreate,
    current_user: User = Depends(require_permission("general", "group_company", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    gc = await service.create_group_company(db, data, office_id=office_id)
    await log_activity(db=db, user=current_user, action="GROUP_COMPANY_CREATED", module="general", entity_type="GroupCompany", entity_id=str(gc.id), entity_identifier=gc.company_name, office_id=office_id)
    return gc

@router.put("/group-companies/{id}", response_model=schemas.GroupCompanyResponse, summary="Update group company")
async def update_group_company(
    id: int,
    data: schemas.GroupCompanyUpdate,
    current_user: User = Depends(require_permission("general", "group_company", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_group_company(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    gc = await service.update_group_company(db, id, data)
    await log_activity(db=db, user=current_user, action="GROUP_COMPANY_UPDATED", module="general", entity_type="GroupCompany", entity_id=str(gc.id), entity_identifier=gc.company_name, office_id=existing.issuing_office_id)
    return gc

@router.get("/group-companies/{id}/ledger", response_model=schemas.GroupCompanyLedgerResponse, summary="Get combined chronological ledger for all billing clients in a group company")
async def get_group_company_ledger(
    id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    current_user: User = Depends(require_permission("general", "group_company", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_group_company(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_group_company_ledger(
        db, gid=id, from_date=from_date, to_date=to_date, search=search, tx_type=tx_type, office_id=office_id
    )

@router.delete("/group-companies/{id}", response_model=schemas.GroupCompanyResponse, summary="Deactivate group company")
async def delete_group_company(
    id: int,
    current_user: User = Depends(require_permission("general", "group_company", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_group_company(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    gc = await service.delete_group_company(db, id)
    await log_activity(db=db, user=current_user, action="GROUP_COMPANY_DEACTIVATED", module="general", entity_type="GroupCompany", entity_id=str(id), entity_identifier=getattr(gc, "company_name", str(id)), office_id=existing.issuing_office_id)
    return gc

# ==============================================================================
# 7. Unit
# ==============================================================================
@router.get("/units", response_model=List[schemas.UnitResponse], summary="List all units")
async def list_units(
    current_user: User = Depends(require_permission("general", "unit", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_units(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/units", response_model=schemas.UnitResponse, status_code=status.HTTP_201_CREATED, summary="Create a unit")
async def create_unit(
    data: schemas.UnitCreate,
    current_user: User = Depends(require_permission("general", "unit", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    u = await service.create_unit(db, data, office_id=office_id)
    await log_activity(db=db, user=current_user, action="UNIT_CREATED", module="general", entity_type="Unit", entity_id=str(u.id), entity_identifier=u.name, office_id=office_id)
    return u

@router.put("/units/{id}", response_model=schemas.UnitResponse, summary="Update unit")
async def update_unit(
    id: int,
    data: schemas.UnitUpdate,
    current_user: User = Depends(require_permission("general", "unit", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_unit(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    u = await service.update_unit(db, id, data)
    await log_activity(db=db, user=current_user, action="UNIT_UPDATED", module="general", entity_type="Unit", entity_id=str(u.id), entity_identifier=u.name, office_id=existing.issuing_office_id)
    return u

@router.delete("/units/{id}", response_model=schemas.UnitResponse, summary="Deactivate unit")
async def delete_unit(
    id: int,
    current_user: User = Depends(require_permission("general", "unit", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_unit(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    u = await service.delete_unit(db, id)
    await log_activity(db=db, user=current_user, action="UNIT_DEACTIVATED", module="general", entity_type="Unit", entity_id=str(id), entity_identifier=getattr(u, "name", str(id)), office_id=existing.issuing_office_id)
    return u

# ==============================================================================
# 8. Method of Packing
# ==============================================================================
@router.get("/packing-methods", response_model=List[schemas.MethodOfPackingResponse], summary="List all packing methods")
async def list_packing_methods(
    current_user: User = Depends(require_permission("general", "method_of_packing", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_packing_methods(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/packing-methods", response_model=schemas.MethodOfPackingResponse, status_code=status.HTTP_201_CREATED, summary="Create a packing method")
async def create_packing_method(
    data: schemas.MethodOfPackingCreate,
    current_user: User = Depends(require_permission("general", "method_of_packing", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    pm = await service.create_packing_method(db, data, office_id=office_id)
    await log_activity(db=db, user=current_user, action="PACKING_METHOD_CREATED", module="general", entity_type="PackingMethod", entity_id=str(pm.id), entity_identifier=pm.name, office_id=office_id)
    return pm

@router.put("/packing-methods/{id}", response_model=schemas.MethodOfPackingResponse, summary="Update packing method")
async def update_packing_method(
    id: int,
    data: schemas.MethodOfPackingUpdate,
    current_user: User = Depends(require_permission("general", "method_of_packing", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_packing_method(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    pm = await service.update_packing_method(db, id, data)
    await log_activity(db=db, user=current_user, action="PACKING_METHOD_UPDATED", module="general", entity_type="PackingMethod", entity_id=str(pm.id), entity_identifier=pm.name, office_id=existing.issuing_office_id)
    return pm

@router.delete("/packing-methods/{id}", response_model=schemas.MethodOfPackingResponse, summary="Deactivate packing method")
async def delete_packing_method(
    id: int,
    current_user: User = Depends(require_permission("general", "method_of_packing", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_packing_method(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    pm = await service.delete_packing_method(db, id)
    await log_activity(db=db, user=current_user, action="PACKING_METHOD_DEACTIVATED", module="general", entity_type="PackingMethod", entity_id=str(id), entity_identifier=getattr(pm, "name", str(id)), office_id=existing.issuing_office_id)
    return pm

# ==============================================================================
# 9. Load Type
# ==============================================================================
@router.get("/load-types", response_model=List[schemas.LoadTypeResponse], summary="List all load types")
async def list_load_types(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_load_types(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/load-types", response_model=schemas.LoadTypeResponse, status_code=status.HTTP_201_CREATED, summary="Create a load type")
async def create_load_type(
    data: schemas.LoadTypeCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    lt = await service.create_load_type(db, data, office_id=office_id)
    await log_activity(db=db, user=current_user, action="LOAD_TYPE_CREATED", module="general", entity_type="LoadType", entity_id=str(lt.id), entity_identifier=lt.name, office_id=office_id)
    return lt

@router.get("/load-types/{id}", response_model=schemas.LoadTypeResponse, summary="Get load type by ID")
async def get_load_type(
    id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    lt = await service.get_load_type(db, id)
    ensure_record_office_access(lt.issuing_office_id, current_office, current_user)
    return lt

@router.put("/load-types/{id}", response_model=schemas.LoadTypeResponse, summary="Update load type")
async def update_load_type(
    id: int,
    data: schemas.LoadTypeUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_load_type(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    lt = await service.update_load_type(db, id, data)
    await log_activity(db=db, user=current_user, action="LOAD_TYPE_UPDATED", module="general", entity_type="LoadType", entity_id=str(lt.id), entity_identifier=lt.name, office_id=existing.issuing_office_id)
    return lt

@router.delete("/load-types/{id}", response_model=schemas.LoadTypeResponse, summary="Deactivate load type")
async def delete_load_type(
    id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_load_type(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    lt = await service.delete_load_type(db, id)
    await log_activity(db=db, user=current_user, action="LOAD_TYPE_DEACTIVATED", module="general", entity_type="LoadType", entity_id=str(id), entity_identifier=getattr(lt, "name", str(id)), office_id=existing.issuing_office_id)
    return lt


# ==============================================================================
# 9b. Vehicle Type Master
# ==============================================================================
@router.get("/vehicle-types", response_model=List[schemas.VehicleTypeResponse], summary="List all vehicle types")
async def list_vehicle_types(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    return await service.list_vehicle_types(db, office_id=resolve_office_scope(current_office, current_user))

@router.post("/vehicle-types", response_model=schemas.VehicleTypeResponse, status_code=status.HTTP_201_CREATED, summary="Create a vehicle type")
async def create_vehicle_type(
    data: schemas.VehicleTypeCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    vt = await service.create_vehicle_type(db, data, office_id=office_id)
    await log_activity(db=db, user=current_user, action="VEHICLE_TYPE_CREATED", module="general", entity_type="VehicleType", entity_id=str(vt.id), entity_identifier=vt.name, office_id=office_id)
    return vt

@router.get("/vehicle-types/{id}", response_model=schemas.VehicleTypeResponse, summary="Get vehicle type by ID")
async def get_vehicle_type(
    id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    vt = await service.get_vehicle_type(db, id)
    if vt.issuing_office_id is not None:
        ensure_record_office_access(vt.issuing_office_id, current_office, current_user)
    return vt

@router.put("/vehicle-types/{id}", response_model=schemas.VehicleTypeResponse, summary="Update vehicle type")
async def update_vehicle_type(
    id: int,
    data: schemas.VehicleTypeUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_vehicle_type(db, id)
    if existing.issuing_office_id is not None:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    vt = await service.update_vehicle_type(db, id, data)
    await log_activity(db=db, user=current_user, action="VEHICLE_TYPE_UPDATED", module="general", entity_type="VehicleType", entity_id=str(vt.id), entity_identifier=vt.name, office_id=existing.issuing_office_id)
    return vt

@router.delete("/vehicle-types/{id}", response_model=schemas.VehicleTypeResponse, summary="Deactivate vehicle type")
async def delete_vehicle_type(
    id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_vehicle_type(db, id)
    if existing.issuing_office_id is not None:
        ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    vt = await service.delete_vehicle_type(db, id)
    await log_activity(db=db, user=current_user, action="VEHICLE_TYPE_DEACTIVATED", module="general", entity_type="VehicleType", entity_id=str(id), entity_identifier=getattr(vt, "name", str(id)), office_id=existing.issuing_office_id)
    return vt


# ==============================================================================
# 10. Vendor Master
# ==============================================================================
@router.get("/vendors", response_model=List[schemas.VendorResponse], summary="List all vendors")
async def list_vendors(
    current_user: User = Depends(require_permission("general", "vendor", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        db,
        f"gen:vend:{target_office_id if target_office_id is not None else 'all'}",
        60,
        lambda: service.list_vendors(db, office_id=target_office_id, include_unassigned=False),
        schema=schemas.VendorResponse,
    )

@router.post("/vendors", response_model=schemas.VendorResponse, status_code=status.HTTP_201_CREATED, summary="Create a vendor")
async def create_vendor(
    data: schemas.VendorCreate,
    current_user: User = Depends(require_permission("general", "vendor", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    await check_entitlement_limit(tenant, db, "max_masters")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    vendor = await service.create_vendor(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="VENDOR_CREATED",
        module="general",
        entity_type="Vendor",
        entity_id=str(vendor.id),
        entity_identifier=vendor.name,
        office_id=office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={"name": vendor.name, "city": vendor.city, "gstin": vendor.gstin},
    )
    return vendor

@router.get("/vendors/{id}", response_model=schemas.VendorResponse, summary="Get vendor by ID")
async def get_vendor(
    id: int,
    current_user: User = Depends(require_permission("general", "vendor", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    vendor = await service.get_vendor(db, id)
    ensure_record_office_access(vendor.issuing_office_id, current_office, current_user)
    return vendor

@router.put("/vendors/{id}", response_model=schemas.VendorResponse, summary="Update vendor")
async def update_vendor(
    id: int,
    data: schemas.VendorUpdate,
    current_user: User = Depends(require_permission("general", "vendor", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_vendor(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    vendor = await service.update_vendor(db, id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="VENDOR_UPDATED",
        module="general",
        entity_type="Vendor",
        entity_id=str(vendor.id),
        entity_identifier=vendor.name,
        office_id=existing.issuing_office_id,
        details_json=data.model_dump(exclude_unset=True),
    )
    return vendor

@router.delete("/vendors/{id}", response_model=schemas.VendorResponse, summary="Deactivate vendor")
async def delete_vendor(
    id: int,
    current_user: User = Depends(require_permission("general", "vendor", "delete")),
    current_office: Optional[Branch] = Depends(get_current_office),
    db: AsyncSession = Depends(get_tenant_db),
):
    existing = await service.get_vendor(db, id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    vendor = await service.delete_vendor(db, id)
    await log_activity(
        db=db,
        user=current_user,
        action="VENDOR_DEACTIVATED",
        module="general",
        entity_type="Vendor",
        entity_id=str(id),
        entity_identifier=getattr(vendor, "name", str(id)),
        details=f"Deactivated vendor {getattr(vendor, 'name', id)}",
    )
    return vendor
