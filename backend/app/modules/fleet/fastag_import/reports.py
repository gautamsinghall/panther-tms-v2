import csv
import io
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

import app.tenant_db.models as models
from app.modules.fleet.fastag_import.accounting import get_account_net_dr_balance


async def get_issuer_account_wallet_summary(
    session: AsyncSession,
    issuer_acc: models.FastagIssuerAccount,
) -> Dict[str, Any]:
    ledger_bal = Decimal("0.00")
    opening_bal_net = Decimal("0.00")
    veh_wallets: List[Dict[str, Any]] = []

    if issuer_acc.wallet_mode == "PER_VEHICLE":
        # Include every per-vehicle wallet plus any parent/manual fallback wallet linked to this issuer account.
        wallet_conds = [models.Account.fastag_vehicle_id.isnot(None)]
        if issuer_acc.wallet_account_id:
            wallet_conds.append(models.Account.id == issuer_acc.wallet_account_id)
        stmt = select(models.Account).where(
            models.Account.ledger_type == "VEHICLE_FASTAG_LEDGER",
            or_(*wallet_conds),
            models.Account.is_active == True,
        )
        if issuer_acc.issuing_office_id is not None:
            stmt = stmt.where(models.Account.issuing_office_id == issuer_acc.issuing_office_id)
        accs = (await session.execute(stmt.order_by(models.Account.name))).scalars().all()
        for a in accs:
            ob = Decimal(str(a.opening_balance or "0.00")).quantize(Decimal("0.01"))
            ob_signed = ob if (a.opening_balance_type or "DR").upper() == "DR" else -ob
            bal = await get_account_net_dr_balance(session, a)
            opening_bal_net += ob_signed
            ledger_bal += bal
            if a.fastag_vehicle_id is not None or bal != Decimal("0.00") or ob_signed != Decimal("0.00"):
                veh_wallets.append({
                    "account_id": a.id,
                    "account_name": a.name,
                    "vehicle_id": a.fastag_vehicle_id,
                    "opening_balance": ob,
                    "opening_balance_type": (a.opening_balance_type or "DR").upper(),
                    "net_movement": (bal - ob_signed).quantize(Decimal("0.01")),
                    "balance": bal,
                })
    elif issuer_acc.wallet_account_id:
        acc = await session.get(models.Account, issuer_acc.wallet_account_id)
        if acc:
            ob = Decimal(str(acc.opening_balance or "0.00")).quantize(Decimal("0.01"))
            opening_bal_net = ob if (acc.opening_balance_type or "DR").upper() == "DR" else -ob
            ledger_bal = await get_account_net_dr_balance(session, acc)

    thresh = Decimal(str(issuer_acc.low_balance_threshold or "0.00"))
    return {
        "opening_balance": abs(opening_bal_net).quantize(Decimal("0.01")),
        "opening_balance_type": "DR" if opening_bal_net >= Decimal("0.00") else "CR",
        "ledger_balance": ledger_bal.quantize(Decimal("0.01")),
        "is_low_balance": thresh > Decimal("0.00") and ledger_bal < thresh,
        "vehicle_wallet_balances": veh_wallets,
    }


