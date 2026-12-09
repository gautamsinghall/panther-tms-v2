import logging
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import case, desc, func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only, raiseload, selectinload

from app.core.errors import AppException
import app.tenant_db.models as models
from app.modules.fleet.schemas import (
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

_VERIFIED_FLEET_DBS: set[str] = set()

CATEGORY_ACCOUNT_CODE_MAP = {
    "DIESEL": "ACC_FUEL_EXP",
    "TOLL": "ACC_TOLL_EXP",
    "FASTAG": "ACC_TOLL_EXP",
    "MAINTENANCE": "ACC_VEHICLE_MAINT_EXP",
    "LOADING_UNLOADING": "ACC_HANDLING_EXP",
    "DRIVER_ALLOWANCE": "ACC_TRUCK_HIRE_EXP",
    "POLICE_RTO": "ACC_TRUCK_HIRE_EXP",
    "MISC": "ACC_TRUCK_HIRE_EXP",
    "SETTLEMENT": "ACC_TRUCK_HIRE_EXP",
}


async def ensure_fleet_trip_schema(session: AsyncSession) -> None:
    """
    Idempotent schema healing for enhanced Trip Expense and Trip Advance tables.
    Supports both PostgreSQL and SQLite test databases.
    """
    bind = session.get_bind()
    db_name = getattr(getattr(bind, "url", None), "database", None) or "default"
    if db_name in _VERIFIED_FLEET_DBS:
        return

    try:
        conn = await session.connection()
        from app.tenant_db.base import TenantBase

        await conn.run_sync(TenantBase.metadata.create_all)

        if bind.dialect.name == "postgresql":
            from app.tenant_db.migrations.trip_expense_advance_migration import POSTGRES_DDL_STATEMENTS

            for stmt in POSTGRES_DDL_STATEMENTS:
                try:
                    # Isolate each DDL in a savepoint so a benign failure never poisons the Postgres transaction
                    async with session.begin_nested():
                        await session.execute(text(stmt))
                except Exception as ddl_exc:
                    logger.warning(f"ensure_fleet_trip_schema DDL notice ({stmt[:60]}): {ddl_exc}")
        elif bind.dialect.name == "sqlite":
            te_cols = {
                r[1]
                for r in (await session.execute(text("PRAGMA table_info(fleet_trip_expenses);"))).fetchall()
            }
            te_additions = {
                "issuing_office_id": "INTEGER",
                "series_id": "INTEGER",
                "hire_challan_id": "INTEGER",
                "vendor_id": "INTEGER",
                "driver_account_id": "INTEGER",
                "credit_account_id": "INTEGER",
                "from_date": "DATE",
                "to_date": "DATE",
                "opening_km": "INTEGER",
                "closing_km": "INTEGER",
                "total_km": "INTEGER",
                "advance_total": "NUMERIC(12, 2) NOT NULL DEFAULT 0",
                "driver_expense_total": "NUMERIC(12, 2) NOT NULL DEFAULT 0",
                "fastag_amount": "NUMERIC(12, 2) NOT NULL DEFAULT 0",
                "net_settlement_amount": "NUMERIC(12, 2) NOT NULL DEFAULT 0",
                "driver_outstanding_balance": "NUMERIC(12, 2) NOT NULL DEFAULT 0",
                "is_settlement": "BOOLEAN NOT NULL DEFAULT 0",
                "settlement_allocations": "JSON",
                "voucher_id": "INTEGER",
                "is_void": "BOOLEAN NOT NULL DEFAULT 0",
                "created_by_user_id": "INTEGER",
            }
            for col, col_def in te_additions.items():
                if col not in te_cols:
                    await session.execute(text(f"ALTER TABLE fleet_trip_expenses ADD COLUMN {col} {col_def};"))

            ta_cols = {
                r[1]
                for r in (await session.execute(text("PRAGMA table_info(fleet_trip_advances);"))).fetchall()
            }
            ta_additions = {
                "issuing_office_id": "INTEGER",
                "series_id": "INTEGER",
                "hire_challan_id": "INTEGER",
                "vendor_id": "INTEGER",
                "driver_account_id": "INTEGER",
                "debit_account_id": "INTEGER",
                "employee_id": "INTEGER",
                "company_bank_account_id": "INTEGER",
                "payment_type": "VARCHAR(50) NOT NULL DEFAULT 'TRIP_ADVANCE'",
                "transaction_type": "VARCHAR(50) NOT NULL DEFAULT 'BANK_PAYMENT'",
                "instrument_type": "VARCHAR(30)",
                "instrument_number": "VARCHAR(100)",
                "trip_expense_id": "INTEGER",
                "voucher_id": "INTEGER",
                "is_void": "BOOLEAN NOT NULL DEFAULT 0",
                "created_by_user_id": "INTEGER",
            }
            for col, col_def in ta_additions.items():
                if col not in ta_cols:
                    await session.execute(text(f"ALTER TABLE fleet_trip_advances ADD COLUMN {col} {col_def};"))

        await session.commit()
        _VERIFIED_FLEET_DBS.add(db_name)
    except Exception as exc:
        logger.warning(f"ensure_fleet_trip_schema notice: {exc}")
        try:
            await session.rollback()
        except Exception:
            pass


async def _allocate_trip_number(
    session: AsyncSession,
    document_type: str,
    manual_number: Optional[str],
    issuing_office_id: Optional[int],
    series_id: Optional[int],
    fallback_prefix: str,
    model_cls: Any,
    number_col: Any,
) -> str:
    """
    Use SeriesMaster when configured for the issuing office; otherwise fall back
    to sequential PREFIX-YYYY-NNNN numbering so unit tests and unconfigured tenants work seamlessly.
    """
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

    try:
        series_q = select(models.SeriesMaster).where(
            models.SeriesMaster.document_type == document_type,
            models.SeriesMaster.is_active == True,
        )
        if series_id:
            series_q = series_q.where(models.SeriesMaster.id == series_id)
        elif issuing_office_id:
            series_q = series_q.where(
                models.SeriesMaster.issuing_office_id == issuing_office_id
            )
        has_series = (await session.execute(series_q.limit(1))).scalar_one_or_none()
        if has_series:
            from app.modules.settings.series_service import allocate_or_validate_voucher_number

            return await allocate_or_validate_voucher_number(
                session,
                document_type,
                manual_number=manual_number,
                issuing_office_id=issuing_office_id,
                series_id=series_id,
            )
    except AppException:
        raise
    except Exception as exc:
        logger.debug(f"Series lookup fallback for {document_type}: {exc}")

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
    preferred = CATEGORY_ACCOUNT_CODE_MAP.get(cat, "ACC_TRUCK_HIRE_EXP")
    if cat == "DRIVER_ALLOWANCE":
        q = select(models.Account).where(
            or_(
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
    return await get_fallback_account_id(session, preferred, "EXPENSE", office_id=office_id)


async def _resolve_credit_account_for_advance(
    session: AsyncSession,
    transaction_type: str,
    payment_mode: str,
    employee_id: Optional[int],
    company_bank_account_id: Optional[int],
    office_id: Optional[int] = None,
) -> int:
    from app.modules.accounts.service import get_account_by_code, get_fallback_account_id

    tx_type = (transaction_type or "BANK_PAYMENT").strip().upper()
    pmode = (payment_mode or "BANK_TRANSFER").strip().upper()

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
        dup = (
            await session.execute(select(models.Voucher.id).where(models.Voucher.voucher_number == v_num))
        ).scalar_one_or_none()
        if dup:
            v_num = f"{v_num}-{uuid.uuid4().hex[:4].upper()}"

        voucher = models.Voucher(
            voucher_number=v_num[:50],
            voucher_type=voucher_type[:50],
            voucher_date=voucher_date,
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
        voucher.vendor_id = vendor_id
        voucher.driver_id = driver_id
        voucher.account_id = account_id
        voucher.issuing_office_id = issuing_office_id
        voucher.company_bank_account_id = company_bank_account_id
        voucher.is_void = False

        # Replace prior active ledger entries
        old_entries = (
            await session.execute(
                select(models.LedgerEntry).where(
                    models.LedgerEntry.voucher_id == voucher.id,
                    models.LedgerEntry.is_reversal == False,
                )
            )
        ).scalars().all()
        for oe in old_entries:
            await session.delete(oe)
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
                or a.id in alloc_id_set
            ):
                seen_ids.add(a.id)
                matched.append(a)
        linked_advances = _build_linked_advance_items(matched)
    elif exp.hire_challan_id or alloc_ids:
        adv_conds = [models.TripAdvance.trip_expense_id == exp.id]
        if exp.hire_challan_id:
            adv_conds.append(models.TripAdvance.hire_challan_id == exp.hire_challan_id)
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
        from_location=hc.from_location if hc else None,
        to_location=hc.to_location if hc else None,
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

    adv_filter = (
        or_(models.TripAdvance.driver_id == driver_id, models.TripAdvance.driver_name.ilike(driver_name))
        if driver_name
        else (models.TripAdvance.driver_id == driver_id)
    )
    adv_conds = [models.TripAdvance.is_void == False, adv_filter]
    if office_id is not None:
        adv_conds.append(models.TripAdvance.issuing_office_id == office_id)
    adv_row = (
        await session.execute(
            select(
                func.coalesce(func.sum(models.TripAdvance.advance_amount), Decimal("0.00")),
                func.coalesce(
                    func.sum(
                        case(
                            (models.TripAdvance.trip_expense_id.is_(None), models.TripAdvance.settled_amount),
                            else_=Decimal("0.00"),
                        )
                    ),
                    Decimal("0.00"),
                ),
            ).where(*adv_conds)
        )
    ).one()
    total_dr = Decimal(str(adv_row[0] or "0.00"))
    total_cr = Decimal(str(adv_row[1] or "0.00"))

    exp_filter = (
        or_(models.TripExpense.driver_id == driver_id, models.TripExpense.driver_name.ilike(driver_name))
        if driver_name
        else (models.TripExpense.driver_id == driver_id)
    )
    exp_amt_expr = case(
        (
            (models.TripExpense.is_settlement == True) & (models.TripExpense.driver_expense_total > Decimal("0.00")),
            models.TripExpense.driver_expense_total,
        ),
        else_=models.TripExpense.amount,
    )
    exp_conds = [
        models.TripExpense.is_void == False,
        models.TripExpense.status != "REJECTED",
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
        models.Voucher.voucher_type.notin_(["TRIP_ADVANCE", "TRIP_EXPENSE"]),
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
    payment_types = {"PAYMENT_VOUCHER", "PAYMENT_ATH", "ATH_PAYMENT"}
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
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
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

        # Also include dedicated FASTag Expense vouchers booked for this Hire Challan
        fe_q = select(func.coalesce(func.sum(models.FastagExpense.amount), Decimal("0.00"))).where(
            models.FastagExpense.hire_challan_id == hc.id,
            models.FastagExpense.is_void == False,
        )
        if hc.issuing_office_id is not None:
            fe_q = fe_q.where(models.FastagExpense.issuing_office_id == hc.issuing_office_id)
        fe_sum = Decimal(str((await session.execute(fe_q)).scalar() or "0.00"))
        recorded_fastag += fe_sum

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
    if not dr_acc_id and vendor_id:
        vend = await session.get(models.Vendor, vendor_id)
        if vend:
            v_acc = await get_or_create_party_account(
                session, "VENDOR", vend.id, vend.name, vend.pan, office_id=office_id or getattr(vend, "issuing_office_id", None)
            )
            dr_acc_id = v_acc.id
    if not dr_acc_id:
        dr_acc_id = await get_fallback_account_id(session, "ACC_DRIVER_ADVANCES", "ASSET", office_id=office_id)

    cr_acc_id = await _resolve_credit_account_for_advance(
        session, transaction_type, payment_mode, employee_id, company_bank_account_id, office_id=office_id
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
    await ensure_fleet_trip_schema(session)
    target_office_id = data.issuing_office_id or office_id

    # Auto-enrich from HC / LR if linked & sanitize optional FKs
    hc = await session.get(models.HireChallan, data.hire_challan_id) if data.hire_challan_id else None
    eff_hc_id = hc.id if hc else None
    lr_lookup_id = data.lr_id or (hc.lr_id if hc else None)
    lr = await session.get(models.LR, lr_lookup_id) if lr_lookup_id else None
    eff_lr_id = lr.id if lr else None
    eff_vendor_id = await _existing_fk(session, models.Vendor, data.vendor_id or (hc.vendor_id if hc else None))
    eff_series_id = await _existing_fk(session, models.SeriesMaster, data.series_id)
    eff_employee_id = await _existing_fk(session, models.EmployeeMaster, data.employee_id)
    eff_bank_acc_id = await _existing_fk(session, models.CompanyBankAccount, data.company_bank_account_id)
    target_office_id = await _existing_fk(session, models.Branch, target_office_id)
    eff_vehicle = (data.vehicle_number or (hc.vehicle_number if hc else (lr.vehicle_number if lr else ""))).strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")

    eff_driver_id, eff_driver_name, eff_driver_acc_id = await _resolve_driver_info(
        session,
        data.driver_id or (hc.driver_id if hc else None),
        data.driver_name or (hc.driver_name if hc else (lr.driver_name if lr else None)),
        data.driver_account_id,
        office_id=target_office_id,
    )

    tx_type = (data.transaction_type or "BANK_PAYMENT").strip().upper()
    pmode = (data.payment_mode or "BANK_TRANSFER").strip().upper()
    if tx_type == "CASH_PAYMENT" and not data.payment_mode:
        pmode = "CASH"
    elif tx_type == "STAFF_PAYMENT" and not data.payment_mode:
        pmode = "STAFF_IMPREST"

    instr_type = data.instrument_type if tx_type == "BANK_PAYMENT" else None
    instr_no = data.instrument_number if tx_type == "BANK_PAYMENT" else None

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

    adv_no = await _allocate_trip_number(
        session,
        document_type="TRIP_ADVANCE",
        manual_number=data.advance_number,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        fallback_prefix="ADV",
        model_cls=models.TripAdvance,
        number_col=models.TripAdvance.advance_number,
    )

    narration = (
        f"Trip Advance {adv_no} | Vehicle {eff_vehicle}"
        + (f" | HC {hc.challan_number}" if hc else "")
        + (f" | Driver {eff_driver_name}" if eff_driver_name else "")
        + (f" | {data.remarks}" if data.remarks else "")
    )

    advance = models.TripAdvance(
        advance_number=adv_no[:50],
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        lr_id=eff_lr_id,
        hire_challan_id=eff_hc_id,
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
        voucher = await _sync_voucher_ledger(
            session=session,
            existing_voucher_id=None,
            voucher_number=adv_no,
            voucher_type=models.VoucherType.TRIP_ADVANCE.value,
            voucher_date=data.advance_date,
            party_name=party_name,
            party_type=party_type,
            reference_number=instr_no or (hc.challan_number if hc else eff_vehicle),
            total_amount=eff_amount,
            narration=narration,
            issuing_office_id=target_office_id,
            lr_id=eff_lr_id,
            hire_challan_id=data.hire_challan_id,
            vendor_id=eff_vendor_id,
            driver_id=eff_driver_id,
            account_id=resolved_dr_acc_id,
            company_bank_account_id=data.company_bank_account_id,
            ledger_lines=ledger_entries_input,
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
        selectinload(models.TripAdvance.vendor).options(raiseload("*")),
        selectinload(models.TripAdvance.driver).options(raiseload("*")),
        selectinload(models.TripAdvance.issuing_office).options(raiseload("*")),
        selectinload(models.TripAdvance.debit_account).options(raiseload("*")),
        selectinload(models.TripAdvance.driver_account).options(raiseload("*")),
        selectinload(models.TripAdvance.employee).options(raiseload("*")),
        selectinload(models.TripAdvance.voucher).options(raiseload("*")),
    )


async def get_trip_advance(session: AsyncSession, advance_id: int) -> TripAdvanceResponse:
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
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

    hc = await session.get(models.HireChallan, adv.hire_challan_id) if adv.hire_challan_id else None
    narration = (
        f"Trip Advance {adv.advance_number} | Vehicle {adv.vehicle_number}"
        + (f" | HC {hc.challan_number}" if hc else "")
        + (f" | Driver {adv.driver_name}" if adv.driver_name else "")
        + (f" | {adv.remarks}" if adv.remarks else "")
    )

    if data.lines is not None or "advance_amount" in upd:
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
            voucher = await _sync_voucher_ledger(
                session=session,
                existing_voucher_id=adv.voucher_id,
                voucher_number=adv.advance_number,
                voucher_type=models.VoucherType.TRIP_ADVANCE.value,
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
            )
            if voucher:
                adv.voucher_id = voucher.id

    await session.commit()
    return await get_trip_advance(session, adv.id)


async def void_trip_advance(session: AsyncSession, advance_id: int, reason: str = "Voided by user") -> TripAdvanceResponse:
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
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
    for alloc in allocations:
        if not isinstance(alloc, dict):
            continue
        adv_id = alloc.get("advance_id")
        applied = Decimal(str(alloc.get("amount") or "0.00"))
        if not adv_id or applied <= Decimal("0.00"):
            continue
        adv = await session.get(models.TripAdvance, int(adv_id))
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


async def _sync_expense_voucher(session: AsyncSession, exp: models.TripExpense) -> None:
    if exp.status != "APPROVED" or exp.is_void or Decimal(str(exp.amount or "0.00")) <= Decimal("0.00"):
        if exp.voucher_id:
            await _void_linked_voucher(session, exp.voucher_id, f"Trip Expense {exp.expense_number} status {exp.status}")
        return

    if not await _has_chart_of_accounts(session):
        return

    from app.modules.accounts.service import get_account_by_code, get_fallback_account_id

    # Group Debits by expense category
    cat_totals: Dict[str, Decimal] = {}
    if exp.lines:
        for ln in exp.lines:
            ln_amt = Decimal(str(ln.expense_amount or ln.amount_release or "0.00"))
            if ln_amt > Decimal("0.00"):
                cat = (ln.expense_category or "MISC").strip().upper()
                cat_totals[cat] = cat_totals.get(cat, Decimal("0.00")) + ln_amt
        if Decimal(str(exp.fastag_amount or "0.00")) > Decimal("0.00"):
            cat_totals["TOLL"] = cat_totals.get("TOLL", Decimal("0.00")) + Decimal(str(exp.fastag_amount))
    if not cat_totals:
        cat_totals[(exp.expense_category or "MISC").strip().upper()] = Decimal(str(exp.amount))

    total_dr = sum(cat_totals.values(), Decimal("0.00"))
    if total_dr <= Decimal("0.00"):
        return

    narration = (
        f"Trip Expense {exp.expense_number} | Vehicle {exp.vehicle_number}"
        + (f" | {exp.remarks}" if exp.remarks else "")
    )
    ledger_lines: List[Tuple[int, Decimal, Decimal, str]] = []
    exp_office_id = exp.issuing_office_id
    for cat, amt in cat_totals.items():
        acc_id = await _resolve_account_for_expense_category(session, cat, office_id=exp_office_id)
        ledger_lines.append((acc_id, amt, Decimal("0.00"), f"{narration} [{cat}]"))

    # Resolve Credit account: Driver Account -> Credit Account -> Payment Mode Cash/Bank
    cr_acc_id = exp.credit_account_id or exp.driver_account_id
    if not cr_acc_id:
        pmode = (exp.payment_mode or "").strip().upper()
        if pmode == "CASH":
            cash_acc = await get_account_by_code(session, "ACC_CASH", office_id=exp_office_id)
            cr_acc_id = cash_acc.id if cash_acc else await get_fallback_account_id(session, "ACC_PETTY_CASH", "CASH", office_id=exp_office_id)
        elif pmode in ("BANK", "UPI"):
            cr_acc_id = await get_fallback_account_id(session, "ACC_HDFC_BANK", "BANK", office_id=exp_office_id)
        elif exp.driver_id:
            drv_acc = await get_account_by_code(session, "ACC_DRIVER_ADVANCES", office_id=exp_office_id)
            cr_acc_id = drv_acc.id if drv_acc else await get_fallback_account_id(session, "ACC_OUTSTANDING_EXP", "LIABILITY", office_id=exp_office_id)
        else:
            cr_acc_id = await get_fallback_account_id(session, "ACC_OUTSTANDING_EXP", "LIABILITY", office_id=exp_office_id)

    ledger_lines.append((cr_acc_id, Decimal("0.00"), total_dr, narration))

    party_name = exp.driver_name or exp.vehicle_number
    party_type = "DRIVER" if exp.driver_id else ("VENDOR" if exp.vendor_id else "OTHER")
    voucher = await _sync_voucher_ledger(
        session=session,
        existing_voucher_id=exp.voucher_id,
        voucher_number=exp.expense_number,
        voucher_type=models.VoucherType.TRIP_EXPENSE.value,
        voucher_date=exp.expense_date,
        party_name=party_name,
        party_type=party_type,
        reference_number=exp.receipt_number or exp.vehicle_number,
        total_amount=total_dr,
        narration=narration,
        issuing_office_id=exp.issuing_office_id,
        lr_id=exp.lr_id,
        hire_challan_id=exp.hire_challan_id,
        vendor_id=exp.vendor_id,
        driver_id=exp.driver_id,
        account_id=cr_acc_id,
        company_bank_account_id=None,
        ledger_lines=ledger_lines,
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
    await ensure_fleet_trip_schema(session)
    target_office_id = data.issuing_office_id or office_id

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

    raw_lr_id = data.lr_id or (hc.lr_id if hc else None) or (data.lines[0].lr_id if data.lines and data.lines[0].lr_id else None)
    eff_lr_id = await _existing_fk(session, models.LR, raw_lr_id)
    eff_job_id = await _existing_fk(session, models.Job, data.job_id)
    eff_vendor_id = await _existing_fk(session, models.Vendor, data.vendor_id or (hc.vendor_id if hc else None))
    eff_series_id = await _existing_fk(session, models.SeriesMaster, data.series_id)
    eff_credit_acc_id = await _existing_fk(session, models.Account, data.credit_account_id)
    target_office_id = await _existing_fk(session, models.Branch, target_office_id)
    eff_vehicle = (data.vehicle_number or (hc.vehicle_number if hc else "")).strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")

    eff_driver_id, eff_driver_name, eff_driver_acc_id = await _resolve_driver_info(
        session,
        data.driver_id or (hc.driver_id if hc else None),
        data.driver_name or (hc.driver_name if hc else None),
        data.driver_account_id,
        office_id=target_office_id,
    )

    exp_no = await _allocate_trip_number(
        session,
        document_type="TRIP_EXPENSE",
        manual_number=data.expense_number,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        fallback_prefix="EXP",
        model_cls=models.TripExpense,
        number_col=models.TripExpense.expense_number,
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

    for ln in data.lines:
        amt_rel = Decimal(str(ln.amount_release or "0.00"))
        exp_amt = Decimal(str(ln.expense_amount if ln.expense_amount is not None else amt_rel))
        ln_km = (ln.closing_km - ln.opening_km) if (ln.opening_km is not None and ln.closing_km is not None) else None
        ln_lr_num = ln.lr_number
        eff_ln_lr_id = await _existing_fk(session, models.LR, ln.lr_id)
        if eff_ln_lr_id and not ln_lr_num:
            lr_obj = await session.get(models.LR, eff_ln_lr_id)
            if lr_obj:
                ln_lr_num = lr_obj.lr_number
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
            from app.modules.accounts.master_ledger_service import get_driver_ledger_detail

            d_ledger = await get_driver_ledger_detail(session, eff_driver_id, office_id=target_office_id)
            bal = Decimal(str(d_ledger.closing_balance or "0.00"))
            expense.driver_outstanding_balance = bal if d_ledger.closing_balance_type == "DR" else -bal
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
        selectinload(models.TripExpense.vendor).options(raiseload("*")),
        selectinload(models.TripExpense.driver).options(raiseload("*")),
        selectinload(models.TripExpense.issuing_office).options(raiseload("*")),
        selectinload(models.TripExpense.driver_account).options(raiseload("*")),
        selectinload(models.TripExpense.voucher).options(raiseload("*")),
    )


async def get_trip_expense(session: AsyncSession, expense_id: int) -> TripExpenseResponse:
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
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
    alloc_ids = {
        a["advance_id"]
        for item in items
        for a in (getattr(item, "settlement_allocations", None) or [])
        if isinstance(a, dict) and a.get("advance_id")
    }
    adv_conds = [models.TripAdvance.trip_expense_id.in_(exp_ids)]
    if hc_ids:
        adv_conds.append(models.TripAdvance.hire_challan_id.in_(list(hc_ids)))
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
                    ),
                )
                .where(or_(*adv_conds), models.TripAdvance.is_void == False)
                .order_by(models.TripAdvance.advance_date.asc(), models.TripAdvance.id.asc())
            )
        ).scalars().all()
    )

    adv_by_exp: Dict[int, List[models.TripAdvance]] = {}
    adv_by_hc: Dict[int, List[models.TripAdvance]] = {}
    adv_by_id: Dict[int, models.TripAdvance] = {}
    for a in adv_rows:
        adv_by_id[a.id] = a
        if a.trip_expense_id:
            adv_by_exp.setdefault(a.trip_expense_id, []).append(a)
        if a.hire_challan_id:
            adv_by_hc.setdefault(a.hire_challan_id, []).append(a)

    out: List[TripExpenseResponse] = []
    for item in items:
        item_advs: List[models.TripAdvance] = []
        has_allocs = any(
            isinstance(a, dict) and a.get("advance_id")
            for a in (getattr(item, "settlement_allocations", None) or [])
        )
        if item.hire_challan_id or item.id in adv_by_exp or has_allocs:
            seen: set[int] = set()
            candidates: List[models.TripAdvance] = []
            candidates.extend(adv_by_exp.get(item.id, []))
            if item.hire_challan_id:
                candidates.extend(adv_by_hc.get(item.hire_challan_id, []))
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
    await ensure_fleet_trip_schema(session)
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
        old_lines = list(exp.lines or [])
        for ol in old_lines:
            await session.delete(ol)
        await session.flush()

        for ln in data.lines:
            amt_rel = Decimal(str(ln.amount_release or "0.00"))
            exp_amt = Decimal(str(ln.expense_amount if ln.expense_amount is not None else amt_rel))
            ln_km = (ln.closing_km - ln.opening_km) if (ln.opening_km is not None and ln.closing_km is not None) else None
            ln_lr_num = ln.lr_number
            eff_ln_lr_id = await _existing_fk(session, models.LR, ln.lr_id)
            if eff_ln_lr_id and not ln_lr_num:
                lr_obj = await session.get(models.LR, eff_ln_lr_id)
                if lr_obj:
                    ln_lr_num = lr_obj.lr_number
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
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
    exp = await session.get(models.TripExpense, expense_id)
    if not exp:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Trip expense #{expense_id} not found.")
    await _reverse_advance_settlements(session, exp)
    if exp.voucher_id:
        await _void_linked_voucher(session, exp.voucher_id, f"Trip Expense {exp.expense_number} deleted")
    await session.delete(exp)
    await session.commit()
