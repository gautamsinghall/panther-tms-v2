import json
import logging
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException
import app.tenant_db.models as models
from app.services.activity_logger import log_activity
from app.modules.accounts import master_ledger_service
from app.modules.fleet.trip_service import (
    _allocate_trip_number,
    _existing_fk,
    _sync_voucher_ledger,
    _void_linked_voucher,
)
from app.modules.fleet.fastag_import.matcher import normalize_payer_pattern, normalize_vehicle_number

logger = logging.getLogger(__name__)


async def record_audit(
    session: AsyncSession,
    office_id: Optional[int],
    entity_type: str,
    entity_id: int,
    action: str,
    user: Optional[models.User] = None,
    before_state: Optional[Dict[str, Any]] = None,
    after_state: Optional[Dict[str, Any]] = None,
    notes: Optional[str] = None,
) -> None:
    """
    Write FASTag audit & activity trail inside an isolated savepoint so any
    non-fatal logging failure never rolls back the caller's financial transaction.
    """
    try:
        office_name = None
        office_code = None
        if office_id is not None:
            br_row = (
                await session.execute(select(models.Branch.name, models.Branch.code).where(models.Branch.id == office_id))
            ).first()
            if br_row:
                office_name, office_code = br_row[0], br_row[1]

        async with session.begin_nested():
            session.add(
                models.FastagAuditLog(
                    issuing_office_id=office_id,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    action=action,
                    user_id=user.id if user else None,
                    user_name=(user.full_name or user.email) if user else "System",
                    before_state=before_state,
                    after_state=after_state,
                    notes=notes,
                )
            )
            await session.flush()
            if user:
                with session.no_autoflush:
                    await log_activity(
                        db=session,
                        user=user,
                        action=action,
                        module="fleet_fastag_import",
                        entity_type=entity_type,
                        entity_id=str(entity_id),
                        office_id=office_id,
                        office_name=office_name,
                        office_code=office_code,
                        details=(notes or f"{action} on {entity_type} #{entity_id}")[:255],
                        details_json=after_state or before_state,
                        commit=False,
                    )
                await session.flush()
    except Exception as audit_err:
        logger.exception(
            "Non-fatal FASTag audit logging error on %s #%s (%s): %s",
            entity_type,
            entity_id,
            action,
            audit_err,
        )


async def _find_group_and_subgroup(
    session: AsyncSession,
    office_id: Optional[int],
    group_codes: Tuple[str, ...],
    subgroup_codes: Tuple[str, ...],
    fallback_group_name: str,
    fallback_primary_codes: Tuple[str, ...],
    fallback_nature: str,
) -> Tuple[int, Optional[int]]:
    # 1. Try Subgroup directly
    for sg_code in subgroup_codes:
        stmt = select(models.SubgroupInGroup).where(models.SubgroupInGroup.code == sg_code)
        if office_id is not None:
            o_sg = (await session.execute(stmt.where(models.SubgroupInGroup.issuing_office_id == office_id))).scalars().first()
            if o_sg:
                return o_sg.group_id, o_sg.id
        sg = (await session.execute(stmt)).scalars().first()
        if sg:
            return sg.group_id, sg.id

    # 2. Try Group directly
    for g_code in group_codes:
        stmt = select(models.GroupInPrimary).where(models.GroupInPrimary.code == g_code)
        if office_id is not None:
            o_g = (await session.execute(stmt.where(models.GroupInPrimary.issuing_office_id == office_id))).scalars().first()
            if o_g:
                return o_g.id, None
        g = (await session.execute(stmt)).scalars().first()
        if g:
            return g.id, None

    # 3. Try Primary Group to create GroupInPrimary cleanly
    pg = None
    for p_code in fallback_primary_codes:
        stmt = select(models.PrimaryGroup).where(models.PrimaryGroup.code == p_code)
        if office_id is not None:
            pg = (await session.execute(stmt.where(models.PrimaryGroup.issuing_office_id == office_id))).scalars().first()
        if not pg:
            pg = (await session.execute(stmt)).scalars().first()
        if pg:
            break

    if not pg:
        pg = (await session.execute(select(models.PrimaryGroup))).scalars().first()
    if not pg:
        pg = models.PrimaryGroup(
            issuing_office_id=office_id,
            name=fallback_group_name,
            code=fallback_primary_codes[0],
            nature=fallback_nature,
        )
        session.add(pg)
        await session.flush()

    grp = models.GroupInPrimary(
        issuing_office_id=office_id,
        name=fallback_group_name,
        code=group_codes[0],
        primary_group_id=pg.id,
    )
    session.add(grp)
    await session.flush()
    return grp.id, None


async def _ensure_core_account(
    session: AsyncSession,
    office_id: Optional[int],
    code: str,
    name: str,
    opening_type: str,
    group_codes: Tuple[str, ...],
    subgroup_codes: Tuple[str, ...],
    fallback_group_name: str,
    fallback_primary_codes: Tuple[str, ...],
    fallback_nature: str,
    alt_codes: Tuple[str, ...] = (),
) -> models.Account:
    codes = (code, *alt_codes)
    stmt = select(models.Account).where(models.Account.code.in_(codes), models.Account.is_active == True)
    if office_id is not None:
        acc = (await session.execute(stmt.where(models.Account.issuing_office_id == office_id))).scalars().first()
        if acc:
            return acc
    acc = (await session.execute(stmt.where(models.Account.issuing_office_id.is_(None)))).scalars().first()
    if not acc:
        acc = (await session.execute(stmt)).scalars().first()
    if acc:
        return acc

    group_id, subgroup_id = await _find_group_and_subgroup(
        session, office_id, group_codes, subgroup_codes, fallback_group_name, fallback_primary_codes, fallback_nature
    )
    acc = models.Account(
        issuing_office_id=office_id,
        name=name,
        code=code,
        group_id=group_id,
        subgroup_id=subgroup_id,
        opening_balance=Decimal("0.00"),
        opening_balance_type=opening_type,
        is_active=True,
    )
    session.add(acc)
    await session.flush()
    return acc


async def ensure_shared_wallet_account(
    session: AsyncSession,
    issuer_acc: models.FastagIssuerAccount,
) -> models.Account:
    if issuer_acc.wallet_account_id:
        acc = await session.get(models.Account, issuer_acc.wallet_account_id)
        if acc:
            return acc

    safe_code = f"FTW_{issuer_acc.id:04d}"
    acc = await _ensure_core_account(
        session=session,
        office_id=issuer_acc.issuing_office_id,
        code=safe_code,
        name=f"FASTag Wallet - {issuer_acc.account_label}",
        opening_type="DR",
        group_codes=("CA",),
        subgroup_codes=("CA_FASTAG_WALLET",),
        fallback_group_name="Current Assets",
        fallback_primary_codes=("ASSET",),
        fallback_nature="ASSET",
    )
    acc.ledger_type = master_ledger_service.VEHICLE_FASTAG_LEDGER_TYPE
    issuer_acc.wallet_account_id = acc.id
    await session.flush()
    return acc


async def resolve_wallet_account_for_row(
    session: AsyncSession,
    issuer_acc: models.FastagIssuerAccount,
    vehicle: Optional[models.CompanyVehicle],
    office_id: Optional[int],
) -> models.Account:
    if issuer_acc.wallet_mode == "PER_VEHICLE" and vehicle is not None:
        return await master_ledger_service.get_or_create_party_account(
            session=session,
            party_type="VEHICLE_FASTAG",
            party_id=vehicle.id,
            party_name=vehicle.vehicle_number,
            office_id=vehicle.issuing_office_id or office_id,
        )
    return await ensure_shared_wallet_account(session, issuer_acc)


async def get_employee_payable_account(
    session: AsyncSession,
    emp: models.EmployeeMaster,
    office_id: Optional[int],
) -> models.Account:
    return await _ensure_core_account(
        session=session,
        office_id=emp.issuing_office_id or office_id,
        code=f"EMP_PAY_{emp.id:04d}",
        name=f"Employee Payable - {emp.name}",
        opening_type="CR",
        group_codes=("CL",),
        subgroup_codes=("CL_OUTSTANDING_EXP", "CL_SUNDRY_CREDITORS"),
        fallback_group_name="Current Liabilities",
        fallback_primary_codes=("LIABILITY",),
        fallback_nature="LIABILITY",
    )


