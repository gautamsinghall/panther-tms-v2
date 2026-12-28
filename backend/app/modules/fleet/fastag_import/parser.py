import csv
import hashlib
import io
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Optional, Tuple

MAX_FILE_BYTES = 15 * 1024 * 1024  # 15 MB
MAX_STATEMENT_ROWS = 10000

ICICI_HEADER_COLS = [
    "transaction date time",
    "processed date time",
    "licence plate no",
    "tag account no.",
    "group",
    "activity",
    "plaza code",
    "transaction description",
    "unique transaction id",
    "amount(cr)",
    "amount(dr)",
]


def clean_cell_text(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, datetime):
        return val.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(val, date):
        return val.strftime("%Y-%m-%d")
    s = str(val).replace("\xa0", " ").replace("\u200b", "")
    return re.sub(r"\s+", " ", s).strip()


def normalize_header(val: Any) -> str:
    return re.sub(r"\s+", " ", clean_cell_text(val).lower())


def compute_header_fingerprint(headers: List[str]) -> str:
    normed = [normalize_header(h) for h in headers if clean_cell_text(h)]
    return hashlib.sha256("|".join(normed).encode("utf-8")).hexdigest()


ICICI_FINGERPRINT = compute_header_fingerprint(ICICI_HEADER_COLS)

BUILTIN_ICICI_PROFILE = {
    "name": "ICICI Bank FASTag (OnlineStatement Fleet)",
    "issuer_name": "ICICI Bank",
    "version": 1,
    "header_fingerprint": ICICI_FINGERPRINT,
    "date_format": "%Y-%m-%d %H:%M:%S",
    "amount_style": "SEPARATE_CR_DR",
    "footer_keywords": ["total", "grand total"],
    "column_mapping": {
        "txn_datetime": "Transaction Date Time",
        "processed_datetime": "Processed Date Time",
        "vehicle_no": "Licence Plate No",
        "tag_id": "Tag Account No.",
        "group_name": "Group",
        "activity": "Activity",
        "plaza_code": "Plaza Code",
        "description": "Transaction Description",
        "txn_id": "Unique Transaction ID",
        "cr_amount": "Amount(CR)",
        "dr_amount": "Amount(DR)",
    },
}


def parse_decimal(val: Any) -> Optional[Decimal]:
    if val is None:
        return None
    if isinstance(val, Decimal):
        return val.quantize(Decimal("0.01"))
    if isinstance(val, (int, float)):
        return Decimal(str(val)).quantize(Decimal("0.01"))
    s = clean_cell_text(val).replace(",", "").replace("₹", "").replace("Rs.", "").replace("INR", "").strip()
    if not s or s == "-":
        return None
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg = True
        s = s[1:-1].strip()
    try:
        d = Decimal(s).quantize(Decimal("0.01"))
        return -d if neg else d
    except (InvalidOperation, ValueError):
        return None


def parse_statement_datetime(val: Any, preferred_fmt: Optional[str] = None) -> Optional[datetime]:
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.replace(tzinfo=timezone.utc) if val.tzinfo is None else val
    if isinstance(val, date):
        return datetime(val.year, val.month, val.day, tzinfo=timezone.utc)
    s = clean_cell_text(val)
    if not s:
        return None

    fmts = []
    if preferred_fmt:
        fmts.append(preferred_fmt)
    fmts.extend([
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y %H:%M",
        "%d-%m-%Y",
        "%d-%b-%Y %H:%M:%S",
        "%d-%b-%Y",
        "%d-%b-%y %H:%M:%S",
        "%d-%b-%y",
        "%d %b %Y %H:%M:%S",
        "%d %b %Y",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y",
    ])
    for fmt in fmts:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


@dataclass
class ParsedStatementRow:
    row_number: int
    txn_datetime: Optional[datetime]
    processed_datetime: Optional[datetime]
    vehicle_no_raw: str
    tag_id: str
    group_name: str
    plaza_code: str
    plaza_name: str
    activity: str
    description: str
    txn_id: str
    dr_cr: str  # DR or CR
    amount: Decimal
    running_balance: Optional[Decimal]
    row_type: str  # TOLL, RECHARGE, REFUND, FEE, TRANSFER, DEPOSIT, TAX_PARKED, OTHER
    sub_type: Optional[str]
    raw_row: Dict[str, Any]
    balance_chain_valid: Optional[bool] = None
    balance_chain_error: Optional[str] = None


