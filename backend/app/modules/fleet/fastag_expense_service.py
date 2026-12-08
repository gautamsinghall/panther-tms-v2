import re
from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from sqlalchemy import desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only, raiseload, selectinload

from app.core.errors import AppException
import app.tenant_db.models as models
from app.modules.fleet.schemas import (
    FastagEligibleHCResponse,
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
    ensure_fleet_trip_schema,
)


def _clean_alnum(val: Optional[str]) -> str:
    return re.sub(r"[^a-z0-9]", "", (val or "").lower())


def _suggest_accounts_for_vehicle(
    vehicle_number: str,
    accounts: List[models.Account],
    company_vehicle_id: Optional[int],
) -> Tuple[Optional[int], Optional[int]]:
    """
    Mirror legacy PHP auto-fill:
    - DR (Row 1): match 'Truck Pur <veh>', '<veh>', or CompanyVehicle-linked account; fallback to ACC_TOLL_EXP.
    - CR (Row 2): match FASTag/Bank/Cash account containing vehicle number; fallback to a FASTag account.
    """
    pure_veh = _clean_alnum(vehicle_number)
    dr_acc_id: Optional[int] = None
    cr_acc_id: Optional[int] = None

    if pure_veh:
        for acc in accounts:
            clean = _clean_alnum(acc.name)
            if clean in (f"truckpur{pure_veh}", pure_veh) and "fastag" not in clean:
                dr_acc_id = acc.id
                break

        if company_vehicle_id:
            for acc in accounts:
                if acc.id != dr_acc_id and getattr(acc, "fastag_vehicle_id", None) == company_vehicle_id:
                    cr_acc_id = acc.id
                    break

        if not cr_acc_id:
            for acc in accounts:
                if acc.id == dr_acc_id:
                    continue
                clean = _clean_alnum(acc.name)
                if pure_veh in clean and "fastag" in clean:
                    cr_acc_id = acc.id
                    break

        if not cr_acc_id:
            for acc in accounts:
                if acc.id == dr_acc_id:
                    continue
                clean = _clean_alnum(acc.name)
                if pure_veh in clean:
                    cr_acc_id = acc.id
                    break

    if not dr_acc_id:
        toll_acc = next((a for a in accounts if (a.code or "").upper() == "ACC_TOLL_EXP"), None)
        if toll_acc:
            dr_acc_id = toll_acc.id

    if not dr_acc_id and pure_veh:
        for acc in accounts:
            clean = _clean_alnum(acc.name)
            if clean == f"vehicle{pure_veh}":
                dr_acc_id = acc.id
                break

    if not cr_acc_id:
        ft_acc = next(
            (a for a in accounts if a.id != dr_acc_id and "fastag" in (a.name or "").lower()),
            None,
        )
        if ft_acc:
            cr_acc_id = ft_acc.id

    return dr_acc_id, cr_acc_id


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


async def _resolve_trip_expense_for_hc(
    session: AsyncSession,
    hc_id: Optional[int],
    explicit_trip_expense_id: Optional[int] = None,
) -> Optional[models.TripExpense]:
    if explicit_trip_expense_id:
        te = await session.get(models.TripExpense, explicit_trip_expense_id)
        if te and not te.is_void:
            return te
    if not hc_id:
        return None
    stmt = (
        select(models.TripExpense)
        .where(
            models.TripExpense.hire_challan_id == hc_id,
            models.TripExpense.is_void == False,
        )
        .order_by(desc(models.TripExpense.is_settlement), desc(models.TripExpense.id))
        .limit(1)
    )
    return (await session.execute(stmt)).scalar_one_or_none()


def _serialize_fastag_expense(
    fe: models.FastagExpense,
    linked_te: Optional[models.TripExpense] = None,
) -> FastagExpenseResponse:
    hc = getattr(fe, "hire_challan", None)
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
        hire_challan_id=fe.hire_challan_id,
        hc_number=hc.challan_number if hc else None,
        lr_id=fe.lr_id,
        lr_number=lr.lr_number if lr else None,
        trip_expense_id=te.id if te else fe.trip_expense_id,
        trip_expense_number=te.expense_number if te else None,
        trip_expense_date=te.expense_date if te else None,
        trip_expense_total=Decimal(str(te.amount or "0.00")) if te else None,
        trip_no=fe.trip_no or (te.expense_number if te else (lr.lr_number if lr else None)),
        vehicle_number=fe.vehicle_number,
        from_location=fe.from_location or (hc.from_location if hc else None),
        to_location=fe.to_location or (hc.to_location if hc else None),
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


