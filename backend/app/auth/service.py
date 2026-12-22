from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.errors import UnauthorizedException, AppException
from app.core.security import verify_password, create_access_token, create_refresh_token, decode_token
from app.control.models import Tenant
from app.tenant_db.models import User, Role
from app.auth.schemas import LoginRequest, TokenResponse, RefreshTokenRequest, OfficeSummary, UserAuthSummary
from app.auth.navigation import build_user_navigation

async def authenticate_user(
    db: AsyncSession,
    tenant: Tenant,
    login_data: LoginRequest
) -> TokenResponse:
    email = login_data.email.lower().strip()
    from app.tenant_db.models import UserOfficeAssignment
    stmt = (
        select(User)
        .options(
            selectinload(User.custom_role).selectinload(Role.permissions),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.office),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.role).selectinload(Role.permissions),
        )
        .where(User.email == email)
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise UnauthorizedException("Invalid email or password.")

    if not verify_password(login_data.password, user.password_hash):
        raise UnauthorizedException("Invalid email or password.")

    if not user.is_active:
        # Auto-reactivate demo administrator unconditionally
        if (
            email == settings.DEMO_ADMIN_EMAIL.lower().strip()
            or (user.email and user.email.lower().strip() == settings.DEMO_ADMIN_EMAIL.lower().strip())
        ):
            user.is_active = True
            await db.commit()
            await db.refresh(user)
        else:
            raise AppException(status_code=403, error_code="USER_INACTIVE", message="User account is inactive.")

    tenant_id_str = tenant.tenant_id
    company_code_str = tenant.company_code

    custom_role_name = user.custom_role.name if getattr(user, 'custom_role', None) else None
    display_designation = custom_role_name or ("Company Admin" if user.role == "COMPANY_ADMIN" else "Employee")
    user_summary = UserAuthSummary(
        id=user.id,
        email=user.email,
        full_name=user.full_name or user.email.split("@")[0],
        role=user.role,
        designation=display_designation,
        is_active=user.is_active,
    )

    access_token = create_access_token(
        subject=str(user.id),
        tenant_id=tenant_id_str,
        company_code=company_code_str,
        role=user.role,
        extra_claims={
            "email": user.email,
            "full_name": user.full_name,
            "designation": display_designation,
            "tenant_id": tenant_id_str,
            "company_code": company_code_str,
        }
    )

    refresh_token = create_refresh_token(
        subject=str(user.id),
        tenant_id=tenant_id_str,
        company_code=company_code_str,
    )

    offices_list, active_office_summary = await get_user_office_context(db, user)
    navigation = build_user_navigation(
        current_user=user,
        tenant=tenant,
        active_office_id=active_office_summary.id if active_office_summary else None,
    )

    try:
        from app.services.activity_logger import log_activity
        await log_activity(
            db=db,
            user=user,
            action="USER_LOGIN",
            module="auth",
            entity_type="User",
            entity_id=str(user.id),
            entity_identifier=user.email,
            office_id=active_office_summary.id if active_office_summary else None,
            office_name=active_office_summary.name if active_office_summary else None,
            office_code=active_office_summary.code if active_office_summary else None,
            details=f"User {user.email} logged in successfully",
            details_json={
                "email": user.email,
                "role": user.role,
                "active_office": active_office_summary.name if active_office_summary else None,
            },
            commit=True,
        )
    except Exception:
        pass

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        tenant_id=tenant_id_str,
        company_code=company_code_str,
        tenant_name=tenant.company_name,
        user=user_summary,
        assigned_offices=offices_list,
        active_office=active_office_summary,
        navigation=navigation,
    )

