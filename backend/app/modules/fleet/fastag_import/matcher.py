import hashlib
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional, Set, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

import app.tenant_db.models as models


def normalize_vehicle_number(val: Optional[str]) -> str:
    if not val:
        return ""
    return re.sub(r"[^A-Z0-9]", "", str(val).upper())


def normalize_payer_pattern(txn_id: Optional[str], description: Optional[str]) -> Optional[str]:
    text = re.sub(r"\s+", " ", (description or "").strip()).upper()
    if text:
        m = re.search(r"(UPI/[A-Z0-9@._\-]+|BBPS/[A-Z0-9\-]+|[A-Z0-9._%+-]+@[A-Z]+)", text)
        if m:
            return m.group(1)[:140]
        return text[:120]
    if txn_id:
        return re.sub(r"\s+", "", txn_id.upper())[:80]
    return None


def compute_fallback_hash(
    txn_dt: Optional[datetime],
    vehicle_no_norm: str,
    plaza: str,
    dr_cr: str,
    amount: Decimal,
    description: str,
) -> str:
    dt_str = txn_dt.strftime("%Y-%m-%d %H:%M:%S") if txn_dt else ""
    payload = "|".join([
        dt_str,
        vehicle_no_norm,
        (plaza or "").strip().upper(),
        dr_cr.upper(),
        f"{Decimal(str(amount)):.2f}",
        re.sub(r"\s+", " ", (description or "").strip().upper())[:120],
    ])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def build_dedup_key(
    txn_id: str,
    txn_id_counts: Counter,
    vehicle_no_norm: str,
    tag_id: str,
    dr_cr: str,
    amount: Decimal,
    fallback_hash: str,
) -> str:
    clean_id = re.sub(r"\s+", "", (txn_id or "").upper())
    if clean_id:
        # ICICI Corporate Internet Banking splits one CIB reference across multiple vehicles in one statement.
        if txn_id_counts.get(clean_id, 0) > 1:
            return f"TXN:{clean_id}:{vehicle_no_norm or tag_id}:{dr_cr}:{Decimal(str(amount)):.2f}"
        return f"TXN:{clean_id}"
    return f"HASH:{fallback_hash}"


