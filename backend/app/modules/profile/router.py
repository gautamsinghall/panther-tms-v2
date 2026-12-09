from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.auth.dependencies import (
    require_permission,
    get_current_user,
    get_current_company_admin,
    get_current_office,
    is_admin_user,
    resolve_office_scope,
)
from app.control.models import Tenant
from app.tenant_db.models import User, Branch
from app.modules.profile.schemas import (
    ChangePasswordRequest, UserProfileUpdate, UserProfileResponse,
    BranchCreate, BranchUpdate, BranchResponse,
    CompanySettingUpdate, CompanySettingResponse,
    EmailSettingUpdate, EmailSettingResponse,
    MonthlyPnLResponse,
    ApiCenterSettingResponse, ApiCenterSettingUpdate,
    ApiCenterTestRequest, ApiCenterTestResponse,
    WheelsEyeTestRequest, WheelsEyeTestResponse,
    FastagWalletResponse, FastagCooldownUpdate,
    SimWalletResponse,
    GSTLookupResponse, PANLookupResponse,
    RCLookupResponse, DLLookupResponse,
    GSTTestRequest, GSTTestResponse,
    PANTestRequest, PANTestResponse,
    RCTestRequest, RCTestResponse,
    DLTestRequest, DLTestResponse,
    TaxApiCounterResponse
)
from app.modules.profile import service
from app.services.activity_logger import log_activity

router = APIRouter(prefix="/profile", tags=["Profile & Branch Operations"])


# --- Change Password (All Users) ---

@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    summary="Change user password"
)
async def change_user_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    await service.change_password(db, current_user, data)
    await log_activity(
        db=db,
        user=current_user,
        action="USER_PASSWORD_CHANGED",
        module="profile",
        entity_type="user",
        entity_id=str(current_user.id),
        entity_identifier=current_user.email,
        details=f"User {current_user.email} changed their password."
    )
    return {"message": "Password changed successfully."}


# --- User Account Profile (All Users) ---

@router.get(
    "/account",
    response_model=UserProfileResponse,
    summary="Get personal account profile"
)
async def get_user_account(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.put(
    "/account",
    response_model=UserProfileResponse,
    summary="Update personal account profile"
)
async def update_user_account(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_tenant_db),
):
    updated = await service.update_user_profile(db, current_user, data)
    await log_activity(
        db=db,
        user=current_user,
        action="USER_PROFILE_UPDATED",
        module="profile",
        entity_type="user",
        entity_id=str(current_user.id),
        entity_identifier=current_user.email,
        details=f"User {current_user.email} updated personal profile details."
    )
    return updated


# --- Branches Management ---

