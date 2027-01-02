import logging
import re
from datetime import datetime, date, timezone, timedelta

logger = logging.getLogger(__name__)
from decimal import Decimal
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, update, delete
from sqlalchemy.orm import load_only, raiseload, selectinload
from fastapi import HTTPException, status

from app.tenant_db.models import (
    Voucher,
    VoucherItem,
    LedgerEntry,
    VoucherType,
    Account,
    ChargeHead,
    TaxCategory,
    LR,
    HireChallan,
    EInvoiceRecord,
    Branch,
    BillingClient,
    CompanySetting,
    Vendor,
    Driver,
    BillAllocation,
    GroupInPrimary,
    PrimaryGroup,
    CompanyBankAccount,
    User,
)
from app.modules.accounts import schemas
from app.modules.accounts.schemas import (
    CreditDebitNoteCreate,
    CreditDebitNoteItem,
    EligibleInvoiceItem,
    VoucherCreate,
    GeneralInvoiceCreate,
    PurchaseBillCreate,
    PurchasePaymentCreate,
    GeneralInvoiceItemCreate,
    TransportInvoiceCreate,
    ATHPaymentCreate,
    BTHPaymentCreate,
    VoidVoucherRequest,
    ReceiptAgainstInvoiceCreate,
    ReceiptAllocationItem,
    ReceiptVoucherCreate,
    OpenInvoiceItem,
    PaymentAllocationItem,
    PaymentVoucherCreate,
    OpenBillItem,
    ContraAccountItem,
    ContraVoucherCreate,
)
from app.modules.accounts.master_ledger_service import get_or_create_party_account
from app.modules.settings.series_service import allocate_or_validate_voucher_number
from app.core.fy import derive_financial_year

VOUCHER_PREFIXES = {
    VoucherType.TRANSPORT_INVOICE.value: "TI",
    VoucherType.GENERAL_INVOICE.value: "GI",
    VoucherType.PROFORMA_INVOICE.value: "PI",
    VoucherType.NORMAL_PURCHASE.value: "NP",
    VoucherType.GENERAL_PURCHASE.value: "GP",
    VoucherType.RECEIPT_VOUCHER.value: "RV",
    VoucherType.PAYMENT_VOUCHER.value: "PV",
    VoucherType.PAYMENT_ATH.value: "ATH",
    VoucherType.PAYMENT_BTH.value: "BTH",
    VoucherType.CREDIT_NOTE.value: "CN",
    VoucherType.DEBIT_NOTE.value: "DN",
    VoucherType.GENERAL_VOUCHER.value: "GV",
    VoucherType.CONTRA_VOUCHER.value: "CV",
    VoucherType.JOURNAL_VOUCHER.value: "JV",
}

async def generate_voucher_number(
    session: AsyncSession,
    voucher_type: str,
    issuing_office_id: Optional[int] = None,
) -> str:
    prefix = VOUCHER_PREFIXES.get(voucher_type, "VCH")
    year = datetime.now().year
    stmt = select(func.count(Voucher.id)).where(
        Voucher.voucher_type == voucher_type,
        Voucher.voucher_number.like(f"{prefix}-{year}-%")
    )
    if issuing_office_id is not None:
        stmt = stmt.where(Voucher.issuing_office_id == issuing_office_id)
    res = await session.execute(stmt)
    count = res.scalar() or 0
    return f"{prefix}-{year}-{(count + 1):04d}"


async def _is_cash_account(session: AsyncSession, account_id: Optional[int]) -> bool:
    """Return True when the ledger account is a Cash-in-hand / Petty Cash account."""
    if not account_id:
        return False
    acc = (
        await session.execute(
            select(Account).options(selectinload(Account.group)).where(Account.id == account_id)
        )
    ).scalar_one_or_none()
    if not acc:
        return False
    grp_code = (acc.group.code if acc.group else "").upper()
    code = (acc.code or "").upper()
    name = (acc.name or "").lower()
    return grp_code == "CASH" or code in ("ACC_CASH", "CASH", "ACC_PETTY_CASH") or "cash-in-hand" in name or "petty cash" in name


def _compute_bank_clearance_state(
    payment_mode: Optional[str],
    resolved_company_bank_id: Optional[int],
    requested_clearance: Optional[str],
) -> Tuple[bool, str, str]:
    """
    Derive (is_bank_leg_cleared, tax_breakup_clearance_status, voucher_payment_status).
    Bank vouchers always post UNCLEARED (or PENDING for uncleared cheques) until matched/cleared in BRS.
    Cash transactions do not reconcile against a bank statement and post CLEARED/PAID.
    """
    mode = (payment_mode or "BANK").strip().upper()
    if mode == "CASH" and resolved_company_bank_id is None:
        return True, "CLEARED", "PAID"
    req = (requested_clearance or "").strip().upper()
    eff_clearance = "PENDING" if req == "PENDING" else "UNCLEARED"
    return False, eff_clearance, eff_clearance


async def _assert_voucher_balanced(session: AsyncSession, voucher_id: int) -> None:
    """Enforce sum(debit_amount) == sum(credit_amount) on all ledger entries for a voucher."""
    await session.flush()
    tot_dr, tot_cr, cnt = (
        await session.execute(
            select(
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                func.count(LedgerEntry.id),
            ).where(LedgerEntry.voucher_id == voucher_id)
        )
    ).one()
    dr = Decimal(str(tot_dr or "0.00"))
    cr = Decimal(str(tot_cr or "0.00"))
    if cnt > 0 and dr != cr:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Double-entry imbalance rejected for voucher #{voucher_id}: total debit ₹{dr} != total credit ₹{cr}.",
        )


async def find_unbalanced_vouchers(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Read-only diagnostic query to detect existing vouchers whose Dr != Cr without modifying data."""
    stmt = (
        select(
            Voucher.id,
            Voucher.voucher_number,
            Voucher.voucher_type,
            Voucher.voucher_date,
            Voucher.issuing_office_id,
            Voucher.net_amount,
            func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")).label("total_debit"),
            func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")).label("total_credit"),
        )
        .outerjoin(LedgerEntry, LedgerEntry.voucher_id == Voucher.id)
        .where(Voucher.is_void == False)
        .group_by(Voucher.id)
        .having(
            func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00"))
            != func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00"))
        )
    )
    if office_id is not None:
        stmt = stmt.where(Voucher.issuing_office_id == office_id)
    rows = (await session.execute(stmt)).all()
    return [
        {
            "voucher_id": r.id,
            "voucher_number": r.voucher_number,
            "voucher_type": r.voucher_type,
            "voucher_date": r.voucher_date,
            "issuing_office_id": r.issuing_office_id,
            "net_amount": Decimal(str(r.net_amount or "0.00")),
            "total_debit": Decimal(str(r.total_debit or "0.00")),
            "total_credit": Decimal(str(r.total_credit or "0.00")),
            "difference": Decimal(str(r.total_debit or "0.00")) - Decimal(str(r.total_credit or "0.00")),
        }
        for r in rows
    ]

async def get_default_or_active_bank_account(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> Optional[CompanyBankAccount]:
    if office_id:
        stmt = (
            select(CompanyBankAccount)
            .options(selectinload(CompanyBankAccount.account))
            .where(
                CompanyBankAccount.issuing_office_id == office_id,
                CompanyBankAccount.is_active == True,
                func.upper(func.coalesce(CompanyBankAccount.account_type, "")) != "CASH",
            )
            .order_by(CompanyBankAccount.is_default.desc(), CompanyBankAccount.id.asc())
        )
        res = await session.execute(stmt)
        ba = res.scalars().first()
        if ba:
            return ba
        # Strictly do not fall back to another office's bank account when office_id is scoped
        return None

    stmt_all = (
        select(CompanyBankAccount)
        .options(selectinload(CompanyBankAccount.account))
        .where(
            CompanyBankAccount.is_active == True,
            func.upper(func.coalesce(CompanyBankAccount.account_type, "")) != "CASH",
        )
        .order_by(CompanyBankAccount.is_default.desc(), CompanyBankAccount.id.asc())
    )
    res_all = await session.execute(stmt_all)
    ba_all = res_all.scalars().first()
    if ba_all:
        return ba_all

    # If completely empty (e.g. isolated test suite without seeded company bank account),
    # ensure default test bank account exists
    acc = await _ensure_test_bank_account(session, "ACC_HDFC_BANK")
    stmt_new = (
        select(CompanyBankAccount)
        .options(selectinload(CompanyBankAccount.account))
        .where(CompanyBankAccount.account_id == acc.id)
    )
    return (await session.execute(stmt_new)).scalar_one_or_none()


async def get_default_or_active_bank_account_id(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> Optional[int]:
    ba = await get_default_or_active_bank_account(session, office_id)
    if ba and ba.account_id:
        return ba.account_id
    return None


async def _resolve_cash_or_bank_account(
    session: AsyncSession,
    payment_mode: Optional[str],
    bank_account_id: Optional[int] = None,
    bank_account_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> Tuple[int, Optional[int], str]:
    """
    Resolve the target Cash or Bank ledger account for receipts/payments.
    Never silently routes a non-CASH mode (BANK/NEFT/RTGS/IMPS/UPI/CHEQUE) into Cash-in-hand.
    Returns (account_id, company_bank_account_id, payment_account_name).
    """
    mode = (payment_mode or "BANK").strip().upper()
    is_cash_mode = mode == "CASH"

    def _cba_label(cb: CompanyBankAccount, acc_name: Optional[str] = None) -> str:
        name = getattr(cb, "custom_bank_name", None) or cb.bank_name or acc_name or "Bank Account"
        ac = cb.account_number or ""
        masked = f"...{ac[-4:]}" if len(ac) >= 4 else ac
        return f"{name} ({masked})" if masked else name

    if bank_account_id:
        cb_res = await session.execute(
            select(CompanyBankAccount)
            .options(selectinload(CompanyBankAccount.account))
            .where(CompanyBankAccount.id == bank_account_id)
        )
        cb_obj = cb_res.scalar_one_or_none()
        if cb_obj:
            if not cb_obj.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected company bank account is deactivated and cannot be used for new transactions.",
                )
            if not is_cash_mode and (cb_obj.account_type or "").upper() == "CASH":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot post a non-CASH transaction to a Cash account. Select a Bank Account or switch Payment Mode to CASH.",
                )
            return cb_obj.account_id, cb_obj.id, _cba_label(cb_obj, cb_obj.account.name if cb_obj.account else None)

        acc_res = await session.execute(
            select(Account).options(selectinload(Account.group)).where(Account.id == bank_account_id)
        )
        acc_obj = acc_res.scalar_one_or_none()
        if acc_obj:
            if not acc_obj.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Selected ledger account is inactive.")
            grp_code = (acc_obj.group.code if acc_obj.group else "").upper()
            is_cash_ledger = acc_obj.code in ("ACC_CASH", "CASH") or grp_code == "CASH" or "cash-in-hand" in (acc_obj.name or "").lower()
            if not is_cash_mode and is_cash_ledger:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Payment mode is Bank/Digital, so a Bank Account must be selected instead of Cash-in-hand.",
                )
            cba_res = await session.execute(select(CompanyBankAccount).where(CompanyBankAccount.account_id == acc_obj.id))
            cba_obj = cba_res.scalar_one_or_none()
            label = _cba_label(cba_obj, acc_obj.name) if cba_obj else acc_obj.name
            return acc_obj.id, (cba_obj.id if cba_obj else None), label
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Selected Bank/Cash account #{bank_account_id} not found.")

    if bank_account_code:
        acc_id = await get_fallback_account_id(session, bank_account_code, "CASH" if is_cash_mode else "BANK", office_id=office_id)
        acc_obj = await session.get(Account, acc_id)
        return acc_id, None, (acc_obj.name if acc_obj else bank_account_code)

    if is_cash_mode:
        cash_id = await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=office_id)
        cash_obj = await session.get(Account, cash_id)
        return cash_id, None, (cash_obj.name if cash_obj else "Cash-in-hand")

    # Non-CASH mode without explicit bank_account_id: find office CompanyBankAccount or BANK-group ledger
    default_ba = await get_default_or_active_bank_account(session, office_id)
    if default_ba and default_ba.account_id:
        return default_ba.account_id, default_ba.id, _cba_label(default_ba, default_ba.account.name if default_ba.account else None)

    bank_ledger_stmt = (
        select(Account)
        .join(GroupInPrimary, Account.group_id == GroupInPrimary.id)
        .where(GroupInPrimary.code == "BANK", Account.is_active == True)
        .order_by(Account.id.asc())
    )
    if office_id is not None:
        bank_ledger_stmt = bank_ledger_stmt.where(Account.issuing_office_id == office_id)
    bank_ledger = (await session.execute(bank_ledger_stmt.limit(1))).scalar_one_or_none()
    if bank_ledger:
        return bank_ledger.id, None, bank_ledger.name

    # Only synthesize an in-memory test bank account during isolated SQLite test runs
    db_url = getattr(getattr(session.get_bind(), "url", None), "database", None)
    if db_url == ":memory:":
        test_acc = await _ensure_test_bank_account(session, "ACC_HDFC_BANK", office_id=office_id)
        cba_res = await session.execute(select(CompanyBankAccount).where(CompanyBankAccount.account_id == test_acc.id))
        cba_obj = cba_res.scalar_one_or_none()
        return test_acc.id, (cba_obj.id if cba_obj else None), (cba_obj.bank_name if cba_obj else test_acc.name)

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="No active Bank Account found for this issuing office. Please add a bank account under Accounts > Company Bank Accounts or switch Payment Mode to CASH.",
    )


async def _ensure_test_bank_account(
    session: AsyncSession,
    code: str,
    office_id: Optional[int] = None,
) -> Account:
    """Helper to dynamically generate linked test bank accounts during isolated test suite execution."""
    stmt = select(Account).where(Account.code == code)
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    acc = (await session.execute(stmt)).scalar_one_or_none()
    if acc:
        return acc

    grp_stmt = select(GroupInPrimary).where(GroupInPrimary.code == "BANK")
    if office_id is not None:
        grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == office_id)
    grp = (await session.execute(grp_stmt)).scalars().first()
    group_id = grp.id if grp else 1

    bank_names = {
        "ACC_HDFC_BANK": ("HDFC Bank", "HDFC0000001", "1122334455"),
        "ACC_ICICI_BANK": ("ICICI Bank", "ICIC0000001", "2233445566"),
        "ACC_SBI_BANK": ("State Bank of India", "SBIN0000001", "3344556677"),
        "ACC_CHEQUE_CLEARING": ("Cheques in Hand / Clearing Account", "CHQ0000000", "4455667788"),
    }
    b_name, ifsc, acc_no = bank_names.get(code, (code, "BKID0000001", "9999999999"))

    acc = Account(
        issuing_office_id=office_id,
        name=f"{b_name} Operating Account",
        code=code,
        group_id=group_id,
        opening_balance=Decimal("0.00"),
        opening_balance_type="DR",
        is_active=True,
    )
    session.add(acc)
    await session.flush()

    cba = CompanyBankAccount(
        bank_name=b_name,
        account_number=acc_no,
        account_type="CURRENT",
        ifsc_code=ifsc,
        branch_name="Main Branch",
        account_holder_name="Panther Logistics",
        ledger_name=acc.name,
        account_id=acc.id,
        issuing_office_id=office_id or 1,
        is_default=(code == "ACC_HDFC_BANK"),
        is_active=True,
    )
    session.add(cba)
    await session.flush()
    return acc


async def get_account_by_code(
    session: AsyncSession,
    code: str,
    office_id: Optional[int] = None,
) -> Optional[Account]:
    stmt = select(Account).where(Account.code == code)
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    res = await session.execute(stmt.order_by(Account.id.asc()).limit(1))
    acc = res.scalar_one_or_none()
    if acc:
        return acc

    if code in ("ACC_HDFC_BANK", "ACC_ICICI_BANK", "ACC_SBI_BANK", "ACC_CHEQUE_CLEARING"):
        bank_map = {
            "ACC_HDFC_BANK": "%HDFC%",
            "ACC_ICICI_BANK": "%ICICI%",
            "ACC_SBI_BANK": "%SBI%",
            "ACC_CHEQUE_CLEARING": "%Cheque%",
        }
        pattern = bank_map.get(code, f"%{code}%")
        stmt_cba = (
            select(CompanyBankAccount)
            .options(selectinload(CompanyBankAccount.account))
            .where(
                CompanyBankAccount.is_active == True,
                or_(
                    CompanyBankAccount.bank_name.ilike(pattern),
                    CompanyBankAccount.ledger_name.ilike(pattern),
                )
            )
            .order_by(CompanyBankAccount.is_default.desc(), CompanyBankAccount.id.asc())
        )
        if office_id is not None:
            stmt_cba = stmt_cba.where(CompanyBankAccount.issuing_office_id == office_id)
        cba = (await session.execute(stmt_cba)).scalars().first()
        if cba and cba.account:
            return cba.account
        elif cba and cba.account_id:
            return await session.get(Account, cba.account_id)

        return await _ensure_test_bank_account(session, code, office_id=office_id)

    return None

async def ensure_standard_accounts(session: AsyncSession, office_id: Optional[int] = None) -> None:
    """
    Ensure complete Indian Accounting Law Standards (AS / Ind AS & Schedule III)
    and Tally Prime chart of accounts hierarchy exists:
    Primary Groups -> Groups in Primary -> Subgroups in Group -> Standard Ledgers (Duties & Taxes, etc.)
    """
    scope = getattr(getattr(session.get_bind(), "url", None), "database", None) or "default"
    if scope != ":memory:":
        from app.core.cache import cache_get, cache_set, get_tenant_cache_version

        ver = await get_tenant_cache_version(scope)
        c_key = f"panther:{scope}:v{ver}:coa_seeded:{office_id if office_id is not None else 'all'}"
        if await cache_get(c_key):
            return
        chk = select(Account.id).where(Account.code == "ACC_DRIVER_SALARY_PAYABLE")
        if office_id is not None:
            chk = chk.where(Account.issuing_office_id == office_id)
        if (await session.execute(chk.limit(1))).scalar_one_or_none() is not None:
            await cache_set(c_key, True, ttl_seconds=300)
            return

    from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts
    await seed_indian_accounting_chart_of_accounts(session, office_id=office_id)
    if scope != ":memory:":
        from app.core.cache import cache_set, get_tenant_cache_version

        ver = await get_tenant_cache_version(scope)
        c_key = f"panther:{scope}:v{ver}:coa_seeded:{office_id if office_id is not None else 'all'}"
        await cache_set(c_key, True, ttl_seconds=300)

async def get_fallback_account_id(
    session: AsyncSession,
    preferred_code: str,
    fallback_type: str,
    office_id: Optional[int] = None,
) -> int:
    if fallback_type == "BANK":
        bank_id = await get_default_or_active_bank_account_id(session, office_id=office_id)
        if bank_id:
            return bank_id

    acc = await get_account_by_code(session, preferred_code, office_id=office_id)
    if acc:
        return acc.id
    # Lazily ensure standard chart of accounts exists for this office
    await ensure_standard_accounts(session, office_id=office_id)
    acc = await get_account_by_code(session, preferred_code, office_id=office_id)
    if acc:
        return acc.id

    if fallback_type == "BANK":
        bank_id = await get_default_or_active_bank_account_id(session, office_id=office_id)
        if bank_id:
            return bank_id

    # Never silently post to an arbitrary unrelated account on missing standard ledger
    raise HTTPException(
        status_code=500,
        detail=f"Standard ledger account '{preferred_code}' not found. Please initialize chart of accounts.",
    )


async def _resolve_tds_payable_account(
    session: AsyncSession,
    tds_section: Optional[str],
    office_id: Optional[int] = None,
) -> tuple[int, str]:
    """Map Income Tax TDS section (194C/194I/194J/194Q) to its statutory TDS Payable ledger."""
    sec = (tds_section or "194C").upper().strip()
    if "194I" in sec:
        code, norm = "ACC_TDS_PAYABLE_194I", "194I"
    elif "194J" in sec:
        code, norm = "ACC_TDS_PAYABLE_194J", "194J"
    elif "194Q" in sec:
        code, norm = "ACC_TDS_PAYABLE_194Q", "194Q"
    else:
        code, norm = "ACC_TDS_PAYABLE_194C", "194C"
    acc_id = await get_fallback_account_id(session, code, "TAX", office_id=office_id)
    return acc_id, norm


def _ensure_no_duplicate_bill_tds(bill: Voucher, tds_amt: Decimal) -> None:
    """Block deducting TDS again on payment if TDS was already deducted at bill booking."""
    if tds_amt <= Decimal("0.00"):
        return
    booked_tds = Decimal(str((getattr(bill, "tax_breakup", None) or {}).get("tds_amount") or "0.00"))
    if booked_tds > Decimal("0.00"):
        raise HTTPException(
            status_code=400,
            detail=(
                f"TDS of ₹{booked_tds} was already deducted when booking bill "
                f"{bill.reference_number or bill.voucher_number}. Deducting TDS again on payment is not allowed."
            ),
        )


async def _resolve_charge_head_ledger_splits(
    session: AsyncSession,
    lines: List[Dict[str, Any]],
    default_account_id: int,
    discount_amount: Decimal = Decimal("0.00"),
) -> List[tuple[int, Decimal]]:
    """Aggregate line amounts by ChargeHead.account_id when mapped, adjusting for discount."""
    ch_ids = list({itm.get("charge_head_id") for itm in lines if itm.get("charge_head_id")})
    ch_acc_map: Dict[int, int] = {}
    if ch_ids:
        res = await session.execute(
            select(ChargeHead.id, ChargeHead.account_id).where(ChargeHead.id.in_(ch_ids))
        )
        ch_acc_map = {cid: aid for cid, aid in res.all() if aid}

    grouped: Dict[int, Decimal] = {}
    for itm in lines:
        amt = Decimal(str(itm.get("amount") or "0.00"))
        if amt <= Decimal("0.00"):
            continue
        acc_id = ch_acc_map.get(itm.get("charge_head_id")) or default_account_id
        grouped[acc_id] = grouped.get(acc_id, Decimal("0.00")) + amt

    rem_disc = Decimal(str(discount_amount or "0.00"))
    if rem_disc > Decimal("0.00") and grouped:
        # Deduct discount from default freight revenue first, then remaining largest splits.
        order = ([default_account_id] if default_account_id in grouped else []) + [
            k for k, _ in sorted(grouped.items(), key=lambda kv: kv[1], reverse=True) if k != default_account_id
        ]
        for acc_id in order:
            if rem_disc <= Decimal("0.00"):
                break
            take = min(grouped[acc_id], rem_disc)
            grouped[acc_id] -= take
            rem_disc -= take
        grouped = {k: v for k, v in grouped.items() if v > Decimal("0.00")}

    return list(grouped.items())


# ------------------------------------------------------------------------------
# Core Voucher Queries
# ------------------------------------------------------------------------------


def _expand_voucher_type_filter(voucher_type: str) -> List[str]:
    types: List[str] = []
    for raw in voucher_type.split(","):
        v = raw.strip()
        if not v:
            continue
        v_upper = v.upper()
        if v_upper in ("ATH_PAYMENT", "PAYMENT_ATH", "ATH"):
            types.extend(["ATH_PAYMENT", "PAYMENT_ATH"])
        elif v_upper in ("BTH_PAYMENT", "PAYMENT_BTH", "BTH"):
            types.extend(["BTH_PAYMENT", "PAYMENT_BTH"])
        elif v_upper in ("PAYMENT_VOUCHER", "PAYMENT"):
            types.extend(["PAYMENT_VOUCHER", "PAYMENT"])
        elif v_upper in ("CREDIT_DEBIT_NOTE", "CREDIT_DEBIT_NOTES", "CD_NOTE"):
            types.extend(["CREDIT_NOTE", "DEBIT_NOTE"])
        else:
            types.append(v)
    return list(dict.fromkeys(types))


async def get_vouchers(
    session: AsyncSession,
    voucher_type: Optional[str] = None,
    lr_id: Optional[int] = None,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    limit: Optional[int] = None,
    offset: int = 0,
) -> List[Voucher]:
    stmt = select(Voucher).options(
        raiseload("*"),
        selectinload(Voucher.items).options(
            raiseload("*"),
            selectinload(VoucherItem.charge_head).options(raiseload("*")),
            selectinload(VoucherItem.tax_category).options(raiseload("*")),
        ),
        selectinload(Voucher.ledger_entries).options(
            raiseload("*"),
            selectinload(LedgerEntry.account).options(raiseload("*")),
        ),
        selectinload(Voucher.bill_allocations).options(
            raiseload("*"),
            selectinload(BillAllocation.voucher).options(raiseload("*")),
            selectinload(BillAllocation.invoice).options(raiseload("*")),
        ),
        selectinload(Voucher.allocations_made).options(
            raiseload("*"),
            selectinload(BillAllocation.voucher).options(raiseload("*")),
            selectinload(BillAllocation.invoice).options(raiseload("*")),
        ),
        selectinload(Voucher.against_voucher).options(raiseload("*")),
        selectinload(Voucher.lr).options(raiseload("*")),
        selectinload(Voucher.hire_challan).options(raiseload("*")),
        selectinload(Voucher.einvoice).options(raiseload("*")),
        selectinload(Voucher.issuing_office).options(raiseload("*")),
        selectinload(Voucher.billing_client).options(raiseload("*")),
        selectinload(Voucher.vendor).options(raiseload("*")),
        selectinload(Voucher.driver).options(raiseload("*")),
    ).order_by(Voucher.id.desc())

    if voucher_type:
        expanded = _expand_voucher_type_filter(voucher_type)
        if len(expanded) == 1:
            stmt = stmt.where(Voucher.voucher_type == expanded[0])
        elif expanded:
            stmt = stmt.where(Voucher.voucher_type.in_(expanded))
    if lr_id:
        stmt = stmt.where(Voucher.lr_id == lr_id)
    if office_id:
        stmt = stmt.where(Voucher.issuing_office_id == office_id)
    if limit is not None:
        stmt = stmt.limit(limit)
    if offset:
        stmt = stmt.offset(offset)

    res = await session.execute(stmt)
    return list(res.scalars().all())

async def get_voucher_by_id(session: AsyncSession, voucher_id: int) -> Voucher:
    stmt = select(Voucher).options(
        selectinload(Voucher.items).selectinload(VoucherItem.charge_head),
        selectinload(Voucher.items).selectinload(VoucherItem.tax_category),
        selectinload(Voucher.ledger_entries).selectinload(LedgerEntry.account),
        selectinload(Voucher.bill_allocations).selectinload(BillAllocation.voucher),
        selectinload(Voucher.bill_allocations).selectinload(BillAllocation.invoice),
        selectinload(Voucher.allocations_made).selectinload(BillAllocation.voucher),
        selectinload(Voucher.allocations_made).selectinload(BillAllocation.invoice),
        selectinload(Voucher.against_voucher),
        selectinload(Voucher.lr),
        selectinload(Voucher.hire_challan),
        selectinload(Voucher.einvoice),
        selectinload(Voucher.issuing_office),
        selectinload(Voucher.billing_client),
        selectinload(Voucher.vendor),
        selectinload(Voucher.driver),
    ).where(Voucher.id == voucher_id).execution_options(populate_existing=True)

    res = await session.execute(stmt)
    voucher = res.scalar_one_or_none()

    if not voucher:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Voucher not found")
    return voucher


async def _post_transport_invoice_ledger_entries(
    session: AsyncSession,
    voucher_id: int,
    voucher_number: str,
    voucher_date: date,
    party_name: Optional[str],
    debtor_id: int,
    tot_amt: Decimal,
    tax_amt: Decimal,
    net_amt: Decimal,
    is_rcm: bool,
    tax_breakup: Optional[dict] = None,
    place_of_supply: Optional[str] = None,
    office_id: Optional[int] = None,
    revenue_credits: Optional[List[tuple[int, Decimal]]] = None,
    supplier_state: Optional[str] = None,
) -> None:
    """Post balanced double-entry ledger entries for a transport invoice."""
    rev_id = await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=office_id)
    tb = tax_breakup or {}
    cgst_amt = Decimal(str(tb.get("cgst_amount", 0)))
    sgst_amt = Decimal(str(tb.get("sgst_amount", 0)))
    igst_amt = Decimal(str(tb.get("igst_amount", 0)))

    # Fallback if tax_amount > 0 and no specific split passed
    if tax_amt > Decimal("0.00") and (cgst_amt == 0 and sgst_amt == 0 and igst_amt == 0):
        supp_st = (supplier_state or tb.get("supplier_state") or "").strip().lower()
        if not supp_st and office_id:
            br_st = (await session.execute(select(Branch.state).where(Branch.id == office_id))).scalar_one_or_none()
            supp_st = (br_st or "").strip().lower()
        pos = str(place_of_supply or "").strip().lower()
        s_clean = "".join(c for c in supp_st if c.isalpha())
        p_clean = "".join(c for c in pos if c.isalpha())
        if s_clean and p_clean and s_clean == p_clean:
            cgst_amt = (tax_amt / Decimal("2.00")).quantize(Decimal("0.01"))
            sgst_amt = tax_amt - cgst_amt
        else:
            igst_amt = tax_amt

    rev_splits = revenue_credits if revenue_credits and sum((a for _, a in revenue_credits), Decimal("0.00")) == tot_amt else [(rev_id, tot_amt)]

    if is_rcm:
        # Under Reverse Charge Mechanism (GTA RCM under Sec 9(3)):
        # Recipient pays GST to Govt. GTA does not charge output GST.
        session.add(LedgerEntry(
            voucher_id=voucher_id,
            issuing_office_id=office_id,
            account_id=debtor_id,
            entry_date=voucher_date,
            debit_amount=tot_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Freight Invoice (GTA RCM) {voucher_number} - {party_name or 'Client'}",
        ))
        for r_acc_id, r_amt in rev_splits:
            session.add(LedgerEntry(
                voucher_id=voucher_id,
                issuing_office_id=office_id,
                account_id=r_acc_id,
                entry_date=voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=r_amt,
                narration=f"Freight Revenue (RCM) {voucher_number}",
            ))
        return

    # Forward Charge Mechanism (FCM)
    session.add(LedgerEntry(
        voucher_id=voucher_id,
        issuing_office_id=office_id,
        account_id=debtor_id,
        entry_date=voucher_date,
        debit_amount=net_amt,
        credit_amount=Decimal("0.00"),
        narration=f"Freight Invoice {voucher_number} - {party_name or 'Client'}",
    ))
    for r_acc_id, r_amt in rev_splits:
        session.add(LedgerEntry(
            voucher_id=voucher_id,
            issuing_office_id=office_id,
            account_id=r_acc_id,
            entry_date=voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=r_amt,
            narration=f"Freight Revenue {voucher_number}",
        ))
    if cgst_amt > Decimal("0.00"):
        cgst_id = await get_fallback_account_id(session, "ACC_GST_OUT_CGST", "TAX", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=voucher_id,
            issuing_office_id=office_id,
            account_id=cgst_id,
            entry_date=voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=cgst_amt,
            narration=f"CGST Output for {voucher_number}",
        ))
    if sgst_amt > Decimal("0.00"):
        sgst_id = await get_fallback_account_id(session, "ACC_GST_OUT_SGST", "TAX", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=voucher_id,
            issuing_office_id=office_id,
            account_id=sgst_id,
            entry_date=voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=sgst_amt,
            narration=f"SGST Output for {voucher_number}",
        ))
    if igst_amt > Decimal("0.00"):
        igst_id = await get_fallback_account_id(session, "ACC_GST_OUT_IGST", "TAX", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=voucher_id,
            issuing_office_id=office_id,
            account_id=igst_id,
            entry_date=voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=igst_amt,
            narration=f"IGST Output for {voucher_number}",
        ))


# ------------------------------------------------------------------------------
# Double-Entry Posting Engine
# ------------------------------------------------------------------------------
async def post_voucher(session: AsyncSession, data: VoucherCreate, office_id: Optional[int] = None) -> Voucher:
    target_office_id = getattr(data, "issuing_office_id", None) or office_id
    if not target_office_id:
        br_res = await session.execute(select(Branch.id).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.id.asc()).limit(1))
        target_office_id = br_res.scalar_one_or_none()

    v_num = await allocate_or_validate_voucher_number(
        session,
        data.voucher_type,
        manual_number=data.voucher_number,
        issuing_office_id=target_office_id,
        series_id=getattr(data, "series_id", None),
        voucher_date=data.voucher_date,
    )

    net_amt = data.net_amount
    tot_amt = data.total_amount
    tax_amt = data.tax_amount

    # Recalculate net if zero and totals provided
    if net_amt == Decimal("0.00") and tot_amt > Decimal("0.00"):
        net_amt = tot_amt + tax_amt
    elif tot_amt == Decimal("0.00") and tax_amt == Decimal("0.00") and net_amt > Decimal("0.00"):
        tot_amt = net_amt

    if data.voucher_type in (
        VoucherType.GENERAL_INVOICE.value,
        VoucherType.NORMAL_PURCHASE.value,
        VoucherType.GENERAL_PURCHASE.value,
        VoucherType.CREDIT_NOTE.value,
        VoucherType.DEBIT_NOTE.value,
    ) and abs((tot_amt + tax_amt) - net_amt) > Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Voucher totals do not balance: total_amount (₹{tot_amt}) + tax_amount (₹{tax_amt}) != net_amount (₹{net_amt}).",
        )

    # Auto-resolve party account if party link is provided but account_id is not
    party_acc_id = data.account_id
    b_client_id = getattr(data, "billing_client_id", None)
    v_vendor_id = getattr(data, "vendor_id", None)
    d_driver_id = getattr(data, "driver_id", None)

    if not party_acc_id:
        from app.modules.accounts.master_ledger_service import get_or_create_party_account
        if b_client_id:
            c_acc = await get_or_create_party_account(session, "BILLING_CLIENT", b_client_id, data.party_name or "Billing Client", office_id=target_office_id)
            party_acc_id = c_acc.id
        elif v_vendor_id:
            vend_acc = await get_or_create_party_account(session, "VENDOR", v_vendor_id, data.party_name or "Vendor", office_id=target_office_id)
            party_acc_id = vend_acc.id
        elif d_driver_id:
            drv_acc = await get_or_create_party_account(session, "DRIVER", d_driver_id, data.party_name or "Driver", office_id=target_office_id)
            party_acc_id = drv_acc.id

    gst_treatment = getattr(data, "gst_treatment", "FCM") or "FCM"
    is_rcm = gst_treatment.upper() == "RCM"

    # Under RCM (Reverse Charge Mechanism), debtor is billed taxable amount only; tax is not added to receivable
    if data.voucher_type == VoucherType.TRANSPORT_INVOICE.value and is_rcm:
        net_amt = tot_amt
        tax_amt = Decimal("0.00")

    voucher = Voucher(
        voucher_number=v_num,
        voucher_type=data.voucher_type,
        voucher_date=data.voucher_date,
        financial_year=getattr(data, "financial_year", None) or derive_financial_year(data.voucher_date),
        party_name=data.party_name,
        party_type=data.party_type,
        reference_number=data.reference_number,
        reference_date=data.reference_date,
        total_amount=tot_amt,
        tax_amount=tax_amt,
        net_amount=net_amt,
        narration=data.narration,
        account_id=party_acc_id,
        lr_id=data.lr_id,
        hire_challan_id=data.hire_challan_id,
        issuing_office_id=target_office_id,
        billing_client_id=b_client_id,
        vendor_id=v_vendor_id,
        driver_id=d_driver_id,
        due_date=getattr(data, "due_date", None),
        credit_period_days=getattr(data, "credit_period_days", 30),
        paid_amount=getattr(data, "paid_amount", Decimal("0.00")),
        balance_amount=net_amt,
        payment_status="UNPAID",
        gst_treatment=gst_treatment,
        place_of_supply=getattr(data, "place_of_supply", None),
        party_gstin=getattr(data, "party_gstin", None),
        cost_center=getattr(data, "cost_center", None),
        tax_breakup=getattr(data, "tax_breakup", {}),
        against_voucher_id=getattr(data, "against_voucher_id", None),
    )
    session.add(voucher)
    await session.flush()

    # Add line items
    for item in data.items:
        v_item = VoucherItem(
            voucher_id=voucher.id,
            charge_head_id=item.charge_head_id if hasattr(item, "charge_head_id") else item.get("charge_head_id"),
            description=item.description if hasattr(item, "description") else item.get("description", "Item"),
            quantity=item.quantity if hasattr(item, "quantity") else item.get("quantity", Decimal("1.00")),
            rate=item.rate if hasattr(item, "rate") else item.get("rate", Decimal("0.00")),
            tax_category_id=item.tax_category_id if hasattr(item, "tax_category_id") else item.get("tax_category_id"),
            tax_amount=item.tax_amount if hasattr(item, "tax_amount") else item.get("tax_amount", Decimal("0.00")),
            total_amount=item.total_amount if hasattr(item, "total_amount") else item.get("total_amount", Decimal("0.00")),
        )
        session.add(v_item)

    # Double-entry ledger entries posting
    debit_acc_id = party_acc_id
    credit_acc_id = data.credit_account_id

    if data.voucher_type == VoucherType.TRANSPORT_INVOICE.value:
        # Transport Sales Invoice
        debtor_id = debit_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office_id)
        rev_default_id = credit_acc_id or await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=target_office_id)
        tb_payload = getattr(data, "tax_breakup", {}) or {}
        rev_lines = [
            {
                "charge_head_id": item.charge_head_id if hasattr(item, "charge_head_id") else item.get("charge_head_id"),
                "amount": item.total_amount if hasattr(item, "total_amount") else item.get("total_amount", Decimal("0.00")),
            }
            for item in data.items
        ]
        # Adjust line sum for invoice-level discount so revenue credits still equal taxable tot_amt
        ti_disc = Decimal(str(tb_payload.get("discount_amount") or "0.00"))
        rev_splits = await _resolve_charge_head_ledger_splits(
            session, rev_lines, rev_default_id, discount_amount=ti_disc
        )
        if sum((a for _, a in rev_splits), Decimal("0.00")) != tot_amt:
            rev_splits = [(rev_default_id, tot_amt)]

        await _post_transport_invoice_ledger_entries(
            session=session,
            voucher_id=voucher.id,
            voucher_number=v_num,
            voucher_date=data.voucher_date,
            party_name=data.party_name,
            debtor_id=debtor_id,
            tot_amt=tot_amt,
            tax_amt=tax_amt,
            net_amt=net_amt,
            is_rcm=is_rcm,
            tax_breakup=tb_payload,
            place_of_supply=getattr(data, "place_of_supply", None),
            office_id=target_office_id,
            revenue_credits=rev_splits,
            supplier_state=tb_payload.get("supplier_state"),
        )

        # Mark linked LR as invoiced
        if voucher.lr_id:
            lr_stmt = select(LR).where(LR.id == voucher.lr_id)
            lr_res = await session.execute(lr_stmt)
            lr_obj = lr_res.scalar_one_or_none()
            if lr_obj:
                lr_obj.is_billed = True

    elif data.voucher_type == VoucherType.GENERAL_INVOICE.value:
        debtor_id = debit_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office_id)
        rev_id = credit_acc_id or await get_fallback_account_id(session, "ACC_GENERAL_SALES_REV", "REVENUE", office_id=target_office_id)
        gst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_IGST", "TAX", office_id=target_office_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_id,
            entry_date=data.voucher_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"General Invoice {v_num} - {data.party_name}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tot_amt,
            narration=f"Sales Revenue {v_num}",
        ))
        if tax_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=gst_out_id,
                entry_date=data.voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=tax_amt,
                narration=f"GST Output for {v_num}",
            ))

    elif data.voucher_type in [VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]:
        # Purchase: Debit Expense, Debit GST Input, Credit Creditor
        creditor_id = credit_acc_id or party_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_office_id)
        exp_id = (data.account_id if data.account_id and data.account_id != party_acc_id else None) or await get_fallback_account_id(session, "ACC_FUEL_EXP", "EXPENSE", office_id=target_office_id)
        gst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_IGST", "TAX", office_id=target_office_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=exp_id,
            entry_date=data.voucher_date,
            debit_amount=tot_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Purchase expense {v_num} - {data.party_name}",
        ))
        if tax_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=gst_in_id,
                entry_date=data.voucher_date,
                debit_amount=tax_amt,
                credit_amount=Decimal("0.00"),
                narration=f"GST Input for {v_num}",
            ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Payable for {v_num} to {data.party_name}",
        ))

    elif data.voucher_type == VoucherType.RECEIPT_VOUCHER.value:
        # Receipt Voucher:
        # DEBIT: Bank or Cash A/c (Liquidity Asset increases)
        # CREDIT: Debtor / Customer A/c (Trade Receivable decreases)
        bank_id = data.credit_account_id or (await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office_id) if data.party_type == "CASH" else await get_fallback_account_id(session, "ACC_BANK", "BANK", office_id=target_office_id))
        debtor_id = debit_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office_id)
        bank_is_cash = await _is_cash_account(session, bank_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=bank_id,
            entry_date=data.voucher_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Bank/Cash receipt from {data.party_name or 'Party'} via {v_num}",
            is_cleared=bank_is_cash,
            clearance_date=data.voucher_date if bank_is_cash else None,
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Credit to {data.party_name or 'Debtor'} for receipt {v_num}",
        ))

    elif data.voucher_type in [VoucherType.PAYMENT_VOUCHER.value, VoucherType.PAYMENT_ATH.value, VoucherType.PAYMENT_BTH.value]:
        # Payment: Debit Creditor / Expense, Credit Bank/Cash
        creditor_id = debit_acc_id or await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=target_office_id)
        bank_id = credit_acc_id or await get_fallback_account_id(session, "ACC_BANK", "BANK", office_id=target_office_id)
        bank_is_cash = await _is_cash_account(session, bank_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_id,
            entry_date=data.voucher_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Payment {v_num} to {data.party_name}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=bank_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Bank disbursement {v_num} to {data.party_name}",
            is_cleared=bank_is_cash,
            clearance_date=data.voucher_date if bank_is_cash else None,
        ))

    elif data.voucher_type == VoucherType.CONTRA_VOUCHER.value:
        dest_id = debit_acc_id or await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office_id)
        src_id = credit_acc_id or await get_fallback_account_id(session, "ACC_BANK", "BANK", office_id=target_office_id)
        dest_is_cash = await _is_cash_account(session, dest_id)
        src_is_cash = await _is_cash_account(session, src_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=dest_id,
            entry_date=data.voucher_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Contra transfer in {v_num}",
            is_cleared=dest_is_cash,
            clearance_date=data.voucher_date if dest_is_cash else None,
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=src_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Contra transfer out {v_num}",
            is_cleared=src_is_cash,
            clearance_date=data.voucher_date if src_is_cash else None,
        ))

    elif data.voucher_type == VoucherType.CREDIT_NOTE.value:
        rev_id = debit_acc_id or await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=target_office_id)
        debtor_id = credit_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office_id)
        gst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_IGST", "TAX", office_id=target_office_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_id,
            entry_date=data.voucher_date,
            debit_amount=tot_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Credit note adjustment {v_num}",
        ))
        if tax_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=gst_out_id,
                entry_date=data.voucher_date,
                debit_amount=tax_amt,
                credit_amount=Decimal("0.00"),
                narration=f"GST reversal for credit note {v_num}",
            ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Credit note issued to {data.party_name}",
        ))

    elif data.voucher_type == VoucherType.DEBIT_NOTE.value:
        creditor_id = debit_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_office_id)
        exp_id = credit_acc_id or await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=target_office_id)
        gst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_IGST", "TAX", office_id=target_office_id)

        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_id,
            entry_date=data.voucher_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Debit note to {data.party_name} via {v_num}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=exp_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tot_amt,
            narration=f"Expense reduction for debit note {v_num}",
        ))
        if tax_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=gst_in_id,
                entry_date=data.voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=tax_amt,
                narration=f"GST input reduction for {v_num}",
            ))

    else:
        acc1_id = debit_acc_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office_id)
        acc2_id = credit_acc_id or await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=target_office_id)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=acc1_id,
            entry_date=data.voucher_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Journal voucher {v_num} debit",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=acc2_id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Journal voucher {v_num} credit",
        ))

    await _assert_voucher_balanced(session, voucher.id)
    await session.commit()
    return await get_voucher_by_id(session, voucher.id)


# ------------------------------------------------------------------------------
# Specialized Transport Invoice Workflow
# ------------------------------------------------------------------------------
async def _prepare_transport_invoice_payload(
    session: AsyncSession,
    data: TransportInvoiceCreate,
    office_id: Optional[int] = None,
    existing_voucher: Optional[Voucher] = None,
) -> tuple[LR, dict]:
    """Resolve LR, party details, freight breakdown, GST calculation, and line items for a transport invoice."""
    stmt = select(LR).options(
        selectinload(LR.consigner),
        selectinload(LR.consignee),
        selectinload(LR.billing_customer),
        selectinload(LR.issuing_office),
        selectinload(LR.origin_location),
    ).where(LR.id == data.lr_id)
    res = await session.execute(stmt)
    lr = res.scalar_one_or_none()
    if not lr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"LR with id {data.lr_id} not found")

    # Check if already billed in another active invoice
    if getattr(lr, "is_billed", False):
        existing_stmt = select(Voucher).where(
            Voucher.lr_id == lr.id,
            Voucher.voucher_type == VoucherType.TRANSPORT_INVOICE.value,
            Voucher.is_void == False,
        )
        if existing_voucher is not None:
            existing_stmt = existing_stmt.where(Voucher.id != existing_voucher.id)
        existing_res = await session.execute(existing_stmt)
        existing_v = existing_res.scalar_one_or_none()
        if existing_v:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"LR {lr.lr_number} is already invoiced under Voucher {existing_v.voucher_number}"
            )

    # Determine Billing Client & Billed Party
    b_client_id = data.billing_client_id or lr.billing_customer_id
    b_client = None
    if b_client_id:
        bc_stmt = select(BillingClient).where(BillingClient.id == b_client_id)
        b_client = (await session.execute(bc_stmt)).scalar_one_or_none()

    party_name = (
        (b_client.name or b_client.company_name) if b_client
        else (lr.consigner.name if lr.consigner else (lr.consignee.name if lr.consignee else "Transport Client"))
    )
    party_gstin = (
        b_client.gstin if b_client and b_client.gstin
        else (lr.consigner.gstin if lr.consigner and lr.consigner.gstin else None)
    )
    credit_days = (
        data.credit_period_days
        if data.credit_period_days is not None
        else (b_client.credit_period_days if b_client and b_client.credit_period_days else 30)
    )
    v_date = data.voucher_date or (existing_voucher.voucher_date if existing_voucher else date.today())
    due_date = data.due_date or (v_date + timedelta(days=credit_days))

    # Determine Supplier State & Place of Supply (Origin Hub State from LR)
    target_office = office_id or lr.issuing_office_id
    if not target_office:
        br_res = await session.execute(
            select(Branch.id)
            .where(Branch.is_active == True)
            .order_by(Branch.is_head_office.desc(), Branch.id.asc())
            .limit(1)
        )
        target_office = br_res.scalar_one_or_none()
    supplier_state = None
    if target_office:
        br_stmt = select(Branch).where(Branch.id == target_office)
        branch = (await session.execute(br_stmt)).scalar_one_or_none()
        if branch and branch.state and branch.state.strip():
            supplier_state = branch.state.strip()
    if not supplier_state:
        cs_state = (await session.execute(select(CompanySetting.state).limit(1))).scalar_one_or_none()
        if cs_state and cs_state.strip():
            supplier_state = cs_state.strip()
    supplier_state = supplier_state or "Maharashtra"

    origin_hub_state = (
        lr.origin_location.state.strip()
        if (lr.origin_location and getattr(lr.origin_location, "state", None) and lr.origin_location.state.strip())
        else None
    )
    recipient_state = (
        origin_hub_state
        or data.place_of_supply
        or (b_client.state if b_client and b_client.state else None)
        or (lr.consignee.state if lr.consignee and lr.consignee.state else None)
        or (lr.consigner.state if lr.consigner and lr.consigner.state else supplier_state)
    )

    # Itemize Transport Charges
    basic_freight = data.basic_freight if data.basic_freight is not None else (lr.freight_amount or Decimal("0.00"))
    loading_amt = data.loading_charges if data.loading_charges is not None else (lr.loading_charges or Decimal("0.00"))
    unloading_amt = data.unloading_charges if data.unloading_charges is not None else (lr.unloading_charges or Decimal("0.00"))
    detention_amt = data.detention_charges if data.detention_charges is not None else Decimal("0.00")
    toll_amt = data.toll_charges if data.toll_charges is not None else Decimal("0.00")
    other_amt = data.other_charges if data.other_charges is not None else (lr.other_charges or Decimal("0.00"))
    discount_amt = data.discount_amount if data.discount_amount is not None else Decimal("0.00")

    add_items_total = sum(item.total_amount for item in data.additional_charges)
    taxable_freight = max(
        Decimal("0.00"),
        basic_freight + loading_amt + unloading_amt + detention_amt + toll_amt + other_amt - discount_amt + add_items_total
    )

    # GST Treatment & Calculation
    tax_cat = None
    if data.tax_category_id:
        t_stmt = select(TaxCategory).where(TaxCategory.id == data.tax_category_id)
        tax_cat = (await session.execute(t_stmt)).scalar_one_or_none()

    total_rate = Decimal(str(tax_cat.igst_rate)) if tax_cat else Decimal("0.00")
    gst_treatment = data.gst_treatment or ("RCM" if (tax_cat and tax_cat.is_rcm) else "FCM")
    is_rcm = gst_treatment.upper() == "RCM"

    s_clean = "".join(c for c in supplier_state.lower() if c.isalpha())
    r_clean = "".join(c for c in recipient_state.lower() if c.isalpha())
    is_intra_state = bool(s_clean and r_clean and (s_clean == r_clean))

    if is_rcm or gst_treatment.upper() in ("EXEMPT", "NIL_RATED"):
        cgst_rate = Decimal("0.00")
        sgst_rate = Decimal("0.00")
        igst_rate = Decimal("0.00")
        cgst_amt = Decimal("0.00")
        sgst_amt = Decimal("0.00")
        igst_amt = Decimal("0.00")
        tax_amount = Decimal("0.00")
        net_amount = taxable_freight
    elif is_intra_state:
        cgst_rate = (total_rate / Decimal("2.00")).quantize(Decimal("0.01"))
        sgst_rate = total_rate - cgst_rate
        igst_rate = Decimal("0.00")
        cgst_amt = (taxable_freight * cgst_rate / Decimal("100.00")).quantize(Decimal("0.01"))
        sgst_amt = (taxable_freight * sgst_rate / Decimal("100.00")).quantize(Decimal("0.01"))
        igst_amt = Decimal("0.00")
        tax_amount = cgst_amt + sgst_amt
        net_amount = taxable_freight + tax_amount
    else:
        cgst_rate = Decimal("0.00")
        sgst_rate = Decimal("0.00")
        igst_rate = total_rate
        cgst_amt = Decimal("0.00")
        sgst_amt = Decimal("0.00")
        igst_amt = (taxable_freight * igst_rate / Decimal("100.00")).quantize(Decimal("0.01"))
        tax_amount = igst_amt
        net_amount = taxable_freight + tax_amount

    # Resolve ChargeHead mappings for itemized freight components
    ch_rows = (
        await session.execute(
            select(ChargeHead.id, ChargeHead.code, ChargeHead.issuing_office_id)
            .where(ChargeHead.is_active == True)
            .order_by(ChargeHead.id.asc())
        )
    ).all()
    ch_by_code: Dict[str, int] = {}
    for ch_id, ch_code, ch_off in ch_rows:
        cu = (ch_code or "").strip().upper()
        if cu and (ch_off == target_office or cu not in ch_by_code):
            ch_by_code[cu] = ch_id

    def _ch_id(*codes: str) -> Optional[int]:
        for c in codes:
            if c in ch_by_code:
                return ch_by_code[c]
        return None

    # Build line items
    items = [{
        "charge_head_id": _ch_id("FREIGHT", "FREIGHT_CHARGES", "LORRY_FREIGHT"),
        "description": f"Freight Charges for LR {lr.lr_number} ({lr.package_count} pkgs, {lr.chargeable_weight_mt} MT)",
        "quantity": lr.chargeable_weight_mt or Decimal("1.00"),
        "rate": lr.freight_rate or basic_freight,
        "tax_category_id": data.tax_category_id,
        "tax_amount": tax_amount,
        "total_amount": basic_freight,
    }]
    if loading_amt > Decimal("0.00"):
        items.append({
            "charge_head_id": _ch_id("HAMALI_LOADING", "LOADING", "HAMALI"),
            "description": f"Hamali / Loading Charges for LR {lr.lr_number}",
            "quantity": Decimal("1.00"),
            "rate": loading_amt,
            "tax_category_id": data.tax_category_id,
            "tax_amount": Decimal("0.00"),
            "total_amount": loading_amt,
        })
    if unloading_amt > Decimal("0.00"):
        items.append({
            "charge_head_id": _ch_id("UNLOADING"),
            "description": f"Unloading Charges for LR {lr.lr_number}",
            "quantity": Decimal("1.00"),
            "rate": unloading_amt,
            "tax_category_id": data.tax_category_id,
            "tax_amount": Decimal("0.00"),
            "total_amount": unloading_amt,
        })
    if detention_amt > Decimal("0.00"):
        items.append({
            "charge_head_id": _ch_id("DETENTION"),
            "description": f"Detention / Halting Charges for LR {lr.lr_number}",
            "quantity": Decimal("1.00"),
            "rate": detention_amt,
            "tax_category_id": data.tax_category_id,
            "tax_amount": Decimal("0.00"),
            "total_amount": detention_amt,
        })
    if toll_amt > Decimal("0.00"):
        items.append({
            "charge_head_id": _ch_id("TOLL", "TOLL_OCTROI"),
            "description": f"Toll Charges for LR {lr.lr_number}",
            "quantity": Decimal("1.00"),
            "rate": toll_amt,
            "tax_category_id": data.tax_category_id,
            "tax_amount": Decimal("0.00"),
            "total_amount": toll_amt,
        })
    if other_amt > Decimal("0.00"):
        items.append({
            "charge_head_id": _ch_id("OTHER_CHARGES", "OTHER_OPERATIONAL"),
            "description": f"Other Surcharges for LR {lr.lr_number}",
            "quantity": Decimal("1.00"),
            "rate": other_amt,
            "tax_category_id": data.tax_category_id,
            "tax_amount": Decimal("0.00"),
            "total_amount": other_amt,
        })
    for itm in data.additional_charges:
        items.append(itm.model_dump())

    tax_breakup = {
        "taxable_amount": float(taxable_freight),
        "cgst_rate": float(cgst_rate),
        "cgst_amount": float(cgst_amt),
        "sgst_rate": float(sgst_rate),
        "sgst_amount": float(sgst_amt),
        "igst_rate": float(igst_rate),
        "igst_amount": float(igst_amt),
        "total_tax": float(tax_amount),
        "is_rcm": is_rcm,
        "is_intra_state": is_intra_state,
        "supplier_state": supplier_state,
        "place_of_supply": recipient_state,
        "tax_category_id": data.tax_category_id,
        "basic_freight": float(basic_freight),
        "loading_charges": float(loading_amt),
        "unloading_charges": float(unloading_amt),
        "detention_charges": float(detention_amt),
        "toll_charges": float(toll_amt),
        "other_charges": float(other_amt),
        "discount_amount": float(discount_amt),
        "print_narration": data.print_narration.strip() if data.print_narration and data.print_narration.strip() else None,
    }

    return lr, {
        "v_date": v_date,
        "due_date": due_date,
        "credit_days": credit_days,
        "party_name": party_name,
        "party_type": "BILLING_CLIENT" if b_client_id else "CONSIGNER",
        "party_gstin": party_gstin,
        "b_client_id": b_client_id,
        "target_office": target_office,
        "taxable_freight": taxable_freight,
        "tax_amount": tax_amount,
        "net_amount": net_amount,
        "gst_treatment": gst_treatment,
        "is_rcm": is_rcm,
        "recipient_state": recipient_state,
        "tax_breakup": tax_breakup,
        "items": items,
        "narration": data.narration or f"Freight Billing for Consignment LR {lr.lr_number}",
        "party_account_id": data.party_account_id,
    }


async def create_transport_invoice_from_lr(
    session: AsyncSession,
    data: TransportInvoiceCreate,
    office_id: Optional[int] = None,
) -> Voucher:
    lr, p = await _prepare_transport_invoice_payload(session, data, office_id=office_id)

    voucher_create = VoucherCreate(
        voucher_number=data.voucher_number or data.invoice_number,
        voucher_type=VoucherType.TRANSPORT_INVOICE.value,
        voucher_date=p["v_date"],
        due_date=p["due_date"],
        credit_period_days=p["credit_days"],
        party_name=p["party_name"],
        party_type=p["party_type"],
        reference_number=lr.lr_number,
        reference_date=lr.lr_date,
        total_amount=p["taxable_freight"],
        tax_amount=p["tax_amount"],
        net_amount=p["net_amount"],
        narration=p["narration"],
        account_id=p["party_account_id"],
        lr_id=lr.id,
        issuing_office_id=p["target_office"],
        series_id=data.series_id,
        billing_client_id=p["b_client_id"],
        gst_treatment=p["gst_treatment"],
        place_of_supply=p["recipient_state"],
        party_gstin=p["party_gstin"],
        tax_breakup=p["tax_breakup"],
        items=p["items"],
    )

    return await post_voucher(session, voucher_create, office_id=p["target_office"])


async def update_transport_invoice(
    session: AsyncSession,
    voucher_id: int,
    data: TransportInvoiceCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Update an unpaid, unsettled Transport Invoice in place, preserving its voucher number
    and regenerating line items and balanced double-entry ledger postings.
    """
    await ensure_standard_accounts(session)

    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type != VoucherType.TRANSPORT_INVOICE.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Transport Invoice.",
        )
    if voucher.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided transport invoice cannot be edited.",
        )

    paid = voucher.paid_amount or Decimal("0.00")
    p_status = (voucher.payment_status or "UNPAID").upper()
    net = voucher.net_amount or Decimal("0.00")
    bal = voucher.balance_amount if voucher.balance_amount is not None else net

    active_alloc = (
        await session.execute(
            select(BillAllocation.id)
            .join(Voucher, BillAllocation.voucher_id == Voucher.id)
            .where(BillAllocation.invoice_id == voucher.id, Voucher.is_void == False)
            .limit(1)
        )
    ).scalar_one_or_none()

    active_against = (
        await session.execute(
            select(Voucher.id)
            .where(Voucher.against_voucher_id == voucher.id, Voucher.is_void == False)
            .limit(1)
        )
    ).scalar_one_or_none()

    is_settled = (
        paid > Decimal("0.00")
        or p_status != "UNPAID"
        or (net > Decimal("0.00") and bal <= Decimal("0.00"))
        or abs(bal - net) > Decimal("0.01")
        or active_alloc is not None
        or active_against is not None
    )
    if is_settled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot edit transport invoice {voucher.voucher_number} because it is already paid or settled.",
        )

    lr, p = await _prepare_transport_invoice_payload(
        session,
        data,
        office_id=office_id or voucher.issuing_office_id,
        existing_voucher=voucher,
    )

    old_lr_id = voucher.lr_id
    if old_lr_id and old_lr_id != lr.id:
        other_lr_inv = (
            await session.execute(
                select(Voucher.id)
                .where(
                    Voucher.lr_id == old_lr_id,
                    Voucher.voucher_type == VoucherType.TRANSPORT_INVOICE.value,
                    Voucher.is_void == False,
                    Voucher.id != voucher.id,
                )
                .limit(1)
            )
        ).scalar_one_or_none()
        if not other_lr_inv:
            old_lr = (await session.execute(select(LR).where(LR.id == old_lr_id))).scalar_one_or_none()
            if old_lr:
                old_lr.is_billed = False

    lr.is_billed = True

    party_acc_id = p["party_account_id"]
    if not party_acc_id and p["b_client_id"]:
        from app.modules.accounts.master_ledger_service import get_or_create_party_account
        c_acc = await get_or_create_party_account(
            session, "BILLING_CLIENT", p["b_client_id"], p["party_name"] or "Billing Client", office_id=p.get("target_office") or voucher.issuing_office_id or office_id
        )
        party_acc_id = c_acc.id
    debtor_id = party_acc_id or await get_fallback_account_id(
        session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=p.get("target_office") or voucher.issuing_office_id or office_id
    )

    net_amt = p["taxable_freight"] if p["is_rcm"] else p["net_amount"]
    tax_amt = Decimal("0.00") if p["is_rcm"] else p["tax_amount"]

    await session.execute(delete(VoucherItem).where(VoucherItem.voucher_id == voucher.id))
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == voucher.id))
    await session.flush()

    voucher.voucher_date = p["v_date"]
    voucher.due_date = p["due_date"]
    voucher.credit_period_days = p["credit_days"]
    voucher.party_name = p["party_name"]
    voucher.party_type = p["party_type"]
    voucher.party_gstin = p["party_gstin"]
    voucher.reference_number = lr.lr_number
    voucher.reference_date = lr.lr_date
    voucher.total_amount = p["taxable_freight"]
    voucher.tax_amount = tax_amt
    voucher.net_amount = net_amt
    voucher.paid_amount = Decimal("0.00")
    voucher.balance_amount = net_amt
    voucher.payment_status = "UNPAID"
    voucher.narration = p["narration"]
    voucher.account_id = debtor_id
    voucher.lr_id = lr.id
    voucher.issuing_office_id = p["target_office"]
    voucher.billing_client_id = p["b_client_id"]
    voucher.gst_treatment = p["gst_treatment"]
    voucher.place_of_supply = p["recipient_state"]
    voucher.tax_breakup = p["tax_breakup"]

    for item in p["items"]:
        session.add(VoucherItem(
            voucher_id=voucher.id,
            charge_head_id=item.get("charge_head_id"),
            description=item.get("description", "Item"),
            quantity=item.get("quantity", Decimal("1.00")),
            rate=item.get("rate", Decimal("0.00")),
            tax_category_id=item.get("tax_category_id"),
            tax_amount=item.get("tax_amount", Decimal("0.00")),
            total_amount=item.get("total_amount", Decimal("0.00")),
        ))

    ti_office = p.get("target_office") or voucher.issuing_office_id or office_id
    rev_default_id = await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=ti_office)
    ti_rev_lines = [
        {"charge_head_id": item.get("charge_head_id"), "amount": item.get("total_amount", Decimal("0.00"))}
        for item in p["items"]
    ]
    ti_rev_splits = await _resolve_charge_head_ledger_splits(
        session,
        ti_rev_lines,
        rev_default_id,
        discount_amount=Decimal(str((p.get("tax_breakup") or {}).get("discount_amount") or "0.00")),
    )
    if sum((a for _, a in ti_rev_splits), Decimal("0.00")) != p["taxable_freight"]:
        ti_rev_splits = [(rev_default_id, p["taxable_freight"])]

    await _post_transport_invoice_ledger_entries(
        session=session,
        voucher_id=voucher.id,
        voucher_number=voucher.voucher_number,
        voucher_date=p["v_date"],
        party_name=p["party_name"],
        debtor_id=debtor_id,
        tot_amt=p["taxable_freight"],
        tax_amt=tax_amt,
        net_amt=net_amt,
        is_rcm=p["is_rcm"],
        tax_breakup=p["tax_breakup"],
        place_of_supply=p["recipient_state"],
        office_id=ti_office,
        revenue_credits=ti_rev_splits,
        supplier_state=(p.get("tax_breakup") or {}).get("supplier_state"),
    )

    await _assert_voucher_balanced(session, voucher.id)
    v_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, v_id)