@dataclass
class StatementParseResult:
    file_type: str
    file_hash: str
    header_row_index: int
    headers: List[str]
    header_fingerprint: str
    matched_profile_source: str  # SAVED_PROFILE, BUILTIN_ICICI, NEEDS_MAPPING
    matched_profile_id: Optional[int] = None
    account_identifier_in_file: Optional[str] = None
    opening_balance: Optional[Decimal] = None
    closing_balance: Optional[Decimal] = None
    expected_closing_balance: Optional[Decimal] = None
    footer_cr_total: Optional[Decimal] = None
    footer_dr_total: Optional[Decimal] = None
    parsed_cr_total: Decimal = Decimal("0.00")
    parsed_dr_total: Decimal = Decimal("0.00")
    reconciliation_passed: bool = True
    reconciliation_diff: Decimal = Decimal("0.00")
    reconciliation_message: Optional[str] = None
    is_pdf: bool = False
    is_scanned_pdf: bool = False
    requires_preview_confirmation: bool = False
    sample_raw_rows: List[List[Any]] = field(default_factory=list)
    suggested_mapping: Dict[str, str] = field(default_factory=dict)
    rows: List[ParsedStatementRow] = field(default_factory=list)
    error_code: Optional[str] = None
    error_message: Optional[str] = None


def suggest_column_mapping(headers: List[str]) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for raw_h in headers:
        h = normalize_header(raw_h)
        if not h:
            continue
        if "txn_datetime" not in mapping and any(k in h for k in ("transaction date", "txn date", "date time", "trans date")) or h == "date":
            mapping["txn_datetime"] = raw_h
        elif "processed_datetime" not in mapping and "processed" in h and "date" in h:
            mapping["processed_datetime"] = raw_h
        elif "vehicle_no" not in mapping and any(k in h for k in ("licence plate", "license plate", "vehicle", "reg no", "truck")):
            mapping["vehicle_no"] = raw_h
        elif "tag_id" not in mapping and any(k in h for k in ("tag account", "tag id", "tag no", "epc")):
            mapping["tag_id"] = raw_h
        elif "plaza_code" not in mapping and "plaza" in h:
            mapping["plaza_code"] = raw_h
        elif "activity" not in mapping and any(k in h for k in ("activity", "txn type", "transaction type", "type")):
            mapping["activity"] = raw_h
        elif "description" not in mapping and any(k in h for k in ("description", "narration", "particulars", "remarks")):
            mapping["description"] = raw_h
        elif "txn_id" not in mapping and any(k in h for k in ("unique transaction", "txn id", "transaction id", "reference", "rrn", "ref no")):
            mapping["txn_id"] = raw_h
        elif "cr_amount" not in mapping and any(k in h for k in ("amount(cr)", "credit", "cr amount")):
            mapping["cr_amount"] = raw_h
        elif "dr_amount" not in mapping and any(k in h for k in ("amount(dr)", "debit", "dr amount")):
            mapping["dr_amount"] = raw_h
        elif "amount" not in mapping and h in ("amount", "txn amount", "transaction amount"):
            mapping["amount"] = raw_h
        elif "dr_cr" not in mapping and h in ("dr/cr", "cr/dr", "drcr", "type (dr/cr)"):
            mapping["dr_cr"] = raw_h
        elif "running_balance" not in mapping and any(k in h for k in ("balance", "closing bal", "available bal")):
            mapping["running_balance"] = raw_h
    return mapping


