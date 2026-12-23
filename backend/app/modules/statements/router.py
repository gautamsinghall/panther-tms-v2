from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenant_db.session import get_tenant_db
from app.tenant_db.models import User, Branch
from app.auth.dependencies import (
    get_current_user,
    get_current_office,
    require_permission,
    is_admin_user,
    get_effective_role,
    _matches_permission,
    resolve_office_scope,
)
from app.core.cache import cached_tenant_call
from app.core.errors import ForbiddenException
from app.modules.statements import opening_balance_service, schemas, service
from app.services.activity_logger import log_activity

router = APIRouter(
    prefix="/statements",
    tags=["Statements"],
    dependencies=[Depends(require_permission("statements", "general", "view"))],
)



def require_statements_permission(permission: str = "view", feature: Optional[str] = None):
    async def _check(
        current_user: User = Depends(get_current_user),
        current_office: Optional[Branch] = Depends(get_current_office),
    ):
        if is_admin_user(current_user):
            return current_user
        effective_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException(f"Access denied to statements.{feature or '*'}.{permission}")
        if feature:
            has_perm = any(
                _matches_permission("statements", feature, permission, p.module, p.feature, p.permission, p.is_allowed)
                for p in effective_role.permissions
            )
            if not has_perm:
                raise ForbiddenException(f"Access denied. Missing permission: statements.{feature}.{permission}")
            return current_user
        has_any = any(
            _matches_permission("statements", "*", permission, p.module, p.feature, p.permission, p.is_allowed)
            for p in effective_role.permissions
        )
        if not has_any:
            raise ForbiddenException("Access denied to statements module.")
        return current_user
    return _check


@router.get("/gst-output", response_model=schemas.GSTOutputResponse)
async def get_gst_output(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "gst_output")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_gst_output(
        session,
        from_date=from_date,
        to_date=to_date,
        office_id=office_id,
    )


@router.get("/gst-input", response_model=schemas.GSTInputResponse)
async def get_gst_input(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "gst_input")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_gst_input(
        session,
        from_date=from_date,
        to_date=to_date,
        office_id=office_id,
    )


@router.get("/os-debtor", response_model=schemas.OSDebtorResponse)
async def get_os_debtor(
    as_of_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "os_debtor")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"st:os_dr:{office_id if office_id is not None else 'all'}:{as_of_date}",
        30,
        lambda: service.get_os_debtor(session, as_of_date=as_of_date, office_id=office_id),
    )


@router.get("/os-creditor", response_model=schemas.OSCreditorResponse)
async def get_os_creditor(
    as_of_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "os_creditor")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"st:os_cr:{office_id if office_id is not None else 'all'}:{as_of_date}",
        30,
        lambda: service.get_os_creditor(session, as_of_date=as_of_date, office_id=office_id),
    )


@router.get("/tds-payable", response_model=schemas.TDSPayableResponse)
async def get_tds_payable(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "tds_payable")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"st:tds_p:{office_id if office_id is not None else 'all'}:{from_date}:{to_date}",
        30,
        lambda: service.get_tds_payable(session, from_date=from_date, to_date=to_date, office_id=office_id),
    )


@router.get("/tds-return", response_model=schemas.TDSReturnResponse)
async def get_tds_return(
    quarter: Optional[str] = Query("Q1"),
    financial_year: Optional[str] = Query("2026-27"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "tds_return")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_tds_return(
        session,
        quarter=quarter,
        financial_year=financial_year,
        office_id=office_id,
    )


@router.get("/opening-balance", response_model=schemas.OpeningBalanceResponse)
async def get_opening_balance_details(
    financial_year: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    include_zero: bool = Query(True),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await opening_balance_service.get_opening_balance_details(
        session,
        financial_year=financial_year,
        category=category,
        include_zero=include_zero,
        office_id=office_id,
    )


@router.post("/opening-balance/validate", response_model=schemas.OpeningBalanceValidateResponse)
async def validate_opening_balances(
    data: schemas.OpeningBalanceBulkSaveRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await opening_balance_service.validate_opening_balances_payload(session, data, office_id=office_id)


@router.put("/opening-balance/bulk", response_model=schemas.OpeningBalanceResponse)
async def save_opening_balances_bulk(
    data: schemas.OpeningBalanceBulkSaveRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("edit", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    res = await opening_balance_service.bulk_save_opening_balances(
        session, data, office_id=office_id, user=current_user, source="BULK_SAVE"
    )
    await log_activity(
        db=session,
        user=current_user,
        action="OPENING_BALANCE_SAVED",
        module="statements",
        entity_type="OpeningBalance",
        entity_identifier=res.financial_year,
        office_id=office_id,
        details=f"Saved {len(data.entries)} opening balance entries for FY {res.financial_year} ({res.accounting_framework})",
    )
    return res


@router.post("/opening-balance/import", response_model=schemas.OpeningBalanceImportResponse)
async def import_opening_balances(
    data: schemas.OpeningBalanceImportRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("create", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    res = await opening_balance_service.import_opening_balances(
        session, data, office_id=office_id, user=current_user
    )
    if res.posted:
        await log_activity(
            db=session,
            user=current_user,
            action="OPENING_BALANCE_IMPORTED",
            module="statements",
            entity_type="OpeningBalance",
            entity_identifier=res.financial_year,
            office_id=office_id,
            details=f"Imported {res.matched_count} opening balance rows for FY {res.financial_year}",
        )
    return res


@router.post("/opening-balance/carry-forward", response_model=schemas.CarryForwardResponse)
async def carry_forward_opening_balances(
    data: schemas.CarryForwardRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("edit", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    res = await opening_balance_service.carry_forward_financial_year(
        session, data, office_id=office_id, user=current_user
    )
    if res.posted:
        await log_activity(
            db=session,
            user=current_user,
            action="FY_CARRY_FORWARD",
            module="statements",
            entity_type="FinancialYear",
            entity_identifier=f"{res.from_financial_year} -> {res.to_financial_year}",
            office_id=office_id,
            details=f"Carried forward closing balances from {res.from_financial_year} to {res.to_financial_year}",
        )
    return res


@router.post("/opening-balance/fy-config", response_model=schemas.OpeningBalanceResponse)
async def update_fy_config(
    data: schemas.FinancialYearConfigUpdateRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("edit", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    res = await opening_balance_service.update_fy_config(session, data, office_id=office_id, user=current_user)
    await log_activity(
        db=session,
        user=current_user,
        action="FY_CONFIG_UPDATED",
        module="statements",
        entity_type="FinancialYear",
        entity_identifier=res.financial_year,
        office_id=office_id,
        details=f"Updated FY {res.financial_year}: framework={res.accounting_framework}, entity={res.entity_type}, closed={res.is_closed}",
    )
    return res


@router.get("/opening-balance/audit", response_model=List[schemas.OpeningBalanceAuditItem])
async def get_opening_balance_audits(
    financial_year: Optional[str] = Query(None),
    account_id: Optional[int] = Query(None),
    limit: int = Query(200, ge=1, le=500),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await opening_balance_service.list_opening_balance_audits(
        session, financial_year=financial_year, account_id=account_id, office_id=office_id, limit=limit
    )


@router.get("/opening-balance/export")
async def export_opening_balance_csv(
    report_type: str = Query("LEDGER_WISE"),
    financial_year: Optional[str] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_statements_permission("view", "opening_balance")),
):
    office_id = resolve_office_scope(current_office, current_user)
    fname, csv_body = await opening_balance_service.export_opening_balance_csv(
        session, report_type=report_type, financial_year=financial_year, office_id=office_id
    )
    return StreamingResponse(
        iter([csv_body]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )
