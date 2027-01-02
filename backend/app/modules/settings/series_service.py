import logging
from datetime import date, datetime
from typing import Optional, List, Dict, Any, Set, Tuple, Union
from sqlalchemy import select, text, or_, case
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.models import SeriesMaster, SeriesCategory
from app.tenant_db.session import current_tenant_company_code
from app.core.errors import AppException

logger = logging.getLogger(__name__)

MANDATORY_MANUAL_DOC_TYPES: Set[str] = set()

DOC_TYPE_ALIASES = {
    "JOB": "JOB",
    "JOB_ORDER": "JOB",
    "TRIP": "JOB",
    "TRIP_ORDER": "JOB",
    "PACKING": "PACKING_JOB",
    "PACKING_JOB": "PACKING_JOB",
    "PJ": "PACKING_JOB",
    "HC": "HIRE_CHALLAN",
    "HIRE_CHALLAN": "HIRE_CHALLAN",
    "LS": "LOADING_SLIP",
    "LOADING_SLIP": "LOADING_SLIP",
    "AR": "ARRIVAL_REPORT",
    "ARRIVAL": "ARRIVAL_REPORT",
    "ARRIVAL_REPORT": "ARRIVAL_REPORT",
    "LR": "LR",
    "INVOICE": "TRANSPORT_INVOICE",
    "TRANSPORT_INVOICE": "TRANSPORT_INVOICE",
    "GENERAL_INVOICE": "GENERAL_INVOICE",
    "ATH_PAYMENT": "PAYMENT_ATH",
    "BTH_PAYMENT": "PAYMENT_BTH",
    "JV": "GENERAL_VOUCHER",
    "TADV": "TRIP_ADVANCE",
    "TRIP_ADVANCE": "TRIP_ADVANCE",
    "PAYMENT_ATD": "TRIP_ADVANCE",
    "TEXP": "TRIP_EXPENSE",
    "TRIP_EXPENSE": "TRIP_EXPENSE",
    "FE": "FASTAG_EXPENSE",
    "FTEXP": "FASTAG_EXPENSE",
    "FASTAG_EXPENSE": "FASTAG_EXPENSE",
}

# Complete catalog of all 17 voucher & document types across Panther TMS
STANDARD_VOUCHER_METADATA: List[Dict[str, Any]] = [
    # 1. Transport Operations Documents
    {
        "document_type": "JOB",
        "code": "JOB",
        "name": "Trip / Job Order (Job Creation)",
        "category_code": "TRANSPORT",
        "category_name": "Transport Documents",
        "prefix": "JOB-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Freight trip booking and load dispatch job order.",
    },
    {
        "document_type": "PACKING_JOB",
        "code": "PKG",
        "name": "Packing Job (Job Creation)",
        "category_code": "TRANSPORT",
        "category_name": "Transport Documents",
        "prefix": "PKG-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "MANUAL",
        "is_mandatory_manual": False,
        "description": "Packing consignment job order (independent from LRs).",
    },
    {
        "document_type": "LR",
        "code": "LR",
        "name": "Lorry Receipt (GR / LR)",
        "category_code": "TRANSPORT",
        "category_name": "Transport Documents",
        "prefix": "LR-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Consignment note issued to shipper / consignee for cargo transit.",
    },
    {
        "document_type": "HIRE_CHALLAN",
        "code": "HC",
        "name": "Truck Hire Challan (HC)",
        "category_code": "TRANSPORT",
        "category_name": "Transport Documents",
        "prefix": "HC-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Lorry hire contract slip issued to market truck owner / driver.",
    },
    {
        "document_type": "LOADING_SLIP",
        "code": "LS",
        "name": "Loading Slip (LS)",
        "category_code": "TRANSPORT",
        "category_name": "Transport Documents",
        "prefix": "LS-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Vehicle loading slip and freight dispatch agreement issued at loading point.",
    },
    {
        "document_type": "ARRIVAL_REPORT",
        "code": "AR",
        "name": "Arrival Report (Unloading Inspection)",
        "category_code": "TRANSPORT",
        "category_name": "Transport Documents",
        "prefix": "AR-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Destination hub arrival, cargo unloading inspection, shortage/damage and detention report.",
    },
    # 2. Billing & Invoicing
    {
        "document_type": "TRANSPORT_INVOICE",
        "code": "TI",
        "name": "Transport / Freight Invoice",
        "category_code": "BILLING",
        "category_name": "Customer Invoicing",
        "prefix": "TI-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Tax invoice issued for freight charges linked to delivered LRs.",
    },
    {
        "document_type": "GENERAL_INVOICE",
        "code": "GI",
        "name": "General Commercial Invoice",
        "category_code": "BILLING",
        "category_name": "Customer Invoicing",
        "prefix": "GI-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Direct sales & services invoice with balanced double-entry ledger postings.",
    },
    {
        "document_type": "PROFORMA_INVOICE",
        "code": "PI",
        "name": "Proforma Invoice",
        "category_code": "BILLING",
        "category_name": "Customer Invoicing",
        "prefix": "PI-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Preliminary quotation / proforma invoice for advance billing estimation.",
    },
    # 3. Accounts & Double-Entry Vouchers
    {
        "document_type": "NORMAL_PURCHASE",
        "code": "NP",
        "name": "Purchase Invoice (Operational / Spares)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "NP-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Vendor purchase invoice for fuel, tyres, lubricants, and spare parts.",
    },
    {
        "document_type": "GENERAL_PURCHASE",
        "code": "GP",
        "name": "General Purchase (Admin / Expense)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "GP-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "General expense billings (office rent, utilities, legal fees).",
    },
    {
        "document_type": "RECEIPT_VOUCHER",
        "code": "RV",
        "name": "Receipt Voucher (Customer / Cash-Bank)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "RV-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Customer payments received via NEFT, RTGS, Cheque, or Cash.",
    },
    {
        "document_type": "PAYMENT_VOUCHER",
        "code": "PV",
        "name": "Payment Voucher (Vendor / General)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "PV-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "General vendor and supplier payments made from company bank accounts.",
    },
    {
        "document_type": "PAYMENT_ATH",
        "code": "ATH",
        "name": "Advance To Hired (ATH Payment)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "ATH-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Truck hire trip advance disbursed to vehicle owner / driver.",
    },
    {
        "document_type": "PAYMENT_BTH",
        "code": "BTH",
        "name": "Balance To Hired (BTH Settlement)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "BTH-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Final balance settlement paid to hired truck owner upon POD receipt.",
    },
    {
        "document_type": "CREDIT_NOTE",
        "code": "CN",
        "name": "Credit Note",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "CN-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Credit adjustment issued to customer for freight rebate or discount.",
    },
    {
        "document_type": "DEBIT_NOTE",
        "code": "DN",
        "name": "Debit Note",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "DN-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Debit adjustment issued to vendor or transporter for shortage / penalty.",
    },
    {
        "document_type": "GENERAL_VOUCHER",
        "code": "JV",
        "name": "Journal Voucher (General Journal)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "JV-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "General non-cash double-entry adjustment voucher.",
    },
    {
        "document_type": "CONTRA_VOUCHER",
        "code": "CV",
        "name": "Contra Voucher (Bank-Cash Transfer)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "CV-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Internal fund transfer between company bank accounts and cash drawers.",
    },
    {
        "document_type": "TRIP_ADVANCE",
        "code": "ADV",
        "name": "Trip Advance Voucher (TADV)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "ADV-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Driver and vehicle trip advance disbursement voucher.",
    },
    {
        "document_type": "TRIP_EXPENSE",
        "code": "EXP",
        "name": "Trip Expense Voucher (TEXP)",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "EXP-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "On-road trip expense and settlement sheet voucher.",
    },
    {
        "document_type": "FASTAG_EXPENSE",
        "code": "FE",
        "name": "FASTag Expense Voucher",
        "category_code": "ACCOUNTS",
        "category_name": "Accounting Vouchers",
        "prefix": "FE-",
        "suffix": "",
        "starting_number": 1,
        "current_number": 0,
        "series_mode": "AUTOMATIC",
        "is_mandatory_manual": False,
        "description": "Highway FASTag toll expense booking against company vehicle Hire Challans.",
    },
]


