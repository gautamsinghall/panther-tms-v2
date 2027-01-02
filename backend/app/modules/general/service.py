from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, List, Optional, Type, TypeVar
from sqlalchemy import func, select, or_, text
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.errors import AppException
from app.tenant_db.models import (
    Account,
    BillingClient,
    Consignee,
    Consigner,
    Location,
    Industry,
    GroupCompany,
    Unit,
    MethodOfPacking,
    LoadType,
    VehicleType,
    Vendor,
    Voucher,
    VoucherType,
)
from app.modules.general import schemas

T = TypeVar("T")

# Generic CRUD helper for simple masters
async def _get_all(
    db: AsyncSession,
    model: Type[T],
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> List[T]:
    stmt = select(model).order_by(model.id.desc())
    if office_id and hasattr(model, "issuing_office_id"):
        stmt = stmt.where(model.issuing_office_id == office_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def _get_by_id(db: AsyncSession, model: Type[T], entity_id: int) -> T:
    stmt = select(model).where(model.id == entity_id)
    result = await db.execute(stmt)
    entity = result.scalar_one_or_none()
    if not entity:
        raise AppException(
            status_code=404,
            error_code=f"{model.__name__.upper()}_NOT_FOUND",
            message=f"{model.__name__} with ID {entity_id} not found."
        )
    return entity

async def _soft_delete(db: AsyncSession, model: Type[T], entity_id: int) -> T:
    entity = await _get_by_id(db, model, entity_id)
    entity.is_active = False
    await db.commit()
    await db.refresh(entity)
    return entity

async def _ensure_unique_party(
    db: AsyncSession,
    model: Any,
    label: str,
    error_code: str,
    name: Optional[str],
    office_id: Optional[int] = None,
    exclude_id: Optional[int] = None,
) -> None:
    """Reject duplicate party names (case- and whitespace-insensitive) within the same office."""
    clean_name = (name or "").strip()
    if not clean_name:
        return
    stmt = select(model).where(func.lower(func.trim(model.name)) == clean_name.lower())
    if office_id is not None and hasattr(model, "issuing_office_id"):
        stmt = stmt.where(model.issuing_office_id == office_id)
    if exclude_id is not None:
        stmt = stmt.where(model.id != exclude_id)
    existing = (await db.execute(stmt)).scalars().first()
    if existing:
        inactive_hint = " (currently inactive)" if hasattr(existing, "is_active") and not existing.is_active else ""
        raise AppException(
            status_code=409,
            error_code=error_code,
            message=f"{label} '{clean_name}' already exists{inactive_hint}.",
        )

async def _ensure_unique_location(
    db: AsyncSession,
    city_name: Optional[str],
    state: Optional[str],
    pincode: Optional[str] = None,
    office_id: Optional[int] = None,
    exclude_id: Optional[int] = None,
) -> None:
    """Reject duplicate locations matching city + state (and pincode when supplied)."""
    city_clean = (city_name or "").strip()
    state_clean = (state or "").strip()
    pin_clean = (pincode or "").strip()
    if not city_clean or not state_clean:
        return
    filters = [
        func.lower(func.trim(Location.city_name)) == city_clean.lower(),
        func.lower(func.trim(Location.state)) == state_clean.lower(),
    ]
    if pin_clean:
        filters.append(func.coalesce(func.lower(func.trim(Location.pincode)), "") == pin_clean.lower())
    if office_id is not None:
        filters.append(or_(Location.issuing_office_id == office_id, Location.issuing_office_id.is_(None)))
    if exclude_id is not None:
        filters.append(Location.id != exclude_id)
    existing = (await db.execute(select(Location).where(*filters))).scalars().first()
    if existing:
        loc_label = f"{city_clean}, {state_clean}" + (f" ({pin_clean})" if pin_clean else "")
        inactive_hint = " (currently inactive)" if not existing.is_active else ""
        raise AppException(
            status_code=409,
            error_code="LOCATION_EXISTS",
            message=f"Location '{loc_label}' already exists{inactive_hint}.",
        )

# --- Billing Client Service ---
async def list_billing_clients(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> List[BillingClient]:
    return await _get_all(db, BillingClient, office_id=office_id, include_unassigned=include_unassigned)

async def get_billing_client(db: AsyncSession, cid: int) -> BillingClient:
    return await _get_by_id(db, BillingClient, cid)

async def create_billing_client(db: AsyncSession, data, office_id: Optional[int] = None) -> BillingClient:
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    eff_office_id = data_dict.get("issuing_office_id")
    data_dict["name"] = str(data_dict.get("name") or "").strip()
    await _ensure_unique_party(db, BillingClient, "Customer", "BILLING_CLIENT_EXISTS", data_dict["name"], office_id=eff_office_id)
    entity = BillingClient(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_billing_client(db: AsyncSession, cid: int, data) -> BillingClient:
    entity = await _get_by_id(db, BillingClient, cid)
    dump = data.model_dump(exclude_unset=True)
    if "name" in dump and dump["name"] is not None:
        dump["name"] = str(dump["name"]).strip()
        await _ensure_unique_party(db, BillingClient, "Customer", "BILLING_CLIENT_EXISTS", dump["name"], office_id=entity.issuing_office_id, exclude_id=cid)
    for k, v in dump.items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_billing_client(db: AsyncSession, cid: int) -> BillingClient:
    return await _soft_delete(db, BillingClient, cid)

# --- Consignee Service ---
async def list_consignees(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> List[Consignee]:
    stmt = select(Consignee).options(selectinload(Consignee.location)).order_by(Consignee.id.desc())
    if office_id and hasattr(Consignee, "issuing_office_id"):
        stmt = stmt.where(Consignee.issuing_office_id == office_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def get_consignee(db: AsyncSession, cid: int) -> Consignee:
    stmt = select(Consignee).options(selectinload(Consignee.location)).where(Consignee.id == cid)
    result = await db.execute(stmt)
    entity = result.scalar_one_or_none()
    if not entity:
        raise AppException(
            status_code=404,
            error_code="CONSIGNEE_NOT_FOUND",
            message=f"Consignee with ID {cid} not found."
        )
    return entity

async def create_consignee(db: AsyncSession, data, office_id: Optional[int] = None) -> Consignee:
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    eff_office_id = data_dict.get("issuing_office_id")
    data_dict["name"] = str(data_dict.get("name") or "").strip()
    await _ensure_unique_party(db, Consignee, "Consignee", "CONSIGNEE_EXISTS", data_dict["name"], office_id=eff_office_id)
    if data_dict.get("location_id"):
        loc = await db.get(Location, data_dict["location_id"])
        if loc:
            if not data_dict.get("city"):
                data_dict["city"] = loc.city_name
            if not data_dict.get("state"):
                data_dict["state"] = loc.state
            if not data_dict.get("pincode"):
                data_dict["pincode"] = loc.pincode
    entity = Consignee(**data_dict)
    db.add(entity)
    await db.commit()
    return await get_consignee(db, entity.id)

async def update_consignee(db: AsyncSession, cid: int, data) -> Consignee:
    entity = await _get_by_id(db, Consignee, cid)
    dump = data.model_dump(exclude_unset=True)
    if "name" in dump and dump["name"] is not None:
        dump["name"] = str(dump["name"]).strip()
        await _ensure_unique_party(db, Consignee, "Consignee", "CONSIGNEE_EXISTS", dump["name"], office_id=entity.issuing_office_id, exclude_id=cid)
    if "location_id" in dump:
        if dump["location_id"]:
            loc = await db.get(Location, dump["location_id"])
            if loc:
                dump["city"] = loc.city_name
                dump["state"] = loc.state
                dump["pincode"] = loc.pincode
        else:
            dump["location_id"] = None
    for k, v in dump.items():
        setattr(entity, k, v)
    await db.commit()
    return await get_consignee(db, cid)

async def delete_consignee(db: AsyncSession, cid: int) -> Consignee:
    return await _soft_delete(db, Consignee, cid)

# --- Consigner Service ---
async def list_consigners(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> List[Consigner]:
    stmt = select(Consigner).options(selectinload(Consigner.location)).order_by(Consigner.id.desc())
    if office_id and hasattr(Consigner, "issuing_office_id"):
        stmt = stmt.where(Consigner.issuing_office_id == office_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def get_consigner(db: AsyncSession, cid: int) -> Consigner:
    stmt = select(Consigner).options(selectinload(Consigner.location)).where(Consigner.id == cid)
    result = await db.execute(stmt)
    entity = result.scalar_one_or_none()
    if not entity:
        raise AppException(
            status_code=404,
            error_code="CONSIGNER_NOT_FOUND",
            message=f"Consigner with ID {cid} not found."
        )
    return entity

async def create_consigner(db: AsyncSession, data, office_id: Optional[int] = None) -> Consigner:
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    eff_office_id = data_dict.get("issuing_office_id")
    data_dict["name"] = str(data_dict.get("name") or "").strip()
    await _ensure_unique_party(db, Consigner, "Consignor", "CONSIGNER_EXISTS", data_dict["name"], office_id=eff_office_id)
    if data_dict.get("location_id"):
        loc = await db.get(Location, data_dict["location_id"])
        if loc:
            if not data_dict.get("city"):
                data_dict["city"] = loc.city_name
            if not data_dict.get("state"):
                data_dict["state"] = loc.state
            if not data_dict.get("pincode"):
                data_dict["pincode"] = loc.pincode
    entity = Consigner(**data_dict)
    db.add(entity)
    await db.commit()
    return await get_consigner(db, entity.id)

async def update_consigner(db: AsyncSession, cid: int, data) -> Consigner:
    entity = await _get_by_id(db, Consigner, cid)
    dump = data.model_dump(exclude_unset=True)
    if "name" in dump and dump["name"] is not None:
        dump["name"] = str(dump["name"]).strip()
        await _ensure_unique_party(db, Consigner, "Consignor", "CONSIGNER_EXISTS", dump["name"], office_id=entity.issuing_office_id, exclude_id=cid)
    if "location_id" in dump:
        if dump["location_id"]:
            loc = await db.get(Location, dump["location_id"])
            if loc:
                dump["city"] = loc.city_name
                dump["state"] = loc.state
                dump["pincode"] = loc.pincode
        else:
            dump["location_id"] = None
    for k, v in dump.items():
        setattr(entity, k, v)
    await db.commit()
    return await get_consigner(db, cid)

async def delete_consigner(db: AsyncSession, cid: int) -> Consigner:
    return await _soft_delete(db, Consigner, cid)

# --- Location Service ---
async def list_locations(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    page: int = 1,
    page_size: int = 50,
    search: Optional[str] = None,
    active: Optional[bool] = None,
) -> List[Location]:
    items, _ = await list_locations_page(
        db, office_id=office_id, include_unassigned=include_unassigned,
        page=1, page_size=10000,
    )
    return items

async def list_locations_page(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    page: int = 1,
    page_size: int = 50,
    search: Optional[str] = None,
    active: Optional[bool] = None,
) -> tuple[List[Location], int]:
    filters = []
    if office_id:
        if include_unassigned:
            filters.append(or_(Location.issuing_office_id == office_id, Location.issuing_office_id.is_(None)))
        else:
            filters.append(Location.issuing_office_id == office_id)
    if active is not None:
        filters.append(Location.is_active == active)
    if search:
        term = f"%{search.strip()}%"
        filters.append(or_(
            Location.city_name.ilike(term),
            Location.state.ilike(term),
            Location.pincode.ilike(term),
            Location.country.ilike(term),
        ))
    count_result = await db.execute(select(func.count()).select_from(Location).where(*filters))
    total = count_result.scalar_one()
    if page == 1 and not search:
        delhi = await db.execute(
            select(Location)
            .where(*filters, Location.state.in_(["Delhi", "DELHI"]))
            .order_by(Location.city_name, Location.pincode, Location.id)
            .limit(page_size)
        )
        items = list(delhi.scalars().all())
        if len(items) < page_size:
            rest = await db.execute(
                select(Location)
                .where(*filters, Location.state.notin_(["Delhi", "DELHI"]))
                .order_by(Location.id.desc())
                .limit(page_size - len(items))
            )
            items.extend(rest.scalars().all())
        return items, total
    result = await db.execute(
        select(Location)
        .where(*filters)
        .order_by(Location.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.scalars().all()), total

async def get_location(db: AsyncSession, lid: int) -> Location:
    return await _get_by_id(db, Location, lid)

async def create_location(db: AsyncSession, data, office_id: Optional[int] = None) -> Location:
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    eff_office_id = data_dict.get("issuing_office_id")
    data_dict["city_name"] = str(data_dict.get("city_name") or "").strip()
    data_dict["state"] = str(data_dict.get("state") or "").strip()
    if data_dict.get("pincode") is not None:
        data_dict["pincode"] = str(data_dict["pincode"]).strip() or None
    await _ensure_unique_location(
        db,
        data_dict["city_name"],
        data_dict["state"],
        pincode=data_dict.get("pincode"),
        office_id=eff_office_id,
    )
    entity = Location(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_location(db: AsyncSession, lid: int, data) -> Location:
    entity = await _get_by_id(db, Location, lid)
    dump = data.model_dump(exclude_unset=True)
    if "city_name" in dump and dump["city_name"] is not None:
        dump["city_name"] = str(dump["city_name"]).strip()
    if "state" in dump and dump["state"] is not None:
        dump["state"] = str(dump["state"]).strip()
    if "pincode" in dump and dump["pincode"] is not None:
        dump["pincode"] = str(dump["pincode"]).strip() or None
    if any(k in dump for k in ("city_name", "state", "pincode")):
        await _ensure_unique_location(
            db,
            dump.get("city_name", entity.city_name),
            dump.get("state", entity.state),
            pincode=dump.get("pincode", entity.pincode),
            office_id=entity.issuing_office_id,
            exclude_id=lid,
        )
    for k, v in dump.items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_location(db: AsyncSession, lid: int) -> Location:
    return await _soft_delete(db, Location, lid)

# --- Industry Service ---
async def list_industries(db: AsyncSession, office_id: Optional[int] = None, include_unassigned: bool = False) -> List[Industry]:
    return await _get_all(db, Industry, office_id=office_id, include_unassigned=include_unassigned)

async def get_industry(db: AsyncSession, iid: int) -> Industry:
    return await _get_by_id(db, Industry, iid)

async def create_industry(db: AsyncSession, data, office_id: Optional[int] = None) -> Industry:
    # Unique name check per issuing office
    stmt = select(Industry).where(Industry.name == data.name.strip())
    if office_id is not None:
        stmt = stmt.where(Industry.issuing_office_id == office_id)
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="INDUSTRY_EXISTS", message="Industry with this name already exists.")
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    entity = Industry(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_industry(db: AsyncSession, iid: int, data) -> Industry:
    entity = await _get_by_id(db, Industry, iid)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_industry(db: AsyncSession, iid: int) -> Industry:
    return await _soft_delete(db, Industry, iid)

# --- Group Company Service ---
async def list_group_companies(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> List[GroupCompany]:
    stmt = select(GroupCompany).order_by(GroupCompany.id.desc())
    if office_id is not None:
        stmt = stmt.where(GroupCompany.issuing_office_id == office_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def get_group_company(db: AsyncSession, gid: int) -> GroupCompany:
    return await _get_by_id(db, GroupCompany, gid)

async def _assign_billing_clients(db: AsyncSession, gc: GroupCompany, client_ids: List[int]) -> None:
    """Clear existing assignments for this group then set the new list (same office only)."""
    clear_stmt = (
        select(BillingClient)
        .where(BillingClient.group_company_id == gc.id)
    )
    if gc.issuing_office_id is not None:
        clear_stmt = clear_stmt.where(BillingClient.issuing_office_id == gc.issuing_office_id)
    existing = list((await db.execute(clear_stmt)).scalars().all())
    for c in existing:
        if c.id not in client_ids:
            c.group_company_id = None
    if client_ids:
        new_stmt = select(BillingClient).where(BillingClient.id.in_(client_ids))
        if gc.issuing_office_id is not None:
            new_stmt = new_stmt.where(BillingClient.issuing_office_id == gc.issuing_office_id)
        new_clients = list((await db.execute(new_stmt)).scalars().all())
        for c in new_clients:
            c.group_company_id = gc.id

async def create_group_company(db: AsyncSession, data, office_id: Optional[int] = None) -> GroupCompany:
    stmt = select(GroupCompany).where(GroupCompany.company_name == data.company_name.strip())
    if office_id is not None:
        stmt = stmt.where(GroupCompany.issuing_office_id == office_id)
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="GROUP_COMPANY_EXISTS", message="Group company with this name already exists.")
    client_ids = data.billing_client_ids if hasattr(data, "billing_client_ids") else []
    entity = GroupCompany(
        issuing_office_id=office_id,
        company_name=data.company_name,
        is_active=data.is_active,
    )
    db.add(entity)
    await db.flush()  # get entity.id before assigning clients
    await _assign_billing_clients(db, entity, client_ids)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_group_company(db: AsyncSession, gid: int, data) -> GroupCompany:
    entity = await _get_by_id(db, GroupCompany, gid)
    update_dict = data.model_dump(exclude_unset=True)
    client_ids = update_dict.pop("billing_client_ids", None)
    for k, v in update_dict.items():
        setattr(entity, k, v)
    if client_ids is not None:
        await _assign_billing_clients(db, entity, client_ids)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_group_company(db: AsyncSession, gid: int) -> GroupCompany:
    return await _soft_delete(db, GroupCompany, gid)

async def list_unassigned_billing_clients(db: AsyncSession, office_id: Optional[int] = None) -> List[BillingClient]:
    """Return active billing clients not yet assigned to any group company."""
    stmt = (
        select(BillingClient)
        .where(BillingClient.group_company_id.is_(None), BillingClient.is_active.is_(True))
        .order_by(BillingClient.name)
    )
    if office_id is not None:
        stmt = stmt.where(BillingClient.issuing_office_id == office_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def get_group_company_ledger(
    db: AsyncSession,
    gid: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
) -> schemas.GroupCompanyLedgerResponse:
    gc = await _get_by_id(db, GroupCompany, gid)
    eff_office_id = office_id if office_id is not None else gc.issuing_office_id

    client_stmt = select(BillingClient).where(BillingClient.group_company_id == gc.id)
    if eff_office_id is not None:
        client_stmt = client_stmt.where(BillingClient.issuing_office_id == eff_office_id)
    clients_res = await db.execute(client_stmt)
    clients = list(clients_res.scalars().all())

    client_refs = [
        schemas.BillingClientRef(id=c.id, name=c.name, gstin=c.gstin, city=c.city)
        for c in clients
    ]
    client_id_map = {c.id: c.name for c in clients}
    client_ids = list(client_id_map.keys())

    if not client_ids:
        return schemas.GroupCompanyLedgerResponse(
            group_company_id=gc.id,
            group_company_name=gc.company_name,
            billing_clients=client_refs,
            from_date=from_date,
            to_date=to_date,
            opening_balance=Decimal("0.00"),
            opening_balance_type="DR",
            total_debit=Decimal("0.00"),
            total_credit=Decimal("0.00"),
            closing_balance=Decimal("0.00"),
            closing_balance_type="DR",
            total_transactions=0,
            transactions=[],
        )

    acc_stmt = select(Account).where(Account.billing_client_id.in_(client_ids))
    if eff_office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == eff_office_id)
    acc_res = await db.execute(acc_stmt)
    accounts = list(acc_res.scalars().all())
    acc_id_map = {acc.id: acc.billing_client_id for acc in accounts if acc.billing_client_id}

    initial_dr = Decimal("0.00")
    initial_cr = Decimal("0.00")
    for acc in accounts:
        bal = Decimal(str(acc.opening_balance or "0.00"))
        if acc.opening_balance_type == "DR":
            initial_dr += bal
        else:
            initial_cr += bal

    account_id_list = list(acc_id_map.keys())
    voucher_filters = [Voucher.billing_client_id.in_(client_ids)]
    if account_id_list:
        voucher_filters.append(Voucher.account_id.in_(account_id_list))

    v_stmt = (
        select(Voucher)
        .options(
            selectinload(Voucher.lr),
            selectinload(Voucher.hire_challan),
            selectinload(Voucher.issuing_office),
        )
        .where(or_(*voucher_filters))
    )
    if eff_office_id is not None:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == eff_office_id)
    v_res = await db.execute(v_stmt)
    all_vouchers = list(v_res.scalars().all())

    prior_dr = Decimal("0.00")
    prior_cr = Decimal("0.00")
    if from_date:
        for v in all_vouchers:
            if not v.is_void and v.voucher_date and v.voucher_date < from_date:
                amt = Decimal(str(v.net_amount or "0.00"))
                if v.voucher_type in [
                    VoucherType.TRANSPORT_INVOICE.value,
                    VoucherType.GENERAL_INVOICE.value,
                    VoucherType.DEBIT_NOTE.value,
                ]:
                    prior_dr += amt
                elif v.voucher_type in [
                    VoucherType.RECEIPT_VOUCHER.value,
                    VoucherType.CREDIT_NOTE.value,
                ]:
                    prior_cr += amt

    eff_dr = initial_dr + prior_dr
    eff_cr = initial_cr + prior_cr
    if eff_dr >= eff_cr:
        opening_balance = eff_dr - eff_cr
        opening_balance_type = "DR"
    else:
        opening_balance = eff_cr - eff_dr
        opening_balance_type = "CR"

    period_vouchers = []
    for v in all_vouchers:
        if from_date and v.voucher_date and v.voucher_date < from_date:
            continue
        if to_date and v.voucher_date and v.voucher_date > to_date:
            continue
        if tx_type and tx_type.upper() != "ALL":
            if v.voucher_type.upper() != tx_type.upper():
                continue
        period_vouchers.append(v)

    period_vouchers.sort(key=lambda x: (x.voucher_date or date.min, x.id))

    transactions: List[schemas.GroupCompanyLedgerTransaction] = []
    current_running = opening_balance if opening_balance_type == "DR" else -opening_balance
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")

    for v in period_vouchers:
        amt = Decimal(str(v.net_amount or "0.00"))
        is_void = bool(v.is_void)

        dr_amt = Decimal("0.00")
        cr_amt = Decimal("0.00")

        if v.voucher_type in [
            VoucherType.TRANSPORT_INVOICE.value,
            VoucherType.GENERAL_INVOICE.value,
            VoucherType.DEBIT_NOTE.value,
        ]:
            dr_amt = amt
        elif v.voucher_type in [
            VoucherType.RECEIPT_VOUCHER.value,
            VoucherType.CREDIT_NOTE.value,
        ]:
            cr_amt = amt
        else:
            dr_amt = amt

        if is_void:
            v_status = "VOIDED"
        else:
            v_status = "POSTED"
            current_running += (dr_amt - cr_amt)
            total_debit += dr_amt
            total_credit += cr_amt

        ref_no = v.reference_number
        if not ref_no and v.lr:
            ref_no = f"LR {v.lr.lr_number}"
        particulars = v.narration or f"{v.voucher_type.replace('_', ' ').title()} - {v.voucher_number}"

        bal_type = "DR" if current_running >= Decimal("0.00") else "CR"

        cid = v.billing_client_id or (acc_id_map.get(v.account_id) if v.account_id else None)
        cname = client_id_map.get(cid) if cid else v.party_name

        transactions.append(
            schemas.GroupCompanyLedgerTransaction(
                id=v.id,
                entry_date=v.voucher_date or date.today(),
                voucher_id=v.id,
                voucher_number=v.voucher_number,
                voucher_type=v.voucher_type,
                client_id=cid,
                client_name=cname,
                reference_number=ref_no,
                particulars=particulars,
                debit_amount=dr_amt,
                credit_amount=cr_amt,
                running_balance=abs(current_running),
                balance_type=bal_type,
                status=v_status,
                is_void=is_void,
                source_type="LR" if v.lr_id else "VOUCHER",
                source_id=v.lr_id or v.id,
            )
        )

    if search:
        s_term = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_term in t.voucher_number.lower()
            or (t.client_name and s_term in t.client_name.lower())
            or (t.reference_number and s_term in t.reference_number.lower())
            or (t.particulars and s_term in t.particulars.lower())
        ]

    if current_running >= Decimal("0.00"):
        closing_balance = current_running
        closing_balance_type = "DR"
    else:
        closing_balance = abs(current_running)
        closing_balance_type = "CR"

    return schemas.GroupCompanyLedgerResponse(
        group_company_id=gc.id,
        group_company_name=gc.company_name,
        billing_clients=client_refs,
        from_date=from_date,
        to_date=to_date,
        opening_balance=opening_balance,
        opening_balance_type=opening_balance_type,
        total_debit=total_debit,
        total_credit=total_credit,
        closing_balance=closing_balance,
        closing_balance_type=closing_balance_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )

# --- Unit Service ---
async def list_units(db: AsyncSession, office_id: Optional[int] = None, include_unassigned: bool = False) -> List[Unit]:
    return await _get_all(db, Unit, office_id=office_id, include_unassigned=include_unassigned)

async def get_unit(db: AsyncSession, uid: int) -> Unit:
    return await _get_by_id(db, Unit, uid)

async def create_unit(db: AsyncSession, data, office_id: Optional[int] = None) -> Unit:
    stmt = select(Unit).where((Unit.name == data.name.strip()) | (Unit.code == data.code.strip()))
    if office_id is not None:
        stmt = stmt.where(Unit.issuing_office_id == office_id)
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="UNIT_EXISTS", message="Unit with this name or code already exists.")
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    entity = Unit(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_unit(db: AsyncSession, uid: int, data) -> Unit:
    entity = await _get_by_id(db, Unit, uid)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_unit(db: AsyncSession, uid: int) -> Unit:
    return await _soft_delete(db, Unit, uid)

# --- Method of Packing Service ---
async def list_packing_methods(db: AsyncSession, office_id: Optional[int] = None, include_unassigned: bool = False) -> List[MethodOfPacking]:
    return await _get_all(db, MethodOfPacking, office_id=office_id, include_unassigned=include_unassigned)

async def get_packing_method(db: AsyncSession, mid: int) -> MethodOfPacking:
    return await _get_by_id(db, MethodOfPacking, mid)

async def create_packing_method(db: AsyncSession, data, office_id: Optional[int] = None) -> MethodOfPacking:
    stmt = select(MethodOfPacking).where(MethodOfPacking.name == data.name.strip())
    if office_id is not None:
        stmt = stmt.where(MethodOfPacking.issuing_office_id == office_id)
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="PACKING_METHOD_EXISTS", message="Packing method with this name already exists.")
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    entity = MethodOfPacking(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_packing_method(db: AsyncSession, mid: int, data) -> MethodOfPacking:
    entity = await _get_by_id(db, MethodOfPacking, mid)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_packing_method(db: AsyncSession, mid: int) -> MethodOfPacking:
    return await _soft_delete(db, MethodOfPacking, mid)

# --- Load Type Service ---
async def list_load_types(db: AsyncSession, office_id: Optional[int] = None, include_unassigned: bool = False) -> List[LoadType]:
    return await _get_all(db, LoadType, office_id=office_id, include_unassigned=include_unassigned)

async def get_load_type(db: AsyncSession, lid: int) -> LoadType:
    return await _get_by_id(db, LoadType, lid)

async def create_load_type(db: AsyncSession, data, office_id: Optional[int] = None) -> LoadType:
    stmt = select(LoadType).where(LoadType.name == data.name.strip())
    if office_id is not None:
        stmt = stmt.where(LoadType.issuing_office_id == office_id)
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="LOAD_TYPE_EXISTS", message="Load type with this name already exists.")
    data_dict = data.model_dump()
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    entity = LoadType(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_load_type(db: AsyncSession, lid: int, data) -> LoadType:
    entity = await _get_by_id(db, LoadType, lid)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_load_type(db: AsyncSession, lid: int) -> LoadType:
    return await _soft_delete(db, LoadType, lid)

# --- Vehicle Type Service ---
DEFAULT_VEHICLE_TYPES = [
    ("32 FT MXL", "32FT-MXL", "32 Feet Multi-Axle Container"),
    ("32 FT SXL", "32FT-SXL", "32 Feet Single-Axle Container"),
    ("24 FT", "24FT", "24 Feet Closed / Container Truck"),
    ("22 FT", "22FT", "22 Feet Container / Taurus Truck"),
    ("20 FT", "20FT", "20 Feet Container / Open Body Truck"),
    ("19 FT", "19FT", "19 Feet Eicher / LCV"),
    ("17 FT", "17FT", "17 Feet Canter / LCV"),
    ("14 FT Canter", "14FT", "14 Feet Light Commercial Vehicle"),
    ("40 FT Trailer", "40FT", "40 Feet High / Low Bed Trailer"),
    ("Tata Ace / Pickup", "PICKUP", "Small commercial pickup vehicle"),
]

async def list_vehicle_types(db: AsyncSession, office_id: Optional[int] = None) -> List[VehicleType]:
    cnt = (await db.execute(select(func.count(VehicleType.id)))).scalar() or 0
    if cnt == 0:
        for vt_name, vt_code, vt_desc in DEFAULT_VEHICLE_TYPES:
            db.add(VehicleType(name=vt_name, code=vt_code, description=vt_desc, is_active=True, issuing_office_id=None))
        await db.commit()
    stmt = select(VehicleType).order_by(VehicleType.id.asc())
    if office_id:
        stmt = stmt.where(or_(VehicleType.issuing_office_id == office_id, VehicleType.issuing_office_id.is_(None)))
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def get_vehicle_type(db: AsyncSession, vid: int) -> VehicleType:
    return await _get_by_id(db, VehicleType, vid)

async def create_vehicle_type(db: AsyncSession, data, office_id: Optional[int] = None) -> VehicleType:
    clean_name = data.name.strip()
    stmt = select(VehicleType).where(func.lower(VehicleType.name) == clean_name.lower())
    if office_id is not None:
        stmt = stmt.where(or_(VehicleType.issuing_office_id == office_id, VehicleType.issuing_office_id.is_(None)))
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="VEHICLE_TYPE_EXISTS", message="Vehicle type with this name already exists.")
    data_dict = data.model_dump()
    data_dict["name"] = clean_name
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    entity = VehicleType(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_vehicle_type(db: AsyncSession, vid: int, data) -> VehicleType:
    entity = await _get_by_id(db, VehicleType, vid)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(entity, k, v)
    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_vehicle_type(db: AsyncSession, vid: int) -> VehicleType:
    return await _soft_delete(db, VehicleType, vid)

# --- Vendor Service ---
async def list_vendors(
    db: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> List[Vendor]:
    scope = getattr(getattr(db.get_bind(), "url", None), "database", None) or "default"
    should_sync = True
    c_key = None
    if scope != ":memory:":
        from app.core.cache import cache_get, cache_set, get_tenant_cache_version

        ver = await get_tenant_cache_version(scope)
        c_key = f"panther:{scope}:v{ver}:vend_sync:{office_id if office_id is not None else 'all'}"
        if await cache_get(c_key):
            should_sync = False
    if should_sync:
        from app.modules.accounts.master_ledger_service import ensure_unified_creditor_vendors
        await ensure_unified_creditor_vendors(db, office_id=office_id)
        if c_key:
            from app.core.cache import cache_set
            await cache_set(c_key, True, ttl_seconds=300)
    return await _get_all(db, Vendor, office_id=office_id, include_unassigned=include_unassigned)

async def get_vendor(db: AsyncSession, vid: int) -> Vendor:
    return await _get_by_id(db, Vendor, vid)

async def normalize_and_resolve_route_lanes(
    db: AsyncSession,
    raw_lanes: Optional[List[Any]],
) -> List[dict]:
    """Validate location IDs against general_locations, enrich canonical names, and deduplicate lanes."""
    if not raw_lanes:
        return []
    parsed: List[tuple[int, int]] = []
    loc_ids = set()
    for lane in raw_lanes:
        if hasattr(lane, "model_dump"):
            lane = lane.model_dump()
        elif not isinstance(lane, dict):
            continue
        from_id = lane.get("from_location_id")
        to_id = lane.get("to_location_id")
        if from_id is None or to_id is None:
            raise AppException(status_code=400, error_code="INVALID_ROUTE_LANE", message="Each route lane must select both From and To locations.")
        from_int, to_int = int(from_id), int(to_id)
        if from_int == to_int:
            raise AppException(status_code=400, error_code="INVALID_ROUTE_LANE", message="From and To locations in a route lane cannot be the same.")
        loc_ids.add(from_int)
        loc_ids.add(to_int)
        parsed.append((from_int, to_int))

    if not parsed:
        return []

    loc_rows = (await db.execute(select(Location).where(Location.id.in_(loc_ids)))).scalars().all()
    loc_map = {loc.id: loc for loc in loc_rows}
    missing = [lid for lid in loc_ids if lid not in loc_map]
    if missing:
        raise AppException(status_code=400, error_code="LOCATION_NOT_FOUND", message=f"Selected location ID not found: {missing[0]}.")

    seen = set()
    resolved: List[dict] = []
    for f_id, t_id in parsed:
        if (f_id, t_id) in seen:
            continue
        seen.add((f_id, t_id))
        resolved.append({
            "from_location_id": f_id,
            "from_location_name": loc_map[f_id].name,
            "to_location_id": t_id,
            "to_location_name": loc_map[t_id].name,
        })
    return resolved


async def create_vendor(db: AsyncSession, data, office_id: Optional[int] = None) -> Vendor:
    data_dict = data.model_dump() if hasattr(data, "model_dump") else dict(data)
    if office_id and not data_dict.get("issuing_office_id"):
        data_dict["issuing_office_id"] = office_id
    eff_office_id = data_dict.get("issuing_office_id")
    data_dict["name"] = str(data_dict.get("name") or "").strip()
    await _ensure_unique_party(db, Vendor, "Vendor", "VENDOR_EXISTS", data_dict["name"], office_id=eff_office_id)
    data_dict["route_lanes"] = await normalize_and_resolve_route_lanes(db, data_dict.get("route_lanes"))
    entity = Vendor(**data_dict)
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

async def update_vendor(db: AsyncSession, vid: int, data) -> Vendor:
    entity = await _get_by_id(db, Vendor, vid)
    data_dict = data.model_dump(exclude_unset=True) if hasattr(data, "model_dump") else dict(data)
    if "name" in data_dict and data_dict["name"] is not None:
        data_dict["name"] = str(data_dict["name"]).strip()
        await _ensure_unique_party(db, Vendor, "Vendor", "VENDOR_EXISTS", data_dict["name"], office_id=entity.issuing_office_id, exclude_id=vid)
    if "route_lanes" in data_dict:
        data_dict["route_lanes"] = await normalize_and_resolve_route_lanes(db, data_dict.get("route_lanes"))

    # Synchronize is_active and account_status seamlessly
    if data_dict.get("is_active") is False and "account_status" not in data_dict:
        data_dict["account_status"] = "Inactive"
    elif data_dict.get("is_active") is True and "account_status" not in data_dict:
        if entity.account_status == "Inactive":
            data_dict["account_status"] = "Active"
    elif data_dict.get("account_status") == "Inactive" and "is_active" not in data_dict:
        data_dict["is_active"] = False
    elif data_dict.get("account_status") == "Active" and "is_active" not in data_dict:
        data_dict["is_active"] = True

    for k, v in data_dict.items():
        if hasattr(entity, k):
            setattr(entity, k, v)

    entity.updated_at = datetime.now(timezone.utc)

    # If name or is_active changed, sync the associated creditor Account & VehicleOwner
    acc_stmt = select(Account).where(Account.vendor_id == entity.id)
    if getattr(entity, "issuing_office_id", None) is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == entity.issuing_office_id)
    acc_res = await db.execute(acc_stmt)
    acc = acc_res.scalar_one_or_none()
    if acc:
        if "name" in data_dict and data_dict["name"]:
            acc.name = entity.name
            if acc.vehicle_owner_id:
                from app.tenant_db.models import VehicleOwner
                vo = await db.get(VehicleOwner, acc.vehicle_owner_id)
                if vo and (
                    getattr(entity, "issuing_office_id", None) is None
                    or vo.issuing_office_id == entity.issuing_office_id
                ):
                    vo.name = entity.name
        if "is_active" in data_dict:
            acc.is_active = entity.is_active

    if "name" in data_dict and data_dict["name"]:
        from app.tenant_db.models import VehicleOwner
        if entity.pan:
            vo_stmt = select(VehicleOwner).where(VehicleOwner.pan == entity.pan)
            if getattr(entity, "issuing_office_id", None) is not None:
                vo_stmt = vo_stmt.where(VehicleOwner.issuing_office_id == entity.issuing_office_id)
            vo_res = await db.execute(vo_stmt)
            for vo_match in vo_res.scalars().all():
                vo_match.name = entity.name

    await db.commit()
    await db.refresh(entity)
    return entity

async def delete_vendor(db: AsyncSession, vid: int) -> Vendor:
    entity = await _get_by_id(db, Vendor, vid)
    entity.is_active = False
    entity.account_status = "Inactive"
    entity.updated_at = datetime.now(timezone.utc)

    # Sync associated creditor Account
    acc_stmt = select(Account).where(Account.vendor_id == entity.id)
    if getattr(entity, "issuing_office_id", None) is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == entity.issuing_office_id)
    acc_res = await db.execute(acc_stmt)
    acc = acc_res.scalar_one_or_none()
    if acc:
        acc.is_active = False

    await db.commit()
    await db.refresh(entity)
    return entity
