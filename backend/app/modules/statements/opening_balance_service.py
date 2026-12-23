import csv
import io
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import raiseload, selectinload

from app.core.fy import derive_financial_year, fy_date_bounds, normalize_financial_year
from app.modules.statements import schemas
from app.tenant_db.models import (
    Account,
    AccountOpeningBalance,
    CompanyBankAccount,
    FinancialYearConfig,
    GroupInPrimary,
    LedgerEntry,
    OpeningBalanceAuditLog,
    PrimaryGroup,
    User,
    Voucher,
)

VALID_FRAMEWORKS = ("ICAI_AS", "COMPANIES_AS_SCH_III_DIV_I", "IND_AS_SCH_III_DIV_II")
VALID_ENTITIES = ("PROPRIETORSHIP", "PARTNERSHIP_LLP", "COMPANY_NON_INDAS", "COMPANY_INDAS")

_CATEGORY_LABELS = {
    "ASSETS": "Fixed & Other Assets",
    "CASH_BANK": "Cash & Bank Accounts",
    "SUNDRY_DEBTORS": "Sundry Debtors",
    "LOANS_ADVANCES": "Loans & Advances",
    "STOCK_INVENTORY": "Stock / Inventory",
    "LIABILITIES": "Current & Other Liabilities",
    "SUNDRY_CREDITORS": "Sundry Creditors",
    "CAPITAL_EQUITY": "Capital & Equity",
    "INCOME_EXPENSE": "Income & Expenses (Nominal)",
    "OTHER": "Other Accounts",
}

_CATEGORY_ORDER = [
    "ASSETS",
    "CASH_BANK",
    "SUNDRY_DEBTORS",
    "LOANS_ADVANCES",
    "STOCK_INVENTORY",
    "LIABILITIES",
    "SUNDRY_CREDITORS",
    "CAPITAL_EQUITY",
    "INCOME_EXPENSE",
    "OTHER",
]


def _classify_account_category(acc: Account) -> Tuple[str, bool, bool]:
    """
    Return (category_key, is_nominal, is_credit_nature_expected) for Indian AS / Schedule III classification.
    """
    grp = acc.group
    pg = grp.primary_group if grp else None
    g_code = ((grp.code if grp else "") or "").upper().strip()
    pg_code = ((pg.code if pg else "") or "").upper().strip()
    a_code = (acc.code or "").upper().strip()
    a_name = (acc.name or "").lower()

    is_contra_asset = a_code == "ACC_ACCUMULATED_DEP" or a_code.startswith("VEH_DEP_") or "accumulated dep" in a_name
    subgroup = acc.__dict__.get("subgroup")
    is_drawings = "drawing" in a_name or (subgroup and (subgroup.code or "").upper() == "CAP_DRAWINGS")

    if pg_code in ("INCOME", "REVENUE") or g_code in ("REV_DIRECT", "REV_INDIRECT", "SALES_ACC"):
        return "INCOME_EXPENSE", True, True
    if pg_code in ("EXPENSE", "EXPENSES") or g_code in ("EXP_DIRECT", "EXP_INDIRECT", "PURCHASE_ACC"):
        return "INCOME_EXPENSE", True, False

    if pg_code in ("EQUITY", "CAPITAL") or g_code in ("CAPITAL_GRP", "RESERVES_SURPLUS"):
        return "CAPITAL_EQUITY", False, (not is_drawings)

    if g_code == "DEBTORS" or acc.billing_client_id or acc.consigner_id:
        return "SUNDRY_DEBTORS", False, False
    if g_code == "CREDITORS" or acc.vendor_id:
        return "SUNDRY_CREDITORS", False, True
    if g_code in ("BANK", "CASH", "BANK_OD", "BANK_OCC") or acc.company_bank_account is not None:
        return "CASH_BANK", False, (g_code in ("BANK_OD", "BANK_OCC"))
    if g_code == "STOCK" or "stock" in a_name or "inventory" in a_name:
        return "STOCK_INVENTORY", False, False
    if g_code == "LOANS_ADV_ASSET" or acc.driver_id or acc.employee_id:
        return "LOANS_ADVANCES", False, False
    if pg_code in ("ASSET", "ASSETS") or g_code in ("FA", "CA", "INVESTMENTS", "MISC_EXP_ASSET"):
        return "ASSETS", False, is_contra_asset
    if pg_code in ("LIABILITY", "LIABILITIES", "LIAB") or g_code in ("CL", "TAX", "SECURED_LOANS", "UNSECURED_LOANS", "PROVISIONS", "SUSPENSE"):
        return "LIABILITIES", False, True

    return "OTHER", False, bool(pg and (pg.nature or "").upper() == "CREDIT")


async def get_fy_config(
    session: AsyncSession,
    financial_year: Optional[str] = None,
    office_id: Optional[int] = None,
) -> Optional[FinancialYearConfig]:
    norm_fy = normalize_financial_year(financial_year) or derive_financial_year()
    stmt = select(FinancialYearConfig).where(FinancialYearConfig.financial_year == norm_fy)
    if office_id is not None:
        stmt = stmt.where(or_(FinancialYearConfig.issuing_office_id == office_id, FinancialYearConfig.issuing_office_id.is_(None)))
        stmt = stmt.order_by(FinancialYearConfig.issuing_office_id.desc().nullslast())
    else:
        stmt = stmt.where(FinancialYearConfig.issuing_office_id.is_(None))
    return (await session.execute(stmt.limit(1))).scalars().first()


