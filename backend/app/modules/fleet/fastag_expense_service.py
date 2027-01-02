import re
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import raiseload, selectinload

from app.core.errors import AppException
import app.tenant_db.models as models
from app.modules.fleet.schemas import (
    FastagExpenseCreate,
    FastagExpenseLineResponse,
    FastagExpenseResponse,
    FastagExpenseUpdate,
)
from app.modules.fleet.trip_service import (
    _allocate_trip_number,
    _existing_fk,
    _has_chart_of_accounts,
    _sync_voucher_ledger,
    _void_linked_voucher,
)


async def _validate_and_prepare_lines(
    session: AsyncSession,
    data_lines: List,
) -> Tuple[Decimal, List[Tuple[int, Decimal, Decimal, Optional[str], str, Optional[str]]]]:
    if not data_lines or len(data_lines) < 2:
        raise AppException(
            status_code=400,
            error_code="INVALID_LINES",
            message="At least one Debit (Dr) and one Credit (Cr) line are required.",
        )

    dr_tot = Decimal("0.00")
    cr_tot = Decimal("0.00")
    has_dr = False
    has_cr = False
    parsed: List[Tuple[int, Decimal, Decimal, Optional[str], str, Optional[str]]] = []

    for ln in data_lines:
        side = (ln.dr_cr or "").strip().upper()
        if side not in ("DR", "CR"):
            raise AppException(status_code=400, error_code="INVALID_DR_CR", message="Each line must specify DR or CR.")
        amt = Decimal(str(ln.amount or "0.00"))
        if amt <= Decimal("0.00"):
            raise AppException(status_code=400, error_code="INVALID_AMOUNT", message="Line amount must be greater than zero.")
        acc = await session.get(models.Account, ln.account_id)
        if not acc:
            raise AppException(
                status_code=400,
                error_code="INVALID_ACCOUNT",
                message=f"Selected ledger account #{ln.account_id} does not exist.",
            )
        if side == "DR":
            has_dr = True
            dr_tot += amt
            parsed.append((acc.id, amt, Decimal("0.00"), ln.ref_no, "DR", ln.narration))
        else:
            has_cr = True
            cr_tot += amt
            parsed.append((acc.id, Decimal("0.00"), amt, ln.ref_no, "CR", ln.narration))

    if not has_dr or not has_cr or abs(dr_tot - cr_tot) >= Decimal("0.01"):
        raise AppException(
            status_code=400,
            error_code="UNBALANCED_FASTAG_EXPENSE",
            message=f"FASTag Expense Dr Total ({dr_tot}) must equal Cr Total ({cr_tot}) and be greater than zero.",
        )

    return dr_tot, parsed


async def _resolve_trip_expense(
    session: AsyncSession,
    trip_expense_id: Optional[int],
) -> Optional[models.TripExpense]:
    if not trip_expense_id:
        return None
    te = await session.get(models.TripExpense, trip_expense_id)
    if te and not te.is_void:
        return te
    return None


def _serialize_fastag_expense(
    fe: models.FastagExpense,
    linked_te: Optional[models.TripExpense] = None,
) -> FastagExpenseResponse:
    lr = getattr(fe, "lr", None)
    te = linked_te or getattr(fe, "trip_expense", None)
    if te and getattr(te, "is_void", False):
        te = None

    lines = list(getattr(fe, "lines", None) or [])
    dr_names = [ln.account.name for ln in lines if ln.dr_cr == "DR" and getattr(ln, "account", None)]
    cr_names = [ln.account.name for ln in lines if ln.dr_cr == "CR" and getattr(ln, "account", None)]

    return FastagExpenseResponse(
        id=fe.id,
        expense_number=fe.expense_number,
        expense_date=fe.expense_date,
        issuing_office_id=fe.issuing_office_id,
        issuing_office_name=fe.issuing_office.name if getattr(fe, "issuing_office", None) else None,
        series_id=fe.series_id,
        lr_id=fe.lr_id,
        lr_number=lr.lr_number if lr else None,
        trip_expense_id=te.id if te else fe.trip_expense_id,
        trip_expense_number=te.expense_number if te else None,
        trip_expense_date=te.expense_date if te else None,
        trip_expense_total=Decimal(str(te.amount or "0.00")) if te else None,
        trip_no=fe.trip_no or (te.expense_number if te else (lr.lr_number if lr else None)),
        vehicle_number=fe.vehicle_number,
        from_location=fe.from_location,
        to_location=fe.to_location,
        from_date=fe.from_date,
        to_date=fe.to_date,
        amount=Decimal(str(fe.amount or "0.00")),
        dr_account_names=dr_names,
        cr_account_names=cr_names,
        voucher_id=fe.voucher_id,
        voucher_number=fe.voucher.voucher_number if getattr(fe, "voucher", None) else None,
        status=fe.status,
        is_void=bool(fe.is_void),
        remarks=fe.remarks,
        lines=[
            FastagExpenseLineResponse(
                id=ln.id,
                account_id=ln.account_id,
                account_name=ln.account.name if getattr(ln, "account", None) else None,
                account_code=ln.account.code if getattr(ln, "account", None) else None,
                ref_no=ln.ref_no,
                dr_cr=ln.dr_cr,
                amount=Decimal(str(ln.amount or "0.00")),
                narration=ln.narration,
            )
            for ln in lines
        ],
        created_at=fe.created_at,
        updated_at=fe.updated_at,
    )


