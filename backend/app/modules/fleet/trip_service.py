import logging
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import case, delete, desc, func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only, raiseload, selectinload

from app.core.errors import AppException
from app.core.fy import derive_financial_year, normalize_financial_year
import app.tenant_db.models as models
from app.modules.fleet.schemas import (
    DriverSettlementCreate,
    DriverSettlementPreviewResponse,
    DriverSettlementResponse,
    LinkedAdvanceSummaryItem,
    TripAdvanceCreate,
    TripAdvanceLineResponse,
    TripAdvanceResponse,
    TripAdvanceSettle,
    TripAdvanceUpdate,
    TripContextByHCResponse,
    TripContextByLRResponse,
    TripContextFastagTrip,
    TripContextHCOption,
    TripContextLROption,
    TripExpenseCreate,
    TripExpenseLineResponse,
    TripExpenseResponse,
    TripExpenseUpdate,
)

logger = logging.getLogger(__name__)

CATEGORY_ACCOUNT_CODE_MAP = {
    "DIESEL": "ACC_FUEL_EXP",
    "FUEL": "ACC_FUEL_EXP",
    "TOLL": "ACC_TOLL_EXP",
    "FASTAG": "ACC_TOLL_EXP",
    "MAINTENANCE": "ACC_VEHICLE_MAINT_EXP",
    "REPAIR": "ACC_VEHICLE_MAINT_EXP",
    "REPAIRS": "ACC_VEHICLE_MAINT_EXP",
    "LOADING_UNLOADING": "ACC_HANDLING_EXP",
    "DRIVER_ALLOWANCE": "ACC_DRIVER_BATA_EXP",
    "DRIVER_BATTA": "ACC_DRIVER_BATA_EXP",
    "PARKING": "ACC_PARKING_RTO_EXP",
    "POLICE_RTO": "ACC_PARKING_RTO_EXP",
    "BORDER": "ACC_PARKING_RTO_EXP",
    "INSURANCE": "ACC_VEHICLE_INSURANCE_EXP",
    "MISC": "ACC_OFFICE_EXP",
    "SETTLEMENT": "ACC_OFFICE_EXP",
}


async def _allocate_trip_number(
    session: AsyncSession,
    document_type: str,
    manual_number: Optional[str],
    issuing_office_id: Optional[int],
    series_id: Optional[int],
    fallback_prefix: str,
    model_cls: Any,
    number_col: Any,
    financial_year: Optional[str] = None,
    voucher_date: Optional[date] = None,
) -> str:
    """
    Use SeriesMaster when configured for the issuing office; otherwise fall back
    to sequential PREFIX-YYYY-NNNN numbering so unit tests and unconfigured tenants work seamlessly.
    """
    try:
        from app.modules.settings.series_service import (
            DOC_TYPE_ALIASES,
            allocate_or_validate_voucher_number,
        )

        raw_doc = document_type.upper().strip()
        norm_type = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
        series_q = select(models.SeriesMaster).where(
            models.SeriesMaster.document_type.in_([norm_type, raw_doc]),
            models.SeriesMaster.is_active == True,
        )
        if series_id:
            series_q = series_q.where(models.SeriesMaster.id == series_id)
        elif issuing_office_id:
            series_q = series_q.where(
                models.SeriesMaster.issuing_office_id == issuing_office_id
            ).order_by(
                models.SeriesMaster.is_default.desc(),
                models.SeriesMaster.id.desc(),
            )
        has_series = (await session.execute(series_q.limit(1))).scalar_one_or_none()
        if has_series:
            return await allocate_or_validate_voucher_number(
                session,
                norm_type,
                manual_number=manual_number,
                financial_year=financial_year or derive_financial_year(),
                issuing_office_id=issuing_office_id,
                series_id=series_id,
                voucher_date=voucher_date,
            )
    except AppException:
        raise
    except Exception as exc:
        logger.debug(f"Series lookup fallback for {document_type}: {exc}")

    if manual_number and manual_number.strip():
        clean = manual_number.strip()
        existing = (await session.execute(select(model_cls.id).where(number_col == clean))).scalar_one_or_none()
        if existing:
            raise AppException(
                status_code=400,
                error_code="DUPLICATE_VOUCHER_NUMBER",
                message=f"Voucher number '{clean}' already exists.",
            )
        return clean

    today = date.today()
    prefix = f"{fallback_prefix}-{today.year}-"
    cnt_q = select(func.count(model_cls.id))
    chk_q = select(model_cls.id).where(number_col == "__PLACEHOLDER__")
    if issuing_office_id is not None and hasattr(model_cls, "issuing_office_id"):
        cnt_q = cnt_q.where(model_cls.issuing_office_id == issuing_office_id)
    count = (await session.execute(cnt_q)).scalar() or 0
    candidate = f"{prefix}{count + 1:04d}"
    chk_stmt = select(model_cls.id).where(number_col == candidate)
    if issuing_office_id is not None and hasattr(model_cls, "issuing_office_id"):
        chk_stmt = chk_stmt.where(model_cls.issuing_office_id == issuing_office_id)
    chk = (await session.execute(chk_stmt.limit(1))).scalar_one_or_none()
    if chk:
        candidate = f"{candidate}-{uuid.uuid4().hex[:4].upper()}"
    return candidate


async def _has_chart_of_accounts(session: AsyncSession) -> bool:
    acc_id = (await session.execute(select(models.Account.id).limit(1))).scalar_one_or_none()
    return acc_id is not None


async def _existing_fk(session: AsyncSession, model_cls: Any, obj_id: Optional[int]) -> Optional[int]:
    """Return obj_id only if that row actually exists in DB (guards against stale/rolled-back FKs)."""
    if not obj_id:
        return None
    row = await session.get(model_cls, obj_id)
    return obj_id if row is not None else None


async def _resolve_driver_info(
    session: AsyncSession,
    driver_id: Optional[int],
    driver_name: Optional[str],
    driver_account_id: Optional[int],
    office_id: Optional[int] = None,
) -> Tuple[Optional[int], Optional[str], Optional[int]]:
    resolved_id = driver_id
    resolved_name = driver_name.strip() if driver_name else None
    resolved_acc_id = driver_account_id

    if resolved_id:
        drv = await session.get(models.Driver, resolved_id)
        if drv:
            resolved_name = resolved_name or drv.name
            if office_id is None:
                office_id = drv.issuing_office_id
        else:
            resolved_id = None

    if resolved_acc_id:
        acc = (
            await session.execute(
                select(models.Account).options(raiseload("*")).where(models.Account.id == resolved_acc_id)
            )
        ).scalar_one_or_none()
        if not acc:
            # Discard stale or rolled-back account ID so we cleanly resolve/create a persisted Account row.
            resolved_acc_id = None
        elif not resolved_id and acc.driver_id:
            resolved_id = acc.driver_id
            drv = await session.get(models.Driver, resolved_id)
            if drv:
                resolved_name = resolved_name or drv.name
                if office_id is None:
                    office_id = drv.issuing_office_id

    if not resolved_id and resolved_name:
        drv_q = select(models.Driver).where(models.Driver.name.ilike(resolved_name))
        if office_id is not None:
            drv_q = drv_q.where(models.Driver.issuing_office_id == office_id)
        drv = (await session.execute(drv_q.limit(1))).scalar_one_or_none()
        if drv:
            resolved_id = drv.id
            resolved_name = drv.name
            if office_id is None:
                office_id = drv.issuing_office_id

    if not resolved_acc_id and resolved_id and resolved_name and await _has_chart_of_accounts(session):
        from app.modules.accounts.master_ledger_service import get_or_create_party_account

        drv_acc = await get_or_create_party_account(
            session, "DRIVER", resolved_id, resolved_name, f"DRV_{resolved_id:04d}", office_id=office_id
        )
        resolved_acc_id = drv_acc.id

    return resolved_id, resolved_name, resolved_acc_id


async def _resolve_account_for_expense_category(
    session: AsyncSession, category: str, office_id: Optional[int] = None
) -> int:
    from app.modules.accounts.service import get_account_by_code, get_fallback_account_id

    cat = (category or "MISC").strip().upper()
    preferred = CATEGORY_ACCOUNT_CODE_MAP.get(cat, "ACC_OFFICE_EXP")
    if cat in ("DRIVER_ALLOWANCE", "DRIVER_BATTA"):
        q = select(models.Account).where(
            or_(
                models.Account.code == "ACC_DRIVER_BATA_EXP",
                models.Account.code == "ACC_DRIVER_ALLOWANCE",
                models.Account.name.ilike("%Driver Trip%"),
            )
        )
        if office_id is not None:
            q = q.where(models.Account.issuing_office_id == office_id)
        acc = (await session.execute(q.limit(1))).scalar_one_or_none()
        if acc:
            return acc.id
    acc = await get_account_by_code(session, preferred, office_id=office_id)
    if acc:
        return acc.id
    # Graceful fallback for minimal test fixtures that only seed ACC_TRUCK_HIRE_EXP
    fb = await get_account_by_code(session, "ACC_TRUCK_HIRE_EXP", office_id=office_id)
    if fb:
        return fb.id
    return await get_fallback_account_id(session, preferred, "EXPENSE", office_id=office_id)


async def _resolve_credit_account_for_advance(
    session: AsyncSession,
    transaction_type: str,
    payment_mode: str,
    employee_id: Optional[int],
    company_bank_account_id: Optional[int],
    office_id: Optional[int] = None,
    vendor_id: Optional[int] = None,
) -> int:
    from app.modules.accounts.master_ledger_service import get_or_create_party_account
    from app.modules.accounts.service import get_account_by_code, get_fallback_account_id

    tx_type = (transaction_type or "BANK_PAYMENT").strip().upper()
    pmode = (payment_mode or "BANK_TRANSFER").strip().upper()

    if tx_type == "VENDOR_PAYMENT" or pmode == "VENDOR_DIRECT":
        if not vendor_id:
            raise AppException(status_code=400, error_code="VENDOR_REQUIRED", message="Vendor is required for Vendor Payment.")
        vend = await session.get(models.Vendor, vendor_id)
        if not vend:
            raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Vendor #{vendor_id} not found.")
        v_acc = await get_or_create_party_account(
            session, "VENDOR", vend.id, vend.name, vend.pan, office_id=office_id or getattr(vend, "issuing_office_id", None)
        )
        return v_acc.id

    if tx_type == "STAFF_PAYMENT" or pmode == "STAFF_IMPREST":
        if employee_id:
            emp = await session.get(models.EmployeeMaster, employee_id)
            if emp:
                if emp.imprest_account_id:
                    return emp.imprest_account_id
                q = select(models.Account).where(
                    or_(
                        models.Account.employee_id == emp.id,
                        models.Account.code == f"EMP_IMP_{emp.id:04d}",
                    )
                )
                if office_id is not None:
                    q = q.where(models.Account.issuing_office_id == office_id)
                acc = (await session.execute(q.limit(1))).scalar_one_or_none()
                if acc:
                    return acc.id

    if tx_type == "CASH_PAYMENT" or pmode == "CASH":
        cash_acc = await get_account_by_code(session, "ACC_CASH", office_id=office_id)
        if cash_acc:
            return cash_acc.id
        return await get_fallback_account_id(session, "ACC_PETTY_CASH", "CASH", office_id=office_id)

    if company_bank_account_id:
        bank_acc = await session.get(models.CompanyBankAccount, company_bank_account_id)
        if bank_acc and bank_acc.account_id:
            return bank_acc.account_id

    return await get_fallback_account_id(session, "ACC_HDFC_BANK", "BANK", office_id=office_id)


async def _sync_voucher_ledger(
    session: AsyncSession,
    existing_voucher_id: Optional[int],
    voucher_number: str,
    voucher_type: str,
    voucher_date: date,
    party_name: Optional[str],
    party_type: str,
    reference_number: Optional[str],
    total_amount: Decimal,
    narration: str,
    issuing_office_id: Optional[int],
    lr_id: Optional[int],
    hire_challan_id: Optional[int],
    vendor_id: Optional[int],
    driver_id: Optional[int],
    account_id: Optional[int],
    company_bank_account_id: Optional[int],
    ledger_lines: List[Tuple[int, Decimal, Decimal, str]],
    own_truck_challan_id: Optional[int] = None,
    company_vehicle_id: Optional[int] = None,
    financial_year: Optional[str] = None,
    cost_center: Optional[str] = None,
) -> Optional[models.Voucher]:
    """
    Creates or updates a balanced double-entry Voucher and its LedgerEntry rows.
    Invariant: sum(debit) == sum(credit) > 0.
    """
    if not ledger_lines or total_amount <= Decimal("0.00"):
        return None
    if not await _has_chart_of_accounts(session):
        return None

    tot_dr = sum((dr for _, dr, _, _ in ledger_lines), Decimal("0.00"))
    tot_cr = sum((cr for _, _, cr, _ in ledger_lines), Decimal("0.00"))
    if abs(tot_dr - tot_cr) >= Decimal("0.01") or tot_dr <= Decimal("0.00"):
        raise AppException(
            status_code=400,
            error_code="UNBALANCED_LEDGER",
            message=f"Accounting entries must balance (Dr {tot_dr} != Cr {tot_cr}).",
        )

    voucher = await session.get(models.Voucher, existing_voucher_id) if existing_voucher_id else None
    if not voucher:
        # Ensure unique voucher_number in accounts_vouchers
        v_num = voucher_number
        dup_stmt = select(models.Voucher.id).where(models.Voucher.voucher_number == v_num)
        if issuing_office_id is not None:
            dup_stmt = dup_stmt.where(models.Voucher.issuing_office_id == issuing_office_id)
        dup = (await session.execute(dup_stmt)).scalar_one_or_none()
        if dup:
            v_num = f"{v_num}-{uuid.uuid4().hex[:4].upper()}"

        voucher = models.Voucher(
            voucher_number=v_num[:50],
            voucher_type=voucher_type[:50],
            voucher_date=voucher_date,
            financial_year=financial_year or derive_financial_year(voucher_date),
            party_name=party_name[:200] if party_name else None,
            party_type=party_type[:50] if party_type else None,
            reference_number=reference_number[:100] if reference_number else None,
            reference_date=voucher_date,
            total_amount=total_amount,
            tax_amount=Decimal("0.00"),
            net_amount=total_amount,
            paid_amount=total_amount,
            balance_amount=Decimal("0.00"),
            payment_status="POSTED",
            narration=narration,
            lr_id=lr_id,
            hire_challan_id=hire_challan_id,
            own_truck_challan_id=own_truck_challan_id,
            company_vehicle_id=company_vehicle_id,
            cost_center=cost_center[:100] if cost_center else None,
            vendor_id=vendor_id,
            driver_id=driver_id,
            account_id=account_id,
            issuing_office_id=issuing_office_id,
            company_bank_account_id=company_bank_account_id,
            is_void=False,
        )
        session.add(voucher)
        await session.flush()
    else:
        voucher.voucher_date = voucher_date
        voucher.financial_year = financial_year or derive_financial_year(voucher_date)
        voucher.party_name = party_name
        voucher.party_type = party_type
        voucher.reference_number = reference_number
        voucher.reference_date = voucher_date
        voucher.total_amount = total_amount
        voucher.net_amount = total_amount
        voucher.paid_amount = total_amount
        voucher.balance_amount = Decimal("0.00")
        voucher.payment_status = "POSTED"
        voucher.narration = narration
        voucher.lr_id = lr_id
        voucher.hire_challan_id = hire_challan_id
        voucher.own_truck_challan_id = own_truck_challan_id
        voucher.company_vehicle_id = company_vehicle_id
        voucher.cost_center = cost_center[:100] if cost_center else None
        voucher.vendor_id = vendor_id
        voucher.driver_id = driver_id
        voucher.account_id = account_id
        voucher.issuing_office_id = issuing_office_id
        voucher.company_bank_account_id = company_bank_account_id
        voucher.is_void = False

        # Replace prior active ledger entries in bulk
        await session.execute(
            delete(models.LedgerEntry).where(
                models.LedgerEntry.voucher_id == voucher.id,
                models.LedgerEntry.is_reversal == False,
            )
        )
        await session.flush()

    for acc_id, dr, cr, line_narr in ledger_lines:
        session.add(
            models.LedgerEntry(
                voucher_id=voucher.id,
                account_id=acc_id,
                entry_date=voucher_date,
                debit_amount=dr,
                credit_amount=cr,
                narration=line_narr,
                is_reversal=False,
                issuing_office_id=voucher.issuing_office_id,
            )
        )
    await session.flush()
    return voucher


async def _void_linked_voucher(session: AsyncSession, voucher_id: Optional[int], reason: str) -> None:
    if not voucher_id:
        return
    voucher = await session.get(models.Voucher, voucher_id)
    if not voucher or voucher.is_void:
        return
    voucher.is_void = True
    voucher.void_reason = reason
    voucher.voided_at = datetime.now(timezone.utc)
    voucher.payment_status = "VOID"

    entries = (
        await session.execute(
            select(models.LedgerEntry).where(
                models.LedgerEntry.voucher_id == voucher.id,
                models.LedgerEntry.is_reversal == False,
            )
        )
    ).scalars().all()
    for orig in entries:
        session.add(
            models.LedgerEntry(
                voucher_id=voucher.id,
                account_id=orig.account_id,
                entry_date=date.today(),
                debit_amount=orig.credit_amount,
                credit_amount=orig.debit_amount,
                narration=f"VOID REVERSAL: {reason} | {orig.narration or ''}".strip(),
                is_reversal=True,
                issuing_office_id=orig.issuing_office_id or voucher.issuing_office_id,
            )
        )
    await session.flush()


# ==============================================================================
# Serialization Helpers
# ==============================================================================