async def get_or_create_fy_config(
    session: AsyncSession,
    financial_year: str,
    office_id: Optional[int] = None,
    accounting_framework: Optional[str] = None,
    entity_type: Optional[str] = None,
) -> FinancialYearConfig:
    norm_fy = normalize_financial_year(financial_year) or derive_financial_year()
    stmt = select(FinancialYearConfig).where(
        FinancialYearConfig.financial_year == norm_fy,
        FinancialYearConfig.issuing_office_id == office_id if office_id is not None else FinancialYearConfig.issuing_office_id.is_(None),
    )
    cfg = (await session.execute(stmt.limit(1))).scalar_one_or_none()
    if not cfg:
        # Inherit framework/entity from most recent FY config if present
        prev_q = select(FinancialYearConfig).order_by(desc(FinancialYearConfig.id)).limit(1)
        if office_id is not None:
            prev_q = select(FinancialYearConfig).where(FinancialYearConfig.issuing_office_id == office_id).order_by(desc(FinancialYearConfig.id)).limit(1)
        prev_cfg = (await session.execute(prev_q)).scalar_one_or_none()
        cfg = FinancialYearConfig(
            issuing_office_id=office_id,
            financial_year=norm_fy,
            accounting_framework=accounting_framework or (prev_cfg.accounting_framework if prev_cfg else "ICAI_AS"),
            entity_type=entity_type or (prev_cfg.entity_type if prev_cfg else "PROPRIETORSHIP"),
            is_closed=False,
        )
        session.add(cfg)
        await session.flush()
    else:
        if accounting_framework:
            cfg.accounting_framework = accounting_framework
        if entity_type:
            cfg.entity_type = entity_type
    return cfg


async def get_fy_opening_snapshot(
    session: AsyncSession,
    financial_year: Optional[str] = None,
    office_id: Optional[int] = None,
) -> Tuple[str, Optional[FinancialYearConfig], bool, Optional[date], Dict[int, Tuple[Decimal, str]]]:
    """
    Shared FY opening-balance loader for Reports, Statements, and Master Ledgers.
    Returns:
      (norm_fy, cfg, has_carried_snapshot, fy_start_date, {account_id: (opening_balance, 'DR'|'CR')})
    If has_carried_snapshot is True, the FY begins at fy_start_date using ONLY AccountOpeningBalance rows
    (prevents double-counting historical transactions already carried forward into this FY).
    """
    norm_fy = normalize_financial_year(financial_year) or derive_financial_year()
    fy_start, _ = fy_date_bounds(norm_fy)
    cfg = await get_fy_config(session, norm_fy, office_id=office_id)

    ob_stmt = select(AccountOpeningBalance).where(AccountOpeningBalance.financial_year == norm_fy)
    if office_id is not None:
        ob_stmt = ob_stmt.where(or_(AccountOpeningBalance.issuing_office_id == office_id, AccountOpeningBalance.issuing_office_id.is_(None)))
    rows = list((await session.execute(ob_stmt)).scalars().all())
    ob_map = {
        r.account_id: (Decimal(str(r.opening_balance or "0.00")), (r.opening_balance_type or "DR").strip().upper())
        for r in rows
    }
    has_carried_snapshot = bool(cfg and cfg.carry_forward_from_fy)
    return norm_fy, cfg, has_carried_snapshot, fy_start, ob_map


def resolve_account_opening_tuple(
    acc: Account,
    ob_map: Dict[int, Tuple[Decimal, str]],
    has_carried_snapshot: bool,
    office_id: Optional[int] = None,
    include_opening: bool = True,
) -> Tuple[Decimal, str]:
    if not include_opening:
        return Decimal("0.00"), (acc.opening_balance_type or "DR").strip().upper()
    if office_id is not None and acc.issuing_office_id != office_id:
        return Decimal("0.00"), (acc.opening_balance_type or "DR").strip().upper()
    if acc.id in ob_map:
        return ob_map[acc.id]
    if has_carried_snapshot:
        return Decimal("0.00"), (acc.opening_balance_type or "DR").strip().upper()
    return Decimal(str(acc.opening_balance or "0.00")), (acc.opening_balance_type or "DR").strip().upper()


