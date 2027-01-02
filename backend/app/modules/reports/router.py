import uuid
import json
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, status, HTTPException, Response
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.control.models import Tenant
from app.tenant_db.models import User, Branch
from app.auth.dependencies import (
    get_current_user,
    require_permission,
    get_current_office,
    is_admin_user,
    get_effective_role,
    resolve_office_scope,
    ensure_record_office_access,
)
from app.core.cache import cached_tenant_call
from app.core.errors import ForbiddenException
from app.modules.reports import schemas, service
from app.services.activity_logger import log_activity
from app.workers.tasks import get_redis_client, generate_report_export_job

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
    dependencies=[Depends(require_permission("reports", "general", "view"))],
)



def require_reports_permission(permission: str = "view", feature: Optional[str] = None):
    async def _check(
        current_user: User = Depends(get_current_user),
        current_office: Optional[Branch] = Depends(get_current_office),
    ):
        from app.auth.dependencies import _matches_permission

        if is_admin_user(current_user):
            return current_user
        effective_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException(f"Access denied to reports.{feature or '*'}.{permission}")
        if feature:
            has_perm = any(
                _matches_permission(
                    req_mod="reports",
                    req_feat=feature,
                    req_perm=permission,
                    p_mod=getattr(p, "module", "") or "",
                    p_feat=getattr(p, "feature", "") or "",
                    p_perm=getattr(p, "permission", "") or "",
                    p_allowed=bool(getattr(p, "is_allowed", False)),
                )
                for p in effective_role.permissions
            )
            if not has_perm:
                raise ForbiddenException(f"Access denied. Missing permission: reports.{feature}.{permission}")
            return current_user
        has_any = any(
            _matches_permission(
                req_mod="reports",
                req_feat="*",
                req_perm=permission,
                p_mod=getattr(p, "module", "") or "",
                p_feat=getattr(p, "feature", "") or "",
                p_perm=getattr(p, "permission", "") or "",
                p_allowed=bool(getattr(p, "is_allowed", False)),
            )
            for p in effective_role.permissions
        )
        if not has_any:
            raise ForbiddenException(f"Access denied to reports module ({permission}).")
        return current_user
    return _check


@router.get("/account-dashboard", response_model=schemas.AccountDashboard)
async def get_account_dashboard(
    months: int = Query(0, ge=0, le=12),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "account_dashboard")),
):
    off_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"rp:dash:{off_id if off_id is not None else 'all'}:{months}",
        30,
        lambda: service.get_account_dashboard(session, months=months, office_id=off_id),
    )


@router.get("/daybook", response_model=schemas.DaybookResponse)
async def get_daybook(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    fy: Optional[str] = Query(None, description="Financial year filter (e.g. 2026-27), or ALL for unfiltered"),
    voucher_type: Optional[str] = Query(None),
    account_id: Optional[int] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "daybook")),
):
    from app.core.fy import derive_financial_year, fy_date_bounds

    eff_from = from_date
    eff_to = to_date
    if eff_from is None and eff_to is None and (fy or "").strip().upper() != "ALL":
        eff_from, eff_to = fy_date_bounds(fy or derive_financial_year())

    target_office_id = resolve_office_scope(current_office, current_user)
    return await service.get_daybook(
        session,
        from_date=eff_from,
        to_date=eff_to,
        voucher_type=voucher_type,
        account_id=account_id,
        office_id=target_office_id,
        include_unassigned=False,
    )


@router.get("/ledger", response_model=schemas.LedgerResponse)
async def get_account_ledger(
    account_id: int = Query(..., description="ID of the account to view ledger for"),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "ledger")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await service.get_account_ledger(
        session,
        account_id=account_id,
        from_date=from_date,
        to_date=to_date,
        office_id=target_office_id,
        include_unassigned=False,
    )


@router.get("/trial-balance", response_model=schemas.TrialBalanceResponse)
async def get_trial_balance(
    as_of_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "trial_balance")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"rp:tb:{target_office_id if target_office_id is not None else 'all'}:{as_of_date}",
        30,
        lambda: service.get_trial_balance(session, as_of_date=as_of_date, office_id=target_office_id),
    )