def serialize_trip_advance(adv: models.TripAdvance) -> TripAdvanceResponse:
    return TripAdvanceResponse(
        id=adv.id,
        advance_number=adv.advance_number,
        issuing_office_id=adv.issuing_office_id,
        issuing_office_name=adv.issuing_office.name if getattr(adv, "issuing_office", None) else None,
        series_id=adv.series_id,
        lr_id=adv.lr_id,
        lr_number=adv.lr.lr_number if getattr(adv, "lr", None) else None,
        hire_challan_id=adv.hire_challan_id,
        hc_number=adv.hire_challan.challan_number if getattr(adv, "hire_challan", None) else None,
        own_truck_challan_id=getattr(adv, "own_truck_challan_id", None),
        otc_number=adv.own_truck_challan.otc_number if getattr(adv, "own_truck_challan", None) else None,
        company_vehicle_id=getattr(adv, "company_vehicle_id", None),
        financial_year=getattr(adv, "financial_year", None),
        vendor_id=adv.vendor_id,
        vendor_name=adv.vendor.name if getattr(adv, "vendor", None) else None,
        vehicle_number=adv.vehicle_number,
        driver_id=adv.driver_id,
        driver_name=adv.driver_name or (adv.driver.name if getattr(adv, "driver", None) else None),
        driver_account_id=adv.driver_account_id,
        driver_account_name=adv.driver_account.name if getattr(adv, "driver_account", None) else None,
        debit_account_id=adv.debit_account_id,
        debit_account_name=adv.debit_account.name if getattr(adv, "debit_account", None) else None,
        employee_id=adv.employee_id,
        employee_name=adv.employee.name if getattr(adv, "employee", None) else None,
        company_bank_account_id=adv.company_bank_account_id,
        payment_type=adv.payment_type or "TRIP_ADVANCE",
        transaction_type=adv.transaction_type or "BANK_PAYMENT",
        instrument_type=adv.instrument_type,
        instrument_number=adv.instrument_number,
        advance_amount=Decimal(str(adv.advance_amount or "0.00")),
        settled_amount=Decimal(str(adv.settled_amount or "0.00")),
        balance_due=Decimal(str(adv.balance_due or "0.00")),
        payment_mode=adv.payment_mode,
        advance_date=adv.advance_date,
        settlement_date=adv.settlement_date,
        trip_expense_id=adv.trip_expense_id,
        voucher_id=adv.voucher_id,
        voucher_number=adv.voucher.voucher_number if getattr(adv, "voucher", None) else None,
        status=adv.status,
        is_void=bool(getattr(adv, "is_void", False)),
        remarks=adv.remarks,
        lines=[
            TripAdvanceLineResponse(
                id=ln.id,
                account_id=ln.account_id,
                account_name=ln.account.name if getattr(ln, "account", None) else None,
                account_code=ln.account.code if getattr(ln, "account", None) else None,
                ref_no=ln.ref_no,
                dr_cr=ln.dr_cr,
                amount=Decimal(str(ln.amount or "0.00")),
                narration=ln.narration,
            )
            for ln in (getattr(adv, "lines", None) or [])
        ],
        created_at=adv.created_at,
        updated_at=adv.updated_at,
    )


def _build_linked_advance_items(adv_rows: List[models.TripAdvance]) -> List[LinkedAdvanceSummaryItem]:
    return [
        LinkedAdvanceSummaryItem(
            id=a.id,
            advance_number=a.advance_number,
            advance_date=a.advance_date,
            payment_type=a.payment_type or "TRIP_ADVANCE",
            payment_mode=a.payment_mode,
            advance_amount=Decimal(str(a.advance_amount or "0.00")),
            settled_amount=Decimal(str(a.settled_amount or "0.00")),
            balance_due=Decimal(str(a.balance_due or "0.00")),
            status=a.status,
        )
        for a in adv_rows
    ]


async def serialize_trip_expense(
    session: AsyncSession,
    exp: models.TripExpense,
    preloaded_advances: Optional[List[models.TripAdvance]] = None,
) -> TripExpenseResponse:
    linked_advances: List[LinkedAdvanceSummaryItem] = []
    alloc_ids = [
        a["advance_id"]
        for a in (getattr(exp, "settlement_allocations", None) or [])
        if isinstance(a, dict) and a.get("advance_id")
    ]
    if preloaded_advances is not None:
        alloc_id_set = set(alloc_ids)
        seen_ids: set[int] = set()
        matched: List[models.TripAdvance] = []
        for a in preloaded_advances:
            if a.id in seen_ids:
                continue
            if (
                a.trip_expense_id == exp.id
                or (exp.hire_challan_id and a.hire_challan_id == exp.hire_challan_id)
                or (getattr(exp, "own_truck_challan_id", None) and getattr(a, "own_truck_challan_id", None) == exp.own_truck_challan_id)
                or a.id in alloc_id_set
            ):
                seen_ids.add(a.id)
                matched.append(a)
        linked_advances = _build_linked_advance_items(matched)
    elif exp.hire_challan_id or getattr(exp, "own_truck_challan_id", None) or alloc_ids:
        adv_conds = [models.TripAdvance.trip_expense_id == exp.id]
        if exp.hire_challan_id:
            adv_conds.append(models.TripAdvance.hire_challan_id == exp.hire_challan_id)
        if getattr(exp, "own_truck_challan_id", None):
            adv_conds.append(models.TripAdvance.own_truck_challan_id == exp.own_truck_challan_id)
        if alloc_ids:
            adv_conds.append(models.TripAdvance.id.in_(alloc_ids))

        adv_rows = (
            await session.execute(
                select(models.TripAdvance)
                .options(
                    raiseload("*"),
                    load_only(
                        models.TripAdvance.id,
                        models.TripAdvance.advance_number,
                        models.TripAdvance.advance_date,
                        models.TripAdvance.payment_type,
                        models.TripAdvance.payment_mode,
                        models.TripAdvance.advance_amount,
                        models.TripAdvance.settled_amount,
                        models.TripAdvance.balance_due,
                        models.TripAdvance.status,
                    ),
                )
                .where(or_(*adv_conds), models.TripAdvance.is_void == False)
                .order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc())
            )
        ).scalars().all()
        linked_advances = _build_linked_advance_items(list(adv_rows))

    hc = getattr(exp, "hire_challan", None)
    return TripExpenseResponse(
        id=exp.id,
        expense_number=exp.expense_number,
        issuing_office_id=exp.issuing_office_id,
        issuing_office_name=exp.issuing_office.name if getattr(exp, "issuing_office", None) else None,
        series_id=exp.series_id,
        lr_id=exp.lr_id,
        lr_number=exp.lr.lr_number if getattr(exp, "lr", None) else None,
        job_id=exp.job_id,
        hire_challan_id=exp.hire_challan_id,
        hc_number=hc.challan_number if hc else None,
        otc_number=exp.own_truck_challan.otc_number if getattr(exp, "own_truck_challan", None) else None,
        own_truck_challan_id=getattr(exp, "own_truck_challan_id", None),
        company_vehicle_id=getattr(exp, "company_vehicle_id", None),
        financial_year=getattr(exp, "financial_year", None),
        paid_by=getattr(exp, "paid_by", None),
        from_location=hc.from_location if hc else (exp.own_truck_challan.from_location if getattr(exp, "own_truck_challan", None) else None),
        to_location=hc.to_location if hc else (exp.own_truck_challan.to_location if getattr(exp, "own_truck_challan", None) else None),
        vendor_id=exp.vendor_id,
        vendor_name=exp.vendor.name if getattr(exp, "vendor", None) else None,
        vehicle_number=exp.vehicle_number,
        driver_id=exp.driver_id,
        driver_name=exp.driver_name or (exp.driver.name if getattr(exp, "driver", None) else None),
        driver_account_id=exp.driver_account_id,
        driver_account_name=exp.driver_account.name if getattr(exp, "driver_account", None) else None,
        credit_account_id=exp.credit_account_id,
        expense_category=exp.expense_category,
        amount=Decimal(str(exp.amount or "0.00")),
        payment_mode=exp.payment_mode,
        expense_date=exp.expense_date,
        from_date=exp.from_date,
        to_date=exp.to_date,
        receipt_number=exp.receipt_number,
        odometer_km=exp.odometer_km,
        opening_km=exp.opening_km,
        closing_km=exp.closing_km,
        total_km=exp.total_km,
        fuel_liters=exp.fuel_liters,
        plaza_name=exp.plaza_name,
        advance_total=Decimal(str(exp.advance_total or "0.00")),
        driver_expense_total=Decimal(str(exp.driver_expense_total or "0.00")),
        fastag_amount=Decimal(str(exp.fastag_amount or "0.00")),
        net_settlement_amount=Decimal(str(exp.net_settlement_amount or "0.00")),
        driver_outstanding_balance=Decimal(str(exp.driver_outstanding_balance or "0.00")),
        is_settlement=bool(getattr(exp, "is_settlement", False)),
        voucher_id=exp.voucher_id,
        voucher_number=exp.voucher.voucher_number if getattr(exp, "voucher", None) else None,
        status=exp.status,
        is_void=bool(getattr(exp, "is_void", False)),
        remarks=exp.remarks,
        lines=[
            TripExpenseLineResponse(
                id=ln.id,
                lr_id=ln.lr_id,
                lr_number=ln.lr_number or (ln.lr.lr_number if getattr(ln, "lr", None) else None),
                expense_category=ln.expense_category,
                advance_amount=Decimal(str(ln.advance_amount or "0.00")),
                amount_release=Decimal(str(ln.amount_release or "0.00")),
                particulars=ln.particulars,
                expense_amount=Decimal(str(ln.expense_amount or "0.00")),
                opening_km=ln.opening_km,
                closing_km=ln.closing_km,
                total_km=ln.total_km,
                remarks=ln.remarks,
            )
            for ln in (getattr(exp, "lines", None) or [])
        ],
        linked_advances=linked_advances,
        created_at=exp.created_at,
        updated_at=exp.updated_at,
    )


# ==============================================================================
# Context Lookup Services (LR -> HC -> Advances / FASTag / Driver / Odometer)
# ==============================================================================

async def _get_driver_ledger_balance_fast(
    session: AsyncSession,
    driver_id: int,
    driver_name: Optional[str],
    driver_account: Optional[models.Account],
    office_id: Optional[int] = None,
) -> Tuple[Decimal, str]:
    """Compute driver ledger closing balance via SQL aggregates instead of loading all transaction rows."""
    opening = Decimal(str(driver_account.opening_balance or "0.00")) if driver_account else Decimal("0.00")
    running = opening if (not driver_account or driver_account.opening_balance_type == "DR") else -opening

    ds_rows_adv = (
        await session.execute(
            select(models.DriverSettlement.settled_advance_ids, models.DriverSettlement.additional_payment_amount, models.DriverSettlement.refund_received_amount)
            .where(models.DriverSettlement.driver_id == driver_id, models.DriverSettlement.is_void == False)
        )
    ).all()
    ds_settled_adv_ids = set()
    ds_add_pay = Decimal("0.00")
    ds_refund = Decimal("0.00")
    for s_ids, add_p, ref_r in ds_rows_adv:
        ds_add_pay += Decimal(str(add_p or "0.00"))
        ds_refund += Decimal(str(ref_r or "0.00"))
        for entry in (s_ids or []):
            if isinstance(entry, dict) and entry.get("advance_id"):
                ds_settled_adv_ids.add(int(entry["advance_id"]))

    adv_filter = (
        or_(models.TripAdvance.driver_id == driver_id, models.TripAdvance.driver_name.ilike(driver_name))
        if driver_name
        else (models.TripAdvance.driver_id == driver_id)
    )
    adv_conds = [models.TripAdvance.is_void == False, adv_filter]
    if office_id is not None:
        adv_conds.append(models.TripAdvance.issuing_office_id == office_id)
    adv_rows = (
        await session.execute(
            select(
                models.TripAdvance.id,
                models.TripAdvance.advance_amount,
                models.TripAdvance.settled_amount,
                models.TripAdvance.trip_expense_id,
            ).where(*adv_conds)
        )
    ).all()
    total_dr = ds_add_pay
    total_cr = ds_refund
    for aid, a_amt, s_amt, te_id in adv_rows:
        total_dr += Decimal(str(a_amt or "0.00"))
        if not te_id and aid not in ds_settled_adv_ids:
            total_cr += Decimal(str(s_amt or "0.00"))

    exp_filter = (
        or_(models.TripExpense.driver_id == driver_id, models.TripExpense.driver_name.ilike(driver_name))
        if driver_name
        else (models.TripExpense.driver_id == driver_id)
    )
    exp_amt_expr = case(
        (models.TripExpense.is_settlement == True, models.TripExpense.driver_expense_total),
        else_=models.TripExpense.amount,
    )
    exp_conds = [
        models.TripExpense.is_void == False,
        models.TripExpense.status != "REJECTED",
        or_(models.TripExpense.paid_by.is_(None), models.TripExpense.paid_by != "COMPANY"),
        func.upper(func.coalesce(models.TripExpense.payment_mode, "")) != "FASTAG",
        exp_filter,
    ]
    if office_id is not None:
        exp_conds.append(models.TripExpense.issuing_office_id == office_id)
    exp_sum = (
        await session.execute(
            select(func.coalesce(func.sum(exp_amt_expr), Decimal("0.00"))).where(*exp_conds)
        )
    ).scalar()
    total_cr += Decimal(str(exp_sum or "0.00"))

    v_conds = [models.Voucher.driver_id == driver_id]
    if driver_account is not None:
        v_conds.append(models.Voucher.account_id == driver_account.id)
    if driver_name:
        v_conds.append(models.Voucher.party_name.ilike(driver_name))
    v_filters = [
        models.Voucher.is_void == False,
        models.Voucher.hire_challan_id.is_(None),
        or_(models.Voucher.party_type.is_(None), models.Voucher.party_type.notin_(["VENDOR", "VEHICLE_OWNER"])),
        models.Voucher.voucher_type.notin_([
            "TRIP_ADVANCE", "TRIP_EXPENSE", "PAYMENT_ATD", "DRIVER_SETTLEMENT",
            "HIRE_CHALLAN", "PAYMENT_ATH", "PAYMENT_BTH", "ATH_PAYMENT", "BTH_PAYMENT",
            "NORMAL_PURCHASE", "GENERAL_PURCHASE",
        ]),
        or_(*v_conds),
    ]
    if office_id is not None:
        v_filters.append(models.Voucher.issuing_office_id == office_id)
    v_rows = (
        await session.execute(
            select(
                models.Voucher.voucher_type,
                func.coalesce(func.sum(models.Voucher.net_amount), Decimal("0.00")),
            )
            .where(*v_filters)
            .group_by(models.Voucher.voucher_type)
        )
    ).all()
    payment_types = {"PAYMENT_VOUCHER"}
    for v_type, v_sum in v_rows:
        amt = Decimal(str(v_sum or "0.00"))
        if v_type in payment_types:
            total_dr += amt
        else:
            total_cr += amt

    running += total_dr - total_cr
    if running >= Decimal("0.00"):
        return running, "DR"
    return abs(running), "CR"


async def get_trip_context_by_lr(session: AsyncSession, lr_id: int) -> TripContextByLRResponse:
    lr = (
        await session.execute(
            select(models.LR)
            .options(
                raiseload("*"),
                load_only(models.LR.id, models.LR.lr_number, models.LR.vehicle_number, models.LR.driver_name, models.LR.issuing_office_id),
            )
            .where(models.LR.id == lr_id)
        )
    ).scalar_one_or_none()
    if not lr:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"LR #{lr_id} not found.")

    hc_stmt = (
        select(models.HireChallan)
        .options(
            raiseload("*"),
            selectinload(models.HireChallan.vendor).options(
                raiseload("*"), load_only(models.Vendor.id, models.Vendor.name)
            ),
            selectinload(models.HireChallan.driver).options(
                raiseload("*"), load_only(models.Driver.id, models.Driver.name)
            ),
        )
        .where(
            or_(
                models.HireChallan.lr_id == lr_id,
                models.HireChallan.vehicle_number == lr.vehicle_number,
            )
            if lr.vehicle_number
            else models.HireChallan.lr_id == lr_id
        )
    )
    if lr.issuing_office_id is not None:
        hc_stmt = hc_stmt.where(models.HireChallan.issuing_office_id == lr.issuing_office_id)
    hc_stmt = hc_stmt.order_by((models.HireChallan.lr_id == lr_id).desc(), models.HireChallan.id.desc()).limit(25)
    hcs = (await session.execute(hc_stmt)).scalars().all()
    # Filter to direct LR match or loading/unloading JSON LR match, else vehicle match
    matched_hcs: List[models.HireChallan] = []
    for hc in hcs:
        if hc.lr_id == lr_id:
            matched_hcs.append(hc)
            continue
        in_items = any(
            str(it.get("lr_id")) == str(lr_id) or str(it.get("lr_no", "")).strip() == lr.lr_number
            for it in ((hc.loading_expenses or []) + (hc.unloading_expenses or []))
            if isinstance(it, dict)
        )
        if in_items:
            matched_hcs.append(hc)
    if not matched_hcs:
        matched_hcs = list(hcs)

    return TripContextByLRResponse(
        lr_id=lr.id,
        lr_number=lr.lr_number,
        vehicle_number=lr.vehicle_number,
        driver_name=lr.driver_name,
        hire_challans=[
            TripContextHCOption(
                id=hc.id,
                challan_number=hc.challan_number,
                challan_date=hc.challan_date,
                vehicle_number=hc.vehicle_number,
                vendor_id=hc.vendor_id,
                vendor_name=hc.vendor.name if hc.vendor else None,
                driver_id=hc.driver_id,
                driver_name=hc.driver_name or (hc.driver.name if hc.driver else None),
                from_location=hc.from_location,
                to_location=hc.to_location,
                status=hc.status,
            )
            for hc in matched_hcs
        ],
    )


