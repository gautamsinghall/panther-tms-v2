"""
Vehicle Registration (RC) Verification Integration
Dedicated client for Vahan / Logitrack RC Information API.
Mirrors verify_rc_api.php.
"""
import re
import logging
from datetime import datetime, date
from typing import Optional, Dict, Any

import httpx
from app.core.config import settings

logger = logging.getLogger("panther.integrations.rc_verification")

MONTH_ABBR_MAP = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04",
    "may": "05", "jun": "06", "jul": "07", "aug": "08",
    "sep": "09", "oct": "10", "nov": "11", "dec": "12"
}


def normalize_rc_date(raw_date: Any) -> Optional[str]:
    """
    Normalizes RC date strings into standard ISO YYYY-MM-DD.
    Handles 'YYYY-MM-DD', 'DD-MM-YYYY', 'DD/MM/YYYY', 'DD-Mon-YYYY' (e.g. 15-Aug-2020).
    """
    if not raw_date:
        return None
    if isinstance(raw_date, (datetime, date)):
        return raw_date.strftime("%Y-%m-%d")

    s = str(raw_date).strip()
    if not s or s.lower() in ("null", "none", "n/a", "na", "-", "0000-00-00"):
        return None

    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return s

    clean = re.sub(r"[,/]", "-", s)
    parts = [p.strip() for p in re.split(r"[\s\-]+", clean) if p.strip()]

    if len(parts) >= 3:
        p0, p1, p2 = parts[0], parts[1], parts[2]
        m_lower = p1.lower()[:3]
        if m_lower in MONTH_ABBR_MAP:
            p1_num = MONTH_ABBR_MAP[m_lower]
        else:
            p1_num = p1.zfill(2)

        if len(p2) == 4 and p2.isdigit():
            return f"{p2}-{p1_num}-{p0.zfill(2)}"
        if len(p0) == 4 and p0.isdigit():
            return f"{p0}-{p1_num}-{p2.zfill(2)}"

    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%d-%b-%Y", "%d %b %Y", "%d-%B-%Y"):
        try:
            parsed = datetime.strptime(s, fmt)
            return parsed.strftime("%Y-%m-%d")
        except Exception:
            continue

    return None


def flatten_rc_payload(obj: Any) -> Dict[str, Any]:
    """
    Recursively flattens nested Logitrack RC response objects / JSON strings.
    """
    import json

    to_return: Dict[str, Any] = {}
    if not isinstance(obj, dict):
        return to_return

    # Visit scalars and nested dicts before list items so child array entries do not clobber top-level RC fields.
    deferred_lists = []
    for key, val in obj.items():
        if isinstance(val, str) and (val.strip().startswith("{") or val.strip().startswith("[")):
            try:
                val = json.loads(val)
            except Exception:
                pass

        if isinstance(val, dict):
            for k2, v2 in flatten_rc_payload(val).items():
                to_return.setdefault(k2, v2)
        elif isinstance(val, list):
            to_return[key] = val
            deferred_lists.append(val)
        else:
            to_return.setdefault(key, val)

    for lst in deferred_lists:
        for item in lst:
            if isinstance(item, dict):
                for k2, v2 in flatten_rc_payload(item).items():
                    to_return.setdefault(k2, v2)

    return to_return


def _pick_rc_field(norm_flat: Dict[str, Any], *aliases: str, default: Any = "") -> Any:
    """Lookup an RC field across snake_case and camelCase key variants."""
    for alias in aliases:
        k = re.sub(r"[^a-z0-9]", "", alias.lower())
        val = norm_flat.get(k)
        if val not in (None, ""):
            return val
    return default