async def get_driver_payable_account(
    session: AsyncSession,
    drv: models.Driver,
    office_id: Optional[int],
) -> models.Account:
    return await _ensure_core_account(
        session=session,
        office_id=drv.issuing_office_id or office_id,
        code=f"DRV_PAY_{drv.id:04d}",
        name=f"Driver Payable - {drv.name}",
        opening_type="CR",
        group_codes=("CL",),
        subgroup_codes=("CL_OUTSTANDING_EXP", "CL_SUNDRY_CREDITORS"),
        fallback_group_name="Current Liabilities",
        fallback_primary_codes=("LIABILITY",),
        fallback_nature="LIABILITY",
    )


async def get_account_net_dr_balance(session: AsyncSession, account: models.Account) -> Decimal:
    open_bal = Decimal(str(account.opening_balance or "0.00"))
    net = open_bal if account.opening_balance_type == "DR" else -open_bal
    stmt = (
        select(
            func.coalesce(func.sum(models.LedgerEntry.debit_amount), Decimal("0.00")),
            func.coalesce(func.sum(models.LedgerEntry.credit_amount), Decimal("0.00")),
        )
        .join(models.Voucher, models.LedgerEntry.voucher_id == models.Voucher.id)
        .where(
            models.LedgerEntry.account_id == account.id,
            models.Voucher.is_void == False,
        )
    )
    dr_sum, cr_sum = (await session.execute(stmt)).one()
    net = (net + Decimal(str(dr_sum or "0.00")) - Decimal(str(cr_sum or "0.00"))).quantize(Decimal("0.01"))
    return net


async def _build_employee_or_driver_credit_lines(
    session: AsyncSession,
    source_type: str,
    employee_id: Optional[int],
    driver_id: Optional[int],
    amount: Decimal,
    office_id: Optional[int],
    narration: str,
) -> Tuple[List[Tuple[int, Decimal, Decimal, str]], Decimal, Decimal, Optional[int], Optional[int]]:
    """
    Implements Section 4 Imprest Split Hard Rule:
    - Employee Imprest / Driver Advance NEVER goes negative.
    - Deducts only up to available DR balance; any remainder goes to Employee / Driver Payable.
    - Returns (credit_lines, imprest_deducted, payable_amount, eff_employee_id, eff_driver_id).
    """
    if source_type in ("EMPLOYEE_IMPREST", "EMPLOYEE_OWN_POCKET"):
        if not employee_id:
            raise AppException(status_code=400, error_code="EMPLOYEE_REQUIRED", message="Please select an Employee from Employee Master.")
        emp = await session.get(models.EmployeeMaster, employee_id)
        if not emp:
            raise AppException(status_code=404, error_code="EMPLOYEE_NOT_FOUND", message="Selected employee not found.")

        imprest_used = Decimal("0.00")
        payable_amt = amount
        lines: List[Tuple[int, Decimal, Decimal, str]] = []

        if source_type == "EMPLOYEE_IMPREST":
            imp_acc = await master_ledger_service.get_or_create_party_account(
                session=session,
                party_type="EMPLOYEE",
                party_id=emp.id,
                party_name=emp.name,
                party_code=f"EMP_IMP_{emp.id:04d}",
                office_id=emp.issuing_office_id or office_id,
            )
            avail = await get_account_net_dr_balance(session, imp_acc)
            if avail > Decimal("0.00"):
                imprest_used = min(avail, amount).quantize(Decimal("0.01"))
                payable_amt = (amount - imprest_used).quantize(Decimal("0.01"))
                lines.append((imp_acc.id, Decimal("0.00"), imprest_used, f"{narration} [From Employee Imprest]"))

        if payable_amt > Decimal("0.00"):
            pay_acc = await get_employee_payable_account(session, emp, office_id)
            lines.append((pay_acc.id, Decimal("0.00"), payable_amt, f"{narration} [Payable to Employee]"))

        return lines, imprest_used, payable_amt, emp.id, None

    if source_type in ("DRIVER_ADVANCE", "DRIVER_OWN_POCKET"):
        if not driver_id:
            raise AppException(status_code=400, error_code="DRIVER_REQUIRED", message="Please select a Driver from Driver Master.")
        drv = await session.get(models.Driver, driver_id)
        if not drv:
            raise AppException(status_code=404, error_code="DRIVER_NOT_FOUND", message="Selected driver not found.")

        adv_used = Decimal("0.00")
        payable_amt = amount
        lines = []

        if source_type == "DRIVER_ADVANCE":
            drv_acc = await master_ledger_service.get_or_create_party_account(
                session=session,
                party_type="DRIVER",
                party_id=drv.id,
                party_name=drv.name,
                office_id=drv.issuing_office_id or office_id,
            )
            avail = await get_account_net_dr_balance(session, drv_acc)
            if avail > Decimal("0.00"):
                adv_used = min(avail, amount).quantize(Decimal("0.01"))
                payable_amt = (amount - adv_used).quantize(Decimal("0.01"))
                lines.append((drv_acc.id, Decimal("0.00"), adv_used, f"{narration} [From Driver Advance]"))

        if payable_amt > Decimal("0.00"):
            pay_acc = await get_driver_payable_account(session, drv, office_id)
            lines.append((pay_acc.id, Decimal("0.00"), payable_amt, f"{narration} [Payable to Driver]"))

        return lines, adv_used, payable_amt, None, drv.id

    raise AppException(status_code=400, error_code="INVALID_RECHARGE_SOURCE", message=f"Unsupported source '{source_type}'.")


async def _get_core_ledger_accounts(session: AsyncSession, office_id: Optional[int]) -> Dict[str, models.Account]:
    toll_exp = await _ensure_core_account(
        session, office_id, "ACC_TOLL_EXP", "FASTag & Toll Expense", "DR",
        ("EXP", "INDIRECT_EXP"), ("EXP_TOLL_FASTAG",), "Direct / Trip Expenses", ("EXPENSE",), "EXPENSE",
        alt_codes=("EXP_TOLL_FASTAG",),
    )
    bank_charges = await _ensure_core_account(
        session, office_id, "ACC_BANK_CHARGES_EXP", "Bank & FASTag Charges", "DR",
        ("EXP", "INDIRECT_EXP"), ("EXP_BANK_CHARGES",), "Indirect Expenses", ("EXPENSE",), "EXPENSE",
        alt_codes=("EXP_BANK_CHARGES",),
    )
    cash_acc = await _ensure_core_account(
        session, office_id, "ACC_CASH", "Cash-in-Hand", "DR",
        ("CA",), ("CA_CASH",), "Current Assets", ("ASSET",), "ASSET",
        alt_codes=("CASH_IN_HAND",),
    )
    suspense_acc = await _ensure_core_account(
        session, office_id, "ACC_FASTAG_SUSPENSE", "FASTag Recharge Suspense", "CR",
        ("SUSPENSE", "CL"), (), "Suspense A/c", ("SUSPENSE", "LIABILITY"), "LIABILITY",
    )
    gst_parked = await _ensure_core_account(
        session, office_id, "ACC_FASTAG_GST_PARKED", "FASTag Unclaimed Tax (CA Review)", "DR",
        ("CA", "SUSPENSE"), ("CA_PREPAID_EXP",), "Current Assets", ("ASSET",), "ASSET",
    )
    deposit_acc = await _ensure_core_account(
        session, office_id, "ACC_FASTAG_DEPOSIT", "FASTag Security Deposit", "DR",
        ("CA",), ("CA_PREPAID_EXP",), "Current Assets", ("ASSET",), "ASSET",
    )
    xfer_clearing = await _ensure_core_account(
        session, office_id, "ACC_FASTAG_XFER_CLEARING", "FASTag Inter-Vehicle Transfer Clearing", "DR",
        ("SUSPENSE", "CA"), (), "Suspense A/c", ("SUSPENSE", "ASSET"), "ASSET",
    )
    return {
        "toll_exp": toll_exp,
        "bank_charges": bank_charges,
        "cash": cash_acc,
        "suspense": suspense_acc,
        "gst_parked": gst_parked,
        "deposit": deposit_acc,
        "xfer_clearing": xfer_clearing,
    }


async def _allocate_fastag_claim_number(session: AsyncSession, office_id: Optional[int]) -> str:
    return await _allocate_trip_number(
        session,
        document_type="FASTAG_REIMB",
        manual_number=None,
        issuing_office_id=office_id,
        series_id=None,
        fallback_prefix="FTR",
        model_cls=models.FastagReimbursementClaim,
        number_col=models.FastagReimbursementClaim.claim_number,
    )