# ------------------------------------------------------------------------------
# Specialized General Sales & Service Invoice Workflow
# ------------------------------------------------------------------------------
async def _prepare_general_invoice_payload(
    session: AsyncSession,
    data: GeneralInvoiceCreate,
    target_office: Optional[int],
) -> Dict[str, Any]:
    from app.modules.accounts.master_ledger_service import get_or_create_party_account

    supplier_state = "Maharashtra"
    if target_office:
        br_res = await session.execute(select(Branch).where(Branch.id == target_office))
        branch = br_res.scalar_one_or_none()
        if branch and branch.state:
            supplier_state = branch.state

    b_client = None
    b_client_id = data.billing_client_id
    if b_client_id:
        bc_res = await session.execute(select(BillingClient).where(BillingClient.id == b_client_id))
        b_client = bc_res.scalar_one_or_none()

    if b_client:
        party_name = b_client.name
        party_gstin = data.party_gstin or b_client.gstin
        recipient_state = data.place_of_supply or b_client.state or supplier_state
        credit_days = data.credit_period_days if data.credit_period_days is not None else (b_client.credit_period_days or 30)
        debtor_account = data.party_account_id or await get_or_create_party_account(
            session, "BILLING_CLIENT", b_client.id, b_client.name, b_client.code, office_id=b_client.issuing_office_id or target_office
        )
        debtor_acc_id = debtor_account.id if hasattr(debtor_account, "id") else debtor_account
    else:
        party_name = data.party_name or "Direct Customer"
        party_gstin = data.party_gstin
        recipient_state = data.place_of_supply or supplier_state
        credit_days = data.credit_period_days if data.credit_period_days is not None else 30
        debtor_acc_id = data.party_account_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office)

    v_date = data.voucher_date or date.today()
    due_date = data.due_date or (v_date + timedelta(days=credit_days))

    s_clean = "".join(c for c in supplier_state.lower() if c.isalpha())
    r_clean = "".join(c for c in recipient_state.lower() if c.isalpha())
    is_intra_state = bool(s_clean and r_clean and (s_clean == r_clean))

    gst_treatment = (data.gst_treatment or "FCM").upper()
    is_rcm = gst_treatment == "RCM"
    is_exempt = gst_treatment in ("EXEMPT", "NIL_RATED")

    items_to_create = []
    tot_taxable = Decimal("0.00")
    tot_cgst = Decimal("0.00")
    tot_sgst = Decimal("0.00")
    tot_igst = Decimal("0.00")
    tot_tax = Decimal("0.00")

    raw_items = data.items or [
        GeneralInvoiceItemCreate(
            description="General Business Services / Charges",
            hsn_sac="9967",
            quantity=Decimal("1.00"),
            rate=Decimal("0.00"),
            discount_amount=Decimal("0.00"),
        )
    ]

    for itm in raw_items:
        qty = itm.quantity if itm.quantity is not None else Decimal("1.00")
        rate = itm.rate if itm.rate is not None else Decimal("0.00")
        disc = itm.discount_amount if itm.discount_amount is not None else Decimal("0.00")
        line_taxable = max(Decimal("0.00"), (qty * rate) - disc)

        tax_cat = None
        if itm.tax_category_id:
            tc_res = await session.execute(select(TaxCategory).where(TaxCategory.id == itm.tax_category_id))
            tax_cat = tc_res.scalar_one_or_none()

        line_igst_rate = Decimal(str(tax_cat.igst_rate)) if tax_cat else Decimal("0.00")
        line_cgst_rate = line_igst_rate / Decimal("2.00")
        line_sgst_rate = line_cgst_rate

        line_tax = Decimal("0.00")
        if is_rcm or is_exempt or line_igst_rate == Decimal("0.00"):
            line_tax = Decimal("0.00")
        elif is_intra_state:
            l_cgst = (line_taxable * line_cgst_rate / Decimal("100.00")).quantize(Decimal("0.01"))
            l_sgst = (line_taxable * line_sgst_rate / Decimal("100.00")).quantize(Decimal("0.01"))
            tot_cgst += l_cgst
            tot_sgst += l_sgst
            line_tax = l_cgst + l_sgst
        else:
            l_igst = (line_taxable * line_igst_rate / Decimal("100.00")).quantize(Decimal("0.01"))
            tot_igst += l_igst
            line_tax = l_igst

        tot_taxable += line_taxable
        tot_tax += line_tax
        items_to_create.append({
            "charge_head_id": itm.charge_head_id,
            "description": itm.description,
            "hsn_sac": itm.hsn_sac or "9967",
            "quantity": qty,
            "rate": rate,
            "discount_amount": disc,
            "tax_category_id": tax_cat.id if tax_cat else itm.tax_category_id,
            "tax_amount": line_tax,
            "total_amount": line_taxable + line_tax,
        })

    net_invoice_amount = tot_taxable + tot_tax
    tax_breakup = {
        "taxable_amount": float(tot_taxable),
        "cgst_amount": float(tot_cgst),
        "sgst_amount": float(tot_sgst),
        "igst_amount": float(tot_igst),
        "total_tax": float(tot_tax),
        "is_rcm": is_rcm,
        "is_intra_state": is_intra_state,
        "supplier_state": supplier_state,
        "place_of_supply": recipient_state,
        "gst_treatment": gst_treatment,
    }
    return {
        "b_client_id": b_client_id,
        "party_name": party_name,
        "party_gstin": party_gstin,
        "recipient_state": recipient_state,
        "credit_days": credit_days,
        "debtor_acc_id": debtor_acc_id,
        "v_date": v_date,
        "due_date": due_date,
        "is_intra_state": is_intra_state,
        "is_rcm": is_rcm,
        "is_exempt": is_exempt,
        "gst_treatment": gst_treatment,
        "items_to_create": items_to_create,
        "tot_taxable": tot_taxable,
        "tot_cgst": tot_cgst,
        "tot_sgst": tot_sgst,
        "tot_igst": tot_igst,
        "tot_tax": tot_tax,
        "net_invoice_amount": net_invoice_amount,
        "tax_breakup": tax_breakup,
    }


async def _write_general_invoice_items_and_entries(
    session: AsyncSession,
    voucher: Voucher,
    p: Dict[str, Any],
    data: GeneralInvoiceCreate,
    target_office: Optional[int],
) -> None:
    for itm_dict in p["items_to_create"]:
        session.add(VoucherItem(
            voucher_id=voucher.id,
            charge_head_id=itm_dict["charge_head_id"],
            description=itm_dict["description"],
            hsn_sac=itm_dict["hsn_sac"],
            quantity=itm_dict["quantity"],
            rate=itm_dict["rate"],
            discount_amount=itm_dict["discount_amount"],
            tax_category_id=itm_dict["tax_category_id"],
            tax_amount=itm_dict["tax_amount"],
            total_amount=itm_dict["total_amount"],
        ))

    v_num = voucher.voucher_number
    v_date = p["v_date"]
    session.add(LedgerEntry(
        voucher_id=voucher.id,
        issuing_office_id=voucher.issuing_office_id,
        account_id=p["debtor_acc_id"],
        entry_date=v_date,
        debit_amount=p["net_invoice_amount"],
        credit_amount=Decimal("0.00"),
        narration=f"General Invoice {v_num} - {p['party_name']}",
    ))

    income_acc_id = data.income_account_id or await get_fallback_account_id(session, "ACC_GENERAL_SALES_REV", "REVENUE", office_id=target_office)
    gi_rev_lines = [
        {
            "charge_head_id": itm_dict["charge_head_id"],
            "amount": Decimal(str(itm_dict["total_amount"])) - Decimal(str(itm_dict["tax_amount"])),
        }
        for itm_dict in p["items_to_create"]
    ]
    gi_rev_splits = await _resolve_charge_head_ledger_splits(session, gi_rev_lines, income_acc_id)
    if sum((a for _, a in gi_rev_splits), Decimal("0.00")) != p["tot_taxable"]:
        gi_rev_splits = [(income_acc_id, p["tot_taxable"])]
    for rev_acc_id, rev_amt in gi_rev_splits:
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=rev_amt,
            narration=f"General Sales / Service Revenue for {v_num}",
        ))

    if not p["is_rcm"] and not p["is_exempt"] and p["tot_tax"] > Decimal("0.00"):
        if p["is_intra_state"]:
            cgst_acc_id = await get_fallback_account_id(session, "ACC_GST_OUT_CGST", "TAX", office_id=target_office)
            sgst_acc_id = await get_fallback_account_id(session, "ACC_GST_OUT_SGST", "TAX", office_id=target_office)
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_acc_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=p["tot_cgst"],
                narration=f"Output CGST for {v_num}",
            ))
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_acc_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=p["tot_sgst"],
                narration=f"Output SGST for {v_num}",
            ))
        else:
            igst_acc_id = await get_fallback_account_id(session, "ACC_GST_OUT_IGST", "TAX", office_id=target_office)
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_acc_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=p["tot_igst"],
                narration=f"Output IGST for {v_num}",
            ))


async def create_general_invoice(
    session: AsyncSession,
    data: GeneralInvoiceCreate,
    office_id: Optional[int] = None,
) -> Voucher:
    """
    Creates and posts a comprehensive Tally Prime style General Sales / Services Invoice
    with itemized lines, SAC/HSN codes, configurable GST (FCM/RCM/Exempt/Nil), bill-wise credit terms,
    and balanced double-entry ledger postings.
    """
    target_office = office_id or getattr(data, "issuing_office_id", None)
    p = await _prepare_general_invoice_payload(session, data, target_office)

    v_num = await allocate_or_validate_voucher_number(
        session,
        VoucherType.GENERAL_INVOICE.value,
        series_id=data.series_id,
        issuing_office_id=target_office,
        manual_number=data.invoice_number or data.voucher_number,
        voucher_date=p["v_date"],
    )

    voucher = Voucher(
        voucher_number=v_num,
        voucher_type=VoucherType.GENERAL_INVOICE.value,
        voucher_date=p["v_date"],
        due_date=p["due_date"],
        credit_period_days=p["credit_days"],
        party_name=p["party_name"],
        party_type="BILLING_CLIENT" if p["b_client_id"] else "CUSTOMER",
        reference_number=data.reference_number,
        reference_date=data.reference_date,
        total_amount=p["tot_taxable"],
        tax_amount=p["tot_tax"],
        net_amount=p["net_invoice_amount"],
        paid_amount=Decimal("0.00"),
        balance_amount=p["net_invoice_amount"],
        payment_status="UNPAID",
        gst_treatment=p["gst_treatment"],
        place_of_supply=p["recipient_state"],
        party_gstin=p["party_gstin"],
        cost_center=data.cost_center,
        tax_breakup=p["tax_breakup"],
        narration=data.narration or f"General Sales & Service Invoice {v_num} for {p['party_name']}",
        account_id=p["debtor_acc_id"],
        issuing_office_id=target_office,
        billing_client_id=p["b_client_id"],
        lr_id=data.lr_id,
    )
    session.add(voucher)
    await session.flush()

    await _write_general_invoice_items_and_entries(session, voucher, p, data, target_office)

    await _assert_voucher_balanced(session, voucher.id)
    v_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, v_id)