async def get_user_office_context(db: AsyncSession, user: User) -> tuple[list[OfficeSummary], Optional[OfficeSummary]]:
    from sqlalchemy.orm import raiseload
    from app.tenant_db.models import Branch, UserOfficeAssignment

    offices_list = []
    active_summary = None

    is_admin = (user.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER")
    if is_admin:
        all_brs = (await db.execute(
            select(Branch).options(raiseload("*")).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.name)
        )).scalars().all()
        def_id = next((a.office_id for a in (getattr(user, "office_assignments", None) or []) if a.is_default), None)
        if def_id is None:
            def_assign = (await db.execute(
                select(UserOfficeAssignment.office_id).where(
                    UserOfficeAssignment.user_id == user.id,
                    UserOfficeAssignment.is_default == True,
                ).limit(1)
            )).scalar_one_or_none()
            def_id = def_assign

        for b in all_brs:
            is_def = (b.id == def_id) if def_id else bool(b.is_head_office)
            offices_list.append(OfficeSummary(
                id=b.id,
                code=b.code,
                name=b.name,
                city=b.city,
                state=b.state,
                gstin=b.gstin,
                is_head_office=b.is_head_office,
                is_default=is_def,
            ))
        if offices_list:
            active_summary = next((o for o in offices_list if o.is_default), offices_list[0])
    else:
        user_assignments = list(getattr(user, "office_assignments", None) or [])
        if not user_assignments:
            stmt_oa = (
                select(UserOfficeAssignment)
                .options(raiseload("*"), selectinload(UserOfficeAssignment.office).options(raiseload("*")))
                .where(UserOfficeAssignment.user_id == user.id)
            )
            user_assignments = list((await db.execute(stmt_oa)).scalars().all())

        for a in user_assignments:
            if a.office and a.office.is_active:
                offices_list.append(OfficeSummary(
                    id=a.office.id,
                    code=a.office.code,
                    name=a.office.name,
                    city=a.office.city,
                    state=a.office.state,
                    gstin=a.office.gstin,
                    is_head_office=a.office.is_head_office,
                    is_default=a.is_default,
                ))
        if offices_list:
            active_summary = next((o for o in offices_list if o.is_default), offices_list[0])

    return offices_list, active_summary

async def refresh_user_token(
    db: AsyncSession,
    tenant: Tenant,
    refresh_data: RefreshTokenRequest
) -> TokenResponse:
    try:
        payload = decode_token(refresh_data.refresh_token)
    except Exception:
        raise UnauthorizedException("Invalid or expired refresh token.")

    if payload.get("type") != "refresh":
        raise UnauthorizedException("Invalid token type.")

    tenant_id_str = tenant.tenant_id
    company_code_str = tenant.company_code

    token_tid = payload.get("tenant_id")
    if token_tid and token_tid != tenant_id_str:
        raise UnauthorizedException("Token tenant mismatch.")

    from app.tenant_db.models import UserOfficeAssignment
    user_id = int(payload.get("sub"))
    stmt = (
        select(User)
        .options(
            selectinload(User.custom_role).selectinload(Role.permissions),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.office),
            selectinload(User.office_assignments).selectinload(UserOfficeAssignment.role).selectinload(Role.permissions),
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
            raise UnauthorizedException("User not found or inactive.")

    custom_role_name = user.custom_role.name if getattr(user, 'custom_role', None) else None
    display_designation = custom_role_name or ("Company Admin" if user.role == "COMPANY_ADMIN" else "Employee")
    user_summary = UserAuthSummary(
        id=user.id,
        email=user.email,
        full_name=user.full_name or user.email.split("@")[0],
        role=user.role,
        designation=display_designation,
        is_active=user.is_active,
    )

    new_access_token = create_access_token(
        subject=str(user.id),
        tenant_id=tenant_id_str,
        company_code=company_code_str,
        role=user.role,
        extra_claims={
            "email": user.email,
            "full_name": user.full_name,
            "designation": display_designation,
            "tenant_id": tenant_id_str,
            "company_code": company_code_str,
        }
    )

    new_refresh_token = create_refresh_token(
        subject=str(user.id),
        tenant_id=tenant_id_str,
        company_code=company_code_str,
    )

    offices_list, active_office_summary = await get_user_office_context(db, user)

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        tenant_id=tenant_id_str,
        company_code=company_code_str,
        tenant_name=tenant.company_name,
        user=user_summary,
        assigned_offices=offices_list,
        active_office=active_office_summary,
    )