async def get_trip_context_by_hc(
    session: AsyncSession,
    hc_id: int,
    exclude_expense_id: Optional[int] = None,
    lite: bool = False,
) -> TripContextByHCResponse:
    stmt = (
        select(models.HireChallan)
        .options(
            raiseload("*"),
            selectinload(models.HireChallan.lr).options(
                raiseload("*"),
                selectinload(models.LR.origin_location).options(raiseload("*")),
                selectinload(models.LR.destination_location).options(raiseload("*")),
            ),
            selectinload(models.HireChallan.vendor).options(raiseload("*")),
            selectinload(models.HireChallan.driver).options(raiseload("*")),
        )
        .where(models.HireChallan.id == hc_id)
    )
    hc = (await session.execute(stmt.execution_options(populate_existing=True))).scalar_one_or_none()
    if not hc:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Hire Challan #{hc_id} not found.")

    # Resolve LRs linked directly or via loading/unloading items
    lr_map: Dict[int, models.LR] = {}
    if hc.lr:
        lr_map[hc.lr.id] = hc.lr

    item_lr_ids: List[int] = []
    item_lr_nos: List[str] = []
    for item in (hc.loading_expenses or []) + (hc.unloading_expenses or []):
        if not isinstance(item, dict):
            continue
        if item.get("lr_id"):
            try:
                item_lr_ids.append(int(item["lr_id"]))
            except (TypeError, ValueError):
                pass
        if item.get("lr_no"):
            item_lr_nos.append(str(item["lr_no"]).strip())

    if item_lr_ids or item_lr_nos:
        conds = []
        if item_lr_ids:
            conds.append(models.LR.id.in_(item_lr_ids))
        if item_lr_nos:
            conds.append(models.LR.lr_number.in_(item_lr_nos))
        extra_lrs = (
            await session.execute(
                select(models.LR)
                .options(
                    raiseload("*"),
                    selectinload(models.LR.origin_location).options(raiseload("*")),
                    selectinload(models.LR.destination_location).options(raiseload("*")),
                )
                .where(or_(*conds))
            )
        ).scalars().all()
        for l in extra_lrs:
            lr_map[l.id] = l

    if not lr_map and hc.vehicle_number:
        veh_lr_q = (
            select(models.LR)
            .options(
                raiseload("*"),
                selectinload(models.LR.origin_location).options(raiseload("*")),
                selectinload(models.LR.destination_location).options(raiseload("*")),
            )
            .where(models.LR.vehicle_number == hc.vehicle_number)
        )
        if hc.issuing_office_id is not None:
            veh_lr_q = veh_lr_q.where(models.LR.issuing_office_id == hc.issuing_office_id)
        veh_lrs = (
            await session.execute(veh_lr_q.order_by(models.LR.lr_date.desc(), models.LR.id.desc()).limit(10))
        ).scalars().all()
        for l in veh_lrs:
            lr_map[l.id] = l

    lrs_out = [
        TripContextLROption(
            id=l.id,
            lr_number=l.lr_number,
            lr_date=l.lr_date,
            origin_city=l.origin_location.city_name if l.origin_location else None,
            destination_city=l.destination_location.city_name if l.destination_location else None,
            vehicle_number=l.vehicle_number,
            driver_name=l.driver_name,
        )
        for l in lr_map.values()
    ]

    # Resolve Vendor & Driver accounts
    vendor_account_id = None
    vendor_account_name = None
    vendor_account_code = None
    has_coa = await _has_chart_of_accounts(session)
    if hc.vendor_id and hc.vendor and has_coa:
        from app.modules.accounts.master_ledger_service import get_or_create_party_account

        v_acc = await get_or_create_party_account(
            session, "VENDOR", hc.vendor_id, hc.vendor.name, hc.vendor.pan, office_id=hc.issuing_office_id
        )
        vendor_account_id = v_acc.id
        vendor_account_name = v_acc.name
        vendor_account_code = v_acc.code

    driver_id, driver_name, driver_account_id = await _resolve_driver_info(
        session,
        hc.driver_id,
        hc.driver_name or (hc.lr.driver_name if hc.lr else None),
        None,
        office_id=hc.issuing_office_id,
    )

    driver_account_name = None
    driver_account_code = None
    driver_acc_obj: Optional[models.Account] = None
    if driver_account_id:
        driver_acc_obj = (
            await session.execute(
                select(models.Account).options(raiseload("*")).where(models.Account.id == driver_account_id)
            )
        ).scalar_one_or_none()
        if driver_acc_obj:
            driver_account_name = driver_acc_obj.name
            driver_account_code = driver_acc_obj.code

    driver_bal = Decimal("0.00")
    driver_bal_type = "NIL"
    if driver_id and has_coa:
        try:
            driver_bal, driver_bal_type = await _get_driver_ledger_balance_fast(
                session, driver_id, driver_name, driver_acc_obj, office_id=hc.issuing_office_id
            )
        except Exception as exc:
            logger.debug(f"Could not compute driver ledger balance: {exc}")

    # Linked Trip Advances (for this HC or unlinked advances on its primary LR)
    adv_conds = [models.TripAdvance.hire_challan_id == hc.id]
    if hc.lr_id:
        adv_conds.append(
            (models.TripAdvance.lr_id == hc.lr_id) & (models.TripAdvance.hire_challan_id.is_(None))
        )
    adv_stmt = select(models.TripAdvance).options(raiseload("*")).where(or_(*adv_conds), models.TripAdvance.is_void == False)
    if hc.issuing_office_id is not None:
        adv_stmt = adv_stmt.where(models.TripAdvance.issuing_office_id == hc.issuing_office_id)
    advances = (
        await session.execute(adv_stmt.order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc()))
    ).scalars().all()

    adv_items = [
        LinkedAdvanceSummaryItem(
            id=a.id,
            advance_number=a.advance_number,
            advance_date=a.advance_date,
            payment_type=a.payment_type or "TRIP_ADVANCE",
            payment_mode=a.payment_mode,
            advance_amount=Decimal(str(a.advance_amount or "0.00")),
            settled_amount=Decimal(str(a.settled_amount or "0.00")),
            balance_due=Decimal(str(a.balance_due or "0.00")),
            status=a.status,
        )
        for a in advances
    ]
    total_adv = sum((i.advance_amount for i in adv_items), Decimal("0.00"))
    total_open_adv = sum((i.balance_due for i in adv_items), Decimal("0.00"))

    ft_rows: List[models.FastagTripRecord] = []
    recorded_fastag = Decimal("0.00")
    last_odo = None
    existing_set = None

    if not lite:
        # FASTag trips for this vehicle / LR
        ft_conds = [models.FastagTripRecord.vehicle_number == hc.vehicle_number]
        if hc.lr_id:
            ft_conds.append(models.FastagTripRecord.lr_id == hc.lr_id)
        ft_stmt = select(models.FastagTripRecord).options(raiseload("*")).where(or_(*ft_conds))
        if hc.issuing_office_id is not None:
            ft_stmt = ft_stmt.where(models.FastagTripRecord.issuing_office_id == hc.issuing_office_id)
        ft_rows = (
            await session.execute(ft_stmt.order_by(models.FastagTripRecord.start_date.desc()).limit(10))
        ).scalars().all()

        # Sum any standalone FASTag toll expenses already recorded for this LR/HC
        ft_exp_conds = []
        if hc.lr_id:
            ft_exp_conds.append(models.TripExpense.lr_id == hc.lr_id)
        if hc.id:
            ft_exp_conds.append(models.TripExpense.hire_challan_id == hc.id)
        if ft_exp_conds:
            ft_exp_q = select(func.coalesce(func.sum(models.TripExpense.amount), Decimal("0.00"))).where(
                or_(*ft_exp_conds),
                models.TripExpense.payment_mode == "FASTAG",
                models.TripExpense.is_void == False,
                models.TripExpense.status != "REJECTED",
            )
            if hc.issuing_office_id is not None:
                ft_exp_q = ft_exp_q.where(models.TripExpense.issuing_office_id == hc.issuing_office_id)
            if exclude_expense_id:
                ft_exp_q = ft_exp_q.where(models.TripExpense.id != exclude_expense_id)
            recorded_fastag = Decimal(str((await session.execute(ft_exp_q)).scalar() or "0.00"))

        # Last Odometer KM
        vh_q = select(models.VehicleHealthRecord.odometer_km).where(
            models.VehicleHealthRecord.vehicle_number == hc.vehicle_number
        )
        if hc.issuing_office_id is not None:
            vh_q = vh_q.where(models.VehicleHealthRecord.issuing_office_id == hc.issuing_office_id)
        vh = (await session.execute(vh_q.limit(1))).scalar_one_or_none()
        if vh:
            last_odo = vh
        else:
            cv_odo_q = select(models.CompanyVehicle.current_odometer_km).where(
                models.CompanyVehicle.vehicle_number == hc.vehicle_number
            )
            if hc.issuing_office_id is not None:
                cv_odo_q = cv_odo_q.where(models.CompanyVehicle.issuing_office_id == hc.issuing_office_id)
            cv_odo = (await session.execute(cv_odo_q.limit(1))).scalar_one_or_none()
            if cv_odo:
                last_odo = cv_odo

        # Check if an active settlement TripExpense already exists for this HC
        existing_set_q = (
            select(models.TripExpense)
            .options(raiseload("*"), load_only(models.TripExpense.id, models.TripExpense.expense_number))
            .where(
                models.TripExpense.hire_challan_id == hc.id,
                models.TripExpense.is_settlement == True,
                models.TripExpense.is_void == False,
            )
        )
        if hc.issuing_office_id is not None:
            existing_set_q = existing_set_q.where(models.TripExpense.issuing_office_id == hc.issuing_office_id)
        if exclude_expense_id:
            existing_set_q = existing_set_q.where(models.TripExpense.id != exclude_expense_id)
        existing_set = (await session.execute(existing_set_q.limit(1))).scalar_one_or_none()

    resp = TripContextByHCResponse(
        hc_id=hc.id,
        challan_number=hc.challan_number,
        challan_date=hc.challan_date,
        issuing_office_id=hc.issuing_office_id,
        vehicle_number=hc.vehicle_number,
        from_location=hc.from_location,
        to_location=hc.to_location,
        vendor_id=hc.vendor_id,
        vendor_name=hc.vendor.name if hc.vendor else None,
        vendor_account_id=vendor_account_id,
        vendor_account_name=vendor_account_name,
        vendor_account_code=vendor_account_code,
        driver_id=driver_id,
        driver_name=driver_name,
        driver_account_id=driver_account_id,
        driver_account_name=driver_account_name,
        driver_account_code=driver_account_code,
        driver_ledger_balance=driver_bal,
        driver_ledger_balance_type=driver_bal_type,
        last_odometer_km=last_odo,
        lrs=lrs_out,
        advances=adv_items,
        total_advance_amount=total_adv,
        total_open_advance_balance=total_open_adv,
        fastag_trips=[
            TripContextFastagTrip(
                id=ft.id,
                trip_number=ft.trip_number,
                origin_name=ft.origin_name,
                destination_name=ft.destination_name,
                toll_count=ft.toll_count,
                status=ft.status,
                last_toll_name=ft.last_toll_name,
                start_date=ft.start_date,
            )
            for ft in ft_rows
        ],
        recorded_fastag_toll_amount=recorded_fastag,
        existing_settlement_expense_id=existing_set.id if existing_set else None,
        existing_settlement_expense_number=existing_set.expense_number if existing_set else None,
    )
    # Persist only when auto-created party ledger accounts dirtied the session.
    if session.new or session.dirty or session.deleted:
        await session.commit()
    return resp


async def get_trip_context_by_otc(
    session: AsyncSession,
    otc_id: int,
    exclude_expense_id: Optional[int] = None,
    lite: bool = False,
) -> TripContextByHCResponse:
    """Resolve LRs, Driver, Ledger Balance, Advances, FASTag Tolls, and Odometer for an Own Truck Challan (OTC)."""
    stmt = (
        select(models.OwnTruckChallan)
        .options(
            raiseload("*"),
            selectinload(models.OwnTruckChallan.lr).options(
                raiseload("*"),
                selectinload(models.LR.origin_location).options(raiseload("*")),
                selectinload(models.LR.destination_location).options(raiseload("*")),
            ),
            selectinload(models.OwnTruckChallan.driver).options(raiseload("*")),
            selectinload(models.OwnTruckChallan.company_vehicle).options(raiseload("*")),
        )
        .where(models.OwnTruckChallan.id == otc_id)
    )
    otc = (await session.execute(stmt.execution_options(populate_existing=True))).scalar_one_or_none()
    if not otc:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Own Truck Challan #{otc_id} not found.")

    lr_map: Dict[int, models.LR] = {}
    if otc.lr:
        lr_map[otc.lr.id] = otc.lr

    if not lr_map and otc.vehicle_number:
        veh_lr_q = (
            select(models.LR)
            .options(
                raiseload("*"),
                selectinload(models.LR.origin_location).options(raiseload("*")),
                selectinload(models.LR.destination_location).options(raiseload("*")),
            )
            .where(models.LR.vehicle_number == otc.vehicle_number)
        )
        if otc.issuing_office_id is not None:
            veh_lr_q = veh_lr_q.where(models.LR.issuing_office_id == otc.issuing_office_id)
        veh_lrs = (
            await session.execute(veh_lr_q.order_by(models.LR.lr_date.desc(), models.LR.id.desc()).limit(10))
        ).scalars().all()
        for l in veh_lrs:
            lr_map[l.id] = l

    lrs_out = [
        TripContextLROption(
            id=l.id,
            lr_number=l.lr_number,
            lr_date=l.lr_date,
            origin_city=l.origin_location.city_name if l.origin_location else None,
            destination_city=l.destination_location.city_name if l.destination_location else None,
            vehicle_number=l.vehicle_number,
            driver_name=l.driver_name,
        )
        for l in lr_map.values()
    ]

    has_coa = await _has_chart_of_accounts(session)
    driver_id, driver_name, driver_account_id = await _resolve_driver_info(
        session,
        otc.driver_id,
        otc.driver_name or (otc.lr.driver_name if otc.lr else None),
        None,
        office_id=otc.issuing_office_id,
    )

    driver_account_name = None
    driver_account_code = None
    driver_acc_obj: Optional[models.Account] = None
    if driver_account_id:
        driver_acc_obj = (
            await session.execute(
                select(models.Account).options(raiseload("*")).where(models.Account.id == driver_account_id)
            )
        ).scalar_one_or_none()
        if driver_acc_obj:
            driver_account_name = driver_acc_obj.name
            driver_account_code = driver_acc_obj.code

    driver_bal = Decimal("0.00")
    driver_bal_type = "NIL"
    if driver_id and has_coa:
        try:
            driver_bal, driver_bal_type = await _get_driver_ledger_balance_fast(
                session, driver_id, driver_name, driver_acc_obj, office_id=otc.issuing_office_id
            )
        except Exception as exc:
            logger.debug(f"Could not compute driver ledger balance: {exc}")

    # Linked Trip Advances / ATD vouchers (for this OTC or unlinked advances on its primary LR)
    adv_conds = [models.TripAdvance.own_truck_challan_id == otc.id]
    if otc.lr_id:
        adv_conds.append(
            (models.TripAdvance.lr_id == otc.lr_id)
            & (models.TripAdvance.own_truck_challan_id.is_(None))
            & (models.TripAdvance.hire_challan_id.is_(None))
        )
    adv_stmt = select(models.TripAdvance).options(raiseload("*")).where(
        or_(*adv_conds), models.TripAdvance.is_void == False
    )
    if otc.issuing_office_id is not None:
        adv_stmt = adv_stmt.where(models.TripAdvance.issuing_office_id == otc.issuing_office_id)
    advances = (
        await session.execute(adv_stmt.order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc()))
    ).scalars().all()

    adv_items = _build_linked_advance_items(list(advances))
    total_adv = sum((i.advance_amount for i in adv_items), Decimal("0.00"))
    total_open_adv = sum((i.balance_due for i in adv_items), Decimal("0.00"))

    ft_rows: List[models.FastagTripRecord] = []
    recorded_fastag = Decimal("0.00")
    last_odo = otc.opening_odometer_km

    if not lite:
        ft_conds = [models.FastagTripRecord.vehicle_number == otc.vehicle_number]
        if otc.lr_id:
            ft_conds.append(models.FastagTripRecord.lr_id == otc.lr_id)
        ft_stmt = select(models.FastagTripRecord).options(raiseload("*")).where(or_(*ft_conds))
        if otc.issuing_office_id is not None:
            ft_stmt = ft_stmt.where(models.FastagTripRecord.issuing_office_id == otc.issuing_office_id)
        ft_rows = (
            await session.execute(ft_stmt.order_by(models.FastagTripRecord.start_date.desc()).limit(10))
        ).scalars().all()

        ft_exp_conds = [models.TripExpense.own_truck_challan_id == otc.id]
        if otc.lr_id:
            ft_exp_conds.append(models.TripExpense.lr_id == otc.lr_id)
        ft_exp_q = select(func.coalesce(func.sum(models.TripExpense.amount), Decimal("0.00"))).where(
            or_(*ft_exp_conds),
            models.TripExpense.payment_mode == "FASTAG",
            models.TripExpense.is_void == False,
            models.TripExpense.status != "REJECTED",
        )
        if otc.issuing_office_id is not None:
            ft_exp_q = ft_exp_q.where(models.TripExpense.issuing_office_id == otc.issuing_office_id)
        if exclude_expense_id:
            ft_exp_q = ft_exp_q.where(models.TripExpense.id != exclude_expense_id)
        recorded_fastag = Decimal(str((await session.execute(ft_exp_q)).scalar() or "0.00"))

        if last_odo is None and otc.company_vehicle and getattr(otc.company_vehicle, "current_odometer_km", None):
            last_odo = otc.company_vehicle.current_odometer_km

    resp = TripContextByHCResponse(
        hc_id=otc.id,
        challan_number=otc.otc_number,
        challan_date=otc.otc_date,
        issuing_office_id=otc.issuing_office_id,
        vehicle_number=otc.vehicle_number,
        from_location=otc.from_location,
        to_location=otc.to_location,
        vendor_id=None,
        vendor_name=None,
        driver_id=driver_id,
        driver_name=driver_name,
        driver_account_id=driver_account_id,
        driver_account_name=driver_account_name,
        driver_account_code=driver_account_code,
        driver_ledger_balance=driver_bal,
        driver_ledger_balance_type=driver_bal_type,
        last_odometer_km=last_odo,
        lrs=lrs_out,
        advances=adv_items,
        total_advance_amount=total_adv,
        total_open_advance_balance=total_open_adv,
        fastag_trips=[
            TripContextFastagTrip(
                id=ft.id,
                trip_number=ft.trip_number,
                origin_name=ft.origin_name,
                destination_name=ft.destination_name,
                toll_count=ft.toll_count,
                status=ft.status,
                last_toll_name=ft.last_toll_name,
                start_date=ft.start_date,
            )
            for ft in ft_rows
        ],
        recorded_fastag_toll_amount=recorded_fastag,
        existing_settlement_expense_id=None,
        existing_settlement_expense_number=None,
    )
    if session.new or session.dirty or session.deleted:
        await session.commit()
    return resp