def validate_opening_entries(
    accounts: List[Account],
    resolved_balances: Dict[int, Tuple[Decimal, str]],
    entry_mode: str = "FY_OPENING",
    accounting_framework: str = "ICAI_AS",
    entity_type: str = "PROPRIETORSHIP",
) -> Tuple[Decimal, Decimal, Decimal, str, List[schemas.OpeningBalanceValidationIssue]]:
    """
    Validate double-entry equilibrium & applicable Indian Accounting rules (ICAI AS / Schedule III Div I / Ind AS Div II).
    """
    tot_dr = Decimal("0.00")
    tot_cr = Decimal("0.00")
    issues: List[schemas.OpeningBalanceValidationIssue] = []

    for acc in accounts:
        amt, b_type = resolved_balances.get(acc.id, (Decimal("0.00"), (acc.opening_balance_type or "DR").upper()))
        amt = Decimal(str(amt or "0.00")).quantize(Decimal("0.01"))
        b_type = "CR" if str(b_type).upper() == "CR" else "DR"
        if amt <= Decimal("0.00"):
            continue
        if b_type == "DR":
            tot_dr += amt
        else:
            tot_cr += amt

        cat_key, is_nominal, expected_cr = _classify_account_category(acc)
        g_code = ((acc.group.code if acc.group else "") or "").upper()

        # 1. Nominal Income/Expense opening balance rule
        if is_nominal:
            if entry_mode != "MID_YEAR_MIGRATION":
                issues.append(
                    schemas.OpeningBalanceValidationIssue(
                        severity="ERROR",
                        code="NOMINAL_OPENING_NOT_ALLOWED",
                        account_id=acc.id,
                        account_code=acc.code,
                        account_name=acc.name,
                        message=f"'{acc.name}' is an Income/Expense nominal ledger. Under {accounting_framework}, transfer year-end net profit/loss to Capital/Retained Earnings instead of carrying a nominal opening balance (or use Mid-Year Migration mode).",
                    )
                )
            else:
                issues.append(
                    schemas.OpeningBalanceValidationIssue(
                        severity="WARNING",
                        code="MID_YEAR_NOMINAL_CUTOVER",
                        account_id=acc.id,
                        account_code=acc.code,
                        account_name=acc.name,
                        message=f"Mid-year migration balance recorded on nominal ledger '{acc.name}'.",
                    )
                )

        # 2. Cash and Inventory (AS-2 / Ind AS 2) cannot hold Credit balance
        if g_code == "CASH" and b_type == "CR":
            issues.append(
                schemas.OpeningBalanceValidationIssue(
                    severity="ERROR",
                    code="NEGATIVE_CASH_NOT_ALLOWED",
                    account_id=acc.id,
                    account_code=acc.code,
                    account_name=acc.name,
                    message=f"Cash ledger '{acc.name}' cannot have a Credit (negative) opening balance.",
                )
            )
        if cat_key == "STOCK_INVENTORY" and b_type == "CR":
            std_name = "Ind AS 2" if accounting_framework == "IND_AS_SCH_III_DIV_II" else "AS-2"
            issues.append(
                schemas.OpeningBalanceValidationIssue(
                    severity="ERROR",
                    code="NEGATIVE_STOCK_NOT_ALLOWED",
                    account_id=acc.id,
                    account_code=acc.code,
                    account_name=acc.name,
                    message=f"Stock/Inventory '{acc.name}' cannot have a Credit opening balance under {std_name}.",
                )
            )

        # 3. Corporate Share Capital check under Companies Act / Ind AS
        if accounting_framework in ("COMPANIES_AS_SCH_III_DIV_I", "IND_AS_SCH_III_DIV_II") and g_code == "CAPITAL_GRP" and b_type == "DR":
            if "drawing" not in (acc.name or "").lower():
                issues.append(
                    schemas.OpeningBalanceValidationIssue(
                        severity="WARNING",
                        code="CORP_EQUITY_DEBIT_BALANCE",
                        account_id=acc.id,
                        account_code=acc.code,
                        account_name=acc.name,
                        message=f"Equity/Capital ledger '{acc.name}' shows Debit balance under {accounting_framework}; verify whether deficit belongs under Reserves & Surplus / Other Equity.",
                    )
                )

        # 4. Advisory contra-nature flags
        is_actual_cr = (b_type == "CR")
        if not is_nominal and cat_key not in ("STOCK_INVENTORY",) and g_code != "CASH":
            if is_actual_cr != expected_cr:
                hint = (
                    "Advance from Customer (reclassified to Current Liability in Schedule III)"
                    if cat_key == "SUNDRY_DEBTORS"
                    else (
                        "Advance to Supplier (reclassified to Current Asset in Schedule III)"
                        if cat_key == "SUNDRY_CREDITORS"
                        else f"Contra-nature {b_type} opening balance (normally {'CR' if expected_cr else 'DR'})"
                    )
                )
                issues.append(
                    schemas.OpeningBalanceValidationIssue(
                        severity="WARNING",
                        code="CONTRA_NATURE_BALANCE",
                        account_id=acc.id,
                        account_code=acc.code,
                        account_name=acc.name,
                        message=f"'{acc.name}': {hint}.",
                    )
                )

    diff = abs(tot_dr - tot_cr).quantize(Decimal("0.01"))
    excess_side = "BALANCED" if diff < Decimal("0.01") else ("DR" if tot_dr > tot_cr else "CR")
    if diff >= Decimal("0.01"):
        issues.insert(
            0,
            schemas.OpeningBalanceValidationIssue(
                severity="ERROR",
                code="OPENING_BALANCE_UNBALANCED",
                message=f"Total Opening Debits (₹{tot_dr:,.2f}) do not equal Total Opening Credits (₹{tot_cr:,.2f}). Difference: ₹{diff:,.2f} excess {excess_side}.",
            ),
        )

    return tot_dr, tot_cr, diff, excess_side, issues


async def _load_all_office_accounts(session: AsyncSession, office_id: Optional[int]) -> List[Account]:
    stmt = (
        select(Account)
        .options(
            raiseload("*"),
            selectinload(Account.group).options(
                raiseload("*"),
                selectinload(GroupInPrimary.primary_group).options(raiseload("*")),
            ),
            selectinload(Account.subgroup).options(raiseload("*")),
            selectinload(Account.company_bank_account).options(raiseload("*")),
        )
        .where(Account.is_active == True)
        .order_by(Account.code.asc(), Account.id.asc())
    )
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    return list((await session.execute(stmt)).scalars().all())