def _row_needs_vehicle_mapping(row: models.FastagImportRow) -> bool:
    if row.company_vehicle_id:
        return False
    if row.row_type in ("TOLL", "REFUND", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED"):
        return bool(row.vehicle_no_norm or row.tag_id)
    if row.row_type == "RECHARGE":
        return bool(row.vehicle_no_norm)
    return False


def _row_has_non_vehicle_review_question(row: models.FastagImportRow) -> bool:
    if row.row_type == "OTHER":
        return True
    if row.balance_chain_valid is False:
        return True
    if row.row_type in ("TOLL", "REFUND") and row.trip_match_status == "MULTIPLE" and not row.lr_id:
        return True
    if row.row_type == "RECHARGE" and not row.recharge_source:
        return True
    return False


def recompute_batch_review_counts(batch: models.FastagImportBatch) -> None:
    """Compute plate-level unknown vehicle count and decision-level review count."""
    unknown_plates = set()
    non_vehicle_review_rows = 0
    unassigned_trips = 0
    for r in batch.rows:
        if r.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED", "POSTED", "REVERSED"):
            continue
        if _row_needs_vehicle_mapping(r):
            plate_key = r.vehicle_no_norm or f"TAG:{normalize_vehicle_number(r.tag_id)}"
            unknown_plates.add(plate_key)
        if _row_has_non_vehicle_review_question(r):
            non_vehicle_review_rows += 1
        if r.row_type == "TOLL" and not r.lr_id:
            unassigned_trips += 1
    batch.unknown_vehicle_count = len(unknown_plates)
    batch.review_pending_count = len(unknown_plates) + non_vehicle_review_rows
    batch.unassigned_trip_count = unassigned_trips


async def apply_review_decisions(
    session: AsyncSession,
    batch: models.FastagImportBatch,
    decisions: List[Any],
    user: Optional[models.User] = None,
) -> models.FastagImportBatch:
    rows_by_id = {r.id: r for r in batch.rows}
    existing_aliases = {
        (a.alias_type, a.normalized_value)
        for a in (
            await session.execute(
                select(models.FastagVehicleAlias).where(
                    models.FastagVehicleAlias.issuing_office_id == batch.issuing_office_id
                )
            )
        ).scalars().all()
    }
    veh_cache: Dict[int, models.CompanyVehicle] = {}
    audited_row_ids = set()

    for dec in decisions:
        row = rows_by_id.get(dec.row_id)
        if not row or row.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED", "POSTED", "REVERSED"):
            continue

        before = {
            "row_type": row.row_type,
            "company_vehicle_id": row.company_vehicle_id,
            "lr_id": row.lr_id,
            "recharge_source": row.recharge_source,
            "status": row.status,
        }

        if getattr(dec, "edited_amount", None) is not None and dec.edited_amount > Decimal("0.00"):
            row.amount = Decimal(str(dec.edited_amount)).quantize(Decimal("0.01"))
        if getattr(dec, "edited_running_balance", None) is not None:
            row.running_balance = Decimal(str(dec.edited_running_balance)).quantize(Decimal("0.01"))
            row.balance_chain_valid = True
            row.balance_chain_error = None

        if getattr(dec, "row_type", None) and row.row_type == "OTHER":
            allowed_types = ("TOLL", "RECHARGE", "REFUND", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED")
            nt = dec.row_type.upper()
            if nt not in allowed_types:
                raise AppException(status_code=400, error_code="INVALID_ROW_TYPE", message=f"Invalid row classification '{nt}'.")
            row.row_type = nt

        if getattr(dec, "company_vehicle_id", None):
            veh = veh_cache.get(dec.company_vehicle_id)
            if veh is None:
                veh = await session.get(models.CompanyVehicle, dec.company_vehicle_id)
                if not veh:
                    raise AppException(status_code=404, error_code="VEHICLE_NOT_FOUND", message="Selected vehicle does not exist.")
                veh_cache[dec.company_vehicle_id] = veh

            # Propagate plate/tag decision across every matching row in this batch.
            target_veh_norm = row.vehicle_no_norm
            target_tag_norm = normalize_vehicle_number(row.tag_id)
            matching_rows = [
                r for r in batch.rows
                if r.status not in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED", "POSTED", "REVERSED")
                and (
                    r.id == row.id
                    or (target_veh_norm and r.vehicle_no_norm == target_veh_norm)
                    or (target_tag_norm and normalize_vehicle_number(r.tag_id) == target_tag_norm)
                )
            ]
            save_alias = getattr(dec, "save_vehicle_alias", True)
            for mr in matching_rows:
                mr.company_vehicle_id = veh.id
                if save_alias:
                    if mr.vehicle_no_norm and ("VEHICLE_NO", mr.vehicle_no_norm) not in existing_aliases:
                        existing_aliases.add(("VEHICLE_NO", mr.vehicle_no_norm))
                        session.add(models.FastagVehicleAlias(
                            issuing_office_id=batch.issuing_office_id,
                            company_vehicle_id=veh.id,
                            alias_type="VEHICLE_NO",
                            normalized_value=mr.vehicle_no_norm,
                            raw_value=mr.vehicle_no_raw,
                            created_by_id=user.id if user else None,
                        ))
                    if mr.tag_id:
                        tn = normalize_vehicle_number(mr.tag_id)
                        if tn and ("TAG_ID", tn) not in existing_aliases:
                            existing_aliases.add(("TAG_ID", tn))
                            session.add(models.FastagVehicleAlias(
                                issuing_office_id=batch.issuing_office_id,
                                company_vehicle_id=veh.id,
                                alias_type="TAG_ID",
                                normalized_value=tn,
                                raw_value=mr.tag_id,
                                created_by_id=user.id if user else None,
                            ))

        if getattr(dec, "lr_id", None):
            lr = await session.get(models.LR, dec.lr_id)
            if not lr:
                raise AppException(status_code=404, error_code="LR_NOT_FOUND", message="Selected trip/LR not found.")
            row.lr_id = lr.id
            row.own_truck_challan_id = lr.own_truck_challan.id if getattr(lr, "own_truck_challan", None) else None
            row.trip_match_status = "MATCHED"
        elif getattr(dec, "mark_trip_unassigned", False):
            row.lr_id = None
            row.own_truck_challan_id = None
            row.trip_match_status = "UNASSIGNED"
            row.review_resolution = "UNASSIGNED"

        if getattr(dec, "target_account_id", None):
            row.target_account_id = dec.target_account_id

        if getattr(dec, "proof_attachment", None):
            row.proof_attachment = dec.proof_attachment

        if row.row_type == "RECHARGE":
            if getattr(dec, "mark_suspense", False) or dec.recharge_source == "SUSPENSE":
                row.recharge_source = "SUSPENSE"
                row.review_resolution = "SUSPENSE"
            elif getattr(dec, "recharge_source", None):
                row.recharge_source = dec.recharge_source
                row.company_bank_account_id = dec.company_bank_account_id
                row.employee_id = dec.employee_id
                row.driver_id = dec.driver_id
                row.review_resolution = "MAPPED"

                if getattr(dec, "save_payer_alias", False) and row.payer_alias_key:
                    pa_src = dec.recharge_source
                    if pa_src in ("EMPLOYEE_OWN_POCKET",):
                        pa_src = "EMPLOYEE_IMPREST"
                    if pa_src in ("DRIVER_OWN_POCKET",):
                        pa_src = "DRIVER_ADVANCE"
                    existing_pa = (await session.execute(
                        select(models.FastagPayerAlias).where(
                            models.FastagPayerAlias.issuing_office_id == batch.issuing_office_id,
                            models.FastagPayerAlias.normalized_pattern == row.payer_alias_key,
                        )
                    )).scalars().first()
                    if existing_pa:
                        existing_pa.source_type = pa_src
                        existing_pa.company_bank_account_id = dec.company_bank_account_id
                        existing_pa.employee_id = dec.employee_id
                        existing_pa.driver_id = dec.driver_id
                    else:
                        session.add(models.FastagPayerAlias(
                            issuing_office_id=batch.issuing_office_id,
                            normalized_pattern=row.payer_alias_key,
                            source_type=pa_src,
                            company_bank_account_id=dec.company_bank_account_id,
                            employee_id=dec.employee_id,
                            driver_id=dec.driver_id,
                            created_by_id=user.id if user else None,
                        ))

        after = {
            "row_type": row.row_type,
            "company_vehicle_id": row.company_vehicle_id,
            "lr_id": row.lr_id,
            "recharge_source": row.recharge_source,
            "status": row.status,
        }
        if before != after and row.id not in audited_row_ids:
            audited_row_ids.add(row.id)
            await record_audit(
                session, batch.issuing_office_id, "IMPORT_ROW", row.id, "RESOLVE_REVIEW_ROW", user,
                before_state=before,
                after_state=after,
            )

    # Recompute review state across all active rows (including propagated plate rows)
    for r in batch.rows:
        if r.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED", "POSTED", "REVERSED"):
            continue
        still_needs = _row_needs_vehicle_mapping(r) or _row_has_non_vehicle_review_question(r)
        r.needs_review = still_needs
        r.review_resolved = not still_needs
        if not still_needs:
            r.status = "READY"
            if not r.review_resolution:
                r.review_resolution = "MAPPED"

    recompute_batch_review_counts(batch)
    await session.flush()
    return batch


async def discard_import_batch(
    session: AsyncSession,
    batch: models.FastagImportBatch,
    user: Optional[models.User] = None,
) -> None:
    """Discard an unposted preview/mapping batch so abandoned drafts do not pollute workspace."""
    if batch.status not in ("NEEDS_MAPPING", "IN_REVIEW", "REJECTED"):
        raise AppException(
            status_code=400,
            error_code="CANNOT_DISCARD_BATCH",
            message=f"Only unposted preview batches can be discarded (current status: {batch.status}).",
        )
    batch_id = batch.id
    batch_number = batch.batch_number
    prev_status = batch.status
    office_id = batch.issuing_office_id
    await session.delete(batch)
    await session.flush()
    await record_audit(
        session, office_id, "IMPORT_BATCH", batch_id, "DISCARD_IMPORT_BATCH", user,
        before_state={"batch_number": batch_number, "status": prev_status},
        notes=f"Discarded unposted preview batch {batch_number}",
    )


async def _resolve_bank_credit_account_id(
    session: AsyncSession,
    office_id: Optional[int],
    company_bank_account_id: Optional[int],
    row_number: Optional[int] = None,
) -> Tuple[int, Optional[int]]:
    if company_bank_account_id:
        bank_obj = await session.get(models.CompanyBankAccount, company_bank_account_id)
        if bank_obj and bank_obj.account_id:
            return bank_obj.account_id, bank_obj.id

    cba_stmt = select(models.CompanyBankAccount).where(models.CompanyBankAccount.is_active == True)
    if office_id is not None:
        cba_stmt = cba_stmt.where(models.CompanyBankAccount.issuing_office_id == office_id)
    for b in (await session.execute(cba_stmt.order_by(models.CompanyBankAccount.id))).scalars().all():
        if b.account_id:
            return b.account_id, b.id

    bank_acc = await _ensure_core_account(
        session=session,
        office_id=office_id,
        code="ACC_BANK_CORP",
        name="Company Bank Account (Corporate Banking)",
        opening_type="DR",
        group_codes=("CA",),
        subgroup_codes=("CA_BANK",),
        fallback_group_name="Current Assets",
        fallback_primary_codes=("ASSET",),
        fallback_nature="ASSET",
        alt_codes=("ACC_ICICI_BANK", "ACC_HDFC_BANK", "ACC_BANK"),
    )
    return bank_acc.id, company_bank_account_id


async def post_import_batch(
    session: AsyncSession,
    batch: models.FastagImportBatch,
    req_decisions: List[Any],
    confirm_pdf_preview: bool,
    user: Optional[models.User] = None,
) -> models.FastagImportBatch:
    if batch.status == "POSTED":
        raise AppException(status_code=400, error_code="BATCH_ALREADY_POSTED", message="This statement batch is already posted.")
    if batch.status in ("UNDONE", "REJECTED"):
        raise AppException(status_code=400, error_code="BATCH_NOT_POSTABLE", message=f"Cannot post batch in status {batch.status}.")

    if req_decisions:
        await apply_review_decisions(session, batch, req_decisions, user=user)

    if batch.is_pdf and batch.requires_preview_confirmation and not confirm_pdf_preview:
        raise AppException(
            status_code=400,
            error_code="PDF_PREVIEW_CONFIRMATION_REQUIRED",
            message="PDF statements require explicit preview confirmation before posting.",
        )

    # Re-verify balance chain if PDF / edited amounts
    if not batch.reconciliation_passed:
        has_fixed_chain = all(r.balance_chain_valid is not False for r in batch.rows)
        # Only clear reconciliation block if mismatch was exclusively a row-level running balance issue now resolved
        if not has_fixed_chain or (batch.reconciliation_diff and abs(batch.reconciliation_diff) >= Decimal("0.01")):
            raise AppException(
                status_code=400,
                error_code="RECONCILIATION_FAILED",
                message=f"Reconciliation failed ({batch.reconciliation_message}). Nothing posted.",
            )
        batch.reconciliation_passed = True

    unresolved = [r for r in batch.rows if r.status == "NEEDS_REVIEW"]
    if unresolved:
        raise AppException(
            status_code=400,
            error_code="UNRESOLVED_REVIEW_ROWS",
            message=f"{len(unresolved)} row(s) still need review before posting.",
        )

    issuer_acc = await session.get(models.FastagIssuerAccount, batch.issuer_account_id)
    if not issuer_acc:
        raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Selected FASTag issuer account not found.")

    office_id = batch.issuing_office_id
    core_accs = await _get_core_ledger_accounts(session, office_id)
    if batch.is_pdf:
        batch.preview_confirmed = True

    # Atomic savepoint/transaction posting
    async with session.begin_nested():
        posted_cnt = 0
        dup_cnt = batch.duplicate_skipped_count

        # Prefetch existing active tokens, vehicles, and resolved wallets to avoid N+1 roundtrips on large batches
        existing_token_rows = (
            await session.execute(
                select(models.FastagImportRow.active_dedup_token, models.FastagImportRow.id).where(
                    models.FastagImportRow.issuer_account_id == issuer_acc.id,
                    models.FastagImportRow.active_dedup_token.isnot(None),
                )
            )
        ).all()
        existing_tokens_map: Dict[str, int] = {tok: rid for tok, rid in existing_token_rows if tok}
        veh_cache: Dict[int, models.CompanyVehicle] = {}
        wallet_cache: Dict[Optional[int], models.Account] = {}
        bank_cache: Dict[Optional[int], Tuple[int, Optional[int]]] = {}

        for row in batch.rows:
            if row.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED", "REVERSED", "POSTED"):
                continue

            # Race-safe duplicate check right before posting
            token = f"{issuer_acc.id}:{row.dedup_key}"
            dup_row_id = existing_tokens_map.get(token)
            if dup_row_id:
                row.status = "DUPLICATE_SKIPPED"
                row.duplicate_of_row_id = dup_row_id
                dup_cnt += 1
                continue

            veh = None
            if row.company_vehicle_id:
                veh = veh_cache.get(row.company_vehicle_id)
                if veh is None:
                    veh = await session.get(models.CompanyVehicle, row.company_vehicle_id)
                    if veh is not None:
                        veh_cache[row.company_vehicle_id] = veh
            w_key = veh.id if (issuer_acc.wallet_mode == "PER_VEHICLE" and veh is not None) else None
            wallet_acc = wallet_cache.get(w_key)
            if wallet_acc is None:
                wallet_acc = await resolve_wallet_account_for_row(session, issuer_acc, veh, office_id)
                wallet_cache[w_key] = wallet_acc
            veh_label = veh.vehicle_number if veh else (row.vehicle_no_raw or row.tag_id or "FLEET")
            txn_date = row.txn_date or date.today()
            amt = Decimal(str(row.amount or "0.00")).quantize(Decimal("0.01"))
            if amt <= Decimal("0.00"):
                row.status = "ZERO_SKIPPED"
                continue

            ref_no = row.txn_id or row.plaza_code or batch.batch_number
            base_narr = (
                f"[{batch.batch_number} #{row.row_number}] {row.row_type} | {veh_label}"
                + (f" | {row.plaza_code}" if row.plaza_code else "")
                + (f" | Ref: {row.txn_id}" if row.txn_id else "")
                + (f" | {row.description}" if row.description else "")
            )[:450]

            voucher: Optional[models.Voucher] = None

            if row.row_type == "TOLL":
                fe_no = await _allocate_trip_number(
                    session,
                    document_type="FASTAG_EXPENSE",
                    manual_number=None,
                    issuing_office_id=office_id,
                    series_id=None,
                    fallback_prefix="FE",
                    model_cls=models.FastagExpense,
                    number_col=models.FastagExpense.expense_number,
                )
                lr_obj = await session.get(models.LR, row.lr_id) if row.lr_id else None
                fe = models.FastagExpense(
                    expense_number=fe_no[:50],
                    expense_date=txn_date,
                    issuing_office_id=office_id,
                    lr_id=row.lr_id,
                    trip_no=lr_obj.lr_number[:100] if lr_obj else None,
                    vehicle_number=veh_label[:20],
                    from_location=row.plaza_code[:150] if row.plaza_code else None,
                    from_date=txn_date,
                    to_date=txn_date,
                    amount=amt,
                    status="POSTED",
                    is_void=False,
                    created_by_user_id=user.id if user else None,
                    remarks=base_narr,
                )
                session.add(fe)
                await session.flush()

                session.add_all([
                    models.FastagExpenseLine(
                        fastag_expense_id=fe.id,
                        account_id=core_accs["toll_exp"].id,
                        ref_no=ref_no[:100] if ref_no else None,
                        dr_cr="DR",
                        amount=amt,
                        narration=base_narr[:255],
                    ),
                    models.FastagExpenseLine(
                        fastag_expense_id=fe.id,
                        account_id=wallet_acc.id,
                        ref_no=ref_no[:100] if ref_no else None,
                        dr_cr="CR",
                        amount=amt,
                        narration=base_narr[:255],
                    ),
                ])

                voucher = await _sync_voucher_ledger(
                    session=session,
                    existing_voucher_id=None,
                    voucher_number=fe_no,
                    voucher_type=models.VoucherType.FASTAG_EXPENSE.value,
                    voucher_date=txn_date,
                    party_name=veh_label,
                    party_type="COMPANY_VEHICLE",
                    reference_number=ref_no[:100],
                    total_amount=amt,
                    narration=base_narr,
                    issuing_office_id=office_id,
                    lr_id=row.lr_id,
                    hire_challan_id=None,
                    vendor_id=None,
                    driver_id=veh.default_driver_id if veh else None,
                    account_id=core_accs["toll_exp"].id,
                    company_bank_account_id=None,
                    ledger_lines=[
                        (core_accs["toll_exp"].id, amt, Decimal("0.00"), base_narr),
                        (wallet_acc.id, Decimal("0.00"), amt, base_narr),
                    ],
                    own_truck_challan_id=row.own_truck_challan_id,
                    company_vehicle_id=row.company_vehicle_id,
                    cost_center=normalize_vehicle_number(veh_label),
                )
                if voucher:
                    fe.voucher_id = voucher.id
                    row.voucher_id = voucher.id
                row.fastag_expense_id = fe.id

            elif row.row_type == "REFUND":
                jv_no = await _allocate_trip_number(
                    session, "GENERAL_VOUCHER", None, office_id, None, "JV",
                    models.Voucher, models.Voucher.voucher_number,
                )
                voucher = await _sync_voucher_ledger(
                    session=session,
                    existing_voucher_id=None,
                    voucher_number=jv_no,
                    voucher_type=models.VoucherType.JOURNAL_VOUCHER.value,
                    voucher_date=txn_date,
                    party_name=veh_label,
                    party_type="COMPANY_VEHICLE",
                    reference_number=ref_no[:100],
                    total_amount=amt,
                    narration=base_narr,
                    issuing_office_id=office_id,
                    lr_id=row.lr_id,
                    hire_challan_id=None,
                    vendor_id=None,
                    driver_id=None,
                    account_id=wallet_acc.id,
                    company_bank_account_id=None,
                    ledger_lines=[
                        (wallet_acc.id, amt, Decimal("0.00"), base_narr),
                        (core_accs["toll_exp"].id, Decimal("0.00"), amt, base_narr),
                    ],
                    own_truck_challan_id=row.own_truck_challan_id,
                    company_vehicle_id=row.company_vehicle_id,
                    cost_center=normalize_vehicle_number(veh_label),
                )
                if voucher:
                    row.voucher_id = voucher.id

            elif row.row_type == "RECHARGE":
                src = row.recharge_source or "SUSPENSE"
                cr_lines: List[Tuple[int, Decimal, Decimal, str]] = []
                v_type = models.VoucherType.CONTRA_VOUCHER.value
                v_prefix = "CN"
                doc_type = "CONTRA_VOUCHER"
                bank_acc_id = row.company_bank_account_id
                imprest_used = Decimal("0.00")
                payable_amt = Decimal("0.00")
                eff_emp_id: Optional[int] = None
                eff_drv_id: Optional[int] = None

                if src in ("COMPANY_BANK", "AUTO_BANK_MATCHED"):
                    b_cache_hit = bank_cache.get(row.company_bank_account_id)
                    if b_cache_hit is None:
                        b_cache_hit = await _resolve_bank_credit_account_id(
                            session, office_id, row.company_bank_account_id, row.row_number
                        )
                        bank_cache[row.company_bank_account_id] = b_cache_hit
                    bank_ledger_id, bank_acc_id = b_cache_hit
                    cr_lines.append((bank_ledger_id, Decimal("0.00"), amt, base_narr))
                elif src == "COMPANY_CASH":
                    cr_lines.append((core_accs["cash"].id, Decimal("0.00"), amt, base_narr))
                elif src in ("EMPLOYEE_IMPREST", "EMPLOYEE_OWN_POCKET", "DRIVER_ADVANCE", "DRIVER_OWN_POCKET"):
                    v_type = models.VoucherType.JOURNAL_VOUCHER.value
                    v_prefix = "JV"
                    doc_type = "GENERAL_VOUCHER"
                    cr_lines, imprest_used, payable_amt, eff_emp_id, eff_drv_id = await _build_employee_or_driver_credit_lines(
                        session, src, row.employee_id, row.driver_id, amt, office_id, base_narr
                    )
                else:
                    v_type = models.VoucherType.JOURNAL_VOUCHER.value
                    v_prefix = "JV"
                    doc_type = "GENERAL_VOUCHER"
                    cr_lines.append((core_accs["suspense"].id, Decimal("0.00"), amt, f"{base_narr} [Recharge Source Suspense]"))

                v_no = await _allocate_trip_number(
                    session, doc_type, None, office_id, None, v_prefix,
                    models.Voucher, models.Voucher.voucher_number,
                )
                ledger_lines = [(wallet_acc.id, amt, Decimal("0.00"), base_narr), *cr_lines]
                voucher = await _sync_voucher_ledger(
                    session=session,
                    existing_voucher_id=None,
                    voucher_number=v_no,
                    voucher_type=v_type,
                    voucher_date=txn_date,
                    party_name=veh_label,
                    party_type="EMPLOYEE" if eff_emp_id else ("DRIVER" if eff_drv_id else "OTHER"),
                    reference_number=ref_no[:100],
                    total_amount=amt,
                    narration=base_narr,
                    issuing_office_id=office_id,
                    lr_id=None,
                    hire_challan_id=None,
                    vendor_id=None,
                    driver_id=eff_drv_id,
                    account_id=wallet_acc.id,
                    company_bank_account_id=bank_acc_id,
                    ledger_lines=ledger_lines,
                    company_vehicle_id=row.company_vehicle_id,
                    cost_center=normalize_vehicle_number(veh_label),
                )
                if voucher:
                    row.voucher_id = voucher.id
                    if row.bank_statement_line_id:
                        bl = await session.get(models.BankStatementLine, row.bank_statement_line_id)
                        if bl and bl.matched_voucher_id is None:
                            bl.matched_voucher_id = voucher.id
                            bl.matched_voucher_number = voucher.voucher_number
                            bl.status = "MATCHED"

                # Automatically create Reimbursement Claim whenever Employee/Driver has > 0 Payable
                if payable_amt > Decimal("0.00") and (eff_emp_id or eff_drv_id):
                    claim_no = await _allocate_fastag_claim_number(session, office_id)
                    session.add(
                        models.FastagReimbursementClaim(
                            claim_number=claim_no[:50],
                            issuing_office_id=office_id,
                            import_row_id=row.id,
                            batch_id=batch.id,
                            claimant_type="EMPLOYEE" if eff_emp_id else "DRIVER",
                            employee_id=eff_emp_id,
                            driver_id=eff_drv_id,
                            claimant_user_id=user.id if user else None,
                            claim_date=txn_date,
                            recharge_amount=amt,
                            imprest_deducted_amount=imprest_used,
                            payable_amount=payable_amt,
                            paid_amount=Decimal("0.00"),
                            proof_attachment=row.proof_attachment,
                            status="PENDING_APPROVAL",
                            accrual_voucher_id=voucher.id if voucher else None,
                        )
                    )

            elif row.row_type == "FEE":
                jv_no = await _allocate_trip_number(
                    session, "GENERAL_VOUCHER", None, office_id, None, "JV",
                    models.Voucher, models.Voucher.voucher_number,
                )
                voucher = await _sync_voucher_ledger(
                    session=session,
                    existing_voucher_id=None,
                    voucher_number=jv_no,
                    voucher_type=models.VoucherType.JOURNAL_VOUCHER.value,
                    voucher_date=txn_date,
                    party_name=veh_label,
                    party_type="OTHER",
                    reference_number=ref_no[:100],
                    total_amount=amt,
                    narration=base_narr,
                    issuing_office_id=office_id,
                    lr_id=None,
                    hire_challan_id=None,
                    vendor_id=None,
                    driver_id=None,
                    account_id=core_accs["bank_charges"].id,
                    company_bank_account_id=None,
                    ledger_lines=[
                        (core_accs["bank_charges"].id, amt, Decimal("0.00"), base_narr),
                        (wallet_acc.id, Decimal("0.00"), amt, base_narr),
                    ],
                    company_vehicle_id=row.company_vehicle_id,
                    cost_center=normalize_vehicle_number(veh_label),
                )
                if voucher:
                    row.voucher_id = voucher.id

            elif row.row_type == "TRANSFER":
                if issuer_acc.wallet_mode == "PER_VEHICLE":
                    jv_no = await _allocate_trip_number(
                        session, "GENERAL_VOUCHER", None, office_id, None, "JV",
                        models.Voucher, models.Voucher.voucher_number,
                    )
                    lines_xfer = (
                        [(wallet_acc.id, amt, Decimal("0.00"), base_narr), (core_accs["xfer_clearing"].id, Decimal("0.00"), amt, base_narr)]
                        if row.dr_cr == "CR"
                        else [(core_accs["xfer_clearing"].id, amt, Decimal("0.00"), base_narr), (wallet_acc.id, Decimal("0.00"), amt, base_narr)]
                    )
                    voucher = await _sync_voucher_ledger(
                        session=session,
                        existing_voucher_id=None,
                        voucher_number=jv_no,
                        voucher_type=models.VoucherType.JOURNAL_VOUCHER.value,
                        voucher_date=txn_date,
                        party_name=veh_label,
                        party_type="OTHER",
                        reference_number=ref_no[:100],
                        total_amount=amt,
                        narration=base_narr,
                        issuing_office_id=office_id,
                        lr_id=None,
                        hire_challan_id=None,
                        vendor_id=None,
                        driver_id=None,
                        account_id=wallet_acc.id,
                        company_bank_account_id=None,
                        ledger_lines=lines_xfer,
                        company_vehicle_id=row.company_vehicle_id,
                    )
                    if voucher:
                        row.voucher_id = voucher.id
                # In SHARED_POOL mode, inter-vehicle rebalance inside the same wallet is net zero and marked POSTED cleanly.

            elif row.row_type == "DEPOSIT":
                target_acc_id = row.target_account_id or core_accs["deposit"].id
                jv_no = await _allocate_trip_number(
                    session, "GENERAL_VOUCHER", None, office_id, None, "JV",
                    models.Voucher, models.Voucher.voucher_number,
                )
                lines_dep = (
                    [(target_acc_id, amt, Decimal("0.00"), base_narr), (wallet_acc.id, Decimal("0.00"), amt, base_narr)]
                    if row.dr_cr == "DR"
                    else [(wallet_acc.id, amt, Decimal("0.00"), base_narr), (target_acc_id, Decimal("0.00"), amt, base_narr)]
                )
                voucher = await _sync_voucher_ledger(
                    session=session,
                    existing_voucher_id=None,
                    voucher_number=jv_no,
                    voucher_type=models.VoucherType.JOURNAL_VOUCHER.value,
                    voucher_date=txn_date,
                    party_name=veh_label,
                    party_type="OTHER",
                    reference_number=ref_no[:100],
                    total_amount=amt,
                    narration=base_narr,
                    issuing_office_id=office_id,
                    lr_id=None,
                    hire_challan_id=None,
                    vendor_id=None,
                    driver_id=None,
                    account_id=target_acc_id,
                    company_bank_account_id=None,
                    ledger_lines=lines_dep,
                    company_vehicle_id=row.company_vehicle_id,
                )
                if voucher:
                    row.voucher_id = voucher.id

            elif row.row_type == "TAX_PARKED":
                # Hard rule (§4): Never auto-create GST ITC; park in CA-review account unless CA explicitly configured one
                park_acc_id = row.target_account_id or core_accs["gst_parked"].id
                jv_no = await _allocate_trip_number(
                    session, "GENERAL_VOUCHER", None, office_id, None, "JV",
                    models.Voucher, models.Voucher.voucher_number,
                )
                voucher = await _sync_voucher_ledger(
                    session=session,
                    existing_voucher_id=None,
                    voucher_number=jv_no,
                    voucher_type=models.VoucherType.JOURNAL_VOUCHER.value,
                    voucher_date=txn_date,
                    party_name=veh_label,
                    party_type="OTHER",
                    reference_number=ref_no[:100],
                    total_amount=amt,
                    narration=f"{base_narr} [Tax Parked - No Auto ITC]",
                    issuing_office_id=office_id,
                    lr_id=None,
                    hire_challan_id=None,
                    vendor_id=None,
                    driver_id=None,
                    account_id=park_acc_id,
                    company_bank_account_id=None,
                    ledger_lines=[
                        (park_acc_id, amt, Decimal("0.00"), f"{base_narr} [Tax Parked - No Auto ITC]"),
                        (wallet_acc.id, Decimal("0.00"), amt, base_narr),
                    ],
                    company_vehicle_id=row.company_vehicle_id,
                )
                if voucher:
                    row.voucher_id = voucher.id

            row.active_dedup_token = token
            existing_tokens_map[token] = row.id
            row.status = "POSTED"
            posted_cnt += 1

        batch.duplicate_skipped_count = dup_cnt
        batch.posted_count = posted_cnt
        batch.review_pending_count = 0
        batch.status = "POSTED"
        batch.posted_by_id = user.id if user else None
        batch.posted_at = datetime.now(timezone.utc)

        if batch.closing_balance is not None:
            issuer_acc.last_statement_closing_balance = batch.closing_balance
        valid_dates = [r.txn_date for r in batch.rows if r.txn_date]
        if valid_dates:
            issuer_acc.last_statement_date = max(valid_dates)

        await record_audit(
            session, office_id, "IMPORT_BATCH", batch.id, "POST_IMPORT_BATCH", user,
            before_state={"status": "IN_REVIEW"},
            after_state={"status": "POSTED", "posted_count": posted_cnt, "duplicate_skipped": dup_cnt},
            notes=f"Posted {posted_cnt} rows from {batch.file_name} (skipped {dup_cnt} duplicates)",
        )

    await session.flush()
    return batch


async def undo_import_batch(
    session: AsyncSession,
    batch: models.FastagImportBatch,
    reason: str,
    user: Optional[models.User] = None,
) -> models.FastagImportBatch:
    if batch.status != "POSTED":
        raise AppException(status_code=400, error_code="CANNOT_UNDO_BATCH", message="Only posted batches can be undone.")

    # Guard against undoing batches whose reimbursement claims have already been approved or repaid
    claims = (await session.execute(
        select(models.FastagReimbursementClaim).where(models.FastagReimbursementClaim.batch_id == batch.id)
    )).scalars().all()
    for c in claims:
        if c.status in ("APPROVED", "PAID") or c.repayment_voucher_id is not None:
            raise AppException(
                status_code=400,
                error_code="UNDO_BLOCKED_BY_SETTLED_CLAIM",
                message=f"Cannot undo batch: reimbursement claim {c.claim_number} is already {c.status}. Reverse downstream repayment first.",
            )

    # Also guard if suspense was already cleared into a downstream voucher
    for r in batch.rows:
        if r.suspense_cleared and r.suspense_cleared_voucher_id:
            v_clr = await session.get(models.Voucher, r.suspense_cleared_voucher_id)
            if v_clr and not v_clr.is_void:
                await _void_linked_voucher(session, v_clr.id, f"Batch Undo ({batch.batch_number}): {reason}")

    async with session.begin_nested():
        for r in batch.rows:
            if r.status != "POSTED":
                r.active_dedup_token = None
                continue

            if r.fastag_expense_id:
                fe = await session.get(models.FastagExpense, r.fastag_expense_id)
                if fe and not fe.is_void:
                    fe.is_void = True
                    fe.status = "VOIDED"
                    fe.remarks = f"{fe.remarks or ''} | UNDONE: {reason}".strip(" |")

            if r.voucher_id:
                await _void_linked_voucher(session, r.voucher_id, f"FASTag Import Undo ({batch.batch_number}): {reason}")

            if r.bank_statement_line_id:
                bl = await session.get(models.BankStatementLine, r.bank_statement_line_id)
                if bl and bl.matched_voucher_id == r.voucher_id:
                    bl.matched_voucher_id = None
                    bl.matched_voucher_number = None
                    bl.status = "NEEDS_DECISION"

            r.active_dedup_token = None
            r.status = "REVERSED"

        for c in claims:
            c.status = "REVERSED"
            c.rejection_reason = f"Batch undone: {reason}"

        batch.status = "UNDONE"
        batch.undone_by_id = user.id if user else None
        batch.undone_at = datetime.now(timezone.utc)
        batch.undo_reason = reason

        await record_audit(
            session, batch.issuing_office_id, "IMPORT_BATCH", batch.id, "UNDO_IMPORT_BATCH", user,
            before_state={"status": "POSTED"},
            after_state={"status": "UNDONE", "reason": reason},
            notes=reason,
        )

    await session.flush()
    return batch


async def resolve_suspense_row(
    session: AsyncSession,
    row: models.FastagImportRow,
    req: Any,
    user: Optional[models.User] = None,
) -> models.FastagImportRow:
    if row.status != "POSTED" or row.row_type != "RECHARGE" or row.recharge_source != "SUSPENSE" or row.suspense_cleared:
        raise AppException(status_code=400, error_code="NOT_OPEN_SUSPENSE", message="This row is not an open FASTag Recharge Suspense item.")

    office_id = row.issuing_office_id
    core_accs = await _get_core_ledger_accounts(session, office_id)
    amt = Decimal(str(row.amount or "0.00")).quantize(Decimal("0.01"))
    clr_date = date.today()
    narr = f"Clear FASTag Suspense Row #{row.id} ({row.txn_id or row.description or ''})"[:450]

    cr_lines: List[Tuple[int, Decimal, Decimal, str]] = []
    imprest_used = Decimal("0.00")
    payable_amt = Decimal("0.00")
    eff_emp_id: Optional[int] = None
    eff_drv_id: Optional[int] = None

    if req.recharge_source == "COMPANY_BANK":
        bank_ledger_id, _ = await _resolve_bank_credit_account_id(
            session, office_id, req.company_bank_account_id
        )
        cr_lines.append((bank_ledger_id, Decimal("0.00"), amt, narr))
    elif req.recharge_source == "COMPANY_CASH":
        cr_lines.append((core_accs["cash"].id, Decimal("0.00"), amt, narr))
    elif req.recharge_source in ("EMPLOYEE_IMPREST", "EMPLOYEE_OWN_POCKET", "DRIVER_ADVANCE", "DRIVER_OWN_POCKET"):
        cr_lines, imprest_used, payable_amt, eff_emp_id, eff_drv_id = await _build_employee_or_driver_credit_lines(
            session, req.recharge_source, req.employee_id, req.driver_id, amt, office_id, narr
        )
    else:
        raise AppException(status_code=400, error_code="INVALID_SOURCE", message="Invalid identified recharge source.")

    jv_no = await _allocate_trip_number(
        session, "GENERAL_VOUCHER", None, office_id, None, "JV",
        models.Voucher, models.Voucher.voucher_number,
    )
    voucher = await _sync_voucher_ledger(
        session=session,
        existing_voucher_id=None,
        voucher_number=jv_no,
        voucher_type=models.VoucherType.JOURNAL_VOUCHER.value,
        voucher_date=clr_date,
        party_name=row.vehicle_no_raw or "FASTag Suspense",
        party_type="EMPLOYEE" if eff_emp_id else ("DRIVER" if eff_drv_id else "OTHER"),
        reference_number=(row.txn_id or f"FTROW-{row.id}")[:100],
        total_amount=amt,
        narration=narr,
        issuing_office_id=office_id,
        lr_id=None,
        hire_challan_id=None,
        vendor_id=None,
        driver_id=eff_drv_id,
        account_id=core_accs["suspense"].id,
        company_bank_account_id=req.company_bank_account_id,
        ledger_lines=[(core_accs["suspense"].id, amt, Decimal("0.00"), narr), *cr_lines],
    )
    if voucher and row.voucher_id:
        voucher.against_voucher_id = row.voucher_id

    row.recharge_source = req.recharge_source
    row.company_bank_account_id = req.company_bank_account_id
    row.employee_id = eff_emp_id
    row.driver_id = eff_drv_id
    row.proof_attachment = req.proof_attachment or row.proof_attachment
    row.suspense_cleared = True
    row.suspense_cleared_voucher_id = voucher.id if voucher else None

    if payable_amt > Decimal("0.00") and (eff_emp_id or eff_drv_id):
        existing_claim = (await session.execute(
            select(models.FastagReimbursementClaim).where(models.FastagReimbursementClaim.import_row_id == row.id)
        )).scalars().first()
        if not existing_claim:
            claim_no = await _allocate_fastag_claim_number(session, office_id)
            session.add(
                models.FastagReimbursementClaim(
                    claim_number=claim_no[:50],
                    issuing_office_id=office_id,
                    import_row_id=row.id,
                    batch_id=row.batch_id,
                    claimant_type="EMPLOYEE" if eff_emp_id else "DRIVER",
                    employee_id=eff_emp_id,
                    driver_id=eff_drv_id,
                    claimant_user_id=user.id if user else None,
                    claim_date=clr_date,
                    recharge_amount=amt,
                    imprest_deducted_amount=imprest_used,
                    payable_amount=payable_amt,
                    paid_amount=Decimal("0.00"),
                    proof_attachment=row.proof_attachment,
                    status="PENDING_APPROVAL",
                    accrual_voucher_id=voucher.id if voucher else None,
                )
            )

    if getattr(req, "save_payer_alias", False) and row.payer_alias_key:
        pa_src = req.recharge_source
        if pa_src == "EMPLOYEE_OWN_POCKET":
            pa_src = "EMPLOYEE_IMPREST"
        if pa_src == "DRIVER_OWN_POCKET":
            pa_src = "DRIVER_ADVANCE"
        existing_pa = (await session.execute(
            select(models.FastagPayerAlias).where(
                models.FastagPayerAlias.issuing_office_id == office_id,
                models.FastagPayerAlias.normalized_pattern == row.payer_alias_key,
            )
        )).scalars().first()
        if not existing_pa:
            session.add(models.FastagPayerAlias(
                issuing_office_id=office_id,
                normalized_pattern=row.payer_alias_key,
                source_type=pa_src,
                company_bank_account_id=req.company_bank_account_id,
                employee_id=eff_emp_id,
                driver_id=eff_drv_id,
                created_by_id=user.id if user else None,
            ))

    await record_audit(
        session, office_id, "IMPORT_ROW", row.id, "CLEAR_SUSPENSE", user,
        before_state={"recharge_source": "SUSPENSE", "suspense_cleared": False},
        after_state={"recharge_source": req.recharge_source, "suspense_cleared": True, "clearing_voucher_id": voucher.id if voucher else None},
    )
    await session.flush()
    return row


async def create_manual_claim_for_row(
    session: AsyncSession,
    row_id: int,
    claimant_type: str,
    employee_id: Optional[int],
    driver_id: Optional[int],
    claim_amount: Optional[Decimal] = None,
    proof_attachment: Optional[str] = None,
    user: Optional[models.User] = None,
) -> models.FastagReimbursementClaim:
    row = await session.get(models.FastagImportRow, row_id)
    if not row or row.status != "POSTED" or row.row_type != "RECHARGE":
        raise AppException(status_code=400, error_code="INVALID_CLAIM_SOURCE", message="Claims can only be filed against a posted FASTag recharge row.")

    existing = (await session.execute(
        select(models.FastagReimbursementClaim).where(models.FastagReimbursementClaim.import_row_id == row.id)
    )).scalars().first()
    if existing:
        raise AppException(status_code=400, error_code="DUPLICATE_REIMBURSEMENT_CLAIM", message=f"Recharge row already has reimbursement claim {existing.claim_number}.")

    req_amt = Decimal(str(claim_amount if claim_amount is not None else row.amount)).quantize(Decimal("0.01"))
    if req_amt <= Decimal("0.00") or req_amt > Decimal(str(row.amount)):
        raise AppException(status_code=400, error_code="INVALID_CLAIM_AMOUNT", message="Claim amount must be > 0 and cannot exceed the recharge row amount.")

    claim_no = await _allocate_fastag_claim_number(session, row.issuing_office_id)
    claim = models.FastagReimbursementClaim(
        claim_number=claim_no[:50],
        issuing_office_id=row.issuing_office_id,
        import_row_id=row.id,
        batch_id=row.batch_id,
        claimant_type=claimant_type,
        employee_id=employee_id,
        driver_id=driver_id,
        claimant_user_id=user.id if user else None,
        claim_date=row.txn_date or date.today(),
        recharge_amount=row.amount,
        imprest_deducted_amount=Decimal("0.00"),
        payable_amount=req_amt,
        paid_amount=Decimal("0.00"),
        proof_attachment=proof_attachment or row.proof_attachment,
        status="PENDING_APPROVAL",
        accrual_voucher_id=row.voucher_id,
    )
    session.add(claim)
    await session.flush()
    return claim


async def approve_reimbursement_claim(
    session: AsyncSession,
    claim: models.FastagReimbursementClaim,
    user: models.User,
) -> models.FastagReimbursementClaim:
    if claim.status != "PENDING_APPROVAL":
        raise AppException(status_code=400, error_code="INVALID_CLAIM_STATUS", message=f"Claim {claim.claim_number} is {claim.status}, not pending approval.")
    if claim.claimant_user_id and user.id == claim.claimant_user_id:
        raise AppException(
            status_code=403,
            error_code="SELF_APPROVAL_BLOCKED",
            message="Maker-checker rule: You cannot approve your own reimbursement claim.",
        )

    claim.status = "APPROVED"
    claim.approved_by_id = user.id
    claim.approved_at = datetime.now(timezone.utc)
    await record_audit(
        session, claim.issuing_office_id, "REIMBURSEMENT_CLAIM", claim.id, "APPROVE_CLAIM", user,
        before_state={"status": "PENDING_APPROVAL"},
        after_state={"status": "APPROVED"},
    )
    await session.flush()
    return claim


async def reject_reimbursement_claim(
    session: AsyncSession,
    claim: models.FastagReimbursementClaim,
    reason: str,
    user: models.User,
) -> models.FastagReimbursementClaim:
    if claim.status not in ("PENDING_APPROVAL", "APPROVED"):
        raise AppException(status_code=400, error_code="INVALID_CLAIM_STATUS", message=f"Cannot reject claim in status {claim.status}.")
    claim.status = "REJECTED"
    claim.rejection_reason = reason
    claim.approved_by_id = user.id
    claim.approved_at = datetime.now(timezone.utc)
    await record_audit(
        session, claim.issuing_office_id, "REIMBURSEMENT_CLAIM", claim.id, "REJECT_CLAIM", user,
        after_state={"status": "REJECTED", "reason": reason},
    )
    await session.flush()
    return claim


async def repay_reimbursement_claim(
    session: AsyncSession,
    claim: models.FastagReimbursementClaim,
    payment_date: date,
    payment_mode: str,
    company_bank_account_id: Optional[int],
    reference_number: Optional[str],
    remarks: Optional[str],
    user: models.User,
) -> models.FastagReimbursementClaim:
    if claim.status != "APPROVED":
        raise AppException(status_code=400, error_code="CLAIM_NOT_APPROVED", message="Claim must be approved before repayment.")
    if claim.repayment_voucher_id is not None:
        raise AppException(status_code=400, error_code="ALREADY_REPAID", message="Reimbursement claim has already been paid.")

    office_id = claim.issuing_office_id
    pay_amt = Decimal(str(claim.payable_amount or "0.00")).quantize(Decimal("0.01"))
    if pay_amt <= Decimal("0.00"):
        raise AppException(status_code=400, error_code="ZERO_PAYABLE", message="Claim payable amount is zero.")

    if claim.claimant_type == "EMPLOYEE" and claim.employee_id:
        emp = await session.get(models.EmployeeMaster, claim.employee_id)
        if not emp:
            raise AppException(status_code=404, error_code="EMPLOYEE_NOT_FOUND", message="Claimant employee not found.")
        payable_acc = await get_employee_payable_account(session, emp, office_id)
        party_name = emp.name
    elif claim.driver_id:
        drv = await session.get(models.Driver, claim.driver_id)
        if not drv:
            raise AppException(status_code=404, error_code="DRIVER_NOT_FOUND", message="Claimant driver not found.")
        payable_acc = await get_driver_payable_account(session, drv, office_id)
        party_name = drv.name
    else:
        raise AppException(status_code=400, error_code="NO_CLAIMANT", message="Claim has no linked employee or driver.")

    core_accs = await _get_core_ledger_accounts(session, office_id)
    if (payment_mode or "BANK").upper() == "BANK":
        bank_obj = await session.get(models.CompanyBankAccount, company_bank_account_id) if company_bank_account_id else None
        if not bank_obj or not bank_obj.account_id:
            raise AppException(status_code=400, error_code="BANK_REQUIRED", message="Select a Company Bank Account with a linked ledger for Bank repayment.")
        credit_acc_id = bank_obj.account_id
    else:
        credit_acc_id = core_accs["cash"].id

    pv_no = await _allocate_trip_number(
        session, "PAYMENT_VOUCHER", None, office_id, None, "PV",
        models.Voucher, models.Voucher.voucher_number,
    )
    row = await session.get(models.FastagImportRow, claim.import_row_id)
    narr = (
        f"FASTag Reimbursement Payment ({claim.claim_number}) to {party_name}"
        + (f" | Recharge Row #{row.row_number} Ref: {row.txn_id or '-'}" if row else "")
        + (f" | {remarks}" if remarks else "")
    )[:450]

    voucher = await _sync_voucher_ledger(
        session=session,
        existing_voucher_id=None,
        voucher_number=pv_no,
        voucher_type=models.VoucherType.PAYMENT_VOUCHER.value,
        voucher_date=payment_date,
        party_name=party_name,
        party_type=claim.claimant_type,
        reference_number=(reference_number or claim.claim_number)[:100],
        total_amount=pay_amt,
        narration=narr,
        issuing_office_id=office_id,
        lr_id=None,
        hire_challan_id=None,
        vendor_id=None,
        driver_id=claim.driver_id,
        account_id=payable_acc.id,
        company_bank_account_id=company_bank_account_id if (payment_mode or "BANK").upper() == "BANK" else None,
        ledger_lines=[
            (payable_acc.id, pay_amt, Decimal("0.00"), narr),
            (credit_acc_id, Decimal("0.00"), pay_amt, narr),
        ],
    )
    if voucher and claim.accrual_voucher_id:
        voucher.against_voucher_id = claim.accrual_voucher_id

    claim.paid_amount = pay_amt
    claim.status = "PAID"
    claim.repayment_voucher_id = voucher.id if voucher else None
    claim.repaid_by_id = user.id
    claim.repaid_at = datetime.now(timezone.utc)

    await record_audit(
        session, office_id, "REIMBURSEMENT_CLAIM", claim.id, "REPAY_CLAIM", user,
        before_state={"status": "APPROVED", "paid_amount": "0.00"},
        after_state={"status": "PAID", "paid_amount": str(pay_amt), "repayment_voucher_id": claim.repayment_voucher_id},
    )
    await session.flush()
    return claim