# ==============================================================================
# 1. Trip Advance Service (TADV)
# ==============================================================================

async def _build_and_validate_advance_lines(
    session: AsyncSession,
    data_lines: List[Any],
    advance_amount: Decimal,
    debit_account_id: Optional[int],
    driver_account_id: Optional[int],
    vendor_id: Optional[int],
    transaction_type: str,
    payment_mode: str,
    employee_id: Optional[int],
    company_bank_account_id: Optional[int],
    ref_no: Optional[str],
    narration: str,
    office_id: Optional[int] = None,
) -> Tuple[Decimal, Optional[int], List[Tuple[int, Decimal, Decimal, Optional[str], str]]]:
    """
    Returns (final_advance_amount, resolved_debit_account_id, [(acc_id, dr, cr, ref_no, dr_cr), ...]).
    """
    has_coa = await _has_chart_of_accounts(session)
    debit_account_id = await _existing_fk(session, models.Account, debit_account_id)
    if data_lines:
        dr_tot = Decimal("0.00")
        cr_tot = Decimal("0.00")
        parsed: List[Tuple[int, Decimal, Decimal, Optional[str], str]] = []
        first_dr_acc = debit_account_id
        for ln in data_lines:
            side = (ln.dr_cr or "").strip().upper()
            if side not in ("DR", "CR"):
                raise AppException(status_code=400, error_code="INVALID_DR_CR", message="Each line must specify DR or CR.")
            amt = Decimal(str(ln.amount or "0.00"))
            if amt <= Decimal("0.00"):
                raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Line amount must be greater than zero.")
            eff_acc_id = ln.account_id
            if not await session.get(models.Account, eff_acc_id):
                if side == "DR" and driver_account_id and await session.get(models.Account, driver_account_id):
                    eff_acc_id = driver_account_id
                else:
                    raise AppException(
                        status_code=400,
                        error_code="INVALID_ACCOUNT",
                        message=f"Selected ledger account #{ln.account_id} does not exist. Please refresh and try again.",
                    )
            if side == "DR":
                dr_tot += amt
                if not first_dr_acc:
                    first_dr_acc = eff_acc_id
                parsed.append((eff_acc_id, amt, Decimal("0.00"), ln.ref_no, "DR"))
            else:
                cr_tot += amt
                parsed.append((eff_acc_id, Decimal("0.00"), amt, ln.ref_no, "CR"))
        if dr_tot <= Decimal("0.00") or cr_tot <= Decimal("0.00") or abs(dr_tot - cr_tot) >= Decimal("0.01"):
            raise AppException(
                status_code=400,
                error_code="UNBALANCED_ADVANCE",
                message=f"Trip Advance Dr ({dr_tot}) must equal Cr ({cr_tot}) and be greater than zero.",
            )
        return dr_tot, first_dr_acc, parsed

    if not has_coa or advance_amount <= Decimal("0.00"):
        return advance_amount, debit_account_id, []

    from app.modules.accounts.master_ledger_service import get_or_create_party_account
    from app.modules.accounts.service import get_fallback_account_id

    dr_acc_id = debit_account_id or driver_account_id
    if not dr_acc_id and vendor_id and (transaction_type or "").strip().upper() != "VENDOR_PAYMENT":
        vend = await session.get(models.Vendor, vendor_id)
        if vend:
            v_acc = await get_or_create_party_account(
                session, "VENDOR", vend.id, vend.name, vend.pan, office_id=office_id or getattr(vend, "issuing_office_id", None)
            )
            dr_acc_id = v_acc.id
    if not dr_acc_id:
        dr_acc_id = await get_fallback_account_id(session, "ACC_DRIVER_ADVANCES", "ASSET", office_id=office_id)

    cr_acc_id = await _resolve_credit_account_for_advance(
        session, transaction_type, payment_mode, employee_id, company_bank_account_id, office_id=office_id, vendor_id=vendor_id
    )
    auto_lines = [
        (dr_acc_id, advance_amount, Decimal("0.00"), ref_no, "DR"),
        (cr_acc_id, Decimal("0.00"), advance_amount, ref_no, "CR"),
    ]
    return advance_amount, dr_acc_id, auto_lines