async def get_opening_balance_details(
    session: AsyncSession,
    financial_year: Optional[str] = None,
    category: Optional[str] = None,
    include_zero: bool = True,
    office_id: Optional[int] = None,
) -> schemas.OpeningBalanceResponse:
    from app.modules.accounts.service import ensure_standard_accounts

    await ensure_standard_accounts(session, office_id=office_id)
    norm_fy, cfg, has_carried_snapshot, _, ob_map = await get_fy_opening_snapshot(
        session, financial_year=financial_year, office_id=office_id
    )
    all_accounts = await _load_all_office_accounts(session, office_id=office_id)

    # Fetch row metadata (source/entry_mode/notes) when stored per-FY
    meta_map: Dict[int, AccountOpeningBalance] = {}
    meta_q = select(AccountOpeningBalance).where(AccountOpeningBalance.financial_year == norm_fy)
    if office_id is not None:
        meta_q = meta_q.where(or_(AccountOpeningBalance.issuing_office_id == office_id, AccountOpeningBalance.issuing_office_id.is_(None)))
    for r in (await session.execute(meta_q)).scalars().all():
        meta_map[r.account_id] = r

    resolved_map: Dict[int, Tuple[Decimal, str]] = {}
    cat_agg: Dict[str, Dict[str, Any]] = {
        k: {"cnt": 0, "dr": Decimal("0.00"), "cr": Decimal("0.00")} for k in _CATEGORY_ORDER
    }

    rows_out: List[schemas.OpeningBalanceAccount] = []
    for acc in all_accounts:
        open_bal, open_type = resolve_account_opening_tuple(acc, ob_map, has_carried_snapshot, office_id=office_id)
        resolved_map[acc.id] = (open_bal, open_type)

        cat_key, is_nominal, expected_cr = _classify_account_category(acc)
        bucket = cat_agg.setdefault(cat_key, {"cnt": 0, "dr": Decimal("0.00"), "cr": Decimal("0.00")})
        if open_bal > Decimal("0.00"):
            bucket["cnt"] += 1
            if open_type == "DR":
                bucket["dr"] += open_bal
            else:
                bucket["cr"] += open_bal

        if not include_zero and open_bal <= Decimal("0.00"):
            continue
        if category and category.upper() != "ALL" and cat_key != category.upper():
            continue

        m = meta_map.get(acc.id)
        grp = acc.group
        pg = grp.primary_group if grp else None
        rows_out.append(
            schemas.OpeningBalanceAccount(
                account_id=acc.id,
                account_code=acc.code,
                account_name=acc.name,
                group_name=grp.name if grp else "Unassigned",
                group_code=grp.code if grp else "",
                primary_group_name=pg.name if pg else "Unassigned",
                primary_group_code=pg.code if pg else "",
                subgroup_name=acc.subgroup.name if acc.subgroup else None,
                category_key=cat_key,
                opening_balance=open_bal,
                opening_balance_type=open_type,
                source=m.source if m else ("CARRY_FORWARD" if has_carried_snapshot else "BASE_LEDGER"),
                entry_mode=m.entry_mode if m else "FY_OPENING",
                notes=m.notes if m else None,
                is_nominal=is_nominal,
                is_contra_nature=(open_bal > 0 and ((open_type == "CR") != expected_cr)),
            )
        )

    entry_mode = next((m.entry_mode for m in meta_map.values() if m.entry_mode == "MID_YEAR_MIGRATION"), "FY_OPENING")
    framework = cfg.accounting_framework if cfg else "ICAI_AS"
    entity_type = cfg.entity_type if cfg else "PROPRIETORSHIP"
    tot_dr, tot_cr, diff, excess_side, issues = validate_opening_entries(
        all_accounts, resolved_map, entry_mode=entry_mode, accounting_framework=framework, entity_type=entity_type
    )

    cat_summary: List[schemas.OpeningBalanceCategorySummary] = []
    for ck in _CATEGORY_ORDER:
        b = cat_agg[ck]
        net = b["dr"] - b["cr"]
        cat_summary.append(
            schemas.OpeningBalanceCategorySummary(
                category_key=ck,
                category_label=_CATEGORY_LABELS.get(ck, ck),
                account_count=b["cnt"],
                total_debit=b["dr"],
                total_credit=b["cr"],
                net_balance=abs(net),
                net_type="NIL" if net == Decimal("0.00") else ("DR" if net > 0 else "CR"),
            )
        )

    return schemas.OpeningBalanceResponse(
        accounts=rows_out,
        total_debit=tot_dr,
        total_credit=tot_cr,
        difference=diff,
        excess_side=excess_side,
        is_balanced=(diff < Decimal("0.01")),
        account_count=len(rows_out),
        financial_year=norm_fy,
        accounting_framework=framework,
        entity_type=entity_type,
        is_closed=bool(cfg and cfg.is_closed),
        carry_forward_from_fy=cfg.carry_forward_from_fy if cfg else None,
        category_summary=cat_summary,
        validation_issues=issues,
    )


async def _should_sync_base_account(session: AsyncSession, norm_fy: str, office_id: Optional[int]) -> bool:
    """Only sync Account.opening_balance when editing the earliest/base FY so closed prior FYs are untouched."""
    q = select(FinancialYearConfig).where(FinancialYearConfig.financial_year < norm_fy)
    if office_id is not None:
        q = q.where(FinancialYearConfig.issuing_office_id == office_id)
    earlier = (await session.execute(q.limit(1))).scalar_one_or_none()
    if earlier:
        return False
    cfg = await get_fy_config(session, norm_fy, office_id=office_id)
    return not bool(cfg and cfg.carry_forward_from_fy)


async def validate_opening_balances_payload(
    session: AsyncSession,
    data: schemas.OpeningBalanceBulkSaveRequest,
    office_id: Optional[int] = None,
) -> schemas.OpeningBalanceValidateResponse:
    norm_fy, cfg, has_carried_snapshot, _, ob_map = await get_fy_opening_snapshot(
        session, financial_year=data.financial_year, office_id=office_id
    )
    all_accounts = await _load_all_office_accounts(session, office_id=office_id)
    resolved: Dict[int, Tuple[Decimal, str]] = {
        acc.id: resolve_account_opening_tuple(acc, ob_map, has_carried_snapshot, office_id=office_id)
        for acc in all_accounts
    }
    for e in data.entries:
        if e.account_id in resolved:
            resolved[e.account_id] = (Decimal(str(e.opening_balance)), e.opening_balance_type)

    framework = data.accounting_framework or (cfg.accounting_framework if cfg else "ICAI_AS")
    entity_type = data.entity_type or (cfg.entity_type if cfg else "PROPRIETORSHIP")
    tot_dr, tot_cr, diff, excess_side, issues = validate_opening_entries(
        all_accounts, resolved, entry_mode=data.entry_mode, accounting_framework=framework, entity_type=entity_type
    )
    if cfg and cfg.is_closed:
        issues.insert(
            0,
            schemas.OpeningBalanceValidationIssue(
                severity="ERROR",
                code="FINANCIAL_YEAR_CLOSED",
                message=f"Financial Year {norm_fy} is closed/locked. Opening balances cannot be modified.",
            ),
        )
    has_blocking = any(i.severity == "ERROR" for i in issues)
    return schemas.OpeningBalanceValidateResponse(
        financial_year=norm_fy,
        accounting_framework=framework,
        entity_type=entity_type,
        total_debit=tot_dr,
        total_credit=tot_cr,
        difference=diff,
        excess_side=excess_side,
        is_balanced=(diff < Decimal("0.01")),
        can_post=(not has_blocking),
        issues=issues,
    )