async def list_eligible_hcs_for_fastag(
    session: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    exclude_id: Optional[int] = None,
) -> List[FastagEligibleHCResponse]:
    """
    Returns Hire Challans for active Company Vehicles that do not already have
    an active (non-void) FASTag Expense booked (or belong to `exclude_id` in edit mode).
    """
    await ensure_fleet_trip_schema(session)

    cv_q = select(models.CompanyVehicle).where(models.CompanyVehicle.is_active == True)
    if office_id is not None:
        cv_q = cv_q.where(models.CompanyVehicle.issuing_office_id == office_id)
    comp_vehs = (await session.execute(cv_q)).scalars().all()
    if not comp_vehs:
        return []
    veh_map = {v.vehicle_number.strip().upper(): v for v in comp_vehs if v.vehicle_number}

    hc_stmt = (
        select(models.HireChallan)
        .options(
            raiseload("*"),
            load_only(
                models.HireChallan.id,
                models.HireChallan.challan_number,
                models.HireChallan.challan_date,
                models.HireChallan.vehicle_number,
                models.HireChallan.from_location,
                models.HireChallan.to_location,
                models.HireChallan.lr_id,
                models.HireChallan.issuing_office_id,
            ),
            selectinload(models.HireChallan.lr).options(
                raiseload("*"),
                load_only(models.LR.id, models.LR.lr_number, models.LR.job_id),
                selectinload(models.LR.job).options(
                    raiseload("*"), load_only(models.Job.id, models.Job.job_number)
                ),
            ),
        )
        .where(models.HireChallan.vehicle_number.in_(list(veh_map.keys())))
        .order_by(desc(models.HireChallan.id))
    )
    if office_id:
        if include_unassigned:
            hc_stmt = hc_stmt.where(
                or_(models.HireChallan.issuing_office_id == office_id, models.HireChallan.issuing_office_id.is_(None))
            )
        else:
            hc_stmt = hc_stmt.where(models.HireChallan.issuing_office_id == office_id)

    hcs = list((await session.execute(hc_stmt)).scalars().all())
    if not hcs:
        return []

    booked_q = select(models.FastagExpense.hire_challan_id).where(
        models.FastagExpense.is_void == False,
        models.FastagExpense.hire_challan_id.is_not(None),
    )
    if exclude_id:
        booked_q = booked_q.where(models.FastagExpense.id != exclude_id)
    booked_hc_ids = set((await session.execute(booked_q)).scalars().all())

    eligible_hcs = [hc for hc in hcs if hc.id not in booked_hc_ids]
    if not eligible_hcs:
        return []

    hc_ids = [hc.id for hc in eligible_hcs]
    te_rows = (
        await session.execute(
            select(models.TripExpense)
            .where(models.TripExpense.hire_challan_id.in_(hc_ids), models.TripExpense.is_void == False)
            .order_by(desc(models.TripExpense.is_settlement), desc(models.TripExpense.id))
        )
    ).scalars().all()
    te_by_hc: Dict[int, models.TripExpense] = {}
    for te in te_rows:
        if te.hire_challan_id and te.hire_challan_id not in te_by_hc:
            te_by_hc[te.hire_challan_id] = te

    accounts = list(
        (
            await session.execute(
                select(models.Account)
                .options(
                    raiseload("*"),
                    load_only(
                        models.Account.id,
                        models.Account.name,
                        models.Account.code,
                        models.Account.fastag_vehicle_id,
                    ),
                )
                .where(models.Account.is_active == True)
            )
        ).scalars().all()
    )

    out: List[FastagEligibleHCResponse] = []
    for hc in eligible_hcs:
        te = te_by_hc.get(hc.id)
        cv = veh_map.get(hc.vehicle_number.strip().upper())
        dr_acc_id, cr_acc_id = _suggest_accounts_for_vehicle(
            hc.vehicle_number, accounts, cv.id if cv else None
        )
        job_num = hc.lr.job.job_number if (hc.lr and getattr(hc.lr, "job", None)) else None
        trip_no = te.expense_number if te else (job_num or (hc.lr.lr_number if hc.lr else None))
        out.append(
            FastagEligibleHCResponse(
                id=hc.id,
                challan_number=hc.challan_number,
                challan_date=hc.challan_date,
                vehicle_number=hc.vehicle_number,
                from_location=hc.from_location,
                to_location=hc.to_location,
                lr_id=hc.lr_id,
                lr_number=hc.lr.lr_number if hc.lr else None,
                trip_no=trip_no,
                trip_expense_id=te.id if te else None,
                trip_expense_number=te.expense_number if te else None,
                trip_expense_date=te.expense_date if te else None,
                trip_expense_total=Decimal(str(te.amount or "0.00")) if te else None,
                suggested_dr_account_id=dr_acc_id,
                suggested_cr_account_id=cr_acc_id,
            )
        )
    return out