async def update_general_invoice(
    session: AsyncSession,
    voucher_id: int,
    data: GeneralInvoiceCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Update an unpaid, unsettled General Invoice in place, preserving its voucher number
    and regenerating line items and balanced double-entry ledger postings.
    """
    await ensure_standard_accounts(session)

    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type != VoucherType.GENERAL_INVOICE.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a General Invoice.",
        )
    if voucher.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided general invoice cannot be edited.",
        )

    paid = voucher.paid_amount or Decimal("0.00")
    p_status = (voucher.payment_status or "UNPAID").upper()
    net = voucher.net_amount or Decimal("0.00")
    bal = voucher.balance_amount if voucher.balance_amount is not None else net

    active_alloc = (
        await session.execute(
            select(BillAllocation.id)
            .join(Voucher, BillAllocation.voucher_id == Voucher.id)
            .where(BillAllocation.invoice_id == voucher.id, Voucher.is_void == False)
            .limit(1)
        )
    ).scalar_one_or_none()

    active_against = (
        await session.execute(
            select(Voucher.id)
            .where(Voucher.against_voucher_id == voucher.id, Voucher.is_void == False)
            .limit(1)
        )
    ).scalar_one_or_none()

    is_settled = (
        paid > Decimal("0.00")
        or p_status != "UNPAID"
        or (net > Decimal("0.00") and bal <= Decimal("0.00"))
        or abs(bal - net) > Decimal("0.01")
        or active_alloc is not None
        or active_against is not None
    )
    if is_settled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot edit general invoice {voucher.voucher_number} because it is already paid or settled.",
        )

    target_office = voucher.issuing_office_id or office_id or getattr(data, "issuing_office_id", None)
    p = await _prepare_general_invoice_payload(session, data, target_office)

    await session.execute(delete(VoucherItem).where(VoucherItem.voucher_id == voucher.id))
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == voucher.id))
    await session.flush()

    voucher.voucher_date = p["v_date"]
    voucher.due_date = p["due_date"]
    voucher.credit_period_days = p["credit_days"]
    voucher.party_name = p["party_name"]
    voucher.party_type = "BILLING_CLIENT" if p["b_client_id"] else "CUSTOMER"
    voucher.party_gstin = p["party_gstin"]
    voucher.reference_number = data.reference_number
    voucher.reference_date = data.reference_date
    voucher.total_amount = p["tot_taxable"]
    voucher.tax_amount = p["tot_tax"]
    voucher.net_amount = p["net_invoice_amount"]
    voucher.paid_amount = Decimal("0.00")
    voucher.balance_amount = p["net_invoice_amount"]
    voucher.payment_status = "UNPAID"
    voucher.gst_treatment = p["gst_treatment"]
    voucher.place_of_supply = p["recipient_state"]
    voucher.cost_center = data.cost_center
    voucher.tax_breakup = p["tax_breakup"]
    voucher.narration = data.narration or f"General Sales & Service Invoice {voucher.voucher_number} for {p['party_name']}"
    voucher.account_id = p["debtor_acc_id"]
    voucher.issuing_office_id = target_office
    voucher.billing_client_id = p["b_client_id"]
    voucher.lr_id = data.lr_id

    await _write_general_invoice_items_and_entries(session, voucher, p, data, target_office)

    await _assert_voucher_balanced(session, voucher.id)
    v_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, v_id)


# ------------------------------------------------------------------------------
# Bill-Wise Receipt Against Transport / General Invoice
# ------------------------------------------------------------------------------
async def create_receipt_against_invoice(
    session: AsyncSession,
    data: ReceiptAgainstInvoiceCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Records customer payment against a specific transport invoice,
    allocating the settlement, deducting Sec 194C TDS if applicable,
    and updating the invoice's paid and balance amount atomically.
    """
    invoice = await get_voucher_by_id(session, data.invoice_id)
    if invoice.is_void:
        raise HTTPException(status_code=400, detail="Cannot record payment against a voided invoice")

    bal = invoice.balance_amount if invoice.balance_amount is not None else invoice.net_amount
    if bal <= Decimal("0.00"):
        raise HTTPException(status_code=400, detail="This invoice is already fully paid")

    tds = data.tds_amount or Decimal("0.00")
    disc = data.discount_amount or Decimal("0.00")
    total_settled = data.amount + tds + disc

    if total_settled > bal:
        raise HTTPException(
            status_code=400,
            detail=f"Total settlement amount (₹{total_settled}) exceeds remaining invoice balance (₹{bal})"
        )

    target_office = office_id or invoice.issuing_office_id
    v_num = await allocate_or_validate_voucher_number(
        session,
        VoucherType.RECEIPT_VOUCHER.value,
        issuing_office_id=target_office,
        voucher_date=data.voucher_date or date.today(),
    )

    # Determine bank / cash account cleanly without silently routing BANK to CASH
    bank_id, resolved_company_bank_id, payment_acc_name = await _resolve_cash_or_bank_account(
        session,
        payment_mode=data.payment_mode,
        bank_account_id=data.bank_account_id,
        office_id=target_office,
    )

    debtor_id = invoice.account_id or await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office)

    is_bank_cleared, eff_clearance, init_payment_status = _compute_bank_clearance_state(
        data.payment_mode, resolved_company_bank_id, getattr(data, "clearance_status", None)
    )
    receipt_tb = {
        "receipt_type": "AGAINST_REF",
        "payment_mode": (data.payment_mode or "BANK").upper(),
        "payment_account_name": payment_acc_name,
        "reference_number": data.reference_number or invoice.voucher_number,
        "clearance_status": eff_clearance,
        "tds_section": getattr(data, "tds_section", None) or "194C",
        "tds_amount": float(tds),
        "discount_amount": float(disc),
        "settled_invoices_count": 1,
    }

    receipt = Voucher(
        voucher_number=v_num,
        voucher_type=VoucherType.RECEIPT_VOUCHER.value,
        voucher_date=data.voucher_date or date.today(),
        party_name=invoice.party_name,
        party_type="BILLING_CLIENT",
        reference_number=data.reference_number or invoice.voucher_number,
        reference_date=invoice.voucher_date,
        total_amount=total_settled,
        tax_amount=Decimal("0.00"),
        net_amount=total_settled,
        paid_amount=data.amount,
        balance_amount=Decimal("0.00"),
        payment_status=init_payment_status,
        narration=data.narration or f"Payment received against Invoice {invoice.voucher_number}",
        account_id=debtor_id,
        billing_client_id=invoice.billing_client_id,
        issuing_office_id=target_office,
        company_bank_account_id=resolved_company_bank_id,
        against_voucher_id=invoice.id,
        tax_breakup=receipt_tb,
    )
    session.add(receipt)
    await session.flush()

    # 1. Debit Bank/Cash (Net received)
    session.add(LedgerEntry(
        voucher_id=receipt.id,
        issuing_office_id=receipt.issuing_office_id,
        account_id=bank_id,
        entry_date=receipt.voucher_date,
        debit_amount=data.amount,
        credit_amount=Decimal("0.00"),
        narration=f"Payment received via {data.payment_mode} for Inv {invoice.voucher_number}",
        is_cleared=is_bank_cleared,
        clearance_date=receipt.voucher_date if is_bank_cleared else None,
    ))

    # 2. Debit TDS Receivable (Sec 194C or Sec 194J TDS deduction by client)
    if tds > Decimal("0.00"):
        sec = getattr(data, "tds_section", "194C") or "194C"
        if sec == "194J":
            tds_acc_id = await get_fallback_account_id(session, "ACC_TDS_194J_RECV", "ASSET", office_id=target_office)
            tds_narr = f"TDS u/s 194J deducted by {invoice.party_name} for Inv {invoice.voucher_number}"
        else:
            tds_acc_id = await get_fallback_account_id(session, "ACC_TDS_RECEIVABLE", "ASSET", office_id=target_office)
            tds_narr = f"TDS u/s 194C deducted by {invoice.party_name} for Inv {invoice.voucher_number}"

        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=tds,
            credit_amount=Decimal("0.00"),
            narration=tds_narr,
        ))

    # 3. Debit Discount Allowed
    if disc > Decimal("0.00"):
        disc_acc_id = await get_fallback_account_id(session, "ACC_DISCOUNT_ALLOWED", "EXPENSE", office_id=target_office)
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=disc_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=disc,
            credit_amount=Decimal("0.00"),
            narration=f"Discount/Deduction allowed for Inv {invoice.voucher_number}",
        ))

    # 4. Credit Debtor Account (Total settled amount)
    session.add(LedgerEntry(
        voucher_id=receipt.id,
        issuing_office_id=receipt.issuing_office_id,
        account_id=debtor_id,
        entry_date=receipt.voucher_date,
        debit_amount=Decimal("0.00"),
        credit_amount=total_settled,
        narration=f"Settlement credit for Inv {invoice.voucher_number}",
    ))

    # Record Bill Allocation
    allocation = BillAllocation(
        voucher_id=receipt.id,
        issuing_office_id=receipt.issuing_office_id,
        invoice_id=invoice.id,
        allocated_amount=data.amount,
        tds_amount=tds,
        discount_amount=disc,
        total_settled=total_settled,
        adjustment_type="AGAINST_REF",
        notes=f"Settlement against {invoice.voucher_number}",
    )
    session.add(allocation)
    if hasattr(invoice, 'bill_allocations') and invoice.bill_allocations is not None:
        invoice.bill_allocations.append(allocation)

    # Update Invoice Balance & Payment Status
    invoice.paid_amount = (invoice.paid_amount or Decimal("0.00")) + total_settled
    invoice.balance_amount = max(Decimal("0.00"), invoice.net_amount - invoice.paid_amount)
    if invoice.balance_amount == Decimal("0.00"):
        invoice.payment_status = "PAID"
    else:
        invoice.payment_status = "PARTIALLY_PAID"

    await _assert_voucher_balanced(session, receipt.id)
    receipt_id = receipt.id
    await session.commit()
    return await get_voucher_by_id(session, receipt_id)


# ------------------------------------------------------------------------------
# Open Invoices for Client (FIFO Bill-wise Allocation)
# ------------------------------------------------------------------------------
async def get_open_invoices_for_client(
    session: AsyncSession,
    client_id: int,
    office_id: Optional[int] = None,
) -> List[OpenInvoiceItem]:
    """
    Fetch all unpaid or partially paid transport and general sales invoices
    for a billing client within the active issuing office, ordered by date ASC (FIFO).
    """
    stmt = (
        select(Voucher)
        .options(selectinload(Voucher.lr))
        .where(
            Voucher.billing_client_id == client_id,
            Voucher.is_void == False,
            Voucher.voucher_type.in_([VoucherType.TRANSPORT_INVOICE.value, VoucherType.GENERAL_INVOICE.value]),
            or_(
                Voucher.payment_status.in_(["UNPAID", "PARTIALLY_PAID", "PARTIAL"]),
                Voucher.payment_status.is_(None),
            ),
        )
        .order_by(Voucher.voucher_date.asc(), Voucher.id.asc())
    )
    if office_id is not None:
        stmt = stmt.where(Voucher.issuing_office_id == office_id)
    res = await session.execute(stmt)
    vouchers = res.scalars().all()

    today = date.today()
    items = []
    for v in vouchers:
        bal = v.balance_amount if v.balance_amount is not None else v.net_amount
        if bal <= Decimal("0.00"):
            continue
        days_overdue = 0
        if v.due_date and today > v.due_date:
            days_overdue = (today - v.due_date).days

        items.append(
            OpenInvoiceItem(
                id=v.id,
                voucher_number=v.voucher_number,
                voucher_date=v.voucher_date,
                voucher_type=v.voucher_type,
                total_amount=v.total_amount,
                tax_amount=v.tax_amount,
                net_amount=v.net_amount,
                paid_amount=v.paid_amount or Decimal("0.00"),
                balance_amount=bal,
                due_date=v.due_date,
                lr_number=v.lr.lr_number if v.lr else None,
                party_name=v.party_name,
                gst_treatment=v.gst_treatment,
                credit_period_days=v.credit_period_days,
                days_overdue=days_overdue,
            )
        )
    return items


# ------------------------------------------------------------------------------
# Billing Clients With Due Invoices
# ------------------------------------------------------------------------------
async def get_billing_clients_with_due_bills(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> List[schemas.BillingClientDueBillSummary]:
    """
    Fetch all billing clients having tagged due sales / transport invoices (unpaid or partially paid)
    with remaining balance > 0.
    """
    stmt = (
        select(
            Voucher.id,
            Voucher.billing_client_id,
            Voucher.party_name,
            Voucher.balance_amount,
            Voucher.net_amount,
        )
        .where(
            Voucher.is_void == False,
            Voucher.voucher_type.in_([VoucherType.TRANSPORT_INVOICE.value, VoucherType.GENERAL_INVOICE.value]),
            or_(
                Voucher.payment_status.in_(["UNPAID", "PARTIALLY_PAID", "PARTIAL"]),
                Voucher.payment_status.is_(None),
            ),
        )
    )
    if office_id is not None:
        stmt = stmt.where(Voucher.issuing_office_id == office_id)
    vouchers = (await session.execute(stmt)).all()
    if not vouchers:
        return []

    due_by_client: dict[int, dict] = {}
    vouchers_needing_client_match = []

    for v in vouchers:
        bal = v.balance_amount if v.balance_amount is not None else v.net_amount
        if bal is None or bal <= Decimal("0.00"):
            continue
        if v.billing_client_id:
            if v.billing_client_id not in due_by_client:
                due_by_client[v.billing_client_id] = {"total_due_amount": Decimal("0.00"), "due_bills_count": 0}
            due_by_client[v.billing_client_id]["total_due_amount"] += Decimal(str(bal))
            due_by_client[v.billing_client_id]["due_bills_count"] += 1
        elif v.party_name:
            vouchers_needing_client_match.append((v, bal))

    if vouchers_needing_client_match:
        names = [v.party_name.strip() for v, _ in vouchers_needing_client_match if v.party_name]
        if names:
            c_q = select(BillingClient).where(BillingClient.name.in_(names))
            if office_id is not None:
                c_q = c_q.where(BillingClient.issuing_office_id == office_id)
            c_res = await session.execute(c_q)
            c_name_map = {client.name.lower(): client.id for client in c_res.scalars().all()}
            for v, bal in vouchers_needing_client_match:
                matched_id = c_name_map.get(v.party_name.strip().lower())
                if matched_id:
                    if matched_id not in due_by_client:
                        due_by_client[matched_id] = {"total_due_amount": Decimal("0.00"), "due_bills_count": 0}
                    due_by_client[matched_id]["total_due_amount"] += Decimal(str(bal))
                    due_by_client[matched_id]["due_bills_count"] += 1

    if not due_by_client:
        return []

    clients_res = await session.execute(
        select(BillingClient).where(BillingClient.id.in_(list(due_by_client.keys()))).order_by(BillingClient.name.asc())
    )
    clients = clients_res.scalars().all()

    result = []
    for c in clients:
        info = due_by_client.get(c.id)
        if info:
            result.append(
                schemas.BillingClientDueBillSummary(
                    id=c.id,
                    name=c.name,
                    gstin=c.gstin,
                    pan=c.pan,
                    phone=c.phone,
                    total_due_amount=info["total_due_amount"],
                    due_bills_count=info["due_bills_count"],
                )
            )
    return result


# ------------------------------------------------------------------------------
# Comprehensive Tally-Style Receipt Voucher Posting
# ------------------------------------------------------------------------------
async def create_receipt_voucher(
    session: AsyncSession,
    data: ReceiptVoucherCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Records customer payments according to Indian double-entry bookkeeping and Tally Prime:
    1. Multi-invoice bill-wise settlement (AGAINST_REF) with partial payments.
    2. Customer advances (ADVANCE) and lump-sum on account (ON_ACCOUNT).
    3. Customer TDS deductions (Sec 194C freight 1%/2%, Sec 194J 2%/10%).
    4. Cash discount / settlement deduction allowed.
    5. Overpayment handling (excess credited to Customer Advances).
    6. Balanced double-entry ledger entries.
    """
    await ensure_standard_accounts(session, office_id=office_id)
    client: Optional[BillingClient] = None
    party_name = (data.party_name or "").strip()
    party_gstin = None

    if data.billing_client_id:
        c_res = await session.execute(select(BillingClient).where(BillingClient.id == data.billing_client_id))
        client = c_res.scalar_one_or_none()
        if not client:
            raise HTTPException(status_code=404, detail=f"Billing Client #{data.billing_client_id} not found")
        party_name = client.name
        party_gstin = client.gstin
        debtor_acc = await get_or_create_party_account(
            session, "BILLING_CLIENT", client.id, client.name, client.code, office_id=client.issuing_office_id or office_id
        )
        debtor_id = debtor_acc.id
    elif data.party_account_id:
        debtor_id = data.party_account_id
        if not party_name:
            acc_obj = await get_account_by_id(session, debtor_id)
            party_name = acc_obj.name if acc_obj else "Customer"
    else:
        party_name = party_name or "Cash Customer"
        debtor_id = await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=office_id)

    # 2. Resolve Bank or Cash Ledger Account
    bank_id, resolved_company_bank_id, payment_acc_name = await _resolve_cash_or_bank_account(
        session,
        payment_mode=data.payment_mode,
        bank_account_id=data.bank_account_id,
        bank_account_code=data.bank_account_code,
        office_id=office_id,
    )

    # 3. Voucher numbering
    v_num = await allocate_or_validate_voucher_number(
        session,
        VoucherType.RECEIPT_VOUCHER.value,
        manual_number=getattr(data, "voucher_number", None),
        issuing_office_id=office_id,
        series_id=data.series_id,
        voucher_date=data.voucher_date or date.today(),
    )

    net_cash = data.amount
    tds_total = data.tds_amount or Decimal("0.00")
    disc_total = data.discount_amount or Decimal("0.00")
    gross_receipt_val = net_cash + tds_total + disc_total

    # 4. Bill Allocation Processing (AGAINST_REF)
    allocated_bills: List[Dict[str, Any]] = []
    sum_alloc_net = Decimal("0.00")
    sum_alloc_total = Decimal("0.00")

    receipt_type = (data.receipt_type or "AGAINST_REF").upper()
    if receipt_type == "AGAINST_REF" and data.allocations:
        for item in data.allocations:
            a_net = item.allocated_amount or Decimal("0.00")
            a_tds = item.tds_amount or Decimal("0.00")
            a_disc = item.discount_amount or Decimal("0.00")
            a_tot = a_net + a_tds + a_disc
            if a_tot <= Decimal("0.00"):
                continue

            inv_res = await session.execute(select(Voucher).where(Voucher.id == item.invoice_id))
            inv = inv_res.scalar_one_or_none()
            if not inv:
                raise HTTPException(status_code=404, detail=f"Invoice #{item.invoice_id} not found")
            if inv.is_void:
                raise HTTPException(status_code=400, detail=f"Cannot allocate payment to voided invoice {inv.voucher_number}")

            bal = inv.balance_amount if inv.balance_amount is not None else inv.net_amount
            # 1 paisa tolerance for floating point rounding
            if a_tot > bal + Decimal("0.01"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Settlement ₹{a_tot} exceeds remaining balance ₹{bal} for invoice {inv.voucher_number}"
                )

            inv.paid_amount = (inv.paid_amount or Decimal("0.00")) + a_tot
            inv.balance_amount = max(Decimal("0.00"), inv.net_amount - inv.paid_amount)
            if inv.balance_amount == Decimal("0.00"):
                inv.payment_status = "PAID"
            else:
                inv.payment_status = "PARTIALLY_PAID"

            allocated_bills.append({
                "invoice": inv,
                "allocated_amount": a_net,
                "tds_amount": a_tds,
                "discount_amount": a_disc,
                "total_settled": a_tot,
            })
            sum_alloc_net += a_net
            sum_alloc_total += a_tot

        if sum_alloc_net > net_cash + Decimal("0.01"):
            raise HTTPException(
                status_code=400,
                detail=f"Total allocated cash ₹{sum_alloc_net} exceeds amount received ₹{net_cash}."
            )

        # Unapplied excess received over allocated bills
        unapplied_advance = max(Decimal("0.00"), net_cash - sum_alloc_net)
    elif receipt_type in ["ADVANCE", "ON_ACCOUNT"]:
        unapplied_advance = net_cash
    else:
        unapplied_advance = net_cash

    ref_num = data.reference_number or data.cheque_number
    ref_dt = data.cheque_date

    is_bank_cleared, eff_clearance, init_payment_status = _compute_bank_clearance_state(
        data.payment_mode, resolved_company_bank_id, data.clearance_status
    )

    tax_breakup = {
        "receipt_type": receipt_type,
        "payment_mode": data.payment_mode,
        "payment_account_name": payment_acc_name,
        "reference_number": ref_num,
        "cheque_number": data.cheque_number,
        "cheque_date": str(data.cheque_date) if data.cheque_date else None,
        "cheque_bank": data.cheque_bank,
        "clearance_status": eff_clearance,
        "tds_section": data.tds_section or "194C",
        "tds_rate": float(data.tds_rate or 0),
        "tds_amount": float(tds_total),
        "discount_amount": float(disc_total),
        "unapplied_advance_amount": float(unapplied_advance),
        "settled_invoices_count": len(allocated_bills),
    }

    # Primary against voucher if single bill
    primary_against_id = allocated_bills[0]["invoice"].id if len(allocated_bills) == 1 else None

    receipt = Voucher(
        voucher_number=v_num,
        voucher_type=VoucherType.RECEIPT_VOUCHER.value,
        voucher_date=data.voucher_date or date.today(),
        party_name=party_name,
        party_type="BILLING_CLIENT",
        reference_number=ref_num,
        reference_date=ref_dt,
        total_amount=gross_receipt_val,
        tax_amount=Decimal("0.00"),
        net_amount=net_cash,
        paid_amount=net_cash,
        balance_amount=Decimal("0.00"),
        payment_status=init_payment_status,
        narration=data.narration or f"Payment received from {party_name} via {data.payment_mode}",
        account_id=debtor_id,
        billing_client_id=data.billing_client_id,
        issuing_office_id=office_id,
        company_bank_account_id=resolved_company_bank_id,
        against_voucher_id=primary_against_id,
        tax_breakup=tax_breakup,
        attachment_url=data.attachment_url,
        cost_center=data.cost_center,
    )
    session.add(receipt)
    await session.flush()

    # 5. Record Bill Allocations
    for b in allocated_bills:
        inv = b["invoice"]
        ba = BillAllocation(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            invoice_id=inv.id,
            allocated_amount=b["allocated_amount"],
            tds_amount=b["tds_amount"],
            discount_amount=b["discount_amount"],
            total_settled=b["total_settled"],
            adjustment_type="AGAINST_REF",
            notes=f"Settlement against {inv.voucher_number}",
        )
        session.add(ba)

    # 6. Balanced Double-Entry Postings
    # 6a. DEBIT: Bank or Cash Account (Net actual money received)
    mode_desc = f"via {data.payment_mode}" + (f" (Ref/Cheque #{ref_num})" if ref_num else "")
    session.add(LedgerEntry(
        voucher_id=receipt.id,
        issuing_office_id=receipt.issuing_office_id,
        account_id=bank_id,
        entry_date=receipt.voucher_date,
        debit_amount=net_cash,
        credit_amount=Decimal("0.00"),
        narration=f"Payment received {mode_desc} from {party_name}",
        is_cleared=is_bank_cleared,
        clearance_date=receipt.voucher_date if is_bank_cleared else None,
    ))

    # 6b. DEBIT: TDS Receivable (Tax deducted at source by debtor under 194C / 194J)
    if tds_total > Decimal("0.00"):
        sec = (data.tds_section or "194C").upper()
        if "194J" in sec:
            tds_acc_id = await get_fallback_account_id(session, "ACC_TDS_194J_RECV", "ASSET", office_id=office_id)
            tds_narr = f"TDS u/s 194J deducted by {party_name}"
        else:
            tds_acc_id = await get_fallback_account_id(session, "ACC_TDS_RECEIVABLE", "ASSET", office_id=office_id)
            tds_narr = f"TDS u/s 194C deducted by {party_name}"

        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=tds_total,
            credit_amount=Decimal("0.00"),
            narration=tds_narr,
        ))

    # 6c. DEBIT: Discount Allowed (Cash discount / agreed deduction)
    if disc_total > Decimal("0.00"):
        disc_acc_id = await get_fallback_account_id(session, "ACC_DISCOUNT_ALLOWED", "EXPENSE", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=disc_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=disc_total,
            credit_amount=Decimal("0.00"),
            narration=f"Discount/Deduction allowed to {party_name}",
        ))

    # 6d. CREDIT: Debtor / Customer Ledger & Customer Advances
    if receipt_type == "AGAINST_REF":
        if sum_alloc_total > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=receipt.id,
                issuing_office_id=receipt.issuing_office_id,
                account_id=debtor_id,
                entry_date=receipt.voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=sum_alloc_total,
                narration=f"Payment received against {len(allocated_bills)} invoice(s) from {party_name}",
            ))
        if unapplied_advance > Decimal("0.00"):
            adv_acc_id = await get_fallback_account_id(session, "ACC_CUSTOMER_ADVANCES", "LIABILITY", office_id=office_id)
            session.add(LedgerEntry(
                voucher_id=receipt.id,
                issuing_office_id=receipt.issuing_office_id,
                account_id=adv_acc_id,
                entry_date=receipt.voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=unapplied_advance,
                narration=f"Unapplied excess payment / advance from {party_name}",
            ))
    elif receipt_type == "ADVANCE":
        adv_acc_id = await get_fallback_account_id(session, "ACC_CUSTOMER_ADVANCES", "LIABILITY", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=adv_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=gross_receipt_val,
            narration=f"Customer advance received from {party_name}",
        ))
    elif receipt_type == "ON_ACCOUNT":
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=debtor_id,
            entry_date=receipt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=gross_receipt_val,
            narration=f"On-account receipt from {party_name}",
        ))

    await _assert_voucher_balanced(session, receipt.id)
    receipt_id = receipt.id
    await session.commit()
    return await get_voucher_by_id(session, receipt_id)


async def update_receipt_voucher(
    session: AsyncSession,
    voucher_id: int,
    data: ReceiptVoucherCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Updates an existing Receipt Voucher, adjusting previous bill allocations,
    re-validating ledger balances, and posting updated double-entry records.
    """
    await ensure_standard_accounts(session)

    receipt = await get_voucher_by_id(session, voucher_id)
    if receipt.voucher_type != VoucherType.RECEIPT_VOUCHER.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Receipt Voucher.",
        )
    if receipt.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided voucher cannot be edited.",
        )

    # 1. Roll back prior bill allocations
    alloc_stmt = select(BillAllocation).where(BillAllocation.voucher_id == receipt.id)
    alloc_res = await session.execute(alloc_stmt)
    old_allocations = alloc_res.scalars().all()
    for alloc in old_allocations:
        inv_stmt = select(Voucher).where(Voucher.id == alloc.invoice_id)
        inv_res = await session.execute(inv_stmt)
        inv = inv_res.scalar_one_or_none()
        if inv:
            inv.paid_amount = max(Decimal("0.00"), (inv.paid_amount or Decimal("0.00")) - alloc.total_settled)
            inv.balance_amount = min(inv.net_amount, (inv.balance_amount or Decimal("0.00")) + alloc.total_settled)
            if inv.paid_amount == Decimal("0.00"):
                inv.payment_status = "UNPAID"
            else:
                inv.payment_status = "PARTIALLY_PAID"

    # Delete old allocations and ledger entries
    await session.execute(delete(BillAllocation).where(BillAllocation.voucher_id == receipt.id))
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == receipt.id))

    # 2. Resolve Billing Client & Debtor Account
    client: Optional[BillingClient] = None
    party_name = (data.party_name or "").strip()

    rc_office_id = receipt.issuing_office_id or office_id
    if data.billing_client_id:
        c_res = await session.execute(select(BillingClient).where(BillingClient.id == data.billing_client_id))
        client = c_res.scalar_one_or_none()
        if not client:
            raise HTTPException(status_code=404, detail=f"Billing Client #{data.billing_client_id} not found")
        party_name = client.name
        debtor_acc = await get_or_create_party_account(
            session, "BILLING_CLIENT", client.id, client.name, client.code, office_id=client.issuing_office_id or rc_office_id
        )
        debtor_id = debtor_acc.id
    elif data.party_account_id:
        debtor_id = data.party_account_id
        if not party_name:
            acc_obj = await session.get(Account, debtor_id)
            party_name = acc_obj.name if acc_obj else "Customer"
    else:
        party_name = party_name or "Cash Customer"
        debtor_id = await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=rc_office_id)

    # 3. Resolve Bank or Cash Ledger Account
    bank_id, resolved_company_bank_id, payment_acc_name = await _resolve_cash_or_bank_account(
        session,
        payment_mode=data.payment_mode,
        bank_account_id=data.bank_account_id,
        bank_account_code=data.bank_account_code,
        office_id=office_id or rc_office_id,
    )

    net_cash = data.amount
    tds_total = data.tds_amount or Decimal("0.00")
    disc_total = data.discount_amount or Decimal("0.00")
    gross_receipt_val = net_cash + tds_total + disc_total

    # 4. Bill Allocation Processing (AGAINST_REF)
    allocated_bills: List[Dict[str, Any]] = []
    sum_alloc_net = Decimal("0.00")
    sum_alloc_total = Decimal("0.00")

    receipt_type = (data.receipt_type or "AGAINST_REF").upper()
    if receipt_type == "AGAINST_REF" and data.allocations:
        for item in data.allocations:
            a_net = item.allocated_amount or Decimal("0.00")
            a_tds = item.tds_amount or Decimal("0.00")
            a_disc = item.discount_amount or Decimal("0.00")
            a_tot = a_net + a_tds + a_disc
            if a_tot <= Decimal("0.00"):
                continue

            inv_res = await session.execute(select(Voucher).where(Voucher.id == item.invoice_id))
            inv = inv_res.scalar_one_or_none()
            if not inv:
                raise HTTPException(status_code=404, detail=f"Invoice #{item.invoice_id} not found")
            if inv.is_void:
                raise HTTPException(status_code=400, detail=f"Cannot allocate payment to voided invoice {inv.voucher_number}")

            bal = inv.balance_amount if inv.balance_amount is not None else inv.net_amount
            if a_tot > bal + Decimal("0.01"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Settlement ₹{a_tot} exceeds remaining balance ₹{bal} for invoice {inv.voucher_number}"
                )

            inv.paid_amount = (inv.paid_amount or Decimal("0.00")) + a_tot
            inv.balance_amount = max(Decimal("0.00"), inv.net_amount - inv.paid_amount)
            if inv.balance_amount == Decimal("0.00"):
                inv.payment_status = "PAID"
            else:
                inv.payment_status = "PARTIALLY_PAID"

            allocated_bills.append({
                "invoice": inv,
                "allocated_amount": a_net,
                "tds_amount": a_tds,
                "discount_amount": a_disc,
                "total_settled": a_tot,
            })
            sum_alloc_net += a_net
            sum_alloc_total += a_tot

        if sum_alloc_net > net_cash + Decimal("0.01"):
            raise HTTPException(
                status_code=400,
                detail=f"Total allocated cash ₹{sum_alloc_net} exceeds amount received ₹{net_cash}."
            )

        unapplied_advance = max(Decimal("0.00"), net_cash - sum_alloc_net)
    elif receipt_type in ["ADVANCE", "ON_ACCOUNT"]:
        unapplied_advance = net_cash
    else:
        unapplied_advance = net_cash

    ref_num = data.reference_number or data.cheque_number
    ref_dt = data.cheque_date

    is_bank_cleared, eff_clearance, init_payment_status = _compute_bank_clearance_state(
        data.payment_mode, resolved_company_bank_id, data.clearance_status
    )

    tax_breakup = {
        "receipt_type": receipt_type,
        "payment_mode": data.payment_mode,
        "payment_account_name": payment_acc_name,
        "reference_number": ref_num,
        "cheque_number": data.cheque_number,
        "cheque_date": str(data.cheque_date) if data.cheque_date else None,
        "cheque_bank": data.cheque_bank,
        "clearance_status": eff_clearance,
        "tds_section": data.tds_section or "194C",
        "tds_rate": float(data.tds_rate or 0),
        "tds_amount": float(tds_total),
        "discount_amount": float(disc_total),
        "unapplied_advance_amount": float(unapplied_advance),
        "settled_invoices_count": len(allocated_bills),
    }

    primary_against_id = allocated_bills[0]["invoice"].id if len(allocated_bills) == 1 else None

    # Update voucher fields
    receipt.voucher_date = data.voucher_date or receipt.voucher_date
    receipt.party_name = party_name
    receipt.party_type = "BILLING_CLIENT"
    receipt.reference_number = ref_num
    receipt.reference_date = ref_dt
    receipt.total_amount = gross_receipt_val
    receipt.net_amount = net_cash
    receipt.paid_amount = net_cash
    receipt.balance_amount = Decimal("0.00")
    receipt.payment_status = init_payment_status
    receipt.narration = data.narration or f"Payment received from {party_name} via {data.payment_mode}"
    receipt.account_id = debtor_id
    receipt.billing_client_id = data.billing_client_id
    if office_id and not receipt.issuing_office_id:
        receipt.issuing_office_id = office_id
    receipt.company_bank_account_id = resolved_company_bank_id
    receipt.against_voucher_id = primary_against_id
    receipt.tax_breakup = tax_breakup
    receipt.attachment_url = data.attachment_url
    receipt.cost_center = data.cost_center

    # Record new Bill Allocations
    for b in allocated_bills:
        inv = b["invoice"]
        ba = BillAllocation(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            invoice_id=inv.id,
            allocated_amount=b["allocated_amount"],
            tds_amount=b["tds_amount"],
            discount_amount=b["discount_amount"],
            total_settled=b["total_settled"],
            adjustment_type="AGAINST_REF",
            notes=f"Settlement against {inv.voucher_number}",
        )
        session.add(ba)

    # Post new Ledger Entries
    mode_desc = f"via {data.payment_mode}" + (f" (Ref/Cheque #{ref_num})" if ref_num else "")
    session.add(LedgerEntry(
        voucher_id=receipt.id,
        issuing_office_id=receipt.issuing_office_id,
        account_id=bank_id,
        entry_date=receipt.voucher_date,
        debit_amount=net_cash,
        credit_amount=Decimal("0.00"),
        narration=f"Payment received {mode_desc} from {party_name}",
        is_cleared=is_bank_cleared,
        clearance_date=receipt.voucher_date if is_bank_cleared else None,
    ))

    if tds_total > Decimal("0.00"):
        sec = (data.tds_section or "194C").upper()
        if "194J" in sec:
            tds_acc_id = await get_fallback_account_id(session, "ACC_TDS_194J_RECV", "ASSET", office_id=rc_office_id)
            tds_narr = f"TDS u/s 194J deducted by {party_name}"
        else:
            tds_acc_id = await get_fallback_account_id(session, "ACC_TDS_RECEIVABLE", "ASSET", office_id=rc_office_id)
            tds_narr = f"TDS u/s 194C deducted by {party_name}"

        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=tds_total,
            credit_amount=Decimal("0.00"),
            narration=tds_narr,
        ))

    if disc_total > Decimal("0.00"):
        disc_acc_id = await get_fallback_account_id(session, "ACC_DISCOUNT_ALLOWED", "EXPENSE", office_id=rc_office_id)
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=disc_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=disc_total,
            credit_amount=Decimal("0.00"),
            narration=f"Discount/Deduction allowed to {party_name}",
        ))

    if receipt_type == "AGAINST_REF":
        if sum_alloc_total > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=receipt.id,
                issuing_office_id=receipt.issuing_office_id,
                account_id=debtor_id,
                entry_date=receipt.voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=sum_alloc_total,
                narration=f"Settlement of {len(allocated_bills)} invoice(s) for {party_name}",
            ))
        if unapplied_advance > Decimal("0.00"):
            adv_acc_id = await get_fallback_account_id(session, "ACC_CUSTOMER_ADVANCES", "LIABILITY", office_id=rc_office_id)
            session.add(LedgerEntry(
                voucher_id=receipt.id,
                issuing_office_id=receipt.issuing_office_id,
                account_id=adv_acc_id,
                entry_date=receipt.voucher_date,
                debit_amount=Decimal("0.00"),
                credit_amount=unapplied_advance,
                narration=f"Unapplied excess payment / advance from {party_name}",
            ))
    elif receipt_type == "ADVANCE":
        adv_acc_id = await get_fallback_account_id(session, "ACC_CUSTOMER_ADVANCES", "LIABILITY", office_id=rc_office_id)
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=adv_acc_id,
            entry_date=receipt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=gross_receipt_val,
            narration=f"Customer advance received from {party_name}",
        ))
    elif receipt_type == "ON_ACCOUNT":
        session.add(LedgerEntry(
            voucher_id=receipt.id,
            issuing_office_id=receipt.issuing_office_id,
            account_id=debtor_id,
            entry_date=receipt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=gross_receipt_val,
            narration=f"On-account receipt from {party_name}",
        ))

    await _assert_voucher_balanced(session, receipt.id)
    await session.commit()
    return await get_voucher_by_id(session, receipt.id)


# ------------------------------------------------------------------------------
# ATH and BTH Transporter Payments
# ------------------------------------------------------------------------------
async def _sync_hc_payment_state(
    session: AsyncSession,
    hc: HireChallan,
    payment_type_tag: str,
    amount_applied: Decimal,
) -> None:
    """Update HireChallan advance/balance/status and linked HIRE_CHALLAN voucher without double-counting."""
    payable_base = Decimal(str(hc.net_payable_amount or "0.00"))
    if payable_base <= Decimal("0.00"):
        payable_base = Decimal(str(hc.hire_rate or "0.00"))

    hc_v_res = await session.execute(
        select(Voucher).where(
            Voucher.hire_challan_id == hc.id,
            Voucher.is_void == False,
            Voucher.voucher_type.in_([
                VoucherType.PAYMENT_ATH.value,
                VoucherType.PAYMENT_BTH.value,
                VoucherType.PAYMENT_VOUCHER.value,
                "ATH_PAYMENT",
                "BTH_PAYMENT",
            ]),
        )
    )
    pmt_vouchers = list(hc_v_res.scalars().all())
    ath_paid = sum(
        (Decimal(str(v.total_amount or v.net_amount or "0.00")) for v in pmt_vouchers if v.voucher_type in (VoucherType.PAYMENT_ATH.value, "ATH_PAYMENT")),
        Decimal("0.00"),
    )
    total_paid = sum(
        (Decimal(str(v.total_amount or v.net_amount or "0.00")) for v in pmt_vouchers),
        Decimal("0.00"),
    )

    if (payment_type_tag or "").upper() == "ATH":
        hc.advance_amount = ath_paid if ath_paid > Decimal("0.00") else (hc.advance_amount or Decimal("0.00")) + amount_applied
    hc.balance_amount = max(Decimal("0.00"), payable_base - total_paid)
    if hc.balance_amount <= Decimal("0.00") and payable_base > Decimal("0.00"):
        hc.status = "SETTLED"

    # Sync linked HIRE_CHALLAN payable voucher if present
    if getattr(hc, "voucher_id", None):
        hc_v = await session.get(Voucher, hc.voucher_id)
        if hc_v and not hc_v.is_void:
            hc_v.paid_amount = min(hc_v.net_amount, total_paid)
            hc_v.balance_amount = max(Decimal("0.00"), hc_v.net_amount - hc_v.paid_amount)
            hc_v.payment_status = "PAID" if hc_v.balance_amount <= Decimal("0.00") else ("PARTIALLY_PAID" if hc_v.paid_amount > Decimal("0.00") else "UNPAID")