async def bulk_save_opening_balances(
    session: AsyncSession,
    data: schemas.OpeningBalanceBulkSaveRequest,
    office_id: Optional[int] = None,
    user: Optional[User] = None,
    source: str = "BULK_SAVE",
) -> schemas.OpeningBalanceResponse:
    norm_fy = normalize_financial_year(data.financial_year) or derive_financial_year()
    cfg = await get_or_create_fy_config(
        session, norm_fy, office_id=office_id,
        accounting_framework=data.accounting_framework,
        entity_type=data.entity_type,
    )
    if cfg.is_closed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Financial Year {norm_fy} is closed and locked. Reopen the year or edit the current open FY.",
        )

    all_accounts = await _load_all_office_accounts(session, office_id=office_id)
    acc_by_id = {a.id: a for a in all_accounts}
    _, _, has_carried_snapshot, fy_start, ob_map = await get_fy_opening_snapshot(
        session, financial_year=norm_fy, office_id=office_id
    )

    resolved: Dict[int, Tuple[Decimal, str]] = {
        a.id: resolve_account_opening_tuple(a, ob_map, has_carried_snapshot, office_id=office_id)
        for a in all_accounts
    }
    updates_by_id: Dict[int, schemas.OpeningBalanceLineInput] = {}
    for entry in data.entries:
        if entry.account_id not in acc_by_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ledger Account #{entry.account_id} not found or belongs to another branch.",
            )
        amt = Decimal(str(entry.opening_balance or "0.00")).quantize(Decimal("0.01"))
        resolved[entry.account_id] = (amt, entry.opening_balance_type)
        updates_by_id[entry.account_id] = entry

    tot_dr, tot_cr, diff, _, issues = validate_opening_entries(
        all_accounts,
        resolved,
        entry_mode=data.entry_mode,
        accounting_framework=cfg.accounting_framework,
        entity_type=cfg.entity_type,
    )
    blocking = [i for i in issues if i.severity == "ERROR" and not (data.allow_unbalanced_draft and i.code == "OPENING_BALANCE_UNBALANCED")]
    if blocking:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=blocking[0].message)

    existing_rows = {
        r.account_id: r
        for r in (
            await session.execute(
                select(AccountOpeningBalance).where(
                    AccountOpeningBalance.financial_year == norm_fy,
                    AccountOpeningBalance.account_id.in_(list(updates_by_id.keys())),
                )
            )
        ).scalars().all()
    } if updates_by_id else {}

    sync_base = await _should_sync_base_account(session, norm_fy, office_id=office_id)
    bank_acc_ids = [
        acc_by_id[aid].company_bank_account.id
        for aid in updates_by_id
        if getattr(acc_by_id[aid], "company_bank_account", None) is not None
    ]
    banks_by_id = (
        {
            b.id: b
            for b in (await session.execute(select(CompanyBankAccount).where(CompanyBankAccount.id.in_(bank_acc_ids)))).scalars().all()
        }
        if bank_acc_ids and sync_base
        else {}
    )

    user_id = getattr(user, "id", None)
    user_name = getattr(user, "full_name", None) or getattr(user, "email", None) or "System"

    for aid, entry in updates_by_id.items():
        acc = acc_by_id[aid]
        new_amt = Decimal(str(entry.opening_balance or "0.00")).quantize(Decimal("0.01"))
        new_type = entry.opening_balance_type
        prev_amt, prev_type = resolve_account_opening_tuple(acc, ob_map, has_carried_snapshot, office_id=office_id)

        row = existing_rows.get(aid)
        if not row:
            row = AccountOpeningBalance(
                issuing_office_id=acc.issuing_office_id or office_id,
                account_id=aid,
                financial_year=norm_fy,
                opening_balance=new_amt,
                opening_balance_type=new_type,
                source=source,
                entry_mode=data.entry_mode,
                as_of_date=fy_start,
                notes=entry.notes,
                updated_by_id=user_id,
            )
            session.add(row)
        else:
            row.opening_balance = new_amt
            row.opening_balance_type = new_type
            row.source = source
            row.entry_mode = data.entry_mode
            row.notes = entry.notes
            row.updated_by_id = user_id

        if sync_base:
            acc.opening_balance = new_amt
            acc.opening_balance_type = new_type
            if getattr(acc, "company_bank_account", None) and acc.company_bank_account.id in banks_by_id:
                ba = banks_by_id[acc.company_bank_account.id]
                ba.opening_balance = new_amt
                ba.opening_balance_type = new_type
                ba.opening_balance_date = fy_start

        if prev_amt != new_amt or prev_type != new_type:
            session.add(
                OpeningBalanceAuditLog(
                    issuing_office_id=acc.issuing_office_id or office_id,
                    financial_year=norm_fy,
                    account_id=acc.id,
                    account_code=acc.code,
                    account_name=acc.name,
                    previous_balance=prev_amt,
                    previous_type=prev_type,
                    new_balance=new_amt,
                    new_type=new_type,
                    action=source,
                    accounting_framework=cfg.accounting_framework,
                    reason=data.reason or entry.notes,
                    user_id=user_id,
                    user_name=user_name,
                )
            )

    await session.commit()
    return await get_opening_balance_details(session, financial_year=norm_fy, office_id=office_id)


async def import_opening_balances(
    session: AsyncSession,
    data: schemas.OpeningBalanceImportRequest,
    office_id: Optional[int] = None,
    user: Optional[User] = None,
) -> schemas.OpeningBalanceImportResponse:
    norm_fy = normalize_financial_year(data.financial_year) or derive_financial_year()
    all_accounts = await _load_all_office_accounts(session, office_id=office_id)
    by_code = {(a.code or "").strip().upper(): a for a in all_accounts if a.code}
    by_name = {(a.name or "").strip().lower(): a for a in all_accounts if a.name}

    matched_entries: List[schemas.OpeningBalanceLineInput] = []
    unmatched: List[str] = []
    for row in data.rows:
        acc = None
        if row.account_code:
            acc = by_code.get(row.account_code.strip().upper())
        if not acc and row.account_name:
            acc = by_name.get(row.account_name.strip().lower())
        if not acc:
            unmatched.append(row.account_code or row.account_name or "Unknown Account")
            continue
        matched_entries.append(
            schemas.OpeningBalanceLineInput(
                account_id=acc.id,
                opening_balance=row.opening_balance,
                opening_balance_type=row.opening_balance_type,
                notes=row.notes,
            )
        )

    bulk_req = schemas.OpeningBalanceBulkSaveRequest(
        financial_year=norm_fy,
        entry_mode=data.entry_mode,
        accounting_framework=data.accounting_framework,
        entity_type=data.entity_type,
        reason=data.reason or "Migration import",
        entries=matched_entries,
    )
    check = await validate_opening_balances_payload(session, bulk_req, office_id=office_id)
    if unmatched:
        check.issues.insert(
            0,
            schemas.OpeningBalanceValidationIssue(
                severity="ERROR",
                code="UNMATCHED_IMPORT_ACCOUNTS",
                message=f"{len(unmatched)} imported ledger row(s) could not be matched: {', '.join(unmatched[:5])}.",
            ),
        )
        check.can_post = False

    posted = False
    if not data.dry_run:
        if not check.can_post:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=check.issues[0].message)
        await bulk_save_opening_balances(session, bulk_req, office_id=office_id, user=user, source="MIGRATION_IMPORT")
        posted = True

    return schemas.OpeningBalanceImportResponse(
        financial_year=norm_fy,
        matched_count=len(matched_entries),
        unmatched_rows=unmatched,
        total_debit=check.total_debit,
        total_credit=check.total_credit,
        difference=check.difference,
        is_balanced=check.is_balanced,
        posted=posted,
        issues=check.issues,
    )


