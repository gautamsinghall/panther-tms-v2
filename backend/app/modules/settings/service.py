from typing import List, Optional, Union, Tuple, Dict, Any
from datetime import date, datetime, time, timedelta, timezone
from sqlalchemy import select, delete, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.errors import AppException
from app.core.security import get_password_hash
from app.tenant_db.models import User, Role, RolePermission, Branch, UserOfficeAssignment, EmailSetting, StaffEmailRecipient
from app.modules.settings.schemas import (
    RoleCreate, RoleUpdate, UserCreate, UserUpdate,
    EmailSettingUpdate, EmailTestRequest, StaffRecipientCreate, StaffRecipientUpdate
)
from app.services.email_service import send_smtp_email, build_test_email_html
from sqlalchemy import text

# --- Roles & Permissions Service ---

async def get_all_roles(db: AsyncSession) -> List[Role]:
    stmt = select(Role).options(selectinload(Role.permissions)).order_by(Role.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def create_new_role(db: AsyncSession, data: RoleCreate) -> Role:
    # Check duplicate
    stmt = select(Role).where(Role.name == data.name.strip())
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="ROLE_EXISTS", message=f"Role '{data.name}' already exists.")

    role = Role(
        name=data.name.strip(),
        description=data.description,
        is_system=False,
    )
    db.add(role)
    await db.flush()

    for perm in data.permissions:
        role_perm = RolePermission(
            role_id=role.id,
            module=perm.module.lower().strip(),
            feature=perm.feature.lower().strip(),
            permission=perm.permission.lower().strip(),
            is_allowed=perm.is_allowed,
        )
        db.add(role_perm)

    await db.commit()
    # Re-fetch with fresh selectinload to guarantee newly committed permissions are loaded
    stmt = select(Role).options(selectinload(Role.permissions)).where(Role.id == role.id)
    role = (await db.execute(stmt)).scalar_one()
    return role

async def update_existing_role(db: AsyncSession, role_id: int, data: RoleUpdate) -> Role:
    stmt = select(Role).options(selectinload(Role.permissions)).where(Role.id == role_id)
    role = (await db.execute(stmt)).scalar_one_or_none()
    if not role:
        raise AppException(status_code=404, error_code="ROLE_NOT_FOUND", message="Role not found.")

    if data.name:
        role.name = data.name.strip()
    if data.description is not None:
        role.description = data.description

    if data.permissions is not None:
        # Clear existing permissions and deduplicate new permissions
        await db.execute(delete(RolePermission).where(RolePermission.role_id == role.id))
        seen = set()
        for perm in data.permissions:
            key = (perm.module.lower().strip(), perm.feature.lower().strip(), perm.permission.lower().strip())
            if key in seen:
                continue
            seen.add(key)
            role_perm = RolePermission(
                role_id=role.id,
                module=key[0],
                feature=key[1],
                permission=key[2],
                is_allowed=perm.is_allowed,
            )
            db.add(role_perm)

    await db.commit()
    # Re-fetch with fresh selectinload to guarantee newly committed permissions are returned
    stmt = select(Role).options(selectinload(Role.permissions)).where(Role.id == role.id)
    refreshed_role = (await db.execute(stmt)).scalar_one()
    return refreshed_role

async def delete_existing_role(db: AsyncSession, role_id: int) -> None:
    stmt = select(Role).where(Role.id == role_id)
    role = (await db.execute(stmt)).scalar_one_or_none()
    if not role:
        raise AppException(status_code=404, error_code="ROLE_NOT_FOUND", message="Role not found.")
    if role.is_system:
        raise AppException(status_code=400, error_code="CANNOT_DELETE_SYSTEM_ROLE", message="System roles cannot be deleted.")

    await db.delete(role)
    await db.commit()

# --- Users Service ---

async def get_all_users(db: AsyncSession) -> List[User]:
    stmt = (
        select(User)
        .options(
            selectinload(User.custom_role),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.office),
        )
        .order_by(User.id)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def create_new_user(db: AsyncSession, data: UserCreate) -> User:
    email = data.email.lower().strip()
    stmt = select(User).where(User.email == email)
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="USER_EXISTS", message=f"User with email '{email}' already exists.")

    if data.role_id:
        role_stmt = select(Role).where(Role.id == data.role_id)
        if not (await db.execute(role_stmt)).scalar_one_or_none():
            raise AppException(status_code=400, error_code="ROLE_NOT_FOUND", message="Assigned role does not exist.")

    user = User(
        email=email,
        password_hash=get_password_hash(data.password),
        full_name=data.full_name.strip(),
        role=data.role,
        role_id=data.role_id,
        is_active=True,
    )
    db.add(user)
    await db.flush()

    # Handle issuing office assignments
    is_admin = (data.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER")
    all_active_branches = (await db.execute(
        select(Branch).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.id.asc())
    )).scalars().all()
    all_branch_ids = [b.id for b in all_active_branches]

    office_roles = getattr(data, "office_roles", None) or {}
    if is_admin:
        # Admin must have all issuing offices assigned by default
        office_ids = all_branch_ids
        default_id = data.default_office_id or (all_branch_ids[0] if all_branch_ids else None)
    else:
        office_ids = data.assigned_office_ids if data.assigned_office_ids is not None else []
        default_id = data.default_office_id
        if data.assigned_office_ids is None and all_branch_ids:
            office_ids = [all_branch_ids[0]]
            default_id = all_branch_ids[0]

    for oid in office_ids:
        is_def = (oid == default_id) if default_id else (oid == office_ids[0])
        assignment = UserOfficeAssignment(
            user_id=user.id,
            office_id=oid,
            role_id=None if is_admin else office_roles.get(oid),
            is_default=is_def,
        )
        db.add(assignment)

    await db.commit()
    refreshed = (await db.execute(
        select(User)
        .options(
            selectinload(User.custom_role),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.office),
        )
        .where(User.id == user.id)
    )).scalar_one()
    return refreshed