def resolve_series_branch_code(
    branch_code: Optional[str],
    company_code: Optional[str] = None,
    branch_id: Optional[int] = None,
) -> str:
    """Uses company_code instead of 'HQ' when deriving series prefixes for the Head Office."""
    code = (branch_code or (f"OFF{branch_id}" if branch_id else "")).upper().strip()
    eff_cc = (company_code or current_tenant_company_code.get() or "").upper().strip()
    if code == "HQ" and eff_cc:
        return eff_cc
    return code


def replace_hq_prefix(prefix: Optional[str], company_code: Optional[str] = None) -> str:
    """Replaces a leading 'HQ-' prefix with '<COMPANY_CODE>-' when company_code is known."""
    pref = prefix or ""
    eff_cc = (company_code or current_tenant_company_code.get() or "").upper().strip()
    if eff_cc and pref.upper().startswith("HQ-"):
        return f"{eff_cc}-{pref[3:]}"
    return pref


def replace_hq_series_name(series_name: Optional[str], company_code: Optional[str] = None) -> Optional[str]:
    eff_cc = (company_code or current_tenant_company_code.get() or "").upper().strip()
    if eff_cc and series_name and series_name.upper().startswith("HQ "):
        return f"{eff_cc} {series_name[3:]}"
    return series_name


def _resolve_month_tag(
    include_month: bool = False,
    voucher_date: Optional[Union[date, datetime, str]] = None,
) -> str:
    """Returns 2-digit month ('01'..'12') from voucher_date (or today) when month count is active."""
    if not include_month:
        return ""
    if voucher_date is not None:
        if isinstance(voucher_date, datetime):
            return f"{voucher_date.month:02d}"
        if isinstance(voucher_date, date):
            return f"{voucher_date.month:02d}"
        if isinstance(voucher_date, str):
            raw = voucher_date.strip()
            try:
                return f"{date.fromisoformat(raw[:10]).month:02d}"
            except ValueError:
                pass
    return f"{date.today().month:02d}"


def _strip_leading_month(core: str, include_month: bool = False, number_length: int = 4) -> Tuple[str, str]:
    """Splits a leading 2-digit month ('01'..'12') off core digits when month count is active."""
    pad = max(1, min(12, int(number_length or 4)))
    if include_month and core.isdigit() and len(core) >= 2 + pad and "01" <= core[:2] <= "12":
        return core[:2], core[2:]
    return "", core


def canonical_series_token(
    voucher: str,
    prefix: str = "",
    suffix: str = "",
    include_month: bool = False,
    number_length: int = 4,
) -> Optional[Tuple[str, int, str]]:
    """
    Normalize padded/unpadded identifiers sharing the same prefix (plus month when active)
    and suffix so collision checks catch zero-padding and casing differences without
    causing false collisions across distinct months.
    """
    if not voucher:
        return None
    core = str(voucher).strip()
    p = prefix or ""
    s = suffix or ""
    if p:
        if not core.lower().startswith(p.lower()):
            return None
        core = core[len(p):]
    if s:
        if not core.lower().endswith(s.lower()):
            return None
        core = core[:-len(s)]
    if core and core.isdigit():
        month_part, seq_part = _strip_leading_month(core, include_month=include_month, number_length=number_length)
        return (f"{p.lower()}{month_part}", int(seq_part), s.lower())
    return None


def build_used_lookup(
    used_numbers: Set[str],
    prefix: str = "",
    suffix: str = "",
    include_month: bool = False,
    number_length: int = 4,
) -> Tuple[Set[str], Set[Tuple[str, int, str]]]:
    used_lower = {str(u).strip().lower() for u in used_numbers if u}
    used_tokens: Set[Tuple[str, int, str]] = set()
    for u in used_numbers:
        tok = canonical_series_token(
            str(u), prefix, suffix, include_month=include_month, number_length=number_length
        )
        if tok is not None:
            used_tokens.add(tok)
    return used_lower, used_tokens


def is_voucher_used(
    candidate: str,
    used_lower: Set[str],
    used_tokens: Set[Tuple[str, int, str]],
    prefix: str = "",
    suffix: str = "",
    include_month: bool = False,
    number_length: int = 4,
) -> bool:
    if not candidate:
        return False
    if str(candidate).strip().lower() in used_lower:
        return True
    tok = canonical_series_token(
        str(candidate), prefix, suffix, include_month=include_month, number_length=number_length
    )
    return tok is not None and tok in used_tokens


def format_series_number(
    prefix: str,
    num: int,
    suffix: Optional[str] = "",
    number_length: int = 4,
    include_month: bool = False,
    voucher_date: Optional[Union[date, datetime, str]] = None,
) -> str:
    s = suffix or ""
    pad = max(1, min(12, int(number_length or 4)))
    month_tag = _resolve_month_tag(include_month=include_month, voucher_date=voucher_date)
    return f"{prefix or ''}{month_tag}{num:0{pad}d}{s}"


def extract_sequence_number(
    voucher: str,
    prefix: str = "",
    suffix: str = "",
    include_month: bool = False,
    number_length: int = 4,
) -> Optional[int]:
    """
    Extracts the pure integer sequence number from a formatted voucher string.
    Properly strips prefix, optional 2-digit month count, and suffix
    (e.g. 'LR-12001' with prefix 'LR-', include_month=True, number_length=3 yields 1).
    Also detects and heals legacy corrupted numbers where prefix digits were concatenated.
    """
    if not voucher:
        return None
    core = str(voucher).strip()
    if prefix and core.lower().startswith(prefix.lower()):
        core = core[len(prefix):]
    if suffix and core.lower().endswith(suffix.lower()):
        core = core[:-len(suffix)]

    if include_month:
        _, core = _strip_leading_month(core, include_month=True, number_length=number_length)

    digits = "".join(filter(str.isdigit, core))
    if not digits:
        import re
        match = re.search(r"(\d+)(?:[^\d]*)$", str(voucher))
        if match:
            digits = match.group(1)

    if digits:
        if include_month and len(digits) >= 2 + max(1, min(12, int(number_length or 4))):
            _, stripped = _strip_leading_month(digits, include_month=True, number_length=number_length)
            digits = stripped
        # Check if digits were accidentally prefixed with year/digits from the prefix (e.g. '20260002' when prefix had '2026')
        pref_digits = "".join(filter(str.isdigit, prefix))
        if pref_digits and digits.startswith(pref_digits) and len(digits) > len(pref_digits):
            remainder = digits[len(pref_digits):]
            if remainder and remainder.isdigit():
                try:
                    return int(remainder)
                except ValueError:
                    pass
        try:
            return int(digits)
        except ValueError:
            pass

    return None