async def match_batch_rows(
    session: AsyncSession,
    issuer_account_id: int,
    office_id: Optional[int],
    parsed_rows: List[Any],
) -> List[Dict[str, Any]]:
    """
    Deterministically match vehicles, trips, duplicate guard, alerts, and bank-statement recharges.
    Never invents records or creates vehicles.
    """
    # 1. Load company vehicles & aliases for tenant/office
    veh_stmt = select(models.CompanyVehicle).where(models.CompanyVehicle.is_active == True)
    if office_id is not None:
        veh_stmt = veh_stmt.where(models.CompanyVehicle.issuing_office_id == office_id)
    vehicles = (await session.execute(veh_stmt)).scalars().all()
    veh_by_norm: Dict[str, models.CompanyVehicle] = {
        normalize_vehicle_number(v.vehicle_number): v for v in vehicles if v.vehicle_number
    }

    alias_stmt = select(models.FastagVehicleAlias)
    if office_id is not None:
        alias_stmt = alias_stmt.where(models.FastagVehicleAlias.issuing_office_id == office_id)
    aliases = (await session.execute(alias_stmt)).scalars().all()
    alias_veh_map: Dict[Tuple[str, str], int] = {
        (a.alias_type, a.normalized_value): a.company_vehicle_id for a in aliases
    }
    veh_by_id: Dict[int, models.CompanyVehicle] = {v.id: v for v in vehicles}

    # 2. Load payer aliases
    pa_stmt = select(models.FastagPayerAlias)
    if office_id is not None:
        pa_stmt = pa_stmt.where(models.FastagPayerAlias.issuing_office_id == office_id)
    payer_aliases = {
        pa.normalized_pattern: pa for pa in (await session.execute(pa_stmt)).scalars().all()
    }

    # 3. Existing posted rows in DB for duplicate guard + duplicate plaza check
    existing_rows_stmt = select(models.FastagImportRow).where(
        models.FastagImportRow.issuer_account_id == issuer_account_id,
        models.FastagImportRow.status == "POSTED",
    )
    existing_posted = (await session.execute(existing_rows_stmt)).scalars().all()
    existing_by_dedup: Dict[str, int] = {r.dedup_key: r.id for r in existing_posted}
    # Also map TXN:{id} prefixes so single-row overlap against earlier split CIB or exact TXN catches duplicates cleanly
    existing_by_fb_hash: Dict[str, int] = {r.fallback_hash: r.id for r in existing_posted}
    recent_toll_signatures: Dict[Tuple[str, str], List[Tuple[datetime, Decimal]]] = defaultdict(list)
    for er in existing_posted:
        if er.row_type == "TOLL" and er.txn_datetime and er.vehicle_no_norm and er.plaza_code:
            recent_toll_signatures[(er.vehicle_no_norm, er.plaza_code.upper())].append((er.txn_datetime, er.amount))

    # 4. Candidate trips (non-cancelled LRs for company vehicles)
    lr_stmt = select(models.LR).where(models.LR.status != "CANCELLED")
    if office_id is not None:
        lr_stmt = lr_stmt.where(models.LR.issuing_office_id == office_id)
    lrs = (await session.execute(lr_stmt)).scalars().all()
    lrs_by_veh: Dict[str, List[models.LR]] = defaultdict(list)
    for lr in lrs:
        nv = normalize_vehicle_number(lr.vehicle_number)
        if nv:
            lrs_by_veh[nv].append(lr)

    # 5. Cash toll trip expenses (for driver cash toll conflict check)
    te_stmt = select(models.TripExpense).where(
        models.TripExpense.is_void == False,
        func.upper(models.TripExpense.expense_category).in_(["TOLL", "FASTAG"]),
    )
    if office_id is not None:
        te_stmt = te_stmt.where(models.TripExpense.issuing_office_id == office_id)
    cash_toll_expenses = (await session.execute(te_stmt)).scalars().all()
    cash_tolls_by_veh_date: Dict[Tuple[str, date], List[models.TripExpense]] = defaultdict(list)
    for te in cash_toll_expenses:
        pm = (te.payment_mode or "").upper()
        if pm in ("CASH", "DRIVER_CASH", "UPI") and te.vehicle_number and te.expense_date:
            cash_tolls_by_veh_date[(normalize_vehicle_number(te.vehicle_number), te.expense_date)].append(te)

    # 6. Unmatched BankStatementLine debits & default CompanyBankAccount for CIB bank channel
    bank_stmt = select(models.BankStatementLine).where(
        models.BankStatementLine.cr_dr == "DR",
        models.BankStatementLine.matched_voucher_id.is_(None),
        models.BankStatementLine.created_voucher_id.is_(None),
        models.BankStatementLine.status.notin_(["IGNORED", "SKIPPED"]),
    )
    if office_id is not None:
        bank_stmt = bank_stmt.where(models.BankStatementLine.issuing_office_id == office_id)
    bank_lines = (await session.execute(bank_stmt)).scalars().all()

    cba_stmt = select(models.CompanyBankAccount).where(models.CompanyBankAccount.is_active == True)
    if office_id is not None:
        cba_stmt = cba_stmt.where(models.CompanyBankAccount.issuing_office_id == office_id)
    company_banks = [
        b for b in (await session.execute(cba_stmt.order_by(models.CompanyBankAccount.id))).scalars().all()
        if b.account_id
    ]
    if not company_banks and office_id is not None:
        company_banks = [
            b for b in (await session.execute(
                select(models.CompanyBankAccount).where(models.CompanyBankAccount.is_active == True).order_by(models.CompanyBankAccount.id)
            )).scalars().all()
            if b.account_id
        ]
    default_cib_bank = next(
        (b for b in company_banks if "ICICI" in (b.bank_name or "").upper()),
        company_banks[0] if company_banks else None,
    )
    bank_import_ids = {bl.import_id for bl in bank_lines}
    bank_import_map: Dict[int, models.BankStatementImport] = {}
    if bank_import_ids:
        bi_res = (await session.execute(
            select(models.BankStatementImport).where(models.BankStatementImport.id.in_(bank_import_ids))
        )).scalars().all()
        bank_import_map = {b.id: b for b in bi_res}

    # Count txn_ids inside batch for split CIB detection + compute batch txn_id CR sums
    txn_id_counts: Counter = Counter()
    cib_cr_totals: Dict[str, Decimal] = defaultdict(Decimal)
    for pr in parsed_rows:
        cid = re.sub(r"\s+", "", (pr.txn_id or "").upper())
        if cid:
            txn_id_counts[cid] += 1
            if pr.row_type == "RECHARGE" and pr.dr_cr == "CR":
                cib_cr_totals[cid] += pr.amount

    seen_in_file: Set[str] = set()
    used_bank_line_ids: Set[int] = set()
    cib_bank_matches: Dict[str, Tuple[int, int]] = {}  # txn_id -> (company_bank_account_id, bank_statement_line_id)

    matched_outputs: List[Dict[str, Any]] = []

    for pr in parsed_rows:
        veh_norm = normalize_vehicle_number(pr.vehicle_no_raw)
        tag_norm = normalize_vehicle_number(pr.tag_id)
        txn_date = pr.txn_datetime.date() if pr.txn_datetime else date.today()
        fb_hash = compute_fallback_hash(pr.txn_datetime, veh_norm, pr.plaza_code, pr.dr_cr, pr.amount, pr.description)
        dedup_key = build_dedup_key(pr.txn_id, txn_id_counts, veh_norm, tag_norm, pr.dr_cr, pr.amount, fb_hash)

        alert_flags: List[str] = []
        dup_of_id: Optional[int] = None
        status = "READY"

        # Zero amount rows skip voucher creation cleanly
        if pr.amount <= Decimal("0.00"):
            status = "ZERO_SKIPPED"
        # Duplicate check (DB first, then in-file exact match)
        elif dedup_key in existing_by_dedup:
            status = "DUPLICATE_SKIPPED"
            dup_of_id = existing_by_dedup[dedup_key]
        elif not pr.txn_id and fb_hash in existing_by_fb_hash:
            status = "DUPLICATE_SKIPPED"
            dup_of_id = existing_by_fb_hash[fb_hash]
        elif dedup_key in seen_in_file:
            status = "DUPLICATE_SKIPPED"
        seen_in_file.add(dedup_key)

        # Vehicle resolution (never auto-create)
        matched_veh: Optional[models.CompanyVehicle] = None
        if veh_norm and veh_norm in veh_by_norm:
            matched_veh = veh_by_norm[veh_norm]
        elif veh_norm and ("VEHICLE_NO", veh_norm) in alias_veh_map:
            matched_veh = veh_by_id.get(alias_veh_map[("VEHICLE_NO", veh_norm)])
        elif tag_norm and ("TAG_ID", tag_norm) in alias_veh_map:
            matched_veh = veh_by_id.get(alias_veh_map[("TAG_ID", tag_norm)])

        lr_id: Optional[int] = None
        otc_id: Optional[int] = None
        trip_match_status = "NOT_APPLICABLE"
        candidate_trips: List[Dict[str, Any]] = []
        needs_review = False
        review_question: Optional[str] = None
        review_resolution: Optional[str] = None

        recharge_source: Optional[str] = None
        company_bank_account_id: Optional[int] = None
        bank_statement_line_id: Optional[int] = None
        employee_id: Optional[int] = None
        driver_id: Optional[int] = None
        payer_key = normalize_payer_pattern(pr.txn_id, pr.description)

        if status not in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED"):
            # Unclassifiable row -> mandatory review
            if pr.row_type == "OTHER":
                needs_review = True
                review_question = f"Classify this row ({pr.activity or pr.description[:60]} — Rs {pr.amount:,.2f})"

            # Unknown vehicle where vehicle info exists & row impacts vehicle/wallet
            if (veh_norm or tag_norm) and matched_veh is None and pr.row_type in ("TOLL", "REFUND", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED", "RECHARGE"):
                if pr.row_type in ("TOLL", "REFUND", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED") or (pr.row_type == "RECHARGE" and bool(veh_norm)):
                    needs_review = True
                    v_disp = pr.vehicle_no_raw or pr.tag_id
                    q = f"Map unknown vehicle/tag '{v_disp}' to an existing fleet vehicle"
                    review_question = f"{review_question} | {q}" if review_question else q

            # Trip matching for TOLL / REFUND
            if pr.row_type in ("TOLL", "REFUND"):
                veh_key = normalize_vehicle_number(matched_veh.vehicle_number) if matched_veh else veh_norm
                veh_lrs = lrs_by_veh.get(veh_key, []) if veh_key else []
                hits: List[models.LR] = []
                for lr in veh_lrs:
                    start_dt = lr.dispatch_date or lr.lr_date
                    otc = getattr(lr, "own_truck_challan", None)
                    if getattr(lr, "pod_record", None) and lr.pod_record.delivery_date:
                        end_dt = lr.pod_record.delivery_date
                    elif otc and otc.closed_at:
                        end_dt = otc.closed_at.date()
                    elif lr.is_closed:
                        end_dt = lr.lr_date
                    else:
                        end_dt = max(date.today(), start_dt)
                    if start_dt <= txn_date <= end_dt:
                        hits.append(lr)

                if len(hits) == 1:
                    trip_match_status = "MATCHED"
                    lr_id = hits[0].id
                    otc = getattr(hits[0], "own_truck_challan", None)
                    otc_id = otc.id if otc else None
                elif len(hits) > 1:
                    trip_match_status = "MULTIPLE"
                    candidate_trips = [
                        {"lr_id": h.id, "lr_number": h.lr_number, "lr_date": str(h.lr_date)}
                        for h in hits
                    ]
                    needs_review = True
                    q = f"Multiple active trips matched on {txn_date}; select trip or mark Unassigned"
                    review_question = f"{review_question} | {q}" if review_question else q
                else:
                    trip_match_status = "UNASSIGNED"
                    if veh_lrs:
                        alert_flags.append("OUTSIDE_TRIP_WINDOW")

                # Duplicate plaza check within 60 minutes
                if pr.row_type == "TOLL" and pr.txn_datetime and veh_key and pr.plaza_code:
                    sig = (veh_key, pr.plaza_code.upper())
                    for prev_dt, prev_amt in recent_toll_signatures.get(sig, []):
                        if abs((pr.txn_datetime - prev_dt).total_seconds()) <= 3600 and abs(prev_amt - pr.amount) < Decimal("0.01"):
                            alert_flags.append("DUPLICATE_PLAZA_SHORT_WINDOW")
                            break
                    recent_toll_signatures[sig].append((pr.txn_datetime, pr.amount))

                # Driver settlement cash toll conflict check
                if pr.row_type == "TOLL" and veh_key:
                    for offset in (0, -1, 1):
                        d_chk = txn_date + timedelta(days=offset)
                        if cash_tolls_by_veh_date.get((veh_key, d_chk)):
                            alert_flags.append("DRIVER_CASH_TOLL_CONFLICT")
                            break

            # Bank reconciliation & recharge source matching ONLY for RECHARGE (NEVER REFUND!)
            if pr.row_type == "RECHARGE":
                cid = re.sub(r"\s+", "", (pr.txn_id or "").upper())
                if cid and cid in cib_bank_matches:
                    company_bank_account_id, bank_statement_line_id = cib_bank_matches[cid]
                    recharge_source = "AUTO_BANK_MATCHED"
                else:
                    target_sum = cib_cr_totals.get(cid) if (cid and txn_id_counts.get(cid, 0) > 1) else pr.amount
                    matched_bl = None
                    for bl in bank_lines:
                        if bl.id in used_bank_line_ids:
                            continue
                        if abs((bl.value_date - txn_date).days) > 1:
                            continue
                        bl_amt = Decimal(str(bl.amount or "0.00"))
                        if abs(bl_amt - target_sum) < Decimal("0.01"):
                            desc_u = (bl.description or "").upper()
                            if (cid and cid in desc_u) or "FASTAG" in desc_u or "TOLL" in desc_u or "CIB" in desc_u or abs(bl_amt - pr.amount) < Decimal("0.01"):
                                matched_bl = bl
                                break
                    if matched_bl:
                        used_bank_line_ids.add(matched_bl.id)
                        bi = bank_import_map.get(matched_bl.import_id)
                        company_bank_account_id = bi.company_bank_account_id if bi else None
                        bank_statement_line_id = matched_bl.id
                        recharge_source = "AUTO_BANK_MATCHED"
                        if cid and txn_id_counts.get(cid, 0) > 1 and company_bank_account_id:
                            cib_bank_matches[cid] = (company_bank_account_id, bank_statement_line_id)
                    elif payer_key and payer_key in payer_aliases:
                        pa = payer_aliases[payer_key]
                        recharge_source = pa.source_type
                        company_bank_account_id = pa.company_bank_account_id
                        employee_id = pa.employee_id
                        driver_id = pa.driver_id
                    elif "CORPORATE INTERNET BANKING" in (pr.description or "").upper() or cid.startswith("CIB"):
                        # Corporate Internet Banking credits originate directly from company net-banking; post to Company Bank without interrupting Review Queue.
                        recharge_source = "COMPANY_BANK"
                        company_bank_account_id = default_cib_bank.id if default_cib_bank else None
                        alert_flags.append("AWAITING_BANK_STATEMENT_MATCH")
                    else:
                        needs_review = True
                        q = f"Ye recharge kisne kiya? (Rs {pr.amount:,.2f} on {txn_date})"
                        review_question = f"{review_question} | {q}" if review_question else q

            if pr.balance_chain_valid is False:
                alert_flags.append("BALANCE_CHAIN_MISMATCH")
                needs_review = True
                q = pr.balance_chain_error or "Running balance mismatch — verify amount"
                review_question = f"{review_question} | {q}" if review_question else q

            if pr.row_type == "TAX_PARKED":
                alert_flags.append("GST_PARKED_FOR_CA_REVIEW")
                review_resolution = "PARKED"

            if needs_review:
                status = "NEEDS_REVIEW"

        matched_outputs.append({
            "parsed": pr,
            "txn_date": txn_date,
            "veh_norm": veh_norm,
            "fallback_hash": fb_hash,
            "dedup_key": dedup_key,
            "status": status,
            "duplicate_of_row_id": dup_of_id,
            "company_vehicle_id": matched_veh.id if matched_veh else None,
            "lr_id": lr_id,
            "own_truck_challan_id": otc_id,
            "trip_match_status": trip_match_status,
            "candidate_trips": candidate_trips or None,
            "recharge_source": recharge_source,
            "company_bank_account_id": company_bank_account_id,
            "bank_statement_line_id": bank_statement_line_id,
            "employee_id": employee_id,
            "driver_id": driver_id,
            "payer_alias_key": payer_key,
            "needs_review": needs_review,
            "review_question": review_question,
            "review_resolution": review_resolution,
            "alert_flags": alert_flags,
        })

    return matched_outputs