async def get_fastag_reports_overview(
    session: AsyncSession,
    office_id: Optional[int],
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    vehicle_number: Optional[str] = None,
    issuer_account_id: Optional[int] = None,
) -> Dict[str, Any]:
    # 1. Wallet balances & low-balance alerts
    acc_stmt = select(models.FastagIssuerAccount).where(models.FastagIssuerAccount.is_active == True)
    if office_id is not None:
        acc_stmt = acc_stmt.where(models.FastagIssuerAccount.issuing_office_id == office_id)
    if issuer_account_id:
        acc_stmt = acc_stmt.where(models.FastagIssuerAccount.id == issuer_account_id)
    issuer_accounts = (await session.execute(acc_stmt.order_by(models.FastagIssuerAccount.id))).scalars().all()

    wallets: List[Dict[str, Any]] = []
    for ia in issuer_accounts:
        w_info = await get_issuer_account_wallet_summary(session, ia)
        stmt_close = Decimal(str(ia.last_statement_closing_balance)) if ia.last_statement_closing_balance is not None else None
        recon_diff = (w_info["ledger_balance"] - stmt_close).quantize(Decimal("0.01")) if stmt_close is not None else None
        wallets.append({
            "issuer_account_id": ia.id,
            "issuer_name": ia.issuer_name,
            "account_label": ia.account_label,
            "wallet_mode": ia.wallet_mode,
            "opening_balance": w_info["opening_balance"],
            "opening_balance_type": w_info["opening_balance_type"],
            "ledger_balance": w_info["ledger_balance"],
            "statement_closing_balance": stmt_close,
            "reconciliation_diff": recon_diff,
            "last_statement_date": ia.last_statement_date,
            "low_balance_threshold": Decimal(str(ia.low_balance_threshold or "0.00")),
            "is_low_balance": w_info["is_low_balance"],
            "vehicle_wallet_balances": w_info["vehicle_wallet_balances"],
        })

    # 2. Posted DR rows within scope (exclude abandoned/undone/rejected batches and any CR rows)
    row_stmt = (
        select(models.FastagImportRow)
        .join(models.FastagImportBatch, models.FastagImportRow.batch_id == models.FastagImportBatch.id)
        .where(
            models.FastagImportBatch.status == "POSTED",
            models.FastagImportRow.dr_cr == "DR",
            models.FastagImportRow.status.in_(["POSTED", "DUPLICATE_SKIPPED", "ZERO_SKIPPED"]),
        )
    )
    if office_id is not None:
        row_stmt = row_stmt.where(models.FastagImportRow.issuing_office_id == office_id)
    if issuer_account_id:
        row_stmt = row_stmt.where(models.FastagImportRow.issuer_account_id == issuer_account_id)
    if date_from:
        row_stmt = row_stmt.where(models.FastagImportRow.txn_date >= date_from)
    if date_to:
        row_stmt = row_stmt.where(models.FastagImportRow.txn_date <= date_to)
    if vehicle_number:
        row_stmt = row_stmt.where(models.FastagImportRow.vehicle_no_norm.ilike(f"%{vehicle_number.strip().upper()}%"))
    all_rows = (await session.execute(row_stmt.order_by(desc(models.FastagImportRow.txn_datetime), desc(models.FastagImportRow.id)))).scalars().all()

    by_vehicle: Dict[str, Dict[str, Any]] = {}
    by_plaza: Dict[str, Dict[str, Any]] = {}
    by_trip: Dict[str, Dict[str, Any]] = {}
    unassigned_tolls: List[Dict[str, Any]] = []
    skipped_rows: List[Dict[str, Any]] = []
    seen_skipped_keys: set = set()
    alerts: List[Dict[str, Any]] = []

    for r in all_rows:
        if r.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED"):
            skip_key = (r.status, r.dedup_key or r.fallback_hash or f"ROW:{r.id}")
            if skip_key in seen_skipped_keys:
                continue
            seen_skipped_keys.add(skip_key)
            skipped_rows.append({
                "row_id": r.id,
                "batch_id": r.batch_id,
                "txn_date": r.txn_date,
                "vehicle_no": r.vehicle_no_raw,
                "plaza": r.plaza_code,
                "txn_id": r.txn_id,
                "amount": r.amount,
                "reason": "Already imported (Duplicate)" if r.status == "DUPLICATE_SKIPPED" else "Zero-amount crossing",
            })
            continue

        if r.alert_flags:
            for fl in r.alert_flags:
                alerts.append({
                    "row_id": r.id,
                    "batch_id": r.batch_id,
                    "alert_type": fl,
                    "txn_date": r.txn_date,
                    "vehicle_no": r.vehicle_no_raw,
                    "plaza": r.plaza_code,
                    "amount": r.amount,
                    "txn_id": r.txn_id,
                    "description": r.description,
                })

        v_key = (r.company_vehicle.vehicle_number if r.company_vehicle else r.vehicle_no_raw) or "UNKNOWN"
        if v_key not in by_vehicle:
            by_vehicle[v_key] = {
                "vehicle_number": v_key,
                "company_vehicle_id": r.company_vehicle_id,
                "toll_count": 0,
                "toll_amount": Decimal("0.00"),
                "net_toll_expense": Decimal("0.00"),
            }
        if r.row_type == "TOLL":
            by_vehicle[v_key]["toll_count"] += 1
            by_vehicle[v_key]["toll_amount"] += Decimal(str(r.amount))
            by_vehicle[v_key]["net_toll_expense"] += Decimal(str(r.amount))

            p_key = r.plaza_code or r.plaza_name or "Unknown Plaza"
            if p_key not in by_plaza:
                by_plaza[p_key] = {"plaza": p_key, "count": 0, "amount": Decimal("0.00")}
            by_plaza[p_key]["count"] += 1
            by_plaza[p_key]["amount"] += Decimal(str(r.amount))

            if r.lr_id:
                lr_num = r.lr.lr_number if r.lr else f"LR-{r.lr_id}"
                if lr_num not in by_trip:
                    by_trip[lr_num] = {
                        "lr_id": r.lr_id,
                        "lr_number": lr_num,
                        "vehicle_number": v_key,
                        "toll_count": 0,
                        "toll_amount": Decimal("0.00"),
                    }
                by_trip[lr_num]["toll_count"] += 1
                by_trip[lr_num]["toll_amount"] += Decimal(str(r.amount))
            else:
                unassigned_tolls.append({
                    "row_id": r.id,
                    "batch_id": r.batch_id,
                    "txn_date": r.txn_date,
                    "vehicle_number": v_key,
                    "plaza": r.plaza_code,
                    "txn_id": r.txn_id,
                    "amount": r.amount,
                    "voucher_number": r.voucher.voucher_number if r.voucher else None,
                    "alert_flags": r.alert_flags or [],
                })

    return {
        "wallets": wallets,
        "vehicle_tolls": sorted(by_vehicle.values(), key=lambda x: x["toll_amount"], reverse=True),
        "plaza_tolls": sorted(by_plaza.values(), key=lambda x: x["amount"], reverse=True),
        "trip_tolls": sorted(by_trip.values(), key=lambda x: x["toll_amount"], reverse=True),
        "unassigned_tolls": unassigned_tolls,
        "skipped_rows": skipped_rows,
        "alerts": alerts,
    }


def export_report_to_csv_bytes(rows: List[Dict[str, Any]]) -> bytes:
    buf = io.StringIO()
    if not rows:
        return b"No records\n"
    headers = list(rows[0].keys())
    writer = csv.DictWriter(buf, fieldnames=headers)
    writer.writeheader()
    for r in rows:
        writer.writerow({k: ("" if v is None else str(v)) for k, v in r.items()})
    return buf.getvalue().encode("utf-8-sig")