async def get_real_voucher_usage(
    db: AsyncSession,
    document_type: str,
    prefix: Optional[str] = None,
    issuing_office_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Connects Series Master directly to REAL vouchers in the database.
    Queries the actual table for the last used voucher number and count,
    optionally filtering by prefix and issuing office to isolate series sequences.
    """
    raw_doc = document_type.upper().strip()
    norm = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    
    last_voucher_no = None
    real_count = 0
    
    try:
        from sqlalchemy import func
        def _scope(q, col):
            return q.where(col == issuing_office_id) if issuing_office_id is not None else q

        if norm in ("JOB", "PACKING_JOB"):
            from app.tenant_db.models import Job
            target_jt = "PACKING" if norm == "PACKING_JOB" else "TRANSPORT"
            stmt = _scope(select(Job.job_number), Job.issuing_office_id).where(Job.job_type == target_jt)
            cnt_stmt = _scope(select(func.count(Job.id)), Job.issuing_office_id).where(Job.job_type == target_jt)
            if prefix:
                stmt = stmt.where(Job.job_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(Job.job_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(Job.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        elif norm == "LR":
            from app.tenant_db.models import LR
            stmt = _scope(select(LR.lr_number), LR.issuing_office_id)
            cnt_stmt = _scope(select(func.count(LR.id)), LR.issuing_office_id)
            if prefix:
                stmt = stmt.where(LR.lr_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(LR.lr_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(LR.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        elif norm in ("HIRE_CHALLAN", "HC"):
            from app.tenant_db.models import HireChallan
            stmt = _scope(select(HireChallan.challan_number), HireChallan.issuing_office_id)
            cnt_stmt = _scope(select(func.count(HireChallan.id)), HireChallan.issuing_office_id)
            if prefix:
                stmt = stmt.where(HireChallan.challan_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(HireChallan.challan_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(HireChallan.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        elif norm in ("LOADING_SLIP", "LS"):
            from app.tenant_db.models import LoadingSlip
            stmt = _scope(select(LoadingSlip.slip_number), LoadingSlip.issuing_office_id)
            cnt_stmt = _scope(select(func.count(LoadingSlip.id)), LoadingSlip.issuing_office_id)
            if prefix:
                stmt = stmt.where(LoadingSlip.slip_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(LoadingSlip.slip_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(LoadingSlip.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        elif norm in ("ARRIVAL_REPORT", "AR"):
            from app.tenant_db.models import ArrivalReport
            stmt = _scope(select(ArrivalReport.report_number), ArrivalReport.issuing_office_id)
            cnt_stmt = _scope(select(func.count(ArrivalReport.id)), ArrivalReport.issuing_office_id)
            if prefix:
                stmt = stmt.where(ArrivalReport.report_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(ArrivalReport.report_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(ArrivalReport.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        elif norm == "TRIP_ADVANCE":
            from app.tenant_db.models import TripAdvance
            stmt = _scope(select(TripAdvance.advance_number), TripAdvance.issuing_office_id)
            cnt_stmt = _scope(select(func.count(TripAdvance.id)), TripAdvance.issuing_office_id)
            if prefix:
                stmt = stmt.where(TripAdvance.advance_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(TripAdvance.advance_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(TripAdvance.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        elif norm == "TRIP_EXPENSE":
            from app.tenant_db.models import TripExpense
            stmt = _scope(select(TripExpense.expense_number), TripExpense.issuing_office_id)
            cnt_stmt = _scope(select(func.count(TripExpense.id)), TripExpense.issuing_office_id)
            if prefix:
                stmt = stmt.where(TripExpense.expense_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(TripExpense.expense_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(TripExpense.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
        else:
            from app.tenant_db.models import Voucher
            v_types = [norm]
            if norm == "TRANSPORT_INVOICE":
                v_types = ["TRANSPORT_INVOICE", "INVOICE"]
            elif norm == "GENERAL_INVOICE":
                v_types = ["GENERAL_INVOICE"]
            elif norm == "PROFORMA_INVOICE":
                v_types = ["PROFORMA_INVOICE"]
            elif norm == "NORMAL_PURCHASE":
                v_types = ["NORMAL_PURCHASE", "PURCHASE"]
            elif norm == "GENERAL_PURCHASE":
                v_types = ["GENERAL_PURCHASE"]
            elif norm == "RECEIPT_VOUCHER":
                v_types = ["RECEIPT_VOUCHER", "RECEIPT"]
            elif norm == "PAYMENT_VOUCHER":
                v_types = ["PAYMENT_VOUCHER", "PAYMENT"]
            elif norm == "PAYMENT_ATH":
                v_types = ["PAYMENT_ATH", "ATH_PAYMENT", "ATH"]
            elif norm == "PAYMENT_BTH":
                v_types = ["PAYMENT_BTH", "BTH_PAYMENT", "BTH"]
            elif norm == "CREDIT_NOTE":
                v_types = ["CREDIT_NOTE"]
            elif norm == "DEBIT_NOTE":
                v_types = ["DEBIT_NOTE"]
            elif norm == "GENERAL_VOUCHER":
                v_types = ["GENERAL_VOUCHER", "JOURNAL", "JV"]
            elif norm == "CONTRA_VOUCHER":
                v_types = ["CONTRA_VOUCHER", "CONTRA"]
            
            stmt = _scope(select(Voucher.voucher_number).where(Voucher.voucher_type.in_(v_types)), Voucher.issuing_office_id)
            cnt_stmt = _scope(select(func.count(Voucher.id)).where(Voucher.voucher_type.in_(v_types)), Voucher.issuing_office_id)
            if prefix:
                stmt = stmt.where(Voucher.voucher_number.ilike(f"{prefix}%"))
                cnt_stmt = cnt_stmt.where(Voucher.voucher_number.ilike(f"{prefix}%"))
            stmt = stmt.order_by(Voucher.id.desc()).limit(1)
            res = await db.execute(stmt)
            last_voucher_no = res.scalar_one_or_none()
            cnt_res = await db.execute(cnt_stmt)
            real_count = cnt_res.scalar() or 0
    except Exception as e:
        logger.warning(f"Could not query real voucher usage for {norm}: {e}")
        try:
            await db.rollback()
        except Exception:
            pass

    return {
        "last_voucher_number": last_voucher_no,
        "count": real_count,
    }


def compute_series_display_data(
    s: SeriesMaster,
    real_usage: Optional[Dict[str, Any]] = None,
    voucher_date: Optional[Union[date, datetime, str]] = None,
) -> Dict[str, Any]:
    """
    Computes formatted last used series and formatted next series number based on REAL database vouchers.
    """
    start_num = s.starting_number if s.starting_number is not None else 1
    prefix = s.prefix or ""
    suffix = s.suffix or ""
    inc_month = bool(getattr(s, "include_month", False))
    num_len = max(1, min(12, int(getattr(s, "number_length", 4) or 4)))

    last_used_fmt = None
    curr_num = 0

    if real_usage and real_usage.get("count", 0) > 0 and real_usage.get("last_voucher_number"):
        last_used_fmt = real_usage["last_voucher_number"]
        parsed_seq = extract_sequence_number(
            last_used_fmt, prefix, suffix, include_month=inc_month, number_length=num_len
        )
        if parsed_seq is not None:
            curr_num = parsed_seq
        else:
            curr_num = real_usage["count"]
    elif s.current_number and s.current_number >= start_num:
        # If current_number was accidentally corrupted by prefix digits (e.g. 20260001), heal it:
        c_num = s.current_number
        pref_digits = "".join(filter(str.isdigit, prefix))
        if pref_digits and str(c_num).startswith(pref_digits) and len(str(c_num)) > len(pref_digits):
            remainder = str(c_num)[len(pref_digits):]
            if remainder and remainder.isdigit():
                c_num = int(remainder)
        curr_num = c_num
        last_used_fmt = format_series_number(
            prefix, curr_num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
        )

    if curr_num >= start_num:
        next_num = curr_num + 1
    else:
        next_num = start_num

    next_num_fmt = format_series_number(
        prefix, next_num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
    )
    norm_doc = DOC_TYPE_ALIASES.get(s.document_type.upper().strip(), s.document_type.upper().strip())
    is_mandatory = norm_doc in MANDATORY_MANUAL_DOC_TYPES

    return {
        "current_number": curr_num,
        "last_used_formatted": last_used_fmt,
        "next_number": next_num,
        "next_number_formatted": next_num_fmt,
        "include_month": inc_month,
        "number_length": num_len,
        "is_mandatory_manual": is_mandatory,
        "series_mode": s.series_mode or ("MANUAL" if is_mandatory else "AUTOMATIC"),
        "series_name": s.series_name,
        "is_default": bool(s.is_default),
    }


async def get_all_used_numbers_for_doc(
    db: AsyncSession, document_type: str, issuing_office_id: Optional[int] = None
) -> Set[str]:
    """
    Returns the set of existing voucher numbers in the database for a document type
    (scoped to the issuing office when provided).
    """
    raw_doc = document_type.upper().strip()
    norm = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    used_numbers: Set[str] = set()

    try:
        if norm in ("JOB", "PACKING_JOB"):
            from app.tenant_db.models import Job
            q = select(Job.job_number)
            if issuing_office_id is not None:
                q = q.where(Job.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        elif norm == "LR":
            from app.tenant_db.models import LR
            q = select(LR.lr_number)
            if issuing_office_id is not None:
                q = q.where(LR.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        elif norm in ("HIRE_CHALLAN", "HC"):
            from app.tenant_db.models import HireChallan
            q = select(HireChallan.challan_number)
            if issuing_office_id is not None:
                q = q.where(HireChallan.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        elif norm in ("LOADING_SLIP", "LS"):
            from app.tenant_db.models import LoadingSlip
            q = select(LoadingSlip.slip_number)
            if issuing_office_id is not None:
                q = q.where(LoadingSlip.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        elif norm in ("ARRIVAL_REPORT", "AR"):
            from app.tenant_db.models import ArrivalReport
            q = select(ArrivalReport.report_number)
            if issuing_office_id is not None:
                q = q.where(ArrivalReport.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        elif norm == "TRIP_ADVANCE":
            from app.tenant_db.models import TripAdvance
            q = select(TripAdvance.advance_number)
            if issuing_office_id is not None:
                q = q.where(TripAdvance.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        elif norm == "TRIP_EXPENSE":
            from app.tenant_db.models import TripExpense
            q = select(TripExpense.expense_number)
            if issuing_office_id is not None:
                q = q.where(TripExpense.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
        else:
            from app.tenant_db.models import Voucher
            v_types = [norm]
            if norm == "TRANSPORT_INVOICE":
                v_types = ["TRANSPORT_INVOICE", "INVOICE"]
            elif norm == "GENERAL_INVOICE":
                v_types = ["GENERAL_INVOICE"]
            elif norm == "PROFORMA_INVOICE":
                v_types = ["PROFORMA_INVOICE"]
            elif norm == "NORMAL_PURCHASE":
                v_types = ["NORMAL_PURCHASE", "PURCHASE"]
            elif norm == "GENERAL_PURCHASE":
                v_types = ["GENERAL_PURCHASE"]
            elif norm == "RECEIPT_VOUCHER":
                v_types = ["RECEIPT_VOUCHER", "RECEIPT"]
            elif norm == "PAYMENT_VOUCHER":
                v_types = ["PAYMENT_VOUCHER", "PAYMENT"]
            elif norm == "PAYMENT_ATH":
                v_types = ["PAYMENT_ATH", "ATH_PAYMENT", "ATH"]
            elif norm == "PAYMENT_BTH":
                v_types = ["PAYMENT_BTH", "BTH_PAYMENT", "BTH"]
            elif norm == "CREDIT_NOTE":
                v_types = ["CREDIT_NOTE"]
            elif norm == "DEBIT_NOTE":
                v_types = ["DEBIT_NOTE"]
            elif norm == "GENERAL_VOUCHER":
                v_types = ["GENERAL_VOUCHER", "JOURNAL", "JV"]
            elif norm == "CONTRA_VOUCHER":
                v_types = ["CONTRA_VOUCHER", "CONTRA"]

            q = select(Voucher.voucher_number).where(Voucher.voucher_type.in_(v_types))
            if issuing_office_id is not None:
                q = q.where(Voucher.issuing_office_id == issuing_office_id)
            res = await db.execute(q)
            for (no,) in res.all():
                if no:
                    used_numbers.add(str(no).strip())
    except Exception as e:
        logger.warning(f"Error getting used voucher numbers for {norm}: {e}")
        try:
            await db.rollback()
        except Exception:
            pass

    return used_numbers


async def get_manual_series_ranges(
    db: AsyncSession,
    document_type: str,
    issuing_office_id: Optional[int] = None,
    office_id: Optional[int] = None,
    voucher_date: Optional[Union[date, datetime, str]] = None,
) -> Dict[str, Any]:
    """
    Returns all configured manual series ranges for a document type.
    Computes available (unused) voucher numbers for each range, filtering out already used vouchers.
    """
    issuing_office_id = issuing_office_id or office_id
    raw_doc = document_type.upper().strip()
    norm_type = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    is_mandatory_manual = norm_type in MANDATORY_MANUAL_DOC_TYPES

    stmt = select(SeriesMaster).where(
        SeriesMaster.document_type.in_([norm_type, raw_doc]),
        SeriesMaster.is_active == True,
    )
    if issuing_office_id:
        stmt = stmt.where(SeriesMaster.issuing_office_id == issuing_office_id).order_by(
            SeriesMaster.is_default.desc(),
            SeriesMaster.id.asc(),
        )
    else:
        stmt = stmt.order_by(SeriesMaster.is_default.desc(), SeriesMaster.id.asc())
    res = await db.execute(stmt)
    all_series = res.scalars().all()

    used_numbers_set = await get_all_used_numbers_for_doc(db, norm_type, issuing_office_id=issuing_office_id)

    ranges_data = []
    default_series_id = None

    for s in all_series:
        start = s.starting_number or 1
        end = s.end_number

        # If range is not set, do not use any default range (e.g. 501) and do not show the series
        if end is None or end < start:
            continue

        prefix = s.prefix or ""
        suffix = s.suffix or ""
        inc_month = bool(getattr(s, "include_month", False))
        num_len = max(1, min(12, int(getattr(s, "number_length", 4) or 4)))
        total_in_range = end - start + 1
        used_lower, used_tokens = build_used_lookup(
            used_numbers_set, prefix, suffix, include_month=inc_month, number_length=num_len
        )

        available_options = []
        used_count_in_range = 0

        # Scan batch range
        for num in range(start, end + 1):
            formatted = format_series_number(
                prefix, num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
            )
            if is_voucher_used(formatted, used_lower, used_tokens, prefix, suffix, include_month=inc_month, number_length=num_len):
                used_count_in_range += 1
            else:
                if len(available_options) < 500:
                    available_options.append({
                        "value": formatted,
                        "label": formatted,
                        "number": num,
                    })

        available_count = total_in_range - used_count_in_range
        name_str = f"{s.series_name} · " if s.series_name else ""
        range_label = f"{name_str}{prefix}[{start} – {end}] ({available_count} left)"
        if s.is_default:
            default_series_id = s.id

        ranges_data.append({
            "id": s.id,
            "document_type": s.document_type,
            "series_name": s.series_name or f"Series {prefix}",
            "prefix": prefix,
            "suffix": suffix,
            "starting_number": start,
            "end_number": s.end_number,
            "series_mode": s.series_mode or ("MANUAL" if is_mandatory_manual else "AUTOMATIC"),
            "is_default": bool(s.is_default),
            "total_count": total_in_range,
            "used_count": used_count_in_range,
            "available_count": available_count,
            "display_label": range_label,
            "available_options": available_options,
        })

    if not default_series_id and ranges_data:
        default_series_id = ranges_data[0]["id"]

    return {
        "document_type": norm_type,
        "is_mandatory_manual": is_mandatory_manual,
        "default_series_id": default_series_id,
        "ranges": ranges_data,
    }


async def set_default_series(db: AsyncSession, series_id: int) -> dict:
    """
    Sets the specified series as the active/default series for its document type.
    """
    target = (await db.execute(select(SeriesMaster).where(SeriesMaster.id == series_id))).scalar_one_or_none()
    if not target:
        raise AppException(status_code=404, error_code="SERIES_NOT_FOUND", message="Series master not found.")

    same_doc_stmt = select(SeriesMaster).where(SeriesMaster.document_type == target.document_type)
    if target.issuing_office_id is not None:
        same_doc_stmt = same_doc_stmt.where(SeriesMaster.issuing_office_id == target.issuing_office_id)
    else:
        same_doc_stmt = same_doc_stmt.where(SeriesMaster.issuing_office_id.is_(None))
    all_same_doc = (await db.execute(same_doc_stmt)).scalars().all()

    for s in all_same_doc:
        s.is_default = (s.id == target.id)
        db.add(s)

    await db.commit()
    await db.refresh(target)
    return {"message": f"Series '{target.prefix}' set as current active series for {target.document_type}.", "id": target.id, "is_default": True}


async def _auto_provision_automatic_series(
    db: AsyncSession,
    doc_type: str,
    issuing_office_id: Optional[int] = None,
    financial_year: str = "2026-2027",
    company_code: Optional[str] = None,
) -> SeriesMaster:
    """Auto-provisions an active automatic SeriesMaster for JOB or LOADING_SLIP when missing."""
    from app.tenant_db.models import Branch
    br_code = ""
    if issuing_office_id:
        br_obj = await db.get(Branch, issuing_office_id)
        if br_obj and br_obj.code:
            resolved_code = resolve_series_branch_code(
                br_obj.code, company_code=company_code, branch_id=br_obj.id
            )
            if resolved_code:
                br_code = f"{resolved_code}-"

    cat_code = "ACCOUNTS" if doc_type in ("TRIP_ADVANCE", "TRIP_EXPENSE") else "TRANSPORT"
    cat = (await db.execute(select(SeriesCategory).where(SeriesCategory.code == cat_code))).scalar_one_or_none()
    if not cat:
        cat = SeriesCategory(
            name="Accounting Vouchers" if cat_code == "ACCOUNTS" else "Transport Documents",
            code=cat_code,
            description="Accounting vouchers & trip settlements" if cat_code == "ACCOUNTS" else "LR, Hire Challan, Loading Slip, POD, Dispatch",
            is_active=True,
        )
        db.add(cat)
        await db.flush()

    if doc_type == "LOADING_SLIP":
        prefix = f"{br_code}LS-" if br_code else "LS-"
        series_name = f"{br_code.rstrip('-')} LS".strip() if br_code else "Standard Loading Slip Series"
    elif doc_type == "ARRIVAL_REPORT":
        prefix = f"{br_code}AR-" if br_code else "AR-"
        series_name = f"{br_code.rstrip('-')} Arrival Report".strip() if br_code else "Standard Arrival Report Series"
    elif doc_type == "TRIP_ADVANCE":
        prefix = f"{br_code}ADV-" if br_code else "ADV-"
        series_name = f"{br_code.rstrip('-')} ADV".strip() if br_code else "Standard Trip Advance Series"
    elif doc_type == "TRIP_EXPENSE":
        prefix = f"{br_code}EXP-" if br_code else "EXP-"
        series_name = f"{br_code.rstrip('-')} EXP".strip() if br_code else "Standard Trip Expense Series"
    else:
        prefix = f"JOB-{br_code}" if br_code else "JOB-2026-"
        series_name = f"Standard Job Series {br_code}".strip()

    series = SeriesMaster(
        category_id=cat.id,
        document_type=doc_type,
        series_name=series_name,
        prefix=prefix,
        suffix="",
        starting_number=1,
        current_number=0,
        series_mode="AUTOMATIC",
        financial_year=financial_year,
        is_active=True,
        is_default=True,
        issuing_office_id=issuing_office_id,
    )
    db.add(series)
    await db.flush()
    return series


async def allocate_or_validate_voucher_number(
    db: AsyncSession,
    document_type: str,
    manual_number: Optional[str] = None,
    financial_year: str = "2026-2027",
    issuing_office_id: Optional[int] = None,
    series_id: Optional[int] = None,
    voucher_date: Optional[Union[date, datetime, str]] = None,
) -> str:
    """
    Allocates the voucher number according to configured SeriesMaster.
    - If series_id is provided, allocates from that specific chosen series.
    - If configured as MANUAL: validates/formats provided manual sequence or auto-picks next number,
      and updates SeriesMaster current_number.
    - If configured as AUTOMATIC: auto-increments current_number and formats number with Prefix and Postfix.
    - If issuing_office_id is provided, prioritizes office-specific series with fallback to global company series.
    """
    raw_doc = document_type.upper().strip()
    norm_type = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    is_mandatory_manual = norm_type in MANDATORY_MANUAL_DOC_TYPES

    series = None
    if series_id:
        series = await db.get(SeriesMaster, series_id)
        if series and not series.is_active:
            series = None

    if not series:
        # Find active series for this document_type (prioritizing office if specified)
        stmt = select(SeriesMaster).where(
            SeriesMaster.document_type.in_([norm_type, raw_doc]),
            SeriesMaster.is_active == True,
        )
        if issuing_office_id:
            stmt = stmt.where(
                SeriesMaster.issuing_office_id == issuing_office_id
            ).order_by(
                SeriesMaster.is_default.desc(),
                SeriesMaster.id.desc(),
            )
        else:
            stmt = stmt.order_by(SeriesMaster.id.desc())
        res = await db.execute(stmt)
        series = res.scalars().first()

    # Auto-provision standard automatic JOB / LOADING_SLIP / ARRIVAL_REPORT series if not yet initialized in tenant or office
    if not series and norm_type in ("JOB", "LOADING_SLIP", "ARRIVAL_REPORT"):
        series = await _auto_provision_automatic_series(
            db, norm_type, issuing_office_id=issuing_office_id, financial_year=financial_year
        )

    # Rule: LR, HC, General Invoice, Transport Invoice mandatory manual check
    if is_mandatory_manual and not series:
        readable_title = norm_type.replace("_", " ").title()
        raise AppException(
            status_code=400,
            error_code="MANUAL_SERIES_NOT_CONFIGURED",
            message=(
                f"Manual series is mandatory for {readable_title} and is not configured in Series Master. "
                "Please configure the desired Prefix, Postfix, and manual sequence in Settings > Series Master before creating this voucher."
            ),
        )

    # If series is found, apply rules
    if series:
        # Enforce manual mode if mandatory
        if is_mandatory_manual and series.series_mode != "MANUAL":
            series.series_mode = "MANUAL"

        mode = (series.series_mode or "AUTOMATIC").upper().strip()
        prefix = series.prefix or ""
        suffix = series.suffix or ""
        inc_month = bool(getattr(series, "include_month", False))
        num_len = max(1, min(12, int(getattr(series, "number_length", 4) or 4)))
        start_num = series.starting_number or 1

        if mode == "MANUAL":
            if manual_number and manual_number.strip():
                clean_val = manual_number.strip()
                if inc_month and not clean_val.lower().startswith(prefix.lower()) and clean_val.isdigit() and len(clean_val) < 2 + num_len:
                    final_number = format_series_number(
                        prefix, int(clean_val), suffix, number_length=num_len, include_month=True, voucher_date=voucher_date
                    )
                else:
                    final_number = clean_val
                    # Ensure configured series prefix and postfix are attached if not already present
                    if prefix and not final_number.lower().startswith(prefix.lower()):
                        month_tag = _resolve_month_tag(include_month=inc_month, voucher_date=voucher_date)
                        final_number = f"{prefix}{month_tag}{final_number}"
                    if suffix and not final_number.lower().endswith(suffix.lower()):
                        final_number = f"{final_number}{suffix}"

                # Check if this voucher number (or unpadded/padded equivalent) is already used anywhere in database
                all_used = await get_all_used_numbers_for_doc(db, norm_type, issuing_office_id=issuing_office_id)
                used_lower, used_tokens = build_used_lookup(
                    all_used, prefix, suffix, include_month=inc_month, number_length=num_len
                )
                if is_voucher_used(final_number, used_lower, used_tokens, prefix, suffix, include_month=inc_month, number_length=num_len) or is_voucher_used(clean_val, used_lower, used_tokens, prefix, suffix, include_month=inc_month, number_length=num_len):
                    raise AppException(
                        status_code=400,
                        error_code="VOUCHER_NUMBER_ALREADY_USED",
                        message=f"Voucher number '{final_number}' is already used. Please choose an unused voucher number from the active series range.",
                    )

                # Find which series range owns this voucher number
                range_stmt = select(SeriesMaster).where(
                    SeriesMaster.document_type.in_([norm_type, raw_doc]),
                    SeriesMaster.is_active == True,
                )
                if issuing_office_id:
                    range_stmt = range_stmt.where(
                        SeriesMaster.issuing_office_id == issuing_office_id
                    ).order_by(
                        SeriesMaster.is_default.desc(),
                        SeriesMaster.id.asc(),
                    )
                else:
                    range_stmt = range_stmt.order_by(SeriesMaster.is_default.desc(), SeriesMaster.id.asc())
                all_ranges = (await db.execute(range_stmt)).scalars().all()

                # Extract pure sequence number by stripping prefix, optional month, and suffix first
                num_val = extract_sequence_number(
                    clean_val, prefix, suffix, include_month=inc_month, number_length=num_len
                )

                matched_series = None
                for sr in all_ranges:
                    p = sr.prefix or ""
                    s_suf = sr.suffix or ""
                    if final_number.lower().startswith(p.lower()) and (not s_suf or final_number.lower().endswith(s_suf.lower())):
                        if num_val is not None:
                            start_n = sr.starting_number or 1
                            end_n = sr.end_number
                            if num_val >= start_n and (end_n is None or num_val <= end_n):
                                matched_series = sr
                                break

                active_target = matched_series or series
                if active_target and num_val is not None:
                    if active_target.end_number and num_val > active_target.end_number:
                        raise AppException(
                            status_code=400,
                            error_code="SERIES_EXHAUSTED",
                            message=f"Voucher number '{final_number}' exceeds configured series range limit ({active_target.end_number}).",
                        )
                    if num_val > (active_target.current_number or 0):
                        active_target.current_number = num_val
                        db.add(active_target)
                        await db.flush()
            else:
                real_usage = await get_real_voucher_usage(db, norm_type, prefix=prefix, issuing_office_id=issuing_office_id)
                disp = compute_series_display_data(series, real_usage=real_usage, voucher_date=voucher_date)
                next_num = disp["next_number"]
                final_number = format_series_number(
                    prefix, next_num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
                )
                all_used = await get_all_used_numbers_for_doc(db, norm_type, issuing_office_id=issuing_office_id)
                used_lower, used_tokens = build_used_lookup(
                    all_used, prefix, suffix, include_month=inc_month, number_length=num_len
                )
                while is_voucher_used(final_number, used_lower, used_tokens, prefix, suffix, include_month=inc_month, number_length=num_len):
                    next_num += 1
                    final_number = format_series_number(
                        prefix, next_num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
                    )
                series.current_number = next_num
        else:
            # AUTOMATIC Mode: Always auto-allocate next sequential number from series master
            real_usage = await get_real_voucher_usage(db, norm_type, prefix=prefix, issuing_office_id=issuing_office_id)
            disp = compute_series_display_data(series, real_usage=real_usage, voucher_date=voucher_date)
            next_num = disp["next_number"]
            final_number = format_series_number(
                prefix, next_num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
            )
            all_used = await get_all_used_numbers_for_doc(db, norm_type, issuing_office_id=issuing_office_id)
            used_lower, used_tokens = build_used_lookup(
                all_used, prefix, suffix, include_month=inc_month, number_length=num_len
            )
            while is_voucher_used(final_number, used_lower, used_tokens, prefix, suffix, include_month=inc_month, number_length=num_len):
                next_num += 1
                final_number = format_series_number(
                    prefix, next_num, suffix, number_length=num_len, include_month=inc_month, voucher_date=voucher_date
                )
            series.current_number = next_num

        # Check end number bounds if configured
        if series.end_number and series.current_number > series.end_number:
            raise AppException(
                status_code=400,
                error_code="SERIES_EXHAUSTED",
                message=f"Series sequence for {norm_type} has reached its configured limit ({series.end_number}).",
            )

        db.add(series)
        await db.flush()
        return final_number

    # If series is NOT found, but manual number was provided for non-mandatory manual types:
    if manual_number and manual_number.strip() and not is_mandatory_manual:
        clean_val = manual_number.strip()
        all_used = await get_all_used_numbers_for_doc(db, norm_type, issuing_office_id=issuing_office_id)
        if clean_val.lower() in {u.lower() for u in all_used}:
            raise AppException(
                status_code=400,
                error_code="VOUCHER_NUMBER_ALREADY_USED",
                message=f"Voucher number '{clean_val}' is already used. Please choose an unused voucher number.",
            )
        return clean_val

    # If series is NOT found, reject saving as per requirement
    readable_title = norm_type.replace("_", " ").title()
    raise AppException(
        status_code=400,
        error_code="SERIES_NOT_CONFIGURED",
        message=(
            f"No active series configured for this issuing office for {readable_title}. "
            "Please setup or import the default series template in Settings > Series Master before creating this entry."
        ),
    )


async def check_series_status(
    db: AsyncSession,
    document_type: str,
    issuing_office_id: Optional[int] = None,
    office_id: Optional[int] = None,
    series_id: Optional[int] = None,
    company_code: Optional[str] = None,
    voucher_date: Optional[Union[date, datetime, str]] = None,
) -> Dict[str, Any]:
    """
    Returns the series configuration and next available series number for a given document type.
    Enforces issuing office isolation and returns all series options for the voucher dropdown.
    """
    eff_cc = (company_code or current_tenant_company_code.get() or "").upper().strip()
    target_office_id = issuing_office_id or office_id
    raw_doc = document_type.upper().strip()
    norm_type = DOC_TYPE_ALIASES.get(raw_doc, raw_doc)
    readable_title = norm_type.replace("_", " ").title()

    stmt = select(SeriesMaster).where(
        SeriesMaster.document_type.in_([norm_type, raw_doc]),
        SeriesMaster.is_active == True,
    )
    if target_office_id:
        stmt = stmt.where(
            SeriesMaster.issuing_office_id == target_office_id
        ).order_by(
            SeriesMaster.is_default.desc(),
            SeriesMaster.id.asc(),
        )
    else:
        stmt = stmt.order_by(SeriesMaster.is_default.desc(), SeriesMaster.id.asc())

    res = await db.execute(stmt)
    all_series = res.scalars().all()

    # Heal any TRIP_ADVANCE / TRIP_EXPENSE series mistakenly auto-provisioned with a JOB- prefix
    if norm_type in ("TRIP_ADVANCE", "TRIP_EXPENSE") and all_series:
        from app.tenant_db.models import Branch
        healed_any = False
        for s in all_series:
            if (s.prefix or "").startswith("JOB-") and (s.current_number or 0) == 0:
                br_code = ""
                if s.issuing_office_id:
                    br_obj = await db.get(Branch, s.issuing_office_id)
                    if br_obj and br_obj.code:
                        resolved = resolve_series_branch_code(
                            br_obj.code, company_code=eff_cc, branch_id=br_obj.id
                        )
                        if resolved:
                            br_code = f"{resolved}-"
                tag = "ADV" if norm_type == "TRIP_ADVANCE" else "EXP"
                s.prefix = f"{br_code}{tag}-"
                s.series_name = f"{br_code.rstrip('-')} {tag}".strip()
                healed_any = True
        if healed_any:
            await db.commit()

    if not all_series and norm_type in ("LOADING_SLIP", "JOB", "ARRIVAL_REPORT", "TRIP_ADVANCE", "TRIP_EXPENSE"):
        auto_series = await _auto_provision_automatic_series(
            db, norm_type, issuing_office_id=target_office_id, company_code=eff_cc
        )
        await db.commit()
        await db.refresh(auto_series)
        all_series = [auto_series]

    if not all_series:
        return {
            "configured": False,
            "document_type": norm_type,
            "display_name": readable_title,
            "is_mandatory_manual": False,
            "series_mode": "AUTOMATIC",
            "next_number_formatted": "",
            "message": f"No active series configured for issuing office for {readable_title}. Please setup the series in Settings > Series Master before creating this entry.",
            "series_options": [],
        }

    all_used = await get_all_used_numbers_for_doc(db, norm_type, issuing_office_id=target_office_id)
    series_options = []
    chosen_series_data = None

    healed_hq = False
    for s in all_series:
        s_usage = await get_real_voucher_usage(
            db, norm_type, prefix=s.prefix, issuing_office_id=s.issuing_office_id or target_office_id
        )
        if (s.prefix or "").upper().startswith("HQ-") and (s.current_number or 0) == 0 and s_usage.get("count", 0) == 0:
            office_code = None
            if s.issuing_office_id:
                from app.tenant_db.models import Branch
                br_obj = await db.get(Branch, s.issuing_office_id)
                office_code = br_obj.code if br_obj else None
            target_code = resolve_series_branch_code(
                office_code, company_code=eff_cc, branch_id=s.issuing_office_id
            )
            if target_code and target_code != "HQ":
                s.prefix = replace_hq_prefix(s.prefix, target_code)
                s.series_name = replace_hq_series_name(s.series_name, target_code)
                healed_hq = True
        s_inc_month = bool(getattr(s, "include_month", False))
        s_num_len = max(1, min(12, int(getattr(s, "number_length", 4) or 4)))
        s_disp = compute_series_display_data(s, real_usage=s_usage, voucher_date=voucher_date)
        s_next_fmt = s_disp["next_number_formatted"]
        s_next_num = s_disp["next_number"]
        s_used_lower, s_used_tokens = build_used_lookup(
            all_used, s.prefix or "", s.suffix or "", include_month=s_inc_month, number_length=s_num_len
        )
        while is_voucher_used(s_next_fmt, s_used_lower, s_used_tokens, s.prefix or "", s.suffix or "", include_month=s_inc_month, number_length=s_num_len):
            s_next_num += 1
            s_next_fmt = format_series_number(
                s.prefix or "", s_next_num, s.suffix or "", number_length=s_num_len, include_month=s_inc_month, voucher_date=voucher_date
            )

        opt_label = s.series_name or s.prefix
        series_options.append({
            "id": s.id,
            "series_name": opt_label,
            "prefix": s.prefix,
            "suffix": s.suffix or "",
            "starting_number": s.starting_number,
            "end_number": s.end_number,
            "include_month": s_inc_month,
            "number_length": s_num_len,
            "current_number": s_disp["current_number"],
            "next_number": s_next_num,
            "next_number_formatted": s_next_fmt,
            "series_mode": s_disp["series_mode"],
            "is_default": bool(s.is_default),
            "issuing_office_id": s.issuing_office_id,
            "display_label": f"{opt_label} ({s_next_fmt})",
        })

        if series_id and s.id == series_id:
            chosen_series_data = (s, s_disp, s_next_num, s_next_fmt)

    if healed_hq:
        await db.commit()

    if not chosen_series_data:
        first_s = all_series[0]
        first_opt = series_options[0]
        chosen_series_data = (
            first_s,
            {"current_number": first_opt["current_number"], "last_used_formatted": None, "series_mode": first_opt["series_mode"]},
            first_opt["next_number"],
            first_opt["next_number_formatted"],
        )

    series, disp, next_num, next_fmt = chosen_series_data

    return {
        "configured": True,
        "id": series.id,
        "series_id": series.id,
        "document_type": series.document_type,
        "display_name": readable_title,
        "series_name": series.series_name,
        "prefix": series.prefix,
        "suffix": series.suffix or "",
        "starting_number": series.starting_number,
        "current_number": disp["current_number"],
        "end_number": series.end_number,
        "include_month": bool(getattr(series, "include_month", False)),
        "number_length": max(1, min(12, int(getattr(series, "number_length", 4) or 4))),
        "last_used_formatted": disp.get("last_used_formatted"),
        "next_number": next_num,
        "next_number_formatted": next_fmt,
        "financial_year": series.financial_year,
        "series_mode": disp["series_mode"],
        "is_default": bool(series.is_default),
        "is_mandatory_manual": False,
        "is_active": series.is_active,
        "issuing_office_id": series.issuing_office_id,
        "series_options": series_options,
    }


async def initialize_all_standard_series(
    db: AsyncSession,
    financial_year: str = "2026-2027",
    exclude_manual: bool = True,
    office_id: Optional[int] = None,
    company_code: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Initializes default series templates for automatic voucher types.
    Can be targeted to a specific issuing office, all active offices, or global company default.
    Each issuing office receives its own unique prefix with its branch code and separate sequence.
    Manual series are excluded so users set them up on their own.
    """
    from app.tenant_db.models import Branch

    # 1. Ensure categories exist
    cat_map = {}
    categories = [
        {"code": "TRANSPORT", "name": "Transport Documents", "description": "LR, Hire Challan, POD, Dispatch"},
        {"code": "BILLING", "name": "Customer Invoicing", "description": "Transport Invoices, General Invoices, Proforma"},
        {"code": "ACCOUNTS", "name": "Accounting Vouchers", "description": "Purchases, Receipts, Payments, Notes, Contra"},
    ]
    for c in categories:
        existing_cat = (await db.execute(select(SeriesCategory).where(SeriesCategory.code == c["code"]))).scalar_one_or_none()
        if not existing_cat:
            cat_obj = SeriesCategory(
                name=c["name"],
                code=c["code"],
                description=c["description"],
                is_active=True,
            )
            db.add(cat_obj)
            await db.flush()
            cat_map[c["code"]] = cat_obj.id
        else:
            cat_map[c["code"]] = existing_cat.id

    # 2. Resolve target issuing offices
    if office_id:
        target_branches = (await db.execute(select(Branch).where(Branch.id == office_id))).scalars().all()
    else:
        target_branches = (await db.execute(select(Branch).where(Branch.is_active == True).order_by(Branch.is_head_office.desc(), Branch.id.asc()))).scalars().all()

    # If no branches exist yet (e.g. upon fresh tenant onboarding), seed global automatic series
    if not target_branches:
        target_branches = [None]

    # 3. Seed office-isolated standard series (automatic series only)
    created_list = []
    for branch in target_branches:
        branch_id = branch.id if branch else None
        branch_name = branch.name if branch else "Company Default"
        branch_code = resolve_series_branch_code(
            branch.code, company_code=company_code, branch_id=branch.id
        ) if branch else ""

        for meta in STANDARD_VOUCHER_METADATA:
            mode = (meta.get("series_mode") or "AUTOMATIC").upper().strip()
            if exclude_manual and (mode == "MANUAL" or meta.get("is_mandatory_manual")):
                continue

            doc_type = meta["document_type"]
            doc_tag = meta.get("code") or doc_type[:3]
            office_prefix = f"{branch_code}-{doc_tag}-" if branch_code else f"{doc_tag}-"

            stmt = select(SeriesMaster).where(
                SeriesMaster.document_type == doc_type,
                SeriesMaster.issuing_office_id == branch_id,
                SeriesMaster.financial_year == financial_year,
            )
            existing = (await db.execute(stmt)).scalar_one_or_none()
            if not existing:
                cat_id = cat_map.get(meta["category_code"])
                series_obj = SeriesMaster(
                    category_id=cat_id,
                    issuing_office_id=branch_id,
                    document_type=doc_type,
                    series_name=f"{branch_code} {doc_tag}".strip() if branch_code else None,
                    prefix=office_prefix,
                    suffix=meta.get("suffix", ""),
                    starting_number=meta.get("starting_number", 1),
                    current_number=0,
                    financial_year=financial_year,
                    series_mode="AUTOMATIC",
                    is_default=True,
                    is_active=True,
                )
                db.add(series_obj)
                await db.flush()
                real_usage = await get_real_voucher_usage(db, series_obj.document_type, prefix=series_obj.prefix, issuing_office_id=branch_id)
                disp = compute_series_display_data(series_obj, real_usage=real_usage)
                created_list.append({
                    "id": series_obj.id,
                    "document_type": series_obj.document_type,
                    "issuing_office_id": branch_id,
                    "issuing_office_name": branch_name,
                    "prefix": series_obj.prefix,
                    "suffix": series_obj.suffix,
                    "starting_number": series_obj.starting_number,
                    "current_number": disp["current_number"],
                    "include_month": bool(getattr(series_obj, "include_month", False)),
                    "number_length": max(1, min(12, int(getattr(series_obj, "number_length", 4) or 4))),
                    "last_used_formatted": disp["last_used_formatted"],
                    "next_number": disp["next_number"],
                    "next_number_formatted": disp["next_number_formatted"],
                    "financial_year": series_obj.financial_year,
                    "series_mode": disp["series_mode"],
                    "is_mandatory_manual": False,
                    "is_active": True,
                })

    await db.commit()
    return created_list