async def get_fastag_hc_context(session: AsyncSession, hc_id: int) -> FastagEligibleHCResponse:
    await ensure_fleet_trip_schema(session)
    hc = (
        await session.execute(
            select(models.HireChallan)
            .options(selectinload(models.HireChallan.lr).selectinload(models.LR.job))
            .where(models.HireChallan.id == hc_id)
        )
    ).scalar_one_or_none()
    if not hc:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"Hire Challan #{hc_id} not found.")

    cv = (
        await session.execute(
            select(models.CompanyVehicle).where(models.CompanyVehicle.vehicle_number == hc.vehicle_number)
        )
    ).scalar_one_or_none()
    te = await _resolve_trip_expense_for_hc(session, hc.id)
    accounts = list(
        (
            await session.execute(
                select(models.Account)
                .options(
                    raiseload("*"),
                    load_only(
                        models.Account.id,
                        models.Account.name,
                        models.Account.code,
                        models.Account.fastag_vehicle_id,
                    ),
                )
                .where(models.Account.is_active == True)
            )
        ).scalars().all()
    )
    dr_acc_id, cr_acc_id = _suggest_accounts_for_vehicle(hc.vehicle_number, accounts, cv.id if cv else None)
    job_num = hc.lr.job.job_number if (hc.lr and getattr(hc.lr, "job", None)) else None
    trip_no = te.expense_number if te else (job_num or (hc.lr.lr_number if hc.lr else None))

    return FastagEligibleHCResponse(
        id=hc.id,
        challan_number=hc.challan_number,
        challan_date=hc.challan_date,
        vehicle_number=hc.vehicle_number,
        from_location=hc.from_location,
        to_location=hc.to_location,
        lr_id=hc.lr_id,
        lr_number=hc.lr.lr_number if hc.lr else None,
        trip_no=trip_no,
        trip_expense_id=te.id if te else None,
        trip_expense_number=te.expense_number if te else None,
        trip_expense_date=te.expense_date if te else None,
        trip_expense_total=Decimal(str(te.amount or "0.00")) if te else None,
        suggested_dr_account_id=dr_acc_id,
        suggested_cr_account_id=cr_acc_id,
    )