@router.get(
    "/branches",
    response_model=List[BranchResponse],
    summary="List all company branches"
)
async def list_branches(
    current_user: User = Depends(require_permission("profile", "branch", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    branches = await service.get_branches(db)
    if is_admin_user(current_user):
        return branches
    assigned_ids = {oa.office_id for oa in (current_user.office_assignments or [])}
    return [b for b in branches if b.id in assigned_ids]


@router.post(
    "/branches",
    response_model=BranchResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new operating branch"
)
async def create_new_branch(
    data: BranchCreate,
    current_user: User = Depends(require_permission("profile", "branch", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    branch = await service.create_branch(db, data)
    await log_activity(
        db=db,
        user=current_user,
        action="BRANCH_CREATED",
        module="profile",
        entity_type="branch",
        entity_id=str(branch.id),
        entity_identifier=branch.name,
        office_id=branch.id,
        office_name=branch.name,
        office_code=branch.code,
        details=f"Created branch {branch.name} ({branch.code})",
        details_json={"name": branch.name, "code": branch.code, "city": branch.city, "state": branch.state}
    )
    return branch


@router.put(
    "/branches/{branch_id}",
    response_model=BranchResponse,
    summary="Update an existing operating branch"
)
async def update_branch_details(
    branch_id: int,
    data: BranchUpdate,
    current_user: User = Depends(require_permission("profile", "branch", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    branch = await service.update_branch(db, branch_id, data)
    await log_activity(
        db=db,
        user=current_user,
        action="BRANCH_UPDATED",
        module="profile",
        entity_type="branch",
        entity_id=str(branch.id),
        entity_identifier=branch.name,
        office_id=branch.id,
        office_name=branch.name,
        office_code=branch.code,
        details=f"Updated branch {branch.name} ({branch.code})",
        details_json={"name": branch.name, "code": branch.code}
    )
    return branch


@router.delete(
    "/branches/{branch_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an operating branch"
)
async def delete_branch_record(
    branch_id: int,
    current_user: User = Depends(require_permission("profile", "branch", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    await service.delete_branch(db, branch_id)
    await log_activity(
        db=db,
        user=current_user,
        action="BRANCH_DEACTIVATED",
        module="profile",
        entity_type="branch",
        entity_id=str(branch_id),
        entity_identifier=f"Branch #{branch_id}",
        details=f"Deactivated branch ID {branch_id}"
    )


# --- Company Settings (Admin Gated) ---

@router.get(
    "/company",
    response_model=CompanySettingResponse,
    summary="Get tenant company profile & tax parameters"
)
async def get_company(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("company", "company_details", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_company_setting(db, office_id=office_id)


@router.put(
    "/company",
    response_model=CompanySettingResponse,
    summary="Update tenant company profile & tax parameters"
)
async def update_company(
    data: CompanySettingUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("company", "company_details", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    company = await service.update_company_setting(db, data, office_id=office_id)
    comp_name = getattr(company, "company_name", None) or getattr(company, "legal_name", None) or "Company Profile"
    await log_activity(
        db=db,
        user=current_user,
        action="COMPANY_PROFILE_UPDATED",
        module="company",
        entity_type="company",
        entity_id=str(company.id),
        entity_identifier=comp_name,
        office_id=office_id,
        details=f"Updated company details for {comp_name}",
        details_json={"company_name": comp_name, "gstin": getattr(company, "gstin", None)}
    )
    return company


# --- Email Settings ---

@router.get(
    "/email-settings",
    response_model=EmailSettingResponse,
    summary="Get tenant outbound email dispatch settings"
)
async def get_email(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("profile", "email", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_email_setting(db, office_id=office_id)


@router.put(
    "/email-settings",
    response_model=EmailSettingResponse,
    summary="Update tenant outbound email dispatch settings"
)
async def update_email(
    data: EmailSettingUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("profile", "email", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    email_set = await service.update_email_setting(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="EMAIL_SETTINGS_UPDATED",
        module="profile",
        entity_type="email_setting",
        entity_id=str(email_set.id),
        entity_identifier=email_set.smtp_host or "Email Settings",
        office_id=office_id,
        details=f"Updated SMTP email dispatch settings ({email_set.smtp_host})"
    )
    return email_set


# --- Monthly P&L (All Branches / Clubbed Companies) ---

@router.get(
    "/monthly-pnl",
    response_model=MonthlyPnLResponse,
    summary="Get Monthly P&L scoped by active issuing office"
)
async def get_monthly_pnl(
    month: Optional[str] = Query(None, description="Optional accounting month in YYYY-MM format"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("profile", "monthly_pnl", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.calculate_monthly_pnl(db, month=month, office_id=office_id)


# --- API Center Settings ---

@router.get(
    "/api-center",
    response_model=ApiCenterSettingResponse,
    summary="Get tenant API center & E-Way Bill configurations"
)
async def get_api_center(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "eway_bill_api", "view")),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_api_center_setting(db, tenant_id=tenant.tenant_id, office_id=office_id)


@router.put(
    "/api-center",
    response_model=ApiCenterSettingResponse,
    summary="Update tenant API center & E-Way Bill configurations"
)
async def update_api_center(
    data: ApiCenterSettingUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "eway_bill_api", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    api_center = await service.update_api_center_setting(db, data, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="API_CENTER_UPDATED",
        module="api_center",
        entity_type="api_center",
        entity_id=str(getattr(api_center, "id", "1")),
        entity_identifier="API Center",
        office_id=office_id,
        details="Updated API Center configuration (E-Way bill / GSP)"
    )
    return api_center


@router.post(
    "/api-center/test-ewb",
    response_model=ApiCenterTestResponse,
    summary="Test GSP / NIC E-Way Bill gateway authentication & credentials"
)
async def test_ewb(
    req: ApiCenterTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "eway_bill_api", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.test_ewb_connection(db, req, office_id=office_id)


@router.post(
    "/api-center/test-wheelseye",
    response_model=WheelsEyeTestResponse,
    summary="Test WheelsEye GPS Tracking API authentication & credentials"
)
async def test_wheelseye(
    req: WheelsEyeTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "gps_tracking_api", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.test_wheelseye_connection(db, req, office_id=office_id)


# --- GST & PAN Lookup & Verification Endpoints ---

@router.get(
    "/api-center/gst-lookup",
    response_model=GSTLookupResponse,
    summary="Lookup and verify taxpayer details by GSTIN"
)
async def get_gst_lookup(
    gstin: str = Query(..., description="15-character GSTIN"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.lookup_gst(
        db,
        gstin,
        source="AUTOFILL",
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/pan-lookup",
    response_model=PANLookupResponse,
    summary="Lookup and verify taxpayer details by PAN and state code"
)
async def get_pan_lookup(
    pan: str = Query(..., description="10-character PAN"),
    state_cd: Optional[str] = Query("07", description="2-digit state code"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.lookup_pan(
        db,
        pan,
        state_cd,
        source="AUTOFILL",
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/gst-counter",
    response_model=TaxApiCounterResponse,
    summary="Get GST API verification query counter, status, and audit ledger"
)
async def get_gst_counter(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_gst_counter_info(
        db,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/pan-counter",
    response_model=TaxApiCounterResponse,
    summary="Get PAN API verification query counter, status, and audit ledger"
)
async def get_pan_counter(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_pan_counter_info(
        db,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.post(
    "/api-center/test-gst",
    response_model=GSTTestResponse,
    summary="Test GST verification & credentials"
)
async def test_gst(
    req: GSTTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.test_gst_connection(
        db,
        req,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.post(
    "/api-center/test-pan",
    response_model=PANTestResponse,
    summary="Test PAN verification & credentials"
)
async def test_pan(
    req: PANTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.test_pan_connection(
        db,
        req,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


# --- RC & DL Lookup & Verification Endpoints ---

@router.get(
    "/api-center/rc-lookup",
    response_model=RCLookupResponse,
    summary="Lookup and verify vehicle details by registration number (RC)"
)
async def get_rc_lookup(
    vehicle_number: str = Query(..., description="Vehicle Registration Number, e.g. MH04AZ5678"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.lookup_rc(
        db,
        vehicle_number=vehicle_number,
        source="AUTOFILL",
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/dl-lookup",
    response_model=DLLookupResponse,
    summary="Lookup and verify driver license details by DL number and DOB"
)
async def get_dl_lookup(
    dlnumber: str = Query(..., description="Driving License Number"),
    dob: str = Query(..., description="Driver Date of Birth (YYYY-MM-DD or DD-MM-YYYY)"),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.lookup_dl(
        db,
        dlnumber=dlnumber,
        dob=dob,
        source="AUTOFILL",
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/rc-counter",
    response_model=TaxApiCounterResponse,
    summary="Get RC API verification query counter, status, and audit ledger"
)
async def get_rc_counter(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_rc_counter_info(
        db,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/dl-counter",
    response_model=TaxApiCounterResponse,
    summary="Get DL API verification query counter, status, and audit ledger"
)
async def get_dl_counter(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_dl_counter_info(
        db,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.post(
    "/api-center/test-rc",
    response_model=RCTestResponse,
    summary="Test RC verification & credentials"
)
async def test_rc(
    req: RCTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.test_rc_connection(
        db,
        req,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.post(
    "/api-center/test-dl",
    response_model=DLTestResponse,
    summary="Test DL verification & credentials"
)
async def test_dl(
    req: DLTestRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    tenant: Optional[Tenant] = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.test_dl_connection(
        db,
        req,
        tenant_id=tenant.tenant_id if tenant else None,
        company_code=tenant.company_code if tenant else None,
        office_id=office_id,
    )


@router.get(
    "/api-center/fastag-wallet",
    response_model=FastagWalletResponse,
    summary="Get FASTag & Toll Telemetry wallet balance and transaction ledger"
)
async def get_fastag_wallet(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "fastag_tracking_api", "view")),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_fastag_wallet_info(
        tenant_db=db,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        office_id=office_id,
    )


@router.put(
    "/api-center/fastag-cooldown",
    summary="Update FASTag rate limit cooldown timing in minutes"
)
async def update_fastag_cooldown(
    data: FastagCooldownUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "fastag_tracking_api", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    updated_val = await service.update_fastag_cooldown(db, data.cooldown_minutes, office_id=office_id)
    await log_activity(
        db=db,
        user=current_user,
        action="FASTAG_COOLDOWN_UPDATED",
        module="api_center",
        entity_type="fastag_cooldown",
        entity_id=str(updated_val),
        entity_identifier=f"{updated_val} mins",
        office_id=office_id,
        details=f"Updated FASTag cooldown to {updated_val} minutes"
    )
    return {
        "cooldown_minutes": updated_val,
        "message": f"FASTag rate limit cooldown updated to {updated_val} minutes."
    }


# --- SIM Based Tracking Telemetry Wallet ---

@router.get(
    "/api-center/sim-wallet",
    response_model=SimWalletResponse,
    summary="Get SIM tracking telemetry wallet balance, active trips, and transaction ledger"
)
async def get_sim_wallet(
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_permission("api_center", "sim_tracking_api", "view")),
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_sim_wallet_info(
        tenant_db=db,
        tenant_id=tenant.tenant_id,
        company_code=tenant.company_code,
        office_id=office_id,
    )