async def update_existing_user(
    db: AsyncSession,
    user_id: int,
    data: UserUpdate,
    current_user: Optional[User] = None,
) -> User:
    stmt = (
        select(User)
        .options(
            selectinload(User.custom_role),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.office),
        )
        .where(User.id == user_id)
    )
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user:
        raise AppException(status_code=404, error_code="USER_NOT_FOUND", message="User not found.")

    if data.is_active is False:
        # 1. Protect demo administrator from deactivation
        if user.email.lower().strip() == settings.DEMO_ADMIN_EMAIL.lower().strip():
            raise AppException(
                status_code=400,
                error_code="CANNOT_DEACTIVATE_DEMO_ADMIN",
                message="The demo administrator account cannot be deactivated.",
            )
        # 2. Protect current user from self-deactivation
        if current_user and current_user.id == user.id:
            raise AppException(
                status_code=400,
                error_code="CANNOT_DEACTIVATE_SELF",
                message="You cannot deactivate your own account.",
            )
        # 3. Protect last remaining active Company Admin
        if user.role == "COMPANY_ADMIN":
            active_admins_stmt = select(func.count(User.id)).where(
                User.role == "COMPANY_ADMIN",
                User.is_active == True,
                User.id != user.id,
            )
            active_admins_count = (await db.execute(active_admins_stmt)).scalar() or 0
            if active_admins_count == 0:
                raise AppException(
                    status_code=400,
                    error_code="CANNOT_DEACTIVATE_LAST_ADMIN",
                    message="Cannot deactivate the only active Company Administrator.",
                )

    if data.full_name:
        user.full_name = data.full_name.strip()
    if data.role is not None:
        user.role = data.role
    if data.role_id is not None:
        user.role_id = data.role_id if (user.role or "").upper().strip() != "COMPANY_ADMIN" else None
    if data.is_active is not None:
        user.is_active = data.is_active
    if data.password:
        user.password_hash = get_password_hash(data.password)

    is_admin = (user.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER")
    all_active_branches = (await db.execute(
        select(Branch).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.id.asc())
    )).scalars().all()
    all_branch_ids = [b.id for b in all_active_branches]

    office_roles = getattr(data, "office_roles", None) or {}
    if is_admin:
        # Company Admin must have all issuing offices assigned by default
        await db.execute(delete(UserOfficeAssignment).where(UserOfficeAssignment.user_id == user.id))
        default_id = data.default_office_id or (all_branch_ids[0] if all_branch_ids else None)
        for oid in all_branch_ids:
            is_def = (oid == default_id)
            assignment = UserOfficeAssignment(user_id=user.id, office_id=oid, is_default=is_def)
            db.add(assignment)
    elif data.assigned_office_ids is not None:
        await db.execute(delete(UserOfficeAssignment).where(UserOfficeAssignment.user_id == user.id))
        office_ids = data.assigned_office_ids
        default_id = data.default_office_id or (office_ids[0] if office_ids else None)
        for oid in office_ids:
            is_def = (oid == default_id)
            assignment = UserOfficeAssignment(
                user_id=user.id,
                office_id=oid,
                role_id=office_roles.get(oid),
                is_default=is_def,
            )
            db.add(assignment)
    elif office_roles:
        for a in (user.office_assignments or []):
            if a.office_id in office_roles:
                a.role_id = office_roles[a.office_id]

    await db.commit()
    refreshed = (await db.execute(
        select(User)
        .options(
            selectinload(User.custom_role),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.office),
        )
        .where(User.id == user.id)
    )).scalar_one()
    return refreshed


# --- Series Categories ---

from app.tenant_db.models import SeriesCategory, SeriesMaster, AdminSetting, UserActivity
from app.modules.settings.schemas import (
    SeriesCategoryCreate, SeriesCategoryUpdate,
    SeriesMasterCreate, SeriesMasterUpdate,
    AdminSettingItem
)

