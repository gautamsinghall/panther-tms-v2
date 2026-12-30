import logging
import httpx
from typing import List, Optional, Tuple, Dict, Any, Union
from datetime import datetime, timezone, date
from decimal import Decimal
from sqlalchemy import select, func, extract, text, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings, sanitize_ft_base_url, resolve_freight_tiger_token
from app.core.errors import AppException
from app.core.security import verify_password, get_password_hash
from app.tenant_db.models import (
    User, Branch, CompanySetting, EmailSetting,
    Voucher, TripExpense, VoucherType, UserOfficeAssignment,
    TaxApiTransaction
)
from app.integrations.gst_pan.client import get_gst_pan_client
from app.integrations.rc_verification import get_rc_client
from app.integrations.dl_verification import get_dl_client
from app.modules.profile.schemas import (
    ChangePasswordRequest, UserProfileUpdate,
    BranchCreate, BranchUpdate,
    CompanySettingUpdate, EmailSettingUpdate,
    MonthlyPnLResponse, MonthlyPnLItem,
    ApiCenterSettingResponse, ApiCenterSettingUpdate,
    ApiCenterTestRequest, ApiCenterTestResponse,
    WheelsEyeTestRequest, WheelsEyeTestResponse,
    FastagWalletResponse, FastagWalletTransactionItem,
    SimWalletResponse, SimWalletTransactionItem,
    GSTLookupResponse, PANLookupResponse,
    RCLookupResponse, DLLookupResponse,
    GSTTestRequest, GSTTestResponse,
    PANTestRequest, PANTestResponse,
    RCTestRequest, RCTestResponse,
    DLTestRequest, DLTestResponse,
    TaxApiTransactionItem, TaxApiCounterResponse
)

logger = logging.getLogger("panther.profile.service")


# --- Change Password ---

async def change_password(db: AsyncSession, user: User, data: ChangePasswordRequest) -> None:
    if not verify_password(data.current_password, user.password_hash):
        raise AppException(
            status_code=400,
            error_code="INVALID_CURRENT_PASSWORD",
            message="Current password is incorrect.",
        )

    user.password_hash = get_password_hash(data.new_password)
    user.updated_at = datetime.now(timezone.utc)
    await db.commit()
    logger.info(f"Password successfully changed for user: {user.email}")


# --- User Profile ---

async def update_user_profile(db: AsyncSession, user: User, data: UserProfileUpdate) -> User:
    if data.full_name:
        user.full_name = data.full_name.strip()
    user.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(user)
    return user


# --- Branches ---