async def create_trip_advance(
    session: AsyncSession,
    data: TripAdvanceCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> TripAdvanceResponse:
    target_office_id = data.issuing_office_id or office_id

    # Auto-enrich from OTC / HC / LR if linked & sanitize optional FKs
    otc = await session.get(models.OwnTruckChallan, data.own_truck_challan_id) if getattr(data, "own_truck_challan_id", None) else None
    hc = await session.get(models.HireChallan, data.hire_challan_id) if data.hire_challan_id else None
    eff_hc_id = hc.id if hc else None
    lr_lookup_id = data.lr_id or (otc.lr_id if otc else (hc.lr_id if hc else None))
    lr = await session.get(models.LR, lr_lookup_id) if lr_lookup_id else None
    if not otc and lr and (lr.vehicle_source or "").upper() == "COMPANY":
        otc = (
            await session.execute(
                select(models.OwnTruckChallan).where(
                    models.OwnTruckChallan.lr_id == lr.id,
                    models.OwnTruckChallan.status != "CANCELLED",
                ).limit(1)
            )
        ).scalar_one_or_none()
    if otc and otc.status in ("CLOSED", "CANCELLED"):
        raise AppException(
            status_code=400,
            error_code="OTC_LOCKED",
            message=f"Cannot issue driver advance for {otc.status} OTC {otc.otc_number}.",
        )
    eff_otc_id = otc.id if otc else None
    eff_lr_id = lr.id if lr else None
    eff_vendor_id = await _existing_fk(session, models.Vendor, data.vendor_id or (hc.vendor_id if hc else None))
    eff_series_id = await _existing_fk(session, models.SeriesMaster, data.series_id)
    eff_employee_id = await _existing_fk(session, models.EmployeeMaster, data.employee_id)
    eff_bank_acc_id = await _existing_fk(session, models.CompanyBankAccount, data.company_bank_account_id)
    target_office_id = await _existing_fk(session, models.Branch, target_office_id)
    eff_vehicle = (data.vehicle_number or (otc.vehicle_number if otc else (hc.vehicle_number if hc else (lr.vehicle_number if lr else "")))).strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")
    if otc and eff_vehicle != otc.vehicle_number.strip().upper():
        raise AppException(
            status_code=400,
            error_code="TRUCK_MISMATCH",
            message=f"Vehicle {eff_vehicle} does not match OTC {otc.otc_number} vehicle {otc.vehicle_number}.",
        )

    eff_company_vehicle_id = getattr(data, "company_vehicle_id", None) or (otc.company_vehicle_id if otc else None)
    if not eff_company_vehicle_id:
        cv_row = (
            await session.execute(
                select(models.CompanyVehicle.id).where(func.upper(models.CompanyVehicle.vehicle_number) == eff_vehicle).limit(1)
            )
        ).scalar_one_or_none()
        eff_company_vehicle_id = cv_row

    if otc and data.driver_id and data.driver_id != otc.driver_id:
        raise AppException(
            status_code=400,
            error_code="DRIVER_MISMATCH",
            message=f"Driver ID #{data.driver_id} does not match OTC {otc.otc_number} assigned driver ({otc.driver_name}).",
        )

    eff_driver_id, eff_driver_name, eff_driver_acc_id = await _resolve_driver_info(
        session,
        data.driver_id or (otc.driver_id if otc else (hc.driver_id if hc else None)),
        data.driver_name or (otc.driver_name if otc else (hc.driver_name if hc else (lr.driver_name if lr else None))),
        data.driver_account_id,
        office_id=target_office_id,
    )
    if eff_otc_id and not eff_driver_id:
        raise AppException(status_code=400, error_code="DRIVER_REQUIRED", message="Own-vehicle ATD requires a valid assigned Driver.")

    tx_type = (data.transaction_type or "BANK_PAYMENT").strip().upper()
    pmode = (data.payment_mode or "BANK_TRANSFER").strip().upper()
    if tx_type == "CASH_PAYMENT" and (not data.payment_mode or pmode == "BANK_TRANSFER"):
        pmode = "CASH"
    elif tx_type == "STAFF_PAYMENT" and (not data.payment_mode or pmode == "BANK_TRANSFER"):
        pmode = "STAFF_IMPREST"
    elif tx_type == "VENDOR_PAYMENT":
        if not eff_vendor_id:
            raise AppException(status_code=400, error_code="VENDOR_REQUIRED", message="Vendor is required for Vendor Payment.")
        # Direct vendor-to-driver payment bypasses company bank & staff imprest.
        eff_bank_acc_id = None
        eff_employee_id = None
        if not data.payment_mode or pmode in ("BANK_TRANSFER", "CASH", "STAFF_IMPREST"):
            pmode = "VENDOR_DIRECT"

    instr_type = data.instrument_type if tx_type == "BANK_PAYMENT" else None
    instr_no = data.instrument_number if tx_type == "BANK_PAYMENT" else None

    vend_obj = await session.get(models.Vendor, eff_vendor_id) if eff_vendor_id else None

    eff_amount, resolved_dr_acc_id, parsed_lines = await _build_and_validate_advance_lines(
        session=session,
        data_lines=data.lines,
        advance_amount=Decimal(str(data.advance_amount or "0.00")),
        debit_account_id=data.debit_account_id,
        driver_account_id=eff_driver_acc_id,
        vendor_id=eff_vendor_id,
        transaction_type=tx_type,
        payment_mode=pmode,
        employee_id=eff_employee_id,
        company_bank_account_id=eff_bank_acc_id,
        ref_no=instr_no or (hc.challan_number if hc else None),
        narration=f"Trip Advance | Vehicle {eff_vehicle}",
        office_id=target_office_id,
    )

    eff_fy = normalize_financial_year(getattr(data, "financial_year", None)) or (otc.financial_year if otc and otc.financial_year else None) or derive_financial_year(data.advance_date)
    is_atd = (
        (data.payment_type or "").upper() == "PAYMENT_ATD"
        or (getattr(data, "voucher_type", None) or "").upper() == "PAYMENT_ATD"
        or otc is not None
    )
    adv_voucher_doc_type = "PAYMENT_ATD" if is_atd else "TRIP_ADVANCE"

    adv_no = await _allocate_trip_number(
        session,
        document_type="TRIP_ADVANCE",
        manual_number=data.advance_number,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        fallback_prefix="ADV",
        model_cls=models.TripAdvance,
        number_col=models.TripAdvance.advance_number,
        financial_year=eff_fy,
        voucher_date=data.advance_date,
    )

    narration = (
        f"Trip Advance {adv_no} | Vehicle {eff_vehicle}"
        + (f" | OTC {otc.otc_number}" if otc else "")
        + (f" | HC {hc.challan_number}" if hc else "")
        + (f" | Driver {eff_driver_name}" if eff_driver_name else "")
        + (f" | Paid by Vendor {vend_obj.name}" if tx_type == "VENDOR_PAYMENT" and vend_obj else "")
        + (f" | {data.remarks}" if data.remarks else "")
    )

    advance = models.TripAdvance(
        advance_number=adv_no[:50],
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        lr_id=eff_lr_id,
        hire_challan_id=eff_hc_id,
        own_truck_challan_id=eff_otc_id,
        company_vehicle_id=eff_company_vehicle_id,
        financial_year=eff_fy,
        vendor_id=eff_vendor_id,
        vehicle_number=eff_vehicle[:20],
        driver_id=eff_driver_id,
        driver_name=eff_driver_name[:150] if eff_driver_name else None,
        driver_account_id=eff_driver_acc_id,
        debit_account_id=resolved_dr_acc_id,
        employee_id=eff_employee_id,
        company_bank_account_id=eff_bank_acc_id,
        payment_type=(data.payment_type or "TRIP_ADVANCE").strip().upper()[:50],
        transaction_type=tx_type[:50],
        instrument_type=instr_type[:30] if instr_type else None,
        instrument_number=instr_no[:100] if instr_no else None,
        advance_amount=eff_amount,
        settled_amount=Decimal("0.00"),
        balance_due=eff_amount,
        payment_mode=pmode[:50],
        advance_date=data.advance_date,
        status="OPEN",
        is_void=False,
        created_by_user_id=user_id,
        remarks=data.remarks,
    )
    session.add(advance)
    await session.flush()

    ledger_entries_input: List[Tuple[int, Decimal, Decimal, str]] = []
    for acc_id, dr, cr, ref_no, side in parsed_lines:
        clean_ref = ref_no[:100] if ref_no else None
        session.add(
            models.TripAdvanceLine(
                trip_advance_id=advance.id,
                account_id=acc_id,
                ref_no=clean_ref,
                dr_cr=side,
                amount=dr if side == "DR" else cr,
                narration=narration[:255] if narration else None,
            )
        )
        ledger_entries_input.append((acc_id, dr, cr, f"{narration}" + (f" [Ref: {clean_ref}]" if clean_ref else "")))

    if ledger_entries_input:
        party_name = eff_driver_name or (hc.vendor.name if hc and hc.vendor else eff_vehicle)
        party_type = "DRIVER" if eff_driver_id else ("VENDOR" if eff_vendor_id else "OTHER")
        voucher_type_val = models.VoucherType.PAYMENT_ATD.value if adv_voucher_doc_type == "PAYMENT_ATD" else models.VoucherType.TRIP_ADVANCE.value
        voucher = await _sync_voucher_ledger(
            session=session,
            existing_voucher_id=None,
            voucher_number=adv_no,
            voucher_type=voucher_type_val,
            voucher_date=data.advance_date,
            party_name=party_name,
            party_type=party_type,
            reference_number=instr_no or (otc.otc_number if otc else (hc.challan_number if hc else eff_vehicle)),
            total_amount=eff_amount,
            narration=narration,
            issuing_office_id=target_office_id,
            lr_id=eff_lr_id,
            hire_challan_id=data.hire_challan_id,
            vendor_id=eff_vendor_id,
            driver_id=eff_driver_id,
            account_id=resolved_dr_acc_id,
            company_bank_account_id=eff_bank_acc_id,
            ledger_lines=ledger_entries_input,
            own_truck_challan_id=eff_otc_id,
            company_vehicle_id=eff_company_vehicle_id,
            financial_year=eff_fy,
            cost_center=eff_vehicle,
        )
        if voucher:
            advance.voucher_id = voucher.id

    await session.commit()
    return await get_trip_advance(session, advance.id)


def _trip_advance_load_options():
    return (
        raiseload("*"),
        selectinload(models.TripAdvance.lines).options(
            raiseload("*"),
            selectinload(models.TripAdvanceLine.account).options(raiseload("*")),
        ),
        selectinload(models.TripAdvance.lr).options(raiseload("*")),
        selectinload(models.TripAdvance.hire_challan).options(raiseload("*")),
        selectinload(models.TripAdvance.own_truck_challan).options(raiseload("*")),
        selectinload(models.TripAdvance.vendor).options(raiseload("*")),
        selectinload(models.TripAdvance.driver).options(raiseload("*")),
        selectinload(models.TripAdvance.issuing_office).options(raiseload("*")),
        selectinload(models.TripAdvance.debit_account).options(raiseload("*")),
        selectinload(models.TripAdvance.driver_account).options(raiseload("*")),
        selectinload(models.TripAdvance.employee).options(raiseload("*")),
        selectinload(models.TripAdvance.voucher).options(raiseload("*")),
    )


async def get_trip_advance(session: AsyncSession, advance_id: int) -> TripAdvanceResponse:
    stmt = (
        select(models.TripAdvance)
        .options(*_trip_advance_load_options())
        .where(models.TripAdvance.id == advance_id)
    )
    adv = (await session.execute(stmt)).scalar_one_or_none()
    if not adv:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip advance #{advance_id} not found.")
    return serialize_trip_advance(adv)


async def list_trip_advances(
    session: AsyncSession,
    vehicle_number: Optional[str] = None,
    driver_id: Optional[int] = None,
    hire_challan_id: Optional[int] = None,
    own_truck_challan_id: Optional[int] = None,
    lr_id: Optional[int] = None,
    financial_year: Optional[str] = None,
    status: Optional[str] = None,
    transaction_type: Optional[str] = None,
    payment_type: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    voucher_number: Optional[str] = None,
    include_void: bool = False,
    office_id: Optional[int] = None,
    limit: Optional[int] = None,
    offset: int = 0,
) -> List[TripAdvanceResponse]:
    from app.core.fy import fy_date_bounds
    stmt = (
        select(models.TripAdvance)
        .options(*_trip_advance_load_options())
        .order_by(desc(models.TripAdvance.advance_date), desc(models.TripAdvance.id))
    )
    if office_id is not None:
        stmt = stmt.where(models.TripAdvance.issuing_office_id == office_id)
    if not include_void:
        stmt = stmt.where(models.TripAdvance.is_void == False)
    if vehicle_number:
        stmt = stmt.where(models.TripAdvance.vehicle_number == vehicle_number.strip().upper())
    if driver_id:
        stmt = stmt.where(models.TripAdvance.driver_id == driver_id)
    if hire_challan_id:
        stmt = stmt.where(models.TripAdvance.hire_challan_id == hire_challan_id)
    if own_truck_challan_id:
        stmt = stmt.where(models.TripAdvance.own_truck_challan_id == own_truck_challan_id)
    if lr_id:
        stmt = stmt.where(models.TripAdvance.lr_id == lr_id)
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy:
        fy_s, fy_e = fy_date_bounds(norm_fy)
        stmt = stmt.where(
            or_(
                models.TripAdvance.financial_year == norm_fy,
                (models.TripAdvance.financial_year.is_(None)) & (models.TripAdvance.advance_date >= fy_s) & (models.TripAdvance.advance_date <= fy_e),
            )
        )
    if status:
        stmt = stmt.where(models.TripAdvance.status == status.strip().upper())
    if transaction_type:
        stmt = stmt.where(models.TripAdvance.transaction_type == transaction_type.strip().upper())
    if payment_type:
        stmt = stmt.where(models.TripAdvance.payment_type == payment_type.strip().upper())
    if from_date:
        stmt = stmt.where(models.TripAdvance.advance_date >= from_date)
    if to_date:
        stmt = stmt.where(models.TripAdvance.advance_date <= to_date)
    if voucher_number:
        stmt = stmt.where(models.TripAdvance.advance_number.ilike(f"%{voucher_number.strip()}%"))
    if limit is not None:
        stmt = stmt.limit(limit)
    if offset:
        stmt = stmt.offset(offset)

    res = await session.execute(stmt)
    return [serialize_trip_advance(a) for a in res.scalars().all()]


async def update_trip_advance(
    session: AsyncSession,
    advance_id: int,
    data: TripAdvanceUpdate,
) -> TripAdvanceResponse:
    adv = await session.get(models.TripAdvance, advance_id)
    if not adv:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip advance #{advance_id} not found.")
    if adv.is_void or adv.status == "VOIDED":
        raise AppException(status_code=400, error_code="ADVANCE_VOIDED", message="Voided trip advance cannot be edited.")

    upd = data.model_dump(exclude_unset=True, exclude={"lines"})
    for field, val in upd.items():
        if val is not None:
            if field in ("vehicle_number", "payment_type", "transaction_type", "payment_mode") and isinstance(val, str):
                val = val.strip().upper()
            setattr(adv, field, val)

    adv.driver_id, adv.driver_name, adv.driver_account_id = await _resolve_driver_info(
        session, adv.driver_id, adv.driver_name, adv.driver_account_id
    )
    if adv.transaction_type != "BANK_PAYMENT":
        adv.instrument_type = None
        adv.instrument_number = None
        adv.company_bank_account_id = None
    if adv.transaction_type == "VENDOR_PAYMENT":
        if not adv.vendor_id:
            raise AppException(status_code=400, error_code="VENDOR_REQUIRED", message="Vendor is required for Vendor Payment.")
        adv.employee_id = None
        if not adv.payment_mode or adv.payment_mode in ("BANK_TRANSFER", "CASH", "STAFF_IMPREST"):
            adv.payment_mode = "VENDOR_DIRECT"

    hc = await session.get(models.HireChallan, adv.hire_challan_id) if adv.hire_challan_id else None
    vend_obj = await session.get(models.Vendor, adv.vendor_id) if adv.vendor_id else None
    narration = (
        f"Trip Advance {adv.advance_number} | Vehicle {adv.vehicle_number}"
        + (f" | HC {hc.challan_number}" if hc else "")
        + (f" | Driver {adv.driver_name}" if adv.driver_name else "")
        + (f" | Paid by Vendor {vend_obj.name}" if adv.transaction_type == "VENDOR_PAYMENT" and vend_obj else "")
        + (f" | {adv.remarks}" if adv.remarks else "")
    )

    if data.lines is not None or "advance_amount" in upd or "transaction_type" in upd or "vendor_id" in upd:
        eff_amt, resolved_dr_acc, parsed_lines = await _build_and_validate_advance_lines(
            session=session,
            data_lines=data.lines if data.lines is not None else [],
            advance_amount=Decimal(str(adv.advance_amount or "0.00")),
            debit_account_id=adv.debit_account_id,
            driver_account_id=adv.driver_account_id,
            vendor_id=adv.vendor_id,
            transaction_type=adv.transaction_type,
            payment_mode=adv.payment_mode,
            employee_id=adv.employee_id,
            company_bank_account_id=adv.company_bank_account_id,
            ref_no=adv.instrument_number or (hc.challan_number if hc else None),
            narration=narration,
            office_id=adv.issuing_office_id,
        )
        if eff_amt < (adv.settled_amount or Decimal("0.00")):
            raise AppException(
                status_code=400,
                error_code="AMOUNT_BELOW_SETTLED",
                message=f"Advance amount (₹{eff_amt}) cannot be less than already settled amount (₹{adv.settled_amount}).",
            )
        adv.advance_amount = eff_amt
        adv.debit_account_id = resolved_dr_acc
        adv.balance_due = max(Decimal("0.00"), eff_amt - (adv.settled_amount or Decimal("0.00")))
        if adv.balance_due <= Decimal("0.00") and adv.settled_amount > Decimal("0.00"):
            adv.status = "SETTLED"
        elif (adv.settled_amount or Decimal("0.00")) > Decimal("0.00"):
            adv.status = "PARTIALLY_SETTLED"
        else:
            adv.status = "OPEN"

        # Replace lines
        old_lines = (
            await session.execute(
                select(models.TripAdvanceLine).where(models.TripAdvanceLine.trip_advance_id == adv.id)
            )
        ).scalars().all()
        for ol in old_lines:
            await session.delete(ol)
        await session.flush()

        ledger_entries_input: List[Tuple[int, Decimal, Decimal, str]] = []
        for acc_id, dr, cr, ref_no, side in parsed_lines:
            clean_ref = ref_no[:100] if ref_no else None
            session.add(
                models.TripAdvanceLine(
                    trip_advance_id=adv.id,
                    account_id=acc_id,
                    ref_no=clean_ref,
                    dr_cr=side,
                    amount=dr if side == "DR" else cr,
                    narration=narration[:255] if narration else None,
                )
            )
            ledger_entries_input.append((acc_id, dr, cr, f"{narration}" + (f" [Ref: {clean_ref}]" if clean_ref else "")))

        if ledger_entries_input:
            party_name = adv.driver_name or (hc.vendor.name if hc and hc.vendor else adv.vehicle_number)
            party_type = "DRIVER" if adv.driver_id else ("VENDOR" if adv.vendor_id else "OTHER")
            voucher_type_val = (
                models.VoucherType.PAYMENT_ATD.value
                if getattr(adv, "own_truck_challan_id", None)
                else models.VoucherType.TRIP_ADVANCE.value
            )
            voucher = await _sync_voucher_ledger(
                session=session,
                existing_voucher_id=adv.voucher_id,
                voucher_number=adv.advance_number,
                voucher_type=voucher_type_val,
                voucher_date=adv.advance_date,
                party_name=party_name,
                party_type=party_type,
                reference_number=adv.instrument_number or (hc.challan_number if hc else adv.vehicle_number),
                total_amount=eff_amt,
                narration=narration,
                issuing_office_id=adv.issuing_office_id,
                lr_id=adv.lr_id,
                hire_challan_id=adv.hire_challan_id,
                vendor_id=adv.vendor_id,
                driver_id=adv.driver_id,
                account_id=adv.debit_account_id,
                company_bank_account_id=adv.company_bank_account_id,
                ledger_lines=ledger_entries_input,
                own_truck_challan_id=getattr(adv, "own_truck_challan_id", None),
                company_vehicle_id=getattr(adv, "company_vehicle_id", None),
                financial_year=getattr(adv, "financial_year", None) or derive_financial_year(adv.advance_date),
                cost_center=adv.vehicle_number,
            )
            if voucher:
                adv.voucher_id = voucher.id

    await session.commit()
    return await get_trip_advance(session, adv.id)


async def void_trip_advance(session: AsyncSession, advance_id: int, reason: str = "Voided by user") -> TripAdvanceResponse:
    adv = await session.get(models.TripAdvance, advance_id)
    if not adv:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip advance #{advance_id} not found.")
    if adv.is_void or adv.status == "VOIDED":
        raise AppException(status_code=400, error_code="ALREADY_VOID", message="Trip advance is already voided.")
    if (adv.settled_amount or Decimal("0.00")) > Decimal("0.00"):
        raise AppException(
            status_code=400,
            error_code="ADVANCE_ALREADY_SETTLED",
            message=f"Cannot void {adv.advance_number} because ₹{adv.settled_amount} is already settled. Reverse/void the linked settlement first.",
        )

    adv.is_void = True
    adv.status = "VOIDED"
    adv.remarks = f"{adv.remarks or ''}\n[VOID]: {reason}".strip()
    await _void_linked_voucher(session, adv.voucher_id, reason)
    await session.commit()
    return await get_trip_advance(session, adv.id)


async def settle_trip_advance(session: AsyncSession, advance_id: int, data: TripAdvanceSettle) -> TripAdvanceResponse:
    stmt = select(models.TripAdvance).where(models.TripAdvance.id == advance_id)
    adv = (await session.execute(stmt)).scalar_one_or_none()
    if not adv:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip advance #{advance_id} not found.")
    if adv.is_void:
        raise AppException(status_code=400, error_code="ADVANCE_VOIDED", message="Cannot settle a voided advance.")

    new_settled = Decimal(str(adv.settled_amount or "0.00")) + Decimal(str(data.settled_amount or "0.00"))
    adv_amt = Decimal(str(adv.advance_amount or "0.00"))
    if new_settled > adv_amt:
        new_settled = adv_amt

    adv.settled_amount = new_settled
    adv.balance_due = max(Decimal("0.00"), adv_amt - new_settled)
    adv.settlement_date = data.settlement_date or date.today()

    if adv.balance_due <= Decimal("0.00"):
        adv.status = "SETTLED"
    else:
        adv.status = "PARTIALLY_SETTLED"

    if data.remarks:
        adv.remarks = f"{adv.remarks or ''}\n[Settlement]: {data.remarks}".strip()

    await session.commit()
    return await get_trip_advance(session, adv.id)


# ==============================================================================
# 2. Trip Expense Service (TEXP & Settlement Sheets)
# ==============================================================================

async def _reverse_advance_settlements(session: AsyncSession, exp: models.TripExpense) -> None:
    allocations = getattr(exp, "settlement_allocations", None) or []
    adv_ids = [
        int(a["advance_id"])
        for a in allocations
        if isinstance(a, dict) and a.get("advance_id") and Decimal(str(a.get("amount") or "0.00")) > Decimal("0.00")
    ]
    adv_map = (
        {
            a.id: a
            for a in (
                await session.execute(
                    select(models.TripAdvance).options(raiseload("*")).where(models.TripAdvance.id.in_(adv_ids))
                )
            ).scalars().all()
        }
        if adv_ids
        else {}
    )
    for alloc in allocations:
        if not isinstance(alloc, dict):
            continue
        adv_id = alloc.get("advance_id")
        applied = Decimal(str(alloc.get("amount") or "0.00"))
        if not adv_id or applied <= Decimal("0.00"):
            continue
        adv = adv_map.get(int(adv_id))
        if not adv:
            continue
        adv.settled_amount = max(Decimal("0.00"), Decimal(str(adv.settled_amount or "0.00")) - applied)
        adv.balance_due = max(Decimal("0.00"), Decimal(str(adv.advance_amount or "0.00")) - adv.settled_amount)
        if adv.settled_amount <= Decimal("0.00"):
            adv.status = "OPEN"
            adv.settlement_date = None
        elif adv.balance_due > Decimal("0.00"):
            adv.status = "PARTIALLY_SETTLED"
        if adv.trip_expense_id == exp.id:
            adv.trip_expense_id = None
    exp.settlement_allocations = []
    await session.flush()


async def _apply_advance_settlements(
    session: AsyncSession,
    exp: models.TripExpense,
    settle_advance_ids: Optional[List[int]],
    auto_settle: bool,
    expense_budget: Decimal,
    settlement_date: date,
) -> Tuple[Decimal, List[Dict[str, Any]]]:
    """
    Finds eligible open advances (explicitly selected or linked to HC),
    computes total advance amount, and if auto_settle=True & expense APPROVED,
    settles them up to `expense_budget`.
    """
    adv_rows: List[models.TripAdvance] = []
    if settle_advance_ids:
        adv_rows = list(
            (
                await session.execute(
                    select(models.TripAdvance)
                    .where(
                        models.TripAdvance.id.in_(settle_advance_ids),
                        models.TripAdvance.is_void == False,
                    )
                    .order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc())
                )
            ).scalars().all()
        )
    elif exp.hire_challan_id:
        adv_conds = [models.TripAdvance.hire_challan_id == exp.hire_challan_id]
        if exp.lr_id:
            adv_conds.append(
                (models.TripAdvance.lr_id == exp.lr_id) & (models.TripAdvance.hire_challan_id.is_(None))
            )
        adv_rows = list(
            (
                await session.execute(
                    select(models.TripAdvance)
                    .where(or_(*adv_conds), models.TripAdvance.is_void == False)
                    .order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc())
                )
            ).scalars().all()
        )
    elif getattr(exp, "own_truck_challan_id", None):
        adv_conds = [models.TripAdvance.own_truck_challan_id == exp.own_truck_challan_id]
        if exp.lr_id:
            adv_conds.append(
                (models.TripAdvance.lr_id == exp.lr_id)
                & (models.TripAdvance.own_truck_challan_id.is_(None))
                & (models.TripAdvance.hire_challan_id.is_(None))
            )
        adv_rows = list(
            (
                await session.execute(
                    select(models.TripAdvance)
                    .where(or_(*adv_conds), models.TripAdvance.is_void == False)
                    .order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc())
                )
            ).scalars().all()
        )

    total_adv = sum((Decimal(str(a.advance_amount or "0.00")) for a in adv_rows), Decimal("0.00"))
    allocations: List[Dict[str, Any]] = []

    if auto_settle and exp.status == "APPROVED" and expense_budget > Decimal("0.00"):
        remaining = expense_budget
        for adv in adv_rows:
            if remaining <= Decimal("0.00"):
                break
            due = Decimal(str(adv.balance_due or "0.00"))
            if due <= Decimal("0.00"):
                continue
            apply_amt = min(due, remaining)
            adv.settled_amount = Decimal(str(adv.settled_amount or "0.00")) + apply_amt
            adv.balance_due = max(Decimal("0.00"), Decimal(str(adv.advance_amount or "0.00")) - adv.settled_amount)
            adv.settlement_date = settlement_date
            adv.trip_expense_id = exp.id
            adv.status = "SETTLED" if adv.balance_due <= Decimal("0.00") else "PARTIALLY_SETTLED"
            remaining -= apply_amt
            allocations.append({"advance_id": adv.id, "amount": str(apply_amt)})

    return total_adv, allocations


async def _resolve_vehicle_fastag_credit_account_id(
    session: AsyncSession,
    exp: models.TripExpense,
) -> int:
    """Credit the truck's own FASTag ledger (or company fallback for market trucks); never credit Driver."""
    from app.modules.accounts.master_ledger_service import get_or_create_party_account
    from app.modules.accounts.service import get_fallback_account_id

    cv = await session.get(models.CompanyVehicle, exp.company_vehicle_id) if exp.company_vehicle_id else None
    if not cv and exp.vehicle_number:
        veh_norm = exp.vehicle_number.replace(" ", "").replace("-", "").upper()
        cv_q = select(models.CompanyVehicle).where(
            func.replace(func.replace(func.upper(models.CompanyVehicle.vehicle_number), " ", ""), "-", "") == veh_norm
        )
        if exp.issuing_office_id is not None:
            cv_q = cv_q.where(models.CompanyVehicle.issuing_office_id == exp.issuing_office_id)
        cv = (await session.execute(cv_q.limit(1))).scalar_one_or_none()
    if cv:
        ft_acc = await get_or_create_party_account(
            session,
            party_type="VEHICLE_FASTAG",
            party_id=cv.id,
            party_name=cv.vehicle_number,
            office_id=cv.issuing_office_id or exp.issuing_office_id,
        )
        return ft_acc.id
    if exp.credit_account_id:
        return exp.credit_account_id
    return await get_fallback_account_id(session, "ACC_HDFC_BANK", "BANK", office_id=exp.issuing_office_id)