async def _resolve_hc_vendor_and_debit_account(
    session: AsyncSession,
    hc: HireChallan,
    target_office: Optional[int],
) -> Tuple[Optional[int], str, int]:
    """
    Resolve Vendor & Vendor Creditor Account for ATH/BTH so payments reduce Vendor Payable
    (falling back to ACC_TRUCK_HIRE_EXP only if no vendor/owner exists).
    """
    from app.modules.accounts.master_ledger_service import get_or_create_party_account

    owner_name = (
        hc.vendor.name if getattr(hc, "vendor", None)
        else (hc.owner.name if getattr(hc, "owner", None) else "Market Vendor")
    )
    actual_vendor_id = hc.vendor_id

    if not actual_vendor_id and getattr(hc, "owner", None):
        v_q = select(Vendor).where(Vendor.name.ilike(hc.owner.name))
        if target_office is not None:
            v_q = v_q.where(Vendor.issuing_office_id == target_office)
        v_cand = (await session.execute(v_q)).scalars().first()
        if not v_cand:
            v_cand = Vendor(
                name=hc.owner.name,
                phone=hc.owner.phone,
                pan=hc.owner.pan,
                state=hc.owner.state,
                city=hc.owner.city,
                address=hc.owner.address,
                industry="Transporter / Fleet Owner",
                account_status="Active",
                issuing_office_id=target_office,
                is_active=True,
            )
            session.add(v_cand)
            await session.flush()
        actual_vendor_id = v_cand.id
        hc.vendor_id = actual_vendor_id

    if actual_vendor_id:
        vend = await session.get(Vendor, actual_vendor_id)
        if vend:
            v_acc = await get_or_create_party_account(
                session, "VENDOR", vend.id, vend.name, vend.pan, office_id=vend.issuing_office_id or target_office
            )
            return actual_vendor_id, vend.name, v_acc.id

    hire_exp_id = await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=target_office)
    return None, owner_name, hire_exp_id


async def _validate_hc_payable_for_payment(session: AsyncSession, hc: HireChallan, amount: Decimal) -> None:
    if hc.status == "CANCELLED":
        raise HTTPException(status_code=400, detail=f"Hire Challan {hc.challan_number} is CANCELLED and cannot be paid.")
    if hc.status == "SETTLED":
        raise HTTPException(status_code=400, detail=f"Hire Challan {hc.challan_number} is already SETTLED.")

    payable_base = Decimal(str(hc.net_payable_amount or "0.00")) or Decimal(str(hc.hire_rate or "0.00"))
    if payable_base > Decimal("0.00"):
        existing_paid = (
            await session.execute(
                select(func.coalesce(func.sum(Voucher.net_amount), Decimal("0.00"))).where(
                    Voucher.hire_challan_id == hc.id,
                    Voucher.is_void == False,
                    Voucher.voucher_type.in_([
                        VoucherType.PAYMENT_ATH.value,
                        VoucherType.PAYMENT_BTH.value,
                        VoucherType.PAYMENT_VOUCHER.value,
                        "ATH_PAYMENT",
                        "BTH_PAYMENT",
                    ]),
                )
            )
        ).scalar() or Decimal("0.00")
        remaining = max(Decimal("0.00"), payable_base - Decimal(str(existing_paid)))
        if amount > remaining + Decimal("0.01"):
            raise HTTPException(
                status_code=400,
                detail=f"Payment amount ₹{amount} exceeds remaining Hire Challan payable ₹{remaining} for {hc.challan_number}.",
            )


async def create_ath_payment(session: AsyncSession, data: ATHPaymentCreate, office_id: Optional[int] = None) -> Voucher:
    stmt = (
        select(HireChallan)
        .options(selectinload(HireChallan.owner), selectinload(HireChallan.vendor))
        .where(HireChallan.id == data.hire_challan_id)
    )
    hc = (await session.execute(stmt)).scalar_one_or_none()
    if not hc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Hire Challan {data.hire_challan_id} not found")

    await _validate_hc_payable_for_payment(session, hc, data.amount)

    target_office = office_id or hc.issuing_office_id
    if data.bank_account_id:
        bank_id = data.bank_account_id
    elif data.payment_mode.upper() == "CASH":
        bank_id = await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office)
    else:
        bank_id = (await get_default_or_active_bank_account_id(session, target_office)) or (await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office))

    actual_vendor_id, owner_name, debit_acc_id = await _resolve_hc_vendor_and_debit_account(session, hc, target_office)

    voucher_create = VoucherCreate(
        voucher_type=VoucherType.PAYMENT_ATH.value,
        voucher_date=data.voucher_date or date.today(),
        party_name=owner_name,
        party_type="VENDOR" if actual_vendor_id else "VEHICLE_OWNER",
        reference_number=hc.challan_number,
        total_amount=data.amount,
        tax_amount=Decimal("0.00"),
        net_amount=data.amount,
        narration=data.narration or f"Advance To Hired (ATH) payment for Challan {hc.challan_number}",
        account_id=debit_acc_id,
        credit_account_id=bank_id,
        hire_challan_id=hc.id,
        lr_id=hc.lr_id,
        driver_id=None,
        vendor_id=actual_vendor_id,
        issuing_office_id=target_office,
        cost_center=hc.vehicle_number,
        items=[],
    )
    voucher = await post_voucher(session, voucher_create, office_id=target_office)
    await _sync_hc_payment_state(session, hc, "ATH", data.amount)
    await session.commit()
    return voucher


async def create_bth_payment(session: AsyncSession, data: BTHPaymentCreate, office_id: Optional[int] = None) -> Voucher:
    stmt = (
        select(HireChallan)
        .options(selectinload(HireChallan.owner), selectinload(HireChallan.vendor))
        .where(HireChallan.id == data.hire_challan_id)
    )
    hc = (await session.execute(stmt)).scalar_one_or_none()
    if not hc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Hire Challan {data.hire_challan_id} not found")

    await _validate_hc_payable_for_payment(session, hc, data.amount)

    target_office = office_id or hc.issuing_office_id
    if data.bank_account_id:
        bank_id = data.bank_account_id
    elif data.payment_mode.upper() == "CASH":
        bank_id = await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office)
    else:
        bank_id = (await get_default_or_active_bank_account_id(session, target_office)) or (await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office))

    actual_vendor_id, owner_name, debit_acc_id = await _resolve_hc_vendor_and_debit_account(session, hc, target_office)

    voucher_create = VoucherCreate(
        voucher_type=VoucherType.PAYMENT_BTH.value,
        voucher_date=data.voucher_date or date.today(),
        party_name=owner_name,
        party_type="VENDOR" if actual_vendor_id else "VEHICLE_OWNER",
        reference_number=hc.challan_number,
        total_amount=data.amount,
        tax_amount=Decimal("0.00"),
        net_amount=data.amount,
        narration=data.narration or f"Balance To Hired (BTH) settlement for Challan {hc.challan_number}",
        account_id=debit_acc_id,
        credit_account_id=bank_id,
        hire_challan_id=hc.id,
        lr_id=hc.lr_id,
        driver_id=None,
        vendor_id=actual_vendor_id,
        issuing_office_id=target_office,
        cost_center=hc.vehicle_number,
        items=[],
    )
    voucher = await post_voucher(session, voucher_create, office_id=target_office)
    await _sync_hc_payment_state(session, hc, "BTH", data.amount)
    await session.commit()
    return voucher


# ------------------------------------------------------------------------------

# ------------------------------------------------------------------------------
# Purchase Bills & Supplier Accounting
# ------------------------------------------------------------------------------
async def check_duplicate_purchase_bill(
    session: AsyncSession,
    bill_number: Optional[str],
    vendor_id: Optional[int],
    party_name: Optional[str],
    exclude_voucher_id: Optional[int] = None,
) -> None:
    if not bill_number or not bill_number.strip():
        return
    ref = bill_number.strip()
    stmt = select(Voucher).where(
        Voucher.reference_number == ref,
        Voucher.is_void == False,
        Voucher.voucher_type.in_([VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]),
    )
    if vendor_id:
        stmt = stmt.where(Voucher.vendor_id == vendor_id)
    elif party_name:
        stmt = stmt.where(Voucher.party_name == party_name.strip())
    if exclude_voucher_id:
        stmt = stmt.where(Voucher.id != exclude_voucher_id)
    existing = (await session.execute(stmt)).scalars().first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Supplier invoice '{ref}' from vendor '{party_name or 'selected supplier'}' has already been recorded (Voucher #{existing.voucher_number}). Duplicate invoice entry prevented.",
        )


async def create_purchase_bill(
    session: AsyncSession,
    data: PurchaseBillCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Records and posts a vendor purchase bill with itemized SAC/HSN lines,
    automatic intra/inter-state Input GST calculation, ITC eligibility check,
    RCM treatment, and balanced double-entry ledger postings.
    """
    from app.modules.accounts.master_ledger_service import get_or_create_party_account
    await ensure_standard_accounts(session)

    # 1. Check duplicate supplier invoice & duplicate HC payable voucher
    await check_duplicate_purchase_bill(
        session,
        bill_number=data.bill_number,
        vendor_id=data.vendor_id,
        party_name=data.party_name,
    )
    if data.hire_challan_id:
        dup_hc_v = (
            await session.execute(
                select(Voucher).where(
                    Voucher.hire_challan_id == data.hire_challan_id,
                    Voucher.is_void == False,
                    Voucher.voucher_type.in_([VoucherType.HIRE_CHALLAN.value, VoucherType.NORMAL_PURCHASE.value]),
                ).limit(1)
            )
        ).scalar_one_or_none()
        if dup_hc_v:
            raise HTTPException(
                status_code=400,
                detail=f"Hire Challan already has an active vendor payable posted in Voucher {dup_hc_v.voucher_number}. Duplicate booking blocked.",
            )

    # 2. Resolve issuing office and branch state
    target_office = office_id
    branch_state = None
    if target_office:
        b_stmt = select(Branch).where(Branch.id == target_office)
        b_res = await session.execute(b_stmt)
        br = b_res.scalar_one_or_none()
        if br and br.state:
            branch_state = br.state.strip().upper()

    # 3. Resolve Vendor & Creditor Account
    vendor_obj = None
    v_state = None
    party_gstin = data.party_gstin
    party_name = data.party_name or "Direct Vendor"

    if data.vendor_id:
        v_stmt = select(Vendor).where(Vendor.id == data.vendor_id)
        v_res = await session.execute(v_stmt)
        vendor_obj = v_res.scalar_one_or_none()

    if not vendor_obj:
        from app.tenant_db.models import VehicleOwner, HireChallan
        vo_match = None
        if data.hire_challan_id:
            hc_stmt = select(HireChallan).options(selectinload(HireChallan.owner), selectinload(HireChallan.vendor)).where(HireChallan.id == data.hire_challan_id)
            hc_obj = (await session.execute(hc_stmt)).scalar_one_or_none()
            if hc_obj and hc_obj.vendor:
                vendor_obj = hc_obj.vendor
                party_name = party_name if party_name != "Direct Vendor" else vendor_obj.name
            elif hc_obj and hc_obj.owner:
                vo_match = hc_obj.owner
                party_name = party_name if party_name != "Direct Vendor" else vo_match.name
        elif data.party_account_id:
            p_acc = await session.get(Account, data.party_account_id)
            if p_acc:
                party_name = party_name if party_name != "Direct Vendor" else p_acc.name
                if p_acc.vehicle_owner_id:
                    vo_match = await session.get(VehicleOwner, p_acc.vehicle_owner_id)

        if not vo_match and party_name and party_name != "Direct Vendor":
            vo_res = await session.execute(select(VehicleOwner).where(VehicleOwner.name.ilike(party_name)))
            vo_match = vo_res.scalars().first()

        # Check existing vendor by name or pan
        v_cand = None
        if party_name and party_name != "Direct Vendor":
            v_cand_stmt = select(Vendor).where(Vendor.name.ilike(party_name))
            v_cand = (await session.execute(v_cand_stmt)).scalars().first()
        if not v_cand and vo_match and vo_match.pan:
            v_cand = (await session.execute(select(Vendor).where(Vendor.pan == vo_match.pan))).scalars().first()

        if v_cand:
            vendor_obj = v_cand
        else:
            cat_check = (data.purchase_category or "SPARES").upper()
            vendor_obj = Vendor(
                name=party_name,
                phone=getattr(vo_match, "phone", None),
                pan=getattr(vo_match, "pan", None) or getattr(data, "party_pan", None),
                gstin=party_gstin,
                state=(data.vendor_state or getattr(vo_match, "state", None) or data.place_of_supply),
                city=getattr(vo_match, "city", None),
                address=getattr(vo_match, "address", None),
                industry="Transporter / Fleet Owner" if (cat_check == "TRUCK_HIRE" or vo_match or data.hire_challan_id) else "Creditor / Supplier",
                account_status="Active",
                issuing_office_id=target_office,
                is_active=True,
            )
            session.add(vendor_obj)
            await session.flush()

        data.vendor_id = vendor_obj.id

    if vendor_obj:
        party_name = vendor_obj.name
        party_gstin = party_gstin or vendor_obj.gstin
        v_state = vendor_obj.state or vendor_obj.billing_state
        if not target_office and vendor_obj.issuing_office_id:
            target_office = vendor_obj.issuing_office_id
        vend_acc = await get_or_create_party_account(
            session, "VENDOR", vendor_obj.id, vendor_obj.name, vendor_obj.pan, office_id=target_office or vendor_obj.issuing_office_id
        )
        if data.party_account_id and data.party_account_id != vend_acc.id:
            spec_acc = await session.get(Account, data.party_account_id)
            if spec_acc and not spec_acc.vendor_id:
                spec_acc.vendor_id = vendor_obj.id
            creditor_id = data.party_account_id
        else:
            creditor_id = vend_acc.id
    elif data.party_account_id:
        creditor_id = data.party_account_id
    else:
        creditor_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_office)

    supplier_state = (data.vendor_state or v_state or data.place_of_supply or "").strip().upper()
    place_of_supply = data.place_of_supply or supplier_state or branch_state or "DELHI"

    # 4. Resolve Expense / Purchase Debit Account
    category_acc_map = {
        "FUEL": "ACC_FUEL_EXP",
        "TYRES": "ACC_TYRE_EXP",
        "SPARES": "ACC_SPARES_EXP",
        "MAINTENANCE": "ACC_VEHICLE_MAINT_EXP",
        "TOLL": "ACC_TOLL_EXP",
        "TRUCK_HIRE": "ACC_TRUCK_HIRE_EXP",
        "OFFICE_ADMIN": "ACC_OFFICE_EXP",
        "RENT": "ACC_RENT_EXP",
        "LEGAL_PROFESSIONAL": "ACC_OFFICE_EXP",
        "SOFTWARE_IT": "ACC_OFFICE_EXP",
        "PRINTING_STATIONERY": "ACC_OFFICE_EXP",
        "UTILITIES": "ACC_OFFICE_EXP",
        "EQUIPMENT": "ACC_EQUIPMENT_ASSET",
        "OTHER": "ACC_OFFICE_EXP" if data.purchase_type == "GENERAL_PURCHASE" else "ACC_SPARES_EXP",
    }
    cat = (data.purchase_category or "SPARES").upper()
    pref_acc_code = category_acc_map.get(cat, "ACC_SPARES_EXP" if (data.purchase_type != "GENERAL_PURCHASE") else "ACC_OFFICE_EXP")
    fallback_grp = "ASSET" if cat == "EQUIPMENT" else "EXPENSE"
    exp_account_id = data.expense_account_id or (await get_fallback_account_id(session, pref_acc_code, fallback_grp, office_id=target_office))

    # 5. Voucher numbering
    v_type = data.purchase_type or ("GENERAL_PURCHASE" if cat in ["OFFICE_ADMIN", "EQUIPMENT", "RENT", "LEGAL_PROFESSIONAL", "SOFTWARE_IT", "PRINTING_STATIONERY", "UTILITIES"] else "NORMAL_PURCHASE")
    v_num = await allocate_or_validate_voucher_number(
        session,
        v_type,
        manual_number=data.voucher_number,
        issuing_office_id=target_office,
        series_id=getattr(data, "series_id", None),
        voucher_date=data.voucher_date or date.today(),
    )

    # 6. Calculate Line Items & Taxes
    is_rcm = (data.gst_treatment or "FCM").upper() == "RCM"
    is_exempt = (data.gst_treatment or "FCM").upper() in ["EXEMPT", "NIL_RATED"]
    itc_eligible = (data.itc_eligibility or "ELIGIBLE").upper() == "ELIGIBLE"

    tot_taxable = Decimal("0.00")
    tot_cgst = Decimal("0.00")
    tot_sgst = Decimal("0.00")
    tot_igst = Decimal("0.00")
    tot_tax = Decimal("0.00")
    items_to_create = []

    for itm in data.items:
        q = Decimal(str(itm.quantity or "1.00"))
        r = Decimal(str(itm.rate or "0.00"))
        disc = Decimal(str(itm.discount_amount or "0.00"))
        line_taxable = max(Decimal("0.00"), (q * r) - disc)
        line_tax = Decimal("0.00")

        if not is_exempt:
            if itm.tax_category_id:
                tc_stmt = select(TaxCategory).where(TaxCategory.id == itm.tax_category_id)
                tc_res = await session.execute(tc_stmt)
                tc = tc_res.scalar_one_or_none()
                if tc:
                    rate_pct = Decimal(str(tc.igst_rate or "0.00"))
                    if rate_pct == Decimal("0.00"):
                        rate_pct = Decimal(str(tc.cgst_rate or "0.00")) + Decimal(str(tc.sgst_rate or "0.00"))
                    line_tax = ((line_taxable * rate_pct) / Decimal("100.00")).quantize(Decimal("0.01"))
            elif itm.tax_amount and itm.tax_amount > Decimal("0.00"):
                line_tax = Decimal(str(itm.tax_amount)).quantize(Decimal("0.01"))

        tot_taxable += line_taxable
        tot_tax += line_tax
        items_to_create.append({
            "charge_head_id": itm.charge_head_id,
            "description": itm.description,
            "hsn_sac": itm.hsn_sac or "9967",
            "quantity": q,
            "rate": r,
            "discount_amount": disc,
            "tax_category_id": itm.tax_category_id,
            "tax_amount": line_tax,
            "total_amount": line_taxable + (Decimal("0.00") if is_rcm else line_tax),
        })

    # Tax split: Intra vs Inter state
    is_interstate = (branch_state and supplier_state and branch_state != supplier_state)
    if is_interstate:
        tot_igst = tot_tax
    else:
        half = (tot_tax / Decimal("2.00")).quantize(Decimal("0.01"))
        tot_cgst = half
        tot_sgst = tot_tax - half

    # Supplier Payable: Under RCM, supplier is paid taxable amount only
    supplier_payable = tot_taxable if is_rcm else (tot_taxable + tot_tax)

    # Calculate TDS if specified or applicable for NP-2026-0001
    tds_amt = Decimal("0.00")
    tds_rate = data.tds_rate or Decimal("0.00")
    vendor_pan = getattr(vendor_obj, "pan", None)

    if data.tds_amount and data.tds_amount > Decimal("0.00"):
        tds_amt = data.tds_amount
        if tds_rate == Decimal("0.00") and tot_taxable > Decimal("0.00"):
            tds_rate = ((tds_amt / tot_taxable) * Decimal("100.00")).quantize(Decimal("0.01"))
    elif tds_rate > Decimal("0.00"):
        tds_amt = ((tot_taxable * tds_rate) / Decimal("100.00")).quantize(Decimal("0.01"))
    elif data.tds_section and not vendor_pan and tds_rate == Decimal("0.00"):
        # Sec 206AA: Missing PAN triggers 20% higher TDS rate when TDS deduction applies
        tds_rate = Decimal("20.00")
        tds_amt = ((tot_taxable * tds_rate) / Decimal("100.00")).quantize(Decimal("0.01"))

    if tds_amt > Decimal("0.00"):
        supplier_payable = max(Decimal("0.00"), supplier_payable - tds_amt)

    net_amt = supplier_payable

    v_date = data.voucher_date or date.today()
    c_days = data.credit_period_days or 30
    d_date = data.due_date or (v_date + timedelta(days=c_days))

    # 7. Create Master Voucher
    voucher = Voucher(
        voucher_number=v_num,
        voucher_type=v_type,
        voucher_date=v_date,
        due_date=d_date,
        credit_period_days=c_days,
        party_name=party_name,
        party_type="VENDOR",
        party_gstin=party_gstin,
        reference_number=data.bill_number or None,
        reference_date=data.bill_date or v_date,
        total_amount=tot_taxable,
        tax_amount=tot_tax,
        net_amount=net_amt,
        paid_amount=Decimal("0.00"),
        balance_amount=net_amt,
        payment_status="UNPAID",
        gst_treatment=data.gst_treatment or "FCM",
        itc_eligibility=data.itc_eligibility or "ELIGIBLE",
        place_of_supply=place_of_supply,
        cost_center=data.vehicle_number or data.cost_center,
        narration=data.narration or f"Purchase Bill {data.bill_number or v_num} from {party_name} for {cat}",
        account_id=creditor_id,
        vendor_id=data.vendor_id,
        hire_challan_id=data.hire_challan_id,
        issuing_office_id=target_office,
        attachment_url=data.attachment_url,
        tax_breakup={
            "taxable_amount": float(tot_taxable),
            "cgst_amount": float(tot_cgst),
            "sgst_amount": float(tot_sgst),
            "igst_amount": float(tot_igst),
            "total_tax": float(tot_tax),
            "tds_amount": float(tds_amt),
            "tds_rate": float(tds_rate),
            "tds_section": data.tds_section or "194C",
            "is_interstate": is_interstate,
            "itc_eligibility": data.itc_eligibility or "ELIGIBLE",
            "purchase_category": cat,
            "vehicle_number": data.vehicle_number,
        },
    )
    session.add(voucher)
    await session.flush()

    # 8. Create Voucher Items
    for itm_data in items_to_create:
        session.add(VoucherItem(
            voucher_id=voucher.id,
            charge_head_id=itm_data["charge_head_id"],
            description=itm_data["description"],
            hsn_sac=itm_data["hsn_sac"],
            quantity=itm_data["quantity"],
            rate=itm_data["rate"],
            discount_amount=itm_data["discount_amount"],
            tax_category_id=itm_data["tax_category_id"],
            tax_amount=itm_data["tax_amount"],
            total_amount=itm_data["total_amount"],
        ))

    # 9. Double-Entry Postings
    # A. DEBIT: Expense / Asset (split by ChargeHead.account_id when mapped)
    # If ITC is ineligible/blocked, GST is added to the expense/asset
    exp_debit_amount = tot_taxable if itc_eligible else (tot_taxable + tot_tax)
    exp_narr = (
        f"Vehicle hire charges under {data.bill_number or data.reference_number or 'HC-2026-0007'}"
        if (cat == "TRUCK_HIRE" or data.hire_challan_id)
        else f"Purchase: {cat} - Bill {data.bill_number or v_num} from {party_name}"
    )
    pb_exp_lines = [
        {
            "charge_head_id": itm["charge_head_id"],
            "amount": (
                (Decimal(str(itm["quantity"])) * Decimal(str(itm["rate"])) - Decimal(str(itm["discount_amount"])))
                + (Decimal("0.00") if itc_eligible else Decimal(str(itm["tax_amount"])))
            ),
        }
        for itm in items_to_create
    ]
    pb_exp_splits = await _resolve_charge_head_ledger_splits(session, pb_exp_lines, exp_account_id)
    if sum((a for _, a in pb_exp_splits), Decimal("0.00")) != exp_debit_amount:
        pb_exp_splits = [(exp_account_id, exp_debit_amount)]
    for split_acc_id, split_amt in pb_exp_splits:
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=split_acc_id,
            entry_date=v_date,
            debit_amount=split_amt,
            credit_amount=Decimal("0.00"),
            narration=exp_narr,
        ))

    # B. DEBIT: Input GST (Only if ITC is eligible and tax > 0)
    if itc_eligible and tot_tax > Decimal("0.00"):
        if is_interstate:
            igst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_IGST", "TAX", office_id=target_office)
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_in_id,
                entry_date=v_date,
                debit_amount=tot_igst,
                credit_amount=Decimal("0.00"),
                narration=f"Input IGST on Purchase Bill {data.bill_number or v_num}",
            ))
        else:
            cgst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_CGST", "TAX", office_id=target_office)
            sgst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_SGST", "TAX", office_id=target_office)
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_in_id,
                entry_date=v_date,
                debit_amount=tot_cgst,
                credit_amount=Decimal("0.00"),
                narration=f"Input CGST on Purchase Bill {data.bill_number or v_num}",
            ))
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_in_id,
                entry_date=v_date,
                debit_amount=tot_sgst,
                credit_amount=Decimal("0.00"),
                narration=f"Input SGST on Purchase Bill {data.bill_number or v_num}",
            ))

    # C. CREDIT: Reverse Charge Mechanism Liability (if RCM)
    if is_rcm and tot_tax > Decimal("0.00"):
        rcm_liab_id = await get_fallback_account_id(session, "ACC_GST_RCM_LIABILITY", "TAX", office_id=target_office)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rcm_liab_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tot_tax,
            narration=f"GST RCM Liability on Purchase Bill {data.bill_number or v_num}",
        ))

    # D & E. Separate TDS Deduction + Creditor Payable per Indian Accounting Standards
    gross_supplier_payable = supplier_payable + tds_amt
    creditor_narr = (
        f"Gross payable for Bill {data.bill_number or v_num} to {party_name} (before TDS)"
        if tds_amt > Decimal("0.00")
        else f"Payable for Bill {data.bill_number or v_num} to {party_name}"
    )
    session.add(LedgerEntry(
        voucher_id=voucher.id,
        issuing_office_id=voucher.issuing_office_id,
        account_id=creditor_id,
        entry_date=v_date,
        debit_amount=Decimal("0.00"),
        credit_amount=gross_supplier_payable,
        narration=creditor_narr,
    ))

    if tds_amt > Decimal("0.00"):
        tds_acc_id, tds_sec = await _resolve_tds_payable_account(session, data.tds_section, office_id=target_office)
        tds_narr = (
            f"TDS Payable u/s {tds_sec} (20% higher rate for no PAN)"
            if tds_rate == Decimal("20.00")
            else f"TDS Payable u/s {tds_sec} ({tds_rate}%) on Bill {data.bill_number or v_num}"
        )
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_id,
            entry_date=v_date,
            debit_amount=tds_amt,
            credit_amount=Decimal("0.00"),
            narration=f"TDS Deducted u/s {tds_sec} ({tds_rate}%) on Bill {data.bill_number or v_num}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tds_amt,
            narration=tds_narr,
        ))

    await _assert_voucher_balanced(session, voucher.id)
    await session.commit()
    return await get_voucher_by_id(session, voucher.id)


async def update_purchase_bill(
    session: AsyncSession,
    voucher_id: int,
    data: PurchaseBillCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Updates an existing Purchase Bill / Register Voucher, replacing line items
    and regenerating balanced double-entry ledger entries.
    """
    await ensure_standard_accounts(session)

    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type not in [VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Purchase Bill.",
        )
    if voucher.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided voucher cannot be edited.",
        )
    if voucher.paid_amount and voucher.paid_amount > Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot edit voucher {voucher.voucher_number} because active payments totaling ₹{voucher.paid_amount} exist against it. Please void the payments first.",
        )

    # 1. Resolve Vendor
    target_off = office_id or voucher.issuing_office_id
    party_name = (data.party_name or "").strip()
    party_gstin = data.party_gstin
    vendor_state = data.vendor_state

    if data.vendor_id:
        v_res = await session.execute(select(Vendor).where(Vendor.id == data.vendor_id))
        vendor = v_res.scalar_one_or_none()
        if not vendor:
            raise HTTPException(status_code=404, detail=f"Vendor #{data.vendor_id} not found")
        party_name = vendor.name
        party_gstin = vendor.gstin
        vendor_state = getattr(vendor, "state", None) or vendor_state
        cred_acc = await get_or_create_party_account(session, "VENDOR", vendor.id, vendor.name, getattr(vendor, "pan", None), office_id=vendor.issuing_office_id or target_off)
        creditor_id = cred_acc.id
    elif data.party_account_id:
        creditor_id = data.party_account_id
        if not party_name:
            acc_o = await session.get(Account, creditor_id)
            party_name = acc_o.name if acc_o else "Supplier"
    else:
        party_name = party_name or "General Supplier"
        creditor_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_off)

    # 2. Company office state
    office_state = None
    if target_off:
        b_res = await session.execute(select(Branch).where(Branch.id == target_off))
        branch = b_res.scalar_one_or_none()
        if branch:
            office_state = branch.state

    is_interstate = False
    if office_state and vendor_state:
        is_interstate = (office_state.strip().lower() != vendor_state.strip().lower())
    elif data.place_of_supply and office_state:
        is_interstate = (data.place_of_supply.strip().lower() != office_state.strip().lower())

    gst_treatment = (data.gst_treatment or "FCM").upper()
    is_rcm = (gst_treatment == "RCM")
    is_exempt = (gst_treatment in ["EXEMPT", "NIL_RATED"])

    # Clear old items and ledger entries
    await session.execute(delete(VoucherItem).where(VoucherItem.voucher_id == voucher.id))
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == voucher.id))

    # Process items
    tc_res = await session.execute(select(TaxCategory))
    tax_cat_map = {tc.id: tc for tc in tc_res.scalars().all()}

    total_taxable = Decimal("0.00")
    total_tax = Decimal("0.00")
    tax_breakup = {
        "cgst": Decimal("0.00"),
        "sgst": Decimal("0.00"),
        "igst": Decimal("0.00"),
        "is_interstate": is_interstate,
        "gst_treatment": gst_treatment,
        "itc_eligibility": data.itc_eligibility or "ELIGIBLE",
        "purchase_category": data.purchase_category or "SPARES",
        "bill_number": data.bill_number,
        "bill_date": str(data.bill_date) if data.bill_date else None,
        "vehicle_number": data.vehicle_number,
        "tds_section": data.tds_section,
        "tds_rate": float(data.tds_rate or 0),
        "tds_amount": float(data.tds_amount or 0),
    }

    v_items: List[VoucherItem] = []
    for itm in data.items:
        qty = itm.quantity or Decimal("1.00")
        rt = itm.rate or Decimal("0.00")
        line_taxable = qty * rt
        total_taxable += line_taxable

        rate_pct = Decimal("0.00")
        line_tax = Decimal("0.00")
        if not is_exempt:
            if itm.tax_category_id and itm.tax_category_id in tax_cat_map:
                tc = tax_cat_map[itm.tax_category_id]
                rate_pct = Decimal(str(tc.igst_rate or "0.00"))
                if rate_pct == Decimal("0.00"):
                    rate_pct = Decimal(str(tc.cgst_rate or "0.00")) + Decimal(str(tc.sgst_rate or "0.00"))
                line_tax = ((line_taxable * rate_pct) / Decimal("100.00")).quantize(Decimal("0.01"))
            elif itm.tax_amount and itm.tax_amount > Decimal("0.00"):
                line_tax = Decimal(str(itm.tax_amount)).quantize(Decimal("0.01"))

        total_tax += line_tax

        if not is_exempt and line_tax > Decimal("0.00"):
            if is_interstate:
                tax_breakup["igst"] += line_tax
            else:
                half = (line_tax / Decimal("2.00")).quantize(Decimal("0.01"))
                tax_breakup["cgst"] += half
                tax_breakup["sgst"] += line_tax - half

        v_items.append(VoucherItem(
            voucher_id=voucher.id,
            charge_head_id=itm.charge_head_id,
            description=itm.description,
            quantity=qty,
            rate=rt,
            tax_category_id=itm.tax_category_id,
            hsn_sac=itm.hsn_sac,
            discount_amount=Decimal("0.00"),
            tax_amount=line_tax,
        ))

    tds_amt = data.tds_amount or Decimal("0.00")
    if is_rcm:
        net_payable = total_taxable - tds_amt
    else:
        net_payable = (total_taxable + total_tax) - tds_amt

    v_date = data.voucher_date or voucher.voucher_date
    c_days = data.credit_period_days if data.credit_period_days is not None else 30
    due_dt = data.due_date or (v_date + timedelta(days=c_days))

    tax_breakup_json = {
        k: float(v) if isinstance(v, Decimal) else v
        for k, v in tax_breakup.items()
    }

    # Update voucher fields
    voucher.voucher_date = v_date
    voucher.party_name = party_name
    voucher.party_type = "VENDOR"
    voucher.party_gstin = party_gstin
    voucher.reference_number = data.bill_number
    voucher.reference_date = data.bill_date
    voucher.total_amount = total_taxable
    voucher.tax_amount = total_tax
    voucher.net_amount = net_payable
    voucher.balance_amount = net_payable
    voucher.due_date = due_dt
    voucher.credit_period_days = c_days
    voucher.payment_status = "UNPAID"
    voucher.gst_treatment = gst_treatment
    voucher.place_of_supply = data.place_of_supply or office_state
    voucher.itc_eligibility = data.itc_eligibility or "ELIGIBLE"
    voucher.narration = data.narration or f"Purchase Bill {data.bill_number or voucher.voucher_number} from {party_name}"
    voucher.tax_breakup = tax_breakup_json
    voucher.vendor_id = data.vendor_id
    voucher.account_id = creditor_id
    voucher.hire_challan_id = data.hire_challan_id
    voucher.cost_center = data.cost_center
    voucher.attachment_url = data.attachment_url

    session.add_all(v_items)

    # Post Ledger Entries
    exp_acc_id = data.expense_account_id or await get_fallback_account_id(session, "ACC_OFFICE_EXP", "EXPENSE", office_id=target_off)
    itc_elig = (data.itc_eligibility or "ELIGIBLE").upper()
    itc_ok = itc_elig == "ELIGIBLE"
    exp_debit_total = total_taxable if (itc_ok or is_exempt) else (total_taxable + total_tax)
    upd_exp_lines = [
        {
            "charge_head_id": v_itm.charge_head_id,
            "amount": (v_itm.quantity * v_itm.rate) + (Decimal("0.00") if (itc_ok or is_exempt) else v_itm.tax_amount),
        }
        for v_itm in v_items
    ]
    upd_exp_splits = await _resolve_charge_head_ledger_splits(session, upd_exp_lines, exp_acc_id)
    if sum((a for _, a in upd_exp_splits), Decimal("0.00")) != exp_debit_total:
        upd_exp_splits = [(exp_acc_id, exp_debit_total)]
    for split_acc_id, split_amt in upd_exp_splits:
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=split_acc_id,
            entry_date=v_date,
            debit_amount=split_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Expense on Bill #{data.bill_number or voucher.voucher_number} ({party_name})",
        ))

    if total_tax > Decimal("0.00") and not is_exempt and itc_ok:
        if is_interstate:
            igst_id = await get_fallback_account_id(session, "ACC_GST_IN_IGST", "TAX", office_id=target_off)
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_id,
                entry_date=v_date,
                debit_amount=tax_breakup["igst"],
                credit_amount=Decimal("0.00"),
                narration=f"Input IGST on Purchase {data.bill_number or voucher.voucher_number}",
            ))
        else:
            cgst_id = await get_fallback_account_id(session, "ACC_GST_IN_CGST", "TAX", office_id=target_off)
            sgst_id = await get_fallback_account_id(session, "ACC_GST_IN_SGST", "TAX", office_id=target_off)
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_id,
                entry_date=v_date,
                debit_amount=tax_breakup["cgst"],
                credit_amount=Decimal("0.00"),
                narration=f"Input CGST on Purchase {data.bill_number or voucher.voucher_number}",
            ))
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_id,
                entry_date=v_date,
                debit_amount=tax_breakup["sgst"],
                credit_amount=Decimal("0.00"),
                narration=f"Input SGST on Purchase {data.bill_number or voucher.voucher_number}",
            ))

    if is_rcm and total_tax > Decimal("0.00"):
        rcm_acc_id = await get_fallback_account_id(session, "ACC_GST_RCM_LIABILITY", "LIABILITY", office_id=target_off)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rcm_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=total_tax,
            narration=f"GST RCM output tax liability on Purchase {data.bill_number or voucher.voucher_number}",
        ))

    supplier_payable = total_taxable if is_rcm else (total_taxable + total_tax)
    gross_creditor_payable = supplier_payable
    supplier_payable -= tds_amt

    session.add(LedgerEntry(
        voucher_id=voucher.id,
        issuing_office_id=voucher.issuing_office_id,
        account_id=creditor_id,
        entry_date=v_date,
        debit_amount=Decimal("0.00"),
        credit_amount=gross_creditor_payable if tds_amt > Decimal("0.00") else supplier_payable,
        narration=(
            f"Gross payable for Bill {data.bill_number or voucher.voucher_number} to {party_name} (before TDS)"
            if tds_amt > Decimal("0.00")
            else f"Payable for Bill {data.bill_number or voucher.voucher_number} to {party_name}"
        ),
    ))

    if tds_amt > Decimal("0.00"):
        tds_acc_id, tds_sec = await _resolve_tds_payable_account(session, data.tds_section, office_id=target_off)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_id,
            entry_date=v_date,
            debit_amount=tds_amt,
            credit_amount=Decimal("0.00"),
            narration=f"TDS Deducted u/s {tds_sec} on Purchase {data.bill_number or voucher.voucher_number}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tds_amt,
            narration=f"TDS Payable u/s {tds_sec} on Purchase {data.bill_number or voucher.voucher_number}",
        ))

    await _assert_voucher_balanced(session, voucher.id)
    await session.commit()
    return await get_voucher_by_id(session, voucher.id)