async def _resolve_profit_transfer_account(
    session: AsyncSession,
    framework: str,
    entity_type: str,
    office_id: Optional[int],
) -> Account:
    use_capital = (framework == "ICAI_AS") or (entity_type in ("PROPRIETORSHIP", "PARTNERSHIP_LLP") and framework != "IND_AS_SCH_III_DIV_II")
    pref_code = "ACC_CAPITAL" if use_capital else "ACC_RETAINED_EARNINGS"
    pref_name = "Owners / Share Capital Account" if use_capital else "Retained Earnings / Reserves & Surplus"
    grp_code = "CAPITAL_GRP" if use_capital else "RESERVES_SURPLUS"

    q = select(Account).where(Account.code == pref_code)
    if office_id is not None:
        q = q.where(Account.issuing_office_id == office_id)
    acc = (await session.execute(q.limit(1))).scalar_one_or_none()
    if acc:
        return acc

    from app.modules.accounts.service import ensure_standard_accounts
    await ensure_standard_accounts(session, office_id=office_id)
    acc = (await session.execute(q.limit(1))).scalar_one_or_none()
    if acc:
        return acc

    grp_q = select(GroupInPrimary).where(GroupInPrimary.code == grp_code)
    if office_id is not None:
        grp_q = grp_q.where(GroupInPrimary.issuing_office_id == office_id)
    grp = (await session.execute(grp_q.limit(1))).scalar_one_or_none() or (
        await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == grp_code).limit(1))
    ).scalar_one_or_none()
    acc = Account(
        issuing_office_id=office_id,
        name=pref_name,
        code=pref_code,
        group_id=grp.id if grp else 1,
        opening_balance=Decimal("0.00"),
        opening_balance_type="CR",
        is_active=True,
    )
    session.add(acc)
    await session.flush()
    return acc


