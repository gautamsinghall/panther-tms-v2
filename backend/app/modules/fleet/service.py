from collections import defaultdict
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, List, Optional, Tuple, Dict
from sqlalchemy import select, func, or_, desc, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, raiseload

from app.core.errors import AppException
from app.core.fy import derive_financial_year, fy_date_bounds, normalize_financial_year
import app.tenant_db.models as models
from app.modules.fleet.schemas import (
    TripExpenseCreate,
    TripExpenseUpdate,
    TripAdvanceCreate,
    TripAdvanceSettle,
    VehicleDocumentCreate,
    VehicleDocumentUpdate,
    VehicleHealthUpdate,
    TyreCreate,
    TyreUpdate,
    RepairServiceCreate,
    RepairServiceUpdate,
    TruckPnLResponse,
    TruckPnLSummary,
    TruckPnLVehicleItem,
    TruckPnLTripDrilldownItem,
    TripExpenseRegisterResponse,
    TripExpenseRegisterItem,
    TripExpenseCategorySubtotal,
    CompanyVehicleAccountingCreate,
    CompanyVehicleAccountingSummary,
    DriverLedgerReportItem,
    DriverLedgerReportResponse,
    TripProfitabilityItem,
    TripProfitabilityResponse,
)

# ==============================================================================
# Helper for Unique Identifiers
# ==============================================================================

async def _generate_expense_number(session: AsyncSession, office_id: Optional[int] = None) -> str:
    today = date.today()
    prefix = f"EXP-{today.year}-"
    stmt = select(func.count(models.TripExpense.id))
    if office_id is not None:
        stmt = stmt.where(models.TripExpense.issuing_office_id == office_id)
    res = await session.execute(stmt)
    count = res.scalar() or 0
    return f"{prefix}{count + 1:04d}"


async def _generate_advance_number(session: AsyncSession, office_id: Optional[int] = None) -> str:
    today = date.today()
    prefix = f"ADV-{today.year}-"
    stmt = select(func.count(models.TripAdvance.id))
    if office_id is not None:
        stmt = stmt.where(models.TripAdvance.issuing_office_id == office_id)
    res = await session.execute(stmt)
    count = res.scalar() or 0
    return f"{prefix}{count + 1:04d}"


async def _generate_job_card_number(session: AsyncSession, office_id: Optional[int] = None) -> str:
    today = date.today()
    prefix = f"JC-{today.year}-"
    stmt = select(func.count(models.RepairServiceRecord.id))
    if office_id is not None:
        stmt = stmt.where(models.RepairServiceRecord.issuing_office_id == office_id)
    res = await session.execute(stmt)
    count = res.scalar() or 0
    return f"{prefix}{count + 1:04d}"


# ==============================================================================
# 1 & 2. Trip Expense & Trip Advance Services (delegated to trip_service)
# ==============================================================================
from app.modules.fleet.trip_service import (
    get_trip_context_by_lr,
    get_trip_context_by_hc,
    get_trip_context_by_otc,
    create_trip_expense,
    list_trip_expenses,
    get_trip_expense,
    update_trip_expense,
    void_trip_expense,
    delete_trip_expense,
    create_trip_advance,
    list_trip_advances,
    get_trip_advance,
    update_trip_advance,
    void_trip_advance,
    settle_trip_advance,
    preview_driver_settlement,
    create_driver_settlement,
    list_driver_settlements,
    get_driver_settlement,
    void_driver_settlement,
)
from app.modules.fleet.fastag_expense_service import (
    create_fastag_expense,
    get_fastag_expense,
    get_fastag_expense_summary,
    list_fastag_expenses,
    update_fastag_expense,
    void_fastag_expense,
    delete_fastag_expense,
)


# ==============================================================================
# 3. Vehicle Documents & Compliance Service
# ==============================================================================

async def create_document(
    session: AsyncSession, data: VehicleDocumentCreate, office_id: Optional[int] = None
) -> models.VehicleDocument:
    doc = models.VehicleDocument(
        issuing_office_id=office_id,
        vehicle_number=data.vehicle_number.strip().upper(),
        vehicle_type=data.vehicle_type.strip().upper(),
        doc_type=data.doc_type.strip().upper(),
        document_number=data.document_number.strip(),
        issuing_authority=data.issuing_authority,
        valid_from=data.valid_from,
        valid_till=data.valid_till,
        file_url=data.file_url,
        status=data.status.strip().upper(),
        remarks=data.remarks,
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)
    return doc


async def list_documents(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    doc_type: Optional[str] = None,
    status: Optional[str] = None,
    office_id: Optional[int] = None,
) -> List[models.VehicleDocument]:
    stmt = select(models.VehicleDocument).order_by(models.VehicleDocument.valid_till.asc())
    if office_id is not None:
        stmt = stmt.where(models.VehicleDocument.issuing_office_id == office_id)
    if vehicle_number:
        stmt = stmt.where(models.VehicleDocument.vehicle_number == vehicle_number.strip().upper())
    if doc_type:
        stmt = stmt.where(models.VehicleDocument.doc_type == doc_type.strip().upper())
    if status:
        stmt = stmt.where(models.VehicleDocument.status == status.strip().upper())

    res = await session.execute(stmt)
    return res.scalars().all()


async def update_document(session: AsyncSession, doc_id: int, data: VehicleDocumentUpdate) -> models.VehicleDocument:
    stmt = select(models.VehicleDocument).where(models.VehicleDocument.id == doc_id)
    res = await session.execute(stmt)
    doc = res.scalar_one_or_none()
    if not doc:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Vehicle document #{doc_id} not found.")

    for field, val in data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(doc, field, val)

    await session.commit()
    await session.refresh(doc)
    return doc


async def delete_document(session: AsyncSession, doc_id: int) -> None:
    stmt = select(models.VehicleDocument).where(models.VehicleDocument.id == doc_id)
    res = await session.execute(stmt)
    doc = res.scalar_one_or_none()
    if not doc:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Vehicle document #{doc_id} not found.")
    await session.delete(doc)
    await session.commit()


# ==============================================================================
# 4. Vehicle Health & Current Status Service
# ==============================================================================

async def get_vehicle_health(
    session: AsyncSession, vehicle_number: str, office_id: Optional[int] = None
) -> models.VehicleHealthRecord:
    v_clean = vehicle_number.strip().upper()
    stmt = select(models.VehicleHealthRecord).where(models.VehicleHealthRecord.vehicle_number == v_clean)
    if office_id is not None:
        stmt = stmt.where(models.VehicleHealthRecord.issuing_office_id == office_id)
    res = await session.execute(stmt)
    vh = res.scalar_one_or_none()
    if not vh:
        # Create an initial health record if not found
        vh = models.VehicleHealthRecord(
            issuing_office_id=office_id,
            vehicle_number=v_clean,
            odometer_km=0,
            engine_health="GOOD",
            battery_status="HEALTHY",
            status="ROADWORTHY",
            current_status="AVAILABLE",
            last_inspected_at=datetime.now(timezone.utc),
        )
        session.add(vh)
        await session.commit()
        await session.refresh(vh)
    return vh


async def update_vehicle_health(
    session: AsyncSession,
    vehicle_number: str,
    data: VehicleHealthUpdate,
    office_id: Optional[int] = None,
) -> models.VehicleHealthRecord:
    vh = await get_vehicle_health(session, vehicle_number, office_id=office_id)
    for field, val in data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(vh, field, val)
    vh.last_inspected_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(vh)
    return vh