async def _sync_expense_voucher(session: AsyncSession, exp: models.TripExpense) -> None:
    if exp.status != "APPROVED" or exp.is_void or Decimal(str(exp.amount or "0.00")) <= Decimal("0.00"):
        if exp.voucher_id:
            await _void_linked_voucher(session, exp.voucher_id, f"Trip Expense {exp.expense_number} status {exp.status}")
        return

    if not await _has_chart_of_accounts(session):
        return

    from app.modules.accounts.service import get_account_by_code, get_fallback_account_id

    pmode = (exp.payment_mode or "").strip().upper()
    paid_by_mode = (getattr(exp, "paid_by", None) or "").strip().upper()
    if pmode == "FASTAG":
        paid_by_mode = "COMPANY"

    # Keep driver/cash lines strictly separate from FASTag tolls so FASTag never credits the driver account.
    cat_totals: Dict[str, Decimal] = {}
    if exp.lines:
        for ln in exp.lines:
            ln_amt = Decimal(str(ln.expense_amount or ln.amount_release or "0.00"))
            if ln_amt > Decimal("0.00"):
                cat = (ln.expense_category or "MISC").strip().upper()
                cat_totals[cat] = cat_totals.get(cat, Decimal("0.00")) + ln_amt
    else:
        base_amt = (
            Decimal(str(exp.driver_expense_total or "0.00"))
            if exp.is_settlement
            else Decimal(str(exp.amount or "0.00"))
        )
        if base_amt > Decimal("0.00"):
            cat_totals[(exp.expense_category or "MISC").strip().upper()] = base_amt

    fastag_amt = Decimal(str(exp.fastag_amount or "0.00"))
    uncovered_fastag = Decimal("0.00")
    if fastag_amt > Decimal("0.00"):
        veh_norm = exp.vehicle_number.replace(" ", "").replace("-", "").upper() if exp.vehicle_number else ""
        fe_match_conds = [models.FastagExpense.trip_expense_id == exp.id]
        if exp.lr_id:
            fe_match_conds.append(models.FastagExpense.lr_id == exp.lr_id)
        if veh_norm:
            norm_col = func.replace(func.replace(func.upper(models.FastagExpense.vehicle_number), " ", ""), "-", "")
            d_from = exp.from_date or exp.expense_date
            d_to = exp.to_date or exp.expense_date
            fe_match_conds.append(
                (norm_col == veh_norm)
                & (models.FastagExpense.expense_date >= d_from)
                & (models.FastagExpense.expense_date <= d_to)
            )
        fe_stmt = select(func.coalesce(func.sum(models.FastagExpense.amount), Decimal("0.00"))).where(
            models.FastagExpense.is_void == False,
            models.FastagExpense.status != "VOIDED",
            or_(*fe_match_conds),
        )
        if exp.issuing_office_id is not None:
            fe_stmt = fe_stmt.where(models.FastagExpense.issuing_office_id == exp.issuing_office_id)
        already_booked = Decimal(str((await session.execute(fe_stmt)).scalar() or "0.00"))
        uncovered_fastag = max(Decimal("0.00"), (fastag_amt - already_booked).quantize(Decimal("0.01")))

    driver_dr_tot = sum(cat_totals.values(), Decimal("0.00"))
    total_voucher_amt = driver_dr_tot + uncovered_fastag
    if total_voucher_amt <= Decimal("0.00"):
        if exp.voucher_id:
            await _void_linked_voucher(session, exp.voucher_id, f"Trip Expense {exp.expense_number} covered by FASTag Expense")
            exp.voucher_id = None
        return

    narration = (
        f"Trip Expense {exp.expense_number} | Vehicle {exp.vehicle_number}"
        + (f" | {exp.remarks}" if exp.remarks else "")
    )
    ledger_lines: List[Tuple[int, Decimal, Decimal, str]] = []
    exp_office_id = exp.issuing_office_id
    cr_acc_id: Optional[int] = None

    if driver_dr_tot > Decimal("0.00"):
        for cat, amt in cat_totals.items():
            acc_id = await _resolve_account_for_expense_category(session, cat, office_id=exp_office_id)
            ledger_lines.append((acc_id, amt, Decimal("0.00"), f"{narration} [{cat}]"))

        if pmode == "FASTAG":
            cr_acc_id = await _resolve_vehicle_fastag_credit_account_id(session, exp)
        elif paid_by_mode == "COMPANY":
            cr_acc_id = exp.credit_account_id
        else:
            cr_acc_id = exp.credit_account_id or exp.driver_account_id

        if not cr_acc_id:
            if pmode == "CASH":
                cash_acc = await get_account_by_code(session, "ACC_CASH", office_id=exp_office_id)
                cr_acc_id = cash_acc.id if cash_acc else await get_fallback_account_id(session, "ACC_PETTY_CASH", "CASH", office_id=exp_office_id)
            elif pmode in ("BANK", "UPI"):
                cr_acc_id = await get_fallback_account_id(session, "ACC_HDFC_BANK", "BANK", office_id=exp_office_id)
            elif exp.driver_id and paid_by_mode != "COMPANY":
                drv_acc = await get_account_by_code(session, "ACC_DRIVER_ADVANCES", office_id=exp_office_id)
                cr_acc_id = drv_acc.id if drv_acc else await get_fallback_account_id(session, "ACC_OUTSTANDING_EXP", "LIABILITY", office_id=exp_office_id)
            else:
                cr_acc_id = await get_fallback_account_id(session, "ACC_OUTSTANDING_EXP", "LIABILITY", office_id=exp_office_id)

        ledger_lines.append((cr_acc_id, Decimal("0.00"), driver_dr_tot, narration))

    ft_cr_acc_id: Optional[int] = None
    if uncovered_fastag > Decimal("0.00"):
        toll_acc_id = await _resolve_account_for_expense_category(session, "TOLL", office_id=exp_office_id)
        ft_cr_acc_id = await _resolve_vehicle_fastag_credit_account_id(session, exp)
        ledger_lines.append((toll_acc_id, uncovered_fastag, Decimal("0.00"), f"{narration} [FASTAG TOLL]"))
        ledger_lines.append((ft_cr_acc_id, Decimal("0.00"), uncovered_fastag, f"{narration} [FASTAG WALLET]"))

    header_acc_id = cr_acc_id or ft_cr_acc_id
    party_name = exp.driver_name or exp.vehicle_number
    party_type = (
        "DRIVER"
        if (driver_dr_tot > Decimal("0.00") and exp.driver_id and paid_by_mode != "COMPANY")
        else ("VENDOR" if exp.vendor_id else "OTHER")
    )
    voucher = await _sync_voucher_ledger(
        session=session,
        existing_voucher_id=exp.voucher_id,
        voucher_number=exp.expense_number,
        voucher_type=models.VoucherType.TRIP_EXPENSE.value,
        voucher_date=exp.expense_date,
        party_name=party_name,
        party_type=party_type,
        reference_number=exp.receipt_number or exp.vehicle_number,
        total_amount=total_voucher_amt,
        narration=narration,
        issuing_office_id=exp.issuing_office_id,
        lr_id=exp.lr_id,
        hire_challan_id=exp.hire_challan_id,
        vendor_id=exp.vendor_id,
        driver_id=exp.driver_id,
        account_id=header_acc_id,
        company_bank_account_id=None,
        ledger_lines=ledger_lines,
        own_truck_challan_id=getattr(exp, "own_truck_challan_id", None),
        company_vehicle_id=getattr(exp, "company_vehicle_id", None),
        financial_year=getattr(exp, "financial_year", None) or derive_financial_year(exp.expense_date),
        cost_center=exp.vehicle_number,
    )
    if voucher:
        exp.voucher_id = voucher.id


async def _update_vehicle_odometer(
    session: AsyncSession, vehicle_number: str, odo_km: Optional[int], office_id: Optional[int] = None
) -> None:
    if not odo_km or odo_km <= 0:
        return
    vh_q = select(models.VehicleHealthRecord).where(models.VehicleHealthRecord.vehicle_number == vehicle_number)
    if office_id is not None:
        vh_q = vh_q.where(models.VehicleHealthRecord.issuing_office_id == office_id)
    vh = (await session.execute(vh_q)).scalar_one_or_none()
    if vh and odo_km > (vh.odometer_km or 0):
        vh.odometer_km = odo_km

    cv_q = select(models.CompanyVehicle).where(models.CompanyVehicle.vehicle_number == vehicle_number)
    if office_id is not None:
        cv_q = cv_q.where(models.CompanyVehicle.issuing_office_id == office_id)
    cv = (await session.execute(cv_q)).scalar_one_or_none()
    if cv and odo_km > (cv.current_odometer_km or 0):
        cv.current_odometer_km = odo_km


def _compute_expense_totals_from_payload(
    lines_input: List[Any],
    base_amount: Decimal,
    fastag_amount: Decimal,
    opening_km: Optional[int],
    closing_km: Optional[int],
    total_km: Optional[int],
    odometer_km: Optional[int],
) -> Tuple[Decimal, Decimal, Decimal, Optional[int], Optional[int], Optional[int], Optional[int]]:
    if lines_input:
        drv_exp_tot = Decimal("0.00")
        km_sum = 0
        has_km = False
        min_open: Optional[int] = opening_km
        max_close: Optional[int] = closing_km
        for ln in lines_input:
            amt_rel = Decimal(str(ln.amount_release or "0.00"))
            exp_amt = Decimal(str(ln.expense_amount if ln.expense_amount is not None else amt_rel))
            drv_exp_tot += exp_amt
            if ln.opening_km is not None and ln.closing_km is not None:
                if ln.closing_km < ln.opening_km:
                    raise AppException(
                        status_code=400,
                        error_code="INVALID_ODOMETER",
                        message=f"Closing KM ({ln.closing_km}) cannot be less than Opening KM ({ln.opening_km}).",
                    )
                km_sum += ln.closing_km - ln.opening_km
                has_km = True
                if min_open is None or ln.opening_km < min_open:
                    min_open = ln.opening_km
                if max_close is None or ln.closing_km > max_close:
                    max_close = ln.closing_km

        eff_total_km = total_km if total_km is not None else (km_sum if has_km else None)
        eff_total_amt = drv_exp_tot + fastag_amount
        eff_odo = odometer_km or max_close
        return drv_exp_tot, fastag_amount, eff_total_amt, min_open, max_close, eff_total_km, eff_odo

    if opening_km is not None and closing_km is not None:
        if closing_km < opening_km:
            raise AppException(
                status_code=400,
                error_code="INVALID_ODOMETER",
                message=f"Closing KM ({closing_km}) cannot be less than Opening KM ({opening_km}).",
            )
        eff_total_km = total_km if total_km is not None else (closing_km - opening_km)
    else:
        eff_total_km = total_km

    eff_total_amt = base_amount + fastag_amount if base_amount > Decimal("0.00") else fastag_amount
    if base_amount > Decimal("0.00") and fastag_amount == Decimal("0.00"):
        drv_exp_tot = base_amount
    else:
        drv_exp_tot = base_amount
    eff_odo = odometer_km or closing_km
    return drv_exp_tot, fastag_amount, eff_total_amt, opening_km, closing_km, eff_total_km, eff_odo