@router.get("/profit-loss", response_model=schemas.ProfitLossResponse)
async def get_profit_and_loss(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "profit_and_loss")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"rp:pnl:{target_office_id if target_office_id is not None else 'all'}:{from_date}:{to_date}",
        30,
        lambda: service.get_profit_and_loss(session, from_date=from_date, to_date=to_date, office_id=target_office_id),
    )


@router.get("/balance-sheet", response_model=schemas.BalanceSheetResponse)
async def get_balance_sheet(
    as_of_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "balance_sheet")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"rp:bs:{target_office_id if target_office_id is not None else 'all'}:{as_of_date}",
        30,
        lambda: service.get_balance_sheet(session, as_of_date=as_of_date, office_id=target_office_id),
    )


@router.get("/sales-register", response_model=schemas.SalesRegisterResponse)
async def get_sales_register(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "sales_register")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"rp:sr:{target_office_id if target_office_id is not None else 'all'}:{from_date}:{to_date}",
        30,
        lambda: service.get_sales_register(
            session, from_date=from_date, to_date=to_date, office_id=target_office_id, include_unassigned=False
        ),
    )


@router.get("/purchase-register", response_model=schemas.PurchaseRegisterResponse)
async def get_purchase_register(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "purchase_register")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"rp:pr:{target_office_id if target_office_id is not None else 'all'}:{from_date}:{to_date}",
        30,
        lambda: service.get_purchase_register(
            session, from_date=from_date, to_date=to_date, office_id=target_office_id, include_unassigned=False
        ),
    )


@router.get("/bank-reconciliation", response_model=schemas.BankReconciliationResponse)
async def get_bank_reconciliation(
    bank_account_id: Optional[int] = Query(None),
    company_bank_account_id: Optional[int] = Query(None),
    from_date: Optional[date] = Query(None),
    as_of_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "bank_reconciliation")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await service.get_bank_reconciliation(
        session,
        bank_account_id=bank_account_id,
        company_bank_account_id=company_bank_account_id,
        from_date=from_date,
        as_of_date=as_of_date,
        office_id=target_office_id,
    )