def classify_fastag_row(activity: str, description: str, plaza: str, dr_cr: str, amount: Decimal) -> Tuple[str, Optional[str]]:
    act = clean_cell_text(activity).upper()
    desc = clean_cell_text(description).upper()
    plz = clean_cell_text(plaza).upper()

    # 1. Exact Toll Crossing
    if act.startswith("TRIP") or "RRN NO" in act or "TOLL" in desc and "CHARGEBACK" not in desc and "DEPOSIT" not in desc and "TRANSFER" not in desc:
        if dr_cr == "DR":
            return "TOLL", "TOLL_TRIP"
        if dr_cr == "CR" and amount > 0:
            return "REFUND", "TOLL_REVERSAL"

    # 2. Explicit Recharge / Wallet Top-up Credits
    if act in ("PAYMENT", "RECHARGE", "TOPUP", "TOP-UP", "WALLET LOAD") or (
        dr_cr == "CR" and any(k in desc for k in (
            "RECEIVED PAYMENT", "CORPORATE INTERNET BANKING", "BHARAT BILL PAY",
            "NEFT", "RTGS", "IMPS", "UPI", "WALLET RECHARGE", "TOP UP", "TOP-UP", "ONLINE PAYMENT",
        ))
    ):
        if dr_cr == "CR":
            return "RECHARGE", "PAYMENT_CREDIT"

    # 3. Adjustments, Chargebacks, Fees, Tax, Inter-Vehicle Transfers
    if "GOODS AND SERVICES TAX" in desc or "IGST" in desc or "CGST" in desc or "SGST" in desc or "GST(" in desc:
        return "TAX_PARKED", "GST_PARKED"

    if "CHARGEBACK" in desc or "DISPUTE CREDIT" in desc or "REVERSAL" in desc or "REFUND" in desc or "CASHBACK" in desc:
        if dr_cr == "CR":
            return "REFUND", "CHARGEBACK_CREDIT"
        return "TOLL", "CHARGEBACK_DEBIT"

    if "BALANCE RECEIVED FROM VEHICLE" in desc or "BALANCE TRANSFERRED TO VEHICLE" in desc or "OUTSTANDING AMOUNT RECOVERED FOR OTHER VEHICLE" in desc:
        return "TRANSFER", "WALLET_TRANSFER_IN" if dr_cr == "CR" else "WALLET_TRANSFER_OUT"

    if "TRANSFERRED TAG DEPOSIT" in desc or "SECURITY DEPOSIT" in desc:
        return "DEPOSIT", "TAG_DEPOSIT"

    if any(k in desc for k in ("ISSUANCE FEE", "TAG FEE", "ANNUAL FEE", "REPLACEMENT FEE", "CHARGES", "PENALTY")):
        if dr_cr == "DR":
            return "FEE", "TAG_FEE"

    # Fallback: if debit with a toll plaza code present
    if dr_cr == "DR" and plz and not act:
        return "TOLL", "TOLL_PLAZA"

    return "OTHER", "UNCLASSIFIED"


def _extract_grid_from_xlsx(content: bytes, sheet_pattern: Optional[str] = None) -> List[List[Any]]:
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True, read_only=True)
    ws = None
    if sheet_pattern:
        pat = sheet_pattern.lower()
        for name in wb.sheetnames:
            if pat in name.lower():
                ws = wb[name]
                break
    if ws is None:
        ws = wb.active
    rows: List[List[Any]] = []
    for r in ws.iter_rows(values_only=True):
        rows.append(list(r))
    wb.close()
    return rows


def _extract_grid_from_xls(content: bytes) -> List[List[Any]]:
    try:
        import xlrd

        wb = xlrd.open_workbook(file_contents=content)
        ws = wb.sheet_by_index(0)
        rows: List[List[Any]] = []
        for r_idx in range(ws.nrows):
            row_vals: List[Any] = []
            for c_idx in range(ws.ncols):
                cell = ws.cell(r_idx, c_idx)
                if cell.ctype == xlrd.XL_CELL_DATE:
                    dt = xlrd.xldate_as_datetime(cell.value, wb.datemode)
                    row_vals.append(dt)
                else:
                    row_vals.append(cell.value)
            rows.append(row_vals)
        return rows
    except Exception:
        # Some portals export TSV/CSV text disguised with .xls extension
        text = content.decode("utf-8", errors="replace")
        delim = "\t" if "\t" in text.splitlines()[0] else ","
        return [r for r in csv.reader(io.StringIO(text), delimiter=delim)]


def _extract_grid_from_csv(content: bytes) -> List[List[Any]]:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            text = content.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = content.decode("utf-8", errors="replace")
    sample = "\n".join(text.splitlines()[:5])
    delim = "\t" if sample.count("\t") > sample.count(",") else ","
    return [r for r in csv.reader(io.StringIO(text), delimiter=delim)]


