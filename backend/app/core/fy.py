from datetime import date
from typing import Optional, Tuple


def derive_financial_year(d: Optional[date] = None) -> str:
    """Return Indian Financial Year string 'YYYY-YYYY' (Apr 1 - Mar 31) for a given date."""
    dt = d or date.today()
    start_year = dt.year if dt.month >= 4 else dt.year - 1
    return f"{start_year}-{start_year + 1}"


def normalize_financial_year(fy: Optional[str]) -> Optional[str]:
    """Normalize 'FY 2026-27', '2026-27', or '2026-2027' -> '2026-2027'."""
    if not fy:
        return None
    clean = fy.strip().upper().replace("FY", "").strip()
    if not clean or clean == "ALL":
        return None
    parts = clean.split("-")
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        start = int(parts[0])
        if start < 100:
            start += 2000
        return f"{start}-{start + 1}"
    return clean


def fy_date_bounds(fy: Optional[str]) -> Tuple[Optional[date], Optional[date]]:
    """Return inclusive (Apr 1, Mar 31) date bounds for a financial year string."""
    norm = normalize_financial_year(fy)
    if not norm:
        return None, None
    parts = norm.split("-")
    if len(parts) == 2 and parts[0].isdigit():
        start = int(parts[0])
        return date(start, 4, 1), date(start + 1, 3, 31)
    return None, None