async def get_branches(db: AsyncSession) -> List[Branch]:
    stmt = select(Branch).order_by(Branch.is_head_office.desc(), Branch.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def _ensure_office_settings_and_coa(db: AsyncSession, branch: Branch) -> None:
    """Seeds independent CompanySetting, EmailSetting, and Tally COA for a newly created Branch."""
    from app.tenant_db.models import PrimaryGroup
    from app.modules.misc.tally_chart_of_accounts import seed_tally_chart_of_accounts_for_office

    office_id = branch.id
    cs_res = await db.execute(select(CompanySetting).where(CompanySetting.issuing_office_id == office_id).limit(1))
    if cs_res.scalar_one_or_none() is None:
        tpl_cs = (await db.execute(select(CompanySetting).limit(1))).scalar_one_or_none()
        db.add(CompanySetting(
            issuing_office_id=office_id,
            company_name=branch.name or (tpl_cs.company_name if tpl_cs else "Panther Logistics"),
            gstin=branch.gstin or (tpl_cs.gstin if tpl_cs else None),
            pan=branch.pan or (tpl_cs.pan if tpl_cs else None),
            address=branch.address or (tpl_cs.address if tpl_cs else None),
            city=branch.city or (tpl_cs.city if tpl_cs else None),
            state=branch.state or (tpl_cs.state if tpl_cs else None),
            pincode=branch.pincode or (tpl_cs.pincode if tpl_cs else None),
            phone=branch.phone or (tpl_cs.phone if tpl_cs else None),
            email=branch.email or (tpl_cs.email if tpl_cs else None),
            bank_name=branch.bank_name or (tpl_cs.bank_name if tpl_cs else None),
            bank_account_no=branch.bank_account_no or (tpl_cs.bank_account_no if tpl_cs else None),
            bank_ifsc=branch.bank_ifsc or (tpl_cs.bank_ifsc if tpl_cs else None),
            bank_branch=branch.bank_branch or (tpl_cs.bank_branch if tpl_cs else None),
            issuing_office=branch.name,
            default_issuing_office_id=office_id,
            fastag_cooldown_minutes=tpl_cs.fastag_cooldown_minutes if tpl_cs else 10,
            ft_base_url=tpl_cs.ft_base_url if tpl_cs else "https://api.freighttiger.com/api/tether",
            wheelseye_base_url=tpl_cs.wheelseye_base_url if tpl_cs else "https://api.wheelseye.com",
        ))
        await db.flush()

    es_res = await db.execute(select(EmailSetting).where(EmailSetting.issuing_office_id == office_id).limit(1))
    if es_res.scalar_one_or_none() is None:
        db.add(EmailSetting(
            issuing_office_id=office_id,
            sender_name=branch.name or "PantherTMS Dispatch",
            sender_email=branch.email or "notifications@panthertms.com",
        ))
        await db.flush()

    pg_res = await db.execute(select(PrimaryGroup.id).where(PrimaryGroup.issuing_office_id == office_id).limit(1))
    if pg_res.scalar_one_or_none() is None:
        await seed_tally_chart_of_accounts_for_office(db, office_id=office_id)

    from app.modules.misc.service import ensure_default_charge_heads
    await ensure_default_charge_heads(db, office_id=office_id, auto_commit=False)


async def create_branch(db: AsyncSession, data: BranchCreate) -> Branch:
    code = data.code.upper().strip()
    check_stmt = select(Branch).where(Branch.code == code)
    if (await db.execute(check_stmt)).scalar_one_or_none():
        raise AppException(
            status_code=409,
            error_code="BRANCH_EXISTS",
            message=f"Issuing office / branch with code '{code}' already exists.",
        )

    all_branches = await get_branches(db)
    # If this is the very first branch being set up, automatically make it the head office
    if len(all_branches) == 0:
        data.is_head_office = True
    elif data.is_head_office:
        # If this branch is explicitly set as head office, unset all existing head offices
        for b in all_branches:
            if b.is_head_office:
                b.is_head_office = False

    branch = Branch(
        code=code,
        name=data.name.strip(),
        city=data.city.strip() if data.city else "Headquarters",
        state=data.state.strip() if data.state else "Default State",
        address=data.address.strip() if data.address else None,
        pincode=data.pincode.strip() if data.pincode else None,
        phone=data.phone.strip() if data.phone else None,
        email=str(data.email).strip() if data.email else None,
        gstin=data.gstin.strip().upper() if data.gstin else None,
        pan=data.pan.strip().upper() if data.pan else None,
        bank_name=data.bank_name.strip() if data.bank_name else None,
        bank_account_no=data.bank_account_no.strip() if data.bank_account_no else None,
        bank_ifsc=data.bank_ifsc.strip().upper() if data.bank_ifsc else None,
        bank_branch=data.bank_branch.strip() if data.bank_branch else None,
        document_notes=data.document_notes.strip() if data.document_notes else None,
        is_head_office=data.is_head_office,
        is_active=data.is_active,
    )
    db.add(branch)
    await db.flush()

    # Sync with CompanySetting
    company_setting = await get_company_setting(db)
    if data.is_head_office or not company_setting.default_issuing_office_id:
        company_setting.default_issuing_office_id = branch.id
        company_setting.issuing_office = branch.name

    # Auto-assign this branch to all Company Admin users so admins always have universal access
    admins_stmt = select(User).where(User.role == "COMPANY_ADMIN")
    admins = (await db.execute(admins_stmt)).scalars().all()
    for admin in admins:
        has_assignment = (await db.execute(
            select(UserOfficeAssignment).where(
                UserOfficeAssignment.user_id == admin.id,
                UserOfficeAssignment.office_id == branch.id
            )
        )).scalar_one_or_none()
        if not has_assignment:
            has_def = (await db.execute(
                select(UserOfficeAssignment).where(
                    UserOfficeAssignment.user_id == admin.id,
                    UserOfficeAssignment.is_default == True
                )
            )).scalar_one_or_none()
            db.add(UserOfficeAssignment(
                user_id=admin.id,
                office_id=branch.id,
                is_default=(not bool(has_def))
            ))

    # Initialize standard series, settings, and isolated Chart of Accounts for this new branch automatically
    try:
        from app.modules.settings.series_service import initialize_all_standard_series
        await initialize_all_standard_series(db, office_id=branch.id, exclude_manual=True)
    except Exception as e:
        logger.warning(f"Could not auto-initialize series for branch {branch.code}: {e}")

    try:
        async with db.begin_nested():
            await _ensure_office_settings_and_coa(db, branch)
    except Exception as e:
        logger.warning(f"Could not auto-seed isolated settings/COA for branch {branch.code}: {e}")

    await db.commit()
    await db.refresh(branch)
    return branch


async def update_branch(db: AsyncSession, branch_id: int, data: BranchUpdate) -> Branch:
    stmt = select(Branch).where(Branch.id == branch_id)
    branch = (await db.execute(stmt)).scalar_one_or_none()
    if not branch:
        raise AppException(status_code=404, error_code="BRANCH_NOT_FOUND", message="Issuing office / branch not found.")

    if data.code is not None:
        new_code = data.code.strip().upper()
        if new_code != branch.code:
            check_dup = select(Branch).where(Branch.code == new_code, Branch.id != branch_id)
            if (await db.execute(check_dup)).scalar_one_or_none():
                raise AppException(
                    status_code=400,
                    error_code="BRANCH_CODE_EXISTS",
                    message=f"Issuing office / branch code '{new_code}' is already used by another office."
                )
            branch.code = new_code

    if data.name is not None:
        branch.name = data.name.strip()
    if data.city is not None:
        branch.city = data.city.strip()
    if data.state is not None:
        branch.state = data.state.strip()
    if data.address is not None:
        branch.address = data.address.strip() if data.address else None
    if data.pincode is not None:
        branch.pincode = data.pincode.strip() if data.pincode else None
    if data.phone is not None:
        branch.phone = data.phone.strip() if data.phone else None
    if data.email is not None:
        branch.email = str(data.email).strip() if data.email else None
    if data.gstin is not None:
        branch.gstin = data.gstin.strip().upper() if data.gstin else None
    if data.pan is not None:
        branch.pan = data.pan.strip().upper() if data.pan else None
    if data.bank_name is not None:
        branch.bank_name = data.bank_name.strip() if data.bank_name else None
    if data.bank_account_no is not None:
        branch.bank_account_no = data.bank_account_no.strip() if data.bank_account_no else None
    if data.bank_ifsc is not None:
        branch.bank_ifsc = data.bank_ifsc.strip().upper() if data.bank_ifsc else None
    if data.bank_branch is not None:
        branch.bank_branch = data.bank_branch.strip() if data.bank_branch else None
    if data.document_notes is not None:
        branch.document_notes = data.document_notes.strip() if data.document_notes else None
    if data.is_active is not None:
        branch.is_active = data.is_active

    if data.is_head_office is not None:
        if data.is_head_office:
            # Unset all other head offices
            all_branches = await get_branches(db)
            for b in all_branches:
                if b.id != branch.id and b.is_head_office:
                    b.is_head_office = False
            branch.is_head_office = True

            # Sync with CompanySetting
            company_setting = await get_company_setting(db)
            company_setting.default_issuing_office_id = branch.id
            company_setting.issuing_office = branch.name
        else:
            branch.is_head_office = False

    branch.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(branch)
    return branch


async def delete_branch(db: AsyncSession, branch_id: int) -> None:
    stmt = select(Branch).where(Branch.id == branch_id)
    branch = (await db.execute(stmt)).scalar_one_or_none()
    if not branch:
        raise AppException(status_code=404, error_code="BRANCH_NOT_FOUND", message="Issuing office / branch not found.")
    if branch.is_head_office:
        raise AppException(status_code=400, error_code="CANNOT_DELETE_HQ", message="Corporate Head Office / Primary Issuing Office cannot be deleted.")

    # If it was the default issuing office in CompanySetting, clear or fallback
    company_setting = await get_company_setting(db)
    if company_setting.default_issuing_office_id == branch_id:
        other_stmt = select(Branch).where(Branch.id != branch_id).order_by(Branch.is_head_office.desc())
        other_branch = (await db.execute(other_stmt)).scalars().first()
        if other_branch:
            company_setting.default_issuing_office_id = other_branch.id
            company_setting.issuing_office = other_branch.name
        else:
            company_setting.default_issuing_office_id = None
            company_setting.issuing_office = None

    await db.delete(branch)
    await db.commit()


# --- Company Settings ---

async def get_company_setting(db: AsyncSession, office_id: Optional[int] = None) -> CompanySetting:
    stmt = select(CompanySetting)
    if office_id is not None:
        stmt = stmt.where(CompanySetting.issuing_office_id == office_id)
    setting = (await db.execute(stmt.limit(1))).scalar_one_or_none()

    if not setting:
        br = await db.get(Branch, office_id) if office_id is not None else None
        setting = CompanySetting(
            issuing_office_id=office_id,
            company_name=br.name if br else "PantherTMS Company",
            email="admin@demo.com",
            city=br.city if br else None,
            state=br.state if br else None,
            address=br.address if br else None,
            issuing_office=br.name if br else None,
            default_issuing_office_id=office_id,
            nature_transport=True,
            nature_packing=False,
            nature_warehouse=False,
        )
        db.add(setting)
        await db.commit()
        await db.refresh(setting)
    return setting


async def update_company_setting(
    db: AsyncSession, data: CompanySettingUpdate, office_id: Optional[int] = None
) -> CompanySetting:
    setting = await get_company_setting(db, office_id=office_id)

    if data.company_name is not None:
        setting.company_name = data.company_name.strip()
    if data.gstin is not None:
        setting.gstin = data.gstin
    if data.pan is not None:
        setting.pan = data.pan
    if data.address is not None:
        setting.address = data.address
    if data.city is not None:
        setting.city = data.city
    if data.state is not None:
        setting.state = data.state
    if data.pincode is not None:
        setting.pincode = data.pincode
    if data.phone is not None:
        setting.phone = data.phone
    if data.email is not None:
        setting.email = str(data.email) if data.email else None
    if data.bank_name is not None:
        setting.bank_name = data.bank_name
    if data.bank_account_no is not None:
        setting.bank_account_no = data.bank_account_no
    if data.bank_ifsc is not None:
        setting.bank_ifsc = data.bank_ifsc
    if data.bank_branch is not None:
        setting.bank_branch = data.bank_branch
    if data.website is not None:
        setting.website = data.website
    if data.logo_url is not None:
        setting.logo_url = data.logo_url if data.logo_url.strip() else None
    if data.signature_url is not None:
        setting.signature_url = data.signature_url if data.signature_url.strip() else None
    if data.signing_authority_name is not None:
        setting.signing_authority_name = data.signing_authority_name
    if data.signing_authority_designation is not None:
        setting.signing_authority_designation = data.signing_authority_designation
    if data.issuing_office is not None:
        setting.issuing_office = data.issuing_office
    if data.default_issuing_office_id is not None:
        setting.default_issuing_office_id = data.default_issuing_office_id
        branch_stmt = select(Branch).where(Branch.id == data.default_issuing_office_id)
        selected_branch = (await db.execute(branch_stmt)).scalar_one_or_none()
        if selected_branch:
            setting.issuing_office = selected_branch.name

    # Transport nature is permanently enabled by default
    setting.nature_transport = True
    if data.nature_packing is not None:
        setting.nature_packing = bool(data.nature_packing)
    if data.nature_warehouse is not None:
        setting.nature_warehouse = bool(data.nature_warehouse)

    setting.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(setting)
    return setting


# --- Email Settings ---

async def get_email_setting(db: AsyncSession, office_id: Optional[int] = None) -> EmailSetting:
    stmt = select(EmailSetting)
    if office_id is not None:
        stmt = stmt.where(EmailSetting.issuing_office_id == office_id)
    setting = (await db.execute(stmt.limit(1))).scalar_one_or_none()
    if not setting:
        setting = EmailSetting(
            issuing_office_id=office_id,
            smtp_host="smtp.mailgun.org",
            smtp_port=587,
            sender_email="notifications@panthertms.com",
            sender_name="PantherTMS Dispatch",
            use_tls=True,
            is_active=True,
        )
        db.add(setting)
        await db.commit()
        await db.refresh(setting)
    return setting


async def update_email_setting(
    db: AsyncSession, data: EmailSettingUpdate, office_id: Optional[int] = None
) -> EmailSetting:
    setting = await get_email_setting(db, office_id=office_id)

    setting.smtp_host = data.smtp_host.strip()
    setting.smtp_port = data.smtp_port
    if data.smtp_user is not None:
        setting.smtp_user = data.smtp_user
    if data.smtp_password is not None:
        setting.smtp_password = data.smtp_password
    setting.sender_email = str(data.sender_email)
    setting.sender_name = data.sender_name.strip()
    setting.use_tls = data.use_tls
    setting.is_active = data.is_active

    # Transport nature is permanently enabled by default
    setting.nature_transport = True
    if data.nature_packing is not None:
        setting.nature_packing = bool(data.nature_packing)
    if data.nature_warehouse is not None:
        setting.nature_warehouse = bool(data.nature_warehouse)

    setting.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(setting)
    return setting


# --- Monthly P&L Aggregation ---

async def calculate_monthly_pnl(
    db: AsyncSession, month: Optional[str] = None, office_id: Optional[int] = None
) -> MonthlyPnLResponse:
    """
    Computes monthly Profit & Loss statement per PRD §7.12 scoped to the authorized office.
    Derives revenue from invoice vouchers and expenses from purchase vouchers & trip expenses.
    """
    branches_stmt = select(Branch.name).where(Branch.is_active == True)
    if office_id is not None:
        branches_stmt = branches_stmt.where(Branch.id == office_id)
    branch_rows = (await db.execute(branches_stmt)).scalars().all()
    branch_names = [b for b in branch_rows] if branch_rows else ["Headquarters (HQ)", "Mumbai Transshipment Hub"]
    branch_count = len(branch_names)

    # Query vouchers
    v_stmt = select(Voucher).where(Voucher.is_void == False)
    if office_id is not None:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
    vouchers = (await db.execute(v_stmt)).scalars().all()

    # Query trip expenses
    te_stmt = select(TripExpense).where(TripExpense.is_void == False, TripExpense.status != "REJECTED")
    if office_id is not None:
        te_stmt = te_stmt.where(TripExpense.issuing_office_id == office_id)
    trip_expenses = (await db.execute(te_stmt)).scalars().all()

    # Group by YYYY-MM
    months_map = {}
    month_rev_breakdown = {}
    month_exp_breakdown = {}

    for v in vouchers:
        m_key = v.voucher_date.strftime("%Y-%m")
        if m_key not in months_map:
            months_map[m_key] = {"revenue": Decimal("0.0"), "expenses": Decimal("0.0")}
            month_rev_breakdown[m_key] = {}
            month_exp_breakdown[m_key] = {}

        # Revenue vouchers
        if v.voucher_type in (VoucherType.TRANSPORT_INVOICE, VoucherType.GENERAL_INVOICE, VoucherType.PROFORMA_INVOICE):
            months_map[m_key]["revenue"] += v.total_amount
            stream = "Freight & Transport Invoicing" if v.voucher_type == VoucherType.TRANSPORT_INVOICE else (
                "General Commercial Invoicing" if v.voucher_type == VoucherType.GENERAL_INVOICE else "Proforma & Logistics Billing"
            )
            month_rev_breakdown[m_key][stream] = round(month_rev_breakdown[m_key].get(stream, 0.0) + float(v.total_amount), 2)
        elif v.voucher_type == VoucherType.CREDIT_NOTE:
            months_map[m_key]["revenue"] -= v.total_amount
            stream = "Credit Note Adjustments"
            month_rev_breakdown[m_key][stream] = round(month_rev_breakdown[m_key].get(stream, 0.0) - float(v.total_amount), 2)
        # Expense vouchers
        elif v.voucher_type in (
            VoucherType.NORMAL_PURCHASE,
            VoucherType.GENERAL_PURCHASE,
            VoucherType.PAYMENT_VOUCHER,
            VoucherType.PAYMENT_ATH,
            VoucherType.PAYMENT_BTH,
        ):
            months_map[m_key]["expenses"] += v.total_amount
            if v.voucher_type in (VoucherType.PAYMENT_ATH, VoucherType.PAYMENT_BTH):
                stream = "Hired Vehicle Advances & Balances (ATH/BTH)"
            elif v.voucher_type == VoucherType.NORMAL_PURCHASE:
                stream = "Direct Fleet Maintenance & Spares"
            elif v.voucher_type == VoucherType.GENERAL_PURCHASE:
                stream = "Branch Operating Purchases"
            else:
                stream = "Vendor & Direct Operational Payments"
            month_exp_breakdown[m_key][stream] = round(month_exp_breakdown[m_key].get(stream, 0.0) + float(v.total_amount), 2)
        elif v.voucher_type == VoucherType.DEBIT_NOTE:
            months_map[m_key]["expenses"] -= v.total_amount
            stream = "Debit Note Adjustments"
            month_exp_breakdown[m_key][stream] = round(month_exp_breakdown[m_key].get(stream, 0.0) - float(v.total_amount), 2)

    for te in trip_expenses:
        m_key = te.expense_date.strftime("%Y-%m")
        if m_key not in months_map:
            months_map[m_key] = {"revenue": Decimal("0.0"), "expenses": Decimal("0.0")}
            month_rev_breakdown[m_key] = {}
            month_exp_breakdown[m_key] = {}
        months_map[m_key]["expenses"] += te.amount
        stream = "Trip Direct Expenses (Diesel, Driver, Tolls)"
        month_exp_breakdown[m_key][stream] = round(month_exp_breakdown[m_key].get(stream, 0.0) + float(te.amount), 2)

    # If no historical records, do not fabricate numbers
    if not months_map:
        current_m = date.today().strftime("%Y-%m")
        months_map[current_m] = {"revenue": Decimal("0.0"), "expenses": Decimal("0.0")}
        month_rev_breakdown[current_m] = {}
        month_exp_breakdown[current_m] = {}

    items = []
    total_rev = Decimal("0.0")
    total_exp = Decimal("0.0")

    for m_key in sorted(months_map.keys()):
        rev = months_map[m_key]["revenue"]
        exp = months_map[m_key]["expenses"]
        np = rev - exp
        margin = float((np / rev * 100) if rev > 0 else 0)
        total_rev += rev
        total_exp += exp
        items.append(
            MonthlyPnLItem(
                month=m_key,
                revenue=float(rev),
                expenses=float(exp),
                net_profit=float(np),
                margin_percent=round(margin, 2),
            )
        )

    # Determine reporting metrics: either for the specific selected month or consolidated
    if month and month in months_map:
        selected_rev = float(months_map[month]["revenue"])
        selected_exp = float(months_map[month]["expenses"])
        selected_np = selected_rev - selected_exp
        selected_margin = round(float((selected_np / selected_rev * 100) if selected_rev > 0 else 0), 2)
        rev_breakdown = month_rev_breakdown.get(month, {})
        exp_breakdown = month_exp_breakdown.get(month, {})
        period_str = month
    elif month and month not in months_map:
        selected_rev = 0.0
        selected_exp = 0.0
        selected_np = 0.0
        selected_margin = 0.0
        rev_breakdown = {}
        exp_breakdown = {}
        period_str = month
    else:
        # Default to latest month if available, or totals
        latest_month = sorted(months_map.keys())[-1] if months_map else "2026-09"
        selected_rev = float(months_map[latest_month]["revenue"]) if latest_month in months_map else float(total_rev)
        selected_exp = float(months_map[latest_month]["expenses"]) if latest_month in months_map else float(total_exp)
        selected_np = selected_rev - selected_exp
        selected_margin = round(float((selected_np / selected_rev * 100) if selected_rev > 0 else 0), 2)
        rev_breakdown = month_rev_breakdown.get(latest_month, {})
        exp_breakdown = month_exp_breakdown.get(latest_month, {})
        period_str = latest_month

    return MonthlyPnLResponse(
        period=period_str,
        total_revenue=selected_rev,
        total_expenses=selected_exp,
        net_profit=selected_np,
        margin_percent=selected_margin,
        profit_margin_pct=selected_margin,
        revenue_breakdown=rev_breakdown,
        expense_breakdown=exp_breakdown,
        branches_included=branch_names,
        months=items,
        branch_count=branch_count,
    )


# --- API Center & E-Way Bill Integration ---

async def get_api_center_setting(
    db: AsyncSession, tenant_id: Optional[str] = None, office_id: Optional[int] = None
) -> ApiCenterSettingResponse:
    company = await get_company_setting(db, office_id=office_id)

    credits_left = 0
    gst_credits_left = 0
    pan_credits_left = 0
    rc_credits_left = 0
    dl_credits_left = 0
    if tenant_id:
        try:
            from app.core.database import ControlSessionLocal
            from app.control.models import Tenant as ControlTenant
            from sqlalchemy import select
            async with ControlSessionLocal() as session:
                res = await session.execute(
                    select(ControlTenant).where(ControlTenant.tenant_id == tenant_id)
                )
                tenant_row = res.scalar_one_or_none()
                if tenant_row:
                    credits_left = int(tenant_row.fastag_credits_left or 0)
                    gst_credits_left = int(tenant_row.gst_credits_left or 0)
                    pan_credits_left = int(tenant_row.pan_credits_left or 0)
                    rc_credits_left = int(getattr(tenant_row, "rc_credits_left", 0) or 0)
                    dl_credits_left = int(getattr(tenant_row, "dl_credits_left", 0) or 0)
        except Exception:
            pass

    return ApiCenterSettingResponse(
        id=company.id if company else 1,
        ewb_username=company.ewb_username,
        ewb_password=None,  # Never leak password to the frontend or browser console
        has_ewb_password=bool(company.ewb_password),
        ewb_gstin=company.ewb_gstin or company.gstin,
        is_ewb_active=company.is_ewb_active if company.is_ewb_active is not None else True,
        is_gst_active=company.is_gst_active if company.is_gst_active is not None else True,
        is_pan_active=company.is_pan_active if company.is_pan_active is not None else True,
        is_rc_active=getattr(company, "is_rc_active", True) if getattr(company, "is_rc_active", None) is not None else True,
        is_dl_active=getattr(company, "is_dl_active", True) if getattr(company, "is_dl_active", None) is not None else True,
        gsp_client_id_override=company.gsp_client_id_override,
        gsp_base_url_override=company.gsp_base_url_override,
        has_gsp_secret_override=bool(company.gsp_client_secret_override),
        platform_gsp_configured=bool(settings.GSP_CLIENT_ID and settings.GSP_CLIENT_SECRET),
        platform_gsp_base_url=settings.GSP_BASE_URL,
        rc_api_url_override=getattr(company, "rc_api_url_override", None),
        dl_api_url_override=getattr(company, "dl_api_url_override", None),
        has_rc_key_override=bool(getattr(company, "rc_api_key_override", None)),
        has_dl_key_override=bool(getattr(company, "dl_api_key_override", None)),
        platform_rc_configured=bool(settings.RC_API_KEY or settings.FASTAG_API_KEY),
        platform_dl_configured=bool(settings.DL_API_KEY or settings.FASTAG_API_KEY),
        ft_base_url=sanitize_ft_base_url(company.ft_base_url),
        has_ft_auth_token=bool(resolve_freight_tiger_token(company.ft_auth_token)),
        is_ft_active=company.is_ft_active if company.is_ft_active is not None else True,
        fastag_configured=bool(settings.FASTAG_API_KEY),
        google_maps_configured=bool(settings.GOOGLE_MAPS_API_KEY),
        fastag_credits_left=credits_left,
        fastag_rate_per_fetch=1.50,
        gst_credits_left=gst_credits_left,
        pan_credits_left=pan_credits_left,
        rc_credits_left=rc_credits_left,
        dl_credits_left=dl_credits_left,
        fastag_cooldown_minutes=company.fastag_cooldown_minutes if company.fastag_cooldown_minutes is not None else 10,
        wheelseye_base_url=company.wheelseye_base_url or "https://api.wheelseye.com",
        wheelseye_api_token=company.wheelseye_api_token,
        has_wheelseye_token=bool(company.wheelseye_api_token),
        is_wheelseye_active=company.is_wheelseye_active if company.is_wheelseye_active is not None else True,
    )


async def update_api_center_setting(
    db: AsyncSession, data: ApiCenterSettingUpdate, office_id: Optional[int] = None
) -> ApiCenterSettingResponse:
    company = await get_company_setting(db, office_id=office_id)

    if data.ewb_username is not None:
        company.ewb_username = data.ewb_username.strip() if data.ewb_username else None
    if data.ewb_password is not None:
        pw = data.ewb_password.strip()
        # Only overwrite if user actually typed a new password, not the masked placeholder
        if pw and not pw.startswith("••"):
            company.ewb_password = pw
    if data.ewb_gstin is not None:
        company.ewb_gstin = data.ewb_gstin.strip().upper() if data.ewb_gstin else None
    if data.is_ewb_active is not None:
        company.is_ewb_active = data.is_ewb_active
    if data.is_gst_active is not None:
        company.is_gst_active = data.is_gst_active
    if data.is_pan_active is not None:
        company.is_pan_active = data.is_pan_active
    if data.is_rc_active is not None:
        company.is_rc_active = data.is_rc_active
    if data.is_dl_active is not None:
        company.is_dl_active = data.is_dl_active
    if data.rc_api_key_override is not None:
        key = data.rc_api_key_override.strip()
        if key and not key.startswith("••"):
            company.rc_api_key_override = key
        elif not key:
            company.rc_api_key_override = None
    if data.dl_api_key_override is not None:
        key = data.dl_api_key_override.strip()
        if key and not key.startswith("••"):
            company.dl_api_key_override = key
        elif not key:
            company.dl_api_key_override = None
    if data.rc_api_url_override is not None:
        company.rc_api_url_override = data.rc_api_url_override.strip() if data.rc_api_url_override else None
    if data.dl_api_url_override is not None:
        company.dl_api_url_override = data.dl_api_url_override.strip() if data.dl_api_url_override else None
    if data.gsp_client_id_override is not None:
        company.gsp_client_id_override = data.gsp_client_id_override.strip() if data.gsp_client_id_override else None
    if data.gsp_client_secret_override is not None:
        secret = data.gsp_client_secret_override.strip()
        if secret and not secret.startswith("••"):
            company.gsp_client_secret_override = secret
    if data.gsp_base_url_override is not None:
        company.gsp_base_url_override = data.gsp_base_url_override.strip() if data.gsp_base_url_override else None
    if data.ft_base_url is not None:
        company.ft_base_url = sanitize_ft_base_url(data.ft_base_url)
    if data.ft_auth_token is not None:
        token = data.ft_auth_token.strip()
        if token and not token.startswith("••"):
            company.ft_auth_token = token
        elif not token:
            company.ft_auth_token = None
    if data.is_ft_active is not None:
        company.is_ft_active = data.is_ft_active
    if data.fastag_cooldown_minutes is not None:
        company.fastag_cooldown_minutes = max(1, data.fastag_cooldown_minutes)
    if data.wheelseye_api_token is not None:
        w_token = data.wheelseye_api_token.strip()
        if w_token and not w_token.startswith("••"):
            company.wheelseye_api_token = w_token
        elif not w_token:
            company.wheelseye_api_token = None
    if data.wheelseye_base_url is not None:
        company.wheelseye_base_url = data.wheelseye_base_url.strip() if data.wheelseye_base_url else "https://api.wheelseye.com"
    if data.is_wheelseye_active is not None:
        company.is_wheelseye_active = data.is_wheelseye_active

    company.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(company)

    return await get_api_center_setting(db, office_id=office_id)


async def test_ewb_connection(
    db: AsyncSession, req: ApiCenterTestRequest, office_id: Optional[int] = None
) -> ApiCenterTestResponse:
    company = await get_company_setting(db, office_id=office_id)

    client_id = (req.gsp_client_id or company.gsp_client_id_override or settings.GSP_CLIENT_ID or "").strip()
    client_secret = (req.gsp_client_secret or company.gsp_client_secret_override or settings.GSP_CLIENT_SECRET or "").strip()
    base_url = (req.gsp_base_url or company.gsp_base_url_override or settings.GSP_BASE_URL or "").rstrip("/")
    ewb_username = (req.ewb_username or company.ewb_username or "").strip()
    ewb_password = (req.ewb_password or company.ewb_password or "").strip()
    gstin = (req.ewb_gstin or company.ewb_gstin or company.gstin or "").strip()

    if not client_id or not client_secret:
        return ApiCenterTestResponse(
            success=False,
            message="GSP_CLIENT_ID or GSP_CLIENT_SECRET is missing. Please configure them in project environment (.env / Dokploy) or in API Center."
        )

    # Attempt token acquisition
    token_url = f"{base_url}/gsp/authenticate?grant_type=token"
    headers = {
        "gspappid": client_id,
        "gspappsecret": client_secret,
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(token_url, headers=headers)
            if resp.status_code != 200:
                err_text = resp.text[:300] if resp.text else f"Status code {resp.status_code}"
                return ApiCenterTestResponse(
                    success=False,
                    message=f"GSP Authentication failed with HTTP {resp.status_code}: {err_text}"
                )
            
            token_json = resp.json()
            access_token = token_json.get("access_token")
            if not access_token:
                return ApiCenterTestResponse(
                    success=False,
                    message="GSP Authentication succeeded but did not return a valid access token."
                )

            return ApiCenterTestResponse(
                success=True,
                message="Authentication successful! Connection to GSP Gateway verified (200 OK).",
                details={
                    "base_url": base_url,
                    "gstin": gstin,
                    "ewb_username": ewb_username,
                    "token_type": token_json.get("token_type", "Bearer"),
                    "expires_in": token_json.get("expires_in"),
                }
            )
    except httpx.RequestError as e:
        return ApiCenterTestResponse(
            success=False,
            message=f"Network error connecting to GSP Gateway at {base_url}: {str(e)}"
        )
    except Exception as e:
        return ApiCenterTestResponse(
            success=False,
            message=f"Unexpected error during connection test: {str(e)}"
        )


async def test_wheelseye_connection(
    db: AsyncSession, req: WheelsEyeTestRequest, office_id: Optional[int] = None
) -> WheelsEyeTestResponse:
    company = await get_company_setting(db, office_id=office_id)
    token = (req.wheelseye_api_token or company.wheelseye_api_token or "").strip()
    if token.startswith("••"):
        token = (company.wheelseye_api_token or "").strip()
    base_url = (req.wheelseye_base_url or company.wheelseye_base_url or "https://api.wheelseye.com").rstrip("/")

    if not token:
        return WheelsEyeTestResponse(
            success=False,
            message="WheelsEye Access Token / API Key is missing. Please enter your API token."
        )

    test_url = f"{base_url}/currentLoc?accessToken={token}&pageNo=1"
    try:
        async with httpx.AsyncClient(timeout=8.0, verify=False) as client:
            resp = await client.get(
                test_url,
                headers={"Accept": "application/json", "User-Agent": "Panther-TMS/2.0"}
            )
            if resp.status_code == 200:
                data = resp.json()
                total_pages = data.get("data", {}).get("totalPages", 1) if isinstance(data.get("data"), dict) else 1
                vehicle_list = data.get("data", {}).get("list", []) if isinstance(data.get("data"), dict) else []
                total_detected = len(vehicle_list)
                return WheelsEyeTestResponse(
                    success=True,
                    message="Authentication successful! Connected to WheelsEye API.",
                    total_vehicles_detected=total_detected,
                    details={"total_pages": total_pages, "sample_count": total_detected}
                )
            else:
                return WheelsEyeTestResponse(
                    success=False,
                    message=f"WheelsEye API returned HTTP {resp.status_code}: {resp.text[:200]}"
                )
    except Exception as exc:
        logger.warning(f"WheelsEye connection test failed: {exc}")
        return WheelsEyeTestResponse(
            success=False,
            message=f"Connection test failed: {str(exc)}"
        )


# --- GST & PAN API Center & Autofill Services ---

async def _get_tax_credentials(db: AsyncSession, office_id: Optional[int] = None) -> tuple[str, str, str]:
    company = await get_company_setting(db, office_id=office_id)
    client_id = (company.gsp_client_id_override or settings.GSP_CLIENT_ID or "").strip()
    client_secret = (company.gsp_client_secret_override or settings.GSP_CLIENT_SECRET or "").strip()
    base_url = (company.gsp_base_url_override or settings.GSP_BASE_URL or "https://gsp.adaequare.com").rstrip("/")
    return client_id, client_secret, base_url


async def check_and_deduct_tax_credit(
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    api_type: str = "GST",
) -> Tuple[bool, int, str]:
    """
    Checks if tenant has at least 1 credit remaining in panther_control database.
    If credits > 0, debits 1 call in panther_control and returns (True, remaining, "").
    If credits <= 0, returns (False, 0, "<API_TYPE> API credits exhausted...").
    Tariff is strictly 1 credit per fetch.
    """
    if not tenant_id and not company_code:
        # If no tenant context provided (e.g. testing / fallback), allow pass
        return True, 999, ""

    from app.core.database import ControlSessionLocal
    from app.control.models import Tenant as ControlTenant
    from sqlalchemy import select, or_

    try:
        async with ControlSessionLocal() as session:
            stmt = select(ControlTenant).where(
                or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
            ).with_for_update()
            res = await session.execute(stmt)
            tenant_obj = res.scalar_one_or_none()
            if not tenant_obj:
                return False, 0, "Tenant record not found in control database."

            if api_type == "GST":
                current_credits = tenant_obj.gst_credits_left or 0
                if current_credits <= 0:
                    return False, 0, (
                        "GST API credits exhausted (0 calls remaining). "
                        "Live query blocked. Please contact your system administrator to recharge GST verification credits."
                    )
                tenant_obj.gst_credits_left = current_credits - 1
                new_balance = tenant_obj.gst_credits_left
            elif api_type == "PAN":
                current_credits = tenant_obj.pan_credits_left or 0
                if current_credits <= 0:
                    return False, 0, (
                        "PAN API credits exhausted (0 calls remaining). "
                        "Live query blocked. Please contact your system administrator to recharge PAN verification credits."
                    )
                tenant_obj.pan_credits_left = current_credits - 1
                new_balance = tenant_obj.pan_credits_left
            elif api_type == "RC":
                current_credits = getattr(tenant_obj, "rc_credits_left", 0) or 0
                if current_credits <= 0:
                    return False, 0, (
                        "RC API credits exhausted (0 calls remaining). "
                        "Live query blocked. Please contact your system administrator to recharge RC verification credits."
                    )
                tenant_obj.rc_credits_left = current_credits - 1
                new_balance = tenant_obj.rc_credits_left
            elif api_type == "DL":
                current_credits = getattr(tenant_obj, "dl_credits_left", 0) or 0
                if current_credits <= 0:
                    return False, 0, (
                        "DL API credits exhausted (0 calls remaining). "
                        "Live query blocked. Please contact your system administrator to recharge DL verification credits."
                    )
                tenant_obj.dl_credits_left = current_credits - 1
                new_balance = tenant_obj.dl_credits_left
            else:
                return False, 0, f"Unsupported api_type '{api_type}'."

            await session.commit()
            return True, new_balance, ""
    except Exception as e:
        logger.error(f"Error checking and deducting {api_type} credit: {e}")
        return False, 0, f"{api_type} credit verification error: {str(e)}"


async def _record_tax_transaction(
    db: AsyncSession,
    api_type: str,
    query_value: str,
    state_code: Optional[str] = None,
    trade_name: Optional[str] = None,
    legal_name: Optional[str] = None,
    status: str = "SUCCESS",
    source: str = "API_CENTER",
    description: Optional[str] = None,
    credits_deducted: int = 1,
    balance_after: Optional[int] = None,
    office_id: Optional[int] = None,
) -> None:
    try:
        cnt_stmt = select(func.count(TaxApiTransaction.id)).where(TaxApiTransaction.api_type == api_type)
        if office_id is not None:
            cnt_stmt = cnt_stmt.where(TaxApiTransaction.issuing_office_id == office_id)
        cur_cnt = (await db.scalar(cnt_stmt) or 0) + 1
        tx = TaxApiTransaction(
            issuing_office_id=office_id,
            api_type=api_type,
            query_value=query_value.strip().upper(),
            state_code=state_code,
            trade_name=trade_name,
            legal_name=legal_name,
            status=status,
            source=source,
            description=description,
            counter_after=cur_cnt,
            credits_deducted=credits_deducted,
            balance_after=balance_after,
        )
        db.add(tx)
        await db.commit()
    except Exception as exc:
        await db.rollback()
        logger.warning(f"Error logging TaxApiTransaction for {api_type} {query_value}: {exc}")


async def lookup_gst(
    db: AsyncSession,
    gstin: str,
    source: str = "AUTOFILL",
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> GSTLookupResponse:
    # 1. Enforce credit check in panther_control
    has_credit, rem_balance, credit_err = await check_and_deduct_tax_credit(
        tenant_id=tenant_id,
        company_code=company_code,
        api_type="GST"
    )
    if not has_credit:
        await _record_tax_transaction(
            db,
            api_type="GST",
            query_value=gstin,
            status="FAILED",
            source=source,
            description=credit_err,
            credits_deducted=0,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return GSTLookupResponse(
            success=False,
            message=credit_err
        )

    client_id, client_secret, base_url = await _get_tax_credentials(db, office_id=office_id)
    client = get_gst_pan_client()
    try:
        result = await client.search_by_gstin(
            gstin=gstin,
            client_id=client_id,
            client_secret=client_secret,
            base_url=base_url
        )
        await _record_tax_transaction(
            db,
            api_type="GST",
            query_value=gstin,
            trade_name=result.get("trade_name"),
            legal_name=result.get("legal_name"),
            status="SUCCESS" if result.get("success") else "FAILED",
            source=source,
            description=result.get("message") or ("GST verification successful" if result.get("success") else "GST verification failed"),
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return GSTLookupResponse(**result)
    except Exception as exc:
        logger.error(f"GST lookup failed for {gstin}: {exc}")
        await _record_tax_transaction(
            db,
            api_type="GST",
            query_value=gstin,
            status="FAILED",
            source=source,
            description=str(exc)[:250],
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return GSTLookupResponse(
            success=False,
            message=f"GST lookup failed: {str(exc)}"
        )


async def lookup_pan(
    db: AsyncSession,
    pan: str,
    state_cd: Optional[str] = "07",
    source: str = "AUTOFILL",
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> PANLookupResponse:
    # 1. Enforce credit check in panther_control
    has_credit, rem_balance, credit_err = await check_and_deduct_tax_credit(
        tenant_id=tenant_id,
        company_code=company_code,
        api_type="PAN"
    )
    if not has_credit:
        await _record_tax_transaction(
            db,
            api_type="PAN",
            query_value=pan,
            state_code=state_cd or "07",
            status="FAILED",
            source=source,
            description=credit_err,
            credits_deducted=0,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return PANLookupResponse(
            success=False,
            message=credit_err
        )

    client_id, client_secret, base_url = await _get_tax_credentials(db, office_id=office_id)
    client = get_gst_pan_client()
    try:
        result = await client.search_by_pan(
            pan=pan,
            state_cd=state_cd or "07",
            client_id=client_id,
            client_secret=client_secret,
            base_url=base_url
        )
        await _record_tax_transaction(
            db,
            api_type="PAN",
            query_value=pan,
            state_code=state_cd or "07",
            trade_name=result.get("trade_name"),
            legal_name=result.get("legal_name"),
            status="SUCCESS" if result.get("success") else "FAILED",
            source=source,
            description=result.get("message") or ("PAN verification successful" if result.get("success") else "PAN verification failed"),
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return PANLookupResponse(**result)
    except Exception as exc:
        logger.error(f"PAN lookup failed for {pan}: {exc}")
        await _record_tax_transaction(
            db,
            api_type="PAN",
            query_value=pan,
            state_code=state_cd or "07",
            status="FAILED",
            source=source,
            description=str(exc)[:250],
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return PANLookupResponse(
            success=False,
            message=f"PAN lookup failed: {str(exc)}"
        )


async def test_gst_connection(
    db: AsyncSession,
    req: GSTTestRequest,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> GSTTestResponse:
    has_credit, rem_balance, credit_err = await check_and_deduct_tax_credit(
        tenant_id=tenant_id,
        company_code=company_code,
        api_type="GST"
    )
    if not has_credit:
        await _record_tax_transaction(
            db,
            api_type="GST",
            query_value=req.gstin,
            status="FAILED",
            source="SANDBOX_TEST",
            description=credit_err,
            credits_deducted=0,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return GSTTestResponse(
            success=False,
            message=credit_err,
            gstin=req.gstin
        )

    company = await get_company_setting(db, office_id=office_id)
    client_id = (req.gsp_client_id or company.gsp_client_id_override or settings.GSP_CLIENT_ID or "").strip()
    client_secret = (req.gsp_client_secret or company.gsp_client_secret_override or settings.GSP_CLIENT_SECRET or "").strip()
    base_url = (req.gsp_base_url or company.gsp_base_url_override or settings.GSP_BASE_URL or "https://gsp.adaequare.com").rstrip("/")

    client = get_gst_pan_client()
    try:
        result = await client.search_by_gstin(
            gstin=req.gstin,
            client_id=client_id,
            client_secret=client_secret,
            base_url=base_url
        )
        is_succ = bool(result.get("success"))
        await _record_tax_transaction(
            db,
            api_type="GST",
            query_value=req.gstin,
            trade_name=result.get("trade_name"),
            legal_name=result.get("legal_name"),
            status="SUCCESS" if is_succ else "FAILED",
            source="SANDBOX_TEST",
            description=result.get("message") or ("GST test connection successful" if is_succ else "GST test failed"),
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        if is_succ:
            return GSTTestResponse(
                success=True,
                message="GST verification successful! Taxpayer record retrieved.",
                gstin=result.get("gstin"),
                legal_name=result.get("legal_name"),
                trade_name=result.get("trade_name"),
                details=result
            )
        else:
            return GSTTestResponse(
                success=False,
                message=result.get("message") or "GST verification failed.",
                gstin=req.gstin,
                details=result
            )
    except Exception as exc:
        await _record_tax_transaction(
            db,
            api_type="GST",
            query_value=req.gstin,
            status="FAILED",
            source="SANDBOX_TEST",
            description=str(exc)[:250],
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return GSTTestResponse(
            success=False,
            message=f"Connection test error: {str(exc)}"
        )


async def test_pan_connection(
    db: AsyncSession,
    req: PANTestRequest,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> PANTestResponse:
    has_credit, rem_balance, credit_err = await check_and_deduct_tax_credit(
        tenant_id=tenant_id,
        company_code=company_code,
        api_type="PAN"
    )
    if not has_credit:
        await _record_tax_transaction(
            db,
            api_type="PAN",
            query_value=req.pan,
            state_code=req.state_cd or "07",
            status="FAILED",
            source="SANDBOX_TEST",
            description=credit_err,
            credits_deducted=0,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return PANTestResponse(
            success=False,
            message=credit_err,
            pan=req.pan
        )

    company = await get_company_setting(db, office_id=office_id)
    client_id = (req.gsp_client_id or company.gsp_client_id_override or settings.GSP_CLIENT_ID or "").strip()
    client_secret = (req.gsp_client_secret or company.gsp_client_secret_override or settings.GSP_CLIENT_SECRET or "").strip()
    base_url = (req.gsp_base_url or company.gsp_base_url_override or settings.GSP_BASE_URL or "https://gsp.adaequare.com").rstrip("/")

    client = get_gst_pan_client()
    try:
        result = await client.search_by_pan(
            pan=req.pan,
            state_cd=req.state_cd or "07",
            client_id=client_id,
            client_secret=client_secret,
            base_url=base_url
        )
        is_succ = bool(result.get("success"))
        await _record_tax_transaction(
            db,
            api_type="PAN",
            query_value=req.pan,
            state_code=req.state_cd or "07",
            trade_name=result.get("trade_name"),
            legal_name=result.get("legal_name"),
            status="SUCCESS" if is_succ else "FAILED",
            source="SANDBOX_TEST",
            description=result.get("message") or ("PAN test connection successful" if is_succ else "PAN test failed"),
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        if is_succ:
            return PANTestResponse(
                success=True,
                message="PAN verification successful! Taxpayer record retrieved.",
                pan=result.get("pan"),
                gstin=result.get("gstin"),
                legal_name=result.get("legal_name"),
                details=result
            )
        else:
            return PANTestResponse(
                success=False,
                message=result.get("message") or "PAN verification failed.",
                pan=req.pan,
                details=result
            )
    except Exception as exc:
        await _record_tax_transaction(
            db,
            api_type="PAN",
            query_value=req.pan,
            state_code=req.state_cd or "07",
            status="FAILED",
            source="SANDBOX_TEST",
            description=str(exc)[:250],
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return PANTestResponse(
            success=False,
            message=f"Connection test error: {str(exc)}"
        )


async def get_gst_counter_info(
    db: AsyncSession,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> TaxApiCounterResponse:
    company = await get_company_setting(db, office_id=office_id)
    is_active = company.is_gst_active if company.is_gst_active is not None else True

    credits_left = 0
    if tenant_id or company_code:
        try:
            from app.core.database import ControlSessionLocal
            from app.control.models import Tenant as ControlTenant
            async with ControlSessionLocal() as session:
                stmt = select(ControlTenant.gst_credits_left).where(
                    or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
                )
                val = (await session.execute(stmt)).scalar_one_or_none()
                if val is not None:
                    credits_left = int(val)
        except Exception as exc:
            logger.warning(f"Could not load gst_credits_left from control DB: {exc}")

    try:
        def _gst_scope(q):
            return q.where(TaxApiTransaction.issuing_office_id == office_id) if office_id is not None else q

        total_stmt = _gst_scope(select(func.count(TaxApiTransaction.id)).where(TaxApiTransaction.api_type == "GST"))
        total_lookups = (await db.scalar(total_stmt)) or 0

        succ_stmt = _gst_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "GST",
            TaxApiTransaction.status == "SUCCESS"
        ))
        successful_lookups = (await db.scalar(succ_stmt)) or 0

        fail_stmt = _gst_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "GST",
            TaxApiTransaction.status == "FAILED"
        ))
        failed_lookups = (await db.scalar(fail_stmt)) or 0

        from sqlalchemy import desc
        tx_stmt = _gst_scope(select(TaxApiTransaction).where(TaxApiTransaction.api_type == "GST")).order_by(desc(TaxApiTransaction.id)).limit(100)
        tx_rows = (await db.execute(tx_stmt)).scalars().all()

        tx_items = [
            TaxApiTransactionItem(
                id=t.id,
                api_type=t.api_type,
                query_value=t.query_value,
                state_code=t.state_code,
                trade_name=t.trade_name,
                legal_name=t.legal_name,
                status=t.status,
                source=t.source,
                description=t.description,
                counter_after=t.counter_after,
                credits_deducted=t.credits_deducted if t.credits_deducted is not None else 1,
                balance_after=t.balance_after,
                created_at=t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else "",
            )
            for t in tx_rows
        ]

        return TaxApiCounterResponse(
            total_lookups=total_lookups,
            successful_lookups=successful_lookups,
            failed_lookups=failed_lookups,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government GSTIN query and taxpayer profile verification.",
            transactions=tx_items,
        )
    except Exception as exc:
        await db.rollback()
        logger.warning(f"Error fetching GST counter info: {exc}")
        return TaxApiCounterResponse(
            total_lookups=0,
            successful_lookups=0,
            failed_lookups=0,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government GSTIN query and taxpayer profile verification.",
            transactions=[],
        )


async def get_pan_counter_info(
    db: AsyncSession,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> TaxApiCounterResponse:
    company = await get_company_setting(db, office_id=office_id)
    is_active = company.is_pan_active if company.is_pan_active is not None else True

    credits_left = 0
    if tenant_id or company_code:
        try:
            from app.core.database import ControlSessionLocal
            from app.control.models import Tenant as ControlTenant
            async with ControlSessionLocal() as session:
                stmt = select(ControlTenant.pan_credits_left).where(
                    or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
                )
                val = (await session.execute(stmt)).scalar_one_or_none()
                if val is not None:
                    credits_left = int(val)
        except Exception as exc:
            logger.warning(f"Could not load pan_credits_left from control DB: {exc}")

    try:
        def _pan_scope(q):
            return q.where(TaxApiTransaction.issuing_office_id == office_id) if office_id is not None else q

        total_stmt = _pan_scope(select(func.count(TaxApiTransaction.id)).where(TaxApiTransaction.api_type == "PAN"))
        total_lookups = (await db.scalar(total_stmt)) or 0

        succ_stmt = _pan_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "PAN",
            TaxApiTransaction.status == "SUCCESS"
        ))
        successful_lookups = (await db.scalar(succ_stmt)) or 0

        fail_stmt = _pan_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "PAN",
            TaxApiTransaction.status == "FAILED"
        ))
        failed_lookups = (await db.scalar(fail_stmt)) or 0

        from sqlalchemy import desc
        tx_stmt = _pan_scope(select(TaxApiTransaction).where(TaxApiTransaction.api_type == "PAN")).order_by(desc(TaxApiTransaction.id)).limit(100)
        tx_rows = (await db.execute(tx_stmt)).scalars().all()

        tx_items = [
            TaxApiTransactionItem(
                id=t.id,
                api_type=t.api_type,
                query_value=t.query_value,
                state_code=t.state_code,
                trade_name=t.trade_name,
                legal_name=t.legal_name,
                status=t.status,
                source=t.source,
                description=t.description,
                counter_after=t.counter_after,
                credits_deducted=t.credits_deducted if t.credits_deducted is not None else 1,
                balance_after=t.balance_after,
                created_at=t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else "",
            )
            for t in tx_rows
        ]

        return TaxApiCounterResponse(
            total_lookups=total_lookups,
            successful_lookups=successful_lookups,
            failed_lookups=failed_lookups,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government PAN query with 2-digit state jurisdiction code.",
            transactions=tx_items,
        )
    except Exception as exc:
        await db.rollback()
        logger.warning(f"Error fetching PAN counter info: {exc}")
        return TaxApiCounterResponse(
            total_lookups=0,
            successful_lookups=0,
            failed_lookups=0,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government PAN query with 2-digit state jurisdiction code.",
            transactions=[],
        )


# --- RC & DL Verification Services (Vahan & Sarathi API Gateway) ---

async def _get_rc_credentials(db: AsyncSession, office_id: Optional[int] = None) -> tuple[str, str]:
    company = await get_company_setting(db, office_id=office_id)
    api_key = (getattr(company, "rc_api_key_override", None) or settings.RC_API_KEY or settings.FASTAG_API_KEY or "").strip()
    api_url = (getattr(company, "rc_api_url_override", None) or settings.RC_API_URL or "https://logitrack.webcorevision.com:5000/api/v1/vehicle-info").strip()
    return api_key, api_url


async def _get_dl_credentials(db: AsyncSession, office_id: Optional[int] = None) -> tuple[str, str]:
    company = await get_company_setting(db, office_id=office_id)
    api_key = (getattr(company, "dl_api_key_override", None) or settings.DL_API_KEY or settings.FASTAG_API_KEY or "").strip()
    api_url = (getattr(company, "dl_api_url_override", None) or settings.DL_API_URL or "https://logitrack.webcorevision.com:5000/api/v1/driver").strip()
    return api_key, api_url


async def lookup_rc(
    db: AsyncSession,
    vehicle_number: str,
    source: str = "AUTOFILL",
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> RCLookupResponse:
    company = await get_company_setting(db, office_id=office_id)
    if getattr(company, "is_rc_active", True) is False:
        return RCLookupResponse(success=False, message="RC Verification API is currently disabled in API Center.")

    has_credit, rem_balance, credit_err = await check_and_deduct_tax_credit(
        tenant_id=tenant_id,
        company_code=company_code,
        api_type="RC"
    )
    if not has_credit:
        await _record_tax_transaction(
            db,
            api_type="RC",
            query_value=vehicle_number,
            status="FAILED",
            source=source,
            description=credit_err,
            credits_deducted=0,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return RCLookupResponse(success=False, message=credit_err, vehicle_number=vehicle_number)

    api_key, api_url = await _get_rc_credentials(db, office_id=office_id)
    client = get_rc_client()
    try:
        result = await client.verify_rc(
            vehicle_number=vehicle_number,
            api_key=api_key,
            api_url=api_url
        )
        await _record_tax_transaction(
            db,
            api_type="RC",
            query_value=vehicle_number,
            trade_name=result.get("vehicle_description"),
            legal_name=result.get("owner_name"),
            status="SUCCESS" if result.get("success") else "FAILED",
            source=source,
            description=result.get("message") or ("RC verification successful" if result.get("success") else "RC verification failed"),
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return RCLookupResponse(**result)
    except Exception as exc:
        logger.error(f"RC lookup failed for {vehicle_number}: {exc}")
        await _record_tax_transaction(
            db,
            api_type="RC",
            query_value=vehicle_number,
            status="FAILED",
            source=source,
            description=str(exc)[:250],
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return RCLookupResponse(success=False, message=f"RC lookup failed: {str(exc)}", vehicle_number=vehicle_number)


async def lookup_dl(
    db: AsyncSession,
    dlnumber: str,
    dob: str,
    source: str = "AUTOFILL",
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> DLLookupResponse:
    company = await get_company_setting(db, office_id=office_id)
    if getattr(company, "is_dl_active", True) is False:
        return DLLookupResponse(success=False, message="DL Verification API is currently disabled in API Center.")

    has_credit, rem_balance, credit_err = await check_and_deduct_tax_credit(
        tenant_id=tenant_id,
        company_code=company_code,
        api_type="DL"
    )
    if not has_credit:
        await _record_tax_transaction(
            db,
            api_type="DL",
            query_value=dlnumber,
            status="FAILED",
            source=source,
            description=credit_err,
            credits_deducted=0,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return DLLookupResponse(success=False, message=credit_err, dlnumber=dlnumber, dob=dob)

    api_key, api_url = await _get_dl_credentials(db, office_id=office_id)
    client = get_dl_client()
    try:
        result = await client.verify_driver(
            dlnumber=dlnumber,
            dob=dob,
            api_key=api_key,
            api_url=api_url
        )
        await _record_tax_transaction(
            db,
            api_type="DL",
            query_value=dlnumber,
            trade_name=result.get("vehicle_classes"),
            legal_name=result.get("driver_name"),
            status="SUCCESS" if result.get("success") else "FAILED",
            source=source,
            description=result.get("message") or ("DL verification successful" if result.get("success") else "DL verification failed"),
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return DLLookupResponse(**result)
    except Exception as exc:
        logger.error(f"DL lookup failed for {dlnumber}: {exc}")
        await _record_tax_transaction(
            db,
            api_type="DL",
            query_value=dlnumber,
            status="FAILED",
            source=source,
            description=str(exc)[:250],
            credits_deducted=1,
            balance_after=rem_balance,
            office_id=office_id,
        )
        return DLLookupResponse(success=False, message=f"DL lookup failed: {str(exc)}", dlnumber=dlnumber, dob=dob)


async def get_rc_counter_info(
    db: AsyncSession,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> TaxApiCounterResponse:
    company = await get_company_setting(db, office_id=office_id)
    is_active = getattr(company, "is_rc_active", True) if getattr(company, "is_rc_active", None) is not None else True

    credits_left = 0
    if tenant_id or company_code:
        try:
            from app.core.database import ControlSessionLocal
            from app.control.models import Tenant as ControlTenant
            async with ControlSessionLocal() as session:
                stmt = select(ControlTenant.rc_credits_left).where(
                    or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
                )
                val = (await session.execute(stmt)).scalar_one_or_none()
                if val is not None:
                    credits_left = int(val)
        except Exception as exc:
            logger.warning(f"Could not load rc_credits_left from control DB: {exc}")

    try:
        def _rc_scope(q):
            return q.where(TaxApiTransaction.issuing_office_id == office_id) if office_id is not None else q

        total_stmt = _rc_scope(select(func.count(TaxApiTransaction.id)).where(TaxApiTransaction.api_type == "RC"))
        total_lookups = (await db.scalar(total_stmt)) or 0

        succ_stmt = _rc_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "RC",
            TaxApiTransaction.status == "SUCCESS"
        ))
        successful_lookups = (await db.scalar(succ_stmt)) or 0

        fail_stmt = _rc_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "RC",
            TaxApiTransaction.status == "FAILED"
        ))
        failed_lookups = (await db.scalar(fail_stmt)) or 0

        from sqlalchemy import desc
        tx_stmt = _rc_scope(select(TaxApiTransaction).where(TaxApiTransaction.api_type == "RC")).order_by(desc(TaxApiTransaction.id)).limit(100)
        tx_rows = (await db.execute(tx_stmt)).scalars().all()

        tx_items = [
            TaxApiTransactionItem(
                id=t.id,
                api_type=t.api_type,
                query_value=t.query_value,
                state_code=t.state_code,
                trade_name=t.trade_name,
                legal_name=t.legal_name,
                status=t.status,
                source=t.source,
                description=t.description,
                counter_after=t.counter_after,
                credits_deducted=t.credits_deducted if t.credits_deducted is not None else 1,
                balance_after=t.balance_after,
                created_at=t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else "",
            )
            for t in tx_rows
        ]

        return TaxApiCounterResponse(
            total_lookups=total_lookups,
            successful_lookups=successful_lookups,
            failed_lookups=failed_lookups,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government RC verification query via Vahan registry.",
            transactions=tx_items,
        )
    except Exception as exc:
        await db.rollback()
        logger.warning(f"Error fetching RC counter info: {exc}")
        return TaxApiCounterResponse(
            total_lookups=0,
            successful_lookups=0,
            failed_lookups=0,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government RC verification query via Vahan registry.",
            transactions=[],
        )


async def get_dl_counter_info(
    db: AsyncSession,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> TaxApiCounterResponse:
    company = await get_company_setting(db, office_id=office_id)
    is_active = getattr(company, "is_dl_active", True) if getattr(company, "is_dl_active", None) is not None else True

    credits_left = 0
    if tenant_id or company_code:
        try:
            from app.core.database import ControlSessionLocal
            from app.control.models import Tenant as ControlTenant
            async with ControlSessionLocal() as session:
                stmt = select(ControlTenant.dl_credits_left).where(
                    or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
                )
                val = (await session.execute(stmt)).scalar_one_or_none()
                if val is not None:
                    credits_left = int(val)
        except Exception as exc:
            logger.warning(f"Could not load dl_credits_left from control DB: {exc}")

    try:
        def _dl_scope(q):
            return q.where(TaxApiTransaction.issuing_office_id == office_id) if office_id is not None else q

        total_stmt = _dl_scope(select(func.count(TaxApiTransaction.id)).where(TaxApiTransaction.api_type == "DL"))
        total_lookups = (await db.scalar(total_stmt)) or 0

        succ_stmt = _dl_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "DL",
            TaxApiTransaction.status == "SUCCESS"
        ))
        successful_lookups = (await db.scalar(succ_stmt)) or 0

        fail_stmt = _dl_scope(select(func.count(TaxApiTransaction.id)).where(
            TaxApiTransaction.api_type == "DL",
            TaxApiTransaction.status == "FAILED"
        ))
        failed_lookups = (await db.scalar(fail_stmt)) or 0

        from sqlalchemy import desc
        tx_stmt = _dl_scope(select(TaxApiTransaction).where(TaxApiTransaction.api_type == "DL")).order_by(desc(TaxApiTransaction.id)).limit(100)
        tx_rows = (await db.execute(tx_stmt)).scalars().all()

        tx_items = [
            TaxApiTransactionItem(
                id=t.id,
                api_type=t.api_type,
                query_value=t.query_value,
                state_code=t.state_code,
                trade_name=t.trade_name,
                legal_name=t.legal_name,
                status=t.status,
                source=t.source,
                description=t.description,
                counter_after=t.counter_after,
                credits_deducted=t.credits_deducted if t.credits_deducted is not None else 1,
                balance_after=t.balance_after,
                created_at=t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else "",
            )
            for t in tx_rows
        ]

        return TaxApiCounterResponse(
            total_lookups=total_lookups,
            successful_lookups=successful_lookups,
            failed_lookups=failed_lookups,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government DL verification query via Sarathi registry.",
            transactions=tx_items,
        )
    except Exception as exc:
        await db.rollback()
        logger.warning(f"Error fetching DL counter info: {exc}")
        return TaxApiCounterResponse(
            total_lookups=0,
            successful_lookups=0,
            failed_lookups=0,
            api_calls_left=credits_left,
            is_active=is_active,
            pricing_notice="Standard government DL verification query via Sarathi registry.",
            transactions=[],
        )


async def test_rc_connection(
    db: AsyncSession,
    req: RCTestRequest,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> RCTestResponse:
    company = await get_company_setting(db, office_id=office_id)
    api_key = (req.rc_api_key or getattr(company, "rc_api_key_override", None) or settings.RC_API_KEY or settings.FASTAG_API_KEY or "").strip()
    api_url = (req.rc_api_url or getattr(company, "rc_api_url_override", None) or settings.RC_API_URL or "https://logitrack.webcorevision.com:5000/api/v1/vehicle-info").strip()

    if not api_key:
        return RCTestResponse(success=False, message="No RC API Key configured. Please enter or configure your API key in API Center.", vehicle_number=req.vehicle_number)

    client = get_rc_client()
    try:
        res = await client.verify_rc(req.vehicle_number, api_key=api_key, api_url=api_url)
        return RCTestResponse(
            success=bool(res.get("success")),
            message=res.get("message") or ("RC verified successfully" if res.get("success") else "RC verification failed"),
            vehicle_number=res.get("vehicle_number"),
            details=res
        )
    except Exception as exc:
        return RCTestResponse(success=False, message=f"RC test connection failed: {str(exc)}", vehicle_number=req.vehicle_number)


async def test_dl_connection(
    db: AsyncSession,
    req: DLTestRequest,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> DLTestResponse:
    company = await get_company_setting(db, office_id=office_id)
    api_key = (req.dl_api_key or getattr(company, "dl_api_key_override", None) or settings.DL_API_KEY or settings.FASTAG_API_KEY or "").strip()
    api_url = (req.dl_api_url or getattr(company, "dl_api_url_override", None) or settings.DL_API_URL or "https://logitrack.webcorevision.com:5000/api/v1/driver").strip()

    if not api_key:
        return DLTestResponse(success=False, message="No DL API Key configured. Please enter or configure your API key in API Center.", dlnumber=req.dlnumber)

    client = get_dl_client()
    try:
        res = await client.verify_driver(req.dlnumber, dob=req.dob, api_key=api_key, api_url=api_url)
        return DLTestResponse(
            success=bool(res.get("success")),
            message=res.get("message") or ("DL verified successfully" if res.get("success") else "DL verification failed"),
            dlnumber=res.get("dlnumber"),
            details=res
        )
    except Exception as exc:
        return DLTestResponse(success=False, message=f"DL test connection failed: {str(exc)}", dlnumber=req.dlnumber)


async def get_fastag_wallet_info(
    tenant_db: Optional[AsyncSession] = None,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> FastagWalletResponse:
    from app.core.database import ControlSessionLocal, get_tenant_session_maker
    from app.control.models import Tenant as ControlTenant
    from app.tenant_db.models import FastagWalletTransaction
    from sqlalchemy import select, or_, desc

    # 1. Fetch credits_left from panther_control database
    credits_left = 0
    resolved_company_code = company_code
    try:
        async with ControlSessionLocal() as session:
            stmt = select(ControlTenant).where(
                or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
            )
            res = await session.execute(stmt)
            tenant_obj = res.scalar_one_or_none()
            if tenant_obj:
                credits_left = int(tenant_obj.fastag_credits_left or 0)
                if not resolved_company_code:
                    resolved_company_code = tenant_obj.company_code
    except Exception as e:
        logger.warning(f"Error fetching fastag_credits_left from panther_control: {e}")
        credits_left = 0

    # 2. Fetch transaction ledger strictly from tenant-specific database (NEVER from panther_control)
    tx_objs = []
    try:
        if tenant_db:
            tx_stmt = select(FastagWalletTransaction).order_by(desc(FastagWalletTransaction.id)).limit(100)
            if office_id is not None:
                tx_stmt = tx_stmt.where(FastagWalletTransaction.issuing_office_id == office_id)
            tx_res = await tenant_db.execute(tx_stmt)
            tx_objs = tx_res.scalars().all()
        elif resolved_company_code:
            resolved_db_name = f"panther_tenant_{resolved_company_code.lower()}"
            t_session_maker = get_tenant_session_maker(resolved_db_name)
            async with t_session_maker() as t_session:
                tx_stmt = select(FastagWalletTransaction).order_by(desc(FastagWalletTransaction.id)).limit(100)
                if office_id is not None:
                    tx_stmt = tx_stmt.where(FastagWalletTransaction.issuing_office_id == office_id)
                tx_res = await t_session.execute(tx_stmt)
                tx_objs = tx_res.scalars().all()
    except Exception as tx_err:
        if tenant_db:
            await tenant_db.rollback()
        logger.warning(f"Error fetching fastag transactions from tenant DB: {tx_err}")
        tx_objs = []

    transactions = [
        FastagWalletTransactionItem(
            id=tx.id,
            created_at=tx.created_at,
            transaction_type=tx.transaction_type,
            api_calls_count=tx.api_calls_count,
            rate_per_call=float(tx.rate_per_call),
            amount=float(tx.amount),
            vehicle_number=tx.vehicle_number,
            description=tx.description,
            balance_after=tx.balance_after,
        )
        for tx in tx_objs
    ]

    # 3. Fetch FASTag rate limit cooldown from company_settings (default 10 min)
    cooldown_minutes = 10
    try:
        if tenant_db:
            cs = await get_company_setting(tenant_db, office_id=office_id)
            if cs and cs.fastag_cooldown_minutes is not None:
                cooldown_minutes = cs.fastag_cooldown_minutes
        elif resolved_company_code:
            resolved_db_name = f"panther_tenant_{resolved_company_code.lower()}"
            t_session_maker = get_tenant_session_maker(resolved_db_name)
            async with t_session_maker() as t_session:
                cs = await get_company_setting(t_session, office_id=office_id)
                if cs and cs.fastag_cooldown_minutes is not None:
                    cooldown_minutes = cs.fastag_cooldown_minutes
    except Exception as cs_err:
        logger.warning(f"Error fetching fastag cooldown from company_settings: {cs_err}")

    return FastagWalletResponse(
        api_calls_left=credits_left,
        rate_per_fetch=1.50,
        equivalent_balance_inr=round(float(credits_left * 1.50), 2),
        is_exhausted=(credits_left <= 0),
        pricing_notice="Standard tariff: ₹1.50 per vehicle fetch. Calls are blocked when balance reaches 0. Recharges are managed by system administrator.",
        cooldown_minutes=cooldown_minutes,
        transactions=transactions,
    )


async def update_fastag_cooldown(
    db: AsyncSession, cooldown_minutes: int, office_id: Optional[int] = None
) -> int:
    company = await get_company_setting(db, office_id=office_id)
    company.fastag_cooldown_minutes = max(1, cooldown_minutes)
    company.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(company)
    return company.fastag_cooldown_minutes


# --- SIM Tracking Wallet Operations (panther_control & isolated tenant DB) ---

async def get_sim_wallet_info(
    tenant_db: Optional[AsyncSession] = None,
    tenant_id: Optional[str] = None,
    company_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> SimWalletResponse:
    from app.core.database import ControlSessionLocal, get_tenant_session_maker
    from app.control.models import Tenant as ControlTenant
    from app.tenant_db.models import SimWalletTransaction, SIMTripRecord
    from sqlalchemy import select, or_, desc, func

    balance_inr = Decimal("0.00")
    resolved_company_code = company_code
    try:
        async with ControlSessionLocal() as session:
            stmt = select(ControlTenant).where(
                or_(ControlTenant.tenant_id == tenant_id, ControlTenant.company_code == company_code)
            )
            res = await session.execute(stmt)
            tenant_obj = res.scalar_one_or_none()
            if tenant_obj:
                balance_inr = Decimal(str(tenant_obj.sim_wallet_balance or 0.00))
                if not resolved_company_code:
                    resolved_company_code = tenant_obj.company_code
    except Exception as e:
        logger.warning(f"Error fetching sim_wallet_balance from panther_control: {e}")
        balance_inr = Decimal("0.00")

    # Fetch transactions and active trips count
    tx_objs = []
    active_trips_count = 0
    try:
        if tenant_db:
            tx_stmt = select(SimWalletTransaction).order_by(desc(SimWalletTransaction.id)).limit(100)
            if office_id is not None:
                tx_stmt = tx_stmt.where(SimWalletTransaction.issuing_office_id == office_id)
            tx_res = await tenant_db.execute(tx_stmt)
            tx_objs = tx_res.scalars().all()

            cnt_stmt = select(func.count(SIMTripRecord.id)).where(SIMTripRecord.status.ilike("open"))
            if office_id is not None:
                cnt_stmt = cnt_stmt.where(SIMTripRecord.issuing_office_id == office_id)
            cnt_res = await tenant_db.execute(cnt_stmt)
            active_trips_count = cnt_res.scalar() or 0
        elif resolved_company_code:
            resolved_db_name = f"panther_tenant_{resolved_company_code.lower()}"
            t_session_maker = get_tenant_session_maker(resolved_db_name)
            async with t_session_maker() as t_session:
                tx_stmt = select(SimWalletTransaction).order_by(desc(SimWalletTransaction.id)).limit(100)
                if office_id is not None:
                    tx_stmt = tx_stmt.where(SimWalletTransaction.issuing_office_id == office_id)
                tx_res = await t_session.execute(tx_stmt)
                tx_objs = tx_res.scalars().all()

                cnt_stmt = select(func.count(SIMTripRecord.id)).where(SIMTripRecord.status.ilike("open"))
                if office_id is not None:
                    cnt_stmt = cnt_stmt.where(SIMTripRecord.issuing_office_id == office_id)
                cnt_res = await t_session.execute(cnt_stmt)
                active_trips_count = cnt_res.scalar() or 0
    except Exception as tx_err:
        if tenant_db:
            await tenant_db.rollback()
        logger.warning(f"Error fetching sim transactions from tenant DB: {tx_err}")
        tx_objs = []

    transactions = [
        SimWalletTransactionItem(
            id=tx.id,
            created_at=tx.created_at,
            transaction_type=tx.transaction_type,
            amount=float(tx.amount),
            rate_per_day=float(tx.rate_per_day),
            days_billed=tx.days_billed,
            vehicle_number=tx.vehicle_number,
            trip_id=tx.trip_id,
            description=tx.description,
            balance_after=float(tx.balance_after),
        )
        for tx in tx_objs
    ]

    bal_float = round(float(balance_inr), 2)
    return SimWalletResponse(
        balance_inr=bal_float,
        rate_per_day=8.50,
        active_trips_count=active_trips_count,
        is_exhausted=(bal_float < 8.50),
        pricing_notice="Standard tariff: ₹8.50 per trip per 24 hours (unlimited location fetch in a day). Wallet balance is maintained directly in database by system administrator.",
        transactions=transactions,
    )