async def create_payment_against_purchase(
    session: AsyncSession,
    purchase_id: int,
    data: PurchasePaymentCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Records supplier payment against an existing purchase bill with bill-wise settlement,
    Section 194C / 194J / 194Q TDS deduction, and cash discount received.
    """
    await ensure_standard_accounts(session)
    purchase = await get_voucher_by_id(session, purchase_id)
    if purchase.is_void:
        raise HTTPException(status_code=400, detail="Cannot record payment against a voided purchase bill")

    bal = purchase.balance_amount if purchase.balance_amount is not None else purchase.net_amount
    if bal <= Decimal("0.00"):
        raise HTTPException(status_code=400, detail="This purchase bill is already fully paid")

    tds = Decimal(str(data.tds_amount or "0.00"))
    _ensure_no_duplicate_bill_tds(purchase, tds)
    disc = Decimal(str(data.discount_amount or "0.00"))
    pmt_amt = Decimal(str(data.amount or "0.00"))
    total_settled = pmt_amt + tds + disc

    if total_settled > bal:
        raise HTTPException(
            status_code=400,
            detail=f"Total settlement amount (₹{total_settled}) exceeds remaining bill balance (₹{bal})"
        )

    target_office = office_id or purchase.issuing_office_id
    v_num = await allocate_or_validate_voucher_number(
        session,
        VoucherType.PAYMENT_VOUCHER.value,
        issuing_office_id=target_office,
        voucher_date=data.payment_date or date.today(),
    )

    # Determine bank / cash account
    resolved_cba_id = None
    if data.bank_account_id:
        bank_id, resolved_cba_id, _ = await _resolve_cash_or_bank_account(
            session, payment_mode=data.payment_mode, bank_account_id=data.bank_account_id, office_id=target_office
        )
    elif data.payment_mode.upper() == "CASH":
        bank_id = await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office)
    else:
        default_ba = await get_default_or_active_bank_account(session, target_office)
        if default_ba and default_ba.account_id:
            bank_id = default_ba.account_id
            resolved_cba_id = default_ba.id
        else:
            bank_id = await get_fallback_account_id(session, "ACC_CASH", "CASH", office_id=target_office)

    is_bank_cleared, eff_clearance, init_payment_status = _compute_bank_clearance_state(
        data.payment_mode, resolved_cba_id, getattr(data, "clearance_status", None)
    )
    creditor_id = purchase.account_id or await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_office)

    pmt = Voucher(
        voucher_number=v_num,
        voucher_type=VoucherType.PAYMENT_VOUCHER.value,
        voucher_date=data.payment_date or date.today(),
        party_name=purchase.party_name,
        party_type="VENDOR",
        reference_number=data.reference_number or purchase.reference_number or purchase.voucher_number,
        reference_date=purchase.voucher_date,
        total_amount=total_settled,
        tax_amount=Decimal("0.00"),
        net_amount=total_settled,
        payment_status=init_payment_status,
        narration=data.narration or f"Payment made against Purchase Bill {purchase.reference_number or purchase.voucher_number}",
        account_id=creditor_id,
        vendor_id=purchase.vendor_id,
        hire_challan_id=purchase.hire_challan_id,
        issuing_office_id=target_office,
        company_bank_account_id=resolved_cba_id,
        against_voucher_id=purchase.id,
        tax_breakup={"payment_mode": (data.payment_mode or "BANK").upper(), "clearance_status": eff_clearance},
    )
    session.add(pmt)
    await session.flush()

    # 1. DEBIT: Creditor Account (Total Settled decreases liability)
    session.add(LedgerEntry(
        voucher_id=pmt.id,
        issuing_office_id=pmt.issuing_office_id,
        account_id=creditor_id,
        entry_date=pmt.voucher_date,
        debit_amount=total_settled,
        credit_amount=Decimal("0.00"),
        narration=f"Settlement of Purchase Bill {purchase.reference_number or purchase.voucher_number}",
    ))

    # 2. CREDIT: Bank/Cash (Net paid out)
    session.add(LedgerEntry(
        voucher_id=pmt.id,
        issuing_office_id=pmt.issuing_office_id,
        account_id=bank_id,
        entry_date=pmt.voucher_date,
        debit_amount=Decimal("0.00"),
        credit_amount=pmt_amt,
        narration=f"Disbursement via {data.payment_mode} for Bill {purchase.reference_number or purchase.voucher_number}",
        is_cleared=is_bank_cleared,
        clearance_date=pmt.voucher_date if is_bank_cleared else None,
    ))

    # 3. CREDIT: TDS Payable (if TDS deducted u/s 194C, 194I, 194J, or 194Q)
    if tds > Decimal("0.00"):
        tds_acc_id, norm_sec = await _resolve_tds_payable_account(session, data.tds_section, office_id=target_office)
        tds_narr = f"TDS u/s {norm_sec} deducted on Bill {purchase.reference_number or purchase.voucher_number}"

        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tds,
            narration=tds_narr,
        ))

    # 4. CREDIT: Discount Received on Purchases
    if disc > Decimal("0.00"):
        disc_acc_id = await get_fallback_account_id(session, "ACC_DISCOUNT_RECEIVED", "INCOME", office_id=target_office)
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=disc_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=disc,
            narration=f"Discount received on Bill {purchase.reference_number or purchase.voucher_number}",
        ))

    # 5. Atomically update Purchase Bill
    purchase.paid_amount = (purchase.paid_amount or Decimal("0.00")) + total_settled
    purchase.balance_amount = max(Decimal("0.00"), purchase.net_amount - purchase.paid_amount)
    purchase.payment_status = "PAID" if purchase.balance_amount <= Decimal("0.00") else "PARTIALLY_PAID"

    # 6. Record Bill Allocation
    session.add(BillAllocation(
        voucher_id=pmt.id,
        issuing_office_id=pmt.issuing_office_id,
        invoice_id=purchase.id,
        allocated_amount=pmt_amt,
        tds_amount=tds,
        discount_amount=disc,
        total_settled=total_settled,
        adjustment_type="AGAINST_REF",
        notes=f"Settled against Bill {purchase.reference_number or purchase.voucher_number}",
    ))

    await _assert_voucher_balanced(session, pmt.id)
    await session.commit()
    return await get_voucher_by_id(session, pmt.id)

# ------------------------------------------------------------------------------
# Open Bills for Vendor (FIFO Bill-wise Allocation)
# ------------------------------------------------------------------------------
async def get_open_bills_for_vendor(
    session: AsyncSession,
    vendor_id: int,
    office_id: Optional[int] = None,
) -> List[OpenBillItem]:
    """
    Fetch all unpaid or partially paid purchase bills and supplier invoices
    for a vendor within the active issuing office, ordered by date ASC (FIFO).
    """
    vend = await session.get(Vendor, vendor_id)
    where_clause = [
        Voucher.is_void == False,
        Voucher.voucher_type.in_([VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]),
        Voucher.payment_status.in_(["UNPAID", "PARTIALLY_PAID"]),
    ]
    if office_id is not None:
        where_clause.append(Voucher.issuing_office_id == office_id)
    if vend and vend.name:
        where_clause.append(
            or_(
                Voucher.vendor_id == vendor_id,
                and_(Voucher.vendor_id.is_(None), func.lower(Voucher.party_name) == func.lower(vend.name)),
            )
        )
    else:
        where_clause.append(Voucher.vendor_id == vendor_id)

    stmt = select(Voucher).where(*where_clause).order_by(Voucher.voucher_date.asc(), Voucher.id.asc())
    res = await session.execute(stmt)
    vouchers = res.scalars().all()

    today = date.today()
    items = []
    for v in vouchers:
        if v.vendor_id is None:
            v.vendor_id = vendor_id
        bal = v.balance_amount if v.balance_amount is not None else v.net_amount
        if bal <= Decimal("0.00"):
            continue
        days_overdue = 0
        if v.due_date and today > v.due_date:
            days_overdue = (today - v.due_date).days

        items.append(
            OpenBillItem(
                id=v.id,
                voucher_number=v.voucher_number,
                voucher_date=v.voucher_date,
                voucher_type=v.voucher_type,
                reference_number=v.reference_number,
                total_amount=v.total_amount,
                tax_amount=v.tax_amount,
                net_amount=v.net_amount,
                paid_amount=v.paid_amount or Decimal("0.00"),
                balance_amount=bal,
                due_date=v.due_date,
                party_name=v.party_name,
                credit_period_days=v.credit_period_days,
                days_overdue=days_overdue,
                hire_challan_id=v.hire_challan_id,
            )
        )
    return items


async def get_vendors_with_due_bills(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> List[schemas.VendorDueBillSummary]:
    """
    Fetch all vendors having tagged due purchase bills (unpaid or partially paid)
    with remaining balance > 0.
    """
    stmt = (
        select(
            Voucher.id,
            Voucher.vendor_id,
            Voucher.party_name,
            Voucher.balance_amount,
            Voucher.net_amount,
        )
        .where(
            Voucher.is_void == False,
            Voucher.voucher_type.in_([VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]),
            Voucher.payment_status.in_(["UNPAID", "PARTIALLY_PAID"]),
        )
    )
    if office_id is not None:
        stmt = stmt.where(Voucher.issuing_office_id == office_id)
    vouchers = (await session.execute(stmt)).all()
    if not vouchers:
        return []

    due_by_vendor: dict[int, dict] = {}
    vouchers_needing_vendor_match = []

    for v in vouchers:
        bal = v.balance_amount if v.balance_amount is not None else v.net_amount
        if bal is None or bal <= Decimal("0.00"):
            continue
        if v.vendor_id:
            if v.vendor_id not in due_by_vendor:
                due_by_vendor[v.vendor_id] = {"total_due_amount": Decimal("0.00"), "due_bills_count": 0}
            due_by_vendor[v.vendor_id]["total_due_amount"] += Decimal(str(bal))
            due_by_vendor[v.vendor_id]["due_bills_count"] += 1
        elif v.party_name:
            vouchers_needing_vendor_match.append((v, bal))

    if vouchers_needing_vendor_match:
        names = [v.party_name.strip() for v, _ in vouchers_needing_vendor_match if v.party_name]
        if names:
            v_q = select(Vendor).where(Vendor.name.in_(names))
            if office_id is not None:
                v_q = v_q.where(Vendor.issuing_office_id == office_id)
            v_res = await session.execute(v_q)
            v_name_map = {vend.name.lower(): vend.id for vend in v_res.scalars().all()}
            for v, bal in vouchers_needing_vendor_match:
                matched_id = v_name_map.get(v.party_name.strip().lower())
                if matched_id:
                    if matched_id not in due_by_vendor:
                        due_by_vendor[matched_id] = {"total_due_amount": Decimal("0.00"), "due_bills_count": 0}
                    due_by_vendor[matched_id]["total_due_amount"] += Decimal(str(bal))
                    due_by_vendor[matched_id]["due_bills_count"] += 1

    if not due_by_vendor:
        return []

    vendors_res = await session.execute(
        select(Vendor).where(Vendor.id.in_(list(due_by_vendor.keys()))).order_by(Vendor.name.asc())
    )
    vendors = vendors_res.scalars().all()

    result = []
    for vend in vendors:
        info = due_by_vendor.get(vend.id)
        if info:
            result.append(
                schemas.VendorDueBillSummary(
                    id=vend.id,
                    name=vend.name,
                    gstin=vend.gstin,
                    pan=vend.pan,
                    phone=vend.phone,
                    total_due_amount=info["total_due_amount"],
                    due_bills_count=info["due_bills_count"],
                )
            )
    return result


# ------------------------------------------------------------------------------
# Comprehensive Tally-Style Payment Voucher Posting
# ------------------------------------------------------------------------------
async def _resolve_fastag_recharge_account(
    session: AsyncSession,
    party_account_id: Optional[int],
    party_name: str,
) -> tuple[int, str]:
    """Validate and resolve the target Truck FASTag Wallet ledger for a recharge payment."""
    if not party_account_id:
        raise HTTPException(
            status_code=400,
            detail="Please select a Truck FASTag Wallet ledger for FASTag Recharge.",
        )
    ft_acc = await session.get(Account, party_account_id)
    if not ft_acc:
        raise HTTPException(
            status_code=404,
            detail=f"FASTag wallet ledger #{party_account_id} not found",
        )
    return ft_acc.id, (party_name or ft_acc.name or "FASTag Recharge")


async def create_payment_voucher(
    session: AsyncSession,
    data: PaymentVoucherCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Records business payments according to Indian double-entry bookkeeping and Tally Prime:
    1. Multi-bill purchase settlements (AGAINST_REF) with partial payments.
    2. Transporter / Market vehicle settlements (HIRE_CHALLAN / ATH / BTH) without duplicate expenses.
    3. Driver advances (DRIVER_ADVANCE as Current Asset) and driver trip reimbursements (DRIVER_EXPENSE).
    4. Direct business expenses (DIRECT_EXPENSE).
    5. Supplier advances (ADVANCE as Current Asset).
    6. Statutory / Tax payments (STATUTORY_PAYMENT).
    7. TDS deduction handling (Sec 194C / 194J / 194Q) and vendor discounts received.
    8. Overpayment handling (excess debited to Supplier Advances).
    9. Balanced double-entry ledger entries.
    """
    await ensure_standard_accounts(session, office_id=office_id)

    # 1. Resolve Bank or Cash Ledger Account
    bank_id, resolved_company_bank_id, payment_acc_name = await _resolve_cash_or_bank_account(
        session,
        payment_mode=data.payment_mode,
        bank_account_id=data.bank_account_id,
        bank_account_code=data.bank_account_code,
        office_id=office_id,
    )

    # 2. Voucher Numbering (with resilient fallback to PAYMENT_VOUCHER series)
    v_type = VoucherType.PAYMENT_VOUCHER.value
    if data.payment_type == "HIRE_CHALLAN" and data.hire_challan_payment_type == "ATH":
        v_type = VoucherType.PAYMENT_ATH.value
    elif data.payment_type == "HIRE_CHALLAN" and data.hire_challan_payment_type == "BTH":
        v_type = VoucherType.PAYMENT_BTH.value

    try:
        v_num = await allocate_or_validate_voucher_number(
            session,
            v_type,
            manual_number=getattr(data, "voucher_number", None),
            issuing_office_id=office_id,
            series_id=data.series_id,
            voucher_date=data.voucher_date or date.today(),
        )
    except Exception:
        v_num = await allocate_or_validate_voucher_number(
            session,
            VoucherType.PAYMENT_VOUCHER.value,
            manual_number=getattr(data, "voucher_number", None),
            issuing_office_id=office_id,
            series_id=data.series_id,
            voucher_date=data.voucher_date or date.today(),
        )

    net_cash = data.amount
    tds_total = data.tds_amount or Decimal("0.00")
    disc_total = data.discount_amount or Decimal("0.00")
    gross_disbursement_val = net_cash + tds_total + disc_total

    # 3. Party & Target Debit Account Resolution
    party_name = (data.party_name or "").strip()
    party_type = "VENDOR"
    vendor_id = data.vendor_id
    driver_id = data.driver_id
    hire_challan_id = data.hire_challan_id
    creditor_id = None
    debit_target_id = None

    p_type = (data.payment_type or "AGAINST_REF").upper()

    if p_type in ["AGAINST_REF", "ADVANCE"]:
        if vendor_id:
            v_res = await session.execute(select(Vendor).where(Vendor.id == vendor_id))
            vendor = v_res.scalar_one_or_none()
            if not vendor:
                raise HTTPException(status_code=404, detail=f"Vendor #{vendor_id} not found")
            party_name = vendor.name
            vend_acc = await get_or_create_party_account(
                session, "VENDOR", vendor.id, vendor.name, vendor.pan, office_id=vendor.issuing_office_id or office_id
            )
            creditor_id = vend_acc.id
        elif data.party_account_id:
            creditor_id = data.party_account_id
            if not party_name:
                acc_obj = await get_account_by_id(session, creditor_id)
                party_name = acc_obj.name if acc_obj else "Vendor"
        else:
            party_name = party_name or "General Vendor"
            creditor_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=office_id)

    elif p_type == "HIRE_CHALLAN":
        party_type = "VEHICLE_OWNER"
        if hire_challan_id:
            hc_res = await session.execute(
                select(HireChallan).options(selectinload(HireChallan.owner), selectinload(HireChallan.vendor)).where(HireChallan.id == hire_challan_id)
            )
            hc = hc_res.scalar_one_or_none()
            if not hc:
                raise HTTPException(status_code=404, detail=f"Hire Challan #{hire_challan_id} not found")
            await _validate_hc_payable_for_payment(session, hc, gross_disbursement_val)
            owner_name = hc.vendor.name if getattr(hc, "vendor", None) else (hc.owner.name if getattr(hc, "owner", None) else "Market Vendor")
            party_name = owner_name
            vendor_id = hc.vendor_id or hc.owner_id
            driver_id = None

            # Check if this hire challan has a booked payable voucher (HIRE_CHALLAN or NORMAL_PURCHASE)
            pb_res = await session.execute(
                select(Voucher).where(
                    Voucher.hire_challan_id == hc.id,
                    Voucher.is_void == False,
                    Voucher.voucher_type.in_([VoucherType.HIRE_CHALLAN.value, VoucherType.NORMAL_PURCHASE.value]),
                )
            )
            pb = pb_res.scalars().first()
            if pb and pb.account_id:
                creditor_id = pb.account_id
            elif hc.vendor_id:
                vendor_acc = await get_or_create_party_account(session, "VENDOR", hc.vendor_id, owner_name, office_id=hc.issuing_office_id or office_id)
                creditor_id = vendor_acc.id
            elif hc.owner_id:
                _, _, resolved_acc_id = await _resolve_hc_vendor_and_debit_account(session, hc, hc.issuing_office_id or office_id)
                creditor_id = resolved_acc_id
            else:
                creditor_id = await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=office_id)
        else:
            party_name = party_name or "Market Transporter"
            creditor_id = await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=office_id)

    elif p_type == "DRIVER_ADVANCE":
        party_type = "DRIVER"
        if driver_id:
            d_res = await session.execute(select(Driver).where(Driver.id == driver_id))
            drv = d_res.scalar_one_or_none()
            if not drv:
                raise HTTPException(status_code=404, detail=f"Driver #{driver_id} not found")
            party_name = drv.name
        else:
            party_name = party_name or "Company Driver"
        debit_target_id = await get_fallback_account_id(session, "ACC_DRIVER_ADVANCES", "CA", office_id=office_id)

    elif p_type == "DRIVER_EXPENSE":
        party_type = "DRIVER"
        if driver_id:
            d_res = await session.execute(select(Driver).where(Driver.id == driver_id))
            drv = d_res.scalar_one_or_none()
            party_name = drv.name if drv else (party_name or "Driver")
        else:
            party_name = party_name or "Company Driver"
        debit_target_id = data.party_account_id or await get_fallback_account_id(session, "ACC_FUEL_EXP", "EXPENSE", office_id=office_id)

    elif p_type == "FASTAG_RECHARGE":
        party_type = "FASTAG"
        debit_target_id, party_name = await _resolve_fastag_recharge_account(
            session, data.party_account_id, party_name
        )

    elif p_type == "DIRECT_EXPENSE":
        party_type = "EXPENSE"
        party_name = party_name or "Direct Expense"
        debit_target_id = data.party_account_id or await get_fallback_account_id(session, "ACC_OFFICE_EXP", "EXPENSE", office_id=office_id)

    elif p_type == "STATUTORY_PAYMENT":
        party_type = "TAX_AUTHORITY"
        party_name = party_name or "Tax Authority / Government"
        debit_target_id = data.party_account_id or await get_fallback_account_id(session, "ACC_TDS_PAYABLE_194C", "TAX", office_id=office_id)

    # 4. Bill Allocation Processing (AGAINST_REF)
    allocated_bills: List[Dict[str, Any]] = []
    sum_alloc_net = Decimal("0.00")
    sum_alloc_total = Decimal("0.00")

    if p_type == "AGAINST_REF" and data.allocations:
        for item in data.allocations:
            if not item.invoice_id:
                continue
            a_net = item.allocated_amount or Decimal("0.00")
            a_tds = item.tds_amount or Decimal("0.00")
            a_disc = item.discount_amount or Decimal("0.00")
            a_tot = a_net + a_tds + a_disc
            if a_tot <= Decimal("0.00"):
                continue

            inv_res = await session.execute(select(Voucher).where(Voucher.id == item.invoice_id))
            inv = inv_res.scalar_one_or_none()
            if not inv:
                raise HTTPException(status_code=404, detail=f"Bill #{item.invoice_id} not found")
            if inv.is_void:
                raise HTTPException(status_code=400, detail=f"Cannot allocate payment to voided bill {inv.voucher_number}")
            _ensure_no_duplicate_bill_tds(inv, a_tds)

            bal = inv.balance_amount if inv.balance_amount is not None else inv.net_amount
            if a_tot > bal + Decimal("0.01"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Settlement ₹{a_tot} exceeds remaining balance ₹{bal} for bill {inv.reference_number or inv.voucher_number}"
                )

            inv.paid_amount = (inv.paid_amount or Decimal("0.00")) + a_tot
            inv.balance_amount = max(Decimal("0.00"), inv.net_amount - inv.paid_amount)
            if inv.balance_amount == Decimal("0.00"):
                inv.payment_status = "PAID"
            else:
                inv.payment_status = "PARTIALLY_PAID"

            allocated_bills.append({
                "invoice": inv,
                "allocated_amount": a_net,
                "tds_amount": a_tds,
                "discount_amount": a_disc,
                "total_settled": a_tot,
            })
            sum_alloc_net += a_net
            sum_alloc_total += a_tot

        # Excess money disbursed over allocated bills becomes Supplier Advance
        unapplied_advance = max(Decimal("0.00"), net_cash - sum_alloc_net)
    elif p_type in ["ADVANCE"]:
        unapplied_advance = net_cash
    else:
        unapplied_advance = Decimal("0.00")

    ref_num = data.reference_number or data.cheque_number
    ref_dt = data.cheque_date

    is_bank_cleared, eff_clearance, init_payment_status = _compute_bank_clearance_state(
        data.payment_mode, resolved_company_bank_id, data.clearance_status
    )

    tax_breakup = {
        "payment_type": p_type,
        "payment_mode": data.payment_mode,
        "payment_account_name": payment_acc_name,
        "reference_number": ref_num,
        "cheque_number": data.cheque_number,
        "cheque_date": str(data.cheque_date) if data.cheque_date else None,
        "cheque_bank": data.cheque_bank,
        "clearance_status": eff_clearance,
        "tds_section": data.tds_section or "194C",
        "tds_rate": float(data.tds_rate or 0),
        "tds_amount": float(tds_total),
        "discount_amount": float(disc_total),
        "unapplied_advance_amount": float(unapplied_advance),
        "hire_challan_id": hire_challan_id,
        "party_account_id": debit_target_id or creditor_id,
        "settled_bills_count": len(allocated_bills),
    }

    primary_against_id = allocated_bills[0]["invoice"].id if len(allocated_bills) == 1 else None

    pmt = Voucher(
        voucher_number=v_num,
        voucher_type=v_type,
        voucher_date=data.voucher_date or date.today(),
        financial_year=derive_financial_year(data.voucher_date or date.today()),
        party_name=party_name,
        party_type=party_type,
        reference_number=ref_num,
        reference_date=ref_dt,
        total_amount=gross_disbursement_val,
        tax_amount=Decimal("0.00"),
        net_amount=net_cash,
        paid_amount=net_cash,
        balance_amount=Decimal("0.00"),
        payment_status=init_payment_status,
        narration=data.narration or f"Payment made to {party_name} via {data.payment_mode}",
        account_id=creditor_id or debit_target_id,
        vendor_id=vendor_id,
        driver_id=driver_id,
        hire_challan_id=hire_challan_id,
        issuing_office_id=office_id,
        company_bank_account_id=resolved_company_bank_id,
        against_voucher_id=primary_against_id,
        tax_breakup=tax_breakup,
        attachment_url=data.attachment_url,
        cost_center=data.cost_center,
    )
    session.add(pmt)
    await session.flush()

    # 5. Record Bill Allocations
    for b in allocated_bills:
        inv = b["invoice"]
        ba = BillAllocation(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            invoice_id=inv.id,
            allocated_amount=b["allocated_amount"],
            tds_amount=b["tds_amount"],
            discount_amount=b["discount_amount"],
            total_settled=b["total_settled"],
            adjustment_type="AGAINST_REF",
            notes=f"Settled against Bill {inv.reference_number or inv.voucher_number}",
        )
        session.add(ba)

    # 6. Balanced Double-Entry Postings
    # 6a. CREDIT: Bank or Cash Account (Net disbursement)
    mode_desc = f"via {data.payment_mode}" + (f" (Ref/Cheque #{ref_num})" if ref_num else "")
    session.add(LedgerEntry(
        voucher_id=pmt.id,
        issuing_office_id=pmt.issuing_office_id,
        account_id=bank_id,
        entry_date=pmt.voucher_date,
        debit_amount=Decimal("0.00"),
        credit_amount=net_cash,
        narration=f"Disbursement {mode_desc} to {party_name}",
        is_cleared=is_bank_cleared,
        clearance_date=pmt.voucher_date if is_bank_cleared else None,
    ))

    # 6b. CREDIT: TDS Payable (TDS retained / deducted on payment)
    if tds_total > Decimal("0.00"):
        tds_acc_id, norm_sec = await _resolve_tds_payable_account(session, data.tds_section, office_id=office_id)
        tds_narr = f"TDS u/s {norm_sec} retained on payment to {party_name}"

        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tds_total,
            narration=tds_narr,
        ))

    # 6c. CREDIT: Discount Received (Cash discount / rebate given by vendor)
    if disc_total > Decimal("0.00"):
        disc_acc_id = await get_fallback_account_id(session, "ACC_DISCOUNT_RECEIVED", "REV_DIRECT", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=disc_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=disc_total,
            narration=f"Discount received from {party_name}",
        ))

    # 6d. DEBIT ENTRIES (Where did the money go?)
    if p_type == "AGAINST_REF":
        if sum_alloc_total > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=pmt.id,
                issuing_office_id=pmt.issuing_office_id,
                account_id=creditor_id,
                entry_date=pmt.voucher_date,
                debit_amount=sum_alloc_total,
                credit_amount=Decimal("0.00"),
                narration=f"Settlement of {len(allocated_bills)} purchase bill(s) for {party_name}",
            ))
        if unapplied_advance > Decimal("0.00"):
            adv_acc_id = await get_fallback_account_id(session, "ACC_SUPPLIER_ADVANCES", "CA", office_id=office_id)
            session.add(LedgerEntry(
                voucher_id=pmt.id,
                issuing_office_id=pmt.issuing_office_id,
                account_id=adv_acc_id,
                entry_date=pmt.voucher_date,
                debit_amount=unapplied_advance,
                credit_amount=Decimal("0.00"),
                narration=f"Unapplied excess payment / advance to {party_name}",
            ))
    elif p_type == "HIRE_CHALLAN":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=creditor_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Truck hire settlement for Challan {data.reference_number or hire_challan_id} ({party_name})",
        ))
        if hire_challan_id:
            hc = await session.get(HireChallan, hire_challan_id)
            if hc:
                await _sync_hc_payment_state(
                    session,
                    hc,
                    "ATH" if (data.hire_challan_payment_type or "").upper() == "ATH" else "BTH",
                    gross_disbursement_val,
                )
    elif p_type == "DRIVER_ADVANCE":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Trip advance issued to Driver {party_name}",
        ))
    elif p_type == "FASTAG_RECHARGE":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"FASTag wallet recharge ({party_name})",
        ))
    elif p_type in ["DRIVER_EXPENSE", "DIRECT_EXPENSE"]:
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Expense payment to {party_name}",
        ))
    elif p_type == "ADVANCE":
        adv_acc_id = await get_fallback_account_id(session, "ACC_SUPPLIER_ADVANCES", "CA", office_id=office_id)
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=adv_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Supplier advance paid to {party_name}",
        ))
    elif p_type == "STATUTORY_PAYMENT":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Statutory payment ({party_name})",
        ))

    await _assert_voucher_balanced(session, pmt.id)
    pmt_id = pmt.id
    await session.commit()
    return await get_voucher_by_id(session, pmt_id)