async def create_fastag_expense(
    session: AsyncSession,
    data: FastagExpenseCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> FastagExpenseResponse:
    await ensure_fleet_trip_schema(session)
    target_office_id = await _existing_fk(session, models.Branch, data.issuing_office_id or office_id)
    eff_series_id = await _existing_fk(session, models.SeriesMaster, data.series_id)

    hc = await session.get(models.HireChallan, data.hire_challan_id) if data.hire_challan_id else None
    if data.hire_challan_id and not hc:
        raise AppException(status_code=404, error_code="HC_NOT_FOUND", message=f"Hire Challan #{data.hire_challan_id} not found.")

    if hc:
        dup = (
            await session.execute(
                select(models.FastagExpense).where(
                    models.FastagExpense.hire_challan_id == hc.id,
                    models.FastagExpense.is_void == False,
                )
            )
        ).scalar_one_or_none()
        if dup:
            raise AppException(
                status_code=400,
                error_code="HC_ALREADY_BOOKED",
                message=f"Hire Challan {hc.challan_number} already has FASTag Expense {dup.expense_number}. Edit it instead.",
            )

    eff_vehicle = (data.vehicle_number or (hc.vehicle_number if hc else "")).strip().upper()
    if not eff_vehicle:
        raise AppException(status_code=400, error_code="VEHICLE_REQUIRED", message="Vehicle number is required.")

    eff_from_date = data.from_date if data.from_date is not None else (hc.challan_date if hc else None)
    if eff_from_date and data.to_date and data.to_date < eff_from_date:
        raise AppException(
            status_code=400,
            error_code="INVALID_DATE_RANGE",
            message="FASTag End Date cannot be earlier than Start Date.",
        )

    eff_amount, parsed_lines = await _validate_and_prepare_lines(session, data.lines)

    eff_lr_id = await _existing_fk(session, models.LR, data.lr_id or (hc.lr_id if hc else None))
    linked_te = await _resolve_trip_expense_for_hc(session, hc.id if hc else None, data.trip_expense_id)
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
    )

    fe = models.FastagExpense(
        expense_number=fe_no[:50],
        expense_date=data.expense_date,
        issuing_office_id=target_office_id,
        series_id=eff_series_id,
        hire_challan_id=hc.id if hc else None,
        lr_id=eff_lr_id,
        trip_expense_id=linked_te.id if linked_te else None,
        trip_no=eff_trip_no[:100] if eff_trip_no else None,
        vehicle_number=eff_vehicle[:20],
        from_location=(data.from_location or (hc.from_location if hc else None)),
        to_location=(data.to_location or (hc.to_location if hc else None)),
        from_date=eff_from_date,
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
        + (f" | HC {hc.challan_number}" if hc else "")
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
            reference_number=hc.challan_number if hc else eff_vehicle,
            total_amount=eff_amount,
            narration=narration,
            issuing_office_id=target_office_id,
            lr_id=eff_lr_id,
            hire_challan_id=hc.id if hc else None,
            vendor_id=hc.vendor_id if hc else None,
            driver_id=hc.driver_id if hc else None,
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
            selectinload(models.FastagExpenseLine.account).options(
                raiseload("*"), load_only(models.Account.id, models.Account.name, models.Account.code)
            ),
        ),
        selectinload(models.FastagExpense.hire_challan).options(
            raiseload("*"),
            load_only(
                models.HireChallan.id,
                models.HireChallan.challan_number,
                models.HireChallan.from_location,
                models.HireChallan.to_location,
            ),
        ),
        selectinload(models.FastagExpense.lr).options(
            raiseload("*"), load_only(models.LR.id, models.LR.lr_number)
        ),
        selectinload(models.FastagExpense.trip_expense).options(
            raiseload("*"),
            load_only(
                models.TripExpense.id,
                models.TripExpense.expense_number,
                models.TripExpense.expense_date,
                models.TripExpense.amount,
                models.TripExpense.is_void,
            ),
        ),
        selectinload(models.FastagExpense.issuing_office).options(
            raiseload("*"), load_only(models.Branch.id, models.Branch.name)
        ),
        selectinload(models.FastagExpense.voucher).options(
            raiseload("*"), load_only(models.Voucher.id, models.Voucher.voucher_number)
        ),
    )


async def get_fastag_expense(session: AsyncSession, fastag_expense_id: int) -> FastagExpenseResponse:
    await ensure_fleet_trip_schema(session)
    stmt = (
        select(models.FastagExpense)
        .options(*_fastag_expense_load_options())
        .where(models.FastagExpense.id == fastag_expense_id)
    )
    fe = (await session.execute(stmt)).scalar_one_or_none()
    if not fe:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"FASTag Expense #{fastag_expense_id} not found.")
    linked_te = await _resolve_trip_expense_for_hc(session, fe.hire_challan_id, fe.trip_expense_id)
    return _serialize_fastag_expense(fe, linked_te)