async def get_all_series_categories(db: AsyncSession) -> List[SeriesCategory]:
    stmt = select(SeriesCategory).order_by(SeriesCategory.name)
    result = await db.execute(stmt)
    cats = list(result.scalars().all())
    if len(cats) == 0:
        categories = [
            {"code": "TRANSPORT", "name": "Transport Documents", "description": "LR, Hire Challan, POD, Dispatch"},
            {"code": "BILLING", "name": "Customer Invoicing", "description": "Transport Invoices, General Invoices, Proforma"},
            {"code": "ACCOUNTS", "name": "Accounting Vouchers", "description": "Purchases, Receipts, Payments, Notes, Contra"},
        ]
        for c in categories:
            cat_obj = SeriesCategory(
                name=c["name"],
                code=c["code"],
                description=c["description"],
                is_active=True,
            )
            db.add(cat_obj)
        await db.commit()
        result = await db.execute(stmt)
        cats = list(result.scalars().all())
    return cats

async def create_series_category(db: AsyncSession, data: SeriesCategoryCreate) -> SeriesCategory:
    stmt = select(SeriesCategory).where(SeriesCategory.code == data.code.upper().strip())
    if (await db.execute(stmt)).scalar_one_or_none():
        raise AppException(status_code=409, error_code="SERIES_CAT_EXISTS", message=f"Series category '{data.code}' already exists.")

    cat = SeriesCategory(
        name=data.name.strip(),
        code=data.code.upper().strip(),
        description=data.description,
        is_active=data.is_active,
    )
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return cat

async def update_series_category(db: AsyncSession, cat_id: int, data: SeriesCategoryUpdate) -> SeriesCategory:
    cat = (await db.execute(select(SeriesCategory).where(SeriesCategory.id == cat_id))).scalar_one_or_none()
    if not cat:
        raise AppException(status_code=404, error_code="SERIES_CAT_NOT_FOUND", message="Series category not found.")

    if data.name:
        cat.name = data.name.strip()
    if data.code:
        cat.code = data.code.upper().strip()
    if data.description is not None:
        cat.description = data.description
    if data.is_active is not None:
        cat.is_active = data.is_active

    await db.commit()
    await db.refresh(cat)
    return cat

async def delete_series_category(db: AsyncSession, cat_id: int) -> None:
    cat = (await db.execute(select(SeriesCategory).where(SeriesCategory.id == cat_id))).scalar_one_or_none()
    if not cat:
        raise AppException(status_code=404, error_code="SERIES_CAT_NOT_FOUND", message="Series category not found.")
    await db.delete(cat)
    await db.commit()


# --- Series Masters ---
from app.modules.settings.series_service import (
    compute_series_display_data,
    MANDATORY_MANUAL_DOC_TYPES,
    DOC_TYPE_ALIASES,
    initialize_all_standard_series,
    check_series_status,
    get_real_voucher_usage,
    STANDARD_VOUCHER_METADATA,
    resolve_series_branch_code,
    replace_hq_prefix,
    replace_hq_series_name,
)
from app.tenant_db.session import current_tenant_company_code