def _extract_grid_from_pdf(content: bytes, password: Optional[str] = None) -> Tuple[List[List[Any]], bool]:
    from pypdf import PdfReader
    import pdfplumber

    reader = PdfReader(io.BytesIO(content))
    pdf_bytes = content
    if reader.is_encrypted:
        if not password:
            raise ValueError("PDF_PASSWORD_REQUIRED")
        dec = reader.decrypt(password)
        if dec == 0:
            raise ValueError("PDF_PASSWORD_INVALID")
        from pypdf import PdfWriter

        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        out = io.BytesIO()
        writer.write(out)
        pdf_bytes = out.getvalue()

    total_chars = 0
    extracted_rows: List[List[Any]] = []
    seen_header_norm: Optional[Tuple[str, ...]] = None

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            total_chars += len(txt.strip())
            tables = page.extract_tables() or []
            for tbl in tables:
                for row in tbl:
                    if not row or not any(clean_cell_text(c) for c in row):
                        continue
                    norm_tuple = tuple(normalize_header(c) for c in row)
                    if seen_header_norm is None and any(
                        "date" in c for c in norm_tuple
                    ) and any(k in "|".join(norm_tuple) for k in ("amount", "debit", "credit", "plaza", "vehicle")):
                        seen_header_norm = norm_tuple
                        extracted_rows.append(list(row))
                        continue
                    # Skip repeated headers on subsequent PDF pages
                    if seen_header_norm and norm_tuple == seen_header_norm:
                        continue
                    extracted_rows.append(list(row))

            # Fallback line-based extraction when PDF uses whitespace columns without ruling lines
            if not tables and txt.strip():
                for line in txt.splitlines():
                    s = line.strip()
                    if not s:
                        continue
                    parts = re.split(r"\s{2,}|\t+", s)
                    if len(parts) >= 3:
                        extracted_rows.append(parts)

    is_scanned = total_chars < 20 and len(extracted_rows) == 0
    return extracted_rows, is_scanned


def _extract_preamble_metadata(preamble_rows: List[List[Any]]) -> Tuple[Optional[str], Optional[Decimal], Optional[Decimal]]:
    acct_id: Optional[str] = None
    opening_bal: Optional[Decimal] = None
    closing_bal: Optional[Decimal] = None

    for row in preamble_rows:
        joined = " | ".join(clean_cell_text(c) for c in row if clean_cell_text(c))
        low = joined.lower()
        if not acct_id:
            m = re.search(r"(?:customer\s*id|account\s*(?:no|number|id)|wallet\s*id|corporate\s*id)\s*[:\-]?\s*([A-Za-z0-9\-_]+)", joined, re.I)
            if m:
                acct_id = m.group(1).strip()
        if opening_bal is None and "opening balance" in low:
            for c in row:
                d = parse_decimal(c)
                if d is not None:
                    opening_bal = d
                    break
        if closing_bal is None and "closing balance" in low:
            for c in row:
                d = parse_decimal(c)
                if d is not None:
                    closing_bal = d
                    break
    return acct_id, opening_bal, closing_bal


def _detect_header_row(grid: List[List[Any]], forced_row_idx: Optional[int] = None) -> Tuple[int, List[str]]:
    if forced_row_idx is not None and 0 <= forced_row_idx < len(grid):
        hdrs = [clean_cell_text(c) for c in grid[forced_row_idx]]
        while hdrs and not hdrs[-1]:
            hdrs.pop()
        return forced_row_idx, hdrs

    best_idx = 0
    best_score = -1
    best_hdrs: List[str] = []
    scan_limit = min(len(grid), 35)
    keywords = (
        "date", "vehicle", "licence", "license", "plaza", "activity",
        "description", "transaction", "amount", "debit", "credit", "tag", "balance",
    )
    for idx in range(scan_limit):
        row = grid[idx]
        cells = [clean_cell_text(c) for c in row]
        while cells and not cells[-1]:
            cells.pop()
        non_empty = [c for c in cells if c]
        if len(non_empty) < 4:
            continue
        score = 0
        for c in non_empty:
            cl = c.lower()
            if any(k in cl for k in keywords):
                score += 1
        # Exact ICICI header boost
        if compute_header_fingerprint(cells) == ICICI_FINGERPRINT:
            return idx, cells
        if score > best_score:
            best_score = score
            best_idx = idx
            best_hdrs = cells

    if best_score < 2 and grid:
        first = [clean_cell_text(c) for c in grid[0]]
        while first and not first[-1]:
            first.pop()
        return 0, first
    return best_idx, best_hdrs