async def list_fastag_expenses(
    session: AsyncSession,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    voucher_number: Optional[str] = None,
    vehicle_number: Optional[str] = None,
    hire_challan_id: Optional[int] = None,
    status: Optional[str] = None,
    include_void: bool = False,
    office_id: Optional[int] = None,
    limit: Optional[int] = None,
    offset: int = 0,
) -> List[FastagExpenseResponse]:
    await ensure_fleet_trip_schema(session)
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
    if hire_challan_id:
        stmt = stmt.where(models.FastagExpense.hire_challan_id == hire_challan_id)
    if limit is not None:
        stmt = stmt.limit(limit)
    if offset:
        stmt = stmt.offset(offset)

    rows = list((await session.execute(stmt)).scalars().all())
    hc_ids = [r.hire_challan_id for r in rows if r.hire_challan_id]
    te_by_hc: Dict[int, models.TripExpense] = {}
    if hc_ids:
        te_rows = (
            await session.execute(
                select(models.TripExpense)
                .options(
                    raiseload("*"),
                    load_only(
                        models.TripExpense.id,
                        models.TripExpense.hire_challan_id,
                        models.TripExpense.expense_number,
                        models.TripExpense.expense_date,
                        models.TripExpense.amount,
                        models.TripExpense.is_settlement,
                    ),
                )
                .where(models.TripExpense.hire_challan_id.in_(hc_ids), models.TripExpense.is_void == False)
                .order_by(desc(models.TripExpense.is_settlement), desc(models.TripExpense.id))
            )
        ).scalars().all()
        for te in te_rows:
            if te.hire_challan_id and te.hire_challan_id not in te_by_hc:
                te_by_hc[te.hire_challan_id] = te

    return [
        _serialize_fastag_expense(r, te_by_hc.get(r.hire_challan_id) if r.hire_challan_id else None)
        for r in rows
    ]


async def update_fastag_expense(
    session: AsyncSession,
    fastag_expense_id: int,
    data: FastagExpenseUpdate,
) -> FastagExpenseResponse:
    await ensure_fleet_trip_schema(session)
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

    hc = await session.get(models.HireChallan, fe.hire_challan_id) if fe.hire_challan_id else None
    if fe.hire_challan_id and not hc:
        raise AppException(status_code=404, error_code="HC_NOT_FOUND", message=f"Hire Challan #{fe.hire_challan_id} not found.")
    if hc:
        dup = (
            await session.execute(
                select(models.FastagExpense).where(
                    models.FastagExpense.hire_challan_id == hc.id,
                    models.FastagExpense.is_void == False,
                    models.FastagExpense.id != fe.id,
                )
            )
        ).scalar_one_or_none()
        if dup:
            raise AppException(
                status_code=400,
                error_code="HC_ALREADY_BOOKED",
                message=f"Hire Challan {hc.challan_number} already has FASTag Expense {dup.expense_number}.",
            )
        if "vehicle_number" not in upd or not fe.vehicle_number:
            fe.vehicle_number = hc.vehicle_number.strip().upper()
        if "from_location" not in upd:
            fe.from_location = hc.from_location
        if "to_location" not in upd:
            fe.to_location = hc.to_location
        if "from_date" not in upd:
            fe.from_date = hc.challan_date
        if "lr_id" not in upd:
            fe.lr_id = hc.lr_id

    if fe.from_date and fe.to_date and fe.to_date < fe.from_date:
        raise AppException(
            status_code=400,
            error_code="INVALID_DATE_RANGE",
            message="FASTag End Date cannot be earlier than Start Date.",
        )

    linked_te = await _resolve_trip_expense_for_hc(session, fe.hire_challan_id, fe.trip_expense_id)
    if linked_te and not fe.trip_expense_id:
        fe.trip_expense_id = linked_te.id
    if not fe.trip_no and linked_te:
        fe.trip_no = linked_te.expense_number

    narration = (
        f"FASTag Expense {fe.expense_number} | Vehicle {fe.vehicle_number}"
        + (f" | HC {hc.challan_number}" if hc else "")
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
                reference_number=hc.challan_number if hc else fe.vehicle_number,
                total_amount=eff_amt,
                narration=narration,
                issuing_office_id=fe.issuing_office_id,
                lr_id=fe.lr_id,
                hire_challan_id=fe.hire_challan_id,
                vendor_id=hc.vendor_id if hc else None,
                driver_id=hc.driver_id if hc else None,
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
    await ensure_fleet_trip_schema(session)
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
    await ensure_fleet_trip_schema(session)
    fe = await session.get(models.FastagExpense, fastag_expense_id)
    if not fe:
        raise AppException(status_code=404, error_code="NOT_FOUND", message=f"FASTag Expense #{fastag_expense_id} not found.")
    if fe.voucher_id:
        await _void_linked_voucher(session, fe.voucher_id, f"FASTag Expense {fe.expense_number} deleted")
    await session.delete(fe)
    await session.commit()
