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
from app.modules.fleet.fastag_import.matcher import normalize_vehicle_number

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
        "gst_parked": gst_parked,
        "deposit": deposit_acc,
        "xfer_clearing": xfer_clearing,
    }


def _row_needs_vehicle_mapping(row: models.FastagImportRow) -> bool:
    if row.company_vehicle_id:
        return False
    if row.row_type in ("TOLL", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED"):
        return bool(row.vehicle_no_norm or row.tag_id)
    return False


def _row_has_non_vehicle_review_question(row: models.FastagImportRow) -> bool:
    if row.row_type == "OTHER":
        return True
    if row.balance_chain_valid is False:
        return True
    if row.row_type == "TOLL" and row.trip_match_status == "MULTIPLE" and not row.lr_id:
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
            "status": row.status,
        }

        if getattr(dec, "edited_amount", None) is not None and dec.edited_amount > Decimal("0.00"):
            row.amount = Decimal(str(dec.edited_amount)).quantize(Decimal("0.01"))
        if getattr(dec, "edited_running_balance", None) is not None:
            row.running_balance = Decimal(str(dec.edited_running_balance)).quantize(Decimal("0.01"))
            row.balance_chain_valid = True
            row.balance_chain_error = None

        if getattr(dec, "row_type", None) and row.row_type == "OTHER":
            allowed_types = ("TOLL", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED")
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

        after = {
            "row_type": row.row_type,
            "company_vehicle_id": row.company_vehicle_id,
            "lr_id": row.lr_id,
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

        for row in batch.rows:
            if row.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED", "REVERSED", "POSTED") or row.dr_cr != "DR":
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
                    lines_xfer = [
                        (core_accs["xfer_clearing"].id, amt, Decimal("0.00"), base_narr),
                        (wallet_acc.id, Decimal("0.00"), amt, base_narr),
                    ]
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
                lines_dep = [
                    (target_acc_id, amt, Decimal("0.00"), base_narr),
                    (wallet_acc.id, Decimal("0.00"), amt, base_narr),
                ]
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

            r.active_dedup_token = None
            r.status = "REVERSED"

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