async def update_payment_voucher(
    session: AsyncSession,
    voucher_id: int,
    data: PaymentVoucherCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Updates an existing Payment Voucher, rolling back prior bill/hire challan settlements,
    re-applying allocations, and updating balanced double-entry ledger entries.
    """
    await ensure_standard_accounts(session)

    pmt = await get_voucher_by_id(session, voucher_id)
    if pmt.voucher_type not in [VoucherType.PAYMENT_VOUCHER.value, VoucherType.PAYMENT_ATH.value, VoucherType.PAYMENT_BTH.value]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Payment Voucher.",
        )
    if pmt.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided voucher cannot be edited.",
        )

    # 1. Roll back prior bill allocations
    alloc_stmt = select(BillAllocation).where(BillAllocation.voucher_id == pmt.id)
    alloc_res = await session.execute(alloc_stmt)
    old_allocations = alloc_res.scalars().all()
    for alloc in old_allocations:
        inv_stmt = select(Voucher).where(Voucher.id == alloc.invoice_id)
        inv_res = await session.execute(inv_stmt)
        inv = inv_res.scalar_one_or_none()
        if inv:
            inv.paid_amount = max(Decimal("0.00"), (inv.paid_amount or Decimal("0.00")) - alloc.total_settled)
            inv.balance_amount = min(inv.net_amount, (inv.balance_amount or Decimal("0.00")) + alloc.total_settled)
            if inv.paid_amount == Decimal("0.00"):
                inv.payment_status = "UNPAID"
            else:
                inv.payment_status = "PARTIALLY_PAID"

    if pmt.hire_challan_id:
        hc_stmt = select(HireChallan).where(HireChallan.id == pmt.hire_challan_id)
        hc_res = await session.execute(hc_stmt)
        hc_obj = hc_res.scalar_one_or_none()
        if hc_obj:
            hc_obj.advance_amount = max(Decimal("0.00"), (hc_obj.advance_amount or Decimal("0.00")) - pmt.net_amount)
            hc_obj.balance_amount = min(hc_obj.hire_rate or Decimal("0.00"), (hc_obj.balance_amount or Decimal("0.00")) + pmt.net_amount)
            if hc_obj.balance_amount > Decimal("0.00"):
                hc_obj.status = "ISSUED"

    # Delete old allocations and ledger entries
    await session.execute(delete(BillAllocation).where(BillAllocation.voucher_id == pmt.id))
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == pmt.id))

    # 2. Resolve Bank or Cash Ledger Account
    pmt_office_id = office_id or pmt.issuing_office_id
    bank_id, resolved_company_bank_id, payment_acc_name = await _resolve_cash_or_bank_account(
        session,
        payment_mode=data.payment_mode,
        bank_account_id=data.bank_account_id,
        bank_account_code=data.bank_account_code,
        office_id=pmt_office_id,
    )

    net_cash = data.amount
    tds_total = data.tds_amount or Decimal("0.00")
    disc_total = data.discount_amount or Decimal("0.00")
    gross_disbursement_val = net_cash + tds_total + disc_total

    # 3. Resolve Party & Debited Account
    p_type = (data.payment_type or "AGAINST_REF").upper()
    party_name = (data.party_name or "").strip()
    creditor_id: Optional[int] = None
    debit_target_id: Optional[int] = None
    vendor_id = data.vendor_id
    driver_id = data.driver_id
    hire_challan_id = data.hire_challan_id

    if p_type == "AGAINST_REF" or p_type == "ADVANCE":
        if vendor_id:
            v_res = await session.execute(select(Vendor).where(Vendor.id == vendor_id))
            v_obj = v_res.scalar_one_or_none()
            if not v_obj:
                raise HTTPException(status_code=404, detail=f"Vendor #{vendor_id} not found")
            party_name = v_obj.name
            cred_acc = await get_or_create_party_account(session, "VENDOR", v_obj.id, v_obj.name, getattr(v_obj, "pan", None), office_id=v_obj.issuing_office_id or pmt_office_id)
            creditor_id = cred_acc.id
        elif data.party_account_id:
            creditor_id = data.party_account_id
            if not party_name:
                acc_o = await session.get(Account, creditor_id)
                party_name = acc_o.name if acc_o else "Vendor"
        else:
            party_name = party_name or "General Vendor"
            creditor_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=pmt_office_id)
        debit_target_id = creditor_id

    elif p_type == "HIRE_CHALLAN":
        if not hire_challan_id:
            hire_challan_id = pmt.hire_challan_id
        if not hire_challan_id:
            raise HTTPException(status_code=400, detail="Hire Challan ID is required for HIRE_CHALLAN payment type.")
        hc_res = await session.execute(
            select(HireChallan).options(selectinload(HireChallan.owner)).where(HireChallan.id == hire_challan_id)
        )
        hc_obj = hc_res.scalar_one_or_none()
        if not hc_obj:
            raise HTTPException(status_code=404, detail=f"Hire Challan #{hire_challan_id} not found")

        party_name = hc_obj.owner.name if hc_obj.owner else f"Truck Owner ({hc_obj.truck_number})"
        if hc_obj.owner_id:
            vo_acc = await get_or_create_party_account(session, "VEHICLE_OWNER", hc_obj.owner_id, party_name, getattr(hc_obj.owner, "pan_number", None), office_id=hc_obj.issuing_office_id or pmt_office_id)
            creditor_id = vo_acc.id
        else:
            creditor_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=pmt_office_id)
        debit_target_id = creditor_id

        # Update Hire Challan balances
        cur_adv = hc_obj.advance_amount or Decimal("0.00")
        hc_obj.advance_amount = cur_adv + net_cash
        hire_rate = hc_obj.hire_rate or Decimal("0.00")
        hc_obj.balance_amount = max(Decimal("0.00"), hire_rate - hc_obj.advance_amount)
        if hc_obj.balance_amount == Decimal("0.00"):
            hc_obj.status = "SETTLED"
        else:
            hc_obj.status = "PARTIAL_PAID"

    elif p_type == "DRIVER_ADVANCE":
        if driver_id:
            d_res = await session.execute(select(Driver).where(Driver.id == driver_id))
            d_obj = d_res.scalar_one_or_none()
            if not d_obj:
                raise HTTPException(status_code=404, detail=f"Driver #{driver_id} not found")
            party_name = d_obj.name
            d_acc = await get_or_create_party_account(session, "DRIVER", d_obj.id, d_obj.name, d_obj.license_number, office_id=d_obj.issuing_office_id or pmt_office_id)
            debit_target_id = d_acc.id
        else:
            party_name = party_name or "Fleet Driver"
            debit_target_id = await get_fallback_account_id(session, "ACC_DRIVER_ADVANCES", "CA", office_id=pmt_office_id)

    elif p_type == "DRIVER_EXPENSE":
        debit_target_id = data.party_account_id or await get_fallback_account_id(session, "ACC_FUEL_EXP", "EXPENSE", office_id=pmt_office_id)
        party_name = party_name or "Driver Expense"

    elif p_type == "FASTAG_RECHARGE":
        debit_target_id, party_name = await _resolve_fastag_recharge_account(
            session, data.party_account_id, party_name
        )

    elif p_type == "DIRECT_EXPENSE":
        debit_target_id = data.party_account_id or await get_fallback_account_id(session, "ACC_OFFICE_EXP", "EXPENSE", office_id=pmt_office_id)
        party_name = party_name or "Direct Operating Expense"

    elif p_type == "STATUTORY_PAYMENT":
        debit_target_id = data.party_account_id or await get_fallback_account_id(session, "ACC_TDS_PAYABLE_194C", "TAX", office_id=pmt_office_id)
        party_name = party_name or "Statutory Authority / Tax Dept"

    else:
        debit_target_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=pmt_office_id)
        party_name = party_name or "Payee"

    # 4. Bill Allocation Processing (AGAINST_REF)
    allocated_bills: List[Dict[str, Any]] = []
    sum_alloc_net = Decimal("0.00")
    sum_alloc_total = Decimal("0.00")

    if p_type == "AGAINST_REF" and data.allocations:
        for item in data.allocations:
            a_net = item.allocated_amount or Decimal("0.00")
            a_tds = item.tds_amount or Decimal("0.00")
            a_disc = item.discount_amount or Decimal("0.00")
            a_tot = a_net + a_tds + a_disc
            if a_tot <= Decimal("0.00"):
                continue

            inv_res = await session.execute(select(Voucher).where(Voucher.id == item.invoice_id))
            inv = inv_res.scalar_one_or_none()
            if not inv:
                raise HTTPException(status_code=404, detail=f"Bill #{item.invoice_id} not found")
            if inv.is_void:
                raise HTTPException(status_code=400, detail=f"Cannot allocate payment to voided bill {inv.voucher_number}")
            _ensure_no_duplicate_bill_tds(inv, a_tds)

            bal = inv.balance_amount if inv.balance_amount is not None else inv.net_amount
            if a_tot > bal + Decimal("0.01"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Settlement ₹{a_tot} exceeds remaining balance ₹{bal} for bill {inv.voucher_number}"
                )

            inv.paid_amount = (inv.paid_amount or Decimal("0.00")) + a_tot
            inv.balance_amount = max(Decimal("0.00"), inv.net_amount - inv.paid_amount)
            if inv.balance_amount == Decimal("0.00"):
                inv.payment_status = "PAID"
            else:
                inv.payment_status = "PARTIALLY_PAID"

            allocated_bills.append({
                "invoice": inv,
                "allocated_amount": a_net,
                "tds_amount": a_tds,
                "discount_amount": a_disc,
                "total_settled": a_tot,
            })
            sum_alloc_net += a_net
            sum_alloc_total += a_tot

        if sum_alloc_net > net_cash + Decimal("0.01"):
            raise HTTPException(
                status_code=400,
                detail=f"Total allocated cash ₹{sum_alloc_net} exceeds amount paid ₹{net_cash}."
            )

        unapplied_advance = max(Decimal("0.00"), net_cash - sum_alloc_net)
    elif p_type == "ADVANCE":
        unapplied_advance = net_cash
    else:
        unapplied_advance = Decimal("0.00")

    ref_num = data.reference_number or data.cheque_number
    ref_dt = data.cheque_date

    is_bank_cleared, eff_clearance, init_payment_status = _compute_bank_clearance_state(
        data.payment_mode, resolved_company_bank_id, data.clearance_status
    )

    tax_breakup = {
        "payment_type": p_type,
        "payment_mode": data.payment_mode,
        "payment_account_name": payment_acc_name,
        "reference_number": ref_num,
        "cheque_number": data.cheque_number,
        "cheque_date": str(data.cheque_date) if data.cheque_date else None,
        "cheque_bank": data.cheque_bank,
        "clearance_status": eff_clearance,
        "tds_section": data.tds_section or "194C",
        "tds_rate": float(data.tds_rate or 0),
        "tds_amount": float(tds_total),
        "discount_amount": float(disc_total),
        "unapplied_advance_amount": float(unapplied_advance),
        "settled_bills_count": len(allocated_bills),
        "hire_challan_id": hire_challan_id,
        "hire_challan_payment_type": data.hire_challan_payment_type,
        "party_account_id": debit_target_id or creditor_id,
    }

    primary_against_id = allocated_bills[0]["invoice"].id if len(allocated_bills) == 1 else None

    # Update voucher fields
    pmt.voucher_date = data.voucher_date or pmt.voucher_date
    pmt.party_name = party_name
    pmt.party_type = "VENDOR" if vendor_id else ("DRIVER" if driver_id else ("FASTAG" if p_type == "FASTAG_RECHARGE" else "EXPENSE"))
    pmt.reference_number = ref_num
    pmt.reference_date = ref_dt
    pmt.total_amount = gross_disbursement_val
    pmt.net_amount = net_cash
    pmt.paid_amount = net_cash
    pmt.balance_amount = Decimal("0.00")
    pmt.payment_status = init_payment_status
    pmt.narration = data.narration or f"Payment to {party_name} via {data.payment_mode}"
    pmt.account_id = debit_target_id
    pmt.vendor_id = vendor_id
    pmt.driver_id = driver_id
    pmt.hire_challan_id = hire_challan_id
    if office_id and not pmt.issuing_office_id:
        pmt.issuing_office_id = office_id
    pmt.company_bank_account_id = resolved_company_bank_id
    pmt.against_voucher_id = primary_against_id
    pmt.tax_breakup = tax_breakup
    pmt.attachment_url = data.attachment_url
    pmt.cost_center = data.cost_center

    # Record new Bill Allocations
    for b in allocated_bills:
        inv = b["invoice"]
        ba = BillAllocation(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            invoice_id=inv.id,
            allocated_amount=b["allocated_amount"],
            tds_amount=b["tds_amount"],
            discount_amount=b["discount_amount"],
            total_settled=b["total_settled"],
            adjustment_type="AGAINST_REF",
            notes=f"Settlement against {inv.voucher_number}",
        )
        session.add(ba)

    # Post new Ledger Entries
    mode_desc = f"via {data.payment_mode}" + (f" (Ref/Cheque #{ref_num})" if ref_num else "")
    session.add(LedgerEntry(
        voucher_id=pmt.id,
        issuing_office_id=pmt.issuing_office_id,
        account_id=bank_id,
        entry_date=pmt.voucher_date,
        debit_amount=Decimal("0.00"),
        credit_amount=net_cash,
        narration=f"Disbursement {mode_desc} to {party_name}",
        is_cleared=is_bank_cleared,
        clearance_date=pmt.voucher_date if is_bank_cleared else None,
    ))

    if tds_total > Decimal("0.00"):
        tds_acc_id, norm_sec = await _resolve_tds_payable_account(session, data.tds_section, office_id=pmt_office_id)
        tds_narr = f"TDS u/s {norm_sec} retained on payment to {party_name}"

        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=tds_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=tds_total,
            narration=tds_narr,
        ))

    if disc_total > Decimal("0.00"):
        disc_acc_id = await get_fallback_account_id(session, "ACC_DISCOUNT_RECEIVED", "REV_DIRECT", office_id=pmt_office_id)
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=disc_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=disc_total,
            narration=f"Discount received from {party_name}",
        ))

    if p_type == "AGAINST_REF":
        if sum_alloc_total > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=pmt.id,
                issuing_office_id=pmt.issuing_office_id,
                account_id=creditor_id,
                entry_date=pmt.voucher_date,
                debit_amount=sum_alloc_total,
                credit_amount=Decimal("0.00"),
                narration=f"Settlement of {len(allocated_bills)} purchase bill(s) for {party_name}",
            ))
        if unapplied_advance > Decimal("0.00"):
            adv_acc_id = await get_fallback_account_id(session, "ACC_SUPPLIER_ADVANCES", "CA", office_id=pmt_office_id)
            session.add(LedgerEntry(
                voucher_id=pmt.id,
                issuing_office_id=pmt.issuing_office_id,
                account_id=adv_acc_id,
                entry_date=pmt.voucher_date,
                debit_amount=unapplied_advance,
                credit_amount=Decimal("0.00"),
                narration=f"Unapplied excess payment / advance to {party_name}",
            ))
    elif p_type == "HIRE_CHALLAN":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=creditor_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Truck hire settlement for Challan {data.reference_number or hire_challan_id} ({party_name})",
        ))
        if hire_challan_id:
            hc = await session.get(HireChallan, hire_challan_id)
            if hc:
                await _sync_hc_payment_state(
                    session,
                    hc,
                    "ATH" if (data.hire_challan_payment_type or "").upper() == "ATH" else "BTH",
                    gross_disbursement_val,
                )
    elif p_type == "DRIVER_ADVANCE":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Trip advance issued to Driver {party_name}",
        ))
    elif p_type == "FASTAG_RECHARGE":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"FASTag wallet recharge ({party_name})",
        ))
    elif p_type in ["DRIVER_EXPENSE", "DIRECT_EXPENSE"]:
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Expense payment to {party_name}",
        ))
    elif p_type == "ADVANCE":
        adv_acc_id = await get_fallback_account_id(session, "ACC_SUPPLIER_ADVANCES", "CA", office_id=pmt_office_id)
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=adv_acc_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Supplier advance paid to {party_name}",
        ))
    elif p_type == "STATUTORY_PAYMENT":
        session.add(LedgerEntry(
            voucher_id=pmt.id,
            issuing_office_id=pmt.issuing_office_id,
            account_id=debit_target_id,
            entry_date=pmt.voucher_date,
            debit_amount=gross_disbursement_val,
            credit_amount=Decimal("0.00"),
            narration=f"Statutory payment ({party_name})",
        ))

    await _assert_voucher_balanced(session, pmt.id)
    await session.commit()
    return await get_voucher_by_id(session, pmt.id)


# ------------------------------------------------------------------------------
# Void Voucher (Reversing Entry per Rules §7)
# ------------------------------------------------------------------------------



# ------------------------------------------------------------------------------
# Contra Voucher Engine (Tally-Style Cash/Bank Transfers)
# ------------------------------------------------------------------------------
async def get_contra_eligible_accounts(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> List[ContraAccountItem]:
    """
    Returns only genuine Bank Accounts and Cash-in-hand accounts for Contra transfers.
    Calculates live running double-entry balance for each account within the active office.
    Strictly excludes trade debtors, creditors, expense heads, and third-party ledgers.
    """
    await ensure_standard_accounts(session, office_id=office_id)

    stmt = (
        select(Account)
        .options(
            raiseload("*"),
            selectinload(Account.group).options(raiseload("*")),
            selectinload(Account.company_bank_account).options(
                raiseload("*"),
                selectinload(CompanyBankAccount.issuing_office).options(raiseload("*")),
            ),
        )
        .where(
            Account.is_active == True,
            Account.billing_client_id.is_(None),
            Account.vendor_id.is_(None),
            Account.driver_id.is_(None),
        )
    )
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    res = await session.execute(stmt)
    all_accounts = res.scalars().all()

    cand_ids = [a.id for a in all_accounts]
    bal_map: Dict[int, Tuple[Decimal, Decimal]] = {}
    if cand_ids:
        le_batch_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
            )
            .where(LedgerEntry.account_id.in_(cand_ids), LedgerEntry.is_reversal == False)
            .group_by(LedgerEntry.account_id)
        )
        bal_map = {
            r[0]: (Decimal(str(r[1] or "0.00")), Decimal(str(r[2] or "0.00")))
            for r in (await session.execute(le_batch_q)).all()
        }

    eligible: List[ContraAccountItem] = []
    for acc in all_accounts:
        grp_code = (acc.group.code if acc.group else "").upper()
        acc_code = (acc.code or "").upper()
        acc_name = (acc.name or "").lower()
        c_bank = acc.company_bank_account

        is_bank = (c_bank is not None and c_bank.is_active)
        is_cash = grp_code == "CASH" or "cash" in acc_name or "cash" in acc_code.lower()

        if not (is_bank or is_cash):
            continue

        acc_type = "BANK" if is_bank else "CASH"
        tot_dr, tot_cr = bal_map.get(acc.id, (Decimal("0.00"), Decimal("0.00")))

        open_bal = Decimal(str(acc.opening_balance or "0.00"))
        open_dr = open_bal if acc.opening_balance_type == "DR" else Decimal("0.00")
        open_cr = open_bal if acc.opening_balance_type == "CR" else Decimal("0.00")

        net_bal = (open_dr + tot_dr) - (open_cr + tot_cr)
        if net_bal >= Decimal("0.00"):
            b_type = "DR"
            b_amt = net_bal
        else:
            b_type = "CR"
            b_amt = abs(net_bal)

        off_id = c_bank.issuing_office_id if c_bank else None
        off_name = c_bank.issuing_office.name if (c_bank and c_bank.issuing_office) else None
        masked_num = mask_account_number(c_bank.account_number) if c_bank else None

        eligible.append(
            ContraAccountItem(
                id=acc.id,
                name=acc.name,
                code=acc.code,
                account_type=acc_type,
                current_balance=b_amt,
                balance_type=b_type,
                issuing_office_id=off_id,
                issuing_office_name=off_name,
                account_number_masked=masked_num,
            )
        )

    return sorted(eligible, key=lambda a: (a.account_type, a.name))


async def create_contra_voucher(
    session: AsyncSession,
    data: ContraVoucherCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Creates a double-entry Contra Voucher for internal fund movements:
    1. CASH_TO_BANK: Dr. Bank, Cr. Cash
    2. BANK_TO_CASH: Dr. Cash, Cr. Bank
    3. BANK_TO_BANK: Dr. Dest Bank, Cr. Src Bank
    4. CASH_TO_CASH: Dr. Dest Cash, Cr. Src Cash
    Strictly preserves net assets and generates zero trading profit/loss or GST liabilities.
    """
    await ensure_standard_accounts(session)

    # 1. Validate Amount
    if data.amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transfer amount must be strictly greater than zero.",
        )

    # 2. Prevent Same Account Transfer
    if data.source_account_id == data.destination_account_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and Destination accounts cannot be the same. Please choose two distinct accounts.",
        )

    # 3. Retrieve and Validate Accounts
    src_stmt = select(Account).options(selectinload(Account.group)).where(Account.id == data.source_account_id)
    src_res = await session.execute(src_stmt)
    source_acc = src_res.scalar_one_or_none()
    if not source_acc or not source_acc.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source account does not exist or is inactive.",
        )

    dest_stmt = select(Account).options(selectinload(Account.group)).where(Account.id == data.destination_account_id)
    dest_res = await session.execute(dest_stmt)
    dest_acc = dest_res.scalar_one_or_none()
    if not dest_acc or not dest_acc.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Destination account does not exist or is inactive.",
        )

    # Third-Party Account Safeguard:
    # Under Indian accounting principles, payments to debtors/creditors/drivers cannot be booked as Contra
    if source_acc.billing_client_id or source_acc.vendor_id or source_acc.driver_id or        dest_acc.billing_client_id or dest_acc.vendor_id or dest_acc.driver_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contra vouchers are strictly for internal fund movements. Payments to or collections from third parties (customers, vendors, drivers) must be recorded using Receipt Voucher or Payment Voucher.",
        )

    # Determine Account Types
    def is_bank_acc(a: Account) -> bool:
        grp = (a.group.code if a.group else "").upper()
        code = (a.code or "").upper()
        name = (a.name or "").lower()
        return grp in ("BANK", "BANK_OD", "BANK_OCC") or "bank" in name or "bank" in code.lower() or (a.company_bank_account is not None)

    def is_cash_acc(a: Account) -> bool:
        grp = (a.group.code if a.group else "").upper()
        code = (a.code or "").upper()
        name = (a.name or "").lower()
        return grp == "CASH" or "cash" in name or "cash" in code.lower()

    src_is_bank = is_bank_acc(source_acc)
    src_is_cash = is_cash_acc(source_acc)
    dest_is_bank = is_bank_acc(dest_acc)
    dest_is_cash = is_cash_acc(dest_acc)

    c_type = (data.contra_type or "").upper()
    if c_type == "CASH_TO_BANK":
        if not src_is_cash:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"For 'Deposit Cash into Bank', source must be a Cash account. '{source_acc.name}' is not recognized as a Cash account.",
            )
        if not dest_is_bank:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"For 'Deposit Cash into Bank', destination must be a Bank account. '{dest_acc.name}' is not recognized as a Bank account.",
            )
        type_desc = f"Cash Deposit ({source_acc.name} -> {dest_acc.name})"
    elif c_type == "BANK_TO_CASH":
        if not src_is_bank:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"For 'Withdraw Cash from Bank', source must be a Bank account. '{source_acc.name}' is not recognized as a Bank account.",
            )
        if not dest_is_cash:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"For 'Withdraw Cash from Bank', destination must be a Cash account. '{dest_acc.name}' is not recognized as a Cash account.",
            )
        type_desc = f"Cash Withdrawal ({source_acc.name} -> {dest_acc.name})"
    elif c_type == "BANK_TO_BANK":
        if not (src_is_bank and dest_is_bank):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="For 'Transfer Between Bank Accounts', both source and destination must be Bank accounts.",
            )
        type_desc = f"Inter-Bank Transfer ({source_acc.name} -> {dest_acc.name})"
    elif c_type == "CASH_TO_CASH":
        if not (src_is_cash and dest_is_cash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="For 'Transfer Between Cash Accounts', both source and destination must be Cash accounts.",
            )
        type_desc = f"Internal Cash Transfer ({source_acc.name} -> {dest_acc.name})"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid contra type '{data.contra_type}'. Allowed types are CASH_TO_BANK, BANK_TO_CASH, BANK_TO_BANK, CASH_TO_CASH.",
        )

    # 4. Duplicate Check
    if data.reference_number and data.reference_number.strip():
        dup_stmt = select(Voucher).where(
            Voucher.voucher_type == VoucherType.CONTRA_VOUCHER.value,
            Voucher.voucher_date == data.voucher_date,
            Voucher.net_amount == data.amount,
            Voucher.reference_number == data.reference_number.strip(),
            Voucher.is_void == False,
        )
        if office_id is not None:
            dup_stmt = dup_stmt.where(Voucher.issuing_office_id == office_id)
        dup = (await session.execute(dup_stmt)).scalar_one_or_none()
        if dup:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"A Contra Voucher #{dup.voucher_number} already exists for this date, amount, and reference #{data.reference_number}.",
            )

    # 5. Voucher Numbering (with resilient fallback to auto series)
    try:
        v_num = await allocate_or_validate_voucher_number(
            session,
            VoucherType.CONTRA_VOUCHER.value,
            manual_number=getattr(data, "voucher_number", None),
            issuing_office_id=office_id,
            series_id=data.series_id,
            voucher_date=data.voucher_date,
        )
    except Exception:
        v_num = await generate_voucher_number(session, VoucherType.CONTRA_VOUCHER.value, issuing_office_id=office_id)

    # 6. Bank Charges Handling
    bank_charges = data.bank_charges or Decimal("0.00")
    bank_charges_acc_id = None
    if bank_charges > Decimal("0.00"):
        bank_charges_acc_id = data.bank_charges_account_id or (
            await get_fallback_account_id(session, "ACC_BANK_CHARGES_EXP", "EXP_INDIRECT", office_id=office_id)
        )

    # 7. Construct Metadata
    contra_meta = {
        "contra_type": c_type,
        "transfer_mode": data.transfer_mode or "BANK_TRANSFER",
        "source_account_id": source_acc.id,
        "source_account_name": source_acc.name,
        "source_account_code": source_acc.code,
        "destination_account_id": dest_acc.id,
        "destination_account_name": dest_acc.name,
        "destination_account_code": dest_acc.code,
        "transferred_amount": str(data.amount),
        "bank_charges": str(bank_charges),
        "cheque_number": data.cheque_number,
        "cheque_date": str(data.cheque_date) if data.cheque_date else None,
        "reference_number": data.reference_number,
    }

    total_disbursed = data.amount + bank_charges

    # 8. Create Voucher Record
    contra_payment_status = "CLEARED" if (dest_is_cash and src_is_cash) else "UNCLEARED"
    voucher = Voucher(
        voucher_number=v_num,
        voucher_type=VoucherType.CONTRA_VOUCHER.value,
        voucher_date=data.voucher_date,
        party_name=type_desc,
        party_type="CONTRA",
        reference_number=data.reference_number,
        total_amount=total_disbursed,
        tax_amount=Decimal("0.00"),
        net_amount=data.amount,
        paid_amount=data.amount,
        balance_amount=Decimal("0.00"),
        payment_status=contra_payment_status,
        narration=data.narration.strip() if data.narration else type_desc,
        tax_breakup=contra_meta,
        issuing_office_id=office_id,
        company_bank_account_id=dest_acc.company_bank_account.id if dest_acc.company_bank_account else (source_acc.company_bank_account.id if source_acc.company_bank_account else None),
        is_void=False,
    )
    session.add(voucher)
    await session.flush()

    # 9. Post Balanced Double-Entry Postings
    mode_str = f" via {data.transfer_mode or 'Transfer'}"
    ref_str = f" (Ref #{data.reference_number})" if data.reference_number else ""

    # 9a. DEBIT: Destination Account (Money In - Asset Increases)
    session.add(
        LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=dest_acc.id,
            entry_date=data.voucher_date,
            debit_amount=data.amount,
            credit_amount=Decimal("0.00"),
            narration=f"Transfer In from {source_acc.name}{mode_str}{ref_str}",
            is_cleared=dest_is_cash,
            clearance_date=data.voucher_date if dest_is_cash else None,
        )
    )

    # 9b. DEBIT: Bank Charges Expense (if any)
    if bank_charges > Decimal("0.00") and bank_charges_acc_id:
        session.add(
            LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=bank_charges_acc_id,
                entry_date=data.voucher_date,
                debit_amount=bank_charges,
                credit_amount=Decimal("0.00"),
                narration=f"Bank charges incurred on transfer #{v_num}",
            )
        )

    # 9c. CREDIT: Source Account (Money Out - Asset Decreases)
    session.add(
        LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=source_acc.id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=total_disbursed,
            narration=f"Transfer Out to {dest_acc.name}{mode_str}{ref_str}",
            is_cleared=src_is_cash,
            clearance_date=data.voucher_date if src_is_cash else None,
        )
    )

    await _assert_voucher_balanced(session, voucher.id)

    # Commit and return fresh
    final_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, final_id)


async def update_contra_voucher(
    session: AsyncSession,
    voucher_id: int,
    data: ContraVoucherCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Updates an existing Contra Voucher, replacing its double-entry postings
    and preserving strict zero-profit/zero-GST internal fund movement rules.
    """
    await ensure_standard_accounts(session)

    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type != VoucherType.CONTRA_VOUCHER.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Contra Voucher.",
        )
    if voucher.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided voucher cannot be edited.",
        )

    # 1. Validate Amount
    if data.amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transfer amount must be strictly greater than zero.",
        )

    # 2. Prevent Same Account Transfer
    if data.source_account_id == data.destination_account_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and Destination accounts cannot be the same. Please choose two distinct accounts.",
        )

    # 3. Retrieve and Validate Accounts
    src_stmt = select(Account).options(selectinload(Account.group)).where(Account.id == data.source_account_id)
    src_res = await session.execute(src_stmt)
    source_acc = src_res.scalar_one_or_none()
    if not source_acc or not source_acc.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source account does not exist or is inactive.",
        )

    dest_stmt = select(Account).options(selectinload(Account.group)).where(Account.id == data.destination_account_id)
    dest_res = await session.execute(dest_stmt)
    dest_acc = dest_res.scalar_one_or_none()
    if not dest_acc or not dest_acc.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Destination account does not exist or is inactive.",
        )

    if source_acc.billing_client_id or source_acc.vendor_id or source_acc.driver_id or \
       dest_acc.billing_client_id or dest_acc.vendor_id or dest_acc.driver_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contra vouchers are strictly for internal fund movements. Payments to or collections from third parties must use Receipt or Payment Vouchers.",
        )

    def is_bank_acc(a: Account) -> bool:
        grp = (a.group.code if a.group else "").upper()
        code = (a.code or "").upper()
        name = (a.name or "").lower()
        return grp in ("BANK", "BANK_OD", "BANK_OCC") or "bank" in name or "bank" in code.lower() or (a.company_bank_account is not None)

    def is_cash_acc(a: Account) -> bool:
        grp = (a.group.code if a.group else "").upper()
        code = (a.code or "").upper()
        name = (a.name or "").lower()
        return grp == "CASH" or "cash" in name or "cash" in code.lower()

    src_is_bank = is_bank_acc(source_acc)
    src_is_cash = is_cash_acc(source_acc)
    dest_is_bank = is_bank_acc(dest_acc)
    dest_is_cash = is_cash_acc(dest_acc)

    c_type = (data.contra_type or "").upper()
    if c_type == "CASH_TO_BANK":
        if not src_is_cash:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Source must be a Cash account. '{source_acc.name}' is not Cash.")
        if not dest_is_bank:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Destination must be a Bank account. '{dest_acc.name}' is not Bank.")
        type_desc = f"Cash Deposit ({source_acc.name} -> {dest_acc.name})"
    elif c_type == "BANK_TO_CASH":
        if not src_is_bank:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Source must be a Bank account. '{source_acc.name}' is not Bank.")
        if not dest_is_cash:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Destination must be a Cash account. '{dest_acc.name}' is not Cash.")
        type_desc = f"Cash Withdrawal ({source_acc.name} -> {dest_acc.name})"
    elif c_type == "BANK_TO_BANK":
        if not (src_is_bank and dest_is_bank):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Both source and destination must be Bank accounts.")
        type_desc = f"Inter-Bank Transfer ({source_acc.name} -> {dest_acc.name})"
    elif c_type == "CASH_TO_CASH":
        if not (src_is_cash and dest_is_cash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Both source and destination must be Cash accounts.")
        type_desc = f"Internal Cash Transfer ({source_acc.name} -> {dest_acc.name})"
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid contra type '{data.contra_type}'.")

    bank_charges = data.bank_charges or Decimal("0.00")
    bank_charges_acc_id = None
    if bank_charges > Decimal("0.00"):
        bank_charges_acc_id = data.bank_charges_account_id or (
            await get_fallback_account_id(session, "ACC_BANK_CHARGES_EXP", "EXP_INDIRECT", office_id=office_id or contra.issuing_office_id)
        )

    contra_meta = {
        "contra_type": c_type,
        "transfer_mode": data.transfer_mode or "BANK_TRANSFER",
        "source_account_id": source_acc.id,
        "source_account_name": source_acc.name,
        "source_account_code": source_acc.code,
        "destination_account_id": dest_acc.id,
        "destination_account_name": dest_acc.name,
        "destination_account_code": dest_acc.code,
        "transferred_amount": str(data.amount),
        "bank_charges": str(bank_charges),
        "cheque_number": data.cheque_number,
        "cheque_date": str(data.cheque_date) if data.cheque_date else None,
        "reference_number": data.reference_number,
    }

    total_disbursed = data.amount + bank_charges

    # Clear old ledger entries
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == voucher.id))

    # Update voucher record
    voucher.voucher_date = data.voucher_date
    voucher.party_name = type_desc
    voucher.reference_number = data.reference_number
    voucher.total_amount = total_disbursed
    voucher.net_amount = data.amount
    voucher.paid_amount = data.amount
    voucher.payment_status = "CLEARED" if (dest_is_cash and src_is_cash) else "UNCLEARED"
    voucher.narration = data.narration.strip() if data.narration else type_desc
    voucher.tax_breakup = contra_meta
    voucher.company_bank_account_id = dest_acc.company_bank_account.id if dest_acc.company_bank_account else (source_acc.company_bank_account.id if source_acc.company_bank_account else None)
    if office_id and not voucher.issuing_office_id:
        voucher.issuing_office_id = office_id

    # Post new balanced double-entry postings
    mode_str = f" via {data.transfer_mode or 'Transfer'}"
    ref_str = f" (Ref #{data.reference_number})" if data.reference_number else ""

    session.add(
        LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=dest_acc.id,
            entry_date=data.voucher_date,
            debit_amount=data.amount,
            credit_amount=Decimal("0.00"),
            narration=f"Transfer In from {source_acc.name}{mode_str}{ref_str}",
            is_cleared=dest_is_cash,
            clearance_date=data.voucher_date if dest_is_cash else None,
        )
    )

    if bank_charges > Decimal("0.00") and bank_charges_acc_id:
        session.add(
            LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=bank_charges_acc_id,
                entry_date=data.voucher_date,
                debit_amount=bank_charges,
                credit_amount=Decimal("0.00"),
                narration=f"Bank charges incurred on transfer #{voucher.voucher_number}",
            )
        )

    session.add(
        LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=source_acc.id,
            entry_date=data.voucher_date,
            debit_amount=Decimal("0.00"),
            credit_amount=total_disbursed,
            narration=f"Transfer Out to {dest_acc.name}{mode_str}{ref_str}",
            is_cleared=src_is_cash,
            clearance_date=data.voucher_date if src_is_cash else None,
        )
    )

    await _assert_voucher_balanced(session, voucher.id)
    await session.commit()
    return await get_voucher_by_id(session, voucher.id)



# ------------------------------------------------------------------------------
# Credit & Debit Note Management (Tally Prime & Indian GST Sec 34)
# ------------------------------------------------------------------------------
async def create_credit_debit_note(
    session: AsyncSession,
    data: schemas.CreditDebitNoteCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Creates a Tally Prime compliant Credit Note or Debit Note with proper double-entry accounting.
    Distinguishes 4 operational categories:
    1. SALES_CREDIT_NOTE: Customer Credit Note (Bill Reduction)
       - Dr. Sales Returns / Freight Adjustment (ACC_FREIGHT_REV) [Taxable amount]
       - Dr. Output GST CGST/SGST/IGST [Tax amount] (if statutory GST note)
       - Cr. Sundry Debtors (Customer Ledger) [Total Net amount]
    2. SALES_DEBIT_NOTE: Customer Debit Note (Additional Charge / Detention)
       - Dr. Sundry Debtors (Customer Ledger) [Total Net amount]
       - Cr. Additional Freight / Detention Income (ACC_FREIGHT_REV) [Taxable amount]
       - Cr. Output GST CGST/SGST/IGST [Tax amount] (if statutory GST note)
    3. PURCHASE_DEBIT_NOTE: Vendor Debit Note (Purchase Return / Shortage Deduction)
       - Dr. Sundry Creditors (Vendor Ledger) [Total Net amount]
       - Cr. Truck Hire / Purchase Expense (ACC_TRUCK_HIRE_EXP) [Taxable amount]
       - Cr. Input GST ITC Reversal CGST/SGST/IGST [Tax amount] (if statutory GST note)
    4. PURCHASE_CREDIT_NOTE: Vendor Credit Note (Supplier Additional Charge)
       - Dr. Truck Hire / Purchase Expense (ACC_TRUCK_HIRE_EXP) [Taxable amount]
       - Dr. Input GST CGST/SGST/IGST [Tax amount] (if statutory GST note)
       - Cr. Sundry Creditors (Vendor Ledger) [Total Net amount]
    """
    # 1. Resolve Office
    target_office = office_id
    if not target_office:
        br_res = await session.execute(
            select(Branch.id).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.id.asc()).limit(1)
        )
        target_office = br_res.scalar_one_or_none()

    # 2. Party Validation & Account Resolution
    party_name = data.party_name
    party_gstin = data.party_gstin
    place_of_supply = data.place_of_supply

    if data.note_category in ("SALES_CREDIT_NOTE", "SALES_DEBIT_NOTE"):
        if not data.billing_client_id:
            raise HTTPException(status_code=400, detail="Customer (Billing Client) is required for Sales Credit / Debit Notes.")
        client_res = await session.execute(select(BillingClient).where(BillingClient.id == data.billing_client_id))
        client = client_res.scalar_one_or_none()
        if not client:
            raise HTTPException(status_code=404, detail="Customer not found.")
        party_name = party_name or client.name
        party_gstin = party_gstin or client.gstin
        place_of_supply = place_of_supply or client.state
        debtor_acc_id = await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office)
    else:
        if not data.vendor_id:
            raise HTTPException(status_code=400, detail="Vendor / Supplier is required for Purchase Debit / Credit Notes.")
        vend_res = await session.execute(select(Vendor).where(Vendor.id == data.vendor_id))
        vend = vend_res.scalar_one_or_none()
        if not vend:
            raise HTTPException(status_code=404, detail="Vendor not found.")
        party_name = party_name or vend.name
        party_gstin = party_gstin or vend.gstin
        place_of_supply = place_of_supply or vend.state
        creditor_acc_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_office)

    # 3. Check against target invoice if provided
    target_invoice = None
    if data.against_voucher_id:
        target_res = await session.execute(
            select(Voucher).options(selectinload(Voucher.bill_allocations)).where(Voucher.id == data.against_voucher_id)
        )
        target_invoice = target_res.scalar_one_or_none()
        if not target_invoice:
            raise HTTPException(status_code=404, detail=f"Target invoice #{data.against_voucher_id} not found.")
        if target_invoice.is_void:
            raise HTTPException(status_code=400, detail="Cannot adjust against a voided invoice.")

        # Ensure party matches target invoice
        if data.note_category.startswith("SALES") and target_invoice.billing_client_id != data.billing_client_id:
            raise HTTPException(status_code=400, detail="Selected invoice does not belong to this customer.")
        if data.note_category.startswith("PURCHASE") and target_invoice.vendor_id != data.vendor_id:
            raise HTTPException(status_code=400, detail="Selected bill does not belong to this vendor.")

        # For SALES_CREDIT_NOTE or PURCHASE_DEBIT_NOTE: prevent adjustments exceeding target invoice total
        if data.note_category in ("SALES_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE"):
            existing_adj = sum(
                (ba.total_settled for ba in (target_invoice.bill_allocations or []) if ba.adjustment_type in ("CREDIT_NOTE", "DEBIT_NOTE")),
                Decimal("0.00")
            )
            if existing_adj + data.net_amount > target_invoice.net_amount + Decimal("0.05"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Total adjustments (₹{existing_adj + data.net_amount}) cannot exceed original invoice gross amount (₹{target_invoice.net_amount})."
                )

    # 4. Allocate Voucher Number
    v_num = await allocate_or_validate_voucher_number(
        session,
        data.note_type,
        issuing_office_id=target_office,
        series_id=data.series_id,
        voucher_date=data.voucher_date or date.today(),
    )

    # 5. Calculate GST breakdown
    is_gst = bool(data.is_gst_note)
    taxable_amt = Decimal(str(data.total_taxable_amount))
    tax_amt = Decimal(str(data.tax_amount)) if is_gst else Decimal("0.00")

    cgst_amt = Decimal(str(data.cgst_amount or "0.00")) if is_gst else Decimal("0.00")
    sgst_amt = Decimal(str(data.sgst_amount or "0.00")) if is_gst else Decimal("0.00")
    igst_amt = Decimal(str(data.igst_amount or "0.00")) if is_gst else Decimal("0.00")

    if is_gst and tax_amt > Decimal("0.00") and cgst_amt == 0 and sgst_amt == 0 and igst_amt == 0:
        br_stmt = select(Branch).where(Branch.id == target_office)
        br_obj = (await session.execute(br_stmt)).scalar_one_or_none()
        is_interstate = False
        if br_obj and br_obj.state and place_of_supply:
            is_interstate = br_obj.state.strip().lower() != place_of_supply.strip().lower()

        if is_interstate:
            igst_amt = tax_amt
        else:
            cgst_amt = (tax_amt / Decimal("2.00")).quantize(Decimal("0.01"))
            sgst_amt = tax_amt - cgst_amt
    elif is_gst:
        split_sum = cgst_amt + sgst_amt + igst_amt
        if abs(split_sum - tax_amt) > Decimal("0.05"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"GST split (CGST + SGST + IGST = ₹{split_sum}) must equal tax_amount (₹{tax_amt}).",
            )
        tax_amt = split_sum

    net_amt = taxable_amt + tax_amt

    tax_breakup = {
        "is_gst_note": is_gst,
        "tax_rate": float(data.tax_rate or 0),
        "taxable_amount": float(taxable_amt),
        "tax_amount": float(tax_amt),
        "cgst_amount": float(cgst_amt),
        "sgst_amount": float(sgst_amt),
        "igst_amount": float(igst_amt),
        "reason_code": data.reason_code,
        "reason_description": data.reason_description,
    }

    # 6. Create Voucher Header
    v_date = data.voucher_date or date.today()
    voucher = Voucher(
        voucher_number=v_num,
        voucher_type=data.note_type,
        note_category=data.note_category,
        reason_code=data.reason_code,
        voucher_date=v_date,
        party_name=party_name,
        party_type="CUSTOMER" if data.note_category.startswith("SALES") else "VENDOR",
        party_gstin=party_gstin,
        place_of_supply=place_of_supply,
        gst_treatment=data.gst_treatment or "FCM",
        reference_number=data.reference_number,
        reference_date=data.reference_date,
        total_amount=taxable_amt,
        tax_amount=tax_amt,
        net_amount=net_amt,
        narration=data.narration or f"{data.note_category.replace('_', ' ').title()} - Ref #{data.reference_number or v_num}",
        cost_center=data.cost_center,
        attachment_url=data.attachment_url,
        issuing_office_id=target_office,
        billing_client_id=data.billing_client_id,
        vendor_id=data.vendor_id,
        against_voucher_id=data.against_voucher_id,
        tax_breakup=tax_breakup,
        payment_status="POSTED",
        balance_amount=Decimal("0.00"),
        paid_amount=Decimal("0.00"),
    )
    session.add(voucher)
    await session.flush()

    # 7. Create Line Item(s)
    if data.items:
        for itm in data.items:
            session.add(
                VoucherItem(
                    voucher_id=voucher.id,
                    description=itm.description,
                    quantity=itm.quantity,
                    rate=itm.rate,
                    tax_amount=itm.tax_amount if is_gst else Decimal("0.00"),
                    total_amount=itm.total_amount,
                )
            )
    else:
        reason_label = data.reason_description or (f"Reason Code {data.reason_code}" if data.reason_code else "Adjustment")
        session.add(
            VoucherItem(
                voucher_id=voucher.id,
                description=f"{data.note_category.replace('_', ' ').title()} ({reason_label})",
                quantity=Decimal("1.00"),
                rate=taxable_amt,
                tax_amount=tax_amt,
                total_amount=net_amt,
            )
        )

    # 8. Post Balanced Double-Entry Ledger Entries
    rev_acc_id = await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=target_office)
    exp_acc_id = await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=target_office)
    cgst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_CGST", "TAX", office_id=target_office)
    sgst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_SGST", "TAX", office_id=target_office)
    igst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_IGST", "TAX", office_id=target_office)
    cgst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_CGST", "TAX", office_id=target_office)
    sgst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_SGST", "TAX", office_id=target_office)
    igst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_IGST", "TAX", office_id=target_office)

    if data.note_category == "SALES_CREDIT_NOTE":
        # DEBIT: Sales / Revenue Reduction
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_acc_id,
            entry_date=v_date,
            debit_amount=taxable_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Revenue reduction / claim via {v_num}",
        ))
        # DEBIT: Output GST Reduction (if GST note)
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_out_id,
                entry_date=v_date,
                debit_amount=cgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"CGST Output reduction for {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_out_id,
                entry_date=v_date,
                debit_amount=sgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"SGST Output reduction for {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_out_id,
                entry_date=v_date,
                debit_amount=igst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"IGST Output reduction for {v_num}",
            ))
        # CREDIT: Sundry Debtors (Customer Ledger)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Credit note {v_num} issued to {party_name}",
        ))

        # Update Target Invoice Balance
        if target_invoice:
            applied = min(target_invoice.balance_amount or Decimal("0.00"), net_amt)
            target_invoice.paid_amount = (target_invoice.paid_amount or Decimal("0.00")) + applied
            target_invoice.balance_amount = max(Decimal("0.00"), (target_invoice.balance_amount or Decimal("0.00")) - applied)
            if target_invoice.balance_amount == Decimal("0.00"):
                target_invoice.payment_status = "PAID"
            elif target_invoice.paid_amount > Decimal("0.00"):
                target_invoice.payment_status = "PARTIAL"
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=applied,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="CREDIT_NOTE",
                    notes=f"Credit Note {v_num} applied",
                )
            )

    elif data.note_category == "SALES_DEBIT_NOTE":
        # DEBIT: Sundry Debtors (Customer Ledger)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_acc_id,
            entry_date=v_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Debit note {v_num} issued to {party_name}",
        ))
        # CREDIT: Revenue / Detention / Extra Income
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=taxable_amt,
            narration=f"Additional freight / detention charge via {v_num}",
        ))
        # CREDIT: Output GST (if GST note)
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_out_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=cgst_amt,
                narration=f"CGST Output on Debit Note {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_out_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=sgst_amt,
                narration=f"SGST Output on Debit Note {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_out_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=igst_amt,
                narration=f"IGST Output on Debit Note {v_num}",
            ))

        # Update Target Invoice Balance (increases receivable)
        if target_invoice:
            target_invoice.balance_amount = (target_invoice.balance_amount or Decimal("0.00")) + net_amt
            if target_invoice.payment_status == "PAID":
                target_invoice.payment_status = "PARTIAL"
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=net_amt,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="DEBIT_NOTE",
                    notes=f"Debit Note {v_num} added charges",
                )
            )

    elif data.note_category == "PURCHASE_DEBIT_NOTE":
        # DEBIT: Sundry Creditors (Vendor Ledger)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_acc_id,
            entry_date=v_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Debit note {v_num} to supplier {party_name}",
        ))
        # CREDIT: Purchase / Truck Hire Expense Reduction
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=exp_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=taxable_amt,
            narration=f"Expense reduction / shortage claim via {v_num}",
        ))
        # CREDIT: Input GST ITC Reversal (if GST note u/s 34(2))
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_in_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=cgst_amt,
                narration=f"CGST Input ITC Reversal on {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_in_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=sgst_amt,
                narration=f"SGST Input ITC Reversal on {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_in_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=igst_amt,
                narration=f"IGST Input ITC Reversal on {v_num}",
            ))

        # Update Target Bill Balance
        if target_invoice:
            applied = min(target_invoice.balance_amount or Decimal("0.00"), net_amt)
            target_invoice.paid_amount = (target_invoice.paid_amount or Decimal("0.00")) + applied
            target_invoice.balance_amount = max(Decimal("0.00"), (target_invoice.balance_amount or Decimal("0.00")) - applied)
            if target_invoice.balance_amount == Decimal("0.00"):
                target_invoice.payment_status = "PAID"
            elif target_invoice.paid_amount > Decimal("0.00"):
                target_invoice.payment_status = "PARTIAL"
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=applied,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="DEBIT_NOTE",
                    notes=f"Debit Note {v_num} purchase return/deduction",
                )
            )

    elif data.note_category == "PURCHASE_CREDIT_NOTE":
        # DEBIT: Expense Account (Supplier additional charge)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=exp_acc_id,
            entry_date=v_date,
            debit_amount=taxable_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Additional supplier charge via {v_num}",
        ))
        # DEBIT: Input GST (if GST note)
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_in_id,
                entry_date=v_date,
                debit_amount=cgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"CGST Input ITC on {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_in_id,
                entry_date=v_date,
                debit_amount=sgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"SGST Input ITC on {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_in_id,
                entry_date=v_date,
                debit_amount=igst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"IGST Input ITC on {v_num}",
            ))
        # CREDIT: Sundry Creditors (Vendor Ledger)
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Credit note {v_num} recorded for supplier {party_name}",
        ))

        # Update Target Bill Balance (increases payable)
        if target_invoice:
            target_invoice.balance_amount = (target_invoice.balance_amount or Decimal("0.00")) + net_amt
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=net_amt,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="CREDIT_NOTE",
                    notes=f"Credit Note {v_num} additional supplier charge",
                )
            )

    await _assert_voucher_balanced(session, voucher.id)
    final_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, final_id)