def validate_running_balance_chain(
    rows: List[ParsedStatementRow],
    opening_balance: Optional[Decimal] = None,
) -> Tuple[bool, Decimal, Optional[str]]:
    """Verify row-wise running balance arithmetic where balance values exist."""
    prev_bal: Optional[Decimal] = opening_balance
    failed_msgs: List[str] = []

    for r in rows:
        if r.running_balance is None:
            continue
        delta = r.amount if r.dr_cr == "CR" else -r.amount
        if prev_bal is None:
            # First row with running balance establishes chain baseline unless opening balance was supplied
            r.balance_chain_valid = True
            prev_bal = r.running_balance
            continue
        expected = (prev_bal + delta).quantize(Decimal("0.01"))
        diff = (r.running_balance - expected).quantize(Decimal("0.01"))
        if abs(diff) >= Decimal("0.01"):
            r.balance_chain_valid = False
            r.balance_chain_error = f"Expected balance Rs {expected:,.2f}, got Rs {r.running_balance:,.2f} (diff Rs {diff:+,.2f})"
            failed_msgs.append(f"Row {r.row_number}: {r.balance_chain_error}")
        else:
            r.balance_chain_valid = True
        prev_bal = r.running_balance

    if failed_msgs:
        return False, Decimal("0.00"), f"Running balance mismatch at {len(failed_msgs)} row(s): {failed_msgs[0]}"
    return True, Decimal("0.00"), None