async def list_all_vehicle_health(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[models.VehicleHealthRecord]:
    stmt = select(models.VehicleHealthRecord).options(raiseload("*")).order_by(models.VehicleHealthRecord.vehicle_number.asc())
    if office_id is not None:
        stmt = stmt.where(models.VehicleHealthRecord.issuing_office_id == office_id)
    res = await session.execute(stmt)
    return res.scalars().all()


async def get_all_vehicle_current_status(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[dict]:
    # Query all company vehicles and market vehicles
    cv_stmt = select(models.CompanyVehicle).options(raiseload("*")).where(models.CompanyVehicle.is_active == True)
    mv_stmt = select(models.MarketVehicle).options(raiseload("*")).where(models.MarketVehicle.is_active == True)
    h_stmt = select(models.VehicleHealthRecord).options(raiseload("*"))
    lr_stmt = select(models.LR).options(raiseload("*")).where(models.LR.status.in_(["BOOKED", "DISPATCHED", "IN_TRANSIT"]))
    if office_id is not None:
        cv_stmt = cv_stmt.where(models.CompanyVehicle.issuing_office_id == office_id)
        mv_stmt = mv_stmt.where(models.MarketVehicle.issuing_office_id == office_id)
        h_stmt = h_stmt.where(models.VehicleHealthRecord.issuing_office_id == office_id)
        lr_stmt = lr_stmt.where(models.LR.issuing_office_id == office_id)

    cv_res = await session.execute(cv_stmt)
    company_vehicles = cv_res.scalars().all()

    mv_res = await session.execute(mv_stmt)
    market_vehicles = mv_res.scalars().all()

    # Query health records map
    h_res = await session.execute(h_stmt)
    health_map = {h.vehicle_number: h for h in h_res.scalars().all()}

    # Query recent active LRs map
    lr_res = await session.execute(lr_stmt)
    active_lrs = lr_res.scalars().all()
    active_lr_map = {l.vehicle_number: l for l in active_lrs}

    result = []
    # 1. Company vehicles
    for cv in company_vehicles:
        v_num = cv.vehicle_number
        h = health_map.get(v_num)
        active_lr = active_lr_map.get(v_num)
        cur_stat = h.current_status if h else ("IN_TRANSIT" if active_lr else "AVAILABLE")
        health_stat = h.status if h else "ROADWORTHY"
        odo = h.odometer_km if h else cv.current_odometer_km
        loc = h.current_location if h else ("En route" if active_lr else "Depot Hub")

        result.append({
            "vehicle_number": v_num,
            "vehicle_type": "COMPANY",
            "model": cv.vehicle_type,
            "current_status": cur_stat,
            "health_status": health_stat,
            "odometer_km": odo,
            "current_location": loc,
            "active_driver_name": active_lr.driver_name if active_lr else None,
            "active_lr_number": active_lr.lr_number if active_lr else None,
        })

    # 2. Market vehicles
    for mv in market_vehicles:
        v_num = mv.vehicle_number
        h = health_map.get(v_num)
        active_lr = active_lr_map.get(v_num)
        cur_stat = h.current_status if h else ("IN_TRANSIT" if active_lr else "AVAILABLE")
        health_stat = h.status if h else "ROADWORTHY"
        odo = h.odometer_km if h else 0
        loc = h.current_location if h else ("En route" if active_lr else "Market Available")

        result.append({
            "vehicle_number": v_num,
            "vehicle_type": "MARKET",
            "model": mv.vehicle_type,
            "current_status": cur_stat,
            "health_status": health_stat,
            "odometer_km": odo,
            "current_location": loc,
            "active_driver_name": active_lr.driver_name if active_lr else None,
            "active_lr_number": active_lr.lr_number if active_lr else None,
        })

    return result


# ==============================================================================
# 5. Tyre Management Service
# ==============================================================================

async def create_tyre(
    session: AsyncSession, data: TyreCreate, office_id: Optional[int] = None
) -> models.TyreRecord:
    tyre = models.TyreRecord(
        issuing_office_id=office_id,
        serial_number=data.serial_number.strip().upper(),
        brand=data.brand.strip(),
        size=data.size.strip(),
        vehicle_number=data.vehicle_number.strip().upper() if data.vehicle_number else None,
        axle_position=data.axle_position,
        initial_tread_depth_mm=data.initial_tread_depth_mm,
        current_tread_depth_mm=data.current_tread_depth_mm,
        installed_date=data.installed_date,
        installed_odometer_km=data.installed_odometer_km,
        total_km_run=data.total_km_run,
        purchase_cost=data.purchase_cost,
        status=data.status.strip().upper(),
        remarks=data.remarks,
    )
    session.add(tyre)
    await session.commit()
    await session.refresh(tyre)
    return tyre


async def list_tyres(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    status: Optional[str] = None,
    office_id: Optional[int] = None,
) -> List[models.TyreRecord]:
    stmt = select(models.TyreRecord).order_by(models.TyreRecord.serial_number.asc())
    if office_id is not None:
        stmt = stmt.where(models.TyreRecord.issuing_office_id == office_id)
    if vehicle_number:
        stmt = stmt.where(models.TyreRecord.vehicle_number == vehicle_number.strip().upper())
    if status:
        stmt = stmt.where(models.TyreRecord.status == status.strip().upper())
    res = await session.execute(stmt)
    return res.scalars().all()


async def update_tyre(session: AsyncSession, tyre_id: int, data: TyreUpdate) -> models.TyreRecord:
    stmt = select(models.TyreRecord).where(models.TyreRecord.id == tyre_id)
    res = await session.execute(stmt)
    tyre = res.scalar_one_or_none()
    if not tyre:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Tyre #{tyre_id} not found.")

    for field, val in data.model_dump(exclude_unset=True).items():
        if val is not None:
            if field == "vehicle_number" and val:
                val = val.strip().upper()
            setattr(tyre, field, val)

    await session.commit()
    await session.refresh(tyre)
    return tyre


async def delete_tyre(session: AsyncSession, tyre_id: int) -> None:
    stmt = select(models.TyreRecord).where(models.TyreRecord.id == tyre_id)
    res = await session.execute(stmt)
    tyre = res.scalar_one_or_none()
    if not tyre:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Tyre #{tyre_id} not found.")
    await session.delete(tyre)
    await session.commit()


# ==============================================================================
# 6. Workshop Repair & Service Service
# ==============================================================================

async def create_service(
    session: AsyncSession, data: RepairServiceCreate, office_id: Optional[int] = None
) -> models.RepairServiceRecord:
    jc_no = data.job_card_number or await _generate_job_card_number(session, office_id=office_id)
    tot = data.total_cost if data.total_cost > 0 else (data.parts_cost + data.labor_cost)

    srv = models.RepairServiceRecord(
        issuing_office_id=office_id,
        job_card_number=jc_no,
        vehicle_number=data.vehicle_number.strip().upper(),
        service_type=data.service_type.strip().upper(),
        workshop_name=data.workshop_name.strip(),
        service_date=data.service_date,
        completion_date=data.completion_date,
        odometer_km=data.odometer_km,
        description_of_work=data.description_of_work,
        parts_cost=data.parts_cost,
        labor_cost=data.labor_cost,
        total_cost=tot,
        invoice_number=data.invoice_number,
        status=data.status.strip().upper(),
        remarks=data.remarks,
    )
    session.add(srv)

    # Update vehicle health last service info
    vh_stmt = select(models.VehicleHealthRecord).where(
        models.VehicleHealthRecord.vehicle_number == data.vehicle_number.strip().upper()
    )
    if office_id is not None:
        vh_stmt = vh_stmt.where(models.VehicleHealthRecord.issuing_office_id == office_id)
    vh_res = await session.execute(vh_stmt)
    vh = vh_res.scalar_one_or_none()
    if vh:
        vh.last_service_date = data.service_date
        if data.odometer_km > 0:
            vh.last_service_km = data.odometer_km
            vh.next_service_km = data.odometer_km + 15000

    await session.commit()
    await session.refresh(srv)
    return srv


async def list_services(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    service_type: Optional[str] = None,
    status: Optional[str] = None,
    office_id: Optional[int] = None,
) -> List[models.RepairServiceRecord]:
    stmt = select(models.RepairServiceRecord).options(raiseload("*")).order_by(desc(models.RepairServiceRecord.service_date))
    if office_id is not None:
        stmt = stmt.where(models.RepairServiceRecord.issuing_office_id == office_id)
    if vehicle_number:
        stmt = stmt.where(models.RepairServiceRecord.vehicle_number == vehicle_number.strip().upper())
    if service_type:
        stmt = stmt.where(models.RepairServiceRecord.service_type == service_type.strip().upper())
    if status:
        stmt = stmt.where(models.RepairServiceRecord.status == status.strip().upper())
    res = await session.execute(stmt)
    return res.scalars().all()


async def update_service(session: AsyncSession, service_id: int, data: RepairServiceUpdate) -> models.RepairServiceRecord:
    stmt = select(models.RepairServiceRecord).where(models.RepairServiceRecord.id == service_id)
    res = await session.execute(stmt)
    srv = res.scalar_one_or_none()
    if not srv:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Repair service #{service_id} not found.")

    for field, val in data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(srv, field, val)

    if srv.total_cost == Decimal("0.00") and (srv.parts_cost > 0 or srv.labor_cost > 0):
        srv.total_cost = srv.parts_cost + srv.labor_cost

    await session.commit()
    await session.refresh(srv)
    return srv


# ==============================================================================
# 7. Company-Owned Vehicle Asset, Loan & Depreciation Accounting
# ==============================================================================

async def post_company_vehicle_accounting_entry(
    session: AsyncSession,
    vehicle_id: int,
    data: CompanyVehicleAccountingCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Post balanced double-entry accounting for Company-Owned Trucks:
    - VEHICLE_PURCHASE (Dr Fixed Asset; Cr Bank/Cash, Vehicle Loan, Purchase Payable)
    - PURCHASE_PAYABLE_PAYMENT (Dr Purchase Payable / Vendor; Cr Bank/Cash)
    - VEHICLE_LOAN_RECEIPT (Dr Bank/Cash/Payable; Cr Vehicle Loan)
    - LOAN_EMI_REPAYMENT (Dr Vehicle Loan [principal], Dr Loan Interest Exp [interest]; Cr Bank/Cash)
    - VEHICLE_DEPRECIATION (Dr Depreciation Exp; Cr Accumulated Depreciation)
    - VEHICLE_INSURANCE (Dr Vehicle Insurance Exp; Cr Bank/Cash/Payable)
    - VEHICLE_REPAIR (Dr Vehicle Maint Exp; Cr Bank/Cash/Payable)
    """
    from app.modules.accounts.service import ensure_standard_accounts, get_fallback_account_id
    from app.modules.accounts.master_ledger_service import get_or_create_party_account
    from app.modules.fleet.trip_service import _sync_voucher_ledger, _resolve_credit_account_for_advance

    veh = await session.get(models.CompanyVehicle, vehicle_id)
    if not veh:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Company Vehicle #{vehicle_id} not found.")

    eff_office_id = office_id or veh.issuing_office_id
    await ensure_standard_accounts(session, office_id=eff_office_id)

    veh_asset_acc = await get_or_create_party_account(
        session, "COMPANY_VEHICLE", veh.id, veh.vehicle_number, f"VEH_{veh.id:04d}", office_id=eff_office_id
    )
    veh_loan_acc = await get_or_create_party_account(
        session, "VEHICLE_LOAN", veh.id, veh.vehicle_number, f"VLOAN_{veh.id:04d}", office_id=eff_office_id
    )
    veh_dep_acc = await get_or_create_party_account(
        session, "VEHICLE_ACCUM_DEP", veh.id, veh.vehicle_number, f"VDEP_{veh.id:04d}", office_id=eff_office_id
    )
    loan_acc_id = veh_loan_acc.id if veh_loan_acc else await get_fallback_account_id(session, "ACC_VEHICLE_LOAN", "LIABILITY", office_id=eff_office_id)
    accum_dep_acc_id = veh_dep_acc.id if veh_dep_acc else await get_fallback_account_id(session, "ACC_ACCUMULATED_DEP", "LIABILITY", office_id=eff_office_id)

    if data.vendor_id:
        vend = await session.get(models.Vendor, data.vendor_id)
        if not vend:
            raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Vendor #{data.vendor_id} not found.")
        payable_acc_id = (await get_or_create_party_account(session, "VENDOR", vend.id, vend.name, vend.pan, office_id=eff_office_id)).id
        party_name = vend.name
    else:
        payable_acc_id = await get_fallback_account_id(session, "ACC_VEHICLE_PURCHASE_PAYABLE", "LIABILITY", office_id=eff_office_id)
        party_name = veh.vehicle_number

    pmode = (data.payment_mode or "BANK").strip().upper()
    tx_type = "CASH_PAYMENT" if pmode == "CASH" else "BANK_PAYMENT"
    bank_cash_acc_id = await _resolve_credit_account_for_advance(
        session, tx_type, pmode, None, data.company_bank_account_id, office_id=eff_office_id
    )

    etype = (data.entry_type or "").strip().upper()
    eff_fy = normalize_financial_year(data.financial_year) or derive_financial_year(data.voucher_date)
    ledger_lines: List[Tuple[int, Decimal, Decimal, str]] = []
    tot_amt = Decimal(str(data.total_amount or "0.00"))
    narration = data.narration or f"{etype.replace('_', ' ').title()} | Truck {veh.vehicle_number}"

    if etype == "VEHICLE_PURCHASE":
        dp = Decimal(str(data.down_payment_amount or "0.00"))
        ln = Decimal(str(data.loan_amount or "0.00"))
        pay = Decimal(str(data.payable_amount or "0.00"))
        if tot_amt <= Decimal("0.00"):
            tot_amt = dp + ln + pay
        if dp + ln + pay == Decimal("0.00") and tot_amt > Decimal("0.00"):
            pay = tot_amt
        if abs((dp + ln + pay) - tot_amt) >= Decimal("0.01") or tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="UNBALANCED_PURCHASE", message="Down payment + Loan + Purchase Payable must equal Total Vehicle Purchase Price.")
        ledger_lines.append((veh_asset_acc.id, tot_amt, Decimal("0.00"), f"{narration} [Fixed Asset Capitalization]"))
        if dp > Decimal("0.00"):
            ledger_lines.append((bank_cash_acc_id, Decimal("0.00"), dp, f"{narration} [Down Payment]"))
        if ln > Decimal("0.00"):
            ledger_lines.append((loan_acc_id, Decimal("0.00"), ln, f"{narration} [Vehicle Loan Financed]"))
        if pay > Decimal("0.00"):
            ledger_lines.append((payable_acc_id, Decimal("0.00"), pay, f"{narration} [Purchase Payable]"))
        primary_acc_id = veh_asset_acc.id

    elif etype == "PURCHASE_PAYABLE_PAYMENT":
        if tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Payment amount must be greater than zero.")
        ledger_lines.append((payable_acc_id, tot_amt, Decimal("0.00"), f"{narration} [Clear Purchase Payable]"))
        ledger_lines.append((bank_cash_acc_id, Decimal("0.00"), tot_amt, f"{narration} [Bank/Cash Paid]"))
        primary_acc_id = payable_acc_id

    elif etype == "VEHICLE_LOAN_RECEIPT":
        if tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Loan amount must be greater than zero.")
        dr_target = payable_acc_id if pmode == "PAYABLE" else bank_cash_acc_id
        ledger_lines.append((dr_target, tot_amt, Decimal("0.00"), f"{narration} [Loan Disbursed]"))
        ledger_lines.append((loan_acc_id, Decimal("0.00"), tot_amt, f"{narration} [Vehicle Loan Liability]"))
        primary_acc_id = loan_acc_id

    elif etype == "LOAN_EMI_REPAYMENT":
        prin = Decimal(str(data.principal_amount or "0.00"))
        intr = Decimal(str(data.interest_amount or "0.00"))
        tot_amt = prin + intr
        if tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Principal + Interest must be greater than zero.")
        if prin > Decimal("0.00"):
            ledger_lines.append((loan_acc_id, prin, Decimal("0.00"), f"{narration} [Loan Principal Repayment]"))
        if intr > Decimal("0.00"):
            int_exp_id = await get_fallback_account_id(session, "ACC_LOAN_INTEREST_EXP", "EXPENSE", office_id=eff_office_id)
            ledger_lines.append((int_exp_id, intr, Decimal("0.00"), f"{narration} [Loan Interest Expense]"))
        ledger_lines.append((bank_cash_acc_id, Decimal("0.00"), tot_amt, f"{narration} [EMI Paid]"))
        primary_acc_id = loan_acc_id

    elif etype == "VEHICLE_DEPRECIATION":
        if tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Depreciation amount must be greater than zero.")
        dep_exp_id = await get_fallback_account_id(session, "ACC_DEPRECIATION_EXP", "EXPENSE", office_id=eff_office_id)
        ledger_lines.append((dep_exp_id, tot_amt, Decimal("0.00"), f"{narration} [Depreciation Expense]"))
        ledger_lines.append((accum_dep_acc_id, Decimal("0.00"), tot_amt, f"{narration} [Accumulated Depreciation]"))
        primary_acc_id = accum_dep_acc_id

    elif etype == "VEHICLE_INSURANCE":
        if tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Insurance amount must be greater than zero.")
        ins_exp_id = await get_fallback_account_id(session, "ACC_VEHICLE_INSURANCE_EXP", "EXPENSE", office_id=eff_office_id)
        cr_acc = payable_acc_id if pmode == "PAYABLE" else bank_cash_acc_id
        ledger_lines.append((ins_exp_id, tot_amt, Decimal("0.00"), f"{narration} [Insurance Expense]"))
        ledger_lines.append((cr_acc, Decimal("0.00"), tot_amt, f"{narration} [Payment/Payable]"))
        primary_acc_id = ins_exp_id

    elif etype == "VEHICLE_REPAIR":
        if tot_amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Repair cost must be greater than zero.")
        rep_exp_id = await get_fallback_account_id(session, "ACC_VEHICLE_MAINT_EXP", "EXPENSE", office_id=eff_office_id)
        cr_acc = payable_acc_id if pmode == "PAYABLE" else bank_cash_acc_id
        ledger_lines.append((rep_exp_id, tot_amt, Decimal("0.00"), f"{narration} [Vehicle Repair Expense]"))
        ledger_lines.append((cr_acc, Decimal("0.00"), tot_amt, f"{narration} [Payment/Payable]"))
        primary_acc_id = rep_exp_id

    else:
        raise AppException(status_code=400, error_code="INVALID_ENTRY_TYPE", message=f"Unsupported vehicle accounting type '{etype}'.")

    cnt = (await session.execute(select(func.count(models.Voucher.id)).where(models.Voucher.voucher_type == models.VoucherType.VEHICLE_ACCOUNTING.value))).scalar() or 0
    v_num = f"VEH-ACC-{data.voucher_date.year}-{cnt + 1:04d}"

    voucher = await _sync_voucher_ledger(
        session=session,
        existing_voucher_id=None,
        voucher_number=v_num,
        voucher_type=models.VoucherType.VEHICLE_ACCOUNTING.value,
        voucher_date=data.voucher_date,
        party_name=party_name,
        party_type="COMPANY_VEHICLE",
        reference_number=data.reference_number or veh.vehicle_number,
        total_amount=tot_amt,
        narration=narration,
        issuing_office_id=eff_office_id,
        lr_id=None,
        hire_challan_id=None,
        vendor_id=data.vendor_id,
        driver_id=None,
        account_id=primary_acc_id,
        company_bank_account_id=data.company_bank_account_id,
        ledger_lines=ledger_lines,
        company_vehicle_id=veh.id,
        financial_year=eff_fy,
        cost_center=veh.vehicle_number,
    )
    if voucher:
        voucher.tax_breakup = {
            "entry_type": etype,
            "principal_amount": str(data.principal_amount or "0.00"),
            "interest_amount": str(data.interest_amount or "0.00"),
            "down_payment_amount": str(data.down_payment_amount or "0.00"),
            "loan_amount": str(data.loan_amount or "0.00"),
            "payable_amount": str(data.payable_amount or "0.00"),
        }
    await session.commit()
    return {
        "voucher_id": voucher.id if voucher else None,
        "voucher_number": voucher.voucher_number if voucher else v_num,
        "entry_type": etype,
        "total_amount": tot_amt,
        "financial_year": eff_fy,
        "vehicle_number": veh.vehicle_number,
    }


async def get_company_vehicle_accounting_summary(
    session: AsyncSession,
    vehicle_id: int,
    office_id: Optional[int] = None,
    financial_year: Optional[str] = None,
) -> CompanyVehicleAccountingSummary:
    from app.modules.accounts.master_ledger_service import get_or_create_party_account

    veh = (await session.execute(select(models.CompanyVehicle).options(raiseload("*")).where(models.CompanyVehicle.id == vehicle_id))).scalar_one_or_none()
    if not veh:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Company Vehicle #{vehicle_id} not found.")
    eff_office_id = office_id or veh.issuing_office_id

    code_veh = f"COMP_VEH_{veh.id}"
    code_loan = f"VEH_LOAN_{veh.id}"
    code_dep = f"VEH_DEP_{veh.id}"
    acc_q = select(models.Account).options(raiseload("*")).where(models.Account.code.in_([code_veh, code_loan, code_dep]))
    if eff_office_id is not None:
        acc_q = acc_q.where(models.Account.issuing_office_id == eff_office_id)
    acc_by_code = {a.code: a for a in (await session.execute(acc_q)).scalars().all()}
    veh_acc = acc_by_code.get(code_veh) or await get_or_create_party_account(session, "COMPANY_VEHICLE", veh.id, veh.vehicle_number, f"VEH_{veh.id:04d}", office_id=eff_office_id)
    loan_acc = acc_by_code.get(code_loan) or await get_or_create_party_account(session, "VEHICLE_LOAN", veh.id, veh.vehicle_number, f"VLOAN_{veh.id:04d}", office_id=eff_office_id)
    dep_acc = acc_by_code.get(code_dep) or await get_or_create_party_account(session, "VEHICLE_ACCUM_DEP", veh.id, veh.vehicle_number, f"VDEP_{veh.id:04d}", office_id=eff_office_id)

    v_stmt = (
        select(models.Voucher)
        .options(
            raiseload("*"),
            selectinload(models.Voucher.ledger_entries).options(
                raiseload("*"),
                selectinload(models.LedgerEntry.account).options(raiseload("*")),
            ),
        )
        .where(
            models.Voucher.is_void == False,
            or_(
                models.Voucher.company_vehicle_id == veh.id,
                models.Voucher.cost_center == veh.vehicle_number,
            ),
        )
        .order_by(desc(models.Voucher.voucher_date), desc(models.Voucher.id))
    )
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy:
        fy_s, fy_e = fy_date_bounds(norm_fy)
        v_stmt = v_stmt.where(
            or_(
                models.Voucher.financial_year == norm_fy,
                (models.Voucher.financial_year.is_(None)) & (models.Voucher.voucher_date >= fy_s) & (models.Voucher.voucher_date <= fy_e),
            )
        )
    vouchers = list((await session.execute(v_stmt)).scalars().all())

    gross_cost = Decimal(str(veh_acc.opening_balance or "0.00")) if veh_acc else Decimal("0.00")
    accum_dep = Decimal(str(dep_acc.opening_balance or "0.00")) if dep_acc else Decimal("0.00")
    loan_bal = Decimal(str(loan_acc.opening_balance or "0.00")) if loan_acc else Decimal("0.00")
    payable_bal = Decimal("0.00")
    tot_interest = Decimal("0.00")
    tot_ins = Decimal("0.00")
    tot_rep = Decimal("0.00")
    v_list: List[Dict[str, Any]] = []

    for v in vouchers:
        tb = v.tax_breakup or {}
        etype = tb.get("entry_type") if isinstance(tb, dict) else None
        for le in (v.ledger_entries or []):
            if le.is_reversal:
                continue
            dr = Decimal(str(le.debit_amount or "0.00"))
            cr = Decimal(str(le.credit_amount or "0.00"))
            acode = (le.account.code if le.account else "").upper()
            if veh_acc and le.account_id == veh_acc.id:
                gross_cost += (dr - cr)
            elif (dep_acc and le.account_id == dep_acc.id) or acode == "ACC_ACCUMULATED_DEP":
                accum_dep += (cr - dr)
            elif (loan_acc and le.account_id == loan_acc.id) or acode == "ACC_VEHICLE_LOAN":
                loan_bal += (cr - dr)
            elif acode == "ACC_VEHICLE_PURCHASE_PAYABLE":
                payable_bal += (cr - dr)
            elif acode == "ACC_LOAN_INTEREST_EXP":
                tot_interest += (dr - cr)
            elif acode == "ACC_VEHICLE_INSURANCE_EXP":
                tot_ins += (dr - cr)
            elif acode == "ACC_VEHICLE_MAINT_EXP":
                tot_rep += (dr - cr)

        if v.voucher_type == models.VoucherType.VEHICLE_ACCOUNTING.value or etype:
            v_list.append({
                "id": v.id,
                "voucher_number": v.voucher_number,
                "voucher_date": str(v.voucher_date),
                "financial_year": v.financial_year,
                "entry_type": etype or v.voucher_type,
                "total_amount": float(v.total_amount or 0),
                "narration": v.narration,
            })

    return CompanyVehicleAccountingSummary(
        company_vehicle_id=veh.id,
        vehicle_number=veh.vehicle_number,
        asset_account_id=veh_acc.id if veh_acc else None,
        asset_gross_cost=max(Decimal("0.00"), gross_cost),
        accumulated_depreciation=max(Decimal("0.00"), accum_dep),
        net_book_value=max(Decimal("0.00"), gross_cost - accum_dep),
        loan_outstanding=max(Decimal("0.00"), loan_bal),
        purchase_payable_outstanding=max(Decimal("0.00"), payable_bal),
        total_interest_paid=tot_interest,
        total_insurance_cost=tot_ins,
        total_repair_cost=tot_rep,
        vouchers=v_list,
    )


# ==============================================================================
# 8. Derived Reporting Views (PRD §7.10, Architecture §9)
# ==============================================================================

async def get_truck_pnl(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    vehicle_source: Optional[str] = None,
    driver_id: Optional[int] = None,
    customer_id: Optional[int] = None,
    financial_year: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    office_id: Optional[int] = None,
) -> TruckPnLResponse:
    """
    DERIVED REPORTING VIEW:
    Truck-Wise Profit & Loss calculated dynamically across:
    - Transport Invoices (or LR freight revenue)
    - Actual Trip Expenses (Diesel, Toll/FASTag, Driver Batta, Loading/Unloading, Repairs, Parking/Misc)
    - Workshop Repair & Services (deduplicated against linked vouchers)
    - Ownership Overheads for Own Trucks (Insurance, Depreciation, Loan Interest)
    - Hire Challans (for Market Vehicles ONLY; OTC Market Hire Benchmarks are NEVER treated as expense)
    - Excludes capital/financing principal flows (Vehicle Purchase, Loan Principal, Purchase Payable).
    """
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy and not from_date and not to_date:
        from_date, to_date = fy_date_bounds(norm_fy)

    v_filter = vehicle_number.strip().upper() if vehicle_number else None
    src_filter = vehicle_source.strip().upper() if vehicle_source and vehicle_source.upper() != "ALL" else None

    # 1. Fetch vehicles (Company + Market)
    company_vehicles: List[models.CompanyVehicle] = []
    if src_filter in (None, "COMPANY", "OWN"):
        cv_stmt = select(models.CompanyVehicle).options(raiseload("*")).where(models.CompanyVehicle.is_active == True)
        if office_id is not None:
            cv_stmt = cv_stmt.where(models.CompanyVehicle.issuing_office_id == office_id)
        if v_filter:
            cv_stmt = cv_stmt.where(models.CompanyVehicle.vehicle_number == v_filter)
        company_vehicles = list((await session.execute(cv_stmt)).scalars().all())

    market_vehicles: List[models.MarketVehicle] = []
    if src_filter in (None, "MARKET"):
        mv_stmt = select(models.MarketVehicle).options(raiseload("*")).where(models.MarketVehicle.is_active == True)
        if office_id is not None:
            mv_stmt = mv_stmt.where(models.MarketVehicle.issuing_office_id == office_id)
        if v_filter:
            mv_stmt = mv_stmt.where(models.MarketVehicle.vehicle_number == v_filter)
        market_vehicles = list((await session.execute(mv_stmt)).scalars().all())

    all_v_numbers = [v.vehicle_number for v in company_vehicles] + [v.vehicle_number for v in market_vehicles]
    if v_filter and v_filter not in all_v_numbers and office_id is None:
        all_v_numbers.append(v_filter)

    if not all_v_numbers:
        return TruckPnLResponse(
            summary=TruckPnLSummary(
                total_vehicles=0, total_trips=0, total_revenue=Decimal("0.00"),
                total_operating_costs=Decimal("0.00"), total_net_profit=Decimal("0.00"),
                avg_profit_margin_pct=Decimal("0.00"),
            ),
            vehicles=[],
        )

    # 2. Fetch all LRs for these vehicles
    lr_stmt = (
        select(models.LR)
        .options(
            raiseload("*"),
            selectinload(models.LR.origin_location).options(raiseload("*")),
            selectinload(models.LR.destination_location).options(raiseload("*")),
            selectinload(models.LR.billing_customer).options(raiseload("*")),
            selectinload(models.LR.own_truck_challan).options(raiseload("*")),
        )
        .where(models.LR.vehicle_number.in_(all_v_numbers), models.LR.status != "CANCELLED")
    )
    if office_id is not None:
        lr_stmt = lr_stmt.where(models.LR.issuing_office_id == office_id)
    if driver_id:
        lr_stmt = lr_stmt.where(models.LR.driver_id == driver_id)
    if customer_id:
        lr_stmt = lr_stmt.where(or_(models.LR.billing_customer_id == customer_id, models.LR.consigner_id == customer_id))
    if from_date:
        lr_stmt = lr_stmt.where(models.LR.lr_date >= from_date)
    if to_date:
        lr_stmt = lr_stmt.where(models.LR.lr_date <= to_date)
    lr_stmt = lr_stmt.order_by(models.LR.lr_date.desc())
    lrs = list((await session.execute(lr_stmt)).scalars().all())
    lr_ids = [l.id for l in lrs]

    # 3. Transport Invoices for these LRs
    vouchers_map: Dict[int, List[models.Voucher]] = {}
    if lr_ids:
        v_stmt = (
            select(models.Voucher)
            .options(raiseload("*"))
            .where(
                models.Voucher.lr_id.in_(lr_ids),
                models.Voucher.voucher_type == models.VoucherType.TRANSPORT_INVOICE.value,
                models.Voucher.is_void == False,
            )
        )
        if office_id is not None:
            v_stmt = v_stmt.where(models.Voucher.issuing_office_id == office_id)
        for v in (await session.execute(v_stmt)).scalars().all():
            vouchers_map.setdefault(v.lr_id, []).append(v)

    # 4. Trip Expenses for these vehicles / LRs (excluding void/rejected)
    exp_stmt = (
        select(models.TripExpense)
        .options(raiseload("*"), selectinload(models.TripExpense.lines).options(raiseload("*")))
        .where(
            models.TripExpense.is_void == False,
            models.TripExpense.status != "REJECTED",
            or_(
                models.TripExpense.vehicle_number.in_(all_v_numbers),
                models.TripExpense.lr_id.in_(lr_ids) if lr_ids else False,
            ),
        )
    )
    if office_id is not None:
        exp_stmt = exp_stmt.where(models.TripExpense.issuing_office_id == office_id)
    if from_date:
        exp_stmt = exp_stmt.where(models.TripExpense.expense_date >= from_date)
    if to_date:
        exp_stmt = exp_stmt.where(models.TripExpense.expense_date <= to_date)
    all_expenses = list((await session.execute(exp_stmt)).scalars().all())

    # 5. Workshop Repairs (exclude ones backed by a Voucher to avoid double counting)
    srv_stmt = select(models.RepairServiceRecord).options(raiseload("*")).where(
        models.RepairServiceRecord.vehicle_number.in_(all_v_numbers),
        models.RepairServiceRecord.voucher_id.is_(None),
    )
    if office_id is not None:
        srv_stmt = srv_stmt.where(models.RepairServiceRecord.issuing_office_id == office_id)
    if from_date:
        srv_stmt = srv_stmt.where(models.RepairServiceRecord.service_date >= from_date)
    if to_date:
        srv_stmt = srv_stmt.where(models.RepairServiceRecord.service_date <= to_date)
    all_repairs = list((await session.execute(srv_stmt)).scalars().all())

    # 6. Hire Challans (ONLY for Market Vehicles — never treat Company Vehicle HC/benchmarks as hire cost)
    comp_v_nums = {v.vehicle_number for v in company_vehicles}
    mkt_v_nums = [v for v in all_v_numbers if v not in comp_v_nums]
    all_hire_challans: List[models.HireChallan] = []
    if mkt_v_nums:
        hc_stmt = select(models.HireChallan).options(raiseload("*")).where(
            models.HireChallan.vehicle_number.in_(mkt_v_nums),
            models.HireChallan.status != "CANCELLED",
        )
        if office_id is not None:
            hc_stmt = hc_stmt.where(models.HireChallan.issuing_office_id == office_id)
        if from_date:
            hc_stmt = hc_stmt.where(models.HireChallan.challan_date >= from_date)
        if to_date:
            hc_stmt = hc_stmt.where(models.HireChallan.challan_date <= to_date)
        all_hire_challans = list((await session.execute(hc_stmt)).scalars().all())

    # 7. Vehicle-tagged Ownership Overheads (Insurance, Depreciation, Loan Interest, tagged Repairs)
    cv_id_by_num = {v.vehicle_number: v.id for v in company_vehicles}
    cv_ids = list(cv_id_by_num.values())
    veh_overheads: Dict[int, Dict[str, Decimal]] = {}
    if cv_ids:
        ov_stmt = (
            select(models.Voucher)
            .options(
                raiseload("*"),
                selectinload(models.Voucher.ledger_entries).options(
                    raiseload("*"),
                    selectinload(models.LedgerEntry.account).options(raiseload("*")),
                ),
            )
            .where(
                models.Voucher.is_void == False,
                models.Voucher.company_vehicle_id.in_(cv_ids),
                models.Voucher.voucher_type == models.VoucherType.VEHICLE_ACCOUNTING.value,
            )
        )
        if office_id is not None:
            ov_stmt = ov_stmt.where(models.Voucher.issuing_office_id == office_id)
        if from_date:
            ov_stmt = ov_stmt.where(models.Voucher.voucher_date >= from_date)
        if to_date:
            ov_stmt = ov_stmt.where(models.Voucher.voucher_date <= to_date)
        for v in (await session.execute(ov_stmt)).scalars().all():
            bucket = veh_overheads.setdefault(v.company_vehicle_id, {
                "insurance": Decimal("0.00"),
                "depreciation": Decimal("0.00"),
                "loan_interest": Decimal("0.00"),
                "repairs": Decimal("0.00"),
            })
            for le in (v.ledger_entries or []):
                if le.is_reversal or not le.account:
                    continue
                net_dr = Decimal(str(le.debit_amount or "0.00")) - Decimal(str(le.credit_amount or "0.00"))
                acode = (le.account.code or "").upper()
                if acode == "ACC_VEHICLE_INSURANCE_EXP":
                    bucket["insurance"] += net_dr
                elif acode == "ACC_DEPRECIATION_EXP":
                    bucket["depreciation"] += net_dr
                elif acode == "ACC_LOAN_INTEREST_EXP":
                    bucket["loan_interest"] += net_dr
                elif acode == "ACC_VEHICLE_MAINT_EXP":
                    bucket["repairs"] += net_dr

    # Index expenses by vehicle and by LR
    v_expenses: Dict[str, List[models.TripExpense]] = {}
    lr_expenses: Dict[int, List[models.TripExpense]] = {}
    settled_fastag_lr_ids: set[int] = set()
    settled_fastag_te_ids: set[int] = set()
    for exp in all_expenses:
        v_expenses.setdefault(exp.vehicle_number, []).append(exp)
        if exp.lr_id:
            lr_expenses.setdefault(exp.lr_id, []).append(exp)
        if Decimal(str(getattr(exp, "fastag_amount", 0) or "0.00")) > Decimal("0.00"):
            settled_fastag_te_ids.add(exp.id)
            if exp.lr_id:
                settled_fastag_lr_ids.add(exp.lr_id)

    # Dedicated FASTag Expense vouchers not already included via TripExpense.fastag_amount
    fe_stmt = select(models.FastagExpense).where(
        models.FastagExpense.is_void == False,
        or_(
            models.FastagExpense.vehicle_number.in_(all_v_numbers),
            models.FastagExpense.lr_id.in_(lr_ids) if lr_ids else False,
        ),
    )
    if office_id is not None:
        fe_stmt = fe_stmt.where(models.FastagExpense.issuing_office_id == office_id)
    if from_date:
        fe_stmt = fe_stmt.where(models.FastagExpense.expense_date >= from_date)
    if to_date:
        fe_stmt = fe_stmt.where(models.FastagExpense.expense_date <= to_date)
    all_fastag_exps = (await session.execute(fe_stmt)).scalars().all()
    v_fastag_unlinked: Dict[str, Decimal] = {}
    lr_fastag_extra: Dict[int, Decimal] = {}
    for fe in all_fastag_exps:
        if (fe.trip_expense_id and fe.trip_expense_id in settled_fastag_te_ids) or (fe.lr_id and fe.lr_id in settled_fastag_lr_ids):
            continue
        amt = Decimal(str(fe.amount or "0.00"))
        if fe.lr_id:
            lr_fastag_extra[fe.lr_id] = lr_fastag_extra.get(fe.lr_id, Decimal("0.00")) + amt
        else:
            v_fastag_unlinked[fe.vehicle_number] = v_fastag_unlinked.get(fe.vehicle_number, Decimal("0.00")) + amt

    # Subtract posted FASTag toll refunds / chargeback credits so Truck & Trip P&L matches Toll Expense ledger
    ref_stmt = select(models.FastagImportRow).where(
        models.FastagImportRow.status == "POSTED",
        models.FastagImportRow.row_type == "REFUND",
    )
    if office_id is not None:
        ref_stmt = ref_stmt.where(models.FastagImportRow.issuing_office_id == office_id)
    if from_date:
        ref_stmt = ref_stmt.where(models.FastagImportRow.txn_date >= from_date)
    if to_date:
        ref_stmt = ref_stmt.where(models.FastagImportRow.txn_date <= to_date)
    for r_ref in (await session.execute(ref_stmt)).scalars().all():
        r_amt = Decimal(str(r_ref.amount or "0.00"))
        if r_ref.lr_id and r_ref.lr_id in lr_ids:
            lr_fastag_extra[r_ref.lr_id] = lr_fastag_extra.get(r_ref.lr_id, Decimal("0.00")) - r_amt
        elif r_ref.vehicle_no_raw:
            v_key_ref = next((vn for vn in all_v_numbers if vn.replace(" ", "").upper() == (r_ref.vehicle_no_norm or "")), None)
            if v_key_ref:
                v_fastag_unlinked[v_key_ref] = v_fastag_unlinked.get(v_key_ref, Decimal("0.00")) - r_amt

    # Index repairs by vehicle
    v_repairs: Dict[str, List[models.RepairServiceRecord]] = {}
    for rep in all_repairs:
        v_repairs.setdefault(rep.vehicle_number, []).append(rep)

    # Index hire challans by vehicle & LR
    v_hcs: Dict[str, List[models.HireChallan]] = {}
    lr_hcs: Dict[int, List[models.HireChallan]] = {}
    for hc in all_hire_challans:
        v_hcs.setdefault(hc.vehicle_number, []).append(hc)
        if hc.lr_id:
            lr_hcs.setdefault(hc.lr_id, []).append(hc)

    # Build Vehicle Items
    vehicle_items: List[TruckPnLVehicleItem] = []
    total_fleet_rev = Decimal("0.00")
    total_fleet_cost = Decimal("0.00")
    total_fleet_trips = 0

    all_v_metadata: Dict[str, Tuple[str, str]] = {}
    for cv in company_vehicles:
        all_v_metadata[cv.vehicle_number] = ("COMPANY", cv.vehicle_type)
    for mv in market_vehicles:
        all_v_metadata[mv.vehicle_number] = ("MARKET", mv.vehicle_type)

    total_fleet_ins = Decimal("0.00")
    total_fleet_dep = Decimal("0.00")
    total_fleet_int = Decimal("0.00")
    total_fleet_bm = Decimal("0.00")

    lrs_by_num: Dict[str, List[models.LR]] = defaultdict(list)
    for l in lrs:
        if l.vehicle_number:
            lrs_by_num[l.vehicle_number].append(l)

    for v_num in all_v_numbers:
        v_type, v_model = all_v_metadata.get(v_num, ("UNKNOWN", "Commercial Freight Vehicle"))
        v_lrs = lrs_by_num.get(v_num, [])

        # Trips drilldown
        trip_items: List[TruckPnLTripDrilldownItem] = []
        v_rev = Decimal("0.00")
        v_fuel = Decimal("0.00")
        v_toll = Decimal("0.00")
        v_driver = Decimal("0.00")
        v_load = Decimal("0.00")
        v_maint_direct = Decimal("0.00")
        v_other = Decimal("0.00")
        v_hire = Decimal("0.00")
        v_bm_total = Decimal("0.00")

        for lr in v_lrs:
            # Revenue from Transport Invoice or LR Freight
            lr_vouchers = vouchers_map.get(lr.id, [])
            rev = sum(Decimal(str(v.total_amount or "0.00")) for v in lr_vouchers)
            if rev == Decimal("0.00") and lr.total_freight_amount:
                rev = Decimal(str(lr.total_freight_amount))
            elif rev == Decimal("0.00") and lr.freight_amount:
                rev = Decimal(str(lr.freight_amount))

            # Trip expenses specifically linked to this LR
            lr_exp_list = lr_expenses.get(lr.id, [])
            fuel, toll, driver, load_unload, maint, other = _sum_expense_buckets_6(lr_exp_list)
            toll += lr_fastag_extra.get(lr.id, Decimal("0.00"))

            # Hire challan ONLY for market vehicle; OTC market benchmark for company vehicle
            otc = getattr(lr, "own_truck_challan", None)
            if otc and otc.status == "CANCELLED":
                otc = None
            if v_type == "COMPANY":
                hire = Decimal("0.00")
                bm = Decimal(str(otc.market_hire_benchmark or "0.00")) if otc else Decimal("0.00")
            else:
                hcs = lr_hcs.get(lr.id, [])
                hire = sum(Decimal(str(h.net_payable_amount or h.hire_rate or "0.00")) for h in hcs)
                bm = hire

            trip_exp_tot = fuel + toll + driver + load_unload + maint + other + hire
            trip_margin = rev - trip_exp_tot
            trip_margin_pct = (trip_margin / rev * Decimal("100.00")).quantize(Decimal("0.01")) if rev > 0 else Decimal("0.00")
            bm_profit = rev - bm
            variance_vs_mkt = (trip_margin - bm_profit) if bm > Decimal("0.00") else Decimal("0.00")

            v_rev += rev
            v_fuel += fuel
            v_toll += toll
            v_driver += driver
            v_load += load_unload
            v_maint_direct += maint
            v_other += other
            v_hire += hire
            v_bm_total += bm

            trip_items.append(
                TruckPnLTripDrilldownItem(
                    lr_id=lr.id,
                    lr_number=lr.lr_number,
                    lr_date=lr.lr_date,
                    financial_year=getattr(lr, "financial_year", None) or derive_financial_year(lr.lr_date),
                    vehicle_source=lr.vehicle_source,
                    otc_number=otc.otc_number if otc else None,
                    driver_name=lr.driver_name,
                    customer_name=lr.billing_customer.name if getattr(lr, "billing_customer", None) else None,
                    origin_city=lr.origin_location.city_name if lr.origin_location else "Origin",
                    destination_city=lr.destination_location.city_name if lr.destination_location else "Destination",
                    freight_revenue=rev,
                    diesel_cost=fuel,
                    toll_cost=toll,
                    driver_cost=driver,
                    loading_unloading_cost=load_unload,
                    maintenance_cost=maint,
                    other_cost=other,
                    hire_challan_cost=hire,
                    total_expense=trip_exp_tot,
                    net_margin=trip_margin,
                    margin_pct=trip_margin_pct,
                    market_hire_benchmark=bm,
                    benchmark_profit=bm_profit,
                    variance_vs_market=variance_vs_mkt,
                )
            )

        # Add unlinked vehicle expenses (expenses without LR_ID)
        unlinked_expenses = [e for e in v_expenses.get(v_num, []) if not e.lr_id]
        u_fuel, u_toll, u_driver, u_load, u_maint, u_other = _sum_expense_buckets_6(unlinked_expenses)
        v_fuel += u_fuel
        v_toll += u_toll + v_fastag_unlinked.get(v_num, Decimal("0.00"))
        v_driver += u_driver
        v_load += u_load
        v_maint_direct += u_maint
        v_other += u_other

        # Add workshop repairs + tagged vehicle accounting overheads
        workshop_repairs_total = sum(Decimal(str(r.total_cost or "0.00")) for r in v_repairs.get(v_num, []))
        ov = veh_overheads.get(cv_id_by_num.get(v_num, -1), {})
        v_ins = ov.get("insurance", Decimal("0.00"))
        v_dep = ov.get("depreciation", Decimal("0.00"))
        v_int = ov.get("loan_interest", Decimal("0.00"))
        v_tagged_rep = ov.get("repairs", Decimal("0.00"))
        total_maintenance = v_maint_direct + workshop_repairs_total + v_tagged_rep

        # Add unlinked hire challans ONLY for market vehicles
        if v_type != "COMPANY":
            unlinked_hcs = [h for h in v_hcs.get(v_num, []) if not h.lr_id]
            v_hire += sum(Decimal(str(h.net_payable_amount or h.hire_rate or "0.00")) for h in unlinked_hcs)

        actual_trip_exp = v_fuel + v_toll + v_driver + v_load + v_maint_direct + v_other + v_hire
        ownership_overheads = v_ins + v_dep + v_int
        total_op_cost = v_fuel + v_toll + total_maintenance + v_driver + v_load + v_hire + v_other + ownership_overheads
        net_prof = v_rev - total_op_cost
        margin_pct = (net_prof / v_rev * Decimal("100.00")).quantize(Decimal("0.01")) if v_rev > 0 else Decimal("0.00")
        bm_comp_diff = (v_bm_total - actual_trip_exp) if (v_type == "COMPANY" and v_bm_total > Decimal("0.00")) else Decimal("0.00")

        total_fleet_rev += v_rev
        total_fleet_cost += total_op_cost
        total_fleet_trips += len(v_lrs)
        total_fleet_ins += v_ins
        total_fleet_dep += v_dep
        total_fleet_int += v_int
        total_fleet_bm += v_bm_total

        vehicle_items.append(
            TruckPnLVehicleItem(
                vehicle_number=v_num,
                vehicle_type=v_type,
                model=v_model,
                total_trips=len(v_lrs),
                total_revenue=v_rev,
                fuel_cost=v_fuel,
                toll_cost=v_toll,
                maintenance_cost=total_maintenance,
                driver_cost=v_driver,
                loading_unloading_cost=v_load,
                hire_cost=v_hire,
                other_cost=v_other,
                insurance_cost=v_ins,
                depreciation_cost=v_dep,
                loan_interest_cost=v_int,
                actual_trip_expenses=actual_trip_exp,
                total_ownership_overheads=ownership_overheads,
                total_operating_cost=total_op_cost,
                net_profit=net_prof,
                profit_margin_pct=margin_pct,
                market_hire_benchmark_total=v_bm_total,
                benchmark_comparison_diff=bm_comp_diff,
                trips=trip_items,
            )
        )

    fleet_net_profit = total_fleet_rev - total_fleet_cost
    avg_margin = (
        (fleet_net_profit / total_fleet_rev * Decimal("100.00")).quantize(Decimal("0.01"))
        if total_fleet_rev > 0
        else Decimal("0.00")
    )

    summary = TruckPnLSummary(
        total_vehicles=len(vehicle_items),
        total_trips=total_fleet_trips,
        total_revenue=total_fleet_rev,
        total_operating_costs=total_fleet_cost,
        total_net_profit=fleet_net_profit,
        avg_profit_margin_pct=avg_margin,
        total_insurance_cost=total_fleet_ins,
        total_depreciation_cost=total_fleet_dep,
        total_loan_interest_cost=total_fleet_int,
        total_market_benchmark=total_fleet_bm,
    )

    return TruckPnLResponse(
        summary=summary,
        vehicles=vehicle_items,
    )


def _sum_expense_buckets_6(exp_list: List[models.TripExpense]) -> Tuple[Decimal, Decimal, Decimal, Decimal, Decimal, Decimal]:
    """Break down trip expenses into (fuel, toll, driver, loading_unloading, maint, other)."""
    fuel = Decimal("0.00")
    toll = Decimal("0.00")
    driver = Decimal("0.00")
    load_unload = Decimal("0.00")
    maint = Decimal("0.00")
    other = Decimal("0.00")

    def _add(cat: str, amt: Decimal) -> None:
        nonlocal fuel, toll, driver, load_unload, maint, other
        c = (cat or "MISC").upper()
        if c in ("DIESEL", "FUEL"):
            fuel += amt
        elif c in ("TOLL", "FASTAG"):
            toll += amt
        elif c in ("DRIVER_ALLOWANCE", "DRIVER_BATTA"):
            driver += amt
        elif c == "LOADING_UNLOADING":
            load_unload += amt
        elif c in ("MAINTENANCE", "REPAIR", "REPAIRS"):
            maint += amt
        else:
            other += amt

    for e in exp_list:
        lines = getattr(e, "lines", None) or []
        if lines:
            for ln in lines:
                _add(ln.expense_category, Decimal(str(ln.expense_amount or ln.amount_release or "0.00")))
            if Decimal(str(getattr(e, "fastag_amount", 0) or "0.00")) > Decimal("0.00"):
                toll += Decimal(str(e.fastag_amount))
        else:
            _add(e.expense_category, Decimal(str(e.amount or "0.00")))
    return fuel, toll, driver, load_unload, maint, other


def _sum_expense_buckets(exp_list: List[models.TripExpense]) -> Tuple[Decimal, Decimal, Decimal, Decimal, Decimal]:
    fuel, toll, driver, load_unload, maint, other = _sum_expense_buckets_6(exp_list)
    return fuel, toll, driver, maint, other + load_unload


async def get_trip_expense_register(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    paid_by: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    office_id: Optional[int] = None,
) -> TripExpenseRegisterResponse:
    """
    DERIVED REPORTING VIEW:
    Comprehensive Trip Expense Register with category subtotals and individual audit records.
    """
    expenses = await list_trip_expenses(
        session=session,
        vehicle_number=vehicle_number,
        category=category,
        status=status,
        paid_by=paid_by,
        from_date=from_date,
        to_date=to_date,
        office_id=office_id,
    )

    cat_totals: Dict[str, Decimal] = {}
    cat_counts: Dict[str, int] = {}
    total_amt = Decimal("0.00")
    fuel_tot = Decimal("0.00")
    toll_tot = Decimal("0.00")
    maint_tot = Decimal("0.00")
    driver_tot = Decimal("0.00")
    other_tot = Decimal("0.00")
    total_adv_adj = Decimal("0.00")
    total_drv_exp = Decimal("0.00")
    total_ft = Decimal("0.00")
    total_km_sum = 0

    items: List[TripExpenseRegisterItem] = []
    for e in expenses:
        amt = Decimal(str(e.amount or "0.00"))
        total_amt += amt
        total_adv_adj += Decimal(str(e.advance_total or "0.00"))
        total_drv_exp += Decimal(str(e.driver_expense_total or "0.00"))
        total_ft += Decimal(str(e.fastag_amount or "0.00"))
        total_km_sum += int(e.total_km or 0)

        if e.lines:
            for ln in e.lines:
                lcat = (ln.expense_category or "MISC").upper()
                lamt = Decimal(str(ln.expense_amount or ln.amount_release or "0.00"))
                cat_totals[lcat] = cat_totals.get(lcat, Decimal("0.00")) + lamt
                cat_counts[lcat] = cat_counts.get(lcat, 0) + 1
                if lcat == "DIESEL":
                    fuel_tot += lamt
                elif lcat in ("TOLL", "FASTAG"):
                    toll_tot += lamt
                elif lcat == "MAINTENANCE":
                    maint_tot += lamt
                elif lcat == "DRIVER_ALLOWANCE":
                    driver_tot += lamt
                else:
                    other_tot += lamt
            ft_amt = Decimal(str(e.fastag_amount or "0.00"))
            if ft_amt > Decimal("0.00"):
                cat_totals["TOLL"] = cat_totals.get("TOLL", Decimal("0.00")) + ft_amt
                cat_counts["TOLL"] = cat_counts.get("TOLL", 0) + 1
                toll_tot += ft_amt
        else:
            cat = (e.expense_category or "MISC").upper()
            cat_totals[cat] = cat_totals.get(cat, Decimal("0.00")) + amt
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
            if cat == "DIESEL":
                fuel_tot += amt
            elif cat in ("TOLL", "FASTAG"):
                toll_tot += amt
            elif cat == "MAINTENANCE":
                maint_tot += amt
            elif cat == "DRIVER_ALLOWANCE":
                driver_tot += amt
            else:
                other_tot += amt

        items.append(
            TripExpenseRegisterItem(
                id=e.id,
                expense_number=e.expense_number,
                expense_date=e.expense_date,
                vehicle_number=e.vehicle_number,
                vehicle_type="COMPANY",
                trip_no=e.lr_number,
                hc_number=e.hc_number,
                vendor_name=e.vendor_name,
                driver_name=e.driver_name,
                expense_category=e.expense_category,
                amount=amt,
                advance_total=Decimal(str(e.advance_total or "0.00")),
                driver_expense_total=Decimal(str(e.driver_expense_total or "0.00")),
                fastag_amount=Decimal(str(e.fastag_amount or "0.00")),
                net_settlement_amount=Decimal(str(e.net_settlement_amount or "0.00")),
                total_km=e.total_km,
                payment_mode=e.payment_mode,
                receipt_number=e.receipt_number,
                odometer_km=e.odometer_km,
                fuel_liters=e.fuel_liters,
                plaza_name=e.plaza_name,
                status=e.status,
                remarks=e.remarks,
            )
        )

    subtotals = [
        TripExpenseCategorySubtotal(category=c, total_amount=amt, voucher_count=cat_counts[c])
        for c, amt in sorted(cat_totals.items())
    ]

    return TripExpenseRegisterResponse(
        total_records=len(items),
        total_amount=total_amt,
        fuel_total=fuel_tot,
        toll_total=toll_tot,
        maintenance_total=maint_tot,
        driver_allowance_total=driver_tot,
        other_total=other_tot,
        total_advance_adjusted=total_adv_adj,
        total_driver_expense=total_drv_exp,
        total_fastag_amount=total_ft,
        total_km_sum=total_km_sum,
        category_subtotals=subtotals,
        items=items,
    )


async def get_driver_ledger_report(
    session: AsyncSession,
    driver_id: Optional[int] = None,
    vehicle_number: Optional[str] = None,
    lr_id: Optional[int] = None,
    own_truck_challan_id: Optional[int] = None,
    financial_year: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    office_id: Optional[int] = None,
) -> DriverLedgerReportResponse:
    """
    Driver-Wise Ledger and Settlement Report:
    Opening Balance, Advances Paid (ATD), Expenses Adjusted, Additional Payments, Refunds, Settlements, Closing Balance.
    """
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy and not from_date and not to_date:
        from_date, to_date = fy_date_bounds(norm_fy)

    d_stmt = select(models.Driver).options(raiseload("*")).where(models.Driver.is_active == True).order_by(models.Driver.name.asc())
    if office_id is not None:
        d_stmt = d_stmt.where(models.Driver.issuing_office_id == office_id)
    if driver_id:
        d_stmt = d_stmt.where(models.Driver.id == driver_id)
    drivers = list((await session.execute(d_stmt)).scalars().all())
    if not drivers:
        return DriverLedgerReportResponse(from_date=from_date, to_date=to_date, financial_year=norm_fy)

    d_ids = [d.id for d in drivers]
    acc_stmt = select(models.Account).options(raiseload("*")).where(models.Account.driver_id.in_(d_ids))
    if office_id is not None:
        acc_stmt = acc_stmt.where(models.Account.issuing_office_id == office_id)
    acc_map = {a.driver_id: a for a in (await session.execute(acc_stmt)).scalars().all()}

    v_filter = vehicle_number.strip().upper() if vehicle_number else None

    # Shared scope filters
    adv_base = [models.TripAdvance.is_void == False, models.TripAdvance.driver_id.in_(d_ids)]
    exp_base = [
        models.TripExpense.is_void == False,
        models.TripExpense.status != "REJECTED",
        or_(models.TripExpense.paid_by.is_(None), models.TripExpense.paid_by != "COMPANY"),
        func.upper(func.coalesce(models.TripExpense.payment_mode, "")) != "FASTAG",
        models.TripExpense.driver_id.in_(d_ids),
    ]
    ds_base = [models.DriverSettlement.is_void == False, models.DriverSettlement.driver_id.in_(d_ids)]

    if office_id is not None:
        adv_base.append(models.TripAdvance.issuing_office_id == office_id)
        exp_base.append(models.TripExpense.issuing_office_id == office_id)
        ds_base.append(models.DriverSettlement.issuing_office_id == office_id)
    if v_filter:
        adv_base.append(models.TripAdvance.vehicle_number == v_filter)
        exp_base.append(models.TripExpense.vehicle_number == v_filter)
        ds_base.append(models.DriverSettlement.vehicle_number == v_filter)
    if lr_id:
        adv_base.append(models.TripAdvance.lr_id == lr_id)
        exp_base.append(models.TripExpense.lr_id == lr_id)
        ds_base.append(models.DriverSettlement.lr_id == lr_id)
    if own_truck_challan_id:
        adv_base.append(models.TripAdvance.own_truck_challan_id == own_truck_challan_id)
        exp_base.append(models.TripExpense.own_truck_challan_id == own_truck_challan_id)
        ds_base.append(models.DriverSettlement.own_truck_challan_id == own_truck_challan_id)

    # SQL GROUP BY aggregates per driver_id (eliminates O(D * N) full-table ORM hydration)
    def _in_period_cond(dt_col):
        c = []
        if from_date:
            c.append(dt_col >= from_date)
        if to_date:
            c.append(dt_col <= to_date)
        if len(c) == 2:
            return c[0] & c[1]
        return c[0] if c else True

    adv_agg_q = select(
        models.TripAdvance.driver_id,
        func.coalesce(func.sum(case((models.TripAdvance.advance_date < from_date, models.TripAdvance.advance_amount), else_=Decimal("0.00")) if from_date else Decimal("0.00")), Decimal("0.00")),
        func.coalesce(func.sum(case((_in_period_cond(models.TripAdvance.advance_date), models.TripAdvance.advance_amount), else_=Decimal("0.00"))), Decimal("0.00")),
    ).where(*adv_base).group_by(models.TripAdvance.driver_id)

    exp_eff_expr = case(
        (models.TripExpense.is_settlement == True, models.TripExpense.driver_expense_total),
        else_=models.TripExpense.amount,
    )
    exp_agg_q = select(
        models.TripExpense.driver_id,
        func.coalesce(func.sum(case((models.TripExpense.expense_date < from_date, exp_eff_expr), else_=Decimal("0.00")) if from_date else Decimal("0.00")), Decimal("0.00")),
        func.coalesce(func.sum(case((_in_period_cond(models.TripExpense.expense_date), exp_eff_expr), else_=Decimal("0.00"))), Decimal("0.00")),
    ).where(*exp_base).group_by(models.TripExpense.driver_id)

    ds_in_p = _in_period_cond(models.DriverSettlement.settlement_date)
    ds_agg_q = select(
        models.DriverSettlement.driver_id,
        func.coalesce(func.sum(case((models.DriverSettlement.settlement_date < from_date, models.DriverSettlement.additional_payment_amount - models.DriverSettlement.refund_received_amount), else_=Decimal("0.00")) if from_date else Decimal("0.00")), Decimal("0.00")),
        func.coalesce(func.sum(case((ds_in_p, models.DriverSettlement.additional_payment_amount), else_=Decimal("0.00"))), Decimal("0.00")),
        func.coalesce(func.sum(case((ds_in_p, models.DriverSettlement.refund_received_amount), else_=Decimal("0.00"))), Decimal("0.00")),
        func.coalesce(func.sum(case((ds_in_p, 1), else_=0)), 0),
    ).where(*ds_base).group_by(models.DriverSettlement.driver_id)

    adv_agg = {row[0]: (Decimal(str(row[1] or "0.00")), Decimal(str(row[2] or "0.00"))) for row in (await session.execute(adv_agg_q)).all()}
    exp_agg = {row[0]: (Decimal(str(row[1] or "0.00")), Decimal(str(row[2] or "0.00"))) for row in (await session.execute(exp_agg_q)).all()}
    ds_agg = {row[0]: (Decimal(str(row[1] or "0.00")), Decimal(str(row[2] or "0.00")), Decimal(str(row[3] or "0.00")), int(row[4] or 0)) for row in (await session.execute(ds_agg_q)).all()}

    items: List[DriverLedgerReportItem] = []
    tot_adv_all = Decimal("0.00")
    tot_exp_all = Decimal("0.00")
    tot_add_all = Decimal("0.00")
    tot_ref_all = Decimal("0.00")
    tot_out_all = Decimal("0.00")

    for d in drivers:
        acc = acc_map.get(d.id)
        base_open = Decimal(str(acc.opening_balance if acc else "0.00"))
        signed_open = base_open if (not acc or acc.opening_balance_type == "DR") else -base_open

        adv_prior, adv_paid = adv_agg.get(d.id, (Decimal("0.00"), Decimal("0.00")))
        exp_prior, exp_adj = exp_agg.get(d.id, (Decimal("0.00"), Decimal("0.00")))
        ds_prior, add_pay, ref_rcv, set_cnt = ds_agg.get(d.id, (Decimal("0.00"), Decimal("0.00"), Decimal("0.00"), 0))
        prior_net = adv_prior - exp_prior + ds_prior

        eff_open = signed_open + prior_net
        open_abs = abs(eff_open)
        open_type = "DR" if eff_open >= Decimal("0.00") else "CR"

        closing_signed = eff_open + adv_paid + add_pay - exp_adj - ref_rcv
        if abs(closing_signed) < Decimal("0.01"):
            close_abs = Decimal("0.00")
            close_type = "NIL"
            st = "SETTLED"
        elif closing_signed > Decimal("0.00"):
            close_abs = closing_signed
            close_type = "DR"
            st = "RECOVERABLE_FROM_DRIVER"
        else:
            close_abs = abs(closing_signed)
            close_type = "CR"
            st = "PAYABLE_TO_DRIVER"

        tot_adv_all += adv_paid
        tot_exp_all += exp_adj
        tot_add_all += add_pay
        tot_ref_all += ref_rcv
        tot_out_all += closing_signed

        items.append(
            DriverLedgerReportItem(
                driver_id=d.id,
                driver_name=d.name,
                phone=d.phone,
                license_number=d.license_number,
                opening_balance=open_abs,
                opening_balance_type=open_type,
                advances_paid=adv_paid,
                expenses_adjusted=exp_adj,
                additional_payments=add_pay,
                refunds_received=ref_rcv,
                settlement_count=set_cnt,
                closing_balance=close_abs,
                closing_balance_type=close_type,
                status=st,
            )
        )

    return DriverLedgerReportResponse(
        from_date=from_date,
        to_date=to_date,
        financial_year=norm_fy,
        total_drivers=len(items),
        total_advances_paid=tot_adv_all,
        total_expenses_adjusted=tot_exp_all,
        total_additional_payments=tot_add_all,
        total_refunds_received=tot_ref_all,
        total_net_outstanding=tot_out_all,
        items=items,
    )


async def get_trip_profitability_report(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    vehicle_source: Optional[str] = None,
    driver_id: Optional[int] = None,
    lr_number: Optional[str] = None,
    challan_number: Optional[str] = None,
    vendor_id: Optional[int] = None,
    customer_id: Optional[int] = None,
    financial_year: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    office_id: Optional[int] = None,
) -> TripProfitabilityResponse:
    """
    Trip / LR-Wise Profitability & Market Rate Profit Comparison Report:
    Shows customer freight revenue, actual trip cost, actual trip profit,
    saved market hire rate benchmark, benchmark profit, and Own-vs-Market difference.
    """
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy and not from_date and not to_date:
        from_date, to_date = fy_date_bounds(norm_fy)

    stmt = (
        select(models.LR)
        .options(
            raiseload("*"),
            selectinload(models.LR.origin_location).options(raiseload("*")),
            selectinload(models.LR.destination_location).options(raiseload("*")),
            selectinload(models.LR.billing_customer).options(raiseload("*")),
            selectinload(models.LR.consigner).options(raiseload("*")),
            selectinload(models.LR.hire_challan).options(
                raiseload("*"),
                selectinload(models.HireChallan.vendor).options(raiseload("*")),
                selectinload(models.HireChallan.owner).options(raiseload("*")),
            ),
            selectinload(models.LR.own_truck_challan).options(raiseload("*")),
        )
        .where(models.LR.status != "CANCELLED")
        .order_by(desc(models.LR.lr_date), desc(models.LR.id))
    )
    if challan_number:
        ch_pat = f"%{challan_number.strip()}%"
        stmt = (
            stmt.outerjoin(models.OwnTruckChallan, models.OwnTruckChallan.lr_id == models.LR.id)
            .outerjoin(models.HireChallan, models.HireChallan.lr_id == models.LR.id)
            .where(or_(models.OwnTruckChallan.otc_number.ilike(ch_pat), models.HireChallan.challan_number.ilike(ch_pat)))
        )
    if vendor_id:
        if not challan_number:
            stmt = stmt.outerjoin(models.HireChallan, models.HireChallan.lr_id == models.LR.id)
        stmt = stmt.where(models.HireChallan.vendor_id == vendor_id)
    if office_id is not None:
        stmt = stmt.where(models.LR.issuing_office_id == office_id)
    if vehicle_number:
        stmt = stmt.where(func.upper(models.LR.vehicle_number) == vehicle_number.strip().upper())
    if vehicle_source and vehicle_source.upper() != "ALL":
        stmt = stmt.where(func.upper(models.LR.vehicle_source) == vehicle_source.strip().upper())
    if driver_id:
        stmt = stmt.where(models.LR.driver_id == driver_id)
    if lr_number:
        stmt = stmt.where(models.LR.lr_number.ilike(f"%{lr_number.strip()}%"))
    if customer_id:
        stmt = stmt.where(or_(models.LR.billing_customer_id == customer_id, models.LR.consigner_id == customer_id))
    if from_date:
        stmt = stmt.where(models.LR.lr_date >= from_date)
    if to_date:
        stmt = stmt.where(models.LR.lr_date <= to_date)

    lrs = list((await session.execute(stmt)).scalars().unique().all())
    lr_ids = [l.id for l in lrs]

    vouchers_map: Dict[int, List[models.Voucher]] = {}
    exp_map: Dict[int, List[models.TripExpense]] = {}
    fe_map: Dict[int, Decimal] = {}
    if lr_ids:
        for v in (await session.execute(
            select(models.Voucher).options(raiseload("*")).where(
                models.Voucher.lr_id.in_(lr_ids),
                models.Voucher.voucher_type == models.VoucherType.TRANSPORT_INVOICE.value,
                models.Voucher.is_void == False,
            )
        )).scalars().all():
            vouchers_map.setdefault(v.lr_id, []).append(v)

        for e in (await session.execute(
            select(models.TripExpense)
            .options(raiseload("*"), selectinload(models.TripExpense.lines).options(raiseload("*")))
            .where(
                models.TripExpense.lr_id.in_(lr_ids),
                models.TripExpense.is_void == False,
                models.TripExpense.status != "REJECTED",
            )
        )).scalars().all():
            exp_map.setdefault(e.lr_id, []).append(e)

        for fe in (await session.execute(
            select(models.FastagExpense).options(raiseload("*")).where(
                models.FastagExpense.lr_id.in_(lr_ids),
                models.FastagExpense.is_void == False,
            )
        )).scalars().all():
            # Avoid double counting if trip_expense already holds fastag_amount for this HC/LR
            linked_exps = exp_map.get(fe.lr_id, [])
            if any(Decimal(str(getattr(x, "fastag_amount", 0) or "0.00")) > Decimal("0.00") for x in linked_exps):
                continue
            fe_map[fe.lr_id] = fe_map.get(fe.lr_id, Decimal("0.00")) + Decimal(str(fe.amount or "0.00"))

        for r_ref in (await session.execute(
            select(models.FastagImportRow).options(raiseload("*")).where(
                models.FastagImportRow.lr_id.in_(lr_ids),
                models.FastagImportRow.status == "POSTED",
                models.FastagImportRow.row_type == "REFUND",
            )
        )).scalars().all():
            fe_map[r_ref.lr_id] = fe_map.get(r_ref.lr_id, Decimal("0.00")) - Decimal(str(r_ref.amount or "0.00"))

    items: List[TripProfitabilityItem] = []
    tot_rev = Decimal("0.00")
    tot_cost = Decimal("0.00")
    tot_prof = Decimal("0.00")
    tot_bm = Decimal("0.00")
    tot_bm_prof = Decimal("0.00")
    tot_diff = Decimal("0.00")

    for lr in lrs:
        otc = getattr(lr, "own_truck_challan", None)
        if otc and otc.status == "CANCELLED":
            otc = None
        hc = getattr(lr, "hire_challan", None)
        if hc and hc.status == "CANCELLED":
            hc = None

        ch_num = otc.otc_number if (lr.vehicle_source == "COMPANY" and otc) else (hc.challan_number if hc else None)
        v_id_hc = hc.vendor_id if hc else None
        v_name = hc.vendor.name if (hc and hc.vendor) else (hc.owner.name if (hc and hc.owner) else None)

        if challan_number and (not ch_num or challan_number.strip().lower() not in ch_num.lower()):
            continue
        if vendor_id and v_id_hc != vendor_id:
            continue

        ti_list = vouchers_map.get(lr.id, [])
        rev = sum((Decimal(str(v.total_amount or "0.00")) for v in ti_list), Decimal("0.00"))
        if rev == Decimal("0.00"):
            rev = Decimal(str(lr.total_freight_amount or lr.freight_amount or "0.00"))

        fuel, toll, drv_bata, load_unload, maint, other = _sum_expense_buckets_6(exp_map.get(lr.id, []))
        toll += fe_map.get(lr.id, Decimal("0.00"))

        if (lr.vehicle_source or "").upper() == "COMPANY":
            mkt_hire = Decimal("0.00")
            saved_bm = Decimal(str(otc.market_hire_benchmark or "0.00")) if otc else Decimal("0.00")
        else:
            mkt_hire = Decimal(str(hc.net_payable_amount or hc.hire_rate or "0.00")) if hc else Decimal("0.00")
            saved_bm = mkt_hire

        actual_cost = fuel + toll + drv_bata + load_unload + maint + other + mkt_hire
        actual_profit = rev - actual_cost
        bm_profit = (rev - saved_bm) if saved_bm > Decimal("0.00") else Decimal("0.00")
        diff = (actual_profit - bm_profit) if saved_bm > Decimal("0.00") else Decimal("0.00")

        tot_rev += rev
        tot_cost += actual_cost
        tot_prof += actual_profit
        tot_bm += saved_bm
        tot_bm_prof += bm_profit
        tot_diff += diff

        items.append(
            TripProfitabilityItem(
                lr_id=lr.id,
                lr_number=lr.lr_number,
                lr_date=lr.lr_date,
                financial_year=getattr(lr, "financial_year", None) or derive_financial_year(lr.lr_date),
                vehicle_source=lr.vehicle_source,
                vehicle_number=lr.vehicle_number,
                challan_number=ch_num,
                driver_name=(otc.driver_name if otc else None) or lr.driver_name,
                vendor_name=v_name,
                customer_name=lr.billing_customer.name if getattr(lr, "billing_customer", None) else (lr.consigner.name if getattr(lr, "consigner", None) else None),
                origin_city=lr.origin_location.city_name if lr.origin_location else None,
                destination_city=lr.destination_location.city_name if lr.destination_location else None,
                customer_freight_revenue=rev,
                diesel_cost=fuel,
                toll_cost=toll,
                driver_bata_cost=drv_bata,
                loading_unloading_cost=load_unload,
                repairs_cost=maint,
                parking_other_cost=other,
                market_hire_cost=mkt_hire,
                actual_trip_cost=actual_cost,
                actual_trip_profit=actual_profit,
                saved_market_hire_rate=saved_bm,
                benchmark_profit=bm_profit,
                own_vs_market_difference=diff,
                is_billed=bool(lr.is_billed or ti_list),
                is_closed=bool(getattr(lr, "is_closed", False)),
                trip_status=otc.status if otc else (hc.status if hc else lr.status),
            )
        )

    return TripProfitabilityResponse(
        from_date=from_date,
        to_date=to_date,
        financial_year=norm_fy,
        total_trips=len(items),
        total_revenue=tot_rev,
        total_actual_cost=tot_cost,
        total_actual_profit=tot_prof,
        total_saved_market_benchmark=tot_bm,
        total_benchmark_profit=tot_bm_prof,
        total_own_vs_market_difference=tot_diff,
        items=items,
    )