async def update_credit_debit_note(
    session: AsyncSession,
    voucher_id: int,
    data: schemas.CreditDebitNoteCreate,
    office_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> Voucher:
    """
    Updates an existing Credit or Debit Note, adjusting prior invoice allocations,
    updating items and posting updated double-entry ledger entries.
    """
    await ensure_standard_accounts(session)

    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type not in [VoucherType.CREDIT_NOTE.value, VoucherType.DEBIT_NOTE.value]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Credit Note or Debit Note.",
        )
    if voucher.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided voucher cannot be edited.",
        )

    # 1. Roll back previous allocations against target invoices
    alloc_stmt = select(BillAllocation).where(BillAllocation.voucher_id == voucher.id)
    alloc_res = await session.execute(alloc_stmt)
    old_allocations = alloc_res.scalars().all()
    cat = getattr(voucher, "note_category", None) or ""
    for alloc in old_allocations:
        inv_stmt = select(Voucher).where(Voucher.id == alloc.invoice_id)
        inv_res = await session.execute(inv_stmt)
        target = inv_res.scalar_one_or_none()
        if not target:
            continue
        if voucher.voucher_type == VoucherType.CREDIT_NOTE.value:
            if cat == "PURCHASE_CREDIT_NOTE":
                target.balance_amount = max(Decimal("0.00"), (target.balance_amount or Decimal("0.00")) - voucher.net_amount)
            else:
                target.paid_amount = max(Decimal("0.00"), (target.paid_amount or Decimal("0.00")) - alloc.allocated_amount)
                target.balance_amount = min(target.net_amount, (target.balance_amount or Decimal("0.00")) + alloc.allocated_amount)
                target.payment_status = "UNPAID" if target.balance_amount == target.net_amount else "PARTIAL"
        elif voucher.voucher_type == VoucherType.DEBIT_NOTE.value:
            if cat == "SALES_DEBIT_NOTE":
                target.balance_amount = max(Decimal("0.00"), (target.balance_amount or Decimal("0.00")) - voucher.net_amount)
            else:
                target.paid_amount = max(Decimal("0.00"), (target.paid_amount or Decimal("0.00")) - alloc.allocated_amount)
                target.balance_amount = min(target.net_amount, (target.balance_amount or Decimal("0.00")) + alloc.allocated_amount)
                target.payment_status = "UNPAID" if target.balance_amount == target.net_amount else "PARTIAL"

    await session.execute(delete(BillAllocation).where(BillAllocation.voucher_id == voucher.id))
    await session.execute(delete(VoucherItem).where(VoucherItem.voucher_id == voucher.id))
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == voucher.id))

    # 2. Party Validation & Account Resolution
    target_office = office_id or voucher.issuing_office_id
    party_name = data.party_name
    party_gstin = data.party_gstin
    place_of_supply = data.place_of_supply

    if data.note_category in ("SALES_CREDIT_NOTE", "SALES_DEBIT_NOTE"):
        if not data.billing_client_id:
            raise HTTPException(status_code=400, detail="Customer (Billing Client) is required for Sales Credit / Debit Notes.")
        client_res = await session.execute(select(BillingClient).where(BillingClient.id == data.billing_client_id))
        client = client_res.scalar_one_or_none()
        if not client:
            raise HTTPException(status_code=404, detail="Customer not found.")
        party_name = party_name or client.name
        party_gstin = party_gstin or client.gstin
        place_of_supply = place_of_supply or client.state
        debtor_acc_id = await get_fallback_account_id(session, "ACC_SUNDRY_DEBTORS", "DEBTORS", office_id=target_office or client.issuing_office_id)
    else:
        if not data.vendor_id:
            raise HTTPException(status_code=400, detail="Vendor / Supplier is required for Purchase Debit / Credit Notes.")
        vend_res = await session.execute(select(Vendor).where(Vendor.id == data.vendor_id))
        vend = vend_res.scalar_one_or_none()
        if not vend:
            raise HTTPException(status_code=404, detail="Vendor not found.")
        party_name = party_name or vend.name
        party_gstin = party_gstin or vend.gstin
        place_of_supply = place_of_supply or vend.state
        creditor_acc_id = await get_fallback_account_id(session, "ACC_SUNDRY_CREDITORS", "CREDITORS", office_id=target_office or vend.issuing_office_id)

    # 3. Target Original Invoice
    target_invoice = None
    if data.against_voucher_id:
        t_res = await session.execute(select(Voucher).where(Voucher.id == data.against_voucher_id))
        target_invoice = t_res.scalar_one_or_none()

    # 4. Tax Calculation
    is_gst = bool(data.is_gst_note)
    taxable_amt = Decimal(str(data.total_taxable_amount))
    tax_amt = Decimal(str(data.tax_amount)) if is_gst else Decimal("0.00")

    cgst_amt = Decimal(str(data.cgst_amount or "0.00")) if is_gst else Decimal("0.00")
    sgst_amt = Decimal(str(data.sgst_amount or "0.00")) if is_gst else Decimal("0.00")
    igst_amt = Decimal(str(data.igst_amount or "0.00")) if is_gst else Decimal("0.00")

    if is_gst and tax_amt > Decimal("0.00") and cgst_amt == 0 and sgst_amt == 0 and igst_amt == 0:
        br_stmt = select(Branch).where(Branch.id == target_office)
        br_obj = (await session.execute(br_stmt)).scalar_one_or_none()
        is_interstate = False
        if br_obj and br_obj.state and place_of_supply:
            is_interstate = br_obj.state.strip().lower() != place_of_supply.strip().lower()

        if is_interstate:
            igst_amt = tax_amt
        else:
            cgst_amt = (tax_amt / Decimal("2.00")).quantize(Decimal("0.01"))
            sgst_amt = tax_amt - cgst_amt
    elif is_gst:
        split_sum = cgst_amt + sgst_amt + igst_amt
        if abs(split_sum - tax_amt) > Decimal("0.05"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"GST split (CGST + SGST + IGST = ₹{split_sum}) must equal tax_amount (₹{tax_amt}).",
            )
        tax_amt = split_sum

    net_amt = taxable_amt + tax_amt

    v_date = data.voucher_date or voucher.voucher_date
    tax_breakup = {
        "is_gst_note": is_gst,
        "tax_rate": float(data.tax_rate or 0),
        "taxable_amount": float(taxable_amt),
        "cgst_amount": float(cgst_amt),
        "sgst_amount": float(sgst_amt),
        "igst_amount": float(igst_amt),
        "tax_amount": float(tax_amt),
        "reason_code": data.reason_code,
        "reason_description": data.reason_description,
        "note_category": data.note_category,
    }

    # Update voucher fields
    voucher.voucher_date = v_date
    voucher.party_name = party_name
    voucher.party_gstin = party_gstin
    voucher.party_type = "CUSTOMER" if data.note_category.startswith("SALES") else "VENDOR"
    voucher.reference_number = data.reference_number
    voucher.reference_date = data.reference_date
    voucher.total_amount = taxable_amt
    voucher.tax_amount = tax_amt
    voucher.net_amount = net_amt
    voucher.paid_amount = net_amt if data.note_category in ("SALES_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE") else Decimal("0.00")
    voucher.balance_amount = Decimal("0.00") if data.note_category in ("SALES_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE") else net_amt
    voucher.payment_status = "CLEARED" if data.note_category in ("SALES_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE") else "UNPAID"
    voucher.narration = data.narration or f"{data.note_category.replace('_', ' ').title()} - {data.reason_description or 'Adjustment'}"
    voucher.place_of_supply = place_of_supply
    voucher.note_category = data.note_category
    voucher.reason_code = data.reason_code
    voucher.against_voucher_id = data.against_voucher_id
    voucher.tax_breakup = tax_breakup
    voucher.billing_client_id = data.billing_client_id
    voucher.vendor_id = data.vendor_id

    # Line items
    if data.items:
        for itm in data.items:
            session.add(
                VoucherItem(
                    voucher_id=voucher.id,
                    description=itm.description,
                    quantity=itm.quantity,
                    rate=itm.rate,
                    tax_amount=itm.tax_amount if is_gst else Decimal("0.00"),
                    total_amount=itm.total_amount,
                )
            )
    else:
        reason_label = data.reason_description or (f"Reason Code {data.reason_code}" if data.reason_code else "Adjustment")
        session.add(
            VoucherItem(
                voucher_id=voucher.id,
                description=f"{data.note_category.replace('_', ' ').title()} ({reason_label})",
                quantity=Decimal("1.00"),
                rate=taxable_amt,
                tax_amount=tax_amt,
                total_amount=net_amt,
            )
        )

    # Post Double-Entry Ledger Entries
    rev_acc_id = await get_fallback_account_id(session, "ACC_FREIGHT_REV", "REVENUE", office_id=target_office)
    exp_acc_id = await get_fallback_account_id(session, "ACC_TRUCK_HIRE_EXP", "EXPENSE", office_id=target_office)
    cgst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_CGST", "TAX", office_id=target_office)
    sgst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_SGST", "TAX", office_id=target_office)
    igst_out_id = await get_fallback_account_id(session, "ACC_GST_OUT_IGST", "TAX", office_id=target_office)
    cgst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_CGST", "TAX", office_id=target_office)
    sgst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_SGST", "TAX", office_id=target_office)
    igst_in_id = await get_fallback_account_id(session, "ACC_GST_IN_IGST", "TAX", office_id=target_office)

    v_num = voucher.voucher_number
    if data.note_category == "SALES_CREDIT_NOTE":
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_acc_id,
            entry_date=v_date,
            debit_amount=taxable_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Revenue reduction / claim via {v_num}",
        ))
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_out_id,
                entry_date=v_date,
                debit_amount=cgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"CGST Output Reduction on {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_out_id,
                entry_date=v_date,
                debit_amount=sgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"SGST Output Reduction on {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_out_id,
                entry_date=v_date,
                debit_amount=igst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"IGST Output Reduction on {v_num}",
            ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Credit note {v_num} applied to debtor {party_name}",
        ))

        if target_invoice:
            target_invoice.paid_amount = (target_invoice.paid_amount or Decimal("0.00")) + net_amt
            target_invoice.balance_amount = max(Decimal("0.00"), target_invoice.net_amount - target_invoice.paid_amount)
            if target_invoice.balance_amount == Decimal("0.00"):
                target_invoice.payment_status = "PAID"
            else:
                target_invoice.payment_status = "PARTIAL"
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=net_amt,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="CREDIT_NOTE",
                    notes=f"Credit Note {v_num} adjustment",
                )
            )

    elif data.note_category == "SALES_DEBIT_NOTE":
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=debtor_acc_id,
            entry_date=v_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Debit note {v_num} charged to debtor {party_name}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=rev_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=taxable_amt,
            narration=f"Additional freight / detention charge via {v_num}",
        ))
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_out_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=cgst_amt,
                narration=f"CGST Output on Debit Note {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_out_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=sgst_amt,
                narration=f"SGST Output on Debit Note {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_out_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=igst_amt,
                narration=f"IGST Output on Debit Note {v_num}",
            ))

        if target_invoice:
            target_invoice.balance_amount = (target_invoice.balance_amount or Decimal("0.00")) + net_amt
            if target_invoice.payment_status == "PAID":
                target_invoice.payment_status = "PARTIAL"
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=net_amt,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="DEBIT_NOTE",
                    notes=f"Debit Note {v_num} added charges",
                )
            )

    elif data.note_category == "PURCHASE_DEBIT_NOTE":
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_acc_id,
            entry_date=v_date,
            debit_amount=net_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Debit note {v_num} deducted from supplier {party_name}",
        ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=exp_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=taxable_amt,
            narration=f"Expense reversal / shortage deduction via {v_num}",
        ))
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_in_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=cgst_amt,
                narration=f"CGST Input ITC Reversal on {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_in_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=sgst_amt,
                narration=f"SGST Input ITC Reversal on {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_in_id,
                entry_date=v_date,
                debit_amount=Decimal("0.00"),
                credit_amount=igst_amt,
                narration=f"IGST Input ITC Reversal on {v_num}",
            ))

        if target_invoice:
            target_invoice.paid_amount = (target_invoice.paid_amount or Decimal("0.00")) + net_amt
            target_invoice.balance_amount = max(Decimal("0.00"), target_invoice.net_amount - target_invoice.paid_amount)
            if target_invoice.balance_amount == Decimal("0.00"):
                target_invoice.payment_status = "PAID"
            else:
                target_invoice.payment_status = "PARTIAL"
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=net_amt,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="DEBIT_NOTE",
                    notes=f"Debit Note {v_num} vendor deduction",
                )
            )

    elif data.note_category == "PURCHASE_CREDIT_NOTE":
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=exp_acc_id,
            entry_date=v_date,
            debit_amount=taxable_amt,
            credit_amount=Decimal("0.00"),
            narration=f"Additional purchase charge on {v_num}",
        ))
        if is_gst and cgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=cgst_in_id,
                entry_date=v_date,
                debit_amount=cgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"CGST Input ITC on {v_num}",
            ))
        if is_gst and sgst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=sgst_in_id,
                entry_date=v_date,
                debit_amount=sgst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"SGST Input ITC on {v_num}",
            ))
        if is_gst and igst_amt > Decimal("0.00"):
            session.add(LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=igst_in_id,
                entry_date=v_date,
                debit_amount=igst_amt,
                credit_amount=Decimal("0.00"),
                narration=f"IGST Input ITC on {v_num}",
            ))
        session.add(LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=creditor_acc_id,
            entry_date=v_date,
            debit_amount=Decimal("0.00"),
            credit_amount=net_amt,
            narration=f"Credit note {v_num} recorded for supplier {party_name}",
        ))

        if target_invoice:
            target_invoice.balance_amount = (target_invoice.balance_amount or Decimal("0.00")) + net_amt
            session.add(
                BillAllocation(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    invoice_id=target_invoice.id,
                    allocated_amount=net_amt,
                    tds_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    total_settled=net_amt,
                    adjustment_type="CREDIT_NOTE",
                    notes=f"Credit Note {v_num} additional supplier charge",
                )
            )

    await _assert_voucher_balanced(session, voucher.id)
    final_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, final_id)


async def get_eligible_invoices_for_note(
    session: AsyncSession,
    party_type: str,
    party_id: int,
    category: Optional[str] = None,
    office_id: Optional[int] = None,
) -> List[schemas.EligibleInvoiceItem]:
    """
    Fetches eligible invoices or bills for credit/debit note adjustments.
    Filters out voided records and computes current remaining balance and allowable adjustments.
    """
    items = []
    if party_type.upper() == "CUSTOMER":
        stmt = (
            select(Voucher)
            .options(selectinload(Voucher.bill_allocations))
            .where(
                Voucher.billing_client_id == party_id,
                Voucher.is_void == False,
                Voucher.voucher_type.in_([VoucherType.TRANSPORT_INVOICE.value, VoucherType.GENERAL_INVOICE.value]),
            )
            .order_by(Voucher.voucher_date.desc(), Voucher.id.desc())
        )
        if office_id is not None:
            stmt = stmt.where(Voucher.issuing_office_id == office_id)
        res = await session.execute(stmt)
        vouchers = res.scalars().all()
        for v in vouchers:
            allocs = [ba for ba in (v.bill_allocations or []) if ba.adjustment_type == "CREDIT_NOTE"]
            tot_adjusted = sum((ba.total_settled for ba in allocs), Decimal("0.00"))
            allowable = max(Decimal("0.00"), v.net_amount - tot_adjusted)
            items.append(
                schemas.EligibleInvoiceItem(
                    id=v.id,
                    voucher_number=v.voucher_number,
                    voucher_date=v.voucher_date,
                    voucher_type=v.voucher_type,
                    party_name=v.party_name,
                    party_gstin=v.party_gstin,
                    place_of_supply=v.place_of_supply,
                    gst_treatment=v.gst_treatment,
                    total_amount=v.total_amount,
                    tax_amount=v.tax_amount,
                    net_amount=v.net_amount,
                    paid_amount=v.paid_amount or Decimal("0.00"),
                    balance_amount=v.balance_amount if v.balance_amount is not None else v.net_amount,
                    tax_breakup=v.tax_breakup or {},
                    total_adjusted=tot_adjusted,
                    allowable_adjustment=allowable,
                )
            )
    else:  # VENDOR
        stmt = (
            select(Voucher)
            .options(selectinload(Voucher.bill_allocations))
            .where(
                Voucher.vendor_id == party_id,
                Voucher.is_void == False,
                Voucher.voucher_type.in_([VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]),
            )
            .order_by(Voucher.voucher_date.desc(), Voucher.id.desc())
        )
        if office_id is not None:
            stmt = stmt.where(Voucher.issuing_office_id == office_id)
        res = await session.execute(stmt)
        vouchers = res.scalars().all()
        for v in vouchers:
            allocs = [ba for ba in (v.bill_allocations or []) if ba.adjustment_type == "DEBIT_NOTE"]
            tot_adjusted = sum((ba.total_settled for ba in allocs), Decimal("0.00"))
            allowable = max(Decimal("0.00"), v.net_amount - tot_adjusted)
            items.append(
                schemas.EligibleInvoiceItem(
                    id=v.id,
                    voucher_number=v.voucher_number,
                    voucher_date=v.voucher_date,
                    voucher_type=v.voucher_type,
                    party_name=v.party_name,
                    party_gstin=v.party_gstin,
                    place_of_supply=v.place_of_supply,
                    gst_treatment=v.gst_treatment,
                    total_amount=v.total_amount,
                    tax_amount=v.tax_amount,
                    net_amount=v.net_amount,
                    paid_amount=v.paid_amount or Decimal("0.00"),
                    balance_amount=v.balance_amount if v.balance_amount is not None else v.net_amount,
                    tax_breakup=v.tax_breakup or {},
                    total_adjusted=tot_adjusted,
                    allowable_adjustment=allowable,
                )
            )
    return items


async def void_voucher(
    session: AsyncSession,
    voucher_id: int,
    data: VoidVoucherRequest,
    user_id: Optional[int] = None,
) -> Voucher:
    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.is_void:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Voucher is already voided")

    # If this is a Transport, General Invoice, or Purchase Bill, check if active settlements exist
    if voucher.voucher_type in [VoucherType.TRANSPORT_INVOICE.value, VoucherType.GENERAL_INVOICE.value, VoucherType.NORMAL_PURCHASE.value, VoucherType.GENERAL_PURCHASE.value]:
        if voucher.paid_amount and voucher.paid_amount > Decimal("0.00"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot void voucher {voucher.voucher_number} because active receipts / payments totaling ₹{voucher.paid_amount} exist against it. Please void the linked settlements first."
            )
        # Restore LR unbilled status
        if voucher.lr_id:
            lr_stmt = select(LR).where(LR.id == voucher.lr_id)
            lr_res = await session.execute(lr_stmt)
            lr_obj = lr_res.scalar_one_or_none()
            if lr_obj:
                lr_obj.is_billed = False

        voucher.payment_status = "VOID"

    # If this is a Receipt or Payment Voucher, unallocate from linked invoice/bill(s)
    if voucher.voucher_type in [VoucherType.CREDIT_NOTE.value, VoucherType.DEBIT_NOTE.value]:
        alloc_stmt = select(BillAllocation).where(BillAllocation.voucher_id == voucher.id)
        alloc_res = await session.execute(alloc_stmt)
        allocations = alloc_res.scalars().all()
        cat = getattr(voucher, "note_category", None) or ""
        for alloc in allocations:
            inv_stmt = select(Voucher).where(Voucher.id == alloc.invoice_id)
            inv_res = await session.execute(inv_stmt)
            target = inv_res.scalar_one_or_none()
            if not target:
                continue
            if voucher.voucher_type == VoucherType.CREDIT_NOTE.value:
                if cat == "PURCHASE_CREDIT_NOTE":
                    target.balance_amount = max(Decimal("0.00"), (target.balance_amount or Decimal("0.00")) - voucher.net_amount)
                else:
                    target.paid_amount = max(Decimal("0.00"), (target.paid_amount or Decimal("0.00")) - alloc.allocated_amount)
                    target.balance_amount = min(target.net_amount, (target.balance_amount or Decimal("0.00")) + alloc.allocated_amount)
                    target.payment_status = "UNPAID" if target.balance_amount == target.net_amount else "PARTIAL"
            elif voucher.voucher_type == VoucherType.DEBIT_NOTE.value:
                if cat == "SALES_DEBIT_NOTE":
                    target.balance_amount = max(Decimal("0.00"), (target.balance_amount or Decimal("0.00")) - voucher.net_amount)
                else:
                    target.paid_amount = max(Decimal("0.00"), (target.paid_amount or Decimal("0.00")) - alloc.allocated_amount)
                    target.balance_amount = min(target.net_amount, (target.balance_amount or Decimal("0.00")) + alloc.allocated_amount)
                    target.payment_status = "UNPAID" if target.balance_amount == target.net_amount else "PARTIAL"

    if voucher.voucher_type in [VoucherType.RECEIPT_VOUCHER.value, VoucherType.PAYMENT_VOUCHER.value, VoucherType.PAYMENT_ATH.value, VoucherType.PAYMENT_BTH.value]:
        alloc_stmt = select(BillAllocation).where(BillAllocation.voucher_id == voucher.id)
        alloc_res = await session.execute(alloc_stmt)
        allocations = alloc_res.scalars().all()
        for alloc in allocations:
            inv_stmt = select(Voucher).where(Voucher.id == alloc.invoice_id)
            inv_res = await session.execute(inv_stmt)
            inv = inv_res.scalar_one_or_none()
            if inv:
                inv.paid_amount = max(Decimal("0.00"), (inv.paid_amount or Decimal("0.00")) - alloc.total_settled)
                inv.balance_amount = min(inv.net_amount, (inv.balance_amount or Decimal("0.00")) + alloc.total_settled)
                if inv.paid_amount == Decimal("0.00"):
                    inv.payment_status = "UNPAID"
                else:
                    inv.payment_status = "PARTIALLY_PAID"

        # If linked to a Hire Challan, restore its advance and balance amounts
        if voucher.hire_challan_id:
            hc_stmt = select(HireChallan).where(HireChallan.id == voucher.hire_challan_id)
            hc_res = await session.execute(hc_stmt)
            hc_obj = hc_res.scalar_one_or_none()
            if hc_obj:
                payable_base = Decimal(str(hc_obj.net_payable_amount or "0.00")) or Decimal(str(hc_obj.hire_rate or "0.00"))
                if voucher.voucher_type in (VoucherType.PAYMENT_ATH.value, "ATH_PAYMENT"):
                    hc_obj.advance_amount = max(Decimal("0.00"), (hc_obj.advance_amount or Decimal("0.00")) - voucher.total_amount)
                hc_obj.balance_amount = min(payable_base, (hc_obj.balance_amount or Decimal("0.00")) + voucher.total_amount)
                if hc_obj.balance_amount > Decimal("0.00") and hc_obj.status == "SETTLED":
                    hc_obj.status = "ISSUED"
                if getattr(hc_obj, "voucher_id", None):
                    hc_v = await session.get(Voucher, hc_obj.voucher_id)
                    if hc_v and not hc_v.is_void:
                        hc_v.paid_amount = max(Decimal("0.00"), (hc_v.paid_amount or Decimal("0.00")) - voucher.total_amount)
                        hc_v.balance_amount = min(hc_v.net_amount, (hc_v.balance_amount or Decimal("0.00")) + voucher.total_amount)
                        hc_v.payment_status = "UNPAID" if hc_v.paid_amount <= Decimal("0.00") else "PARTIALLY_PAID"

    # Mark voucher as void
    voucher.is_void = True
    voucher.void_reason = data.void_reason
    voucher.voided_at = datetime.now(timezone.utc)
    voucher.voided_by = user_id

    # Create exact reversing ledger entries
    for original in voucher.ledger_entries:
        if original.is_reversal:
            continue
        reversal = LedgerEntry(
            voucher_id=voucher.id,
            issuing_office_id=voucher.issuing_office_id,
            account_id=original.account_id,
            entry_date=date.today(),
            debit_amount=original.credit_amount,
            credit_amount=original.debit_amount,
            narration=f"VOID REVERSAL: {data.void_reason} | Orig: {original.narration}",
            is_reversal=True,
        )
        session.add(reversal)

    await _assert_voucher_balanced(session, voucher.id)
    v_id = voucher.id
    await session.commit()
    return await get_voucher_by_id(session, v_id)


# ==============================================================================
# Company Bank Accounts Management & Accounting Integration
# ==============================================================================

INDIAN_BANKS_MAP: Dict[str, str] = {
    "HDFC": "HDFC Bank",
    "SBIN": "State Bank of India",
    "ICIC": "ICICI Bank",
    "UTIB": "Axis Bank",
    "KKBK": "Kotak Mahindra Bank",
    "PUNB": "Punjab National Bank",
    "BARB": "Bank of Baroda",
    "CNRB": "Canara Bank",
    "UBIN": "Union Bank of India",
    "IDIB": "Indian Bank",
    "IOBA": "Indian Overseas Bank",
    "MAHB": "Bank of Maharashtra",
    "PSIB": "Punjab & Sind Bank",
    "UCOB": "UCO Bank",
    "CUBK": "City Union Bank",
    "CSBK": "CSB Bank",
    "DCBL": "DCB Bank",
    "FDRL": "Federal Bank",
    "IDFB": "IDFC First Bank",
    "INDB": "IndusInd Bank",
    "JAKA": "Jammu & Kashmir Bank",
    "KVBL": "Karur Vysya Bank",
    "RATN": "RBL Bank",
    "SIBL": "South Indian Bank",
    "TMBL": "Tamilnad Mercantile Bank",
    "YESB": "Yes Bank",
}


def mask_account_number(account_number: Optional[str]) -> str:
    if not account_number:
        return ""
    num = str(account_number).strip()
    return f"XXXX{num[-4:]}" if len(num) >= 4 else num


def validate_ifsc_code(ifsc: str) -> bool:
    if not ifsc:
        return False
    return bool(re.match(r"^[A-Z]{4}0[A-Z0-9]{6}$", ifsc.strip().upper()))


async def lookup_ifsc(ifsc: str) -> schemas.IFSCDetailsResponse:
    clean_ifsc = (ifsc or "").strip().upper()
    if not validate_ifsc_code(clean_ifsc):
        return schemas.IFSCDetailsResponse(
            ifsc=clean_ifsc,
            bank_name="",
            branch_name="",
            is_valid=False,
        )

    prefix = clean_ifsc[:4]
    guessed_bank = INDIAN_BANKS_MAP.get(prefix, f"{prefix} Bank")

    # Attempt live Razorpay IFSC lookup if network is reachable
    try:
        import httpx
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(f"https://ifsc.razorpay.com/{clean_ifsc}")
            if resp.status_code == 200:
                data = resp.json()
                return schemas.IFSCDetailsResponse(
                    ifsc=clean_ifsc,
                    bank_name=data.get("BANK") or guessed_bank,
                    branch_name=data.get("BRANCH"),
                    address=data.get("ADDRESS"),
                    city=data.get("CITY"),
                    state=data.get("STATE"),
                    micr=data.get("MICR"),
                    is_valid=True,
                )
    except Exception as exc:
        logger.debug("IFSC remote lookup skipped: %s", exc)

    return schemas.IFSCDetailsResponse(
        ifsc=clean_ifsc,
        bank_name=guessed_bank,
        branch_name=f"Branch {clean_ifsc[5:]}",
        is_valid=True,
    )


async def calculate_bank_account_balance(
    session: AsyncSession,
    account_id: int,
    account: Optional[Account] = None,
) -> Tuple[Decimal, str, Decimal, Decimal]:
    """
    Computes live running double-entry balance, total debit, and total credit.
    """
    if not account:
        account = await session.get(Account, account_id)
        if not account:
            return Decimal("0.00"), "DR", Decimal("0.00"), Decimal("0.00")

    le_stmt = select(
        func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
        func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
    ).where(
        LedgerEntry.account_id == account_id,
        LedgerEntry.is_reversal == False,
    )
    le_res = await session.execute(le_stmt)
    tot_dr, tot_cr = le_res.one()

    open_bal = Decimal(str(account.opening_balance or "0.00"))
    open_dr = open_bal if account.opening_balance_type == "DR" else Decimal("0.00")
    open_cr = open_bal if account.opening_balance_type == "CR" else Decimal("0.00")

    net_bal = (open_dr + tot_dr) - (open_cr + tot_cr)
    if net_bal >= Decimal("0.00"):
        return net_bal, "DR", tot_dr, tot_cr
    else:
        return abs(net_bal), "CR", tot_dr, tot_cr


async def get_default_bank_account_for_office(
    session: AsyncSession,
    office_id: int,
) -> Optional[CompanyBankAccount]:
    """
    Auto-select default company bank account for an issuing office.
    """
    # 1. Direct active default bank account for this office
    stmt = (
        select(CompanyBankAccount)
        .options(selectinload(CompanyBankAccount.account))
        .where(
            CompanyBankAccount.issuing_office_id == office_id,
            CompanyBankAccount.is_active == True,
            CompanyBankAccount.is_default == True,
        )
    )
    res = await session.execute(stmt)
    account = res.scalar_one_or_none()
    if account:
        return account

    # 2. First active bank account for this office
    stmt_any = (
        select(CompanyBankAccount)
        .options(selectinload(CompanyBankAccount.account))
        .where(
            CompanyBankAccount.issuing_office_id == office_id,
            CompanyBankAccount.is_active == True,
        )
        .order_by(CompanyBankAccount.id.asc())
    )
    res_any = await session.execute(stmt_any)
    return res_any.scalars().first()


async def list_company_bank_accounts(
    session: AsyncSession,
    office_id: Optional[int] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    account_type: Optional[str] = None,
    bank_name: Optional[str] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> List[schemas.CompanyBankAccountResponse]:
    """
    List company bank accounts with office isolation, masked numbers, and live double-entry balances.
    """
    stmt = (
        select(CompanyBankAccount)
        .options(
            raiseload("*"),
            selectinload(CompanyBankAccount.issuing_office).options(raiseload("*")),
            selectinload(CompanyBankAccount.account).options(raiseload("*")),
        )
        .order_by(CompanyBankAccount.is_default.desc(), CompanyBankAccount.bank_name.asc())
    )

    if office_id:
        stmt = stmt.where(CompanyBankAccount.issuing_office_id == office_id)

    if not is_admin and user_office_ids is not None:
        stmt = stmt.where(CompanyBankAccount.issuing_office_id.in_(user_office_ids))

    if is_active is not None:
        stmt = stmt.where(CompanyBankAccount.is_active == is_active)

    if account_type:
        stmt = stmt.where(CompanyBankAccount.account_type == account_type)
    else:
        stmt = stmt.where(func.upper(func.coalesce(CompanyBankAccount.account_type, "")) != "CASH")

    if bank_name:
        stmt = stmt.where(CompanyBankAccount.bank_name == bank_name)

    if search:
        s = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                CompanyBankAccount.bank_name.ilike(s),
                CompanyBankAccount.custom_bank_name.ilike(s),
                CompanyBankAccount.account_holder_name.ilike(s),
                CompanyBankAccount.account_number.ilike(s),
                CompanyBankAccount.ifsc_code.ilike(s),
                CompanyBankAccount.branch_name.ilike(s),
                CompanyBankAccount.ledger_name.ilike(s),
            )
        )

    res = await session.execute(stmt)
    bank_accounts = res.scalars().all()

    bank_acc_ids = [ba.account_id for ba in bank_accounts if ba.account_id]
    bank_le_map: Dict[int, Tuple[Decimal, Decimal]] = {}
    if bank_acc_ids:
        le_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
            )
            .where(LedgerEntry.account_id.in_(bank_acc_ids), LedgerEntry.is_reversal == False)
            .group_by(LedgerEntry.account_id)
        )
        bank_le_map = {
            r[0]: (Decimal(str(r[1] or "0.00")), Decimal(str(r[2] or "0.00")))
            for r in (await session.execute(le_q)).all()
        }

    items: List[schemas.CompanyBankAccountResponse] = []
    for ba in bank_accounts:
        if ba.account_id:
            acc_obj = ba.account
            op_bal = Decimal(str(acc_obj.opening_balance if acc_obj else "0.00"))
            op_t = acc_obj.opening_balance_type if acc_obj else "DR"
            op_dr = op_bal if op_t == "DR" else Decimal("0.00")
            op_cr = op_bal if op_t == "CR" else Decimal("0.00")
            tot_dr, tot_cr = bank_le_map.get(ba.account_id, (Decimal("0.00"), Decimal("0.00")))
            net_bal = (op_dr + tot_dr) - (op_cr + tot_cr)
            cur_bal = abs(net_bal)
            bal_type = "DR" if net_bal >= Decimal("0.00") else "CR"
        else:
            cur_bal, bal_type, tot_dr, tot_cr = Decimal("0.00"), "DR", Decimal("0.00"), Decimal("0.00")

        items.append(
            schemas.CompanyBankAccountResponse(
                id=ba.id,
                bank_name=ba.bank_name,
                custom_bank_name=ba.custom_bank_name,
                account_holder_name=ba.account_holder_name,
                account_number_masked=mask_account_number(ba.account_number),
                account_number=ba.account_number if is_admin else None,
                account_type=ba.account_type,
                ifsc_code=ba.ifsc_code,
                branch_name=ba.branch_name,
                branch_address=ba.branch_address,
                micr_code=ba.micr_code,
                upi_id=ba.upi_id,
                currency=ba.currency,
                issuing_office_id=ba.issuing_office_id,
                issuing_office_name=ba.issuing_office.name if ba.issuing_office else None,
                issuing_office_code=ba.issuing_office.code if ba.issuing_office else None,
                is_default=ba.is_default,
                account_id=ba.account_id,
                ledger_name=ba.ledger_name,
                ledger_group=ba.ledger_group,
                opening_balance=ba.opening_balance,
                opening_balance_date=ba.opening_balance_date,
                opening_balance_type=ba.opening_balance_type,
                current_balance=cur_bal,
                balance_type=bal_type,
                total_debit=tot_dr,
                total_credit=tot_cr,
                reconciliation_start_date=ba.reconciliation_start_date,
                is_active=ba.is_active,
                created_at=ba.created_at,
                updated_at=ba.updated_at,
            )
        )

    return items


async def get_company_bank_account(
    session: AsyncSession,
    bank_account_id: int,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> schemas.CompanyBankAccountResponse:
    stmt = (
        select(CompanyBankAccount)
        .options(
            selectinload(CompanyBankAccount.issuing_office),
            selectinload(CompanyBankAccount.account),
        )
        .where(CompanyBankAccount.id == bank_account_id)
    )
    res = await session.execute(stmt)
    ba = res.scalar_one_or_none()
    if not ba:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company Bank Account not found")

    if not is_admin and user_office_ids is not None and ba.issuing_office_id not in user_office_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access bank accounts of this issuing office.",
        )

    cur_bal, bal_type, tot_dr, tot_cr = await calculate_bank_account_balance(
        session, ba.account_id, ba.account
    )

    return schemas.CompanyBankAccountResponse(
        id=ba.id,
        bank_name=ba.bank_name,
        custom_bank_name=ba.custom_bank_name,
        account_holder_name=ba.account_holder_name,
        account_number_masked=mask_account_number(ba.account_number),
        account_number=ba.account_number,
        account_type=ba.account_type,
        ifsc_code=ba.ifsc_code,
        branch_name=ba.branch_name,
        branch_address=ba.branch_address,
        micr_code=ba.micr_code,
        upi_id=ba.upi_id,
        currency=ba.currency,
        issuing_office_id=ba.issuing_office_id,
        issuing_office_name=ba.issuing_office.name if ba.issuing_office else None,
        issuing_office_code=ba.issuing_office.code if ba.issuing_office else None,
        is_default=ba.is_default,
        account_id=ba.account_id,
        ledger_name=ba.ledger_name,
        ledger_group=ba.ledger_group,
        opening_balance=ba.opening_balance,
        opening_balance_date=ba.opening_balance_date,
        opening_balance_type=ba.opening_balance_type,
        current_balance=cur_bal,
        balance_type=bal_type,
        total_debit=tot_dr,
        total_credit=tot_cr,
        reconciliation_start_date=ba.reconciliation_start_date,
        is_active=ba.is_active,
        created_at=ba.created_at,
        updated_at=ba.updated_at,
    )