async def create_fastag_expense(
    session: AsyncSession,
    data: FastagExpenseCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> FastagExpenseResponse:
    target_office_id = await _existing_fk(session, models.Branch, data.issuing_office_id or office_id)
    eff_series_id = await _existing_fk(session, models.SeriesMaster, data.series_id)

    eff_vehicle = (data.vehicle_number or "").strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")

    if data.from_date and data.to_date and data.to_date < data.from_date:
        raise AppException(
            status_code=400,
            error_code="INVALID_DATE_RANGE",
            message="FASTag End Date cannot be earlier than Start Date.",
        )

    eff_amount, parsed_lines = await _validate_and_prepare_lines(session, data.lines)

    eff_lr_id = await _existing_fk(session, models.LR, data.lr_id)
    linked_te = await _resolve_trip_expense(session, data.trip_expense_id)
    eff_trip_no = data.trip_no or (linked_te.expense_number if linked_te else None)

    fe_no = await _allocate_trip_number(
        session,
        document_type="FASTAG_EXPENSE",
        manual_number=data.expense_number,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        fallback_prefix="FE",
        model_cls=models.FastagExpense,
        number_col=models.FastagExpense.expense_number,
        voucher_date=data.expense_date,
    )

    fe = models.FastagExpense(
        expense_number=fe_no[:50],
        expense_date=data.expense_date,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        lr_id=eff_lr_id,
        trip_expense_id=linked_te.id if linked_te else None,
        trip_no=eff_trip_no[:100] if eff_trip_no else None,
        vehicle_number=eff_vehicle[:20],
        from_location=data.from_location,
        to_location=data.to_location,
        from_date=data.from_date,
        to_date=data.to_date,
        amount=eff_amount,
        status="POSTED",
        is_void=False,
        created_by_user_id=user_id,
        remarks=data.remarks,
    )
    session.add(fe)
    await session.flush()

    narration = (
        f"FASTag Expense {fe_no} | Vehicle {eff_vehicle}"
        + (f" | {data.remarks}" if data.remarks else "")
    )
    ledger_entries_input: List[Tuple[int, Decimal, Decimal, str]] = []
    first_dr_acc_id: Optional[int] = None
    for acc_id, dr, cr, ref_no, side, line_narr in parsed_lines:
        if side == "DR" and not first_dr_acc_id:
            first_dr_acc_id = acc_id
        clean_ref = ref_no[:100] if ref_no else None
        session.add(
            models.FastagExpenseLine(
                fastag_expense_id=fe.id,
                account_id=acc_id,
                ref_no=clean_ref,
                dr_cr=side,
                amount=dr if side == "DR" else cr,
                narration=(line_narr or narration)[:255],
            )
        )
        ledger_entries_input.append((acc_id, dr, cr, f"{narration}" + (f" [Ref: {clean_ref}]" if clean_ref else "")))

    if ledger_entries_input and await _has_chart_of_accounts(session):
        voucher = await _sync_voucher_ledger(
            session=session,
            existing_voucher_id=None,
            voucher_number=fe_no,
            voucher_type=models.VoucherType.FASTAG_EXPENSE.value,
            voucher_date=data.expense_date,
            party_name=eff_vehicle,
            party_type="OTHER",
            reference_number=eff_vehicle,
            total_amount=eff_amount,
            narration=narration,
            issuing_office_id=target_office_id,
            lr_id=eff_lr_id,
            hire_challan_id=None,
            vendor_id=None,
            driver_id=None,
            account_id=first_dr_acc_id,
            company_bank_account_id=None,
            ledger_lines=ledger_entries_input,
        )
        if voucher:
            fe.voucher_id = voucher.id

    await session.commit()
    return await get_fastag_expense(session, fe.id)


def _fastag_expense_load_options():
    return (
        raiseload("*"),
        selectinload(models.FastagExpense.lines).options(
            raiseload("*"),
            selectinload(models.FastagExpenseLine.account).options(raiseload("*")),
        ),
        selectinload(models.FastagExpense.lr).options(raiseload("*")),
        selectinload(models.FastagExpense.trip_expense).options(raiseload("*")),
        selectinload(models.FastagExpense.issuing_office).options(raiseload("*")),
        selectinload(models.FastagExpense.voucher).options(raiseload("*")),
    )


async def get_fastag_expense(session: AsyncSession, fastag_expense_id: int) -> FastagExpenseResponse:
    stmt = (
        select(models.FastagExpense)
        .options(*_fastag_expense_load_options())
        .where(models.FastagExpense.id == fastag_expense_id)
    )
    fe = (await session.execute(stmt)).scalar_one_or_none()
    if not fe:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"FASTag Expense #{fastag_expense_id} not found.")
    return _serialize_fastag_expense(fe)