async def carry_forward_financial_year(
    session: AsyncSession,
    data: schemas.CarryForwardRequest,
    office_id: Optional[int] = None,
    user: Optional[User] = None,
) -> schemas.CarryForwardResponse:
    """
    Bring forward previous FY closing balances (Assets, Liabilities, Equity + Net Profit/Loss transferred
    per ICAI AS / Schedule III / Ind AS) into target FY as exact balanced opening balances.
    """
    from app.modules.reports.service import _account_opening_dr_cr, _load_branch_ledger_and_accounts

    from_fy = normalize_financial_year(data.from_financial_year)
    to_fy = normalize_financial_year(data.to_financial_year)
    if not from_fy or not to_fy or from_fy == to_fy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please specify distinct valid source and target Financial Years (e.g., 2025-2026 -> 2026-2027).",
        )

    from_start, from_end = fy_date_bounds(from_fy)
    to_start, _ = fy_date_bounds(to_fy)
    if not from_end or not to_start or from_end >= to_start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Target Financial Year '{to_fy}' must be chronologically after '{from_fy}'.",
        )

    from_cfg = await get_fy_config(session, from_fy, office_id=office_id)
    to_cfg = await get_fy_config(session, to_fy, office_id=office_id)
    if to_cfg and to_cfg.is_closed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Target Financial Year {to_fy} is closed/locked and cannot receive carry-forward balances.",
        )

    framework = data.accounting_framework or (to_cfg.accounting_framework if to_cfg else (from_cfg.accounting_framework if from_cfg else "ICAI_AS"))
    entity_type = data.entity_type or (to_cfg.entity_type if to_cfg else (from_cfg.entity_type if from_cfg else "PROPRIETORSHIP"))

    # Load previous FY closing snapshot (opening of from_fy + txns up to from_end)
    accounts, ledger_map = await _load_branch_ledger_and_accounts(
        session, effective_to=from_end, from_date=None, office_id=office_id, financial_year=from_fy
    )
    _, _, from_has_carried, _, from_ob_map = await get_fy_opening_snapshot(session, from_fy, office_id=office_id)

    profit_acc = await _resolve_profit_transfer_account(session, framework, entity_type, office_id=office_id)
    if all(a.id != profit_acc.id for a in accounts):
        p_loaded = (
            await session.execute(
                select(Account)
                .options(raiseload("*"), selectinload(Account.group).options(raiseload("*"), selectinload(GroupInPrimary.primary_group).options(raiseload("*"))))
                .where(Account.id == profit_acc.id)
            )
        ).scalar_one_or_none()
        if p_loaded:
            accounts.append(p_loaded)

    net_profit = Decimal("0.00")
    carried_map: Dict[int, Decimal] = {}  # signed: +DR, -CR

    for acc in accounts:
        _, init_dr, init_cr = _account_opening_dr_cr(
            acc, office_id=office_id, include_opening=True, fy_open_map=from_ob_map, has_carried_snapshot=from_has_carried
        )
        txn_dr, txn_cr = ledger_map.get(acc.id, (Decimal("0.00"), Decimal("0.00")))
        _, is_nominal, _ = _classify_account_category(acc)

        if is_nominal:
            # Nominal P&L closing credit excess = net profit
            net_profit += (init_cr + txn_cr) - (init_dr + txn_dr)
            carried_map[acc.id] = Decimal("0.00")
        else:
            closing_signed = (init_dr + txn_dr) - (init_cr + txn_cr)
            carried_map[acc.id] = closing_signed

    # Apply Net Profit / Loss to Profit Transfer Account (Credit increases Equity/Retained Earnings; Loss debits)
    carried_map[profit_acc.id] = carried_map.get(profit_acc.id, Decimal("0.00")) - net_profit

    lines_preview: List[schemas.CarryForwardLinePreview] = []
    tot_dr = Decimal("0.00")
    tot_cr = Decimal("0.00")
    acc_lookup = {a.id: a for a in accounts}

    for aid, signed_val in carried_map.items():
        amt = abs(signed_val).quantize(Decimal("0.01"))
        if amt < Decimal("0.01"):
            continue
        b_type = "DR" if signed_val > Decimal("0.00") else "CR"
        if b_type == "DR":
            tot_dr += amt
        else:
            tot_cr += amt
        acc = acc_lookup[aid]
        grp = acc.group
        pg = grp.primary_group if grp else None
        note = f"Includes Net {'Profit' if net_profit >= 0 else 'Loss'} ₹{abs(net_profit):,.2f} transferred from FY {from_fy}" if aid == profit_acc.id else None
        lines_preview.append(
            schemas.CarryForwardLinePreview(
                account_id=aid,
                account_code=acc.code,
                account_name=acc.name,
                group_name=grp.name if grp else "Unassigned",
                primary_group_name=pg.name if pg else "Unassigned",
                opening_balance=amt,
                opening_balance_type=b_type,
                note=note,
            )
        )

    diff = abs(tot_dr - tot_cr).quantize(Decimal("0.01"))
    is_balanced = diff < Decimal("0.01")
    posted = False

    if not data.dry_run:
        if not is_balanced:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Carry-forward computation from FY {from_fy} is out of balance by ₹{diff:,.2f}. Fix source Trial Balance before closing.",
            )
        to_cfg = await get_or_create_fy_config(
            session, to_fy, office_id=office_id, accounting_framework=framework, entity_type=entity_type
        )
        to_cfg.carry_forward_from_fy = from_fy
        to_cfg.carried_forward_at = datetime.now(timezone.utc)

        user_id = getattr(user, "id", None)
        user_name = getattr(user, "full_name", None) or getattr(user, "email", None) or "System"

        # Reset/upsert all active office accounts for to_fy
        all_office_accs = await _load_all_office_accounts(session, office_id=office_id)
        existing_to = {
            r.account_id: r
            for r in (
                await session.execute(
                    select(AccountOpeningBalance).where(
                        AccountOpeningBalance.financial_year == to_fy,
                        AccountOpeningBalance.account_id.in_([a.id for a in all_office_accs]),
                    )
                )
            ).scalars().all()
        } if all_office_accs else {}

        for acc in all_office_accs:
            signed_val = carried_map.get(acc.id, Decimal("0.00"))
            new_amt = abs(signed_val).quantize(Decimal("0.01"))
            new_type = "CR" if signed_val < Decimal("0.00") else ("CR" if (new_amt == 0 and acc.opening_balance_type == "CR") else "DR")
            if new_amt == Decimal("0.00"):
                new_type = (acc.opening_balance_type or "DR").upper()

            row = existing_to.get(acc.id)
            prev_amt = Decimal(str(row.opening_balance or "0.00")) if row else Decimal("0.00")
            prev_type = (row.opening_balance_type or "DR") if row else new_type
            if not row:
                session.add(
                    AccountOpeningBalance(
                        issuing_office_id=acc.issuing_office_id or office_id,
                        account_id=acc.id,
                        financial_year=to_fy,
                        opening_balance=new_amt,
                        opening_balance_type=new_type,
                        source="CARRY_FORWARD",
                        entry_mode="FY_OPENING",
                        as_of_date=to_start,
                        notes=f"Carried forward closing balance from FY {from_fy}",
                        updated_by_id=user_id,
                    )
                )
            else:
                row.opening_balance = new_amt
                row.opening_balance_type = new_type
                row.source = "CARRY_FORWARD"
                row.entry_mode = "FY_OPENING"
                row.as_of_date = to_start
                row.notes = f"Carried forward closing balance from FY {from_fy}"
                row.updated_by_id = user_id

            if new_amt > Decimal("0.00") or prev_amt != new_amt:
                session.add(
                    OpeningBalanceAuditLog(
                        issuing_office_id=acc.issuing_office_id or office_id,
                        financial_year=to_fy,
                        account_id=acc.id,
                        account_code=acc.code,
                        account_name=acc.name,
                        previous_balance=prev_amt,
                        previous_type=prev_type,
                        new_balance=new_amt,
                        new_type=new_type,
                        action="CARRY_FORWARD",
                        accounting_framework=framework,
                        reason=data.reason or f"Carry forward closing balance from FY {from_fy}",
                        user_id=user_id,
                        user_name=user_name,
                    )
                )

        if data.close_source_fy:
            src_cfg = await get_or_create_fy_config(session, from_fy, office_id=office_id)
            src_cfg.is_closed = True
            src_cfg.closed_at = datetime.now(timezone.utc)
            src_cfg.closed_by_id = user_id
            session.add(
                OpeningBalanceAuditLog(
                    issuing_office_id=office_id,
                    financial_year=from_fy,
                    previous_balance=Decimal("0.00"),
                    previous_type="DR",
                    new_balance=Decimal("0.00"),
                    new_type="DR",
                    action="FY_CLOSE",
                    accounting_framework=framework,
                    reason=data.reason or f"Closed after carry-forward to FY {to_fy}",
                    user_id=user_id,
                    user_name=user_name,
                )
            )

        await session.commit()
        posted = True

    return schemas.CarryForwardResponse(
        from_financial_year=from_fy,
        to_financial_year=to_fy,
        accounting_framework=framework,
        entity_type=entity_type,
        net_profit_transferred=abs(net_profit).quantize(Decimal("0.01")),
        profit_transfer_account_name=profit_acc.name,
        profit_transfer_type="CR" if net_profit >= Decimal("0.00") else "DR",
        total_debit=tot_dr,
        total_credit=tot_cr,
        difference=diff,
        is_balanced=is_balanced,
        posted=posted,
        lines=lines_preview,
    )