async def _require_bank_recon_edit(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    from app.auth.dependencies import _matches_permission

    if is_admin_user(current_user):
        return current_user
    effective_role = get_effective_role(current_user, current_office.id if current_office else None)
    if effective_role and effective_role.permissions:
        has_perm = any(
            _matches_permission("reports", "bank_reconciliation", "edit", p.module, p.feature, p.permission, p.is_allowed)
            or _matches_permission("accounts", "*", "edit", p.module, p.feature, p.permission, p.is_allowed)
            for p in effective_role.permissions
        )
        if has_perm:
            return current_user
    raise ForbiddenException("Access denied. Missing permission to reconcile bank entries.")


@router.post("/bank-reconciliation/entries/{entry_id}/clear", response_model=schemas.BankReconTransaction)
async def mark_bank_entry_cleared_endpoint(
    entry_id: int,
    data: Optional[schemas.BankReconClearRequest] = None,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(_require_bank_recon_edit),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    entry, voucher = await service.set_bank_entry_clearance(
        session,
        entry_id=entry_id,
        cleared=True,
        current_user=current_user,
        clearance_date=data.clearance_date if data else None,
        office_id=target_office_id,
    )
    await log_activity(
        db=session,
        user=current_user,
        action="BANK_ENTRY_MARKED_CLEARED",
        module="reports",
        entity_type="LedgerEntry",
        entity_id=str(entry.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or target_office_id,
        details_json={
            "voucher_number": voucher.voucher_number,
            "voucher_type": voucher.voucher_type,
            "account_id": entry.account_id,
            "clearance_date": str(entry.clearance_date),
            "amount": float(entry.debit_amount or entry.credit_amount or 0),
        },
    )
    return schemas.BankReconTransaction(
        id=entry.id,
        entry_date=entry.entry_date,
        voucher_id=voucher.id,
        voucher_number=voucher.voucher_number,
        voucher_type=voucher.voucher_type,
        party_name=voucher.party_name,
        reference_number=voucher.reference_number,
        deposit_amount=entry.debit_amount or 0,
        withdrawal_amount=entry.credit_amount or 0,
        narration=entry.narration or voucher.narration,
        is_cleared=True,
        clearance_date=entry.clearance_date,
        cleared_at=entry.cleared_at,
        cleared_by_name=getattr(current_user, "full_name", None) or current_user.email,
    )


@router.post("/bank-reconciliation/entries/{entry_id}/unclear", response_model=schemas.BankReconTransaction)
async def mark_bank_entry_uncleared_endpoint(
    entry_id: int,
    data: Optional[schemas.BankReconUnclearRequest] = None,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(_require_bank_recon_edit),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    entry, voucher = await service.set_bank_entry_clearance(
        session,
        entry_id=entry_id,
        cleared=False,
        current_user=current_user,
        office_id=target_office_id,
    )
    await log_activity(
        db=session,
        user=current_user,
        action="BANK_ENTRY_MARKED_UNCLEARED",
        module="reports",
        entity_type="LedgerEntry",
        entity_id=str(entry.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or target_office_id,
        details_json={
            "voucher_number": voucher.voucher_number,
            "voucher_type": voucher.voucher_type,
            "account_id": entry.account_id,
            "reason": data.reason if data else None,
            "amount": float(entry.debit_amount or entry.credit_amount or 0),
        },
    )
    return schemas.BankReconTransaction(
        id=entry.id,
        entry_date=entry.entry_date,
        voucher_id=voucher.id,
        voucher_number=voucher.voucher_number,
        voucher_type=voucher.voucher_type,
        party_name=voucher.party_name,
        reference_number=voucher.reference_number,
        deposit_amount=entry.debit_amount or 0,
        withdrawal_amount=entry.credit_amount or 0,
        narration=entry.narration or voucher.narration,
        is_cleared=False,
        clearance_date=None,
        cleared_at=None,
        cleared_by_name=None,
    )


@router.get("/special-report", response_model=schemas.SpecialReportResponse)
async def get_special_report(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_reports_permission("view", "special_report")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await service.get_special_report(
        session,
        from_date=from_date,
        to_date=to_date,
        office_id=target_office_id,
    )


# ==============================================================================
# Background Arq Export Endpoints (architecture.md §8)
# ==============================================================================

@router.post("/export", response_model=schemas.ExportJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_report_export(
    data: schemas.ExportJobCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    current_user: User = Depends(require_reports_permission("export")),
):
    office_id = resolve_office_scope(current_office, current_user)
    job_id = f"exp_{uuid.uuid4().hex[:12]}"
    r = await get_redis_client()
    try:
        # Run export worker job asynchronously
        res = await generate_report_export_job(
            ctx=None,
            company_code=tenant.company_code.lower(),
            job_id=job_id,
            report_name=data.report_name,
            export_format=data.format,
            filters=data.filters,
            office_id=office_id,
            user_id=current_user.id,
        )
        return schemas.ExportJobResponse(**res)
    finally:
        await r.aclose()


def _verify_export_job_access(
    meta: dict,
    tenant: Tenant,
    current_office: Optional[Branch],
    current_user: User,
) -> None:
    if meta.get("company_code") and meta.get("company_code") != tenant.company_code.lower():
        raise ForbiddenException("Access denied for this tenant's export job.")
    ensure_record_office_access(meta.get("office_id"), current_office, current_user)


@router.get("/export-jobs/{job_id}", response_model=schemas.ExportJobResponse)
async def get_export_job_status(
    job_id: str,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    current_user: User = Depends(require_reports_permission("view")),
):
    r = await get_redis_client()
    try:
        meta_str = await r.get(f"export:{job_id}:meta")
        if not meta_str:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export job not found")
        meta = json.loads(meta_str)
        _verify_export_job_access(meta, tenant, current_office, current_user)
        return schemas.ExportJobResponse(**meta)
    finally:
        await r.aclose()


@router.get("/export-jobs/{job_id}/download")
async def download_export_file(
    job_id: str,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    current_user: User = Depends(require_reports_permission("export")),
):
    r = await get_redis_client()
    try:
        meta_str = await r.get(f"export:{job_id}:meta")
        if not meta_str:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export job not found or expired")
        meta = json.loads(meta_str)
        _verify_export_job_access(meta, tenant, current_office, current_user)
        data = await r.get(f"export:{job_id}:data")
        if not data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export file not ready or expired")
        return Response(
            content=data,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={job_id}.csv"},
        )
    finally:
        await r.aclose()