async def list_fastag_expenses(
    session: AsyncSession,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    voucher_number: Optional[str] = None,
    vehicle_number: Optional[str] = None,
    status: Optional[str] = None,
    include_void: bool = False,
    office_id: Optional[int] = None,
    limit: Optional[int] = None,
    offset: int = 0,
) -> List[FastagExpenseResponse]:
    stmt = (
        select(models.FastagExpense)
        .options(*_fastag_expense_load_options())
        .order_by(desc(models.FastagExpense.expense_date), desc(models.FastagExpense.id))
    )
    if office_id is not None:
        stmt = stmt.where(models.FastagExpense.issuing_office_id == office_id)
    if not include_void and (not status or status.strip().upper() != "VOIDED"):
        stmt = stmt.where(models.FastagExpense.is_void == False)
    if status:
        stmt = stmt.where(models.FastagExpense.status == status.strip().upper())
    if from_date:
        stmt = stmt.where(models.FastagExpense.expense_date >= from_date)
    if to_date:
        stmt = stmt.where(models.FastagExpense.expense_date <= to_date)
    if voucher_number:
        stmt = stmt.where(models.FastagExpense.expense_number.ilike(f"%{voucher_number.strip()}%"))
    if vehicle_number:
        stmt = stmt.where(models.FastagExpense.vehicle_number == vehicle_number.strip().upper())
    if limit is not None:
        stmt = stmt.limit(limit)
    if offset:
        stmt = stmt.offset(offset)

    rows = list((await session.execute(stmt)).scalars().all())
    return [_serialize_fastag_expense(r) for r in rows]


async def get_fastag_expense_summary(
    session: AsyncSession,
    vehicle_number: str,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    office_id: Optional[int] = None,
) -> Dict[str, Any]:
    """Sum active FastagExpense vouchers for a vehicle within an optional date range."""
    norm_veh = re.sub(r"[^A-Z0-9]", "", (vehicle_number or "").upper())
    if not norm_veh or (from_date and to_date and to_date < from_date):
        return {"total_amount": Decimal("0.00"), "count": 0}

    norm_col = func.replace(func.replace(func.upper(models.FastagExpense.vehicle_number), " ", ""), "-", "")
    stmt = select(
        func.coalesce(func.sum(models.FastagExpense.amount), Decimal("0.00")),
        func.count(models.FastagExpense.id),
    ).where(
        models.FastagExpense.is_void == False,
        models.FastagExpense.status != "VOIDED",
        norm_col == norm_veh,
    )
    if office_id is not None:
        stmt = stmt.where(models.FastagExpense.issuing_office_id == office_id)
    if from_date is not None:
        stmt = stmt.where(models.FastagExpense.expense_date >= from_date)
    if to_date is not None:
        stmt = stmt.where(models.FastagExpense.expense_date <= to_date)

    total_amt, cnt = (await session.execute(stmt)).one()
    return {
        "total_amount": Decimal(str(total_amt or "0.00")).quantize(Decimal("0.01")),
        "count": int(cnt or 0),
    }