async def update_fy_config(
    session: AsyncSession,
    data: schemas.FinancialYearConfigUpdateRequest,
    office_id: Optional[int] = None,
    user: Optional[User] = None,
) -> schemas.OpeningBalanceResponse:
    norm_fy = normalize_financial_year(data.financial_year) or derive_financial_year()
    cfg = await get_or_create_fy_config(
        session, norm_fy, office_id=office_id,
        accounting_framework=data.accounting_framework,
        entity_type=data.entity_type,
    )
    user_id = getattr(user, "id", None)
    user_name = getattr(user, "full_name", None) or getattr(user, "email", None) or "System"

    if data.is_closed is not None and data.is_closed != cfg.is_closed:
        cfg.is_closed = data.is_closed
        cfg.closed_at = datetime.now(timezone.utc) if data.is_closed else None
        cfg.closed_by_id = user_id if data.is_closed else None
        session.add(
            OpeningBalanceAuditLog(
                issuing_office_id=office_id,
                financial_year=norm_fy,
                action="FY_CLOSE" if data.is_closed else "FY_REOPEN",
                accounting_framework=cfg.accounting_framework,
                reason=data.reason or ("Closed Financial Year" if data.is_closed else "Reopened Financial Year"),
                user_id=user_id,
                user_name=user_name,
            )
        )
    elif data.accounting_framework or data.entity_type:
        session.add(
            OpeningBalanceAuditLog(
                issuing_office_id=office_id,
                financial_year=norm_fy,
                action="FRAMEWORK_CHANGE",
                accounting_framework=cfg.accounting_framework,
                reason=data.reason or f"Updated framework to {cfg.accounting_framework} / {cfg.entity_type}",
                user_id=user_id,
                user_name=user_name,
            )
        )

    await session.commit()
    return await get_opening_balance_details(session, financial_year=norm_fy, office_id=office_id)


async def list_opening_balance_audits(
    session: AsyncSession,
    financial_year: Optional[str] = None,
    account_id: Optional[int] = None,
    office_id: Optional[int] = None,
    limit: int = 200,
) -> List[schemas.OpeningBalanceAuditItem]:
    norm_fy = normalize_financial_year(financial_year)
    stmt = select(OpeningBalanceAuditLog).order_by(desc(OpeningBalanceAuditLog.created_at), desc(OpeningBalanceAuditLog.id)).limit(limit)
    if norm_fy:
        stmt = stmt.where(OpeningBalanceAuditLog.financial_year == norm_fy)
    if account_id:
        stmt = stmt.where(OpeningBalanceAuditLog.account_id == account_id)
    if office_id is not None:
        stmt = stmt.where(or_(OpeningBalanceAuditLog.issuing_office_id == office_id, OpeningBalanceAuditLog.issuing_office_id.is_(None)))
    rows = (await session.execute(stmt)).scalars().all()
    return [
        schemas.OpeningBalanceAuditItem(
            id=r.id,
            financial_year=r.financial_year,
            account_id=r.account_id,
            account_code=r.account_code,
            account_name=r.account_name,
            previous_balance=Decimal(str(r.previous_balance or "0.00")),
            previous_type=r.previous_type,
            new_balance=Decimal(str(r.new_balance or "0.00")),
            new_type=r.new_type,
            action=r.action,
            accounting_framework=r.accounting_framework,
            reason=r.reason,
            user_name=r.user_name,
            created_at=r.created_at,
        )
        for r in rows
    ]


async def export_opening_balance_csv(
    session: AsyncSession,
    report_type: str = "LEDGER_WISE",
    financial_year: Optional[str] = None,
    office_id: Optional[int] = None,
) -> Tuple[str, str]:
    buf = io.StringIO()
    w = csv.writer(buf)
    norm_fy = normalize_financial_year(financial_year) or derive_financial_year()
    rt = (report_type or "LEDGER_WISE").strip().upper()

    if rt == "AUDIT":
        audits = await list_opening_balance_audits(session, financial_year=norm_fy, office_id=office_id)
        w.writerow(["Timestamp", "FY", "Action", "Account Code", "Account Name", "Prev Amount", "Prev Dr/Cr", "New Amount", "New Dr/Cr", "Framework", "User", "Reason"])
        for a in audits:
            w.writerow([a.created_at.isoformat(), a.financial_year, a.action, a.account_code or "", a.account_name or "", a.previous_balance, a.previous_type, a.new_balance, a.new_type, a.accounting_framework or "", a.user_name or "", a.reason or ""])
        return f"opening_balance_audit_{norm_fy}.csv", buf.getvalue()

    ob = await get_opening_balance_details(session, financial_year=norm_fy, include_zero=False, office_id=office_id)
    if rt == "SUMMARY":
        w.writerow(["Category", "Accounts With OB", "Total Debit (INR)", "Total Credit (INR)", "Net Balance", "Dr/Cr"])
        for c in ob.category_summary:
            w.writerow([c.category_label, c.account_count, c.total_debit, c.total_credit, c.net_balance, c.net_type])
        w.writerow(["TOTAL", ob.account_count, ob.total_debit, ob.total_credit, ob.difference, ob.excess_side])
        return f"opening_balance_summary_{norm_fy}.csv", buf.getvalue()

    if rt == "DIFFERENCE":
        w.writerow(["Severity", "Rule Code", "Account Code", "Account Name", "Message"])
        if not ob.validation_issues:
            w.writerow(["INFO", "BALANCED", "", "", f"Opening Trial Balance is balanced: Total Dr ₹{ob.total_debit:,.2f} == Total Cr ₹{ob.total_credit:,.2f}."])
        for iss in ob.validation_issues:
            w.writerow([iss.severity, iss.code, iss.account_code or "", iss.account_name or "", iss.message])
        return f"opening_balance_differences_{norm_fy}.csv", buf.getvalue()

    # Default: LEDGER_WISE / TRIAL_BALANCE
    w.writerow(["Primary Group", "Group", "Category", "Account Code", "Account Name", "Debit (INR)", "Credit (INR)", "Source", "Notes"])
    for a in ob.accounts:
        dr = a.opening_balance if a.opening_balance_type == "DR" else Decimal("0.00")
        cr = a.opening_balance if a.opening_balance_type == "CR" else Decimal("0.00")
        w.writerow([a.primary_group_name, a.group_name, a.category_key, a.account_code, a.account_name, dr, cr, a.source, a.notes or ""])
    w.writerow(["", "", "", "", "TOTAL", ob.total_debit, ob.total_credit, ob.excess_side, f"Difference: {ob.difference}"])
    return f"opening_trial_balance_{norm_fy}.csv", buf.getvalue()