async def get_all_series_masters(
    db: AsyncSession,
    office_id: Optional[int] = None,
    company_code: Optional[str] = None,
) -> List[dict]:
    from app.modules.settings.series_service import _auto_provision_automatic_series
    from app.tenant_db.models import Branch
    eff_cc = (company_code or current_tenant_company_code.get() or "").upper().strip()

    stmt = (
        select(SeriesMaster)
        .options(
            selectinload(SeriesMaster.category),
            selectinload(SeriesMaster.issuing_office),
        )
        .order_by(SeriesMaster.document_type)
    )
    if office_id:
        stmt = stmt.where(SeriesMaster.issuing_office_id == office_id)
    result = await db.execute(stmt)
    series_list = list(result.scalars().all())

    # Heal any mistakenly auto-provisioned JOB- prefixes for TRIP_ADVANCE / TRIP_EXPENSE
    healed = False
    for s in series_list:
        doc_u = (s.document_type or "").upper()
        if doc_u in ("TRIP_ADVANCE", "TRIP_EXPENSE") and (s.prefix or "").startswith("JOB-") and (s.current_number or 0) == 0:
            br_code = ""
            if s.issuing_office_id:
                br_obj = await db.get(Branch, s.issuing_office_id)
                if br_obj and br_obj.code:
                    resolved = resolve_series_branch_code(
                        br_obj.code, company_code=eff_cc, branch_id=br_obj.id
                    )
                    if resolved:
                        br_code = f"{resolved}-"
            tag = "ADV" if doc_u == "TRIP_ADVANCE" else "EXP"
            s.prefix = f"{br_code}{tag}-"
            s.series_name = f"{br_code.rstrip('-')} {tag}".strip()
            healed = True

    # Ensure automatic series for TRIP_ADVANCE & TRIP_EXPENSE exist when series are configured
    if series_list:
        existing_types = {(s.document_type or "").upper() for s in series_list}
        target_office = office_id or series_list[0].issuing_office_id
        for req_doc in ("TRIP_ADVANCE", "TRIP_EXPENSE"):
            if req_doc not in existing_types:
                await _auto_provision_automatic_series(
                    db, req_doc, issuing_office_id=target_office, company_code=eff_cc
                )
                healed = True

    if healed:
        await db.commit()
        result = await db.execute(stmt)
        series_list = list(result.scalars().all())

    out = []
    healed_hq = False
    now_utc = datetime.now(timezone.utc)
    for s in series_list:
        real_usage = await get_real_voucher_usage(db, s.document_type, prefix=s.prefix, issuing_office_id=s.issuing_office_id)
        if (s.prefix or "").upper().startswith("HQ-") and (s.current_number or 0) == 0 and real_usage.get("count", 0) == 0:
            office_code = s.issuing_office.code if s.issuing_office else None
            target_code = resolve_series_branch_code(
                office_code, company_code=eff_cc, branch_id=s.issuing_office_id
            )
            if target_code and target_code != "HQ":
                s.prefix = replace_hq_prefix(s.prefix, target_code)
                s.series_name = replace_hq_series_name(s.series_name, target_code)
                healed_hq = True
        disp = compute_series_display_data(s, real_usage=real_usage)
        out.append({
            "id": s.id,
            "category_id": s.category_id,
            "category_name": s.category.name if s.category else None,
            "issuing_office_id": s.issuing_office_id,
            "issuing_office_name": s.issuing_office.name if s.issuing_office else None,
            "document_type": s.document_type,
            "prefix": s.prefix,
            "suffix": s.suffix or "",
            "starting_number": s.starting_number,
            "current_number": disp["current_number"],
            "end_number": s.end_number,
            "include_month": bool(getattr(s, "include_month", False)),
            "number_length": max(1, min(12, int(getattr(s, "number_length", 4) or 4))),
            "financial_year": s.financial_year,
            "series_mode": disp["series_mode"],
            "series_name": s.series_name,
            "is_default": bool(s.is_default),
            "last_used_formatted": disp["last_used_formatted"],
            "next_number": disp["next_number"],
            "next_number_formatted": disp["next_number_formatted"],
            "is_mandatory_manual": disp["is_mandatory_manual"],
            "is_active": s.is_active,
            "created_at": s.created_at or now_utc,
            "updated_at": s.updated_at or now_utc,
        })
    if healed_hq:
        await db.commit()
    return out

async def create_series_master(db: AsyncSession, data: SeriesMasterCreate) -> dict:
    raw_doc = data.document_type.upper().strip()
    norm_doc = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    is_mandatory = norm_doc in MANDATORY_MANUAL_DOC_TYPES

    mode = (data.series_mode or ("MANUAL" if is_mandatory else "AUTOMATIC")).upper().strip()
    if is_mandatory and mode != "MANUAL":
        readable_title = norm_doc.replace("_", " ").title()
        raise AppException(
            status_code=400,
            error_code="INVALID_SERIES_MODE",
            message=f"Manual series is mandatory for {readable_title} and cannot be set to Automatic."
        )

    if data.is_default:
        stmt = select(SeriesMaster).where(SeriesMaster.document_type == norm_doc)
        if data.issuing_office_id is not None:
            stmt = stmt.where(SeriesMaster.issuing_office_id == data.issuing_office_id)
        else:
            stmt = stmt.where(SeriesMaster.issuing_office_id.is_(None))
        all_same = (await db.execute(stmt)).scalars().all()
        for os in all_same:
            os.is_default = False
            db.add(os)

    series = SeriesMaster(
        category_id=data.category_id,
        issuing_office_id=data.issuing_office_id,
        document_type=norm_doc,
        series_name=data.series_name.strip() if data.series_name else None,
        prefix=data.prefix.strip(),
        suffix=data.suffix or "",
        starting_number=data.starting_number,
        current_number=data.current_number if data.current_number is not None else (data.starting_number - 1),
        end_number=data.end_number,
        include_month=bool(data.include_month),
        number_length=max(1, min(12, int(data.number_length or 4))),
        financial_year=data.financial_year.strip(),
        series_mode=mode,
        is_default=bool(data.is_default),
        is_active=data.is_active,
    )
    db.add(series)
    await db.flush()
    created_id = series.id
    await db.commit()
    series = (await db.execute(
        select(SeriesMaster)
        .options(
            selectinload(SeriesMaster.category),
            selectinload(SeriesMaster.issuing_office),
        )
        .where(SeriesMaster.id == created_id)
    )).scalar_one()

    cat_name = series.category.name if series.category else None
    office_name = series.issuing_office.name if series.issuing_office else None

    real_usage = await get_real_voucher_usage(db, series.document_type, prefix=series.prefix, issuing_office_id=series.issuing_office_id)
    disp = compute_series_display_data(series, real_usage=real_usage)
    return {
        "id": series.id,
        "category_id": series.category_id,
        "category_name": cat_name,
        "issuing_office_id": series.issuing_office_id,
        "issuing_office_name": office_name,
        "document_type": series.document_type,
        "series_name": series.series_name,
        "prefix": series.prefix,
        "suffix": series.suffix or "",
        "starting_number": series.starting_number,
        "current_number": disp["current_number"],
        "end_number": series.end_number,
        "include_month": bool(getattr(series, "include_month", False)),
        "number_length": max(1, min(12, int(getattr(series, "number_length", 4) or 4))),
        "financial_year": series.financial_year,
        "series_mode": disp["series_mode"],
        "is_default": bool(series.is_default),
        "last_used_formatted": disp["last_used_formatted"],
        "next_number": disp["next_number"],
        "next_number_formatted": disp["next_number_formatted"],
        "is_mandatory_manual": disp["is_mandatory_manual"],
        "is_active": series.is_active,
        "created_at": series.created_at,
        "updated_at": series.updated_at,
    }