async def update_fastag_expense(
    session: AsyncSession,
    fastag_expense_id: int,
    data: FastagExpenseUpdate,
) -> FastagExpenseResponse:
    stmt = (
        select(models.FastagExpense)
        .options(selectinload(models.FastagExpense.lines))
        .where(models.FastagExpense.id == fastag_expense_id)
    )
    fe = (await session.execute(stmt)).scalar_one_or_none()
    if not fe:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"FASTag Expense #{fastag_expense_id} not found.")
    if fe.is_void or fe.status == "VOIDED":
        raise AppException(status_code=400, error_code="FASTAG_EXPENSE_VOIDED", message="Voided FASTag Expense cannot be edited.")

    upd = data.model_dump(exclude_unset=True, exclude={"lines"})
    for field, val in upd.items():
        if field == "vehicle_number" and isinstance(val, str):
            val = val.strip().upper()
        setattr(fe, field, val)

    if not (fe.vehicle_number or "").strip():
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")

    if fe.from_date and fe.to_date and fe.to_date < fe.from_date:
        raise AppException(
            status_code=400,
            error_code="INVALID_DATE_RANGE",
            message="FASTag End Date cannot be earlier than Start Date.",
        )

    linked_te = await _resolve_trip_expense(session, fe.trip_expense_id)
    if not fe.trip_no and linked_te:
        fe.trip_no = linked_te.expense_number

    narration = (
        f"FASTag Expense {fe.expense_number} | Vehicle {fe.vehicle_number}"
        + (f" | {fe.remarks}" if fe.remarks else "")
    )

    if data.lines is not None:
        eff_amt, parsed_lines = await _validate_and_prepare_lines(session, data.lines)
        fe.amount = eff_amt

        for ol in list(fe.lines or []):
            await session.delete(ol)
        await session.flush()

        ledger_entries_input: List[Tuple[int, Decimal, Decimal, str]] = []
        first_dr_acc_id: Optional[int] = None
        for acc_id, dr, cr, ref_no, side, line_narr in parsed_lines:
            if side == "DR" and not first_dr_acc_id:
                first_dr_acc_id = acc_id
            clean_ref = ref_no[:100] if ref_no else None
            session.add(
                models.FastagExpenseLine(
                    fastag_expense_id=fe.id,
                    account_id=acc_id,
                    ref_no=clean_ref,
                    dr_cr=side,
                    amount=dr if side == "DR" else cr,
                    narration=(line_narr or narration)[:255],
                )
            )
            ledger_entries_input.append((acc_id, dr, cr, f"{narration}" + (f" [Ref: {clean_ref}]" if clean_ref else "")))

        if ledger_entries_input and await _has_chart_of_accounts(session):
            voucher = await _sync_voucher_ledger(
                session=session,
                existing_voucher_id=fe.voucher_id,
                voucher_number=fe.expense_number,
                voucher_type=models.VoucherType.FASTAG_EXPENSE.value,
                voucher_date=fe.expense_date,
                party_name=fe.vehicle_number,
                party_type="OTHER",
                reference_number=fe.vehicle_number,
                total_amount=eff_amt,
                narration=narration,
                issuing_office_id=fe.issuing_office_id,
                lr_id=fe.lr_id,
                hire_challan_id=None,
                vendor_id=None,
                driver_id=None,
                account_id=first_dr_acc_id,
                company_bank_account_id=None,
                ledger_lines=ledger_entries_input,
            )
            if voucher:
                fe.voucher_id = voucher.id

    await session.commit()
    return await get_fastag_expense(session, fe.id)


async def void_fastag_expense(
    session: AsyncSession,
    fastag_expense_id: int,
    reason: str = "Voided by user",
) -> FastagExpenseResponse:
    fe = await session.get(models.FastagExpense, fastag_expense_id)
    if not fe:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"FASTag Expense #{fastag_expense_id} not found.")
    if fe.is_void or fe.status == "VOIDED":
        raise AppException(status_code=400, error_code="ALREADY_VOID", message="FASTag Expense is already voided.")

    fe.is_void = True
    fe.status = "VOIDED"
    fe.remarks = f"{fe.remarks or ''}\n[VOID]: {reason}".strip()
    await _void_linked_voucher(session, fe.voucher_id, reason)
    await session.commit()
    return await get_fastag_expense(session, fe.id)


async def delete_fastag_expense(session: AsyncSession, fastag_expense_id: int) -> None:
    fe = await session.get(models.FastagExpense, fastag_expense_id)
    if not fe:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"FASTag Expense #{fastag_expense_id} not found.")
    if fe.voucher_id:
        await _void_linked_voucher(session, fe.voucher_id, f"FASTag Expense {fe.expense_number} deleted")
    await session.delete(fe)
    await session.commit()