def parse_fastag_statement_file(
    file_name: str,
    content: bytes,
    expected_account_identifier: Optional[str] = None,
    saved_profiles: Optional[List[Dict[str, Any]]] = None,
    override_mapping: Optional[Dict[str, Any]] = None,
    password: Optional[str] = None,
) -> StatementParseResult:
    file_hash = hashlib.sha256(content).hexdigest()
    ext = (file_name.rsplit(".", 1)[-1] if "." in file_name else "").lower()
    if len(content) > MAX_FILE_BYTES:
        raise ValueError(f"File exceeds the 15 MB limit ({len(content) / (1024 * 1024):.1f} MB uploaded).")

    is_pdf = ext == "pdf"
    is_scanned_pdf = False
    file_type = ext.upper() if ext in ("xlsx", "xls", "csv", "pdf") else "UNKNOWN"
    if file_type == "UNKNOWN":
        raise ValueError("Unsupported file type. Please upload an Excel (.xlsx / .xls), CSV, or PDF statement.")

    sheet_pattern = override_mapping.get("sheet_pattern") if override_mapping else None
    if ext == "xlsx":
        grid = _extract_grid_from_xlsx(content, sheet_pattern=sheet_pattern)
    elif ext == "xls":
        grid = _extract_grid_from_xls(content)
    elif ext == "csv":
        grid = _extract_grid_from_csv(content)
    else:
        grid, is_scanned_pdf = _extract_grid_from_pdf(content, password=password)

    if is_scanned_pdf:
        return StatementParseResult(
            file_type="PDF",
            file_hash=file_hash,
            header_row_index=0,
            headers=[],
            header_fingerprint="",
            matched_profile_source="NEEDS_MAPPING",
            is_pdf=True,
            is_scanned_pdf=True,
            requires_preview_confirmation=True,
            reconciliation_passed=False,
            error_code="SCANNED_PDF_REQUIRES_DRAFT",
            reconciliation_message="This appears to be a scanned/image PDF with no readable text layer. Use Excel/CSV for best results, or upload verified draft rows for preview confirmation.",
        )

    forced_row = override_mapping.get("header_row_index") if override_mapping else None
    hdr_idx, headers = _detect_header_row(grid, forced_row_idx=forced_row)
    fingerprint = compute_header_fingerprint(headers)
    acct_id_in_file, open_bal, close_bal = _extract_preamble_metadata(grid[:hdr_idx])

    # Account / Customer ID check (§5 Step 0)
    if expected_account_identifier and acct_id_in_file:
        exp_norm = re.sub(r"[^A-Z0-9]", "", expected_account_identifier.upper())
        got_norm = re.sub(r"[^A-Z0-9]", "", acct_id_in_file.upper())
        if exp_norm and got_norm and exp_norm != got_norm:
            return StatementParseResult(
                file_type=file_type,
                file_hash=file_hash,
                header_row_index=hdr_idx,
                headers=headers,
                header_fingerprint=fingerprint,
                matched_profile_source="REJECTED",
                account_identifier_in_file=acct_id_in_file,
                is_pdf=is_pdf,
                requires_preview_confirmation=is_pdf,
                reconciliation_passed=False,
                error_code="ACCOUNT_MISMATCH",
                error_message=f"Selected account ID ({expected_account_identifier}) does not match file account ID ({acct_id_in_file}). Nothing posted.",
            )

    # Resolve profile: explicit mapping > saved account/office profile > built-in ICICI > stop for mapping
    active_profile: Optional[Dict[str, Any]] = None
    profile_source = "NEEDS_MAPPING"
    matched_profile_id: Optional[int] = None

    if override_mapping and override_mapping.get("column_mapping"):
        active_profile = override_mapping
        profile_source = "CUSTOM_OVERRIDE"
    else:
        for prof in (saved_profiles or []):
            if prof.get("is_active", True) and prof.get("header_fingerprint") == fingerprint:
                active_profile = prof
                profile_source = "SAVED_PROFILE"
                matched_profile_id = prof.get("id")
                break
        if active_profile is None and fingerprint == ICICI_FINGERPRINT:
            active_profile = BUILTIN_ICICI_PROFILE
            profile_source = "BUILTIN_ICICI"

    sample_raw_rows = [
        [clean_cell_text(c) for c in r[:len(headers)]]
        for r in grid[hdr_idx + 1 : hdr_idx + 11]
        if any(clean_cell_text(c) for c in r)
    ]

    if active_profile is None:
        return StatementParseResult(
            file_type=file_type,
            file_hash=file_hash,
            header_row_index=hdr_idx,
            headers=headers,
            header_fingerprint=fingerprint,
            matched_profile_source="NEEDS_MAPPING",
            account_identifier_in_file=acct_id_in_file,
            opening_balance=open_bal,
            closing_balance=close_bal,
            is_pdf=is_pdf,
            requires_preview_confirmation=is_pdf,
            sample_raw_rows=sample_raw_rows,
            suggested_mapping=suggest_column_mapping(headers),
            reconciliation_message="New or changed statement column format detected. Map the columns once and confirm preview.",
        )

    col_map: Dict[str, str] = active_profile.get("column_mapping") or {}
    amount_style: str = active_profile.get("amount_style") or "SEPARATE_CR_DR"
    date_fmt: str = active_profile.get("date_format") or "%Y-%m-%d %H:%M:%S"
    footer_kws = [k.lower() for k in (active_profile.get("footer_keywords") or ["total"])]

    hdr_index_map: Dict[str, int] = {}
    for idx, h in enumerate(headers):
        nh = normalize_header(h)
        if nh and nh not in hdr_index_map:
            hdr_index_map[nh] = idx

    def col_val(row: List[Any], field_key: str) -> Any:
        col_name = col_map.get(field_key)
        if not col_name:
            return None
        c_idx = hdr_index_map.get(normalize_header(col_name))
        if c_idx is None or c_idx >= len(row):
            return None
        return row[c_idx]

    parsed_rows: List[ParsedStatementRow] = []
    footer_cr: Optional[Decimal] = None
    footer_dr: Optional[Decimal] = None
    parsed_cr = Decimal("0.00")
    parsed_dr = Decimal("0.00")

    for raw_r_idx in range(hdr_idx + 1, len(grid)):
        raw_row = grid[raw_r_idx]
        if not any(clean_cell_text(c) for c in raw_row):
            continue

        # Detect footer Total row in any column and ignore scratch calculations below it
        row_cells_lower = [normalize_header(c) for c in raw_row[: max(len(headers), 12)] if clean_cell_text(c)]
        is_footer = any(fc in footer_kws for fc in row_cells_lower)
        dt_val = parse_statement_datetime(col_val(raw_row, "txn_datetime"), date_fmt)

        if is_footer and dt_val is None:
            cr_d = parse_decimal(col_val(raw_row, "cr_amount"))
            dr_d = parse_decimal(col_val(raw_row, "dr_amount"))
            if cr_d is not None:
                footer_cr = cr_d
            if dr_d is not None:
                footer_dr = dr_d
            break

        # Skip trailing scratch rows after valid rows if both datetime & txn_id & activity are missing
        act_str = clean_cell_text(col_val(raw_row, "activity"))
        desc_str = clean_cell_text(col_val(raw_row, "description"))
        txn_id_str = clean_cell_text(col_val(raw_row, "txn_id"))
        veh_str = clean_cell_text(col_val(raw_row, "vehicle_no"))
        tag_str = clean_cell_text(col_val(raw_row, "tag_id"))
        if dt_val is None and not act_str and not txn_id_str and not veh_str:
            continue

        if len(parsed_rows) >= MAX_STATEMENT_ROWS:
            raise ValueError(f"Statement exceeds the maximum limit of {MAX_STATEMENT_ROWS} rows per upload.")

        dr_cr = "DR"
        amt = Decimal("0.00")
        if amount_style == "SEPARATE_CR_DR":
            cr_val = parse_decimal(col_val(raw_row, "cr_amount")) or Decimal("0.00")
            dr_val = parse_decimal(col_val(raw_row, "dr_amount")) or Decimal("0.00")
            if cr_val > Decimal("0.00"):
                dr_cr = "CR"
                amt = cr_val
            else:
                dr_cr = "DR"
                amt = abs(dr_val)
        elif amount_style == "SINGLE_SIGNED":
            raw_amt = parse_decimal(col_val(raw_row, "amount")) or Decimal("0.00")
            if raw_amt < Decimal("0.00"):
                dr_cr = "DR"
                amt = abs(raw_amt)
            else:
                dr_cr = "CR"
                amt = raw_amt
        else:
            amt = abs(parse_decimal(col_val(raw_row, "amount")) or Decimal("0.00"))
            flag = clean_cell_text(col_val(raw_row, "dr_cr")).upper()
            dr_cr = "CR" if flag.startswith("C") else "DR"

        run_bal = parse_decimal(col_val(raw_row, "running_balance"))
        plaza_raw = clean_cell_text(col_val(raw_row, "plaza_code"))
        plaza_code = "" if plaza_raw in ("-", "--") else plaza_raw
        row_type, sub_type = classify_fastag_row(act_str, desc_str, plaza_code, dr_cr, amt)

        if dr_cr == "CR":
            parsed_cr += amt
        else:
            parsed_dr += amt

        raw_dict = {
            headers[i] if i < len(headers) else f"col_{i}": clean_cell_text(raw_row[i])
            for i in range(min(len(headers), len(raw_row)))
        }

        parsed_rows.append(
            ParsedStatementRow(
                row_number=len(parsed_rows) + 1,
                txn_datetime=dt_val,
                processed_datetime=parse_statement_datetime(col_val(raw_row, "processed_datetime"), date_fmt),
                vehicle_no_raw=veh_str,
                tag_id="" if tag_str in ("-", "--") else tag_str,
                group_name=clean_cell_text(col_val(raw_row, "group_name")),
                plaza_code=plaza_code,
                plaza_name=plaza_code or desc_str[:80],
                activity=act_str,
                description=desc_str,
                txn_id="" if txn_id_str in ("-", "--") else txn_id_str,
                dr_cr=dr_cr,
                amount=amt.quantize(Decimal("0.01")),
                running_balance=run_bal,
                row_type=row_type,
                sub_type=sub_type,
                raw_row=raw_dict,
            )
        )

    # Check Group ID if single consistent group value mismatches selected account_identifier
    if not acct_id_in_file and expected_account_identifier and parsed_rows:
        groups = {r.group_name.strip() for r in parsed_rows if r.group_name.strip()}
        if len(groups) == 1:
            only_group = next(iter(groups))
            acct_id_in_file = only_group
            exp_norm = re.sub(r"[^A-Z0-9]", "", expected_account_identifier.upper())
            got_norm = re.sub(r"[^A-Z0-9]", "", only_group.upper())
            if exp_norm and got_norm and exp_norm != got_norm:
                return StatementParseResult(
                    file_type=file_type,
                    file_hash=file_hash,
                    header_row_index=hdr_idx,
                    headers=headers,
                    header_fingerprint=fingerprint,
                    matched_profile_source="REJECTED",
                    account_identifier_in_file=acct_id_in_file,
                    is_pdf=is_pdf,
                    requires_preview_confirmation=is_pdf,
                    reconciliation_passed=False,
                    error_code="ACCOUNT_MISMATCH",
                    error_message=f"Selected account ID ({expected_account_identifier}) does not match statement Group/Account ID ({only_group}). Nothing posted.",
                )

    # Reconciliation validations (§5)
    recon_passed = True
    recon_diff = Decimal("0.00")
    recon_msgs: List[str] = []
    expected_closing: Optional[Decimal] = None

    # 1. Footer CR/DR total check
    if footer_cr is not None and abs(footer_cr - parsed_cr) >= Decimal("0.01"):
        recon_passed = False
        diff = parsed_cr - footer_cr
        recon_diff = diff
        recon_msgs.append(f"Credit total mismatch: statement footer Rs {footer_cr:,.2f} vs parsed Rs {parsed_cr:,.2f} (diff Rs {diff:+,.2f})")

    if footer_dr is not None and abs(footer_dr - parsed_dr) >= Decimal("0.01"):
        recon_passed = False
        diff = parsed_dr - footer_dr
        recon_diff = diff
        recon_msgs.append(f"Debit total mismatch: statement footer Rs {footer_dr:,.2f} vs parsed Rs {parsed_dr:,.2f} (diff Rs {diff:+,.2f})")

    # 2. Opening + Credits - Debits == Closing
    if open_bal is not None and close_bal is not None:
        expected_closing = (open_bal + parsed_cr - parsed_dr).quantize(Decimal("0.01"))
        diff = (close_bal - expected_closing).quantize(Decimal("0.01"))
        if abs(diff) >= Decimal("0.01"):
            recon_passed = False
            recon_diff = diff
            recon_msgs.append(
                f"Balance mismatch: Opening ({open_bal:,.2f}) + Credits ({parsed_cr:,.2f}) - Debits ({parsed_dr:,.2f}) = {expected_closing:,.2f}, file Closing = {close_bal:,.2f} (diff Rs {diff:+,.2f})"
            )

    # 3. Row-wise running balance chain check
    chain_ok, _, chain_msg = validate_running_balance_chain(parsed_rows, open_bal)
    if not chain_ok:
        recon_passed = False
        if chain_msg:
            recon_msgs.append(chain_msg)

    return StatementParseResult(
        file_type=file_type,
        file_hash=file_hash,
        header_row_index=hdr_idx,
        headers=headers,
        header_fingerprint=fingerprint,
        matched_profile_source=profile_source,
        matched_profile_id=matched_profile_id,
        account_identifier_in_file=acct_id_in_file,
        opening_balance=open_bal,
        closing_balance=close_bal,
        expected_closing_balance=expected_closing,
        footer_cr_total=footer_cr,
        footer_dr_total=footer_dr,
        parsed_cr_total=parsed_cr.quantize(Decimal("0.01")),
        parsed_dr_total=parsed_dr.quantize(Decimal("0.01")),
        reconciliation_passed=recon_passed,
        reconciliation_diff=recon_diff,
        reconciliation_message="; ".join(recon_msgs) if recon_msgs else "Totals & balance checks passed",
        is_pdf=is_pdf,
        is_scanned_pdf=False,
        requires_preview_confirmation=is_pdf,
        sample_raw_rows=sample_raw_rows,
        suggested_mapping=suggest_column_mapping(headers),
        rows=parsed_rows,
    )