async def update_series_master(db: AsyncSession, series_id: int, data: SeriesMasterUpdate) -> dict:
    series = (await db.execute(
        select(SeriesMaster)
        .options(
            selectinload(SeriesMaster.category),
            selectinload(SeriesMaster.issuing_office),
        )
        .where(SeriesMaster.id == series_id)
    )).scalar_one_or_none()
    if not series:
        raise AppException(status_code=404, error_code="SERIES_NOT_FOUND", message="Series master not found.")

    target_doc = (data.document_type.upper().strip() if data.document_type else series.document_type.upper().strip())
    norm_doc = DOC_TYPE_ALIASES.get(target_doc, target_doc)
    is_mandatory = norm_doc in MANDATORY_MANUAL_DOC_TYPES

    if data.series_mode is not None:
        req_mode = data.series_mode.upper().strip()
        if is_mandatory and req_mode != "MANUAL":
            readable_title = norm_doc.replace("_", " ").title()
            raise AppException(
                status_code=400,
                error_code="INVALID_SERIES_MODE",
                message=f"Manual series is mandatory for {readable_title} and cannot be set to Automatic."
            )
        series.series_mode = req_mode
    elif is_mandatory:
        series.series_mode = "MANUAL"

    if data.is_default is not None:
        if data.is_default:
            target_office = data.issuing_office_id if data.issuing_office_id is not None else series.issuing_office_id
            stmt = select(SeriesMaster).where(SeriesMaster.document_type == series.document_type)
            if target_office is not None:
                stmt = stmt.where(SeriesMaster.issuing_office_id == target_office)
            else:
                stmt = stmt.where(SeriesMaster.issuing_office_id.is_(None))
            all_same = (await db.execute(stmt)).scalars().all()
            for os in all_same:
                if os.id != series.id:
                    os.is_default = False
                    db.add(os)
        series.is_default = bool(data.is_default)

    if data.series_name is not None:
        series.series_name = data.series_name.strip() if data.series_name else None
    if data.category_id is not None:
        series.category_id = data.category_id
    if data.issuing_office_id is not None:
        series.issuing_office_id = data.issuing_office_id
    if data.document_type:
        series.document_type = norm_doc
    if data.prefix is not None:
        series.prefix = data.prefix.strip()
    if data.suffix is not None:
        series.suffix = data.suffix.strip()
    if data.starting_number is not None:
        series.starting_number = data.starting_number
    if data.current_number is not None:
        series.current_number = data.current_number
    if data.end_number is not None:
        series.end_number = data.end_number
    if data.include_month is not None:
        series.include_month = bool(data.include_month)
    if data.number_length is not None:
        series.number_length = max(1, min(12, int(data.number_length)))
    if data.financial_year:
        series.financial_year = data.financial_year.strip()
    if data.is_active is not None:
        series.is_active = data.is_active

    await db.commit()
    series = (await db.execute(
        select(SeriesMaster)
        .options(
            selectinload(SeriesMaster.category),
            selectinload(SeriesMaster.issuing_office),
        )
        .where(SeriesMaster.id == series_id)
    )).scalar_one()
    real_usage = await get_real_voucher_usage(db, series.document_type, prefix=series.prefix, issuing_office_id=series.issuing_office_id)
    disp = compute_series_display_data(series, real_usage=real_usage)
    return {
        "id": series.id,
        "category_id": series.category_id,
        "category_name": series.category.name if series.category else None,
        "issuing_office_id": series.issuing_office_id,
        "issuing_office_name": series.issuing_office.name if series.issuing_office else None,
        "document_type": series.document_type,
        "series_name": series.series_name,
        "prefix": series.prefix,
        "suffix": series.suffix or "",
        "starting_number": series.starting_number,
        "current_number": disp["current_number"],
        "end_number": series.end_number,
        "include_month": bool(getattr(series, "include_month", False)),
        "number_length": max(1, min(12, int(getattr(series, "number_length", 4) or 4))),
        "financial_year": series.financial_year,
        "series_mode": disp["series_mode"],
        "is_default": bool(series.is_default),
        "last_used_formatted": disp["last_used_formatted"],
        "next_number": disp["next_number"],
        "next_number_formatted": disp["next_number_formatted"],
        "is_mandatory_manual": disp["is_mandatory_manual"],
        "is_active": series.is_active,
        "created_at": series.created_at,
        "updated_at": series.updated_at,
    }