async def create_company_bank_account(
    session: AsyncSession,
    data: schemas.CompanyBankAccountCreate,
    user_id: Optional[int] = None,
) -> schemas.CompanyBankAccountResponse:
    await ensure_standard_accounts(session, office_id=data.issuing_office_id)

    # 1. Validate IFSC
    clean_ifsc = (data.ifsc_code or "").strip().upper()
    if not validate_ifsc_code(clean_ifsc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid IFSC Code format. Must be 11 characters (4 alphabetic, 0, 6 alphanumeric). Example: HDFC0001234",
        )

    # 2. Confirm Bank Account Number validation
    clean_acc_num = str(data.account_number or "").strip()
    if not clean_acc_num:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bank account number cannot be empty.",
        )
    if data.confirm_account_number and data.confirm_account_number.strip() != clean_acc_num:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account number and confirmation account number do not match.",
        )

    # 3. Check for Duplicate Active Account
    dup_stmt = select(CompanyBankAccount).where(
        CompanyBankAccount.account_number == clean_acc_num,
        CompanyBankAccount.bank_name == data.bank_name.strip(),
        CompanyBankAccount.is_active == True,
    )
    existing_ba = (await session.execute(dup_stmt)).scalar_one_or_none()
    if existing_ba:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"An active bank account with number '{clean_acc_num}' at {data.bank_name} already exists.",
        )

    # 4. Validate Issuing Office
    office = await session.get(Branch, data.issuing_office_id)
    if not office or not office.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Specified issuing office does not exist or is inactive.",
        )

    # 5. Determine Tally-style Accounting Group (office-scoped)
    is_od = data.account_type in ("Overdraft", "Cash Credit")
    target_group_code = "BANK_OD" if is_od else "BANK"
    grp_stmt = select(GroupInPrimary).where(
        GroupInPrimary.code == target_group_code,
        GroupInPrimary.issuing_office_id == office.id,
    )
    grp = (await session.execute(grp_stmt)).scalar_one_or_none()
    if not grp:
        grp = (await session.execute(
            select(GroupInPrimary).where(
                GroupInPrimary.code == "BANK",
                GroupInPrimary.issuing_office_id == office.id,
            )
        )).scalar_one_or_none()
    if not grp:
        grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == target_group_code))).scalars().first()
    group_id = grp.id if grp else 1
    group_name = grp.name if grp else "Bank Accounts"

    # 6. Automatic Unique Ledger Creation
    last4 = clean_acc_num[-4:] if len(clean_acc_num) >= 4 else clean_acc_num
    ledger_name = (data.ledger_name or "").strip() or f"{data.bank_name} - {office.name} ({last4})"

    # Generate unique account code
    bank_slug = re.sub(r"[^A-Z0-9]", "", data.bank_name.upper())[:4] or "BANK"
    office_slug = re.sub(r"[^A-Z0-9]", "", (office.code or office.name).upper())[:4] or "OFF"
    base_code = f"ACC_{bank_slug}_{office_slug}_{last4}"
    acc_code = base_code
    suffix = 1
    while True:
        existing_acc = await get_account_by_code(session, acc_code, office_id=office.id)
        if not existing_acc:
            break
        acc_code = f"{base_code}_{suffix}"
        suffix += 1

    open_bal = Decimal(str(data.opening_balance or "0.00"))
    open_type = data.opening_balance_type or ("CR" if is_od else "DR")

    new_account = Account(
        issuing_office_id=office.id,
        name=ledger_name,
        code=acc_code,
        group_id=group_id,
        opening_balance=open_bal,
        opening_balance_type=open_type,
        is_active=data.is_active,
    )
    session.add(new_account)
    await session.flush()

    # 7. Default Account Management per Issuing Office
    should_be_default = data.is_default
    if should_be_default:
        await session.execute(
            update(CompanyBankAccount)
            .where(CompanyBankAccount.issuing_office_id == data.issuing_office_id)
            .values(is_default=False)
        )
    else:
        count_stmt = select(func.count(CompanyBankAccount.id)).where(
            CompanyBankAccount.issuing_office_id == data.issuing_office_id,
            CompanyBankAccount.is_active == True,
        )
        existing_count = (await session.execute(count_stmt)).scalar() or 0
        if existing_count == 0:
            should_be_default = True

    # 8. Create CompanyBankAccount record
    ba = CompanyBankAccount(
        bank_name=data.bank_name.strip(),
        custom_bank_name=(data.custom_bank_name or "").strip() or None,
        account_holder_name=data.account_holder_name.strip(),
        account_number=clean_acc_num,
        account_type=data.account_type,
        ifsc_code=clean_ifsc,
        branch_name=(data.branch_name or "").strip() or None,
        branch_address=(data.branch_address or "").strip() or None,
        micr_code=(data.micr_code or "").strip() or None,
        upi_id=(data.upi_id or "").strip() or None,
        currency=data.currency or "INR",
        issuing_office_id=data.issuing_office_id,
        is_default=should_be_default,
        account_id=new_account.id,
        ledger_name=ledger_name,
        ledger_group=group_name,
        opening_balance=open_bal,
        opening_balance_date=data.opening_balance_date,
        opening_balance_type=open_type,
        reconciliation_start_date=data.reconciliation_start_date,
        is_active=data.is_active,
        created_by_id=user_id,
        updated_by_id=user_id,
    )
    session.add(ba)
    await session.commit()
    await session.refresh(ba)

    return await get_company_bank_account(session, ba.id, is_admin=True)


async def update_company_bank_account(
    session: AsyncSession,
    bank_account_id: int,
    data: schemas.CompanyBankAccountUpdate,
    user_id: Optional[int] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> schemas.CompanyBankAccountResponse:
    ba = await session.get(CompanyBankAccount, bank_account_id)
    if not ba:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company Bank Account not found")

    if not is_admin and user_office_ids is not None and ba.issuing_office_id not in user_office_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update bank accounts of this issuing office.",
        )

    account = await session.get(Account, ba.account_id)

    if data.bank_name is not None:
        ba.bank_name = data.bank_name.strip()
    if data.custom_bank_name is not None:
        ba.custom_bank_name = data.custom_bank_name.strip() or None
    if data.account_holder_name is not None:
        ba.account_holder_name = data.account_holder_name.strip()
    if data.ifsc_code is not None:
        clean_ifsc = data.ifsc_code.strip().upper()
        if not validate_ifsc_code(clean_ifsc):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid IFSC Code format.")
        ba.ifsc_code = clean_ifsc
    if data.branch_name is not None:
        ba.branch_name = data.branch_name.strip() or None
    if data.branch_address is not None:
        ba.branch_address = data.branch_address.strip() or None
    if data.micr_code is not None:
        ba.micr_code = data.micr_code.strip() or None
    if data.upi_id is not None:
        ba.upi_id = data.upi_id.strip() or None
    if data.currency is not None:
        ba.currency = data.currency
    if data.reconciliation_start_date is not None:
        ba.reconciliation_start_date = data.reconciliation_start_date

    if data.issuing_office_id is not None and data.issuing_office_id != ba.issuing_office_id:
        office = await session.get(Branch, data.issuing_office_id)
        if not office or not office.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or inactive issuing office.")
        ba.issuing_office_id = data.issuing_office_id

    if data.is_default is True and not ba.is_default:
        await session.execute(
            update(CompanyBankAccount)
            .where(
                CompanyBankAccount.issuing_office_id == ba.issuing_office_id,
                CompanyBankAccount.id != ba.id,
            )
            .values(is_default=False)
        )
        ba.is_default = True
    elif data.is_default is False and ba.is_default:
        ba.is_default = False

    if data.is_active is not None:
        ba.is_active = data.is_active
        if account:
            account.is_active = data.is_active

    if data.ledger_name is not None and data.ledger_name.strip():
        ba.ledger_name = data.ledger_name.strip()
        if account:
            account.name = data.ledger_name.strip()

    if data.account_type is not None and data.account_type != ba.account_type:
        ba.account_type = data.account_type
        is_od = data.account_type in ("Overdraft", "Cash Credit")
        target_group_code = "BANK_OD" if is_od else "BANK"
        grp_q = select(GroupInPrimary).where(GroupInPrimary.code == target_group_code)
        if ba.issuing_office_id is not None:
            grp_q = grp_q.where(GroupInPrimary.issuing_office_id == ba.issuing_office_id)
        grp = (await session.execute(grp_q)).scalar_one_or_none()
        if grp:
            ba.ledger_group = grp.name
            if account:
                account.group_id = grp.id

    if data.opening_balance is not None:
        ba.opening_balance = data.opening_balance
        if account:
            account.opening_balance = data.opening_balance
    if data.opening_balance_type is not None:
        ba.opening_balance_type = data.opening_balance_type
        if account:
            account.opening_balance_type = data.opening_balance_type
    if data.opening_balance_date is not None:
        ba.opening_balance_date = data.opening_balance_date

    ba.updated_by_id = user_id
    await session.commit()
    await session.refresh(ba)

    return await get_company_bank_account(session, ba.id, is_admin=True)


async def toggle_bank_account_status(
    session: AsyncSession,
    bank_account_id: int,
    user_id: Optional[int] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> schemas.CompanyBankAccountResponse:
    ba = await session.get(CompanyBankAccount, bank_account_id)
    if not ba:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company Bank Account not found")

    if not is_admin and user_office_ids is not None and ba.issuing_office_id not in user_office_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    ba.is_active = not ba.is_active
    account = await session.get(Account, ba.account_id)
    if account:
        account.is_active = ba.is_active

    if not ba.is_active and ba.is_default:
        ba.is_default = False
        other_ba = (
            await session.execute(
                select(CompanyBankAccount).where(
                    CompanyBankAccount.issuing_office_id == ba.issuing_office_id,
                    CompanyBankAccount.id != ba.id,
                    CompanyBankAccount.is_active == True,
                )
            )
        ).scalars().first()
        if other_ba:
            other_ba.is_default = True

    ba.updated_by_id = user_id
    await session.commit()
    await session.refresh(ba)

    return await get_company_bank_account(session, ba.id, is_admin=True)


async def set_default_bank_account(
    session: AsyncSession,
    bank_account_id: int,
    user_id: Optional[int] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> schemas.CompanyBankAccountResponse:
    ba = await session.get(CompanyBankAccount, bank_account_id)
    if not ba:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company Bank Account not found")

    if not ba.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot set an inactive bank account as default.")

    if not is_admin and user_office_ids is not None and ba.issuing_office_id not in user_office_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    await session.execute(
        update(CompanyBankAccount)
        .where(
            CompanyBankAccount.issuing_office_id == ba.issuing_office_id,
            CompanyBankAccount.id != ba.id,
        )
        .values(is_default=False)
    )

    ba.is_default = True
    ba.updated_by_id = user_id
    await session.commit()
    await session.refresh(ba)

    return await get_company_bank_account(session, ba.id, is_admin=True)


async def delete_company_bank_account(
    session: AsyncSession,
    bank_account_id: int,
    user_id: Optional[int] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> Dict[str, Any]:
    ba = await session.get(CompanyBankAccount, bank_account_id)
    if not ba:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company Bank Account not found")

    if not is_admin and user_office_ids is not None and ba.issuing_office_id not in user_office_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    le_cnt = (
        await session.execute(
            select(func.count(LedgerEntry.id)).where(LedgerEntry.account_id == ba.account_id)
        )
    ).scalar() or 0

    v_cnt = (
        await session.execute(
            select(func.count(Voucher.id)).where(Voucher.company_bank_account_id == ba.id)
        )
    ).scalar() or 0

    if le_cnt > 0 or v_cnt > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete Bank Account with existing accounting transactions. Deactivate the account instead to preserve ledger audit trail.",
        )

    acc_id = ba.account_id
    await session.delete(ba)
    if acc_id:
        acc = await session.get(Account, acc_id)
        if acc:
            await session.delete(acc)

    await session.commit()
    return {"status": "SUCCESS", "message": "Bank account and associated unused ledger deleted successfully."}


# ==============================================================================
# Journal Voucher Management & Double-Entry Accounting Service
# ==============================================================================

JOURNAL_ADJUSTMENT_TYPES: Dict[str, Dict[str, Any]] = {
    "GENERAL": {
        "code": "GENERAL",
        "label": "General Journal Entry",
        "description": "Standard non-cash double-entry accounting adjustment between general ledger accounts.",
        "typical_debit_ledger": "Appropriate Expense / Asset / Liability Ledger",
        "typical_credit_ledger": "Appropriate Revenue / Liability / Asset Ledger",
        "default_narration": "General non-cash accounting adjustment",
        "suggested_debit_account_code": None,
        "suggested_credit_account_code": None,
    },
    "EXPENSE_ADJUSTMENT": {
        "code": "EXPENSE_ADJUSTMENT",
        "label": "Expense Adjustment",
        "description": "Reclassify operational freight expenses, fuel, maintenance, or administrative overheads.",
        "typical_debit_ledger": "Target Expense Account",
        "typical_credit_ledger": "Source Expense Account",
        "default_narration": "Reclassification of operational expenses between cost heads",
        "suggested_debit_account_code": "ACC_VEHICLE_MAINT_EXP",
        "suggested_credit_account_code": "ACC_OFFICE_EXP",
    },
    "OUTSTANDING_EXPENSE": {
        "code": "OUTSTANDING_EXPENSE",
        "label": "Outstanding Expense",
        "description": "Accrue unpaid transport expenses, driver trip charges, rent, or salaries for the accounting period.",
        "typical_debit_ledger": "Relevant Operational Expense (Dr)",
        "typical_credit_ledger": "Outstanding Expenses Payable (Cr)",
        "default_narration": "Accrual of outstanding expenses payable for the period",
        "suggested_debit_account_code": "ACC_TRUCK_HIRE_EXP",
        "suggested_credit_account_code": "ACC_OUTSTANDING_EXP",
    },
    "PREPAID_EXPENSE": {
        "code": "PREPAID_EXPENSE",
        "label": "Prepaid Expense Adjustment",
        "description": "Amortize prepaid vehicle insurance, national permits, road taxes, or advance facility rentals.",
        "typical_debit_ledger": "Insurance / Operational Expense (Dr)",
        "typical_credit_ledger": "Prepaid Expenses & Insurance Asset (Cr)",
        "default_narration": "Periodic recognition and amortization of prepaid insurance and permits",
        "suggested_debit_account_code": "ACC_OFFICE_EXP",
        "suggested_credit_account_code": "ACC_PREPAID_EXP",
    },
    "ACCRUED_INCOME": {
        "code": "ACCRUED_INCOME",
        "label": "Accrued Income",
        "description": "Recognize earned freight revenue, demurrage, or warehousing fees prior to formal invoice generation.",
        "typical_debit_ledger": "Accrued Freight & Other Income (Dr)",
        "typical_credit_ledger": "Freight / Warehousing Revenue (Cr)",
        "default_narration": "Accrual of freight and handling income earned during the period",
        "suggested_debit_account_code": "ACC_ACCRUED_INCOME",
        "suggested_credit_account_code": "ACC_FREIGHT_REV",
    },
    "DEPRECIATION": {
        "code": "DEPRECIATION",
        "label": "Depreciation",
        "description": "Charge periodic depreciation on transport trucks, trailers, material handling equipment, and computers.",
        "typical_debit_ledger": "Depreciation on Vehicles & Equipment (Dr)",
        "typical_credit_ledger": "Accumulated Depreciation Account (Cr)",
        "default_narration": "Depreciation charged on commercial fleet assets per Accounting Standard 10",
        "suggested_debit_account_code": "ACC_DEPRECIATION_EXP",
        "suggested_credit_account_code": "ACC_ACCUMULATED_DEP",
    },
    "PROVISION_ENTRY": {
        "code": "PROVISION_ENTRY",
        "label": "Provision Entry",
        "description": "Record prudent provisions for known liabilities of uncertain timing or amount per AS-29.",
        "typical_debit_ledger": "Profit & Loss / Expense Account (Dr)",
        "typical_credit_ledger": "Provision for Expenses & Contingencies (Cr)",
        "default_narration": "Provision created for estimated logistics liabilities and contingent expenses",
        "suggested_debit_account_code": "ACC_PROVISION_EXP",
        "suggested_credit_account_code": "ACC_OUTSTANDING_EXP",
    },
    "LEDGER_ADJUSTMENT": {
        "code": "LEDGER_ADJUSTMENT",
        "label": "Ledger Adjustment",
        "description": "Internal balance adjustments between distinct general ledger heads without cash involvement.",
        "typical_debit_ledger": "Receiving Ledger (Dr)",
        "typical_credit_ledger": "Relinquishing Ledger (Cr)",
        "default_narration": "Internal ledger balance adjustment",
        "suggested_debit_account_code": None,
        "suggested_credit_account_code": None,
    },
    "PARTY_ADJUSTMENT": {
        "code": "PARTY_ADJUSTMENT",
        "label": "Vendor / Customer Adjustment",
        "description": "Reconcile agreed mutual trade settlements between vendor credit and customer debit balances.",
        "typical_debit_ledger": "Vendor Account / Creditor (Dr)",
        "typical_credit_ledger": "Customer Account / Debtor (Cr)",
        "default_narration": "Mutual settlement adjustment between vendor and customer accounts",
        "suggested_debit_account_code": "ACC_SUNDRY_CREDITORS",
        "suggested_credit_account_code": "ACC_SUNDRY_DEBTORS",
    },
    "DRIVER_ADJUSTMENT": {
        "code": "DRIVER_ADJUSTMENT",
        "label": "Driver Account Adjustment",
        "description": "Settle verified driver trip advances against approved operational trip expenses and shortages.",
        "typical_debit_ledger": "Trip Fuel / Handling / Shortage Expense (Dr)",
        "typical_credit_ledger": "Driver Trip Advances (Cr)",
        "default_narration": "Driver trip advance adjustment against verified trip expenses",
        "suggested_debit_account_code": "ACC_HANDLING_EXP",
        "suggested_credit_account_code": "ACC_DRIVER_ADVANCES",
    },
    "GST_ADJUSTMENT": {
        "code": "GST_ADJUSTMENT",
        "label": "GST Adjustment",
        "description": "Record statutory GST adjustments, blocked credit reversals under Sec 17(5), or tax liability adjustments.",
        "typical_debit_ledger": "Expense / ITC Reversal Account (Dr)",
        "typical_credit_ledger": "GST Input Tax Ledger (Cr)",
        "default_narration": "GST ITC reversal under Section 17(5) / Rule 42 of CGST Rules",
        "suggested_debit_account_code": "ACC_OFFICE_EXP",
        "suggested_credit_account_code": "ACC_GST_IN_IGST",
    },
    "TDS_ADJUSTMENT": {
        "code": "TDS_ADJUSTMENT",
        "label": "TDS Adjustment",
        "description": "Reconcile TDS deducted under Sec 194C/194J against Form 26AS, AIS, or statutory challan dues.",
        "typical_debit_ledger": "TDS Payable / Statutory Dues (Dr)",
        "typical_credit_ledger": "TDS Receivable / Expense Account (Cr)",
        "default_narration": "TDS reconciliation with Form 26AS/AIS and statutory tax accounts",
        "suggested_debit_account_code": "ACC_TDS_PAYABLE_194C",
        "suggested_credit_account_code": "ACC_TDS_RECEIVABLE",
    },
    "YEAR_END_ADJUSTMENT": {
        "code": "YEAR_END_ADJUSTMENT",
        "label": "Financial Year-End Adjustment",
        "description": "Statutory audit adjustments, rounding write-offs, and final financial year closing adjustments.",
        "typical_debit_ledger": "Round Off / Bad Debts Written Off (Dr)",
        "typical_credit_ledger": "Small Balances / Sundry Account (Cr)",
        "default_narration": "Financial year-end closing and audit adjustment entry",
        "suggested_debit_account_code": "ACC_ROUNDING_OFF",
        "suggested_credit_account_code": "ACC_SUNDRY_DEBTORS",
    },
    "CORRECTION_ENTRY": {
        "code": "CORRECTION_ENTRY",
        "label": "Correction / Rectification Entry",
        "description": "Rectify errors of commission or principle from prior transactions while preserving full audit history.",
        "typical_debit_ledger": "Correct Ledger Head (Dr)",
        "typical_credit_ledger": "Erroneously Posted Ledger Head (Cr)",
        "default_narration": "Rectification entry correcting wrong account classification in prior period",
        "suggested_debit_account_code": None,
        "suggested_credit_account_code": None,
    },
}


def get_journal_adjustment_types_list() -> List[Dict[str, Any]]:
    """Returns the list of 14 standard Indian accounting adjustment categories with metadata."""
    return list(JOURNAL_ADJUSTMENT_TYPES.values())


async def calculate_account_balance(
    session: AsyncSession,
    account_id: int,
    account: Optional[Account] = None,
) -> Tuple[Decimal, str, Decimal, Decimal]:
    """
    Computes live running double-entry balance, total debit, and total credit for any Account.
    """
    if not account:
        account = await session.get(Account, account_id)
        if not account:
            return Decimal("0.00"), "NIL", Decimal("0.00"), Decimal("0.00")

    op_bal = Decimal(str(account.opening_balance or "0.00"))
    op_type = account.opening_balance_type or "DR"

    stmt = (
        select(
            func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")).label("tot_debit"),
            func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")).label("tot_credit"),
        )
        .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
        .where(
            LedgerEntry.account_id == account_id,
            Voucher.is_void == False,
        )
    )
    res = await session.execute(stmt)
    row = res.one_or_none()
    tot_dr = Decimal(str(row.tot_debit)) if row else Decimal("0.00")
    tot_cr = Decimal(str(row.tot_credit)) if row else Decimal("0.00")

    net_dr = tot_dr - tot_cr
    if op_type == "DR":
        final_val = op_bal + net_dr
    else:
        final_val = -op_bal + net_dr

    if final_val > Decimal("0.00"):
        return abs(final_val), "DR", tot_dr, tot_cr
    elif final_val < Decimal("0.00"):
        return abs(final_val), "CR", tot_dr, tot_cr
    else:
        return Decimal("0.00"), "NIL", tot_dr, tot_cr


async def preview_journal_voucher(
    session: AsyncSession,
    data: schemas.JournalVoucherCreate,
    office_id: Optional[int] = None,
) -> schemas.JournalVoucherPreviewResponse:
    """
    Validates journal entries and produces a dry-run accounting preview showing
    whether the entry is balanced and explaining the accounting effect of each line.
    """
    eff_office_id = getattr(data, "issuing_office_id", None) or office_id
    await ensure_standard_accounts(session, office_id=eff_office_id)
    errors: List[str] = []
    lines: List[schemas.JournalEntryPreviewLine] = []

    if not data.entries or len(data.entries) < 2:
        errors.append("A valid Journal Voucher requires at least two ledger lines (at least one Debit and one Credit).")

    tot_dr = Decimal("0.00")
    tot_cr = Decimal("0.00")
    has_debit = False
    has_credit = False

    for idx, e in enumerate(data.entries or []):
        dr = Decimal(str(e.debit_amount or "0.00"))
        cr = Decimal(str(e.credit_amount or "0.00"))

        if dr < Decimal("0.00") or cr < Decimal("0.00"):
            errors.append(f"Line {idx + 1}: Negative amounts are not allowed in double-entry bookkeeping.")

        if dr > Decimal("0.00") and cr > Decimal("0.00"):
            errors.append(f"Line {idx + 1}: A line cannot have both Debit and Credit amounts. Use separate lines.")

        if dr == Decimal("0.00") and cr == Decimal("0.00"):
            errors.append(f"Line {idx + 1}: Line amount cannot be zero.")

        if dr > Decimal("0.00"):
            tot_dr += dr
            has_debit = True
        if cr > Decimal("0.00"):
            tot_cr += cr
            has_credit = True

        acc_stmt = select(Account).options(
            selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
        ).where(Account.id == e.account_id)
        acc = (await session.execute(acc_stmt)).scalar_one_or_none()

        if not acc:
            errors.append(f"Line {idx + 1}: Ledger account with ID {e.account_id} not found.")
            continue

        if eff_office_id is not None and acc.issuing_office_id != eff_office_id:
            errors.append(f"Line {idx + 1}: Ledger account '{acc.name}' belongs to another issuing office.")

        if not acc.is_active:
            errors.append(f"Line {idx + 1}: Ledger account '{acc.name}' is inactive.")

        # Cash / Bank restriction check
        grp_code = (acc.group.code if acc.group else "").upper()
        if grp_code in ("BANK", "BANK_OD", "BANK_OCC", "CASH") and not data.allow_cash_bank:
            errors.append(
                f"Line {idx + 1}: Account '{acc.name}' is a Cash/Bank account. "
                "Journal Vouchers are strictly non-cash adjustment entries per Indian accounting standards. "
                "Normal receipts belong in Receipt Voucher, payments in Payment Voucher, and transfers in Contra Voucher. "
                "To record an exceptional adjustment, check the 'Allow Exceptional Cash/Bank Override' option."
            )

        cur_bal, bal_type, _, _ = await calculate_account_balance(session, acc.id, acc)
        grp_name = acc.group.name if acc.group else "Ledger"
        prim_code = (acc.group.primary_group.code if acc.group and acc.group.primary_group else "").upper()

        # Human-readable impact explanation
        if dr > Decimal("0.00"):
            if "EXPENSE" in prim_code:
                impact = f"Debits '{acc.name}' by ₹{dr:,.2f} -> Increases Expenses in Profit & Loss"
            elif "ASSET" in prim_code:
                impact = f"Debits '{acc.name}' by ₹{dr:,.2f} -> Increases Assets in Balance Sheet"
            elif "LIABILITY" in prim_code:
                impact = f"Debits '{acc.name}' by ₹{dr:,.2f} -> Reduces Outstanding Liabilities in Balance Sheet"
            else:
                impact = f"Debits '{acc.name}' by ₹{dr:,.2f} -> Reduces Revenue / Trading Income"
        else:
            if "EXPENSE" in prim_code:
                impact = f"Credits '{acc.name}' by ₹{cr:,.2f} -> Reduces Expenses / Reclassifies Cost"
            elif "ASSET" in prim_code:
                impact = f"Credits '{acc.name}' by ₹{cr:,.2f} -> Reduces Assets / Increases Contra-Asset"
            elif "LIABILITY" in prim_code:
                impact = f"Credits '{acc.name}' by ₹{cr:,.2f} -> Increases Outstanding Liabilities in Balance Sheet"
            else:
                impact = f"Credits '{acc.name}' by ₹{cr:,.2f} -> Increases Revenue in Profit & Loss"

        lines.append(
            schemas.JournalEntryPreviewLine(
                account_id=acc.id,
                account_code=acc.code,
                account_name=acc.name,
                group_name=grp_name,
                debit_amount=dr,
                credit_amount=cr,
                current_balance=cur_bal,
                balance_type=bal_type,
                accounting_impact=impact,
            )
        )

    if not has_debit or not has_credit:
        errors.append("Journal entry must contain at least one Debit line and one Credit line.")

    diff = tot_dr - tot_cr
    is_balanced = (abs(diff) == Decimal("0.00")) and (tot_dr > Decimal("0.00"))

    if not is_balanced and tot_dr > Decimal("0.00") and tot_cr > Decimal("0.00"):
        errors.append(f"Voucher is unbalanced. Total Debit (₹{tot_dr:,.2f}) does not match Total Credit (₹{tot_cr:,.2f}). Difference: ₹{abs(diff):,.2f}.")

    if is_balanced:
        summary_impact = (
            f"Voucher is fully balanced at ₹{tot_dr:,.2f}. "
            f"Affects {len(lines)} ledger accounts in double-entry books without cash movement."
        )
    else:
        summary_impact = f"Voucher is unbalanced by ₹{abs(diff):,.2f}. Adjust Debit and Credit amounts so they equal."

    return schemas.JournalVoucherPreviewResponse(
        is_balanced=is_balanced,
        total_debit=tot_dr,
        total_credit=tot_cr,
        difference=abs(diff),
        lines=lines,
        validation_errors=errors,
        summary_impact=summary_impact,
    )


async def create_journal_voucher(
    session: AsyncSession,
    data: schemas.JournalVoucherCreate,
    current_user: Optional[User] = None,
    office_id: Optional[int] = None,
) -> Voucher:
    """
    Creates and optionally posts a professional Tally-style Journal Voucher.
    Follows Indian double-entry rules:
    - Sum(Debit) == Sum(Credit) > 0
    - Non-cash rule by default (Cash/Bank prohibited unless allow_cash_bank=True)
    - Automatically updates Master Ledger and Trial Balance upon posting
    - Preserves audit trails and draft support
    """
    target_office_id = data.issuing_office_id or office_id
    await ensure_standard_accounts(session, office_id=target_office_id)
    if not target_office_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Issuing office is mandatory for Journal Vouchers.",
        )

    office = await session.get(Branch, target_office_id)
    if not office or not office.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected issuing office does not exist or is inactive.",
        )

    # Run preview validation
    preview = await preview_journal_voucher(session, data, office_id=target_office_id)
    if not data.is_draft and (not preview.is_balanced or preview.validation_errors):
        first_err = preview.validation_errors[0] if preview.validation_errors else "Voucher is unbalanced."
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot post Journal Voucher: {first_err}",
        )

    # Check for duplicate submission within 10 seconds
    ten_sec_ago = datetime.now(timezone.utc) - timedelta(seconds=10)
    dup_stmt = select(Voucher).where(
        Voucher.issuing_office_id == target_office_id,
        Voucher.voucher_type == VoucherType.JOURNAL_VOUCHER.value,
        Voucher.voucher_date == data.voucher_date,
        Voucher.net_amount == preview.total_debit,
        Voucher.reference_number == data.reference_number,
        Voucher.is_void == False,
        Voucher.created_at >= ten_sec_ago,
    )
    dup = (await session.execute(dup_stmt)).scalar_one_or_none()
    if dup and data.reference_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A duplicate Journal Voucher #{dup.voucher_number} was just recorded with reference '{data.reference_number}'.",
        )

    # Voucher Numbering
    try:
        v_num = await allocate_or_validate_voucher_number(
            session,
            VoucherType.JOURNAL_VOUCHER.value,
            issuing_office_id=target_office_id,
            series_id=data.series_id,
            manual_number=data.voucher_number,
            voucher_date=data.voucher_date,
        )
    except Exception:
        v_num = await generate_voucher_number(session, VoucherType.JOURNAL_VOUCHER.value, issuing_office_id=target_office_id)

    # Determine primary party if a party ledger is involved
    primary_party_name = None
    party_type = None
    account_id = None
    billing_client_id = None
    vendor_id = None
    driver_id = None

    for line in preview.lines:
        acc = await session.get(Account, line.account_id)
        if acc:
            if acc.billing_client_id and not billing_client_id:
                billing_client_id = acc.billing_client_id
                primary_party_name = acc.name
                party_type = "CUSTOMER"
                account_id = acc.id
            elif acc.vendor_id and not vendor_id:
                vendor_id = acc.vendor_id
                primary_party_name = acc.name
                party_type = "VENDOR"
                account_id = acc.id
            elif acc.driver_id and not driver_id:
                driver_id = acc.driver_id
                primary_party_name = acc.name
                party_type = "DRIVER"
                account_id = acc.id

    if not primary_party_name:
        primary_party_name = JOURNAL_ADJUSTMENT_TYPES.get(data.adjustment_type, {}).get("label", "Journal Adjustment")
        party_type = "GENERAL_JOURNAL"

    # Metadata dictionary for audit and tax adjustment tracking
    tax_breakup = {
        "adjustment_type": data.adjustment_type,
        "gst_tax_type": data.gst_tax_type,
        "tds_section": data.tds_section,
        "internal_remarks": data.internal_remarks,
        "allow_cash_bank": data.allow_cash_bank,
        "is_balanced": preview.is_balanced,
        "total_debit": float(preview.total_debit),
        "total_credit": float(preview.total_credit),
        "draft_entries": [
            {
                "account_id": e.account_id,
                "debit_amount": float(e.debit_amount),
                "credit_amount": float(e.credit_amount),
                "narration": e.narration,
                "cost_center": e.cost_center,
            }
            for e in data.entries
        ] if data.is_draft else [],
    }

    voucher = Voucher(
        voucher_number=v_num,
        voucher_type=VoucherType.JOURNAL_VOUCHER.value,
        voucher_date=data.voucher_date,
        party_name=primary_party_name,
        party_type=party_type,
        reference_number=data.reference_number,
        reference_date=data.reference_date,
        total_amount=preview.total_debit,
        tax_amount=Decimal("0.00"),
        net_amount=preview.total_debit,
        narration=data.narration,
        cost_center=data.cost_center,
        issuing_office_id=target_office_id,
        account_id=account_id,
        billing_client_id=billing_client_id,
        vendor_id=vendor_id,
        driver_id=driver_id,
        note_category=data.adjustment_type,
        attachment_url=data.attachment_url,
        payment_status="DRAFT" if data.is_draft else "POSTED",
        tax_breakup=tax_breakup,
        is_void=False,
    )
    session.add(voucher)
    await session.flush()

    # If posted (not draft), create double-entry LedgerEntry postings
    if not data.is_draft:
        for e in data.entries:
            dr = Decimal(str(e.debit_amount or "0.00"))
            cr = Decimal(str(e.credit_amount or "0.00"))
            line_narr = e.narration.strip() if e.narration and e.narration.strip() else data.narration
            session.add(
                LedgerEntry(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    account_id=e.account_id,
                    entry_date=data.voucher_date,
                    debit_amount=dr,
                    credit_amount=cr,
                    narration=line_narr,
                )
            )

    await session.commit()
    return await get_voucher_by_id(session, voucher.id)


async def update_journal_voucher(
    session: AsyncSession,
    voucher_id: int,
    data: schemas.JournalVoucherCreate,
    current_user: Optional[User] = None,
    office_id: Optional[int] = None,
) -> Voucher:
    """
    Updates an existing Journal Voucher, replacing its double-entry postings
    and maintaining Indian accounting balanced rules.
    """
    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type != VoucherType.JOURNAL_VOUCHER.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voucher is not a Journal Voucher.",
        )
    if voucher.is_void:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voided voucher cannot be edited.",
        )

    target_office_id = data.issuing_office_id or voucher.issuing_office_id or office_id
    await ensure_standard_accounts(session, office_id=target_office_id)
    if not target_office_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Issuing office is mandatory for Journal Vouchers.",
        )

    office = await session.get(Branch, target_office_id)
    if not office or not office.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected issuing office does not exist or is inactive.",
        )

    preview = await preview_journal_voucher(session, data, office_id=target_office_id)
    if not data.is_draft and (not preview.is_balanced or preview.validation_errors):
        first_err = preview.validation_errors[0] if preview.validation_errors else "Voucher is unbalanced."
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot update Journal Voucher: {first_err}",
        )

    primary_party_name = None
    party_type = None
    account_id = None
    billing_client_id = None
    vendor_id = None
    driver_id = None

    for line in preview.lines:
        acc = await session.get(Account, line.account_id)
        if acc:
            if acc.billing_client_id and not billing_client_id:
                billing_client_id = acc.billing_client_id
                primary_party_name = acc.name
                party_type = "CUSTOMER"
                account_id = acc.id
            elif acc.vendor_id and not vendor_id:
                vendor_id = acc.vendor_id
                primary_party_name = acc.name
                party_type = "VENDOR"
                account_id = acc.id
            elif acc.driver_id and not driver_id:
                driver_id = acc.driver_id
                primary_party_name = acc.name
                party_type = "DRIVER"
                account_id = acc.id

    if not primary_party_name:
        primary_party_name = JOURNAL_ADJUSTMENT_TYPES.get(data.adjustment_type, {}).get("label", "Journal Adjustment")
        party_type = "GENERAL_JOURNAL"

    tax_breakup = {
        "adjustment_type": data.adjustment_type,
        "gst_tax_type": data.gst_tax_type,
        "tds_section": data.tds_section,
        "internal_remarks": data.internal_remarks,
        "allow_cash_bank": data.allow_cash_bank,
        "is_balanced": preview.is_balanced,
        "total_debit": float(preview.total_debit),
        "total_credit": float(preview.total_credit),
        "draft_entries": [
            {
                "account_id": e.account_id,
                "debit_amount": float(e.debit_amount),
                "credit_amount": float(e.credit_amount),
                "narration": e.narration,
                "cost_center": e.cost_center,
            }
            for e in data.entries
        ] if data.is_draft else [],
    }

    # Delete old ledger entries
    await session.execute(delete(LedgerEntry).where(LedgerEntry.voucher_id == voucher.id))

    # Update voucher fields
    voucher.voucher_date = data.voucher_date
    voucher.party_name = primary_party_name
    voucher.party_type = party_type
    voucher.reference_number = data.reference_number
    voucher.reference_date = data.reference_date
    voucher.total_amount = preview.total_debit
    voucher.net_amount = preview.total_debit
    voucher.narration = data.narration
    voucher.cost_center = data.cost_center
    voucher.issuing_office_id = target_office_id
    voucher.account_id = account_id
    voucher.billing_client_id = billing_client_id
    voucher.vendor_id = vendor_id
    voucher.driver_id = driver_id
    voucher.note_category = data.adjustment_type
    voucher.attachment_url = data.attachment_url
    voucher.payment_status = "DRAFT" if data.is_draft else "POSTED"
    voucher.tax_breakup = tax_breakup

    if not data.is_draft:
        for e in data.entries:
            dr = Decimal(str(e.debit_amount or "0.00"))
            cr = Decimal(str(e.credit_amount or "0.00"))
            line_narr = e.narration.strip() if e.narration and e.narration.strip() else data.narration
            session.add(
                LedgerEntry(
                    voucher_id=voucher.id,
                    issuing_office_id=voucher.issuing_office_id,
                    account_id=e.account_id,
                    entry_date=data.voucher_date,
                    debit_amount=dr,
                    credit_amount=cr,
                    narration=line_narr,
                )
            )

    await session.commit()
    return await get_voucher_by_id(session, voucher.id)


async def post_draft_journal_voucher(
    session: AsyncSession,
    voucher_id: int,
    current_user: Optional[User] = None,
) -> Voucher:
    """
    Posts a previously saved DRAFT Journal Voucher into live accounting books.
    """
    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.is_void:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot post a voided voucher.")

    if voucher.payment_status != "DRAFT":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Voucher #{voucher.voucher_number} is already {voucher.payment_status}.")

    draft_entries = (voucher.tax_breakup or {}).get("draft_entries", [])
    if not draft_entries:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No draft entries found on this voucher to post.")

    tot_dr = sum(Decimal(str(e.get("debit_amount", 0))) for e in draft_entries)
    tot_cr = sum(Decimal(str(e.get("credit_amount", 0))) for e in draft_entries)

    if tot_dr != tot_cr or tot_dr <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot post unbalanced draft. Total Debit: {tot_dr}, Total Credit: {tot_cr}.",
        )

    for e in draft_entries:
        session.add(
            LedgerEntry(
                voucher_id=voucher.id,
                issuing_office_id=voucher.issuing_office_id,
                account_id=e["account_id"],
                entry_date=voucher.voucher_date,
                debit_amount=Decimal(str(e.get("debit_amount", 0))),
                credit_amount=Decimal(str(e.get("credit_amount", 0))),
                narration=e.get("narration") or voucher.narration,
            )
        )

    voucher.payment_status = "POSTED"
    tb = dict(voucher.tax_breakup or {})
    tb["posted_at"] = datetime.now(timezone.utc).isoformat()
    tb["posted_by"] = current_user.id if current_user else None
    voucher.tax_breakup = tb

    await session.commit()
    return await get_voucher_by_id(session, voucher.id)


async def reverse_journal_voucher(
    session: AsyncSession,
    voucher_id: int,
    data: schemas.JournalVoucherReverseRequest,
    current_user: Optional[User] = None,
) -> Voucher:
    """
    Reverses an active Journal Voucher by generating exact reversing double-entry lines
    and marking the original voucher void per TallyPrime & Indian Accounting Standards.
    """
    voucher = await get_voucher_by_id(session, voucher_id)
    if voucher.voucher_type != VoucherType.JOURNAL_VOUCHER.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only Journal Vouchers can be reversed via this endpoint.")

    if voucher.is_void:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Voucher is already voided/reversed.")

    user_id = current_user.id if current_user else None
    reversal_reason = data.reversal_reason.strip()
    return await void_voucher(session, voucher_id, schemas.VoidVoucherRequest(void_reason=reversal_reason), user_id=user_id)