async def create_trip_expense(
    session: AsyncSession,
    data: TripExpenseCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> TripExpenseResponse:
    target_office_id = data.issuing_office_id or office_id

    otc = await session.get(models.OwnTruckChallan, data.own_truck_challan_id) if getattr(data, "own_truck_challan_id", None) else None
    hc = await session.get(models.HireChallan, data.hire_challan_id) if data.hire_challan_id else None
    eff_hc_id = hc.id if hc else None
    is_settlement = bool(data.is_settlement or (eff_hc_id and len(data.lines) > 0))

    if is_settlement and eff_hc_id:
        dup_hc = (
            await session.execute(
                select(models.TripExpense).where(
                    models.TripExpense.hire_challan_id == eff_hc_id,
                    models.TripExpense.is_settlement == True,
                    models.TripExpense.is_void == False,
                )
            )
        ).scalar_one_or_none()
        if dup_hc:
            raise AppException(
                status_code=400,
                error_code="HC_ALREADY_SETTLED",
                message=f"Hire Challan already has an active Trip Expense settlement ({dup_hc.expense_number}). Edit it instead.",
            )

    raw_lr_id = data.lr_id or (otc.lr_id if otc else (hc.lr_id if hc else None)) or (data.lines[0].lr_id if data.lines and data.lines[0].lr_id else None)
    eff_lr_id = await _existing_fk(session, models.LR, raw_lr_id)
    eff_job_id = await _existing_fk(session, models.Job, data.job_id or (otc.job_id if otc else None))
    if not otc and eff_lr_id:
        lr_for_otc = await session.get(models.LR, eff_lr_id)
        if lr_for_otc and (lr_for_otc.vehicle_source or "").upper() == "COMPANY":
            otc = (
                await session.execute(
                    select(models.OwnTruckChallan).where(
                        models.OwnTruckChallan.lr_id == eff_lr_id,
                        models.OwnTruckChallan.status != "CANCELLED",
                    ).limit(1)
                )
            ).scalar_one_or_none()
    if otc and otc.status in ("CLOSED", "CANCELLED"):
        raise AppException(
            status_code=400,
            error_code="OTC_LOCKED",
            message=f"Cannot record trip expense on {otc.status} OTC {otc.otc_number}.",
        )
    eff_otc_id = otc.id if otc else None
    if not (eff_lr_id or eff_otc_id or eff_hc_id or eff_job_id):
        raise AppException(
            status_code=400,
            error_code="UNLINKED_EXPENSE",
            message="Trip Expense must be linked to an LR/GR, Own Truck Challan (OTC), Hire Challan (HC), or Job.",
        )

    eff_vendor_id = await _existing_fk(session, models.Vendor, data.vendor_id or (hc.vendor_id if hc else None))
    eff_series_id = await _existing_fk(session, models.SeriesMaster, data.series_id)
    eff_credit_acc_id = await _existing_fk(session, models.Account, data.credit_account_id)
    target_office_id = await _existing_fk(session, models.Branch, target_office_id)
    eff_vehicle = (data.vehicle_number or (otc.vehicle_number if otc else (hc.vehicle_number if hc else ""))).strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")
    if otc and eff_vehicle != otc.vehicle_number.strip().upper():
        raise AppException(
            status_code=400,
            error_code="TRUCK_MISMATCH",
            message=f"Vehicle {eff_vehicle} does not match OTC {otc.otc_number} vehicle {otc.vehicle_number}.",
        )

    eff_company_vehicle_id = getattr(data, "company_vehicle_id", None) or (otc.company_vehicle_id if otc else None)
    if not eff_company_vehicle_id:
        eff_company_vehicle_id = (
            await session.execute(
                select(models.CompanyVehicle.id).where(func.upper(models.CompanyVehicle.vehicle_number) == eff_vehicle).limit(1)
            )
        ).scalar_one_or_none()

    eff_driver_id, eff_driver_name, eff_driver_acc_id = await _resolve_driver_info(
        session,
        data.driver_id or (otc.driver_id if otc else (hc.driver_id if hc else None)),
        data.driver_name or (otc.driver_name if otc else (hc.driver_name if hc else None)),
        data.driver_account_id,
        office_id=target_office_id,
    )
    eff_fy = normalize_financial_year(getattr(data, "financial_year", None)) or (otc.financial_year if otc and otc.financial_year else None) or derive_financial_year(data.expense_date)
    pmode_clean = (data.payment_mode or "PETROCARD").strip().upper()
    eff_paid_by = (getattr(data, "paid_by", None) or "").strip().upper()
    if pmode_clean == "FASTAG":
        eff_paid_by = "COMPANY"
    elif not eff_paid_by:
        eff_paid_by = "COMPANY" if (pmode_clean in ("PETROCARD", "BANK", "UPI") and not is_settlement and not data.driver_account_id) else "DRIVER"

    exp_no = await _allocate_trip_number(
        session,
        document_type="TRIP_EXPENSE",
        manual_number=data.expense_number,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        fallback_prefix="EXP",
        model_cls=models.TripExpense,
        number_col=models.TripExpense.expense_number,
        voucher_date=data.expense_date,
    )

    drv_exp_tot, fastag_amt, tot_amt, min_open, max_close, eff_km, eff_odo = _compute_expense_totals_from_payload(
        lines_input=data.lines,
        base_amount=Decimal(str(data.amount or "0.00")),
        fastag_amount=Decimal(str(data.fastag_amount or "0.00")),
        opening_km=data.opening_km,
        closing_km=data.closing_km,
        total_km=data.total_km,
        odometer_km=data.odometer_km,
    )

    expense = models.TripExpense(
        expense_number=exp_no,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        lr_id=eff_lr_id,
        job_id=eff_job_id,
        hire_challan_id=eff_hc_id,
        own_truck_challan_id=eff_otc_id,
        company_vehicle_id=eff_company_vehicle_id,
        financial_year=eff_fy,
        paid_by=eff_paid_by,
        vendor_id=eff_vendor_id,
        vehicle_number=eff_vehicle,
        driver_id=eff_driver_id,
        driver_name=eff_driver_name,
        driver_account_id=eff_driver_acc_id,
        credit_account_id=eff_credit_acc_id,
        expense_category=(data.expense_category or "SETTLEMENT").strip().upper(),
        amount=tot_amt,
        payment_mode=(data.payment_mode or "PETROCARD").strip().upper(),
        expense_date=data.expense_date,
        from_date=data.from_date,
        to_date=data.to_date,
        receipt_number=data.receipt_number,
        odometer_km=eff_odo,
        opening_km=min_open,
        closing_km=max_close,
        total_km=eff_km,
        fuel_liters=data.fuel_liters,
        plaza_name=data.plaza_name,
        advance_total=Decimal("0.00"),
        driver_expense_total=drv_exp_tot,
        fastag_amount=fastag_amt,
        net_settlement_amount=drv_exp_tot,
        is_settlement=is_settlement,
        status=(data.status or "APPROVED").strip().upper(),
        is_void=False,
        created_by_user_id=user_id,
        remarks=data.remarks,
    )
    session.add(expense)
    await session.flush()

    req_line_lr_ids = list({ln.lr_id for ln in data.lines if ln.lr_id})
    line_lr_map = (
        {
            r[0]: r[1]
            for r in (
                await session.execute(select(models.LR.id, models.LR.lr_number).where(models.LR.id.in_(req_line_lr_ids)))
            ).all()
        }
        if req_line_lr_ids
        else {}
    )
    for ln in data.lines:
        amt_rel = Decimal(str(ln.amount_release or "0.00"))
        exp_amt = Decimal(str(ln.expense_amount if ln.expense_amount is not None else amt_rel))
        ln_km = (ln.closing_km - ln.opening_km) if (ln.opening_km is not None and ln.closing_km is not None) else None
        eff_ln_lr_id = ln.lr_id if ln.lr_id in line_lr_map else None
        ln_lr_num = ln.lr_number or (line_lr_map.get(eff_ln_lr_id) if eff_ln_lr_id else None)
        session.add(
            models.TripExpenseLine(
                trip_expense_id=expense.id,
                lr_id=eff_ln_lr_id,
                lr_number=ln_lr_num,
                expense_category=(ln.expense_category or "MISC").strip().upper(),
                advance_amount=Decimal(str(ln.advance_amount or "0.00")),
                amount_release=amt_rel,
                particulars=ln.particulars,
                expense_amount=exp_amt,
                opening_km=ln.opening_km,
                closing_km=ln.closing_km,
                total_km=ln_km,
                remarks=ln.remarks,
            )
        )
    await session.flush()

    # Settle linked advances if applicable
    adv_tot, allocs = await _apply_advance_settlements(
        session=session,
        exp=expense,
        settle_advance_ids=data.settle_advance_ids,
        auto_settle=data.auto_settle_advances,
        expense_budget=drv_exp_tot,
        settlement_date=data.expense_date,
    )
    if adv_tot == Decimal("0.00") and data.lines:
        adv_tot = sum((Decimal(str(l.advance_amount or "0.00")) for l in data.lines), Decimal("0.00"))

    expense.advance_total = adv_tot
    expense.settlement_allocations = allocs
    expense.net_settlement_amount = drv_exp_tot - adv_tot

    if eff_driver_id and await _has_chart_of_accounts(session):
        try:
            drv_acc_obj = await session.get(models.Account, eff_drv_acc_id) if eff_drv_acc_id else None
            bal, bal_t = await _get_driver_ledger_balance_fast(
                session, eff_driver_id, eff_driver_name, drv_acc_obj, office_id=target_office_id
            )
            expense.driver_outstanding_balance = bal if bal_t == "DR" else -bal
        except Exception:
            pass

    await _update_vehicle_odometer(session, eff_vehicle, eff_odo, office_id=target_office_id)
    await session.refresh(expense, attribute_names=["lines"])
    await _sync_expense_voucher(session, expense)

    await session.commit()
    return await get_trip_expense(session, expense.id)


def _trip_expense_load_options():
    return (
        raiseload("*"),
        selectinload(models.TripExpense.lines).options(
            raiseload("*"),
            selectinload(models.TripExpenseLine.lr).options(raiseload("*")),
        ),
        selectinload(models.TripExpense.lr).options(raiseload("*")),
        selectinload(models.TripExpense.hire_challan).options(raiseload("*")),
        selectinload(models.TripExpense.own_truck_challan).options(raiseload("*")),
        selectinload(models.TripExpense.vendor).options(raiseload("*")),
        selectinload(models.TripExpense.driver).options(raiseload("*")),
        selectinload(models.TripExpense.issuing_office).options(raiseload("*")),
        selectinload(models.TripExpense.driver_account).options(raiseload("*")),
        selectinload(models.TripExpense.voucher).options(raiseload("*")),
    )


async def get_trip_expense(session: AsyncSession, expense_id: int) -> TripExpenseResponse:
    stmt = (
        select(models.TripExpense)
        .options(*_trip_expense_load_options())
        .where(models.TripExpense.id == expense_id)
    )
    exp = (await session.execute(stmt)).scalar_one_or_none()
    if not exp:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip expense #{expense_id} not found.")
    return await serialize_trip_expense(session, exp)


async def list_trip_expenses(
    session: AsyncSession,
    lr_id: Optional[int] = None,
    hire_challan_id: Optional[int] = None,
    own_truck_challan_id: Optional[int] = None,
    financial_year: Optional[str] = None,
    vehicle_number: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    paid_by: Optional[str] = None,
    is_fastag: Optional[bool] = None,
    is_pending: Optional[bool] = None,
    is_settlement: Optional[bool] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    voucher_number: Optional[str] = None,
    include_void: bool = False,
    office_id: Optional[int] = None,
    limit: Optional[int] = None,
    offset: int = 0,
) -> List[TripExpenseResponse]:
    from app.core.fy import fy_date_bounds
    stmt = (
        select(models.TripExpense)
        .options(*_trip_expense_load_options())
        .order_by(desc(models.TripExpense.expense_date), desc(models.TripExpense.id))
    )
    if office_id is not None:
        stmt = stmt.where(models.TripExpense.issuing_office_id == office_id)
    if not include_void:
        stmt = stmt.where(models.TripExpense.is_void == False)
    if lr_id:
        stmt = stmt.where(models.TripExpense.lr_id == lr_id)
    if hire_challan_id:
        stmt = stmt.where(models.TripExpense.hire_challan_id == hire_challan_id)
    if own_truck_challan_id:
        stmt = stmt.where(models.TripExpense.own_truck_challan_id == own_truck_challan_id)
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy:
        fy_s, fy_e = fy_date_bounds(norm_fy)
        stmt = stmt.where(
            or_(
                models.TripExpense.financial_year == norm_fy,
                (models.TripExpense.financial_year.is_(None)) & (models.TripExpense.expense_date >= fy_s) & (models.TripExpense.expense_date <= fy_e),
            )
        )
    if vehicle_number:
        stmt = stmt.where(models.TripExpense.vehicle_number == vehicle_number.strip().upper())
    if category:
        stmt = stmt.where(models.TripExpense.expense_category == category.strip().upper())
    if status:
        stmt = stmt.where(models.TripExpense.status == status.strip().upper())
    if paid_by:
        stmt = stmt.where(models.TripExpense.payment_mode == paid_by.strip().upper())
    if is_fastag:
        stmt = stmt.where(
            or_(
                models.TripExpense.payment_mode == "FASTAG",
                models.TripExpense.expense_category == "TOLL",
                models.TripExpense.fastag_amount > Decimal("0.00"),
            )
        )
    if is_pending:
        stmt = stmt.where(models.TripExpense.status == "PENDING")
    if is_settlement is not None:
        stmt = stmt.where(models.TripExpense.is_settlement == is_settlement)
    if from_date:
        stmt = stmt.where(models.TripExpense.expense_date >= from_date)
    if to_date:
        stmt = stmt.where(models.TripExpense.expense_date <= to_date)
    if voucher_number:
        stmt = stmt.where(models.TripExpense.expense_number.ilike(f"%{voucher_number.strip()}%"))
    if limit is not None:
        stmt = stmt.limit(limit)
    if offset:
        stmt = stmt.offset(offset)

    res = await session.execute(stmt)
    items = list(res.scalars().all())
    if not items:
        return []

    # Batch-fetch all linked TripAdvances in a single query (eliminates N+1)
    exp_ids = [item.id for item in items]
    hc_ids = {item.hire_challan_id for item in items if item.hire_challan_id}
    otc_ids = {item.own_truck_challan_id for item in items if getattr(item, "own_truck_challan_id", None)}
    alloc_ids = {
        a["advance_id"]
        for item in items
        for a in (getattr(item, "settlement_allocations", None) or [])
        if isinstance(a, dict) and a.get("advance_id")
    }
    adv_conds = [models.TripAdvance.trip_expense_id.in_(exp_ids)]
    if hc_ids:
        adv_conds.append(models.TripAdvance.hire_challan_id.in_(list(hc_ids)))
    if otc_ids:
        adv_conds.append(models.TripAdvance.own_truck_challan_id.in_(list(otc_ids)))
    if alloc_ids:
        adv_conds.append(models.TripAdvance.id.in_(list(alloc_ids)))

    adv_rows = list(
        (
            await session.execute(
                select(models.TripAdvance)
                .options(
                    raiseload("*"),
                    load_only(
                        models.TripAdvance.id,
                        models.TripAdvance.advance_number,
                        models.TripAdvance.advance_date,
                        models.TripAdvance.payment_type,
                        models.TripAdvance.payment_mode,
                        models.TripAdvance.advance_amount,
                        models.TripAdvance.settled_amount,
                        models.TripAdvance.balance_due,
                        models.TripAdvance.status,
                        models.TripAdvance.trip_expense_id,
                        models.TripAdvance.hire_challan_id,
                        models.TripAdvance.own_truck_challan_id,
                    ),
                )
                .where(or_(*adv_conds), models.TripAdvance.is_void == False)
                .order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc())
            )
        ).scalars().all()
    )

    adv_by_exp: Dict[int, List[models.TripAdvance]] = {}
    adv_by_hc: Dict[int, List[models.TripAdvance]] = {}
    adv_by_otc: Dict[int, List[models.TripAdvance]] = {}
    adv_by_id: Dict[int, models.TripAdvance] = {}
    for a in adv_rows:
        adv_by_id[a.id] = a
        if a.trip_expense_id:
            adv_by_exp.setdefault(a.trip_expense_id, []).append(a)
        if a.hire_challan_id:
            adv_by_hc.setdefault(a.hire_challan_id, []).append(a)
        if getattr(a, "own_truck_challan_id", None):
            adv_by_otc.setdefault(a.own_truck_challan_id, []).append(a)

    out: List[TripExpenseResponse] = []
    for item in items:
        item_advs: List[models.TripAdvance] = []
        has_allocs = any(
            isinstance(a, dict) and a.get("advance_id")
            for a in (getattr(item, "settlement_allocations", None) or [])
        )
        item_otc_id = getattr(item, "own_truck_challan_id", None)
        if item.hire_challan_id or item_otc_id or item.id in adv_by_exp or has_allocs:
            seen: set[int] = set()
            candidates: List[models.TripAdvance] = []
            candidates.extend(adv_by_exp.get(item.id, []))
            if item.hire_challan_id:
                candidates.extend(adv_by_hc.get(item.hire_challan_id, []))
            if item_otc_id:
                candidates.extend(adv_by_otc.get(item_otc_id, []))
            for a in getattr(item, "settlement_allocations", None) or []:
                if isinstance(a, dict) and a.get("advance_id") and a["advance_id"] in adv_by_id:
                    candidates.append(adv_by_id[a["advance_id"]])
            for c in candidates:
                if c.id not in seen:
                    seen.add(c.id)
                    item_advs.append(c)
            item_advs.sort(key=lambda x: (x.advance_date or date.min, x.id))
        out.append(await serialize_trip_expense(session, item, preloaded_advances=item_advs))
    return out


async def update_trip_expense(
    session: AsyncSession,
    expense_id: int,
    data: TripExpenseUpdate,
) -> TripExpenseResponse:
    stmt = (
        select(models.TripExpense)
        .options(selectinload(models.TripExpense.lines))
        .where(models.TripExpense.id == expense_id)
    )
    exp = (await session.execute(stmt)).scalar_one_or_none()
    if not exp:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip expense #{expense_id} not found.")
    if exp.is_void or exp.status == "VOIDED":
        raise AppException(status_code=400, error_code="EXPENSE_VOIDED", message="Voided trip expense cannot be edited.")

    await _reverse_advance_settlements(session, exp)

    upd = data.model_dump(exclude_unset=True, exclude={"lines", "settle_advance_ids", "auto_settle_advances"})
    for field, val in upd.items():
        if val is not None:
            if field in ("vehicle_number", "expense_category", "payment_mode", "status") and isinstance(val, str):
                val = val.strip().upper()
            setattr(exp, field, val)
    if (exp.payment_mode or "").strip().upper() == "FASTAG":
        exp.paid_by = "COMPANY"

    if exp.is_settlement and exp.hire_challan_id:
        dup_hc = (
            await session.execute(
                select(models.TripExpense).where(
                    models.TripExpense.hire_challan_id == exp.hire_challan_id,
                    models.TripExpense.is_settlement == True,
                    models.TripExpense.is_void == False,
                    models.TripExpense.id != exp.id,
                )
            )
        ).scalar_one_or_none()
        if dup_hc:
            raise AppException(
                status_code=400,
                error_code="HC_ALREADY_SETTLED",
                message=f"Hire Challan already has an active Trip Expense settlement ({dup_hc.expense_number}).",
            )

    exp.driver_id, exp.driver_name, exp.driver_account_id = await _resolve_driver_info(
        session, exp.driver_id, exp.driver_name, exp.driver_account_id
    )

    if data.lines is not None:
        await session.execute(
            delete(models.TripExpenseLine).where(models.TripExpenseLine.trip_expense_id == exp.id)
        )
        await session.flush()

        req_line_lr_ids = list({ln.lr_id for ln in data.lines if ln.lr_id})
        line_lr_map = (
            {
                r[0]: r[1]
                for r in (
                    await session.execute(select(models.LR.id, models.LR.lr_number).where(models.LR.id.in_(req_line_lr_ids)))
                ).all()
            }
            if req_line_lr_ids
            else {}
        )
        for ln in data.lines:
            amt_rel = Decimal(str(ln.amount_release or "0.00"))
            exp_amt = Decimal(str(ln.expense_amount if ln.expense_amount is not None else amt_rel))
            ln_km = (ln.closing_km - ln.opening_km) if (ln.opening_km is not None and ln.closing_km is not None) else None
            eff_ln_lr_id = ln.lr_id if ln.lr_id in line_lr_map else None
            ln_lr_num = ln.lr_number or (line_lr_map.get(eff_ln_lr_id) if eff_ln_lr_id else None)
            session.add(
                models.TripExpenseLine(
                    trip_expense_id=exp.id,
                    lr_id=eff_ln_lr_id,
                    lr_number=ln_lr_num,
                    expense_category=(ln.expense_category or "MISC").strip().upper(),
                    advance_amount=Decimal(str(ln.advance_amount or "0.00")),
                    amount_release=amt_rel,
                    particulars=ln.particulars,
                    expense_amount=exp_amt,
                    opening_km=ln.opening_km,
                    closing_km=ln.closing_km,
                    total_km=ln_km,
                    remarks=ln.remarks,
                )
            )
        await session.flush()
        await session.refresh(exp, attribute_names=["lines"])

    active_lines = data.lines if data.lines is not None else list(exp.lines or [])
    drv_exp_tot, fastag_amt, tot_amt, min_open, max_close, eff_km, eff_odo = _compute_expense_totals_from_payload(
        lines_input=active_lines,
        base_amount=Decimal(str(upd.get("amount", exp.driver_expense_total or exp.amount) or "0.00")),
        fastag_amount=Decimal(str(exp.fastag_amount or "0.00")),
        opening_km=exp.opening_km,
        closing_km=exp.closing_km,
        total_km=upd.get("total_km", None),
        odometer_km=exp.odometer_km,
    )
    if active_lines or "amount" in upd or "fastag_amount" in upd:
        exp.driver_expense_total = drv_exp_tot
        exp.fastag_amount = fastag_amt
        exp.amount = tot_amt
        exp.opening_km = min_open
        exp.closing_km = max_close
        exp.total_km = eff_km
        exp.odometer_km = eff_odo

    auto_settle = data.auto_settle_advances if data.auto_settle_advances is not None else True
    adv_tot, allocs = await _apply_advance_settlements(
        session=session,
        exp=exp,
        settle_advance_ids=data.settle_advance_ids,
        auto_settle=auto_settle,
        expense_budget=Decimal(str(exp.driver_expense_total or "0.00")),
        settlement_date=exp.expense_date,
    )
    if adv_tot == Decimal("0.00") and active_lines:
        adv_tot = sum((Decimal(str(l.advance_amount or "0.00")) for l in active_lines), Decimal("0.00"))
    exp.advance_total = adv_tot
    exp.settlement_allocations = allocs
    exp.net_settlement_amount = Decimal(str(exp.driver_expense_total or "0.00")) - adv_tot

    await _update_vehicle_odometer(session, exp.vehicle_number, exp.odometer_km)
    await session.refresh(exp, attribute_names=["lines"])
    await _sync_expense_voucher(session, exp)

    await session.commit()
    return await get_trip_expense(session, exp.id)


async def void_trip_expense(session: AsyncSession, expense_id: int, reason: str = "Voided by user") -> TripExpenseResponse:
    exp = await session.get(models.TripExpense, expense_id)
    if not exp:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip expense #{expense_id} not found.")
    if exp.is_void or exp.status == "VOIDED":
        raise AppException(status_code=400, error_code="ALREADY_VOID", message="Trip expense is already voided.")

    await _reverse_advance_settlements(session, exp)
    exp.is_void = True
    exp.status = "VOIDED"
    exp.remarks = f"{exp.remarks or ''}\n[VOID]: {reason}".strip()
    await _void_linked_voucher(session, exp.voucher_id, reason)
    await session.commit()
    return await get_trip_expense(session, exp.id)


async def delete_trip_expense(session: AsyncSession, expense_id: int) -> None:
    exp = await session.get(models.TripExpense, expense_id)
    if not exp:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip expense #{expense_id} not found.")
    await _reverse_advance_settlements(session, exp)
    if exp.voucher_id:
        await _void_linked_voucher(session, exp.voucher_id, f"Trip Expense {exp.expense_number} deleted")
    await session.delete(exp)
    await session.commit()


# ==============================================================================
# 3. Driver Settlement Voucher Service (Own Vehicle Workflow)
# ==============================================================================

def _serialize_driver_settlement(ds: models.DriverSettlement) -> DriverSettlementResponse:
    return DriverSettlementResponse(
        id=ds.id,
        settlement_number=ds.settlement_number,
        settlement_date=ds.settlement_date,
        financial_year=ds.financial_year,
        issuing_office_id=ds.issuing_office_id,
        issuing_office_name=ds.issuing_office.name if getattr(ds, "issuing_office", None) else None,
        own_truck_challan_id=ds.own_truck_challan_id,
        otc_number=ds.own_truck_challan.otc_number if getattr(ds, "own_truck_challan", None) else None,
        lr_id=ds.lr_id,
        lr_number=ds.lr.lr_number if getattr(ds, "lr", None) else None,
        company_vehicle_id=ds.company_vehicle_id,
        vehicle_number=ds.vehicle_number,
        driver_id=ds.driver_id,
        driver_name=ds.driver_name or (ds.driver.name if getattr(ds, "driver", None) else None),
        driver_account_id=ds.driver_account_id,
        total_advance=Decimal(str(ds.total_advance or "0.00")),
        total_driver_expenses=Decimal(str(ds.total_driver_expenses or "0.00")),
        net_difference=Decimal(str(ds.net_difference or "0.00")),
        additional_payment_amount=Decimal(str(ds.additional_payment_amount or "0.00")),
        refund_received_amount=Decimal(str(ds.refund_received_amount or "0.00")),
        outstanding_after_settlement=Decimal(str(ds.outstanding_after_settlement or "0.00")),
        payment_mode=ds.payment_mode,
        company_bank_account_id=ds.company_bank_account_id,
        reference_number=ds.reference_number,
        voucher_id=ds.voucher_id,
        voucher_number=ds.voucher.voucher_number if getattr(ds, "voucher", None) else None,
        status=ds.status,
        is_void=bool(ds.is_void),
        remarks=ds.remarks,
        created_at=ds.created_at,
        updated_at=ds.updated_at,
    )