async def delete_series_master(db: AsyncSession, series_id: int) -> None:
    from app.modules.settings.series_service import (
        DOC_TYPE_ALIASES,
        compute_series_display_data,
        get_real_voucher_usage,
    )

    series = (await db.execute(select(SeriesMaster).where(SeriesMaster.id == series_id))).scalar_one_or_none()
    if not series:
        raise AppException(status_code=404, error_code="SERIES_NOT_FOUND", message="Series master not found.")

    real_usage = await get_real_voucher_usage(
        db, series.document_type, prefix=series.prefix, issuing_office_id=series.issuing_office_id
    )
    disp = compute_series_display_data(series, real_usage=real_usage)
    if (real_usage.get("count") or 0) > 0 or disp["current_number"] > 0:
        raise AppException(
            status_code=400,
            error_code="SERIES_IN_USE",
            message="This series has already been used to issue vouchers and cannot be deleted.",
        )

    raw_doc = (series.document_type or "").upper().strip()
    norm_doc = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    office_filter = (
        SeriesMaster.issuing_office_id == series.issuing_office_id
        if series.issuing_office_id is not None
        else SeriesMaster.issuing_office_id.is_(None)
    )
    sibling_rows = (
        await db.execute(
            select(SeriesMaster)
            .where(SeriesMaster.id != series.id, office_filter, SeriesMaster.is_active == True)
            .order_by(SeriesMaster.is_default.desc(), SeriesMaster.id.asc())
        )
    ).scalars().all()
    same_category_siblings = [
        r
        for r in sibling_rows
        if DOC_TYPE_ALIASES.get((r.document_type or "").upper().strip(), (r.document_type or "").upper().strip()) == norm_doc
    ]

    if (series.series_mode or "").upper().strip() == "AUTOMATIC" and not same_category_siblings:
        raise AppException(
            status_code=400,
            error_code="AUTOMATIC_SERIES_REPLACEMENT_REQUIRED",
            message="An automatic series can only be deleted after another series of the same document category is created.",
        )

    if series.is_default and same_category_siblings and not any(r.is_default for r in same_category_siblings):
        same_category_siblings[0].is_default = True

    await db.delete(series)
    await db.commit()

async def get_manual_series_ranges(db: AsyncSession, document_type: str, office_id: Optional[int] = None) -> dict:
    from app.modules.settings.series_service import get_manual_series_ranges as s_get_ranges
    return await s_get_ranges(db, document_type, issuing_office_id=office_id)

async def set_default_series(db: AsyncSession, series_id: int) -> dict:
    series = (await db.execute(select(SeriesMaster).where(SeriesMaster.id == series_id))).scalar_one_or_none()
    if not series:
        raise AppException(status_code=404, error_code="SERIES_NOT_FOUND", message="Series master not found.")

    stmt = select(SeriesMaster).where(SeriesMaster.document_type == series.document_type)
    if series.issuing_office_id is not None:
        stmt = stmt.where(SeriesMaster.issuing_office_id == series.issuing_office_id)
    else:
        stmt = stmt.where(SeriesMaster.issuing_office_id.is_(None))
    all_same = (await db.execute(stmt)).scalars().all()
    for os in all_same:
        os.is_default = (os.id == series.id)
        db.add(os)
    await db.commit()
    return {"message": "Default series updated successfully."}


# --- Admin Settings ---

async def get_admin_settings(
    db: AsyncSession, office_id: Optional[int] = None
) -> List[AdminSetting]:
    stmt = select(AdminSetting).order_by(AdminSetting.setting_key)
    if office_id is not None:
        stmt = stmt.where(AdminSetting.issuing_office_id == office_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())

async def update_admin_settings(
    db: AsyncSession, settings_items: List[AdminSettingItem], office_id: Optional[int] = None
) -> List[AdminSetting]:
    for item in settings_items:
        stmt = select(AdminSetting).where(AdminSetting.setting_key == item.setting_key)
        if office_id is not None:
            stmt = stmt.where(AdminSetting.issuing_office_id == office_id)
        else:
            stmt = stmt.where(AdminSetting.issuing_office_id.is_(None))
        res = await db.execute(stmt)
        record = res.scalar_one_or_none()
        if record:
            record.setting_value = item.setting_value
            if item.category:
                record.category = item.category
            if item.description:
                record.description = item.description
        else:
            db.add(AdminSetting(
                issuing_office_id=office_id,
                setting_key=item.setting_key,
                setting_value=item.setting_value,
                category=item.category,
                description=item.description,
            ))
    await db.commit()
    return await get_admin_settings(db, office_id=office_id)


# --- User Activity (Audit Log) ---
from app.services.activity_logger import (
    log_activity, query_activity_logs, get_activity_stats as calc_activity_stats,
    get_activity_filters as fetch_activity_filters
)