class RcClient:
    """
    Dedicated client for Vehicle Registration (RC) verification.
    """

    async def verify_rc(
        self,
        vehicle_number: str,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Verify RC by vehicle registration number.
        Target: POST https://logitrack.webcorevision.com:5000/api/v1/vehicle-info
        Payload: {"vehiclenumber": clean_vehicle_no}
        Header: {"x-api-key": key, "Content-Type": "application/json"}
        """
        clean_no = re.sub(r"[\s\-]+", "", vehicle_number or "").upper().strip()
        if not clean_no:
            return {
                "success": False,
                "message": "Vehicle number is required.",
                "vehicle_number": vehicle_number,
            }

        url = (api_url or settings.RC_API_URL or "https://logitrack.webcorevision.com:5000/api/v1/vehicle-info").strip()
        key = (api_key or settings.RC_API_KEY or settings.FASTAG_API_KEY or "").strip()

        if not key:
            return {
                "success": False,
                "message": "RC API key not configured. Please set credentials in API Center or .env.",
                "vehicle_number": clean_no,
            }

        headers = {
            "Content-Type": "application/json",
            "x-api-key": key,
        }
        payload = {"vehiclenumber": clean_no}

        try:
            async with httpx.AsyncClient(timeout=25.0, verify=False) as client:
                resp = await client.post(url, json=payload, headers=headers)

            if resp.status_code not in (200, 201):
                return {
                    "success": False,
                    "message": f"RC API HTTP error {resp.status_code}: {resp.text[:200]}",
                    "vehicle_number": clean_no,
                }

            raw_res = resp.json()
            flat = flatten_rc_payload(raw_res)
            norm = {
                re.sub(r"[^a-z0-9]", "", str(k).lower()): v
                for k, v in flat.items()
                if not isinstance(v, (list, dict)) and str(v or "").strip().lower() not in ("", "null", "none")
            }

            raw_success = raw_res.get("success") if isinstance(raw_res, dict) else None
            flat_success = _pick_rc_field(norm, "success", default=None)
            status_str = str(_pick_rc_field(norm, "code", "responseStatus", "result", "status", default="")).upper()
            is_success = (
                raw_success is True
                or flat_success is True
                or str(raw_success or "").strip().lower() == "true"
                or status_str in ("200", "SUCCESS", "OK", "TRUE")
                or (isinstance(raw_res, dict) and (raw_res.get("responseStatus") == "SUCCESS" or raw_res.get("code") in (200, "200")))
            )
            if raw_success is False or str(raw_success or "").strip().lower() == "false":
                is_success = False

            if not is_success:
                err_msg = _pick_rc_field(norm, "message", "errorMsg", "error", default="RC verification refused by API provider.")
                return {
                    "success": False,
                    "message": str(err_msg),
                    "vehicle_number": clean_no,
                    "raw_data": raw_res,
                }

            raw_reg_no = _pick_rc_field(norm, "rcRegnNo", "registrationNumber", "regNo", "regnNumber", default="")
            normalized_reg_no = re.sub(r"[\s\-]+", "", str(raw_reg_no)).upper().strip() if raw_reg_no else clean_no
            if not normalized_reg_no:
                normalized_reg_no = clean_no

            maker_part = str(_pick_rc_field(norm, "rcMakerDesc", "makerDesc", "maker", "makerName", "manufacturer", default="")).strip()
            model_part = str(_pick_rc_field(norm, "rcMakerModel", "makerModel", "makerModelDesc", "model", "vehicleModel", default="")).strip()
            if maker_part and model_part and maker_part.lower() not in model_part.lower():
                maker_model = f"{maker_part} {model_part}".strip()
            else:
                maker_model = model_part or maker_part or str(_pick_rc_field(norm, "vehicleDescription", default="")).strip()

            vehicle_class = _pick_rc_field(norm, "rcVhClassDesc", "vhClassDesc", "vehicleClass", "rcVhClass", "rcVchCatg", default="")
            fuel_type = _pick_rc_field(norm, "rcFuelDesc", "fuelType", "fuelDescr", "fuel", default="")
            engine_no = _pick_rc_field(norm, "rcEngNo", "engineNumber", "engNo", "engineNo", default="")
            chassis_no = _pick_rc_field(norm, "rcChasiNo", "chassisNumber", "chasiNo", "chassisNo", default="")
            rc_status = _pick_rc_field(norm, "rcStatus", "statusAsOn", "status", default="ACTIVE")

            financier = _pick_rc_field(norm, "rcFinancer", "financer", "financier", "rcFinancerName", "financierName", default="")
            gvw_raw = _pick_rc_field(norm, "rcGvw", "gvw", "grossVehicleWeight", default=None)
            ulw_raw = _pick_rc_field(norm, "rcUnldWt", "unladenWeight", "rcUlw", "unldWt", default=None)
            color = _pick_rc_field(norm, "rcColor", "color", "vehicleColor", default="")
            norms = _pick_rc_field(norm, "rcNormsDesc", "normsDesc", "emissionNorms", "norms", default="")
            if not norms and "ELECTRIC" in str(fuel_type).upper():
                norms = "EV"
            cylinders_raw = _pick_rc_field(norm, "rcNoCyl", "noCylinders", "noOfCylinders", default=None)
            seating_raw = _pick_rc_field(norm, "rcSeatCap", "seatCapacity", "seatingCapacity", default=None)

            owner_name = _pick_rc_field(norm, "rcOwnerName", "ownerName", default="")

            reg_date = normalize_rc_date(_pick_rc_field(norm, "rcRegnDt", "regnDt", "regDate", "registrationDate", "rcRegnDate", default=None))
            fit_date = normalize_rc_date(_pick_rc_field(norm, "rcFitUpto", "fitUpto", "fitnessUpto", "rcFitValid", default=None))
            ins_date = normalize_rc_date(_pick_rc_field(norm, "rcInsuranceUpto", "insuranceUpto", "insuranceValidUpto", "insuranceValidity", "insuranceExpiryDate", default=None))
            tax_date = normalize_rc_date(_pick_rc_field(norm, "rcTaxUpto", "taxUpto", "taxValidUpto", "taxValidity", "taxUptoDate", default=None))
            pucc_date = normalize_rc_date(_pick_rc_field(norm, "rcPuccUpto", "puccUpto", "pucUpto", "pucValidUpto", "puccExpiryDate", default=None))
            permit_date = normalize_rc_date(_pick_rc_field(norm, "rcPermitValidUpto", "rcNpUpto", "permitValidUpto", "permitValidity", "permitUpto", default=None))

            def parse_float(v: Any) -> Optional[float]:
                if v is None or v == "":
                    return None
                try:
                    return float(re.sub(r"[^\d.]", "", str(v)))
                except Exception:
                    return None

            def parse_int(v: Any) -> Optional[int]:
                if v is None or v == "":
                    return None
                try:
                    return int(float(re.sub(r"[^\d.]", "", str(v))))
                except Exception:
                    return None

            return {
                "success": True,
                "message": "Vehicle RC verified successfully via Vahan registry.",
                "vehicle_number": normalized_reg_no,
                "owner_name": str(owner_name).strip(),
                "vehicle_description": str(maker_model).strip(),
                "vehicle_class": str(vehicle_class).strip(),
                "fuel_type": str(fuel_type).strip(),
                "engine_number": str(engine_no).strip(),
                "chassis_number": str(chassis_no).strip(),
                "rc_status": str(rc_status).strip().upper() if rc_status else "ACTIVE",
                "financier": str(financier).strip(),
                "gvw_kg": parse_float(gvw_raw),
                "unladen_weight_kg": parse_float(ulw_raw),
                "color": str(color).strip(),
                "emission_norms": str(norms).strip(),
                "cylinders": parse_int(cylinders_raw),
                "seating_capacity": parse_int(seating_raw),
                "registration_date": reg_date,
                "fitness_expiry": fit_date,
                "insurance_expiry": ins_date,
                "tax_validity": tax_date,
                "puc_expiry": pucc_date,
                "permit_validity": permit_date,
                "raw_data": raw_res,
            }
        except Exception as exc:
            logger.error(f"RC lookup exception for {clean_no}: {exc}")
            return {
                "success": False,
                "message": f"Connection error to RC verification service: {str(exc)}",
                "vehicle_number": clean_no,
            }

    search_rc = verify_rc


_rc_client_instance: Optional[RcClient] = None

def get_rc_client() -> RcClient:
    global _rc_client_instance
    if _rc_client_instance is None:
        _rc_client_instance = RcClient()
    return _rc_client_instance