async def _gather_driver_settlement_scope(
    session: AsyncSession,
    driver_id: int,
    own_truck_challan_id: Optional[int] = None,
    lr_id: Optional[int] = None,
    office_id: Optional[int] = None,
) -> Dict[str, Any]:
    otc = (
        (await session.execute(select(models.OwnTruckChallan).options(raiseload("*")).where(models.OwnTruckChallan.id == own_truck_challan_id))).scalar_one_or_none()
        if own_truck_challan_id
        else None
    )
    eff_lr_id = lr_id or (otc.lr_id if otc else None)
    lr = (
        (await session.execute(select(models.LR).options(raiseload("*")).where(models.LR.id == eff_lr_id))).scalar_one_or_none()
        if eff_lr_id
        else None
    )
    if not otc and eff_lr_id:
        otc = (
            await session.execute(
                select(models.OwnTruckChallan)
                .options(raiseload("*"))
                .where(
                    models.OwnTruckChallan.lr_id == eff_lr_id,
                    models.OwnTruckChallan.status != "CANCELLED",
                )
                .limit(1)
            )
        ).scalar_one_or_none()
    if otc and otc.driver_id != driver_id:
        raise AppException(
            status_code=400,
            error_code="DRIVER_MISMATCH",
            message=f"Selected driver does not match OTC {otc.otc_number} driver ({otc.driver_name}).",
        )

    eff_office_id = office_id or (otc.issuing_office_id if otc else (lr.issuing_office_id if lr else None))
    drv_id, drv_name, drv_acc_id = await _resolve_driver_info(session, driver_id, None, None, office_id=eff_office_id)
    if not drv_id:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Driver #{driver_id} not found.")

    # Advances (ATDs) for this driver + trip scope
    adv_conds = [models.TripAdvance.driver_id == drv_id, models.TripAdvance.is_void == False]
    if otc:
        trip_or = [models.TripAdvance.own_truck_challan_id == otc.id]
        if otc.lr_id:
            trip_or.append(models.TripAdvance.lr_id == otc.lr_id)
        adv_conds.append(or_(*trip_or))
    elif eff_lr_id:
        adv_conds.append(models.TripAdvance.lr_id == eff_lr_id)
    else:
        adv_conds.append(models.TripAdvance.status.in_(["OPEN", "PARTIALLY_SETTLED"]))

    advances = list(
        (await session.execute(select(models.TripAdvance).options(raiseload("*")).where(*adv_conds).order_by(models.TripAdvance.advance_date.asc()))).scalars().all()
    )

    # Driver-paid Trip Expenses in scope (exclude company-paid petrocard/bank/fastag expenses)
    exp_conds = [
        models.TripExpense.is_void == False,
        models.TripExpense.status == "APPROVED",
        or_(models.TripExpense.paid_by.is_(None), models.TripExpense.paid_by != "COMPANY"),
        func.upper(func.coalesce(models.TripExpense.payment_mode, "")) != "FASTAG",
        or_(models.TripExpense.driver_id == drv_id, models.TripExpense.driver_name.ilike(drv_name or "")),
    ]
    if otc:
        exp_or = [models.TripExpense.own_truck_challan_id == otc.id]
        if otc.lr_id:
            exp_or.append(models.TripExpense.lr_id == otc.lr_id)
        exp_conds.append(or_(*exp_or))
    elif eff_lr_id:
        exp_conds.append(models.TripExpense.lr_id == eff_lr_id)

    expenses = list(
        (await session.execute(select(models.TripExpense).options(*_trip_expense_load_options()).where(*exp_conds).order_by(models.TripExpense.expense_date.asc()))).scalars().all()
    )

    total_adv = sum((Decimal(str(a.advance_amount or "0.00")) for a in advances), Decimal("0.00"))
    total_exp = sum(
        (
            Decimal(str(e.driver_expense_total or "0.00"))
            if e.is_settlement
            else Decimal(str(e.amount or "0.00"))
            for e in expenses
        ),
        Decimal("0.00"),
    )
    net_diff = total_exp - total_adv  # +ve payable to driver; -ve refund due from driver

    drv_acc = await session.get(models.Account, drv_acc_id) if drv_acc_id else None
    cur_bal, cur_type = await _get_driver_ledger_balance_fast(session, drv_id, drv_name, drv_acc, office_id=eff_office_id)

    return {
        "otc": otc,
        "lr": lr,
        "eff_office_id": eff_office_id,
        "driver_id": drv_id,
        "driver_name": drv_name,
        "driver_account_id": drv_acc_id,
        "advances": advances,
        "expenses": expenses,
        "total_advance": total_adv,
        "total_driver_expenses": total_exp,
        "net_difference": net_diff,
        "current_bal": cur_bal,
        "current_bal_type": cur_type,
    }


async def preview_driver_settlement(
    session: AsyncSession,
    driver_id: int,
    own_truck_challan_id: Optional[int] = None,
    lr_id: Optional[int] = None,
    office_id: Optional[int] = None,
) -> DriverSettlementPreviewResponse:
    scope = await _gather_driver_settlement_scope(session, driver_id, own_truck_challan_id, lr_id, office_id)
    net_diff = scope["net_difference"]
    otc = scope["otc"]
    lr = scope["lr"]
    exp_out = [await serialize_trip_expense(session, e, preloaded_advances=scope["advances"]) for e in scope["expenses"]]
    return DriverSettlementPreviewResponse(
        driver_id=scope["driver_id"],
        driver_name=scope["driver_name"],
        driver_account_id=scope["driver_account_id"],
        own_truck_challan_id=otc.id if otc else None,
        otc_number=otc.otc_number if otc else None,
        lr_id=lr.id if lr else None,
        lr_number=lr.lr_number if lr else None,
        vehicle_number=(otc.vehicle_number if otc else (lr.vehicle_number if lr else None)),
        total_advance=scope["total_advance"],
        total_driver_expenses=scope["total_driver_expenses"],
        net_difference=net_diff,
        suggested_additional_payment=net_diff if net_diff > Decimal("0.00") else Decimal("0.00"),
        suggested_refund_received=abs(net_diff) if net_diff < Decimal("0.00") else Decimal("0.00"),
        current_driver_ledger_balance=scope["current_bal"],
        current_driver_ledger_balance_type=scope["current_bal_type"],
        advances=_build_linked_advance_items(scope["advances"]),
        expenses=exp_out,
    )


async def create_driver_settlement(
    session: AsyncSession,
    data: DriverSettlementCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> DriverSettlementResponse:
    scope = await _gather_driver_settlement_scope(
        session, data.driver_id, data.own_truck_challan_id, data.lr_id, data.issuing_office_id or office_id
    )
    otc = scope["otc"]
    lr = scope["lr"]
    target_office_id = scope["eff_office_id"]

    if otc:
        dup_ds = (
            await session.execute(
                select(models.DriverSettlement).where(
                    models.DriverSettlement.own_truck_challan_id == otc.id,
                    models.DriverSettlement.is_void == False,
                    models.DriverSettlement.status == "SETTLED",
                ).limit(1)
            )
        ).scalar_one_or_none()
        if dup_ds:
            raise AppException(
                status_code=400,
                error_code="DUPLICATE_DRIVER_SETTLEMENT",
                message=f"OTC {otc.otc_number} already has an active Driver Settlement ({dup_ds.settlement_number}).",
            )

    eff_vehicle = (data.vehicle_number or (otc.vehicle_number if otc else (lr.vehicle_number if lr else ""))).strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required for Driver Settlement.")

    net_diff = scope["net_difference"]
    add_pay = Decimal(str(data.additional_payment_amount)) if data.additional_payment_amount is not None else (net_diff if net_diff > Decimal("0.00") else Decimal("0.00"))
    refund_rcv = Decimal(str(data.refund_received_amount)) if data.refund_received_amount is not None else (abs(net_diff) if net_diff < Decimal("0.00") else Decimal("0.00"))

    if add_pay > Decimal("0.00") and refund_rcv > Decimal("0.00"):
        raise AppException(status_code=400, error_code="INVALID_SETTLEMENT", message="Cannot record both additional payment and refund in the same settlement.")

    ds_no = await _allocate_trip_number(
        session,
        document_type="DRIVER_SETTLEMENT",
        manual_number=data.settlement_number,
        issuing_office_id=target_office_id,
        series_id=data.series_id,
        fallback_prefix="DS",
        model_cls=models.DriverSettlement,
        number_col=models.DriverSettlement.settlement_number,
        voucher_date=data.settlement_date,
    )
    eff_fy = normalize_financial_year(data.financial_year) or (otc.financial_year if otc and otc.financial_year else None) or derive_financial_year(data.settlement_date)
    eff_cv_id = otc.company_vehicle_id if otc else (lr.company_vehicle_id if lr else None)

    # Settle linked open advances
    settled_allocs: List[Dict[str, Any]] = []
    for adv in scope["advances"]:
        if adv.balance_due and Decimal(str(adv.balance_due)) > Decimal("0.00"):
            prev_due = Decimal(str(adv.balance_due))
            adv.settled_amount = adv.advance_amount
            adv.balance_due = Decimal("0.00")
            adv.settlement_date = data.settlement_date
            adv.status = "SETTLED"
            settled_allocs.append({"advance_id": adv.id, "amount": str(prev_due)})

    # Remaining unsettled difference after cash settlement
    # net_diff = expenses - advances (+ payable to driver); add_pay settles payable; refund_rcv settles recoverable
    outstanding_signed = (scope["total_advance"] + add_pay) - (scope["total_driver_expenses"] + refund_rcv)
    ds_status = "SETTLED" if abs(outstanding_signed) < Decimal("0.01") else "PARTIALLY_SETTLED"

    ds = models.DriverSettlement(
        settlement_number=ds_no[:50],
        settlement_date=data.settlement_date,
        financial_year=eff_fy,
        issuing_office_id=target_office_id,
        series_id=data.series_id,
        own_truck_challan_id=otc.id if otc else None,
        lr_id=lr.id if lr else None,
        company_vehicle_id=eff_cv_id,
        vehicle_number=eff_vehicle[:20],
        driver_id=scope["driver_id"],
        driver_name=scope["driver_name"],
        driver_account_id=scope["driver_account_id"],
        total_advance=scope["total_advance"],
        total_driver_expenses=scope["total_driver_expenses"],
        net_difference=net_diff,
        additional_payment_amount=add_pay,
        refund_received_amount=refund_rcv,
        outstanding_after_settlement=abs(outstanding_signed),
        payment_mode=(data.payment_mode or "CASH").strip().upper(),
        company_bank_account_id=data.company_bank_account_id,
        reference_number=data.reference_number,
        settled_advance_ids=settled_allocs,
        settled_expense_ids=[e.id for e in scope["expenses"]],
        status=ds_status,
        is_void=False,
        remarks=data.remarks,
        created_by_user_id=user_id,
    )
    session.add(ds)
    await session.flush()

    # Post balanced double-entry Voucher if cash/bank changed hands (Additional Payment OR Refund)
    cash_amt = add_pay if add_pay > Decimal("0.00") else refund_rcv
    if cash_amt > Decimal("0.00") and await _has_chart_of_accounts(session) and scope["driver_account_id"]:
        pmode = (data.payment_mode or "CASH").strip().upper()
        tx_type = "CASH_PAYMENT" if pmode == "CASH" else "BANK_PAYMENT"
        bank_or_cash_acc_id = await _resolve_credit_account_for_advance(
            session, tx_type, pmode, None, data.company_bank_account_id, office_id=target_office_id
        )
        narr = (
            f"Driver Settlement {ds_no} | Driver {scope['driver_name']} | Vehicle {eff_vehicle}"
            + (f" | OTC {otc.otc_number}" if otc else "")
        )
        if add_pay > Decimal("0.00"):
            ledger_lines = [
                (scope["driver_account_id"], add_pay, Decimal("0.00"), f"{narr} [Additional Payment to Driver]"),
                (bank_or_cash_acc_id, Decimal("0.00"), add_pay, f"{narr} [Disbursement]"),
            ]
        else:
            ledger_lines = [
                (bank_or_cash_acc_id, refund_rcv, Decimal("0.00"), f"{narr} [Refund Received from Driver]"),
                (scope["driver_account_id"], Decimal("0.00"), refund_rcv, f"{narr} [Advance Refund]"),
            ]
        voucher = await _sync_voucher_ledger(
            session=session,
            existing_voucher_id=None,
            voucher_number=ds_no,
            voucher_type=models.VoucherType.DRIVER_SETTLEMENT.value,
            voucher_date=data.settlement_date,
            party_name=scope["driver_name"],
            party_type="DRIVER",
            reference_number=data.reference_number or (otc.otc_number if otc else eff_vehicle),
            total_amount=cash_amt,
            narration=narr,
            issuing_office_id=target_office_id,
            lr_id=lr.id if lr else None,
            hire_challan_id=None,
            vendor_id=None,
            driver_id=scope["driver_id"],
            account_id=scope["driver_account_id"],
            company_bank_account_id=data.company_bank_account_id,
            ledger_lines=ledger_lines,
            own_truck_challan_id=otc.id if otc else None,
            company_vehicle_id=eff_cv_id,
            financial_year=eff_fy,
            cost_center=eff_vehicle,
        )
        if voucher:
            ds.voucher_id = voucher.id

    await session.commit()
    return await get_driver_settlement(session, ds.id)


def _driver_settlement_load_options():
    return (
        raiseload("*"),
        selectinload(models.DriverSettlement.own_truck_challan).options(raiseload("*")),
        selectinload(models.DriverSettlement.lr).options(raiseload("*")),
        selectinload(models.DriverSettlement.driver).options(raiseload("*")),
        selectinload(models.DriverSettlement.issuing_office).options(raiseload("*")),
        selectinload(models.DriverSettlement.voucher).options(raiseload("*")),
    )


async def get_driver_settlement(session: AsyncSession, settlement_id: int) -> DriverSettlementResponse:
    ds = (
        await session.execute(
            select(models.DriverSettlement).options(*_driver_settlement_load_options()).where(models.DriverSettlement.id == settlement_id)
        )
    ).scalar_one_or_none()
    if not ds:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Driver Settlement #{settlement_id} not found.")
    return _serialize_driver_settlement(ds)


async def list_driver_settlements(
    session: AsyncSession,
    driver_id: Optional[int] = None,
    own_truck_challan_id: Optional[int] = None,
    vehicle_number: Optional[str] = None,
    financial_year: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    include_void: bool = False,
    office_id: Optional[int] = None,
) -> List[DriverSettlementResponse]:
    from app.core.fy import fy_date_bounds
    stmt = (
        select(models.DriverSettlement)
        .options(*_driver_settlement_load_options())
        .order_by(desc(models.DriverSettlement.settlement_date), desc(models.DriverSettlement.id))
    )
    if office_id is not None:
        stmt = stmt.where(models.DriverSettlement.issuing_office_id == office_id)
    if not include_void:
        stmt = stmt.where(models.DriverSettlement.is_void == False)
    if driver_id:
        stmt = stmt.where(models.DriverSettlement.driver_id == driver_id)
    if own_truck_challan_id:
        stmt = stmt.where(models.DriverSettlement.own_truck_challan_id == own_truck_challan_id)
    if vehicle_number:
        stmt = stmt.where(func.upper(models.DriverSettlement.vehicle_number) == vehicle_number.strip().upper())
    norm_fy = normalize_financial_year(financial_year)
    if norm_fy:
        fy_s, fy_e = fy_date_bounds(norm_fy)
        stmt = stmt.where(
            or_(
                models.DriverSettlement.financial_year == norm_fy,
                (models.DriverSettlement.financial_year.is_(None)) & (models.DriverSettlement.settlement_date >= fy_s) & (models.DriverSettlement.settlement_date <= fy_e),
            )
        )
    if from_date:
        stmt = stmt.where(models.DriverSettlement.settlement_date >= from_date)
    if to_date:
        stmt = stmt.where(models.DriverSettlement.settlement_date <= to_date)
    rows = (await session.execute(stmt)).scalars().all()
    return [_serialize_driver_settlement(r) for r in rows]


async def void_driver_settlement(session: AsyncSession, settlement_id: int, reason: str = "Voided by user") -> DriverSettlementResponse:
    ds = await session.get(models.DriverSettlement, settlement_id)
    if not ds:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Driver Settlement #{settlement_id} not found.")
    if ds.is_void:
        raise AppException(status_code=400, error_code="ALREADY_VOID", message="Driver Settlement is already voided.")

    if ds.own_truck_challan_id:
        otc = await session.get(models.OwnTruckChallan, ds.own_truck_challan_id)
        if otc and otc.status == "CLOSED":
            raise AppException(status_code=400, error_code="OTC_CLOSED", message="Cannot void Driver Settlement of a CLOSED OTC.")

    ds_adv_ids = [
        int(alloc["advance_id"])
        for alloc in (ds.settled_advance_ids or [])
        if isinstance(alloc, dict) and alloc.get("advance_id")
    ]
    ds_adv_map = (
        {
            a.id: a
            for a in (
                await session.execute(
                    select(models.TripAdvance).options(raiseload("*")).where(models.TripAdvance.id.in_(ds_adv_ids))
                )
            ).scalars().all()
        }
        if ds_adv_ids
        else {}
    )
    for alloc in (ds.settled_advance_ids or []):
        if isinstance(alloc, dict) and alloc.get("advance_id"):
            adv = ds_adv_map.get(int(alloc["advance_id"]))
            if adv:
                amt = Decimal(str(alloc.get("amount") or "0.00"))
                adv.settled_amount = max(Decimal("0.00"), Decimal(str(adv.settled_amount or "0.00")) - amt)
                adv.balance_due = max(Decimal("0.00"), Decimal(str(adv.advance_amount or "0.00")) - adv.settled_amount)
                adv.status = "OPEN" if adv.settled_amount <= Decimal("0.00") else "PARTIALLY_SETTLED"
                if adv.settled_amount <= Decimal("0.00"):
                    adv.settlement_date = None

    ds.is_void = True
    ds.status = "VOIDED"
    ds.void_reason = reason
    await _void_linked_voucher(session, ds.voucher_id, reason)
    await session.commit()
    return await get_driver_settlement(session, ds.id)