async def log_user_activity(
    db: AsyncSession,
    user: Optional[User] = None,
    action: str = "",
    module: str = "",
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    details: Optional[str] = None,
    ip_address: Optional[str] = None,
    entity_identifier: Optional[str] = None,
    office_id: Optional[int] = None,
    office_name: Optional[str] = None,
    office_code: Optional[str] = None,
    status: str = "SUCCESS",
    details_json: Optional[dict] = None,
) -> Optional[UserActivity]:
    return await log_activity(
        db=db,
        user=user,
        action=action,
        module=module,
        entity_type=entity_type,
        entity_id=entity_id,
        entity_identifier=entity_identifier,
        office_id=office_id,
        office_name=office_name,
        office_code=office_code,
        details=details,
        details_json=details_json,
        ip_address=ip_address,
        status=status,
    )

async def get_activity_logs(
    db: AsyncSession,
    current_user: Optional[User] = None,
    office_id: Optional[Union[int, str]] = None,
    header_office_id: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    module: Optional[str] = None,
    user_email: Optional[str] = None,
    action: Optional[str] = None,
    entity_type: Optional[str] = None,
    entity_identifier: Optional[str] = None,
    search: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> Tuple[List[UserActivity], int]:
    # Fallback user if not passed (e.g. legacy callers)
    acting_user = current_user
    if not acting_user:
        acting_user = User(role="COMPANY_ADMIN", email="system@panthertms.com", full_name="Company Administrator")

    return await query_activity_logs(
        db=db,
        current_user=acting_user,
        office_id=office_id,
        header_office_id=header_office_id,
        module=module,
        action=action,
        entity_type=entity_type,
        entity_identifier=entity_identifier,
        user_email=user_email,
        search=search,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )

async def get_activity_stats_service(
    db: AsyncSession,
    current_user: User,
    office_id: Optional[Union[int, str]] = None,
    header_office_id: Optional[str] = None,
) -> dict:
    return await calc_activity_stats(db, current_user, office_id=office_id, header_office_id=header_office_id)

async def get_activity_filters_service(
    db: AsyncSession,
    current_user: User,
    office_id: Optional[int] = None,
) -> dict:
    return await fetch_activity_filters(db, current_user, office_id=office_id)


# ==========================================================================
# Email Settings & Staff Notification Recipients Service
# ==========================================================================

async def get_email_setting(
    db: AsyncSession, office_id: Optional[int] = None
) -> EmailSetting:
    """Retrieves tenant outbound email gateway settings, creating defaults if missing."""
    stmt = select(EmailSetting)
    if office_id is not None:
        stmt = stmt.where(EmailSetting.issuing_office_id == office_id)
    setting = (await db.execute(stmt.limit(1))).scalar_one_or_none()
    if not setting:
        setting = EmailSetting(
            issuing_office_id=office_id,
            smtp_host="smtp.gmail.com",
            smtp_port=587,
            sender_email="notifications@panthertms.com",
            sender_name="PantherTMS Dispatch",
            use_tls=True,
            use_ssl=False,
            is_active=True,
        )
        db.add(setting)
        await db.commit()
        await db.refresh(setting)
    return setting


async def update_email_setting(
    db: AsyncSession, data: EmailSettingUpdate, office_id: Optional[int] = None
) -> EmailSetting:
    """Updates outbound SMTP credentials and configuration."""
    setting = await get_email_setting(db, office_id=office_id)

    setting.smtp_host = data.smtp_host.strip()
    setting.smtp_port = data.smtp_port
    if data.smtp_user is not None:
        setting.smtp_user = data.smtp_user.strip() if data.smtp_user else None
    if data.smtp_password is not None and data.smtp_password.strip():
        setting.smtp_password = data.smtp_password.strip()
    setting.sender_email = str(data.sender_email).strip().lower()
    setting.sender_name = data.sender_name.strip()
    setting.use_tls = data.use_tls
    setting.use_ssl = data.use_ssl
    setting.is_active = data.is_active
    setting.updated_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(setting)
    return setting


async def send_test_email_service(
    db: AsyncSession, req: EmailTestRequest, office_id: Optional[int] = None
) -> Tuple[bool, str]:
    """Dispatches a verification test email using saved or submitted SMTP settings."""
    saved_setting = await get_email_setting(db, office_id=office_id)

    host = req.smtp_host or saved_setting.smtp_host
    port = req.smtp_port or saved_setting.smtp_port
    user = req.smtp_user if req.smtp_user is not None else saved_setting.smtp_user
    password = req.smtp_password if (req.smtp_password is not None and req.smtp_password.strip()) else saved_setting.smtp_password
    sender_email = str(req.sender_email) if req.sender_email else saved_setting.sender_email
    sender_name = req.sender_name or saved_setting.sender_name
    use_tls = req.use_tls if req.use_tls is not None else saved_setting.use_tls
    use_ssl = req.use_ssl if req.use_ssl is not None else getattr(saved_setting, "use_ssl", False)

    html_content = build_test_email_html(
        sender_name=sender_name,
        sender_email=sender_email,
        smtp_host=host,
        smtp_port=port,
    )

    success, message = await send_smtp_email(
        smtp_host=host,
        smtp_port=port,
        sender_email=sender_email,
        to_email=str(req.recipient_email),
        subject="PantherTMS SMTP Gateway Test — Connection Verified",
        html_content=html_content,
        text_content=f"PantherTMS SMTP Test Email. Host: {host}:{port}, Sender: {sender_email}.",
        sender_name=sender_name,
        smtp_user=user,
        smtp_password=password,
        use_tls=use_tls,
        use_ssl=use_ssl,
        timeout=12,
    )
    return success, message


# --- Staff Email Recipients ---

def _format_recipient_response(r: StaffEmailRecipient) -> dict:
    types_list = [t.strip() for t in (r.notification_types or "").split(",") if t.strip()]
    return {
        "id": r.id,
        "name": r.name,
        "email": r.email,
        "department": r.department,
        "designation": r.designation,
        "notification_types": types_list,
        "is_active": r.is_active,
        "created_at": r.created_at,
        "updated_at": r.updated_at,
    }


async def list_staff_recipients(
    db: AsyncSession, office_id: Optional[int] = None
) -> List[dict]:
    """Retrieves all staff email recipients."""
    stmt = select(StaffEmailRecipient).order_by(StaffEmailRecipient.department.asc(), StaffEmailRecipient.name.asc())
    if office_id is not None:
        stmt = stmt.where(StaffEmailRecipient.issuing_office_id == office_id)
    rows = (await db.execute(stmt)).scalars().all()
    return [_format_recipient_response(r) for r in rows]


async def create_staff_recipient(
    db: AsyncSession, data: StaffRecipientCreate, office_id: Optional[int] = None
) -> dict:
    """Creates a new staff email recipient for alert routing."""
    clean_email = str(data.email).strip().lower()

    # Check duplicate
    stmt = select(StaffEmailRecipient).where(StaffEmailRecipient.email == clean_email)
    if office_id is not None:
        stmt = stmt.where(StaffEmailRecipient.issuing_office_id == office_id)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        raise AppException(
            status_code=409,
            error_code="RECIPIENT_ALREADY_EXISTS",
            message=f"Staff email '{clean_email}' is already registered as an alert recipient."
        )

    types_str = ",".join(data.notification_types) if data.notification_types else "lr_booking,invoicing,pod_delivery"
    recipient = StaffEmailRecipient(
        issuing_office_id=office_id,
        name=data.name.strip(),
        email=clean_email,
        department=data.department.strip() if data.department else "Operations",
        designation=data.designation.strip() if data.designation else None,
        notification_types=types_str,
        is_active=data.is_active,
    )
    db.add(recipient)
    await db.commit()
    await db.refresh(recipient)
    return _format_recipient_response(recipient)


async def update_staff_recipient(db: AsyncSession, recipient_id: int, data: StaffRecipientUpdate) -> dict:
    """Updates an existing staff recipient profile or subscription topics."""
    stmt = select(StaffEmailRecipient).where(StaffEmailRecipient.id == recipient_id)
    recipient = (await db.execute(stmt)).scalar_one_or_none()
    if not recipient:
        raise AppException(status_code=404, error_code="RECIPIENT_NOT_FOUND", message="Staff recipient not found.")

    if data.name is not None:
        recipient.name = data.name.strip()
    if data.email is not None:
        clean_email = str(data.email).strip().lower()
        # Verify uniqueness within office
        dup_stmt = select(StaffEmailRecipient).where(
            StaffEmailRecipient.email == clean_email,
            StaffEmailRecipient.id != recipient_id
        )
        if getattr(recipient, "issuing_office_id", None) is not None:
            dup_stmt = dup_stmt.where(StaffEmailRecipient.issuing_office_id == recipient.issuing_office_id)
        if (await db.execute(dup_stmt)).scalar_one_or_none():
            raise AppException(status_code=409, error_code="EMAIL_EXISTS", message=f"Email '{clean_email}' is already in use by another recipient.")
        recipient.email = clean_email
    if data.department is not None:
        recipient.department = data.department.strip() if data.department else None
    if data.designation is not None:
        recipient.designation = data.designation.strip() if data.designation else None
    if data.notification_types is not None:
        recipient.notification_types = ",".join(data.notification_types)
    if data.is_active is not None:
        recipient.is_active = data.is_active

    recipient.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(recipient)
    return _format_recipient_response(recipient)


async def delete_staff_recipient(db: AsyncSession, recipient_id: int) -> None:
    """Deletes a staff email recipient."""
    stmt = select(StaffEmailRecipient).where(StaffEmailRecipient.id == recipient_id)
    recipient = (await db.execute(stmt)).scalar_one_or_none()
    if not recipient:
        raise AppException(status_code=404, error_code="RECIPIENT_NOT_FOUND", message="Staff recipient not found.")

    await db.delete(recipient)
    await db.commit()



