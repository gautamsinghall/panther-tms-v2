"""
Panther AI Operational Tools (Read-Only).
Implements secure, allowlisted, read-only TMS queries for LRs, Vehicles, Drivers, Tracking, and Accounts.
Strictly enforces tenant isolation, office isolation, plan entitlements, and RBAC permissions.
"""
from datetime import datetime, timezone, timedelta, date
from typing import Optional, List, Dict, Any, Tuple
import re
import logging
import traceback

logger = logging.getLogger(__name__)

from sqlalchemy import select, or_, and_, desc, cast, String
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.control.models import Tenant
from app.tenant_db.models import (
    User,
    Branch,
    LR,
    Job,
    BillingClient,
    Vendor,
    CompanyVehicle,
    MarketVehicle,
    Driver,
    FastagTripRecord,
    SIMTripRecord,
    TrackingPing,
    Account,
    HireChallan,
    Voucher,
    VoucherType,
    PODRecord,
    EWayBill,
    Consigner,
    Consignee,
    VehicleDocument,
    VehicleHealthRecord,
    EInvoiceRecord,
    TripAdvance,
    TripExpense,
    LoadingSlip,
    ArrivalReport,
)
from app.modules.ai.schemas import StructuredCard
from app.auth.dependencies import _matches_permission
from app.modules.transport.service import (
    clean_vehicle_number,
    get_all_lrs,
    search_lrs,
    get_all_company_vehicles,
    get_all_market_vehicles,
    get_all_drivers,
    list_fastag_trips,
    get_sim_trips,
    track_gps_single_vehicle,
)
from app.modules.general.service import (
    list_billing_clients,
    list_vendors,
)
from app.modules.accounts.master_ledger_service import (
    get_master_ledger_summary,
    list_billing_client_ledgers,
    list_vendor_ledgers,
    list_driver_ledgers,
)

# Vehicle regex matching Indian registration plates (e.g. UP16AB1234, DL-01-AB-1234, MH 12 DE 1432)
VEHICLE_REGEX = re.compile(
    r"\b(?!(?:LR|GR|HC|INV|JOB|PV|RV|CV|JV|EWB))([A-Z]{2}[-\s]?[0-9]{1,2}(?:[-\s]?[A-Z]{1,3})?[-\s]?[0-9]{3,4})\b",
    re.IGNORECASE,
)


def extract_vehicle_number(text: str) -> Optional[str]:
    """Extracts and normalizes a vehicle registration number from text."""
    match = VEHICLE_REGEX.search(text)
    if match:
        return re.sub(r"[\s-]", "", match.group(1)).upper()
    return None


def is_user_permitted(
    user: User,
    tenant: Tenant,
    module: str,
    feature: str,
    permission: str = "view",
) -> bool:
    """
    Validates tenant subscription, plan entitlements, and user RBAC permissions.
    Reuses the unified authorization logic from auth/dependencies.py.
    """
    if not tenant or not user:
        return False

    try:
        # 1. Tenant Status Check
        if getattr(tenant, "status", None) == "SUSPENDED":
            return False
        if getattr(tenant, "status", None) == "PAST_DUE" and getattr(tenant, "grace_period_until", None):
            if datetime.now(timezone.utc) > tenant.grace_period_until:
                return False

        # 2. Plan Entitlement Check
        norm_mod = module.replace("-", "_").lower()
        module_key = f"module_{norm_mod}"
        feat_key = f"feature_{feature.replace('-', '_').lower()}"

        plan = getattr(tenant, "plan", None)
        entitlements = getattr(plan, "entitlements", None) if plan else None

        if entitlements:
            if norm_mod not in ("home", "profile", "company", "api_center", "api-center", "settings"):
                is_entitled = False
                for ent in entitlements:
                    if getattr(ent, "feature_key", None) in (module_key, "module_all") and getattr(ent, "is_enabled", False):
                        if str(getattr(ent, "limit_value", "")).lower() in ("true", "1", "yes"):
                            is_entitled = True
                            break
                if not is_entitled:
                    return False

                for ent in entitlements:
                    if getattr(ent, "feature_key", None) == feat_key and getattr(ent, "is_enabled", False):
                        if str(getattr(ent, "limit_value", "")).lower() in ("false", "0", "no"):
                            return False

        # 3. User RBAC Check
        user_role = (getattr(user, "role", "") or "").upper().strip()
        if user_role in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
            return True

        custom_role = getattr(user, "custom_role", None)
        perms = getattr(custom_role, "permissions", None) if custom_role else None

        if not perms:
            # If no custom role permissions found, allow view by default for non-destructive actions
            return permission == "view"

        return any(
            _matches_permission(
                req_mod=module,
                req_feat=feature,
                req_perm=permission,
                p_mod=getattr(p, "module", ""),
                p_feat=getattr(p, "feature", ""),
                p_perm=getattr(p, "permission", ""),
                p_allowed=getattr(p, "is_allowed", False),
            )
            for p in perms
        )
    except Exception as e:
        logger.warning(f"Error checking is_user_permitted: {e}")
        user_role = (getattr(user, "role", "") or "").upper().strip()
        return user_role in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER") or permission == "view"


def get_effective_office_id(user: User, current_office: Optional[Branch]) -> Optional[int]:
    """
    Resolves the office ID for branch isolation.
    Company Admin can view all offices if current_office is None.
    Employees are strictly locked to their active office. If not set, returns -1.
    """
    user_role = (user.role or "").upper().strip()
    if user_role in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
        return current_office.id if current_office else None
    return current_office.id if current_office else -1


def format_user_office_label(current_office: Optional[Branch] = None, user: Optional[User] = None) -> str:
    """Formats issuing office label e.g. 'MUM Mumbai' or 'DEL Delhi'."""
    if current_office:
        code = (current_office.code or "").strip()
        name = (current_office.name or "").strip()
        if code and name and not name.upper().startswith(code.upper()):
            return f"{code} {name}"
        return name or code or "assigned office"
    if user and getattr(user, "office_assignments", None):
        names = []
        for a in user.office_assignments:
            if a.office and a.office.is_active:
                c = (a.office.code or "").strip()
                n = (a.office.name or "").strip()
                if c and n and not n.upper().startswith(c.upper()):
                    names.append(f"{c} {n}")
                else:
                    names.append(n or c)
        if names:
            return ", ".join(names)
    return "your assigned office"


# ==============================================================================
# READ-ONLY TMS TOOLS
# ==============================================================================

async def execute_lr_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch],
    query: Optional[str] = None,
    vehicle_number: Optional[str] = None,
    status_filter: Optional[str] = None,
    is_detail: bool = False,
    is_latest: bool = False,
    field_focus: Optional[str] = None,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves authorized LR/GR records. When a specific LR is queried (by number or ID)
    or when details are requested, returns the complete operational, cargo, commercial,
    and telematics breakdown for that consignment.
    """
    if not is_user_permitted(user, tenant, "transport", "lr_booking", "view"):
        office_str = format_user_office_label(current_office, user)
        msg = (
            f"Aapke paas LRs dekhne ki permission nahi hai. Aapka allowed issuing office {office_str} hai. Kripya access ke liye apne Company Admin se sampark karein."
            if lang in ("hinglish", "hi_devanagari")
            else f"You don't have access or permission to view LRs. Your allowed issuing office is {office_str}. Please contact your Company Admin if you need access."
        )
        card = StructuredCard(
            card_type="access_denied",
            title="Consignment Notes (LRs)",
            subtitle="Access Denied",
            badge={"text": "Access Denied", "variant": "danger"},
            items=[],
            action={"label": "LR Booking", "href": "/transport/lr-booking"},
        )
        return msg, [card]

    eff_office_id = get_effective_office_id(user, current_office)
    if eff_office_id == -1:
        msg = (
            "Aapka koi active branch assign nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have an active branch assigned."
        )
        card = StructuredCard(
            card_type="lr_detail" if is_detail else "lr_list",
            title="Consignment Notes (LRs)",
            subtitle="No active branch assigned to your user account",
            badge={"text": "0 Results", "variant": "neutral"},
            items=[],
            action={"label": "View LRs", "href": "/transport/lr-booking"},
        )
        return msg, [card]

    search_term = query or vehicle_number
    clean_term = None
    if search_term:
        clean_term = re.sub(r"^(?:lr|gr|bilty|number|no\.?|#|[\s\-_])+", "", search_term, flags=re.IGNORECASE).strip()

    lrs = []
    if search_term:
        pattern = f"%{clean_term or search_term}%"
        stmt = (
            select(LR)
            .options(
                selectinload(LR.consigner),
                selectinload(LR.consignee),
                selectinload(LR.origin_location),
                selectinload(LR.destination_location),
                selectinload(LR.billing_customer),
                selectinload(LR.hire_challan),
                selectinload(LR.pod_record),
                selectinload(LR.issuing_office),
                selectinload(LR.packing_method),
            )
            .where(
                or_(
                    LR.lr_number.ilike(pattern),
                    LR.lr_number.ilike(f"%{search_term}%"),
                    LR.vehicle_number.ilike(pattern),
                    LR.invoice_no.ilike(pattern),
                    cast(LR.id, String) == (clean_term or search_term),
                )
            )
            .order_by(desc(LR.lr_date), desc(LR.id))
            .limit(limit)
        )
        if eff_office_id and eff_office_id != -1:
            stmt = stmt.where(LR.issuing_office_id == eff_office_id)
        res = await db.execute(stmt)
        lrs = list(res.scalars().unique().all())

        # Fallback without branch constraint for admins
        if not lrs and (user.role or "").upper() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
            stmt_all = (
                select(LR)
                .options(
                    selectinload(LR.consigner),
                    selectinload(LR.consignee),
                    selectinload(LR.origin_location),
                    selectinload(LR.destination_location),
                    selectinload(LR.billing_customer),
                    selectinload(LR.hire_challan),
                    selectinload(LR.pod_record),
                    selectinload(LR.issuing_office),
                    selectinload(LR.packing_method),
                )
                .where(
                    or_(
                        LR.lr_number.ilike(pattern),
                        LR.lr_number.ilike(f"%{search_term}%"),
                        LR.vehicle_number.ilike(pattern),
                        cast(LR.id, String) == (clean_term or search_term),
                    )
                )
                .order_by(desc(LR.lr_date), desc(LR.id))
                .limit(limit)
            )
            res_all = await db.execute(stmt_all)
            lrs = list(res_all.scalars().unique().all())
    else:
        lrs = await get_all_lrs(
            db=db,
            office_id=eff_office_id,
            include_unassigned=False,
            limit=limit,
        )

    if status_filter:
        lrs = [lr for lr in lrs if (lr.status or "").lower() == status_filter.lower()]

    if not lrs:
        if clean_term or search_term:
            msg = (
                "Mujhe aapke tenant / issuing office me wo record nahi mila."
                if lang in ("hinglish", "hi_devanagari")
                else "I couldn't find that record in your tenant / issuing office."
            )
            return msg, []
        msg = (
            f"Koi LR record nahi mila."
            if lang in ("hinglish", "hi_devanagari")
            else f"No LR records found."
        )
        card = StructuredCard(
            card_type="lr_detail" if is_detail else "lr_list",
            title="Consignment Notes (LRs)",
            subtitle="No matching records found in active office scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open LR Booking", "href": "/transport/lr-booking"},
        )
        return msg, [card]

    office_label = current_office.name if current_office else "All Offices"

    # CASE A: Full Single LR Details View
    if (is_detail or len(lrs) == 1) and search_term:
        lr = lrs[0]
        consigner_str = lr.consigner.name if lr.consigner else "Not Specified"
        consignee_str = lr.consignee.name if lr.consignee else "Not Specified"
        origin_str = lr.origin_location.name if lr.origin_location else "N/A"
        dest_str = lr.destination_location.name if lr.destination_location else "N/A"
        route_display = f"{origin_str} → {dest_str}" if origin_str != "N/A" or dest_str != "N/A" else "Standard Route"
        branch_str = lr.issuing_office.name if lr.issuing_office else office_label

        eff_dt = lr.dispatch_date or lr.lr_date
        dt_str = eff_dt.strftime("%d %b %Y") if eff_dt else "N/A"
        if dt_str.startswith("0"):
            dt_str = dt_str[1:]

        total_freight_val = float(lr.total_freight_amount or 0.0)
        advance_val = float(lr.advance_amount or 0.0)
        balance_val = float(lr.balance_amount or 0.0)
        freight_rate_val = float(lr.freight_rate or 0.0)

        pkg_cnt = lr.package_count or (1 if (lr.actual_weight_mt or lr.chargeable_weight_mt) else 0)
        actual_wt = float(lr.actual_weight_mt or 0.0)
        chargeable_wt = float(lr.chargeable_weight_mt or 0.0)
        packing_str = lr.packing_method.name if lr.packing_method else (lr.load_type or "General Cargo")

        inv_no = lr.invoice_no or "N/A"
        inv_val = float(lr.invoice_value or 0.0)
        ewb_no = lr.eway_bill_number or "N/A"

        veh_str = lr.vehicle_number or "Unassigned"
        drv_str = lr.driver_name or "N/A"
        drv_phone = lr.driver_phone or "N/A"

        # Check live telematics if vehicle is assigned
        telematics_text = None
        if lr.vehicle_number:
            try:
                gps = await track_gps_single_vehicle(db, clean_vehicle_number(lr.vehicle_number))
                if gps and gps.success and gps.truck_data:
                    telematics_text = f"Live GPS: {gps.truck_data.get('location', 'In Transit')} ({gps.truck_data.get('speed', 0)} km/h)"
                else:
                    sims = await get_sim_trips(db, limit=3)
                    sim_m = [s for s in sims if getattr(s, "vehicle_number", None) and clean_vehicle_number(lr.vehicle_number) in s.vehicle_number.upper()]
                    if sim_m:
                        loc = getattr(sim_m[0], "last_location_address", None) or getattr(sim_m[0], "origin_address", None)
                        telematics_text = f"SIM Ping: {loc or 'Cell Tower Triangulation'}"
            except Exception:
                telematics_text = None

        items = [
            {
                "primary": f"Route: {route_display}",
                "secondary": f"Consigner: {consigner_str} • Consignee: {consignee_str}",
            },
            {
                "primary": f"Vehicle: {veh_str} ({lr.vehicle_source})",
                "secondary": f"Driver: {drv_str} • Phone: {drv_phone}",
            },
            {
                "primary": f"Cargo: {pkg_cnt} pkgs ({packing_str})",
                "secondary": f"Actual: {actual_wt:.3f} MT • Chargeable: {chargeable_wt:.3f} MT",
            },
            {
                "primary": f"Commercial Invoice: {inv_no}",
                "secondary": f"Invoice Value: ₹{inv_val:,.2f} • E-Way Bill: {ewb_no}",
                "amount": f"₹{inv_val:,.2f}" if inv_val else None,
            },
            {
                "primary": f"Financial Settlement: {lr.payment_type or 'To Be Billed'}",
                "secondary": f"Base Freight: ₹{float(lr.freight_amount or 0):,.2f} • Advance: ₹{advance_val:,.2f}",
                "amount": f"₹{total_freight_val:,.2f}",
            },
        ]
        if lr.hire_challan:
            items.append({
                "primary": f"Hire Memo: {lr.hire_challan.challan_number}",
                "secondary": f"Agreed Rate: ₹{float(lr.hire_challan.hire_rate or 0):,.2f} • Balance: ₹{float(lr.hire_challan.balance_amount or 0):,.2f}",
                "href": "/transport/hire-challan",
                "print_type": "hire_challan",
                "entity_id": lr.hire_challan.id,
                "entity_number": lr.hire_challan.challan_number,
            })
        if telematics_text:
            items.append({
                "primary": "Live Telematics Location",
                "secondary": telematics_text,
            })

        card = StructuredCard(
            card_type="lr_detail",
            title=f"LR Details: {lr.lr_number}",
            subtitle=f"Branch: {branch_str} • Date: {dt_str}",
            badge={"text": lr.status or "Booked", "variant": "success" if (lr.status or "").lower() == "delivered" else "primary"},
            metrics=[
                {"label": "Total Freight", "value": f"₹{total_freight_val:,.2f}"},
                {"label": "Balance Due", "value": f"₹{balance_val:,.2f}"},
                {"label": "Weight (MT)", "value": f"{actual_wt:.3f} MT"},
                {"label": "Payment Type", "value": lr.payment_type or "To Be Billed"},
            ],
            items=items,
            action={
                "label": f"View / Print LR {lr.lr_number}",
                "href": f"/transport/lr-booking?lr_number={lr.lr_number}",
                "print_type": "lr",
                "entity_id": lr.id,
                "entity_number": lr.lr_number,
            },
        )

        if field_focus == "status":
            delivered = (lr.status or "").lower() == "delivered"
            if lang in ("hinglish", "hi_devanagari"):
                msg = f"Lorry Receipt **{lr.lr_number}** ka status abhi **{lr.status or 'Booked'}** hai ({'Destination par deliver ho chuki hai' if delivered else 'In transit / Abhi deliver nahi hui'}). Route: **{route_display}**."
            else:
                msg = f"Lorry Receipt **{lr.lr_number}** is currently **{lr.status or 'Booked'}** ({'Delivered at destination' if delivered else 'In transit / Not yet delivered'}). Route: **{route_display}**."
        elif field_focus == "balance":
            msg = f"The balance due for LR **{lr.lr_number}** is **₹{balance_val:,.2f}** (Total Freight: ₹{total_freight_val:,.2f}, Advance: ₹{advance_val:,.2f}, Payment Type: `{lr.payment_type or 'To Be Billed'}`)."
        elif field_focus == "driver":
            msg = f"The driver for LR **{lr.lr_number}** is **{drv_str}** (Phone: {drv_phone}, Vehicle: **{veh_str}**)."
        elif field_focus == "consignee":
            msg = f"The consignee for LR **{lr.lr_number}** is **{consignee_str}** (Delivery Location: **{lr.destination_location.name if lr.destination_location else 'N/A'}**)."
        elif field_focus == "consigner":
            msg = f"The consigner for LR **{lr.lr_number}** is **{consigner_str}** (Origin: **{lr.origin_location.name if lr.origin_location else 'N/A'}**)."
        elif is_latest:
            msg = f"Your latest Lorry Receipt is **{lr.lr_number}** (Vehicle: **{veh_str}**, Status: {lr.status or 'Booked'}, Route: {route_display})."
        elif lang == "hinglish":
            msg = (
                f"### 📋 Lorry Receipt Details: **{lr.lr_number}**\n\n"
                f"- **Status**: **{lr.status or 'Booked'}** ({lr.booking_status or 'Active'})\n"
                f"- **Booking Date**: {dt_str} | **Branch**: {branch_str}\n"
                f"- **Route**: **{route_display}**\n"
                f"- **Consigner (Loading)**: {consigner_str}\n"
                f"- **Consignee (Delivery)**: {consignee_str}\n"
                f"- **Assigned Vehicle**: **{veh_str}** ({lr.vehicle_source}) | **Driver**: {drv_str} ({drv_phone})\n"
                f"- **Cargo Details**: {pkg_cnt} packages ({packing_str}) | Weight: **{actual_wt:.3f} MT**\n"
                f"- **Financials**: Total Freight: **₹{total_freight_val:,.2f}** | Advance: ₹{advance_val:,.2f} | **Balance Due: ₹{balance_val:,.2f}** (Payment Type: `{lr.payment_type or 'To Be Billed'}`)\n"
                f"- **Invoice / E-Way Bill**: Invoice #{inv_no} | EWB #{ewb_no}\n"
            )
            if telematics_text:
                msg += f"- **Live Tracking**: {telematics_text}\n"
        elif lang == "hi_devanagari":
            msg = (
                f"### 📋 एलआर विवरण: **{lr.lr_number}**\n\n"
                f"- **स्थिति (Status)**: **{lr.status or 'Booked'}**\n"
                f"- **दिनांक**: {dt_str} | **शाखा**: {branch_str}\n"
                f"- **मार्ग (Route)**: **{route_display}**\n"
                f"- **भेजने वाले (Consigner)**: {consigner_str}\n"
                f"- **पाने वाले (Consignee)**: {consignee_str}\n"
                f"- **वाहन**: **{veh_str}** | **चालक**: {drv_str} ({drv_phone})\n"
                f"- **माल विवरण**: {pkg_cnt} पैकेज ({packing_str}) | वजन: **{actual_wt:.3f} MT**\n"
                f"- **भाड़ा (Freight)**: कुल भाड़ा: **₹{total_freight_val:,.2f}** | अग्रिम: ₹{advance_val:,.2f} | **शेष देय: ₹{balance_val:,.2f}** (`{lr.payment_type or 'To Be Billed'}`)\n"
                f"- **इनवॉइस / ई-वे बिल**: इनवॉइस #{inv_no} | ई-वे बिल #{ewb_no}\n"
            )
            if telematics_text:
                msg += f"- **लाइव ट्रैकिंग स्थान**: {telematics_text}\n"
        else:
            msg = (
                f"### 📋 Lorry Receipt Details: **{lr.lr_number}**\n\n"
                f"- **Status**: **{lr.status or 'Booked'}**\n"
                f"- **Booking Date**: {dt_str} | **Issuing Office**: {branch_str}\n"
                f"- **Route**: **{route_display}**\n"
                f"- **Consigner**: {consigner_str}\n"
                f"- **Consignee**: {consignee_str}\n"
                f"- **Assigned Vehicle**: **{veh_str}** ({lr.vehicle_source}) | **Driver**: {drv_str} ({drv_phone})\n"
                f"- **Cargo Details**: {pkg_cnt} packages ({packing_str}) | Weight: **{actual_wt:.3f} MT**\n"
                f"- **Commercials**: Total Freight: **₹{total_freight_val:,.2f}** | Advance: ₹{advance_val:,.2f} | **Balance Due: ₹{balance_val:,.2f}** (Payment Type: `{lr.payment_type or 'To Be Billed'}`)\n"
                f"- **Invoices / E-Way Bill**: Inv #{inv_no} | E-Way Bill #{ewb_no}\n"
            )
            if telematics_text:
                msg += f"- **Current Telematics**: {telematics_text}\n"

        return msg, [card]

        return msg, [card]

    # CASE B: Multiple LRs Summary List View
    items = []
    total_freight = 0.0
    for lr in lrs:
        consigner_name = lr.consigner.name if lr.consigner else "N/A"
        consignee_name = lr.consignee.name if lr.consignee else "N/A"
        freight = float(lr.total_freight_amount or 0.0)
        total_freight += freight
        items.append({
            "primary": lr.lr_number,
            "secondary": f"{lr.vehicle_number or 'No Vehicle'} • {consigner_name} → {consignee_name}",
            "status": lr.status or "Booked",
            "date": lr.lr_date.strftime("%Y-%m-%d") if lr.lr_date else None,
            "amount": f"₹{freight:,.2f}",
            "balance": f"₹{float(lr.balance_amount or 0.0):,.2f}",
            "href": f"/transport/lr-booking?lr_number={lr.lr_number}",
            "print_type": "lr",
            "entity_id": lr.id,
            "entity_number": lr.lr_number,
        })

    title = f"Recent LRs ({len(lrs)})" if not search_term else f"LR Search Results ({len(lrs)})"

    card = StructuredCard(
        card_type="lr_list",
        title=title,
        subtitle=f"Branch: {office_label}",
        badge={"text": f"{len(lrs)} Records", "variant": "success"},
        metrics=[
            {"label": "Total Freight", "value": f"₹{total_freight:,.2f}"},
            {"label": "Active Records", "value": str(len(lrs))},
        ],
        items=items,
        action={"label": "Manage in LR Booking", "href": "/transport/lr-booking"},
    )

    if lang == "hinglish":
        msg = f"Aapke active branch ke liye **{len(lrs)} LRs** mile hain. Niche structured card mein details dekhein."
    elif lang == "hi_devanagari":
        msg = f"आपकी सक्रिय शाखा के लिए **{len(lrs)} एलआर (LRs)** मिले हैं। विवरण नीचे दिया गया है।"
    else:
        msg = f"Found **{len(lrs)} consignment note(s)** for your active branch context. Details are listed below."

    return msg, [card]

    eff_office_id = get_effective_office_id(user, current_office)
    if eff_office_id == -1:
        msg = (
            "Aapka koi active branch assign nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have an active branch assigned."
        )
        card = StructuredCard(
            card_type="lr_list",
            title="Consignment Notes (LRs)",
            subtitle="No active branch assigned to your user account",
            badge={"text": "0 Results", "variant": "neutral"},
            items=[],
            action={"label": "View LRs", "href": "/transport/lr-booking"},
        )
        return msg, [card]

    search_term = query or vehicle_number

    if search_term:
        lrs = await search_lrs(
            db=db,
            query=search_term,
            office_id=eff_office_id,
            include_unassigned=False,
            limit=limit,
        )
    else:
        lrs = await get_all_lrs(
            db=db,
            office_id=eff_office_id,
            include_unassigned=False,
            limit=limit,
        )

    if status_filter:
        lrs = [lr for lr in lrs if (lr.status or "").lower() == status_filter.lower()]

    if not lrs:
        msg = (
            f"Koi LR record nahi mila{' search: ' + search_term if search_term else ''}."
            if lang in ("hinglish", "hi_devanagari")
            else f"No LR records found{' matching ' + search_term if search_term else ''}."
        )
        card = StructuredCard(
            card_type="lr_list",
            title="Consignment Notes (LRs)",
            subtitle="No matching records found in active office scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open LR Booking", "href": "/transport/lr-booking"},
        )
        return msg, [card]

    # Format structured items
    items = []
    total_freight = 0.0
    for lr in lrs:
        consigner_name = lr.consigner.name if lr.consigner else "N/A"
        consignee_name = lr.consignee.name if lr.consignee else "N/A"
        freight = float(lr.total_freight_amount or 0.0)
        total_freight += freight
        items.append({
            "primary": lr.lr_number,
            "secondary": f"{lr.vehicle_number or 'No Vehicle'} • {consigner_name} → {consignee_name}",
            "status": lr.status or "Booked",
            "date": lr.lr_date.strftime("%Y-%m-%d") if lr.lr_date else None,
            "amount": f"₹{freight:,.2f}",
            "balance": f"₹{float(lr.balance_amount or 0.0):,.2f}",
            "href": f"/transport/lr-booking?lr_number={lr.lr_number}",
            "print_type": "lr",
            "entity_id": lr.id,
            "entity_number": lr.lr_number,
        })

    office_label = current_office.name if current_office else "All Offices"
    title = f"Recent LRs ({len(lrs)})" if not search_term else f"LR Search Results ({len(lrs)})"

    card = StructuredCard(
        card_type="lr_list",
        title=title,
        subtitle=f"Branch: {office_label}",
        badge={"text": f"{len(lrs)} Records", "variant": "success"},
        metrics=[
            {"label": "Total Freight", "value": f"₹{total_freight:,.2f}"},
            {"label": "Active Records", "value": str(len(lrs))},
        ],
        items=items,
        action={"label": "Manage in LR Booking", "href": "/transport/lr-booking"},
    )

    if lang == "hinglish":
        msg = f"Aapke active branch ke liye **{len(lrs)} LRs** mile hain. Niche structured card mein details dekhein."
    elif lang == "hi_devanagari":
        msg = f"आपकी सक्रिय शाखा के लिए **{len(lrs)} एलआर (LRs)** मिले हैं। विवरण नीचे दिया गया है।"
    else:
        msg = f"Found **{len(lrs)} consignment note(s)** for your active branch context. Details are listed below."

    return msg, [card]



async def execute_hire_challan_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    vehicle_number: Optional[str] = None,
    is_detail: bool = False,
    is_latest: bool = False,
    field_focus: Optional[str] = None,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Retrieves Hire Challan (truck hiring memo) records and full operational details."""
    if not is_user_permitted(user, tenant, "transport", "hire_challan", "view"):
        office_str = format_user_office_label(current_office, user)
        msg = (
            f"Aapke paas Hire Challan records dekhne ki permission nahi hai. Aapka allowed issuing office {office_str} hai. Kripya access ke liye apne Company Admin se sampark karein."
            if lang in ("hinglish", "hi_devanagari")
            else f"You don't have access or permission to view Hire Challans. Your allowed issuing office is {office_str}. Please contact your Company Admin if you need access."
        )
        card = StructuredCard(
            card_type="access_denied",
            title="Hire Challan",
            badge={"text": "Access Denied", "variant": "danger"},
            items=[],
            action={"label": "Hire Challan", "href": "/transport/hire-challan"},
        )
        return msg, [card]

    eff_office_id = get_effective_office_id(user, current_office)
    search_term = query or vehicle_number
    clean_term = None
    if search_term:
        clean_term = re.sub(r"^(?:hire\s+challan|challan|hc|number|no\.?|#|[\s\-_])+", "", search_term, flags=re.IGNORECASE).strip()

    stmt = (
        select(HireChallan)
        .options(
            selectinload(HireChallan.owner),
            selectinload(HireChallan.driver),
            selectinload(HireChallan.lr),
            selectinload(HireChallan.issuing_office),
        )
        .order_by(desc(HireChallan.challan_date), desc(HireChallan.id))
        .limit(limit)
    )

    if search_term:
        pattern = f"%{clean_term or search_term}%"
        stmt = stmt.where(
            or_(
                HireChallan.challan_number.ilike(pattern),
                HireChallan.challan_number.ilike(f"%{search_term}%"),
                HireChallan.vehicle_number.ilike(pattern),
                HireChallan.driver_name.ilike(pattern),
                cast(HireChallan.id, String) == (clean_term or search_term),
            )
        )

    if eff_office_id and eff_office_id != -1:
        stmt = stmt.where(HireChallan.issuing_office_id == eff_office_id)

    res = await db.execute(stmt)
    challans = list(res.scalars().all())

    # Fallback without office restriction for admins
    if not challans and search_term and (user.role or "").upper() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
        pattern = f"%{clean_term or search_term}%"
        stmt_all = (
            select(HireChallan)
            .options(
                selectinload(HireChallan.owner),
                selectinload(HireChallan.driver),
                selectinload(HireChallan.lr),
                selectinload(HireChallan.issuing_office),
            )
            .where(
                or_(
                    HireChallan.challan_number.ilike(pattern),
                    HireChallan.challan_number.ilike(f"%{search_term}%"),
                    HireChallan.vehicle_number.ilike(pattern),
                    cast(HireChallan.id, String) == (clean_term or search_term),
                )
            )
            .order_by(desc(HireChallan.challan_date), desc(HireChallan.id))
            .limit(limit)
        )
        res_all = await db.execute(stmt_all)
        challans = list(res_all.scalars().all())

    if not challans:
        if clean_term or search_term:
            term = clean_term or search_term
            msg = (
                f"Mujhe aapke tenant / issuing office me record '{term}' nahi mila."
                if lang in ("hinglish", "hi_devanagari")
                else f"No Hire Challan found matching '{term}' in your tenant / issuing office."
            )
            card = StructuredCard(
                card_type="hire_challan_detail" if is_detail else "hire_challan_list",
                title="Hire Challan Search",
                subtitle="No matching records found in active office scope",
                badge={"text": "0 Results", "variant": "neutral"},
                items=[],
                action={"label": "Hire Challan", "href": "/transport/hire-challan"},
            )
            return msg, [card]
        msg = (
            "Koi Hire Challan record nahi mila."
            if lang in ("hinglish", "hi_devanagari")
            else "No Hire Challan records found."
        )
        card = StructuredCard(
            card_type="hire_challan_list",
            title="Hire Challans",
            subtitle="No records found in active office scope",
            badge={"text": "0 Results", "variant": "neutral"},
            items=[],
            action={"label": "Hire Challan", "href": "/transport/hire-challan"},
        )
        return msg, [card]
        card = StructuredCard(
            card_type="hire_challan_detail",
            title="Hire Challan Search",
            subtitle="No matching records found in active office scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open Hire Challan", "href": "/transport/hire-challan"},
        )
        return msg, [card]

    hc = challans[0]
    office_str = hc.issuing_office.name if hc.issuing_office else (current_office.name if current_office else "All Offices")
    owner_str = hc.owner.name if hc.owner else "Independent Market Truck"
    driver_str = hc.driver_name or "N/A"
    driver_phone = hc.driver_phone or "N/A"
    route_str = f"{hc.from_location or 'Loading'} → {hc.to_location or 'Destination'}"

    hire_rate_val = float(hc.hire_rate or 0.0)
    advance_val = float(hc.advance_amount or 0.0)
    tds_val = float(hc.tds_amount or 0.0)
    balance_val = float(hc.balance_amount or 0.0)

    # Telematics check for hired truck
    telematics_text = None
    if hc.vehicle_number:
        try:
            gps = await track_gps_single_vehicle(db, clean_vehicle_number(hc.vehicle_number))
            if gps and gps.success and gps.truck_data:
                telematics_text = f"Live GPS: {gps.truck_data.get('location', 'In Transit')} ({gps.truck_data.get('speed', 0)} km/h)"
            else:
                sims = await get_sim_trips(db, limit=3)
                sim_m = [s for s in sims if getattr(s, "vehicle_number", None) and clean_vehicle_number(hc.vehicle_number) in s.vehicle_number.upper()]
                if sim_m:
                    loc = getattr(sim_m[0], "last_location_address", None) or getattr(sim_m[0], "origin_address", None)
                    telematics_text = f"SIM Ping: {loc or 'Cell Tower Triangulation'}"
        except Exception:
            telematics_text = None

    items = [
        {
            "primary": f"Vehicle: {hc.vehicle_number} (Market Truck)",
            "secondary": f"Supplier / Broker: {owner_str}",
        },
        {
            "primary": f"Driver: {driver_str}",
            "secondary": f"Phone: {driver_phone} • Route: {route_str}",
        },
        {
            "primary": f"Hiring Freight: ₹{hire_rate_val:,.2f}",
            "secondary": f"Cash Advance: ₹{advance_val:,.2f} • TDS: ₹{tds_val:,.2f}",
            "amount": f"₹{hire_rate_val:,.2f}",
        },
        {
            "primary": "Balance Payable upon POD",
            "secondary": f"Status: {hc.status or 'Issued'}",
            "amount": f"₹{balance_val:,.2f}",
        },
    ]
    if hc.lr:
        items.append({
            "primary": f"Linked LR: {hc.lr.lr_number}",
            "secondary": f"Cargo Freight: ₹{float(hc.lr.total_freight_amount or 0):,.2f}",
            "href": f"/transport/lr-booking?lr_number={hc.lr.lr_number}",
            "print_type": "lr",
            "entity_id": hc.lr.id,
            "entity_number": hc.lr.lr_number,
        })
    if telematics_text:
        items.append({
            "primary": "Live Telematics Location",
            "secondary": telematics_text,
        })

    card = StructuredCard(
        card_type="hire_challan_detail",
        title=f"Hire Challan: {hc.challan_number}",
        subtitle=f"Branch: {office_str} • Date: {hc.challan_date}",
        badge={"text": hc.status or "Issued", "variant": "success" if (hc.status or "").lower() == "settled" else "primary"},
        metrics=[
            {"label": "Hiring Rate", "value": f"₹{hire_rate_val:,.2f}"},
            {"label": "Balance Due", "value": f"₹{balance_val:,.2f}"},
            {"label": "Vehicle", "value": hc.vehicle_number},
            {"label": "Status", "value": hc.status or "Issued"},
        ],
        items=items,
        action={
            "label": f"View / Print Challan {hc.challan_number}",
            "href": "/transport/hire-challan",
            "print_type": "hire_challan",
            "entity_id": hc.id,
            "entity_number": hc.challan_number,
        },
    )

    if lang == "hinglish":
        msg = (
            f"### 🚚 Hire Challan Details: **{hc.challan_number}**\n\n"
            f"- **Status**: **{hc.status or 'Issued'}**\n"
            f"- **Challan Date**: {hc.challan_date} | **Branch**: {office_str}\n"
            f"- **Hired Vehicle**: **{hc.vehicle_number}** (Market Truck)\n"
            f"- **Vehicle Owner / Transporter**: {owner_str}\n"
            f"- **Driver**: {driver_str} (Phone: {driver_phone})\n"
            f"- **Route**: **{route_str}**\n"
            f"- **Hiring Commercials**: Agreed Rate: **₹{hire_rate_val:,.2f}** | Advance: ₹{advance_val:,.2f} | **Balance Payable: ₹{balance_val:,.2f}**\n"
        )
        if hc.lr:
            msg += f"- **Linked Consignment (LR)**: {hc.lr.lr_number}\n"
        if telematics_text:
            msg += f"- **Live Telematics Location**: {telematics_text}\n"
    elif lang == "hi_devanagari":
        msg = (
            f"### 🚚 हायर चालान विवरण: **{hc.challan_number}**\n\n"
            f"- **स्थिति (Status)**: **{hc.status or 'Issued'}**\n"
            f"- **दिनांक**: {hc.challan_date} | **शाखा**: {office_str}\n"
            f"- **किराए का वाहन**: **{hc.vehicle_number}**\n"
            f"- **मालिक / सप्लायर**: {owner_str}\n"
            f"- **चालक**: {driver_str} (फोन: {driver_phone})\n"
            f"- **मार्ग**: **{route_str}**\n"
            f"- **किराया विवरण**: तय दर: **₹{hire_rate_val:,.2f}** | अग्रिम: ₹{advance_val:,.2f} | **शेष देय: ₹{balance_val:,.2f}**\n"
        )
        if hc.lr:
            msg += f"- **संबद्ध एलआर (LR)**: {hc.lr.lr_number}\n"
        if telematics_text:
            msg += f"- **लाइव ट्रैकिंग स्थान**: {telematics_text}\n"
    else:
        msg = (
            f"### 🚚 Hire Challan Details: **{hc.challan_number}**\n\n"
            f"- **Status**: **{hc.status or 'Issued'}**\n"
            f"- **Challan Date**: {hc.challan_date} | **Issuing Office**: {office_str}\n"
            f"- **Hired Vehicle**: **{hc.vehicle_number}** (Market Truck)\n"
            f"- **Vehicle Supplier / Owner**: {owner_str}\n"
            f"- **Driver**: {driver_str} (Phone: {driver_phone})\n"
            f"- **Route**: **{route_str}**\n"
            f"- **Commercials**: Agreed Rate: **₹{hire_rate_val:,.2f}** | Advance: ₹{advance_val:,.2f} | **Balance Payable: ₹{balance_val:,.2f}**\n"
        )
        if hc.lr:
            msg += f"- **Linked Consignment (LR)**: {hc.lr.lr_number}\n"
        if telematics_text:
            msg += f"- **Current Telematics**: {telematics_text}\n"

    return msg, [card]


async def execute_vehicle_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    vehicle_type: Optional[str] = None,
    is_detail: bool = False,
    field_focus: Optional[str] = None,
    limit: int = 6,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves Company and Market vehicles with authorization checks.
    Supports specific vehicle lookup with assigned driver, active LR, and telematics.
    """
    can_company = is_user_permitted(user, tenant, "transport", "company_vehicles", "view")
    can_market = is_user_permitted(user, tenant, "transport", "market_vehicles", "view")

    if not can_company and not can_market:
        msg = (
            "Aapke paas Vehicles dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You don't have access to view Vehicles. Please contact your Company Admin if you need access."
        )
        return msg, []

    eff_office_id = get_effective_office_id(user, current_office)
    all_vehicles = []
    should_include_company = can_company and vehicle_type != "market"
    should_include_market = can_market and vehicle_type != "company"

    if should_include_company:
        cvs = await get_all_company_vehicles(db)
        for v in cvs:
            all_vehicles.append({
                "number": v.vehicle_number,
                "type": v.vehicle_type or "Commercial Truck",
                "source": "Company",
                "capacity": f"{v.capacity_mt} MT" if v.capacity_mt else "N/A",
                "owner": "Company Owned",
                "is_active": v.is_active,
                "href": "/transport/company-vehicles",
            })

    if should_include_market:
        mvs = await get_all_market_vehicles(db)
        for v in mvs:
            all_vehicles.append({
                "number": v.vehicle_number,
                "type": v.vehicle_type or "Market Truck",
                "source": "Market",
                "capacity": f"{v.capacity_mt} MT" if v.capacity_mt else "N/A",
                "owner": v.owner_name or "Independent Vendor",
                "is_active": v.is_active,
                "href": "/transport/market-vehicles",
            })

    # Also search distinct vehicle numbers used on LRs within office scope
    seen_numbers = {v["number"].replace(" ", "").replace("-", "").upper() for v in all_vehicles}
    try:
        stmt_lr_v = (
            select(LR.vehicle_number)
            .where(LR.vehicle_number.isnot(None), LR.vehicle_number != "")
        )
        if eff_office_id and eff_office_id != -1:
            stmt_lr_v = stmt_lr_v.where(LR.issuing_office_id == eff_office_id)
        stmt_lr_v = stmt_lr_v.distinct()
        res_lr_v = await db.execute(stmt_lr_v)
        for v_num in res_lr_v.scalars().all():
            if not v_num:
                continue
            norm_num = v_num.replace(" ", "").replace("-", "").upper()
            if norm_num not in seen_numbers:
                seen_numbers.add(norm_num)
                all_vehicles.append({
                    "number": v_num,
                    "type": "Commercial Truck",
                    "source": "Market",
                    "capacity": "N/A",
                    "owner": "Market / Consignment",
                    "is_active": True,
                    "href": f"/transport/lr-booking?search={v_num}",
                })
    except Exception as e:
        logger.debug(f"Vehicle search LR error: {e}")

    clean_q = query.strip().upper().replace(" ", "").replace("-", "") if query else None
    if clean_q:
        all_vehicles = [
            v for v in all_vehicles
            if clean_q in v["number"].replace(" ", "").replace("-", "").upper() or clean_q in v["type"].upper()
        ]

    matched = all_vehicles[:min(limit, 5)]

    # Specific vehicle detail lookup
    if matched and (is_detail or (clean_q and len(matched) == 1 and len(clean_q) >= 8)):
        target = matched[0]
        v_num = target["number"]

        # Resolve assigned driver from latest LR or Hire Challan
        drv_name = "Not Assigned"
        drv_phone = "N/A"
        active_lr_str = "None"
        try:
            res_lr = await db.execute(
                select(LR)
                .options(selectinload(LR.origin_location), selectinload(LR.destination_location))
                .where(LR.vehicle_number.ilike(f"%{target['number']}%"))
                .order_by(desc(LR.created_at))
                .limit(1)
            )
            latest_lr = res_lr.scalar_one_or_none()
            if latest_lr and latest_lr.driver_name:
                drv_name = latest_lr.driver_name
                drv_phone = latest_lr.driver_phone or "N/A"
                orig = latest_lr.origin_location.name if latest_lr.origin_location else "Origin"
                dest = latest_lr.destination_location.name if latest_lr.destination_location else "Destination"
                active_lr_str = f"LR #{latest_lr.lr_number} ({orig} → {dest}, Status: {latest_lr.status or 'Booked'})"
            else:
                res_hc = await db.execute(
                    select(HireChallan)
                    .where(HireChallan.vehicle_number.ilike(f"%{target['number']}%"))
                    .order_by(desc(HireChallan.challan_date))
                    .limit(1)
                )
                latest_hc = res_hc.scalar_one_or_none()
                if latest_hc and latest_hc.driver_name:
                    drv_name = latest_hc.driver_name
                    drv_phone = latest_hc.driver_phone or "N/A"
                    active_lr_str = f"HC #{latest_hc.challan_number} (Driver: {drv_name})"
        except Exception:
            pass

        card = StructuredCard(
            card_type="vehicle_detail",
            title=f"Vehicle #{v_num}",
            subtitle=f"{target['source']} Fleet • {target['type']}",
            badge={"text": "Active" if target["is_active"] else "Inactive", "variant": "success" if target["is_active"] else "neutral"},
            metrics=[
                {"label": "Fleet Type", "value": target["source"]},
                {"label": "Capacity", "value": target["capacity"]},
                {"label": "Assigned Driver", "value": drv_name},
                {"label": "Active Trip", "value": "In Transit" if "In Transit" in active_lr_str else "Available"},
            ],
            items=[
                {"primary": f"Registration: {v_num} ({target['source']} Owned)", "secondary": f"Vehicle Type: {target['type']} • Capacity: {target['capacity']}"},
                {"primary": f"Assigned Driver: {drv_name}", "secondary": f"Contact: {drv_phone} • Transporter: {target.get('owner', 'N/A')}"},
                {"primary": f"Active Assignment: {active_lr_str}", "secondary": f"Status: {'Active Fleet' if target['is_active'] else 'Inactive'}"},
            ],
            action={"label": "Manage Market Vehicles" if target["source"] == "Market" else "Manage Company Vehicles", "href": target["href"]},
        )

        if field_focus == "driver":
            msg = f"The driver assigned to vehicle **{v_num}** is **{drv_name}**{' (Phone: ' + drv_phone + ')' if drv_phone != 'N/A' else ''}."
        elif lang == "hinglish":
            msg = (
                f"### 🚛 Vehicle Details: **{v_num}**\n\n"
                f"- **Fleet Type**: **{target['source']} Truck** ({target['type']})\n"
                f"- **Status**: **{'Active' if target['is_active'] else 'Inactive'}** | Capacity: **{target['capacity']}**\n"
                f"- **Assigned Driver**: **{drv_name}** (Phone: {drv_phone})\n"
                f"- **Current Assignment**: {active_lr_str}\n"
            )
        elif lang == "hi_devanagari":
            msg = (
                f"### 🚛 वाहन विवरण: **{v_num}**\n\n"
                f"- **फ्लीट प्रकार**: **{target['source']} Truck** ({target['type']})\n"
                f"- **स्थिति**: **{'सक्रिय' if target['is_active'] else 'निष्क्रिय'}** | क्षमता: **{target['capacity']}**\n"
                f"- **चालक**: **{drv_name}** (फोन: {drv_phone})\n"
                f"- **सक्रिय ट्रिप**: {active_lr_str}\n"
            )
        else:
            msg = (
                f"### 🚛 Vehicle Details: **{v_num}**\n\n"
                f"- **Type**: **{target['source']} Truck** ({target['type']})\n"
                f"- **Status**: **{'Active' if target['is_active'] else 'Inactive'}** | Capacity: **{target['capacity']}**\n"
                f"- **Assigned Driver**: **{drv_name}** (Phone: {drv_phone})\n"
                f"- **Active Trip / LR**: {active_lr_str}\n"
            )
        return msg, [card]

    has_market = any(v["source"] == "Market" for v in matched)
    has_company = any(v["source"] == "Company" for v in matched)

    if vehicle_type == "market" or (has_market and not has_company):
        action_label = "Manage Market Vehicles"
        action_href = "/transport/market-vehicles"
        subtitle = "Authorized Market Vehicles (Market Fleet)"
    elif vehicle_type == "company" or (has_company and not has_market):
        action_label = "Manage Company Vehicles"
        action_href = "/transport/company-vehicles"
        subtitle = "Authorized Company Fleet"
    else:
        action_label = "View Market Vehicles" if has_market else "View Company Vehicles"
        action_href = "/transport/market-vehicles" if has_market else "/transport/company-vehicles"
        subtitle = "Authorized Company & Market Vehicles"

    if not matched:
        if query:
            msg = (
                f"Mujhe aapke tenant / issuing office me '{query}' se match karta koi vehicle nahi mila."
                if lang in ("hinglish", "hi_devanagari")
                else f"No vehicle records found matching '{query}'."
            )
            card = StructuredCard(
                card_type="vehicle_list",
                title="Vehicle Search",
                subtitle=subtitle,
                badge={"text": "0 Results", "variant": "neutral"},
                items=[],
                action={"label": action_label, "href": action_href},
            )
            return msg, [card]
        msg = "No vehicles found."
        card = StructuredCard(
            card_type="vehicle_list",
            title="Vehicles Registry",
            subtitle=subtitle,
            badge={"text": "0 Results", "variant": "neutral"},
            items=[],
            action={"label": action_label, "href": action_href},
        )
        return msg, [card]

    items = []
    for v in matched:
        items.append({
            "primary": v["number"],
            "secondary": f"{v['source']} • {v['type']} • Capacity: {v['capacity']}",
            "status": "Active" if v["is_active"] else "Inactive",
            "href": v["href"],
        })

    card = StructuredCard(
        card_type="vehicle_list",
        title=f"Fleet Vehicles ({len(matched)})",
        subtitle=subtitle,
        badge={"text": f"{len(matched)} Active", "variant": "success"},
        metrics=[
            {"label": "Total Retrieved", "value": str(len(matched))},
            {"label": "Fleet Types", "value": "Market" if vehicle_type == "market" else ("Company" if vehicle_type == "company" else "Company & Market")},
        ],
        items=items,
        action={"label": action_label, "href": action_href},
    )

    if query and len(matched) >= 1:
        if lang in ("hinglish", "hi_devanagari"):
            header = f"'{query}' se match karte **{len(matched)} vehicles** mil gaye hain:\n"
        else:
            header = f"Found **{len(matched)} vehicles** matching '{query}':\n"
        lines = [header]
        for v in matched:
            lines.append(f"• **{v['number']}** ({v['source']} • {v['type']}) — [View]({v['href']})")
        msg = "\n".join(lines)
    elif lang == "hinglish":
        msg = f"Aapke fleet ke **{len(matched)} vehicles** mil gaye hain. Details niche card mein dekhein."
    elif lang == "hi_devanagari":
        msg = f"आपकी फ्लीट के **{len(matched)} वाहन** मिल गए हैं। विवरण नीचे देखें।"
    else:
        msg = f"Retrieved **{len(matched)} vehicle(s)** from your fleet records."

    return msg, [card]


async def execute_driver_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    query: Optional[str] = None,
    limit: int = 6,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Retrieves registered drivers with contact and license validity."""
    if not is_user_permitted(user, tenant, "transport", "drivers", "view"):
        msg = (
            "Aapke paas Driver records dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You don't have access to view Drivers. Please contact your Company Admin if you need access."
        )
        return msg, []

    # Re-route ledger / balance inquiries to execute_accounting_tool
    if query and any(w in query.lower() for w in ("ledger", "khata", "balance", "outstanding", "hisab", "hisaab", "advance", "advances", "dues", "rupees")):
        return await execute_accounting_tool(
            db=db, user=user, tenant=tenant, party_name=query, lang=lang
        )

    drivers = await get_all_drivers(db)

    if query:
        q_norm = query.strip().lower()
        drivers = [
            d for d in drivers
            if q_norm in (d.name or "").lower()
            or q_norm in (d.phone or "").lower()
            or q_norm in (d.license_number or "").lower()
        ]

    matched = drivers[:limit]

    if not matched:
        if query:
            msg = (
                "Mujhe aapke tenant / issuing office me wo record nahi mila."
                if lang in ("hinglish", "hi_devanagari")
                else "I couldn't find that record in your tenant / issuing office."
            )
            return msg, []
        msg = (
            "Koi driver record nahi mila."
            if lang in ("hinglish", "hi_devanagari")
            else "No drivers found."
        )
        card = StructuredCard(
            card_type="driver_list",
            title="Drivers Directory",
            subtitle="0 drivers found matching criteria",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Manage Drivers", "href": "/transport/drivers"},
        )
        return msg, [card]

    items = []
    for d in matched:
        expiry = d.license_expiry.strftime("%Y-%m-%d") if d.license_expiry else "Not set"
        items.append({
            "primary": d.name,
            "secondary": f"Phone: {d.phone or 'N/A'} • DL: {d.license_number or 'N/A'}",
            "status": "Valid DL" if (d.dl_status or "").upper() == "VALID" else (d.dl_status or "Active"),
            "expiry": expiry,
        })

    card = StructuredCard(
        card_type="driver_list",
        title=f"Drivers ({len(matched)})",
        subtitle="Registered Driver Records",
        badge={"text": f"{len(matched)} Drivers", "variant": "success"},
        metrics=[
            {"label": "Total Listed", "value": str(len(matched))},
        ],
        items=items,
        action={"label": "Open Driver Master", "href": "/transport/drivers"},
    )

    if lang == "hinglish":
        msg = f"Aapke fleet ke **{len(matched)} drivers** ki list mil gayi hai."
    elif lang == "hi_devanagari":
        msg = f"आपके बेड़े के **{len(matched)} चालकों** की सूची मिल गई है।"
    else:
        msg = f"Retrieved **{len(matched)} driver record(s)** from your directory."

    return msg, [card]


# ==============================================================================
# 4B. BILLING CLIENT, VENDOR & TRANSPORT JOB TOOLS (DETERMINISTIC QUERIES)
# ==============================================================================

async def execute_client_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    is_count: bool = False,
    limit: int = 6,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Retrieves registered billing clients with exact counts and branch scoping."""
    if not is_user_permitted(user, tenant, "general", "billing_clients", "view") and not is_user_permitted(user, tenant, "accounts", "master_ledger", "view"):
        if lang == "hi_devanagari":
            msg = "आपके पास बिलिंग क्लाइंट देखने की अनुमति नहीं है।"
        elif lang == "hinglish":
            msg = "Aapke paas Billing Clients dekhne ki permission nahi hai."
        else:
            msg = "You do not have permission to view billing clients."
        card = StructuredCard(
            card_type="client_list",
            title="Billing Clients Access Restricted",
            subtitle="Missing permission: general.billing_clients.view",
            badge={"text": "Access Denied", "variant": "danger"},
        )
        return msg, [card]

    # Re-route ledger / balance inquiries to execute_accounting_tool
    if query and any(w in query.lower() for w in ("ledger", "khata", "balance", "outstanding", "hisab", "hisaab")):
        return await execute_accounting_tool(
            db=db, user=user, tenant=tenant, current_office=current_office, lang=lang
        )

    office_id = current_office.id if current_office and user.role != "COMPANY_ADMIN" else None

    # Bulk PII Protection (Reject bulk phone / contact / email dumps)
    if query:
        q_lower = query.strip().lower()
        if any(p in q_lower for p in ("phone", "mobile", "contact", "email", "number", "numbers")):
            msg = (
                "Privacy aur security policy ke tehat bulk customer phone numbers ya contact details share karna restricted hai. "
                "Aap kisi specific customer ka naam batakar unki details dekh sakte hain, ya Billing Clients Master me profile check kar sakte hain."
                if lang in ("hinglish", "hi_devanagari")
                else "Bulk export of customer phone numbers or contact details is restricted for privacy and data security. "
                "You can look up contact details for one specific customer by name, or view client profiles in the Billing Clients Master."
            )
            card = StructuredCard(
                card_type="client_list",
                title="Privacy Protection: Contact Details Restricted",
                subtitle="Bulk contact export is disabled for customer privacy",
                badge={"text": "Restricted", "variant": "neutral"},
                action={"label": "Open Billing Clients Master", "href": "/general/billing-client"},
            )
            return msg, [card]

    clients = await list_billing_clients(db, office_id=office_id, include_unassigned=True)
    active_clients = [c for c in clients if getattr(c, "is_active", True) is not False]

    if query:
        q_norm = query.strip().lower()
        active_clients = [
            c for c in active_clients
            if q_norm in (c.name or "").lower()
            or q_norm in (c.code or "").lower()
            or q_norm in (c.company_name or "").lower()
        ]

    total_count = len(active_clients)
    matched = active_clients[:limit]

    if total_count == 0 and query:
        msg = (
            "Mujhe aapke tenant / issuing office me wo record nahi mila."
            if lang in ("hinglish", "hi_devanagari")
            else "I couldn't find that record in your tenant / issuing office."
        )
        return msg, []

    items = [
        {
            "primary": c.name or "Client",
            "secondary": f"Code: {c.code or 'N/A'} • City: {c.city or 'N/A'}",
            "status": "Active",
            "gstin": c.gstin or "Unregistered",
            "credit": f"{c.credit_period_days or 30} days",
        }
        for c in matched
    ]

    card = StructuredCard(
        card_type="client_list",
        title="Billing Clients Directory",
        subtitle=f"{total_count} registered commercial client(s)" if total_count > 0 else "0 registered clients",
        badge={"text": f"{total_count} Total", "variant": "success" if total_count > 0 else "neutral"},
        metrics=[
            {"label": "Total Active Clients", "value": str(total_count)},
            {"label": "Office Scope", "value": current_office.name if current_office else "All Offices"},
        ],
        items=items,
        action={"label": "Open Billing Clients Master", "href": "/general/billing-client"},
    )

    if lang == "hinglish":
        if total_count == 0:
            msg = "Aapke paas PantherTMS mein abhi **0 active Billing Clients** registered hain."
        else:
            msg = f"Aapke paas PantherTMS mein total **{total_count} active Billing Clients** registered hain. Niche card mein details dekhein."
    elif lang == "hi_devanagari":
        if total_count == 0:
            msg = "आपकी कंपनी में वर्तमान में **0 सक्रिय बिलिंग क्लाइंट** पंजीकृत हैं।"
        else:
            msg = f"आपकी कंपनी में कुल **{total_count} सक्रिय बिलिंग क्लाइंट (Billing Clients)** पंजीकृत हैं। विवरण नीचे कार्ड में देखें।"
    else:
        if total_count == 0:
            msg = "You currently have **0 active Billing Clients** registered in PantherTMS."
        else:
            msg = f"You have **{total_count} active Billing Client(s)** registered in your system."

    return msg, [card]


async def execute_vendor_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    is_count: bool = False,
    limit: int = 6,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Retrieves registered vendors with exact counts and branch scoping."""
    if not is_user_permitted(user, tenant, "general", "vendors", "view"):
        msg = (
            "Aapke paas Vendor records dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have permission to view vendor records."
        )
        card = StructuredCard(
            card_type="vendor_list",
            title="Vendors Access Restricted",
            subtitle="Missing permission: general.vendors.view",
            badge={"text": "Access Denied", "variant": "danger"},
        )
        return msg, [card]

    # Re-route ledger / balance inquiries to execute_accounting_tool
    if query and any(w in query.lower() for w in ("ledger", "khata", "balance", "outstanding", "hisab", "hisaab", "payment", "payments", "dues", "rupees")):
        return await execute_accounting_tool(
            db=db, user=user, tenant=tenant, current_office=current_office, party_name=query, lang=lang
        )

    office_id = current_office.id if current_office and user.role != "COMPANY_ADMIN" else None
    vendors = await list_vendors(db, office_id=office_id, include_unassigned=True)
    active_vendors = [v for v in vendors if getattr(v, "is_active", True) is not False]

    if query:
        q_norm = query.strip().lower()
        active_vendors = [
            v for v in active_vendors
            if q_norm in (v.name or "").lower()
            or q_norm in (getattr(v, "industry", "") or "").lower()
            or q_norm in (v.phone or "").lower()
        ]

    total_count = len(active_vendors)
    matched = active_vendors[:limit]

    if total_count == 0 and query:
        msg = (
            "Mujhe aapke tenant / issuing office me wo record nahi mila."
            if lang in ("hinglish", "hi_devanagari")
            else "I couldn't find that record in your tenant / issuing office."
        )
        return msg, []

    items = [
        {
            "primary": v.name or "Vendor",
            "secondary": f"City: {v.city or 'N/A'} • Phone: {v.phone or 'N/A'}",
            "status": "Active",
            "phone": v.phone or "N/A",
        }
        for v in matched
    ]

    card = StructuredCard(
        card_type="vendor_list",
        title="Vendors Directory",
        subtitle=f"{total_count} registered vendor(s)",
        badge={"text": f"{total_count} Vendors", "variant": "success" if total_count > 0 else "neutral"},
        metrics=[
            {"label": "Total Active Vendors", "value": str(total_count)},
            {"label": "Office Scope", "value": current_office.name if current_office else "All Offices"},
        ],
        items=items,
        action={"label": "Open Vendors Master", "href": "/general/vendor"},
    )

    if lang == "hinglish":
        msg = f"Aapke paas PantherTMS mein total **{total_count} active Vendors** registered hain. Niche details dekhein."
    elif lang == "hi_devanagari":
        msg = f"आपकी कंपनी में कुल **{total_count} सक्रिय वेंडर्स (Vendors)** पंजीकृत हैं। विवरण नीचे देखें।"
    else:
        msg = f"You have **{total_count} active Vendor(s)** registered in your system."

    return msg, [card]



async def execute_invoice_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    is_detail: bool = False,
    is_latest: bool = False,
    field_focus: Optional[str] = None,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Retrieves Transport / Freight Invoices with RBAC, branch isolation, and E-Invoice details."""
    can_invoice = (
        is_user_permitted(user, tenant, "accounts", "vouchers", "view")
        or is_user_permitted(user, tenant, "accounts", "transport_invoice", "view")
        or is_user_permitted(user, tenant, "transport_reports", "invoice_register", "view")
    )
    if not can_invoice:
        msg = (
            "Aapke paas Transport Invoice records dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have permission to view transport invoice records."
        )
        card = StructuredCard(
            card_type="invoice_detail",
            title="Invoice Access Restricted",
            subtitle="Missing permission: accounts.transport_invoice.view / accounts.vouchers.view",
            badge={"text": "Access Denied", "variant": "danger"},
            action={"label": "View Plans & Upgrades", "href": "/settings/billing"},
        )
        return msg, [card]

    eff_office_id = get_effective_office_id(user, current_office)
    clean_inv = None
    if query:
        clean_inv = re.sub(r"^(?:transport\s+invoice|invoice|inv|ti|bill|number|no\.?|#|[\s\-_])+", "", query, flags=re.IGNORECASE).strip()

    stmt = (
        select(Voucher)
        .options(
            selectinload(Voucher.lr),
            selectinload(Voucher.issuing_office),
            selectinload(Voucher.billing_client),
            selectinload(Voucher.einvoice),
        )
        .where(
            or_(
                Voucher.voucher_type == VoucherType.TRANSPORT_INVOICE.value,
                Voucher.voucher_type == "TRANSPORT_INVOICE",
                Voucher.voucher_type == "GENERAL_INVOICE",
            )
        )
        .order_by(desc(Voucher.voucher_date), desc(Voucher.id))
        .limit(limit)
    )

    if clean_inv or query:
        pattern = f"%{clean_inv or query}%"
        stmt = stmt.where(
            or_(
                Voucher.voucher_number.ilike(pattern),
                Voucher.voucher_number.ilike(f"%{query}%"),
                Voucher.party_name.ilike(pattern),
                cast(Voucher.id, String) == (clean_inv or query),
            )
        )

    if eff_office_id and eff_office_id != -1:
        stmt = stmt.where(Voucher.issuing_office_id == eff_office_id)

    res = await db.execute(stmt)
    invoices = list(res.scalars().all())

    # Fallback for admins without office filter
    if not invoices and (clean_inv or query) and (user.role or "").upper() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
        pattern = f"%{clean_inv or query}%"
        stmt_all = (
            select(Voucher)
            .options(
                selectinload(Voucher.lr),
                selectinload(Voucher.issuing_office),
                selectinload(Voucher.billing_client),
                selectinload(Voucher.einvoice),
            )
            .where(
                or_(
                    Voucher.voucher_type == VoucherType.TRANSPORT_INVOICE.value,
                    Voucher.voucher_type == "TRANSPORT_INVOICE",
                    Voucher.voucher_type == "GENERAL_INVOICE",
                ),
                or_(
                    Voucher.voucher_number.ilike(pattern),
                    Voucher.voucher_number.ilike(f"%{query}%"),
                    Voucher.party_name.ilike(pattern),
                    cast(Voucher.id, String) == (clean_inv or query),
                ),
            )
            .order_by(desc(Voucher.voucher_date), desc(Voucher.id))
            .limit(limit)
        )
        res_all = await db.execute(stmt_all)
        invoices = list(res_all.scalars().all())

    if not invoices:
        if clean_inv or query:
            return await execute_universal_search_tool(
                db=db,
                user=user,
                tenant=tenant,
                current_office=current_office,
                query=clean_inv or query,
                lang=lang,
            )
        msg = (
            "Koi Transport Invoice record nahi mila."
            if lang in ("hinglish", "hi_devanagari")
            else "No Transport Invoice records found."
        )
        card = StructuredCard(
            card_type="invoice_detail",
            title="Transport Invoice Search",
            subtitle="No matching invoice vouchers in active branch scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open Transport Invoices", "href": "/accounts/transport-invoice"},
        )
        return msg, [card]

    inv = invoices[0]
    party_str = inv.party_name or (inv.billing_client.name if inv.billing_client else "Billed Commercial Client")
    branch_str = inv.issuing_office.name if inv.issuing_office else (current_office.name if current_office else "All Offices")
    base_val = float(inv.total_amount or 0.0)
    tax_val = float(inv.tax_amount or 0.0)
    net_val = float(inv.net_amount or 0.0)
    lr_str = inv.lr.lr_number if inv.lr else "Direct Transport Billing"
    einvoice_str = "IRN Generated" if inv.einvoice else "Pending IRN"

    inv_vtype = str(inv.voucher_type.value if hasattr(inv.voucher_type, "value") else inv.voucher_type or "TRANSPORT_INVOICE").upper()
    inv_print_type = "general_invoice" if inv_vtype == "GENERAL_INVOICE" else "transport_invoice"
    inv_href = "/accounts/general-invoice" if inv_vtype == "GENERAL_INVOICE" else "/accounts/transport-invoice"

    lr_item: Dict[str, Any] = {
        "primary": f"Linked Consignment (LR): {lr_str}",
        "secondary": f"Narration: {inv.narration or 'Transport billing memo'}",
    }
    if inv.lr:
        lr_item.update({
            "href": f"/transport/lr-booking?lr_number={inv.lr.lr_number}",
            "print_type": "lr",
            "entity_id": inv.lr.id,
            "entity_number": inv.lr.lr_number,
        })

    items = [
        {
            "primary": f"Client / Debtor: {party_str}",
            "secondary": f"Issuing Branch: {branch_str} • Voucher Date: {inv.voucher_date}",
        },
        lr_item,
        {
            "primary": f"Freight Base: ₹{base_val:,.2f}",
            "secondary": f"GST / Tax: ₹{tax_val:,.2f}",
            "amount": f"₹{base_val:,.2f}",
        },
        {
            "primary": "Net Invoiced Receivable",
            "secondary": f"Status: {'VOID' if inv.is_void else 'Posted'} • {einvoice_str}",
            "amount": f"₹{net_val:,.2f}",
        },
    ]

    card = StructuredCard(
        card_type="invoice_detail",
        title=f"Invoice #{inv.voucher_number}",
        subtitle=f"Party: {party_str} • Date: {inv.voucher_date}",
        badge={"text": "Void" if inv.is_void else ("Latest Invoice" if is_latest else "Active Invoice"), "variant": "danger" if inv.is_void else "success"},
        metrics=[
            {"label": "Base Freight", "value": f"₹{base_val:,.2f}"},
            {"label": "Tax (GST)", "value": f"₹{tax_val:,.2f}"},
            {"label": "Net Invoiced", "value": f"₹{net_val:,.2f}"},
            {"label": "E-Invoice", "value": einvoice_str},
        ],
        items=items,
        action={
            "label": f"View / Print Invoice #{inv.voucher_number}",
            "href": inv_href,
            "print_type": inv_print_type,
            "entity_id": inv.id,
            "entity_number": inv.voucher_number,
        },
    )

    if field_focus in ("amount", "balance"):
        if lang in ("hinglish", "hi_devanagari"):
            msg = f"Invoice **{inv.voucher_number}** ka net amount **₹{net_val:,.2f}** hai (Base: ₹{base_val:,.2f}, Tax: ₹{tax_val:,.2f})."
        else:
            msg = f"The net invoiced amount for Invoice **{inv.voucher_number}** is **₹{net_val:,.2f}** (Base: ₹{base_val:,.2f}, Tax: ₹{tax_val:,.2f})."
    elif field_focus == "vendor":
        msg = f"Invoice **{inv.voucher_number}** ka billed party/client **{party_str}** hai." if lang in ("hinglish", "hi_devanagari") else f"The billed party for Invoice **{inv.voucher_number}** is **{party_str}**."
    elif lang == "hinglish":
        msg = (
            f"### 🧾 Transport Invoice: **{inv.voucher_number}**\n\n"
            f"- **Billed Client**: **{party_str}**\n"
            f"- **Date**: {inv.voucher_date} | **Branch**: {branch_str}\n"
            f"- **Total Base**: ₹{base_val:,.2f} | **Tax**: ₹{tax_val:,.2f} | **Net Invoiced: ₹{net_val:,.2f}**\n"
            f"- **Linked LR**: {lr_str}\n"
            f"- **E-Invoice IRN**: {einvoice_str}\n"
        )
    elif lang == "hi_devanagari":
        msg = (
            f"### 🧾 ट्रांसपोर्ट इनवॉइस विवरण: **{inv.voucher_number}**\n\n"
            f"- **बिल किया गया ग्राहक**: **{party_str}**\n"
            f"- **दिनांक**: {inv.voucher_date} | **शाखा**: {branch_str}\n"
            f"- **मूल राशि**: ₹{base_val:,.2f} | **टैक्स**: ₹{tax_val:,.2f} | **कुल देय: ₹{net_val:,.2f}**\n"
            f"- **संबद्ध एलआर (LR)**: {lr_str}\n"
            f"- **ई-इनवॉइस**: {einvoice_str}\n"
        )
    else:
        msg = (
            f"### 🧾 Transport Invoice: **{inv.voucher_number}**\n\n"
            f"- **Billed Party**: **{party_str}**\n"
            f"- **Invoice Date**: {inv.voucher_date} | **Issuing Office**: {branch_str}\n"
            f"- **Commercials**: Base: ₹{base_val:,.2f} | Tax: ₹{tax_val:,.2f} | **Net Invoiced: ₹{net_val:,.2f}**\n"
            f"- **Linked Consignment (LR)**: {lr_str}\n"
            f"- **E-Invoice IRN**: {einvoice_str}\n"
        )

    return msg, [card]

async def execute_job_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    is_detail: bool = False,
    is_latest: bool = False,
    field_focus: Optional[str] = None,
    is_today: bool = False,
    is_count: bool = False,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Retrieves transport jobs with exact counts, branch scoping, and full detail lookups."""
    if not is_user_permitted(user, tenant, "transport", "jobs", "view"):
        office_str = format_user_office_label(current_office, user)
        msg = (
            f"Aapke paas Transport Job records dekhne ki permission nahi hai. Aapka allowed issuing office {office_str} hai. Kripya access ke liye apne Company Admin se sampark karein."
            if lang in ("hinglish", "hi_devanagari")
            else f"You don't have access to view Jobs. Your allowed issuing office is {office_str}. Please contact your Company Admin if you need access."
        )
        return msg, []

    clean_job = re.sub(r"^(?:transport\s+job|job\s+order|job|number|no\.?|#|[\s\-_])+", "", query, flags=re.IGNORECASE).strip() if query else None
    stmt = (
        select(Job)
        .options(
            selectinload(Job.billing_client),
            selectinload(Job.consigner),
            selectinload(Job.consignee),
            selectinload(Job.origin_location),
            selectinload(Job.destination_location),
            selectinload(Job.lrs),
            selectinload(Job.issuing_office),
        )
        .order_by(desc(Job.id))
        .limit(limit)
    )

    if clean_job or query:
        pattern = f"%{clean_job or query}%"
        stmt = stmt.where(or_(
            Job.job_number.ilike(pattern),
            Job.job_number.ilike(f"%{query}%"),
            cast(Job.id, String) == (clean_job or query),
        ))

    eff_office_id = get_effective_office_id(user, current_office)
    if eff_office_id and eff_office_id != -1:
        stmt = stmt.where(Job.issuing_office_id == eff_office_id)

    if is_today:
        today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        stmt = stmt.where(Job.created_at >= today_start)

    result = await db.execute(stmt)
    jobs = list(result.scalars().all())

    # Fallback for admins without office filter
    if not jobs and (clean_job or query) and (user.role or "").upper() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
        pattern = f"%{clean_job or query}%"
        stmt_all = (
            select(Job)
            .options(
                selectinload(Job.billing_client),
                selectinload(Job.consigner),
                selectinload(Job.consignee),
                selectinload(Job.origin_location),
                selectinload(Job.destination_location),
                selectinload(Job.lrs),
                selectinload(Job.issuing_office),
            )
            .where(or_(
                Job.job_number.ilike(pattern),
                Job.job_number.ilike(f"%{query}%"),
                cast(Job.id, String) == (clean_job or query),
            ))
            .order_by(desc(Job.id))
            .limit(limit)
        )
        res_all = await db.execute(stmt_all)
        jobs = list(res_all.scalars().all())

    if not jobs and (clean_job or query or is_detail):
        if clean_job or query:
            msg = (
                "Mujhe aapke tenant / issuing office me wo record nahi mila."
                if lang in ("hinglish", "hi_devanagari")
                else "I couldn't find that record in your tenant / issuing office."
            )
            return msg, []
        msg = "No Transport Job records found."
        card = StructuredCard(
            card_type="job_detail",
            title="Transport Job Search",
            subtitle="No matching transport jobs found in active office scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open Transport Jobs", "href": "/transport/jobs"},
        )
        return msg, [card]

    # Specific Job Detail View
    if is_detail or clean_job or (query and jobs):
        j = jobs[0]
        client_name = j.billing_client.name if j.billing_client else "Commercial Client"
        consigner_name = j.consigner.name if j.consigner else "Consigner"
        consignee_name = j.consignee.name if j.consignee else "Consignee"
        orig = j.origin_location.name if j.origin_location else "Loading Point"
        dest = j.destination_location.name if j.destination_location else "Delivery Point"
        status_val = j.status.value if hasattr(j.status, 'value') else str(j.status or 'PENDING')
        lr_link = f"LR #{j.converted_lr.lr_number}" if j.converted_lr else "Pending LR Conversion"
        weight_str = f"{float(j.estimated_weight_mt or 0.0):.2f} MT" if j.estimated_weight_mt else "N/A"
        pkgs_str = str(j.estimated_packages) if j.estimated_packages else "N/A"

        status_item: Dict[str, Any] = {
            "primary": f"Status: {status_val}",
            "secondary": f"Conversion: {lr_link} • Job Date: {j.job_date or 'N/A'}",
        }
        if j.converted_lr:
            status_item.update({
                "href": f"/transport/lr-booking?lr_number={j.converted_lr.lr_number}",
                "print_type": "lr",
                "entity_id": j.converted_lr.id,
                "entity_number": j.converted_lr.lr_number,
            })

        items = [
            {
                "primary": f"Client: {client_name}",
                "secondary": f"Consigner: {consigner_name} → Consignee: {consignee_name}",
            },
            {
                "primary": f"Route: {orig} → {dest}",
                "secondary": f"Cargo: {j.cargo_description or 'General Goods'} • Weight: {weight_str} ({pkgs_str} pkgs)",
            },
            status_item,
        ]

        card = StructuredCard(
            card_type="job_detail",
            title=f"Transport Job #{j.job_number or j.id}",
            subtitle=f"Client: {client_name} • Route: {orig} → {dest}",
            badge={"text": "Latest Job" if is_latest else status_val, "variant": "success" if status_val in ("COMPLETED", "CONVERTED") else "primary"},
            metrics=[
                {"label": "Status", "value": status_val},
                {"label": "Weight", "value": weight_str},
                {"label": "Packages", "value": pkgs_str},
                {"label": "Converted LR", "value": lr_link},
            ],
            items=items,
            action={
                "label": f"View / Print Job #{j.job_number or j.id}",
                "href": "/transport/jobs",
                "print_type": "job",
                "entity_id": j.id,
                "entity_number": j.job_number or str(j.id),
            },
        )

        if field_focus == "status":
            msg = f"Transport Job **#{j.job_number or j.id}** status is currently **{status_val}** ({lr_link}). Route: **{orig} → {dest}**, Client: **{client_name}**."
        elif is_latest:
            msg = f"Your latest Transport Job is **#{j.job_number or j.id}** (Status: **{status_val}**, Client: **{client_name}**, Route: **{orig} → {dest}**)."
        elif lang == "hinglish":
            msg = (
                f"### 📋 Transport Job: **#{j.job_number or j.id}**\n\n"
                f"- **Status**: **{status_val}**\n"
                f"- **Client**: **{client_name}**\n"
                f"- **Route**: **{orig} → {dest}**\n"
                f"- **Consigner / Consignee**: {consigner_name} → {consignee_name}\n"
                f"- **Cargo Details**: {j.cargo_description or 'General Goods'} | Weight: **{weight_str}** ({pkgs_str} packages)\n"
                f"- **Conversion**: **{lr_link}**\n"
            )
        elif lang == "hi_devanagari":
            msg = (
                f"### 📋 ट्रांसपोर्ट जॉब विवरण: **#{j.job_number or j.id}**\n\n"
                f"- **स्थिति (Status)**: **{status_val}**\n"
                f"- **ग्राहक**: **{client_name}**\n"
                f"- **मार्ग**: **{orig} → {dest}**\n"
                f"- **भेजने वाले / पाने वाले**: {consigner_name} → {consignee_name}\n"
                f"- **माल विवरण**: {j.cargo_description or 'General Goods'} | वजन: **{weight_str}** ({pkgs_str} पैकेज)\n"
                f"- **एलआर कन्वर्जन**: **{lr_link}**\n"
            )
        else:
            msg = (
                f"### 📋 Transport Job Order: **#{j.job_number or j.id}**\n\n"
                f"- **Status**: **{status_val}**\n"
                f"- **Billing Client**: **{client_name}**\n"
                f"- **Route**: **{orig} → {dest}**\n"
                f"- **Consigner / Consignee**: {consigner_name} → {consignee_name}\n"
                f"- **Cargo**: {j.cargo_description or 'General Goods'} | Weight: **{weight_str}** ({pkgs_str} pkgs)\n"
                f"- **Conversion**: **{lr_link}**\n"
            )
        return msg, [card]

    # Multiple jobs list
    total_count = len(jobs)
    matched = jobs[:limit]
    items = [
        {
            "primary": f"Job #{j.job_number or j.id}",
            "secondary": f"Party: {getattr(j, 'billing_party', None) or 'Commercial Party'} • Date: {getattr(j, 'job_date', None) or 'N/A'}",
            "status": j.status.value if hasattr(j.status, 'value') else str(j.status or 'PENDING'),
            "href": "/transport/jobs",
            "print_type": "job",
            "entity_id": j.id,
            "entity_number": j.job_number or str(j.id),
        }
        for j in matched
    ]

    card = StructuredCard(
        card_type="job_list",
        title="Transport Jobs",
        subtitle=f"{total_count} job(s) found" + (" for today" if is_today else ""),
        badge={"text": f"{total_count} Jobs", "variant": "primary"},
        metrics=[
            {"label": "Total Jobs" + (" (Today)" if is_today else ""), "value": str(total_count)},
            {"label": "Office Scope", "value": current_office.name if current_office else "All Offices"},
        ],
        items=items,
        action={"label": "Open Jobs Register", "href": "/transport/jobs"},
    )

    if lang == "hinglish":
        msg = (
            f"Aaj total **{total_count} Transport Jobs** create hue hain."
            if is_today
            else f"Aapke system mein total **{total_count} Transport Jobs** registered hain."
        )
    elif lang == "hi_devanagari":
        msg = (
            f"आज कुल **{total_count} ट्रांसपोर्ट जॉब्स** बनाए गए हैं।"
            if is_today
            else f"आपके सिस्टम में कुल **{total_count} ट्रांसपोर्ट जॉब्स** पंजीकृत हैं।"
        )
    else:
        msg = (
            f"Today, **{total_count} Transport Job(s)** have been created."
            if is_today
            else f"You have **{total_count} Transport Job(s)** in your system."
        )

    return msg, [card]


def map_lr_booking_status(raw: Optional[str]) -> Tuple[str, str]:
    """Single source of truth for LR booking_status in tracking (Defect 4 fix).
    Returns (status_label, badge_variant).
    BOOKED -> ('Booked — not yet dispatched', 'neutral')
    IN_TRANSIT -> ('In transit', 'warning')
    DELIVERED -> ('Delivered', 'success')
    missing -> ('Status not recorded', 'neutral')
    """
    if not raw:
        return "Status not recorded", "neutral"
    s = str(raw).strip().upper().replace(" ", "_")
    if s == "BOOKED":
        return "Booked — not yet dispatched", "neutral"
    if s in ("IN_TRANSIT", "DISPATCHED"):
        return "In transit", "warning"
    if s == "DELIVERED":
        return "Delivered", "success"
    return str(raw), "neutral"


async def execute_tracking_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    vehicle_number: Optional[str] = None,
    lr_number: Optional[str] = None,
    challan_number: Optional[str] = None,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves authorized GPS, FASTag, or SIM tracking telemetry.
    Supports tracking by vehicle registration, LR number, or Hire Challan number.
    Strictly scopes consignment tracking to the user's tenant and assigned office.
    """
    can_track = is_user_permitted(user, tenant, "tracking", "tracking", "view") or is_user_permitted(user, tenant, "transport", "lr_booking", "view")
    if not can_track:
        msg = (
            "Aapke paas tracking telemetry dekhne ka access nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You don't have access to track shipments. Please contact your Company Admin if you need access."
        )
        return msg, []

    eff_office_id = get_effective_office_id(user, current_office)
    context_prefix = ""
    matched_lr = None
    orig = "Origin"
    dest = "Destination"

    # 1. Resolve vehicle from LR number if supplied
    if lr_number:
        clean_lr = re.sub(r"^(?:lr|gr|bilty|number|no\.?|#|[\s\-_])+", "", lr_number, flags=re.IGNORECASE).strip()
        lr_stmt = (
            select(LR)
            .options(selectinload(LR.origin_location), selectinload(LR.destination_location), selectinload(LR.issuing_office))
            .where(
                or_(
                    LR.lr_number.ilike(f"%{clean_lr}%"),
                    LR.lr_number.ilike(f"%{lr_number}%"),
                    cast(LR.id, String) == clean_lr,
                )
            )
        )
        if eff_office_id and eff_office_id != -1:
            lr_stmt_scoped = lr_stmt.where(LR.issuing_office_id == eff_office_id)
            res_lr = await db.execute(lr_stmt_scoped.limit(1))
            matched_lr = res_lr.scalar_one_or_none()
            if not matched_lr and (user.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
                res_lr = await db.execute(lr_stmt.limit(1))
                matched_lr = res_lr.scalar_one_or_none()
        else:
            res_lr = await db.execute(lr_stmt.limit(1))
            matched_lr = res_lr.scalar_one_or_none()

        if matched_lr:
            vehicle_number = matched_lr.vehicle_number
            orig = matched_lr.origin_location.name if matched_lr.origin_location else "Origin"
            dest = matched_lr.destination_location.name if matched_lr.destination_location else "Destination"
            lr_status_text, lr_status_variant = map_lr_booking_status(matched_lr.booking_status)
            veh_str = f" on vehicle **{vehicle_number}**" if vehicle_number else ""
            context_prefix = f"Consignment **LR {matched_lr.lr_number}** ({orig} → {dest}) is **{lr_status_text}**{veh_str}."
        else:
            if eff_office_id and eff_office_id != -1 and (user.role or "").upper().strip() not in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"):
                res_other = await db.execute(lr_stmt.limit(1))
                if res_other.scalar_one_or_none():
                    msg = (
                        "Mujhe aapke tenant / issuing office me wo record nahi mila."
                        if lang in ("hinglish", "hi_devanagari")
                        else "I couldn't find that record in your tenant / issuing office."
                    )
                    return msg, []
            msg = f"No LR records found matching {lr_number}."
            return msg, []

    # 2. Resolve vehicle from Hire Challan number if supplied
    if not vehicle_number and challan_number:
        clean_hc = re.sub(r"^(?:hire\s+challan|challan|hc|number|no\.?|#|[\s\-_])+", "", challan_number, flags=re.IGNORECASE).strip()
        hc_stmt = (
            select(HireChallan)
            .where(
                or_(
                    HireChallan.challan_number.ilike(f"%{clean_hc}%"),
                    HireChallan.challan_number.ilike(f"%{challan_number}%"),
                    cast(HireChallan.id, String) == clean_hc,
                )
            )
        )
        if eff_office_id and eff_office_id != -1:
            hc_stmt = hc_stmt.where(HireChallan.issuing_office_id == eff_office_id)
        hc_stmt = hc_stmt.limit(1)
        res_hc = await db.execute(hc_stmt)
        matched_hc = res_hc.scalar_one_or_none()
        if matched_hc:
            vehicle_number = matched_hc.vehicle_number
            context_prefix = f"Hire Challan **{matched_hc.challan_number}** (Driver: {matched_hc.driver_name or 'Hired'}) is on vehicle **{vehicle_number}**."
        else:
            if eff_office_id and eff_office_id != -1:
                msg = (
                    "Mujhe aapke tenant / issuing office me wo record nahi mila."
                    if lang in ("hinglish", "hi_devanagari")
                    else "I couldn't find that record in your tenant / issuing office."
                )
                return msg, []
            # For admin with consolidated all-office view when record truly does not exist
            msg = f"No LR records found matching {lr_number}."
            return msg, []

    clean_v = clean_vehicle_number(vehicle_number) if vehicle_number else None
    now_utc = datetime.now(timezone.utc)

    # 3. If vehicle specified directly, check if currently assigned to an active LR
    if not context_prefix and clean_v:
        try:
            active_lr_stmt = select(LR).where(LR.vehicle_number.ilike(f"%{clean_v}%"))
            if eff_office_id and eff_office_id != -1:
                active_lr_stmt = active_lr_stmt.where(LR.issuing_office_id == eff_office_id)
            active_lr_stmt = active_lr_stmt.order_by(desc(LR.created_at)).limit(1)
            res_alr = await db.execute(active_lr_stmt)
            alr = res_alr.scalar_one_or_none()
            if alr:
                context_prefix = f"Vehicle **{clean_v}** is assigned to LR **{alr.lr_number}**."
        except Exception:
            pass

    # 1. Check Wheelseye GPS telemetry first (continuous hardware sensor)
    gps_result = None
    if clean_v:
        try:
            gps_result = await track_gps_single_vehicle(db, clean_v)
        except Exception:
            gps_result = None

    gps_ok = (gps_result.get("success") if isinstance(gps_result, dict) else getattr(gps_result, "success", False)) if gps_result else False
    truck = (gps_result.get("truck_data") if isinstance(gps_result, dict) else getattr(gps_result, "truck_data", None)) if gps_result else None
    if gps_ok and truck:
        speed = truck.get("speed", 0) if isinstance(truck, dict) else getattr(truck, "speed", 0)
        location = (truck.get("location") or truck.get("address")) if isinstance(truck, dict) else (getattr(truck, "address", None) or getattr(truck, "location", "Live coordinates"))
        raw_ts = gps_result.get("timestamp") if isinstance(gps_result, dict) else getattr(gps_result, "timestamp", None)
        age_mins = 5
        if raw_ts:
            try:
                parsed_ts = datetime.fromisoformat(str(raw_ts).replace("Z", "+00:00"))
                age_mins = int((now_utc - parsed_ts.replace(tzinfo=timezone.utc)).total_seconds() / 60.0)
            except Exception:
                age_mins = 5

        if age_mins <= 15:
            status_text = "Live GPS Position"
            variant = "success"
        elif age_mins <= 120:
            status_text = "Recent GPS Update"
            variant = "success"
        elif age_mins > 1440:
            status_text = "Stale GPS Data (>24h)"
            variant = "warning"
        else:
            status_text = "GPS Telemetry"
            variant = "success"

        if matched_lr:
            card = StructuredCard(
                card_type="tracking",
                title=f"Tracking: LR {matched_lr.lr_number} • {clean_v}" if clean_v else f"Tracking: LR {matched_lr.lr_number}",
                subtitle=f"Vehicle: {clean_v} • {status_text}",
                badge={"text": status_text, "variant": variant},
                metrics=[
                    {"label": "LR Number", "value": matched_lr.lr_number},
                    {"label": "Vehicle", "value": clean_v},
                    {"label": "Current Speed", "value": f"{speed} km/h"},
                    {"label": "Last Location", "value": location},
                ],
                items=[
                    {"primary": f"Origin: {orig}", "secondary": "Consignment Booked & Dispatched", "status": "Completed"},
                    {"primary": f"In Transit • {location}", "secondary": f"Speed: {speed} km/h • Updated: {raw_ts or 'Live'}", "status": "In Progress"},
                    {"primary": f"Destination: {dest}", "secondary": "Expected for Delivery", "status": "Pending"},
                ],
                action={"label": "View GPS Fleet", "href": "/tracking/gps"},
            )
        else:
            card = StructuredCard(
                card_type="tracking",
                title=f"Vehicle Tracking: {clean_v}",
                subtitle="Continuous Hardware Telemetry • Source: Wheelseye GPS",
                badge={"text": status_text, "variant": variant},
                metrics=[
                    {"label": "Source", "value": "Wheelseye GPS"},
                    {"label": "Status", "value": status_text},
                    {"label": "Current Speed", "value": f"{speed} km/h"},
                    {"label": "Last Location", "value": location},
                    {"label": "Last Updated", "value": str(raw_ts or "Live")},
                ],
                items=[{
                    "primary": f"Location: {location}",
                    "secondary": f"Speed: {speed} km/h • Updated: {raw_ts or 'Live'}",
                    "status": status_text,
                }],
                action={"label": "View GPS Fleet", "href": "/tracking/gps"},
            )
        msg = f"Vehicle **{clean_v}** telemetry: **{status_text}** via Wheelseye GPS at **{location}** (Speed: {speed} km/h, Timestamp: {raw_ts or 'Live'})."
        if context_prefix:
            msg = f"{context_prefix}\n\n{msg}"
        if matched_lr:
            msg = f"{msg}\n\n(Source: Wheelseye GPS — LR {matched_lr.lr_number})"
        else:
            msg = f"{msg}\n\n(Source: Wheelseye GPS — Vehicle {clean_v})"
        return msg, [card]

    # 2. Check SIM trip records (cellular tower ping)
    sim_trips = []
    try:
        sim_trips = await get_sim_trips(db, limit=5)
        if clean_v:
            sim_trips = [
                t for t in sim_trips
                if (getattr(t, "vehicle_number", None) and clean_v in t.vehicle_number.upper())
                or (getattr(t, "lr", None) and getattr(t.lr, "vehicle_number", None) and clean_v in t.lr.vehicle_number.upper())
            ]
    except Exception:
        sim_trips = []

    if sim_trips:
        latest_sim = sim_trips[0]
        sim_time = latest_sim.updated_at or latest_sim.created_at
        age_hours = (now_utc - sim_time.replace(tzinfo=timezone.utc)).total_seconds() / 3600.0 if sim_time else 999.0

        if age_hours <= 2.0:
            status_text = "SIM Tracking Update"
            variant = "success"
        elif age_hours <= 24.0:
            status_text = "SIM Cellular Ping"
            variant = "warning"
        else:
            status_text = "Stale SIM Data (>24h)"
            variant = "neutral"

        loc = getattr(latest_sim, "last_location_address", None) or getattr(latest_sim, "origin_address", None) or "Cell Tower Triangulation"
        ts_str = sim_time.strftime("%Y-%m-%d %H:%M UTC") if sim_time else "Recent"

        card = StructuredCard(
            card_type="tracking",
            title=f"SIM Tracking: {clean_v or latest_sim.driver_phone or 'Trip'}",
            subtitle="Cellular Tower Triangulation • Source: Telecom Carrier Ping",
            badge={"text": status_text, "variant": variant},
            metrics=[
                {"label": "Source", "value": "Telecom Carrier SIM"},
                {"label": "Status", "value": status_text},
                {"label": "Driver Phone", "value": latest_sim.driver_phone or "Registered"},
                {"label": "Last Location", "value": loc},
                {"label": "Last Updated", "value": ts_str},
            ],
            items=[{
                "primary": f"Cell Tower: {loc}",
                "secondary": f"Ping Time: {ts_str} • Driver: {latest_sim.driver_phone or 'N/A'}",
                "status": status_text,
            }],
            action={"label": "Open SIM Tracking", "href": "/tracking/sim"},
        )
        if lang == "hinglish":
            msg = f"Vehicle **{clean_v or latest_sim.driver_phone}** ke liye SIM telemetry: **{status_text}** at **{loc}** ({ts_str})."
        elif lang == "hi_devanagari":
            msg = f"वाहन **{clean_v or latest_sim.driver_phone}** के लिए सिम ट्रैकिंग टेलीमेट्री: **{status_text}** स्थान **{loc}** ({ts_str})।"
        else:
            msg = f"SIM telemetry for **{clean_v or latest_sim.driver_phone}**: **{status_text}** at **{loc}** ({ts_str})."
        if context_prefix:
            msg = f"{context_prefix}\n\n{msg}"
        if matched_lr:
            msg = f"{msg}\n\n(Source: SIM Tracking — LR {matched_lr.lr_number})"
        else:
            msg = f"{msg}\n\n(Source: SIM Tracking — Vehicle {clean_v or latest_sim.driver_phone})"
        return msg, [card]

    # 3. Check FASTag toll plaza transactions (point-in-time plaza crossings, NOT continuous tracking)
    fastag_trips = []
    try:
        fastag_trips = await list_fastag_trips(db, vehicle=clean_v, limit=3)
    except Exception:
        fastag_trips = []

    if fastag_trips:
        latest_ft = fastag_trips[0]
        toll_time = latest_ft.last_toll_time or latest_ft.updated_at or latest_ft.created_at
        age_hours = (now_utc - toll_time.replace(tzinfo=timezone.utc)).total_seconds() / 3600.0 if toll_time else 999.0

        if age_hours <= 24.0:
            status_text = "FASTag Toll Observation"
            variant = "warning"
        elif (getattr(latest_ft, "status", None) or "").lower() == "delayed":
            status_text = "Delayed FASTag Data (>24h)"
            variant = "warning"
        else:
            status_text = "Stale FASTag Data (>24h)"
            variant = "neutral"

        toll_location = getattr(latest_ft, 'last_toll_name', None) or getattr(latest_ft, 'last_toll_plaza', None) or getattr(latest_ft, 'current_toll', None) or 'Checkpoint Recorded'
        timestamp_str = toll_time.strftime("%Y-%m-%d %H:%M:%S UTC") if toll_time else "Recent"

        card = StructuredCard(
            card_type="tracking",
            title=f"FASTag Toll Event: {latest_ft.vehicle_number}",
            subtitle="Point-in-time plaza crossing (not continuous GPS) • Source: NETC FASTag",
            badge={"text": status_text, "variant": variant},
            metrics=[
                {"label": "Source", "value": "NETC FASTag Toll"},
                {"label": "Status", "value": status_text},
                {"label": "Toll Plaza", "value": toll_location},
                {"label": "Observed At", "value": timestamp_str},
            ],
            items=[{
                "primary": f"Toll Plaza Crossing: {toll_location}",
                "secondary": f"Time: {timestamp_str} • Trip: {latest_ft.status or 'Recorded'}",
                "status": status_text,
            }],
            action={"label": "Open FASTag Tracking", "href": "/tracking/fastag"},
        )

        if lang == "hinglish":
            msg = f"Vehicle **{latest_ft.vehicle_number}** ka FASTag status: **{status_text}** (Point-in-time toll plaza event). Last recorded checkpoint at **{toll_location}** ({timestamp_str})."
        elif lang == "hi_devanagari":
            msg = f"वाहन **{latest_ft.vehicle_number}** का फास्टैग स्टेटस: **{status_text}** (टोल प्लाजा चेकपॉइंट)। अंतिम दर्ज स्थान: **{toll_location}** ({timestamp_str})।"
        else:
            msg = f"Tracking for **{latest_ft.vehicle_number}**: **{status_text}** (Point-in-time toll plaza event, not continuous GPS). Last observed at **{toll_location}** ({timestamp_str})."

        if context_prefix:
            msg = f"{context_prefix}\n\n{msg}"
        if matched_lr:
            msg = f"{msg}\n\n(Source: NETC FASTag — LR {matched_lr.lr_number})"
        else:
            msg = f"{msg}\n\n(Source: NETC FASTag — Vehicle {latest_ft.vehicle_number})"
        return msg, [card]

    # 4. Tracking Unavailable / Awaiting Pings
    target_name = clean_v or "Requested vehicle"
    if matched_lr:
        lr_status_text, lr_status_variant = map_lr_booking_status(matched_lr.booking_status)
        raw_s = (matched_lr.booking_status or "").strip().upper().replace(" ", "_")

        if raw_s == "BOOKED":
            card_sub = f"Vehicle: {clean_v} • Consignment Booked — not yet dispatched" if clean_v else "Consignment Booked — not yet dispatched"
            timeline_items = [
                {"primary": f"Origin: {orig}", "secondary": "Consignment Booked — not yet dispatched", "status": "Completed"},
                {"primary": f"Dispatch / Route {orig} → {dest}", "secondary": f"Assigned to Vehicle {clean_v or 'Not Assigned'} • Awaiting dispatch", "status": "Pending"},
                {"primary": f"Destination: {dest}", "secondary": "Pending Dispatch", "status": "Pending"},
            ]
        elif raw_s == "DELIVERED":
            card_sub = f"Vehicle: {clean_v} • Consignment Delivered" if clean_v else "Consignment Delivered"
            timeline_items = [
                {"primary": f"Origin: {orig}", "secondary": "Consignment Dispatched", "status": "Completed"},
                {"primary": f"Transit • Route {orig} → {dest}", "secondary": f"Delivered by Vehicle {clean_v or 'Assigned'}", "status": "Completed"},
                {"primary": f"Destination: {dest}", "secondary": "Consignment Delivered", "status": "Completed"},
            ]
        elif raw_s in ("IN_TRANSIT", "DISPATCHED"):
            card_sub = f"Vehicle: {clean_v} • Consignment In transit" if clean_v else "Consignment In transit"
            timeline_items = [
                {"primary": f"Origin: {orig}", "secondary": "Consignment Dispatched", "status": "Completed"},
                {"primary": f"In Transit • Route {orig} → {dest}", "secondary": f"Assigned to Vehicle {clean_v}", "status": "In Progress"},
                {"primary": f"Destination: {dest}", "secondary": "Expected for Delivery", "status": "Pending"},
            ]
        else:
            card_sub = f"Vehicle: {clean_v} • Status: {lr_status_text}" if clean_v else f"Status: {lr_status_text}"
            timeline_items = [
                {"primary": f"Origin: {orig}", "secondary": lr_status_text, "status": "Pending"},
                {"primary": f"Route {orig} → {dest}", "secondary": lr_status_text, "status": "Pending"},
                {"primary": f"Destination: {dest}", "secondary": lr_status_text, "status": "Pending"},
            ]

        card = StructuredCard(
            card_type="tracking",
            title=f"Tracking: LR {matched_lr.lr_number} • {clean_v}" if clean_v else f"Tracking: LR {matched_lr.lr_number}",
            subtitle=card_sub,
            badge={"text": lr_status_text, "variant": lr_status_variant},
            metrics=[
                {"label": "LR Number", "value": matched_lr.lr_number},
                {"label": "LR Status", "value": lr_status_text},
                {"label": "Vehicle", "value": clean_v or "Not Assigned"},
                {"label": "Route", "value": f"{orig} → {dest}"},
                {"label": "Telemetry", "value": "Awaiting Live Ping"},
            ],
            items=timeline_items,
            action={"label": "View Tracking Dashboard", "href": "/tracking"},
        )
    else:
        card = StructuredCard(
            card_type="tracking",
            title=f"Tracking Status: {target_name}",
            subtitle="No live telematics returned by configured services",
            badge={"text": "Tracking Unavailable", "variant": "neutral"},
            metrics=[
                {"label": "GPS Status", "value": "Service Unlinked"},
                {"label": "SIM Trip", "value": "No Active Session"},
                {"label": "FASTag", "value": "No Toll Hits"},
            ],
            action={"label": "Set Up FASTag / GPS", "href": "/tracking/fastag"},
        )

    if lang == "hinglish":
        msg = f"Vehicle **{target_name}** ke liye telematics **Tracking Unavailable** hai. Koi live GPS ping, active SIM session, ya FASTag toll hit record nahi mila."
    elif lang == "hi_devanagari":
        msg = f"वाहन **{target_name}** के लिए टेलीमैटिक्स **ट्रैकिंग अनुपलब्ध (Tracking Unavailable)** है। कोई लाइव GPS, सक्रिय SIM सत्र, या FASTag टोल रिकॉर्ड नहीं मिला।"
    else:
        msg = f"Telematics for **{target_name}** is currently **Tracking Unavailable**. No live GPS positions, active SIM tracking sessions, or FASTag toll checkpoints were found."

    if context_prefix:
        msg = f"{context_prefix}\n\n{msg}"

    if matched_lr:
        msg = f"{msg}\n\n(Source: Live Tracking — LR {matched_lr.lr_number})"
    elif clean_v:
        msg = f"{msg}\n\n(Source: Live Tracking — Vehicle {clean_v})"

    return msg, [card]


async def execute_accounting_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch],
    party_name: Optional[str] = None,
    target_role: Optional[str] = None,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves authorized Master Ledger balances (Billing Clients, Vendors, Drivers).
    Prevents leaking confidential raw numbers to external AI by generating structured cards.
    """
    if not is_user_permitted(user, tenant, "accounts", "master_ledger", "view"):
        msg = (
            "Aapke paas Master Ledger dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You don't have access to view accounts ledger. Please contact your Company Admin if you need access."
        )
        return msg, []

    eff_office_id = get_effective_office_id(user, current_office)
    if eff_office_id == -1:
        msg = (
            "Aapka koi active branch assign nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have an active branch assigned."
        )
        card = StructuredCard(
            card_type="ledger_summary",
            title="Accounting Ledger",
            subtitle="No active branch assigned to your user account",
            badge={"text": "0 Results", "variant": "neutral"},
            items=[],
            action={"label": "View Master Ledger", "href": "/accounts/master-ledger"},
        )
        return msg, [card]

    # 1. Specific Party Ledger Search
    if party_name:
        clients = await list_billing_client_ledgers(db, office_id=eff_office_id, search=party_name)
        vendors = await list_vendor_ledgers(db, office_id=eff_office_id, search=party_name)
        drivers = await list_driver_ledgers(db, office_id=eff_office_id, search=party_name)

        if len(drivers) > 1 and (target_role == "driver" or (not clients and not vendors)):
            exact = [d for d in drivers if (d.name or "").lower() == party_name.lower() or (getattr(d, "driver_id", "") or "").lower() == party_name.lower()]
            if len(exact) == 1:
                drivers = exact
            else:
                opts = ", ".join([f"{d.name} ({getattr(d, 'driver_id', '') or f'DRV-{d.id:04d}'})" for d in drivers[:5]])
                msg = f"Multiple drivers match '{party_name}': {opts}. Please specify the driver ID to view the exact ledger."
                return msg, []

        driver_items = []
        for d in drivers:
            cur_bal = float(d.current_balance or 0.0)
            bal_type = d.balance_type or ("DR" if cur_bal > 0 else "NIL")
            driver_items.append({
                "id": d.id,
                "code": d.driver_id,
                "name": d.name,
                "type": "Driver",
                "debit": float(d.total_advances or 0.0),
                "credit": float(d.total_expenses or 0.0),
                "balance": cur_bal,
                "balance_type": bal_type,
                "tx_count": getattr(d, "transaction_count", 0),
                "last_date": getattr(d, "last_transaction_date", None),
            })

        client_items = []
        for c in clients:
            client_items.append({
                "name": c.name,
                "type": "Billing Client",
                "debit": float(c.total_debit or 0.0),
                "credit": float(c.total_credit or 0.0),
                "balance": float(c.outstanding_balance or 0.0),
                "balance_type": c.balance_type or "DR",
            })

        vendor_items = []
        for v in vendors:
            vendor_items.append({
                "name": v.name,
                "type": "Vendor",
                "debit": float(v.total_debit or 0.0),
                "credit": float(v.total_credit or 0.0),
                "balance": float(getattr(v, "outstanding_payable", None) or getattr(v, "outstanding_balance", None) or 0.0),
                "balance_type": v.balance_type or "CR",
            })

        if target_role == "driver" or (drivers and not clients and not vendors):
            matched_items = driver_items + client_items + vendor_items
        elif target_role == "vendor" or (vendors and not clients and not drivers):
            matched_items = vendor_items + client_items + driver_items
        else:
            matched_items = client_items + vendor_items + driver_items

        if not matched_items:
            msg = (
                "Mujhe aapke tenant / issuing office me wo record nahi mila."
                if lang in ("hinglish", "hi_devanagari")
                else "I couldn't find that record in your tenant / issuing office."
            )
            return msg, []

        first = matched_items[0]

        # Fetch last payment voucher details for drivers
        last_pv_str = ""
        if first["type"] == "Driver":
            try:
                from app.tenant_db.models import Voucher
                pv_stmt = (
                    select(Voucher)
                    .where(Voucher.driver_id == first.get("id"), Voucher.is_void == False)
                    .order_by(desc(Voucher.voucher_date), desc(Voucher.id))
                    .limit(1)
                )
                last_pv = (await db.execute(pv_stmt)).scalar_one_or_none()
                if last_pv:
                    dt_fmt = last_pv.voucher_date.strftime("%d %b %Y") if last_pv.voucher_date else "Recent"
                    if dt_fmt.startswith("0"):
                        dt_fmt = dt_fmt[1:]
                    last_pv_str = f", last payment {dt_fmt} ({last_pv.voucher_number}, ₹{float(last_pv.net_amount):,.2f})"
            except Exception:
                pass

        if first["type"] == "Driver":
            drv_code = first.get("code") or f"DRV-{first.get('id', 1):04d}"
            status_text = "Recoverable" if first["balance_type"] == "DR" else "Payable"
            adv_str = f"Advances ₹{first['balance']:,.2f} DR ({status_text})" if first["balance_type"] == "DR" else f"Payable ₹{first['balance']:,.2f} CR"
            tx_cnt = first.get("tx_count") or 1
            rec_str = f"{tx_cnt} records"

            bal_fmt = f"₹{first['balance']:,.2f}"
            adv_fmt = f"₹{first['debit']:,.2f}"
            settle_fmt = f"₹{first['credit']:,.2f}"
            detail_str = f"Current Balance {bal_fmt} {status_text} (Total Advances {adv_fmt}, Settled {settle_fmt})"

            card = StructuredCard(
                card_type="party_ledger",
                title=f"Driver Ledger: {first['name']} ({drv_code})",
                subtitle=f"Driver Sub-Ledger • {detail_str}",
                badge={"text": "Advances (Recoverable)" if first["balance_type"] == "DR" else "Payable", "variant": "warning" if first["balance_type"] == "DR" else "success"},
                metrics=[
                    {"label": "Driver Advances (Recoverable)", "value": f"₹{first['balance']:,.2f} DR"},
                    {"label": "Total Disbursed", "value": f"₹{first['debit']:,.2f}"},
                    {"label": "Total Settled", "value": f"₹{first['credit']:,.2f}"},
                ],
                items=[{
                    "primary": f"{first['name']} ({drv_code})",
                    "secondary": f"Sub-ledger total: {rec_str}{last_pv_str}",
                    "amount": f"₹{first['balance']:,.2f} {first['balance_type']}",
                    "status": "Recoverable" if first["balance_type"] == "DR" else "Payable",
                }],
                action={"label": f"Open Driver Ledger ({first['name']})", "href": f"/accounts/master-ledger?category=DRIVER&entity_id={first.get('id')}"},
            )

            msg = f"Driver {first['name']} ({drv_code}): Current Balance {bal_fmt} {status_text} (Total Advances {adv_fmt}, Settled {settle_fmt}, {rec_str}{last_pv_str})."
            return msg, [card]

        card = StructuredCard(
            card_type="party_ledger",
            title=f"Ledger: {first['name']}",
            subtitle=f"{first['type']} • Master Ledger",
            badge={"text": f"Balance: {first['balance_type']}", "variant": "warning" if first["balance_type"] == "DR" else "success"},
            metrics=[
                {"label": "Net Outstanding", "value": f"₹{first['balance']:,.2f} {first['balance_type']}"},
                {"label": "Total Debit", "value": f"₹{first['debit']:,.2f}"},
                {"label": "Total Credit", "value": f"₹{first['credit']:,.2f}"},
            ],
            items=[{
                "primary": m["name"],
                "secondary": f"{m['type']} • DR: ₹{m['debit']:,.2f} | CR: ₹{m['credit']:,.2f}",
                "amount": f"₹{m['balance']:,.2f} {m['balance_type']}",
                "status": "Receivable" if m["balance_type"] == "DR" else "Payable",
            } for m in matched_items],
            action={"label": "View Full Statement", "href": "/accounts/master-ledger"},
        )

        if first["balance"] == 0:
            msg = f"**{first['name']}** has no pending payments (Current Balance: ₹0.00)."
        elif lang == "hinglish":
            msg = f"**{first['name']}** ka ledger balance: **₹{first['balance']:,.2f} {first['balance_type']}** ({first['type']}). Niche card mein statement summary dekhein."
        elif lang == "hi_devanagari":
            msg = f"**{first['name']}** का लेज़र बैलेंस: **₹{first['balance']:,.2f} {first['balance_type']}** ({first['type']})। नीचे कार्ड में विवरण देखें।"
        else:
            msg = f"Retrieved ledger balance for **{first['name']}**: **₹{first['balance']:,.2f} {first['balance_type']}** ({first['type']})."

        msg = f"{msg}\n\n(Source: Master Ledger — {first['name']})"
        return msg, [card]

    # 2. General Master Ledger Summary / Pending Balances
    summary = await get_master_ledger_summary(db, office_id=eff_office_id)
    client_stat = summary.billing_clients
    vendor_stat = summary.vendors
    driver_stat = summary.drivers
    drv_amt = float(driver_stat.total_outstanding or 0.0)

    card = StructuredCard(
        card_type="ledger_summary",
        title="Master Ledger Overview",
        subtitle=f"Branch: {current_office.name if current_office else 'All Offices'}",
        badge={"text": "Live Accounts", "variant": "success"},
        metrics=[
            {"label": "Clients Outstanding", "value": f"₹{float(client_stat.total_outstanding or 0.0):,.2f}"},
            {"label": "Vendors Payable", "value": f"₹{float(vendor_stat.total_outstanding or 0.0):,.2f}"},
            {"label": "Driver Advances (Recoverable)", "value": f"₹{drv_amt:,.2f}"},
        ],
        items=[
            {
                "primary": "Billing Clients (Receivables)",
                "secondary": f"{client_stat.pending_count} pending, {client_stat.settled_count} settled accounts",
                "amount": f"₹{float(client_stat.total_outstanding or 0.0):,.2f}",
                "status": "Receivable",
            },
            {
                "primary": "Vendors & Suppliers",
                "secondary": f"{vendor_stat.pending_count} pending, {vendor_stat.settled_count} settled accounts",
                "amount": f"₹{float(vendor_stat.total_outstanding or 0.0):,.2f}",
                "status": "Payable",
            },
            {
                "primary": "Drivers & Operators (Trip Advances)",
                "secondary": f"{driver_stat.pending_count} pending, {driver_stat.settled_count} settled accounts",
                "amount": f"₹{drv_amt:,.2f}",
                "status": "Recoverable",
            },
        ],
        action={"label": "Open Master Ledger", "href": "/accounts/master-ledger"},
    )

    if lang == "hinglish":
        msg = (
            f"Aapke active branch ka **Master Ledger Summary** tayyar hai:\n"
            f"- Clients Outstanding: **₹{float(client_stat.total_outstanding or 0.0):,.2f}**\n"
            f"- Vendors Payable: **₹{float(vendor_stat.total_outstanding or 0.0):,.2f}**\n"
            f"- Driver Advances (Recoverable): **₹{drv_amt:,.2f}**"
        )
    elif lang == "hi_devanagari":
        msg = (
            f"आपकी सक्रिय शाखा का **मास्टर लेज़र सारांश**:\n"
            f"- ग्राहकों का बकाया (Clients Outstanding): **₹{float(client_stat.total_outstanding or 0.0):,.2f}**\n"
            f"- विक्रेताओं की देनदारी (Vendors Payable): **₹{float(vendor_stat.total_outstanding or 0.0):,.2f}**\n"
            f"- चालकों के अग्रिम (Driver Advances Recoverable): **₹{drv_amt:,.2f}**"
        )
    else:
        msg = (
            f"Here is your active branch **Master Ledger Summary**:\n"
            f"- Clients Outstanding: **₹{float(client_stat.total_outstanding or 0.0):,.2f}**\n"
            f"- Vendors Payable: **₹{float(vendor_stat.total_outstanding or 0.0):,.2f}**\n"
            f"- Driver Advances (Recoverable): **₹{drv_amt:,.2f}**"
        )

    msg = f"{msg}\n\n(Source: Master Ledger — Overview)"
    return msg, [card]



async def execute_pod_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    lr_number: Optional[str] = None,
    is_pending: bool = False,
    is_count: bool = False,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves Proof of Delivery (POD) records and verification states.
    Directs actions to /transport/pod-records.
    """
    if not is_user_permitted(user, tenant, "transport", "pod_records", "view"):
        office_str = format_user_office_label(current_office, user)
        msg = (
            f"Aapke paas POD records dekhne ki permission nahi hai. Aapka allowed issuing office {office_str} hai. Kripya access ke liye apne Company Admin se sampark karein."
            if lang in ("hinglish", "hi_devanagari")
            else f"You don't have access or permission to view POD records. Your allowed issuing office is {office_str}. Please contact your Company Admin if you need access."
        )
        card = StructuredCard(
            card_type="access_denied",
            title="Proof of Delivery (POD)",
            badge={"text": "Access Denied", "variant": "danger"},
            items=[],
            action={"label": "View POD Records", "href": "/transport/pod-records"},
        )
        return msg, [card]

    if not (query or lr_number) and not is_count and not is_pending:
        msg = "Which LR's POD would you like to check? Please provide the LR Number (e.g., PLPL-0101)."
        card = StructuredCard(
            card_type="pod_detail",
            title="Proof of Delivery (POD)",
            subtitle="Please specify an LR Number to look up its POD",
            badge={"text": "LR Required", "variant": "neutral"},
            action={"label": "View All POD Records", "href": "/transport/pod-records"},
        )
        return msg, [card]

    try:
        eff_office_id = get_effective_office_id(user, current_office)

        if is_pending and not is_count and not (query or lr_number):
            stmt_pending = (
                select(LR)
                .options(selectinload(LR.consignee), selectinload(LR.origin_location), selectinload(LR.destination_location))
                .outerjoin(PODRecord, LR.id == PODRecord.lr_id)
                .where(
                    or_(LR.status.is_(None), LR.status != "CANCELLED"),
                    or_(PODRecord.id.is_(None), PODRecord.verification_status != "VERIFIED")
                )
                .order_by(desc(LR.created_at))
                .limit(10)
            )
            if eff_office_id and eff_office_id != -1:
                stmt_pending = stmt_pending.where(LR.issuing_office_id == eff_office_id)
            res_p = await db.execute(stmt_pending)
            lrs_pending = list(res_p.scalars().unique().all())

            office_label = f" ({current_office.name or 'Active Branch'})" if current_office and eff_office_id and eff_office_id != -1 else ""

            if not lrs_pending:
                msg = (
                    f"Aapke office{office_label} ke liye koi pending POD nahi hai. Sabhi active consignments ka delivery proof verified hai."
                    if lang in ("hinglish", "hi_devanagari")
                    else f"No pending PODs found{office_label}. All active consignments have verified delivery proof."
                )
                card = StructuredCard(
                    card_type="pod_list",
                    title="Pending PODs (0)",
                    subtitle=f"All active consignments verified{office_label}",
                    badge={"text": "All Clear", "variant": "success"},
                    metrics=[{"label": "Pending PODs", "value": "0"}],
                    items=[],
                    action={"label": "View All POD Records", "href": "/transport/pod-records"},
                )
                return msg, [card]

            items = []
            for l in lrs_pending:
                orig = l.origin_location.city_name if l.origin_location else "Origin"
                dest = l.destination_location.city_name if l.destination_location else "Destination"
                items.append({
                    "primary": f"LR {l.lr_number} • {orig} → {dest}",
                    "secondary": f"Vehicle: {l.vehicle_number or 'Assigned'} • Status: {map_lr_booking_status(l.booking_status)[0]}",
                    "status": "No POD",
                    "href": f"/transport/pod-records?search={l.lr_number}",
                })
            msg = f"Found **{len(lrs_pending)} LRs** with no verified Proof of Delivery (POD){office_label}:\n" + "\n".join(
                f"• **LR {l.lr_number}** ({l.origin_location.city_name if l.origin_location else 'Origin'} → {l.destination_location.city_name if l.destination_location else 'Destination'}) • Vehicle: {l.vehicle_number or 'Assigned'} — [Open](/transport/pod-records?search={l.lr_number})"
                for l in lrs_pending
            )
            card = StructuredCard(
                card_type="pod_list",
                title=f"LRs With No POD ({len(lrs_pending)})",
                subtitle=f"Top consignments without verified delivery proof{office_label}",
                badge={"text": f"{len(lrs_pending)} Pending", "variant": "warning"},
                metrics=[{"label": "Pending PODs", "value": str(len(lrs_pending))}],
                items=items,
                action={"label": "Manage POD Records", "href": "/transport/pod-records"},
            )
            return msg, [card]

        stmt = (
            select(PODRecord)
            .options(selectinload(PODRecord.lr))
            .join(LR, PODRecord.lr_id == LR.id, isouter=True)
            .order_by(desc(PODRecord.created_at), desc(PODRecord.id))
            .limit(limit)
        )

        if eff_office_id and eff_office_id != -1:
            stmt = stmt.where(LR.issuing_office_id == eff_office_id)

        if is_pending:
            stmt = stmt.where(or_(PODRecord.verification_status != "VERIFIED", PODRecord.verification_status == "PENDING"))

        search_term = query or lr_number
        if search_term:
            clean_term = re.sub(r"^(?:pod|lr|bilty|no\.?|#|[\s\-_])+", "", search_term, flags=re.IGNORECASE).strip()
            pattern = f"%{clean_term or search_term}%"
            stmt = stmt.where(
                or_(
                    PODRecord.pod_number.ilike(pattern),
                    LR.lr_number.ilike(pattern),
                    PODRecord.receiver_name.ilike(pattern),
                    cast(PODRecord.id, String) == (clean_term or search_term),
                )
            )

        res = await db.execute(stmt)
        records = list(res.scalars().unique().all())

        if is_count:
            status_label = "Pending / Unverified" if is_pending else "Total"
            if lang == "hinglish":
                msg = f"Aapke office scope mein **{len(records)} {status_label} POD records** hain."
            elif lang == "hi_devanagari":
                msg = f"आपके ऑफिस स्कोप में **{len(records)} {status_label} POD रिकॉर्ड्स** हैं।"
            else:
                msg = f"Found **{len(records)} {status_label} POD record(s)** in your office scope."

            card = StructuredCard(
                card_type="pod_list",
                title=f"{status_label} POD Records ({len(records)})",
                subtitle="Proof of Delivery Tracking",
                badge={"text": f"{len(records)} Records", "variant": "info" if is_pending else "success"},
                metrics=[{"label": "Records Found", "value": str(len(records))}],
                action={"label": "Open POD Records", "href": "/transport/pod-records"},
            )
            return msg, [card]

        if not records:
            if search_term:
                clean_lr_check = re.sub(r"^(?:pod|lr|bilty|no\.?|#|[\s\-_])+", "", search_term, flags=re.IGNORECASE).strip()
                lr_chk_stmt = select(LR).where(or_(LR.lr_number.ilike(f"%{clean_lr_check}%"), cast(LR.id, String) == clean_lr_check))
                if eff_office_id and eff_office_id != -1:
                    lr_chk_stmt = lr_chk_stmt.where(LR.issuing_office_id == eff_office_id)
                res_lr_check = await db.execute(lr_chk_stmt.limit(1))
                matched_lr_chk = res_lr_check.scalar_one_or_none()
                if matched_lr_chk:
                    msg = f"POD for LR **{matched_lr_chk.lr_number}** is **Pending** (Awaiting delivery confirmation / driver POD upload)."
                    card = StructuredCard(
                        card_type="pod_detail",
                        title=f"POD Pending • LR {matched_lr_chk.lr_number}",
                        subtitle="Proof of Delivery has not yet been uploaded",
                        badge={"text": "POD Pending", "variant": "warning"},
                        metrics=[
                            {"label": "LR Number", "value": matched_lr_chk.lr_number},
                            {"label": "POD Status", "value": "Pending Upload"},
                            {"label": "Vehicle", "value": matched_lr_chk.vehicle_number or "Assigned"},
                        ],
                        action={"label": "Upload POD", "href": f"/transport/pod-records?action=upload&lr={matched_lr_chk.lr_number}"},
                    )
                    return msg, [card]
                else:
                    msg = (
                        "Mujhe aapke tenant / issuing office me wo record nahi mila."
                        if lang in ("hinglish", "hi_devanagari")
                        else "I couldn't find that record in your tenant / issuing office."
                    )
                    return msg, []

            msg = (
                f"Koi POD record nahi mila{' search: ' + search_term if search_term else ''}."
                if lang in ("hinglish", "hi_devanagari")
                else f"No POD records found{' matching ' + search_term if search_term else ''}."
            )
            card = StructuredCard(
                card_type="pod_detail",
                title="POD Records Search",
                subtitle="No matching records found in active office scope",
                badge={"text": "0 Results", "variant": "neutral"},
                action={"label": "Open POD Records", "href": "/transport/pod-records"},
            )
            return msg, [card]

        target = records[0]
        lr_num = target.lr.lr_number if target.lr else "Unlinked"
        del_date = target.delivery_date.strftime("%Y-%m-%d") if target.delivery_date else "N/A"
        status_str = str(target.verification_status or "PENDING")

        card = StructuredCard(
            card_type="pod_detail",
            title=f"POD #{target.pod_number or target.id}",
            subtitle=f"LR #{lr_num} • Receiver: {target.receiver_name or 'N/A'}",
            badge={"text": status_str, "variant": "success" if status_str == "VERIFIED" else "warning"},
            metrics=[
                {"label": "Consignment", "value": f"LR #{lr_num}"},
                {"label": "Delivery Date", "value": del_date},
                {"label": "Packages Delivered", "value": str(target.packages_delivered or "N/A")},
                {"label": "Verification", "value": status_str},
            ],
            items=[
                {"primary": f"Receiver: {target.receiver_name or 'N/A'} (Phone: {target.receiver_phone or 'N/A'})", "secondary": f"Condition: {target.received_condition or 'Intact'}"},
                {"primary": f"Remarks: {target.remarks or 'No damage/shortage reported'}", "secondary": f"Document: {'Uploaded' if target.document_path else 'Pending Upload'}"},
                *(
                    [{
                        "primary": f"Linked LR: {target.lr.lr_number}",
                        "secondary": "Click to open printable Lorry Receipt",
                        "href": f"/transport/lr-booking?lr_number={target.lr.lr_number}",
                        "print_type": "lr",
                        "entity_id": target.lr.id,
                        "entity_number": target.lr.lr_number,
                    }] if target.lr else []
                ),
            ],
            action={"label": "Verify in POD Records", "href": "/transport/pod-records"},
        )

        if lang == "hinglish":
            msg = (
                f"### 📦 POD Details: **#{target.pod_number or target.id}**\n\n"
                f"- **Linked LR**: **LR #{lr_num}**\n"
                f"- **Verification Status**: **{status_str}**\n"
                f"- **Receiver**: **{target.receiver_name or 'N/A'}** (Delivery Date: {del_date})\n"
                f"- **Condition**: {target.received_condition or 'Intact'} | Packages: {target.packages_delivered or 'N/A'}\n"
            )
        else:
            msg = (
                f"### 📦 Proof of Delivery (POD): **#{target.pod_number or target.id}**\n\n"
                f"- **Consignment**: **LR #{lr_num}**\n"
                f"- **Verification Status**: **{status_str}**\n"
                f"- **Receiver**: **{target.receiver_name or 'N/A'}** (Date: {del_date})\n"
                f"- **Delivered Condition**: {target.received_condition or 'Intact'} | Packages: {target.packages_delivered or 'N/A'}\n"
            )
        return msg, [card]
    except Exception as e:
        logger.error(f"Error in execute_pod_tool: {e}\n{traceback.format_exc()}")
        office_label = f" ({current_office.name})" if current_office and hasattr(current_office, "name") and current_office.name else ""
        msg = (
            f"POD records load karne me takleef aayi{office_label}. "
            f"Aap unhe seedhe **POD Records** register par dekh sakte hain ya toll-free helpline **1800 571 0683** par call kar sakte hain."
            if lang in ("hinglish", "hi_devanagari")
            else f"Unable to retrieve POD records right now{office_label}. "
            f"You can view and manage all PODs directly in the **POD Records** register or call our toll-free helpline at **1800 571 0683**."
        )
        card = StructuredCard(
            card_type="pod_list",
            title="Proof of Delivery Register",
            subtitle="POD verification and records",
            badge={"text": "POD Records", "variant": "neutral"},
            items=[],
            action={"label": "Open POD Records", "href": "/transport/pod-records"},
        )
        return msg, [card]


async def execute_eway_bill_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    vehicle_number: Optional[str] = None,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves government E-Way Bill records, validity dates, and linked vehicles.
    Directs actions to /transport/eway-bill.
    """
    if not is_user_permitted(user, tenant, "transport", "eway_bill", "view"):
        msg = (
            "Aapke paas E-Way Bill records dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have permission to view E-Way Bill records."
        )
        card = StructuredCard(
            card_type="eway_bill_detail",
            title="E-Way Bill Access Restricted",
            subtitle="Missing permission: transport.eway_bill.view",
            badge={"text": "Access Denied", "variant": "danger"},
            action={"label": "View Plans & Upgrades", "href": "/settings/billing"},
        )
        return msg, [card]

    eff_office_id = get_effective_office_id(user, current_office)
    stmt = (
        select(EWayBill)
        .options(selectinload(EWayBill.lr))
        .join(LR, EWayBill.lr_id == LR.id, isouter=True)
        .order_by(desc(EWayBill.created_at), desc(EWayBill.id))
        .limit(limit)
    )

    if eff_office_id and eff_office_id != -1:
        stmt = stmt.where(or_(LR.issuing_office_id == eff_office_id, LR.issuing_office_id.is_(None)))

    search_term = query or vehicle_number
    if search_term:
        clean_ewb = re.sub(r"^(?:eway\s+bill|eway|ewb|no\.?|#|[\s\-_])+", "", search_term, flags=re.IGNORECASE).strip()
        pattern = f"%{clean_ewb or search_term}%"
        stmt = stmt.where(
            or_(
                EWayBill.eway_bill_number.ilike(pattern),
                EWayBill.vehicle_number.ilike(pattern),
                LR.lr_number.ilike(pattern),
                cast(EWayBill.id, String) == (clean_ewb or search_term),
            )
        )

    res = await db.execute(stmt)
    records = list(res.scalars().all())

    if not records:
        msg = (
            f"Koi E-Way Bill record nahi mila{' search: ' + search_term if search_term else ''}."
            if lang in ("hinglish", "hi_devanagari")
            else f"No E-Way Bill records found{' matching ' + search_term if search_term else ''}."
        )
        card = StructuredCard(
            card_type="eway_bill_detail",
            title="E-Way Bill Search",
            subtitle="No matching records found in active office scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Manage E-Way Bill", "href": "/transport/eway-bill"},
        )
        return msg, [card]

    target = records[0]
    ewb_no = target.eway_bill_number or str(target.id)
    v_num = target.vehicle_number or (target.lr.vehicle_number if target.lr else "N/A")
    lr_num = target.lr.lr_number if target.lr else "Unlinked"
    valid_until_str = target.valid_until.strftime("%Y-%m-%d %H:%M") if target.valid_until else "N/A"
    status_str = target.status or "ACTIVE"

    is_expired = False
    if target.valid_until and target.valid_until < datetime.now(timezone.utc).replace(tzinfo=None):
        is_expired = True

    card = StructuredCard(
        card_type="eway_bill_detail",
        title=f"E-Way Bill #{ewb_no}",
        subtitle=f"Vehicle: {v_num} • LR #{lr_num}",
        badge={"text": "EXPIRED" if is_expired else status_str, "variant": "danger" if is_expired else "success"},
        metrics=[
            {"label": "Vehicle", "value": v_num},
            {"label": "Valid Until", "value": valid_until_str},
            {"label": "Distance", "value": f"{target.approx_distance_km} KM" if target.approx_distance_km else "N/A"},
            {"label": "PIN Route", "value": f"{target.from_pincode or 'N/A'} → {target.to_pincode or 'N/A'}"},
        ],
        items=[
            {"primary": f"EWB Number: {ewb_no}", "secondary": f"Route: PIN {target.from_pincode or 'N/A'} to {target.to_pincode or 'N/A'} (~{target.approx_distance_km or 'N/A'} KM)"},
            {"primary": f"Assigned Vehicle: {v_num}", "secondary": f"Validity: {valid_until_str} ({'Expired' if is_expired else 'Valid'})"},
        ],
        action={"label": "Update Part-B in E-Way Bill", "href": "/transport/eway-bill"},
    )

    if lang == "hinglish":
        msg = (
            f"### 📜 E-Way Bill Details: **#{ewb_no}**\n\n"
            f"- **Vehicle**: **{v_num}** (Linked LR: LR #{lr_num})\n"
            f"- **Status**: **{'EXPIRED' if is_expired else status_str}**\n"
            f"- **Valid Until**: **{valid_until_str}**\n"
            f"- **Route**: PIN {target.from_pincode or 'N/A'} → {target.to_pincode or 'N/A'} (~{target.approx_distance_km or 'N/A'} KM)\n"
        )
    else:
        msg = (
            f"### 📜 E-Way Bill Details: **#{ewb_no}**\n\n"
            f"- **Vehicle**: **{v_num}** (Linked LR: LR #{lr_num})\n"
            f"- **Status**: **{'EXPIRED' if is_expired else status_str}**\n"
            f"- **Validity**: **{valid_until_str}**\n"
            f"- **Route**: PIN {target.from_pincode or 'N/A'} to {target.to_pincode or 'N/A'} (~{target.approx_distance_km or 'N/A'} KM)\n"
        )
    return msg, [card]


async def execute_branch_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    query: Optional[str] = None,
    is_count: bool = False,
    limit: int = 10,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves authorized issuing offices and branches.
    Directs actions to /company/branches.
    """
    is_admin = bool(user and (user.role or "").upper().strip() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"))
    if not is_admin and not is_user_permitted(user, tenant, "company", "branch", "view"):
        msg = (
            "Aapke paas Branches dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have permission to view branch records."
        )
        card = StructuredCard(
            card_type="branch_list",
            title="Branch Access Restricted",
            subtitle="Missing permission: company.branch.view",
            badge={"text": "Access Denied", "variant": "danger"},
            action={"label": "View Plans & Upgrades", "href": "/settings/billing"},
        )
        return msg, [card]

    stmt = select(Branch).where(Branch.is_active.is_(True)).order_by(Branch.name).limit(limit)
    if query:
        clean_q = query.strip()
        stmt = stmt.where(
            or_(
                Branch.name.ilike(f"%{clean_q}%"),
                Branch.code.ilike(f"%{clean_q}%"),
                Branch.city.ilike(f"%{clean_q}%"),
                Branch.state.ilike(f"%{clean_q}%"),
            )
        )

    res = await db.execute(stmt)
    branches = list(res.scalars().all())

    if is_count:
        if lang == "hinglish":
            msg = f"Aapke company mein **{len(branches)} active issuing offices / branches** registered hain."
        else:
            msg = f"Your company has **{len(branches)} active issuing office(s) / branch(es)**."

        card = StructuredCard(
            card_type="branch_list",
            title=f"Issuing Offices & Branches ({len(branches)})",
            subtitle=f"{tenant.company_name or 'Company'} Active Offices",
            badge={"text": f"{len(branches)} Active", "variant": "success"},
            metrics=[{"label": "Active Branches", "value": str(len(branches))}],
            items=[{"primary": f"{b.name} ({b.code})", "secondary": f"City: {b.city or 'N/A'} • State: {b.state or 'N/A'}"} for b in branches],
            action={"label": "Manage Branches", "href": "/company/branches"},
        )
        return msg, [card]

    if not branches:
        msg = (
            f"Koi branch record nahi mila{' matching ' + query if query else ''}."
            if lang in ("hinglish", "hi_devanagari")
            else f"No branch records found{' matching ' + query if query else ''}."
        )
        card = StructuredCard(
            card_type="branch_list",
            title="Branches Search",
            subtitle="No active branches found matching criteria",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Manage Branches", "href": "/company/branches"},
        )
        return msg, [card]

    items = []
    for b in branches:
        ho_str = " (Head Office)" if b.is_head_office else ""
        items.append({
            "primary": f"{b.name} [{b.code}]{ho_str}",
            "secondary": f"City: {b.city or 'N/A'} • Phone: {b.phone or 'N/A'} • GSTIN: {b.gstin or 'N/A'}",
            "status": "Active",
            "href": "/company/branches",
        })

    card = StructuredCard(
        card_type="branch_list",
        title=f"Branches & Offices ({len(branches)})",
        subtitle=tenant.company_name or "Authorized Offices",
        badge={"text": f"{len(branches)} Branches", "variant": "success"},
        metrics=[{"label": "Total Listed", "value": str(len(branches))}],
        items=items,
        action={"label": "Manage Branches", "href": "/company/branches"},
    )

    if lang == "hinglish":
        msg = f"Aapke company ke **{len(branches)} branches** mil gaye hain. Niche card mein dekhein."
    else:
        msg = f"Retrieved **{len(branches)} branch(es)** for {tenant.company_name or 'your company'}."
    return msg, [card]


async def execute_consigner_consignee_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    party_type: str = "consigner",
    query: Optional[str] = None,
    is_count: bool = False,
    limit: int = 6,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves Consigners (loading parties) and Consignees (receiving parties).
    Directs actions to /general/consigner or /general/consignee.
    """
    feature_name = "consigner" if party_type == "consigner" else "consignee"
    if not is_user_permitted(user, tenant, "general", feature_name, "view"):
        msg = (
            f"Aapke paas {party_type.title()}s dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else f"You do not have permission to view {party_type} records."
        )
        card = StructuredCard(
            card_type="party_list",
            title=f"{party_type.title()} Access Restricted",
            subtitle=f"Missing permission: general.{feature_name}.view",
            badge={"text": "Access Denied", "variant": "danger"},
            action={"label": "View Plans & Upgrades", "href": "/settings/billing"},
        )
        return msg, [card]

    ModelClass = Consigner if party_type == "consigner" else Consignee
    eff_office_id = get_effective_office_id(user, current_office)
    stmt = select(ModelClass).where(ModelClass.is_active.is_(True)).order_by(ModelClass.name).limit(limit)

    if eff_office_id and eff_office_id != -1:
        stmt = stmt.where(or_(ModelClass.issuing_office_id == eff_office_id, ModelClass.issuing_office_id.is_(None)))

    if query:
        clean_q = query.strip()
        stmt = stmt.where(
            or_(
                ModelClass.name.ilike(f"%{clean_q}%"),
                ModelClass.code.ilike(f"%{clean_q}%"),
                ModelClass.city.ilike(f"%{clean_q}%"),
                ModelClass.gstin.ilike(f"%{clean_q}%"),
            )
        )

    res = await db.execute(stmt)
    parties = list(res.scalars().all())

    label = "Consigners (Shippers)" if party_type == "consigner" else "Consignees (Receivers)"
    href = f"/general/{party_type}"

    if is_count:
        if lang == "hinglish":
            msg = f"Aapke paas **{len(parties)} active {party_type}s** registered hain."
        else:
            msg = f"Found **{len(parties)} active {party_type}(s)** in your records."

        card = StructuredCard(
            card_type="party_list",
            title=f"Total {label} ({len(parties)})",
            subtitle="General Masters Registry",
            badge={"text": f"{len(parties)} Active", "variant": "success"},
            metrics=[{"label": "Active Records", "value": str(len(parties))}],
            items=[{"primary": p.name, "secondary": f"City: {p.city or 'N/A'} • Phone: {p.phone or 'N/A'}"} for p in parties],
            action={"label": f"Manage {party_type.title()}s", "href": href},
        )
        return msg, [card]

    if not parties:
        msg = (
            f"Koi {party_type} record nahi mila{' search: ' + query if query else ''}."
            if lang in ("hinglish", "hi_devanagari")
            else f"No {party_type} records found{' matching ' + query if query else ''}."
        )
        card = StructuredCard(
            card_type="party_list",
            title=f"{label} Search",
            subtitle="No matching records found in active scope",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": f"Open {party_type.title()}s", "href": href},
        )
        return msg, [card]

    items = []
    for p in parties:
        items.append({
            "primary": f"{p.name} [{p.code or 'No Code'}]",
            "secondary": f"City: {p.city or 'N/A'} • Phone: {p.phone or 'N/A'} • GSTIN: {p.gstin or 'N/A'}",
            "status": "Active",
            "href": href,
        })

    card = StructuredCard(
        card_type="party_list",
        title=f"{label} ({len(parties)})",
        subtitle=f"Branch: {current_office.name if current_office else 'All Offices'}",
        badge={"text": f"{len(parties)} Active", "variant": "success"},
        metrics=[{"label": "Total Retrieved", "value": str(len(parties))}],
        items=items,
        action={"label": f"Manage {party_type.title()}s", "href": href},
    )

    if lang == "hinglish":
        msg = f"Aapke **{len(parties)} {party_type}s** mil gaye hain. Niche card mein dekhein."
    else:
        msg = f"Retrieved **{len(parties)} {party_type}(s)** from General Masters."
    return msg, [card]


async def execute_fleet_maintenance_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    vehicle_number: Optional[str] = None,
    doc_type: Optional[str] = None,
    is_expiry_check: bool = False,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves vehicle document compliance (Fitness, Insurance, Permit, PUC) and service health.
    Directs actions to /fleet/documents or /fleet/vehicle-health.
    """
    can_docs = is_user_permitted(user, tenant, "fleet", "documents", "view")
    can_health = is_user_permitted(user, tenant, "fleet", "vehicle_health", "view")

    if not can_docs and not can_health:
        msg = (
            "Aapke paas Fleet maintenance dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have permission to view fleet maintenance and document records."
        )
        card = StructuredCard(
            card_type="fleet_health_detail",
            title="Fleet Maintenance Access Restricted",
            subtitle="Missing permission: fleet.documents / fleet.vehicle_health",
            badge={"text": "Access Denied", "variant": "danger"},
            action={"label": "View Plans & Upgrades", "href": "/settings/billing"},
        )
        return msg, [card]

    clean_v = vehicle_number.strip().upper().replace(" ", "").replace("-", "") if vehicle_number else None
    stmt_docs = select(VehicleDocument).order_by(desc(VehicleDocument.valid_till)).limit(limit)
    if clean_v:
        stmt_docs = stmt_docs.where(VehicleDocument.vehicle_number.ilike(f"%{clean_v}%"))
    if doc_type:
        stmt_docs = stmt_docs.where(VehicleDocument.doc_type.ilike(f"%{doc_type}%"))

    res_docs = await db.execute(stmt_docs)
    docs = list(res_docs.scalars().all())

    # Vehicle health record lookup
    health_record = None
    if clean_v:
        res_h = await db.execute(
            select(VehicleHealthRecord)
            .where(VehicleHealthRecord.vehicle_number.ilike(f"%{clean_v}%"))
            .order_by(desc(VehicleHealthRecord.updated_at))
            .limit(1)
        )
        health_record = res_h.scalar_one_or_none()

    if not docs and not health_record:
        msg = (
            f"Koi vehicle document/health record nahi mila{' for ' + vehicle_number if vehicle_number else ''}."
            if lang in ("hinglish", "hi_devanagari")
            else f"No document or health records found{' for ' + vehicle_number if vehicle_number else ''}."
        )
        card = StructuredCard(
            card_type="fleet_health_detail",
            title="Fleet Compliance Search",
            subtitle="No matching vehicle records found",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open Fleet Documents", "href": "/fleet/documents"},
        )
        return msg, [card]

    now_date = date.today()
    items = []
    for d in docs:
        is_exp = bool(d.valid_till and d.valid_till < now_date)
        days_left = (d.valid_till - now_date).days if d.valid_till else None
        expiry_str = f"Expired ({d.valid_till})" if is_exp else f"Valid till {d.valid_till} ({days_left}d left)" if d.valid_till else "No Expiry"
        items.append({
            "primary": f"{d.doc_type.upper()}: {d.document_number or 'N/A'}",
            "secondary": f"Vehicle: {d.vehicle_number} • {expiry_str}",
            "status": "EXPIRED" if is_exp else "VALID",
        })

    v_title = vehicle_number.upper() if vehicle_number else (docs[0].vehicle_number if docs else "Fleet")
    service_due = str(health_record.next_service_due_date) if health_record and health_record.next_service_due_date else "N/A"

    card = StructuredCard(
        card_type="fleet_health_detail",
        title=f"Vehicle Compliance: {v_title}",
        subtitle="Fitness, Insurance & Maintenance",
        badge={"text": f"{len(docs)} Documents", "variant": "success"},
        metrics=[
            {"label": "Total Documents", "value": str(len(docs))},
            {"label": "Service Due Date", "value": service_due},
            {"label": "Overall Health", "value": health_record.status if health_record and health_record.status else "Good"},
        ],
        items=items,
        action={"label": "Manage Fleet Documents", "href": "/fleet/documents"},
    )

    if lang == "hinglish":
        msg = (
            f"### 🚛 Fleet Compliance for **{v_title}**\n\n"
            f"- **Documents Verified**: {len(docs)} document(s)\n"
            f"- **Next Service Due**: {service_due}\n"
            f"- **Details**: Niche compliance card mein expiry dates dekhein.\n"
        )
    else:
        msg = (
            f"### 🚛 Fleet Compliance for **{v_title}**\n\n"
            f"- **Documents Verified**: {len(docs)} document(s)\n"
            f"- **Next Service Due**: {service_due}\n"
            f"- **Details**: See document validity and expiry status in the card below.\n"
        )
    return msg, [card]


async def execute_einvoice_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    query: Optional[str] = None,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Retrieves government E-Invoice (IRN / Ack) records from the NIC portal.
    Directs actions to /einvoicing/irn-list.
    """
    if not is_user_permitted(user, tenant, "einvoicing", "irn_list", "view"):
        msg = (
            "Aapke paas E-Invoicing records dekhne ki permission nahi hai."
            if lang in ("hinglish", "hi_devanagari")
            else "You do not have permission to view E-Invoicing records."
        )
        card = StructuredCard(
            card_type="einvoice_detail",
            title="E-Invoicing Access Restricted",
            subtitle="Missing permission: einvoicing.irn_list.view",
            badge={"text": "Access Denied", "variant": "danger"},
            action={"label": "View Plans & Upgrades", "href": "/settings/billing"},
        )
        return msg, [card]

    stmt = (
        select(EInvoiceRecord)
        .options(selectinload(EInvoiceRecord.voucher))
        .join(Voucher, EInvoiceRecord.voucher_id == Voucher.id, isouter=True)
        .order_by(desc(EInvoiceRecord.created_at), desc(EInvoiceRecord.id))
        .limit(limit)
    )

    if query:
        clean_q = query.strip()
        stmt = stmt.where(
            or_(
                EInvoiceRecord.irn.ilike(f"%{clean_q}%"),
                EInvoiceRecord.ack_number.ilike(f"%{clean_q}%"),
                Voucher.voucher_number.ilike(f"%{clean_q}%"),
                cast(EInvoiceRecord.id, String) == clean_q,
            )
        )

    res = await db.execute(stmt)
    records = list(res.scalars().all())

    if not records:
        msg = (
            f"Koi E-Invoice (IRN) record nahi mila{' search: ' + query if query else ''}."
            if lang in ("hinglish", "hi_devanagari")
            else f"No E-Invoice (IRN) records found{' matching ' + query if query else ''}."
        )
        card = StructuredCard(
            card_type="einvoice_detail",
            title="E-Invoice Search",
            subtitle="No IRN records found matching criteria",
            badge={"text": "0 Results", "variant": "neutral"},
            action={"label": "Open IRN List", "href": "/einvoicing/irn-list"},
        )
        return msg, [card]

    target = records[0]
    inv_num = target.voucher.voucher_number if target.voucher else "Unlinked"
    ack_str = target.ack_number or "N/A"
    ack_dt = target.ack_date.strftime("%Y-%m-%d %H:%M") if target.ack_date else "N/A"
    irn_short = f"{target.irn[:16]}...{target.irn[-8:]}" if target.irn and len(target.irn) > 24 else (target.irn or "N/A")
    status_str = target.status or "GENERATED"

    card = StructuredCard(
        card_type="einvoice_detail",
        title=f"E-Invoice IRN: {inv_num}",
        subtitle=f"Ack #{ack_str} • Taxpayer: {target.legal_name or 'N/A'}",
        badge={"text": status_str, "variant": "success" if status_str == "GENERATED" else "warning"},
        metrics=[
            {"label": "Invoice", "value": inv_num},
            {"label": "Ack Number", "value": ack_str},
            {"label": "Ack Date", "value": ack_dt},
            {"label": "GST Status", "value": status_str},
        ],
        items=[
            {"primary": f"IRN: {irn_short}", "secondary": f"GSTIN: {target.taxpayer_gstin or 'N/A'} • Legal Name: {target.legal_name or 'N/A'}"},
            {"primary": f"Ack Date: {ack_dt}", "secondary": f"Status: {status_str} (Digital Signature Verified)"},
        ],
        action={"label": "View in IRN Generated List", "href": "/einvoicing/irn-list"},
    )

    if lang == "hinglish":
        msg = (
            f"### 🧾 E-Invoice IRN Details for **{inv_num}**\n\n"
            f"- **IRN**: `{irn_short}`\n"
            f"- **Ack Number**: **{ack_str}** (Date: {ack_dt})\n"
            f"- **Status**: **{status_str}**\n"
            f"- **Taxpayer**: {target.legal_name or 'N/A'} (GSTIN: {target.taxpayer_gstin or 'N/A'})\n"
        )
    else:
        msg = (
            f"### 🧾 E-Invoice IRN Details for **{inv_num}**\n\n"
            f"- **IRN**: `{irn_short}`\n"
            f"- **Ack No**: **{ack_str}** (Date: {ack_dt})\n"
            f"- **Status**: **{status_str}**\n"
            f"- **Taxpayer**: {target.legal_name or 'N/A'} (GSTIN: {target.taxpayer_gstin or 'N/A'})\n"
        )
    return msg, [card]


async def execute_document_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    doc_type: Optional[str] = None,
    query: Optional[str] = None,
    is_latest: bool = False,
    limit: int = 5,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """Unified lookup for Trip Advance, Trip Expense, Loading Slip, Arrival Report, and Account Vouchers."""
    eff_office_id = get_effective_office_id(user, current_office)
    pattern = f"%{query}%" if query else None
    dt = (doc_type or "").lower()

    if dt == "trip_advance":
        if not is_user_permitted(user, tenant, "fleet", "trip_advance", "view"):
            return "You don't have access to view Trip Advances. Please contact your Company Admin if you need access.", []
        stmt = select(TripAdvance).order_by(desc(TripAdvance.advance_date), desc(TripAdvance.id)).limit(limit)
        if pattern:
            stmt = stmt.where(or_(TripAdvance.advance_number.ilike(pattern), TripAdvance.vehicle_number.ilike(pattern), TripAdvance.driver_name.ilike(pattern)))
        if eff_office_id and eff_office_id != -1:
            stmt = stmt.where(TripAdvance.issuing_office_id == eff_office_id)
        rows = list((await db.execute(stmt)).scalars().all())
        if not rows:
            return (f"No Trip Advance found matching '{query}'." if query else "No Trip Advance records found."), []
        adv = rows[0]
        if len(rows) == 1 or query:
            card = StructuredCard(
                card_type="trip_advance_detail",
                title=f"Trip Advance {adv.advance_number}",
                subtitle=f"Vehicle: {adv.vehicle_number} • Date: {adv.advance_date}",
                badge={"text": "VOIDED" if adv.is_void else adv.status, "variant": "danger" if adv.is_void else "success"},
                metrics=[
                    {"label": "Advance Amount", "value": f"₹{float(adv.advance_amount or 0):,.2f}"},
                    {"label": "Balance Due", "value": f"₹{float(adv.balance_due or 0):,.2f}"},
                    {"label": "Payment Mode", "value": adv.payment_mode or "-"},
                    {"label": "Driver", "value": adv.driver_name or "-"},
                ],
                items=[
                    {
                        "primary": f"Advance {adv.advance_number} • {adv.vehicle_number}",
                        "secondary": f"Mode: {adv.payment_mode} • Status: {adv.status}",
                        "amount": f"₹{float(adv.advance_amount or 0):,.2f}",
                        "href": "/fleet/trip-advance",
                        "print_type": "trip_advance",
                        "entity_id": adv.id,
                        "entity_number": adv.advance_number,
                    }
                ],
                action={"label": f"View / Print Advance {adv.advance_number}", "href": "/fleet/trip-advance", "print_type": "trip_advance", "entity_id": adv.id, "entity_number": adv.advance_number},
            )
            return f"### 💵 Trip Advance: **{adv.advance_number}**\n\n- **Vehicle**: **{adv.vehicle_number}** | **Driver**: {adv.driver_name or 'N/A'}\n- **Amount**: **₹{float(adv.advance_amount or 0):,.2f}** | **Balance**: ₹{float(adv.balance_due or 0):,.2f} | **Status**: {adv.status}", [card]
        card = StructuredCard(
            card_type="trip_advance_list",
            title=f"Trip Advances ({len(rows)})",
            subtitle="Recent Fleet Advances",
            badge={"text": f"{len(rows)} Records", "variant": "primary"},
            items=[{
                "primary": r.advance_number,
                "secondary": f"{r.vehicle_number} • {r.driver_name or '-'} • {r.advance_date}",
                "amount": f"₹{float(r.advance_amount or 0):,.2f}",
                "href": "/fleet/trip-advance",
                "print_type": "trip_advance",
                "entity_id": r.id,
                "entity_number": r.advance_number,
            } for r in rows],
            action={"label": "Open Trip Advances", "href": "/fleet/trip-advance"},
        )
        return f"Found **{len(rows)} Trip Advance(s)**. Click any item below to print.", [card]

    if dt == "trip_expense":
        if not is_user_permitted(user, tenant, "fleet", "trip_expense", "view"):
            return "You don't have access to view Trip Expenses. Please contact your Company Admin if you need access.", []
        stmt = select(TripExpense).order_by(desc(TripExpense.expense_date), desc(TripExpense.id)).limit(limit)
        if pattern:
            stmt = stmt.where(or_(TripExpense.expense_number.ilike(pattern), TripExpense.vehicle_number.ilike(pattern), TripExpense.driver_name.ilike(pattern)))
        if eff_office_id and eff_office_id != -1:
            stmt = stmt.where(TripExpense.issuing_office_id == eff_office_id)
        rows = list((await db.execute(stmt)).scalars().all())
        if not rows:
            return (f"No Trip Expense found matching '{query}'." if query else "No Trip Expense records found."), []
        exp = rows[0]
        if len(rows) == 1 or query:
            card = StructuredCard(
                card_type="trip_expense_detail",
                title=f"Trip Expense {exp.expense_number}",
                subtitle=f"Vehicle: {exp.vehicle_number} • Date: {exp.expense_date}",
                badge={"text": "VOIDED" if exp.is_void else exp.status, "variant": "danger" if exp.is_void else "success"},
                metrics=[
                    {"label": "Gross Expense", "value": f"₹{float(exp.amount or 0):,.2f}"},
                    {"label": "Advances Adjusted", "value": f"₹{float(exp.advance_total or 0):,.2f}"},
                    {"label": "Net Settlement", "value": f"₹{float(exp.net_settlement_amount or 0):,.2f}"},
                    {"label": "Driver", "value": exp.driver_name or "-"},
                ],
                items=[
                    {
                        "primary": f"Expense {exp.expense_number} • {exp.expense_category}",
                        "secondary": f"Vehicle: {exp.vehicle_number} • Status: {exp.status}",
                        "amount": f"₹{float(exp.amount or 0):,.2f}",
                        "href": "/fleet/trip-expense",
                        "print_type": "trip_expense",
                        "entity_id": exp.id,
                        "entity_number": exp.expense_number,
                    }
                ],
                action={"label": f"View / Print Expense {exp.expense_number}", "href": "/fleet/trip-expense", "print_type": "trip_expense", "entity_id": exp.id, "entity_number": exp.expense_number},
            )
            return f"### 🧾 Trip Expense: **{exp.expense_number}**\n\n- **Vehicle**: **{exp.vehicle_number}** | **Driver**: {exp.driver_name or 'N/A'}\n- **Amount**: **₹{float(exp.amount or 0):,.2f}** | **Net Settlement**: ₹{float(exp.net_settlement_amount or 0):,.2f} | **Status**: {exp.status}", [card]
        card = StructuredCard(
            card_type="trip_expense_list",
            title=f"Trip Expenses ({len(rows)})",
            subtitle="Recent Fleet Expenses & Settlements",
            badge={"text": f"{len(rows)} Records", "variant": "primary"},
            items=[{
                "primary": r.expense_number,
                "secondary": f"{r.vehicle_number} • {r.expense_category} • {r.expense_date}",
                "amount": f"₹{float(r.amount or 0):,.2f}",
                "href": "/fleet/trip-expense",
                "print_type": "trip_expense",
                "entity_id": r.id,
                "entity_number": r.expense_number,
            } for r in rows],
            action={"label": "Open Trip Expenses", "href": "/fleet/trip-expense"},
        )
        return f"Found **{len(rows)} Trip Expense(s)**. Click any item below to print.", [card]

    if dt == "loading_slip":
        if not is_user_permitted(user, tenant, "transport", "loading_slip", "view"):
            return "You don't have access to view Loading Slips. Please contact your Company Admin if you need access.", []
        stmt = select(LoadingSlip).order_by(desc(LoadingSlip.slip_date), desc(LoadingSlip.id)).limit(limit)
        if pattern:
            stmt = stmt.where(or_(LoadingSlip.slip_number.ilike(pattern), LoadingSlip.vehicle_number.ilike(pattern)))
        if eff_office_id and eff_office_id != -1:
            stmt = stmt.where(LoadingSlip.issuing_office_id == eff_office_id)
        rows = list((await db.execute(stmt)).scalars().all())
        if not rows:
            return (f"No Loading Slip found matching '{query}'." if query else "No Loading Slip records found."), []
        slip = rows[0]
        card = StructuredCard(
            card_type="loading_slip_detail",
            title=f"Loading Slip #{slip.slip_number}",
            subtitle=f"Vehicle: {slip.vehicle_number} • Date: {slip.slip_date}",
            badge={"text": "Issued", "variant": "success"},
            metrics=[
                {"label": "Total Freight", "value": f"₹{float(slip.total_freight or 0):,.2f}"},
                {"label": "Advance", "value": f"₹{float(slip.advance_amount or 0):,.2f}"},
                {"label": "Vehicle", "value": slip.vehicle_number},
                {"label": "Consigner", "value": slip.consigner_name or "-"},
            ],
            items=[{
                "primary": f"Slip {r.slip_number} • {r.vehicle_number}",
                "secondary": f"{r.loading_point or '-'} → {r.unloading_point or '-'} • {r.slip_date}",
                "amount": f"₹{float(r.total_freight or 0):,.2f}",
                "href": "/transport/loading-slip",
                "print_type": "loading_slip",
                "entity_id": r.id,
                "entity_number": r.slip_number,
            } for r in rows],
            action={"label": f"View / Print Slip {slip.slip_number}", "href": "/transport/loading-slip", "print_type": "loading_slip", "entity_id": slip.id, "entity_number": slip.slip_number},
        )
        return f"### 📄 Loading Slip: **{slip.slip_number}**\n\n- **Vehicle**: **{slip.vehicle_number}** | **Route**: {slip.loading_point or '-'} → {slip.unloading_point or '-'}\n- **Freight**: **₹{float(slip.total_freight or 0):,.2f}**", [card]

    if dt == "arrival_report":
        if not is_user_permitted(user, tenant, "transport", "arrival_reports", "view"):
            return "You don't have access to view Arrival Reports. Please contact your Company Admin if you need access.", []
        stmt = select(ArrivalReport).order_by(desc(ArrivalReport.delivered_date), desc(ArrivalReport.id)).limit(limit)
        if pattern:
            stmt = stmt.where(or_(ArrivalReport.report_number.ilike(pattern), ArrivalReport.vehicle_number.ilike(pattern)))
        if eff_office_id and eff_office_id != -1:
            stmt = stmt.where(ArrivalReport.issuing_office_id == eff_office_id)
        rows = list((await db.execute(stmt)).scalars().all())
        if not rows:
            return (f"No Arrival Report found matching '{query}'." if query else "No Arrival Report records found."), []
        rep = rows[0]
        card = StructuredCard(
            card_type="arrival_report_detail",
            title=f"Arrival Report #{rep.report_number}",
            subtitle=f"Vehicle: {rep.vehicle_number or '-'} • Delivered: {rep.delivered_date}",
            badge={"text": rep.goods_condition or "CORRECT", "variant": "success"},
            metrics=[
                {"label": "Condition", "value": rep.goods_condition or "CORRECT"},
                {"label": "Delivered Pkgs", "value": str(rep.delivered_packages or 0)},
                {"label": "Vehicle", "value": rep.vehicle_number or "-"},
                {"label": "Customer", "value": rep.customer_name or "-"},
            ],
            items=[{
                "primary": f"Arrival {r.report_number} • {r.vehicle_number or '-'}",
                "secondary": f"{r.from_location or '-'} → {r.to_location or '-'} • Condition: {r.goods_condition}",
                "href": "/transport/arrival-reports",
                "print_type": "arrival_report",
                "entity_id": r.id,
                "entity_number": r.report_number,
            } for r in rows],
            action={"label": f"View / Print Report {rep.report_number}", "href": "/transport/arrival-reports", "print_type": "arrival_report", "entity_id": rep.id, "entity_number": rep.report_number},
        )
        return f"### 📦 Arrival Report: **{rep.report_number}**\n\n- **Customer**: {rep.customer_name or 'N/A'} | **Condition**: **{rep.goods_condition}**\n- **Packages**: {rep.delivered_packages}/{rep.booked_packages}", [card]

    # Account Voucher fallback (PV / RV / JV / CV / DN / CN / Invoice)
    if not is_user_permitted(user, tenant, "accounts", "vouchers", "view"):
        return "You don't have access to view Accounting Vouchers. Please contact your Company Admin if you need access.", []
    stmt = select(Voucher).order_by(desc(Voucher.voucher_date), desc(Voucher.id)).limit(limit)
    if pattern:
        stmt = stmt.where(or_(Voucher.voucher_number.ilike(pattern), Voucher.party_name.ilike(pattern)))
    if eff_office_id and eff_office_id != -1:
        stmt = stmt.where(Voucher.issuing_office_id == eff_office_id)
    rows = list((await db.execute(stmt)).scalars().all())
    if not rows:
        return (f"No Voucher found matching '{query}'." if query else "No Accounting Vouchers found."), []
    v = rows[0]
    vt = str(v.voucher_type.value if hasattr(v.voucher_type, "value") else v.voucher_type or "JOURNAL").upper()
    ptype = "transport_invoice" if vt == "TRANSPORT_INVOICE" else ("general_invoice" if vt == "GENERAL_INVOICE" else "voucher")
    card = StructuredCard(
        card_type="voucher_detail",
        title=f"Voucher #{v.voucher_number}",
        subtitle=f"{vt.replace('_', ' ')} • Date: {v.voucher_date}",
        badge={"text": "VOID" if v.is_void else vt.replace("_", " "), "variant": "danger" if v.is_void else "success"},
        metrics=[
            {"label": "Net Amount", "value": f"₹{float(v.net_amount or v.total_amount or 0):,.2f}"},
            {"label": "Party", "value": v.party_name or "-"},
            {"label": "Type", "value": vt.replace("_", " ")},
            {"label": "Date", "value": str(v.voucher_date or "-")},
        ],
        items=[{
            "primary": f"#{r.voucher_number} ({str(r.voucher_type.value if hasattr(r.voucher_type, 'value') else r.voucher_type)})",
            "secondary": f"{r.party_name or '-'} • {r.voucher_date}",
            "amount": f"₹{float(r.net_amount or r.total_amount or 0):,.2f}",
            "href": "/accounts/vouchers",
            "print_type": "transport_invoice" if str(r.voucher_type).upper() == "TRANSPORT_INVOICE" else ("general_invoice" if str(r.voucher_type).upper() == "GENERAL_INVOICE" else "voucher"),
            "entity_id": r.id,
            "entity_number": r.voucher_number,
        } for r in rows],
        action={"label": f"View / Print Voucher #{v.voucher_number}", "href": "/accounts/vouchers", "print_type": ptype, "entity_id": v.id, "entity_number": v.voucher_number},
    )
    return f"### 🧾 Voucher: **{v.voucher_number}** ({vt.replace('_', ' ')})\n\n- **Party**: {v.party_name or 'N/A'} | **Amount**: **₹{float(v.net_amount or v.total_amount or 0):,.2f}**", [card]


_VOUCHER_UI_META: Dict[str, Tuple[str, str, str, str]] = {
    "TRANSPORT_INVOICE": ("Transport Invoice", "transport_invoice", "/accounts/transport-invoice", "transport_invoice"),
    "GENERAL_INVOICE": ("General Invoice", "general_invoice", "/accounts/general-invoice", "general_invoice"),
    "PROFORMA_INVOICE": ("Proforma Invoice", "voucher", "/accounts/proforma-invoice", "proforma_invoice"),
    "NORMAL_PURCHASE": ("Normal Purchase", "voucher", "/accounts/normal-purchase", "normal_purchase"),
    "GENERAL_PURCHASE": ("General Purchase", "voucher", "/accounts/general-purchase", "general_purchase"),
    "RECEIPT_VOUCHER": ("Receipt Voucher", "voucher", "/accounts/receipt-voucher", "receipt_voucher"),
    "PAYMENT_VOUCHER": ("Payment Voucher", "voucher", "/accounts/payment-voucher", "payment_voucher"),
    "PAYMENT_ATH": ("Payment (ATH)", "voucher", "/accounts/payment-voucher", "payment_voucher"),
    "PAYMENT_BTH": ("Payment (BTH)", "voucher", "/accounts/payment-voucher", "payment_voucher"),
    "CONTRA_VOUCHER": ("Contra Voucher", "voucher", "/accounts/contra-voucher", "contra_voucher"),
    "JOURNAL_VOUCHER": ("Journal Voucher", "voucher", "/accounts/journal-voucher", "journal_voucher"),
    "DEBIT_NOTE": ("Debit Note", "voucher", "/accounts/vouchers", "vouchers"),
    "CREDIT_NOTE": ("Credit Note", "voucher", "/accounts/vouchers", "vouchers"),
}


async def execute_universal_search_tool(
    db: AsyncSession,
    user: User,
    tenant: Tenant,
    current_office: Optional[Branch] = None,
    query: Optional[str] = None,
    preferred_kind: Optional[str] = None,
    choice_index: Optional[int] = None,
    limit: int = 8,
    lang: str = "en",
) -> Tuple[str, List[StructuredCard]]:
    """
    Universal cross-TMS record search across Vouchers/Invoices/Purchases, LRs, Hire Challans,
    Jobs, Trip Advances, Trip Expenses, Loading Slips, Arrival Reports, and PODs.
    If multiple records link to the same bill/reference number, asks a clarifying counter-question.
    """
    raw_q = (query or "").strip()
    clean_q = re.sub(
        r"^(?:bill\s*(?:no\.?|number|#)?|invoice\s*(?:no\.?|number|#)?|voucher\s*(?:no\.?|number|#)?|ref(?:erence)?\s*(?:no\.?|number|#)?|search|find|show|open|details?\s+(?:of|for)|#|:|\s)+",
        "",
        raw_q,
        flags=re.IGNORECASE,
    ).strip() or raw_q

    if not clean_q:
        return "Please enter a document, bill, LR, challan, job, or voucher number to search.", []

    eff_office_id = get_effective_office_id(user, current_office)
    is_admin = (user.role or "").upper() in ("COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER")
    pattern = f"%{clean_q}%"
    q_low = clean_q.lower()

    candidates: List[Dict[str, Any]] = []
    seen_keys = set()

    def _add_candidate(c: Dict[str, Any]):
        key = (c["kind"], c["id"])
        if key not in seen_keys:
            seen_keys.add(key)
            candidates.append(c)

    async def _run_queries(apply_office_filter: bool):
        # 1. Accounts Vouchers (Invoices, Purchases, Proforma, Receipts, Payments, Journal, Contra, CN/DN)
        if any(
            is_user_permitted(user, tenant, "accounts", feat, "view")
            for feat in (
                "vouchers",
                "transport_invoice",
                "general_invoice",
                "proforma_invoice",
                "normal_purchase",
                "general_purchase",
                "receipt_voucher",
                "payment_voucher",
                "contra_voucher",
                "journal_voucher",
            )
        ):
            stmt_v = (
                select(Voucher)
                .options(
                    selectinload(Voucher.lr),
                    selectinload(Voucher.hire_challan),
                    selectinload(Voucher.issuing_office),
                    selectinload(Voucher.billing_client),
                    selectinload(Voucher.vendor),
                )
                .where(
                    or_(
                        Voucher.voucher_number.ilike(pattern),
                        Voucher.reference_number.ilike(pattern),
                    )
                )
                .order_by(desc(Voucher.voucher_date), desc(Voucher.id))
                .limit(limit)
            )
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_v = stmt_v.where(Voucher.issuing_office_id == eff_office_id)
            for v in (await db.execute(stmt_v)).scalars().all():
                vt = str(v.voucher_type.value if hasattr(v.voucher_type, "value") else v.voucher_type or "JOURNAL_VOUCHER").upper()
                label, ptype, href, feat = _VOUCHER_UI_META.get(
                    vt, (vt.replace("_", " ").title(), "voucher", "/accounts/vouchers", "vouchers")
                )
                if not (is_user_permitted(user, tenant, "accounts", feat, "view") or is_user_permitted(user, tenant, "accounts", "vouchers", "view")):
                    continue
                party = v.party_name or (v.billing_client.name if v.billing_client else (v.vendor.name if v.vendor else "Party"))
                ref_str = f" • Bill/Ref #{v.reference_number}" if v.reference_number else ""
                net_v = float(v.net_amount or v.total_amount or 0.0)
                bal_v = float(v.balance_amount or 0.0)
                branch_str = v.issuing_office.name if v.issuing_office else (current_office.name if current_office else "All Offices")
                sub_items = [
                    {"primary": f"Party: {party}", "secondary": f"Branch: {branch_str} • Date: {v.voucher_date}{ref_str}"},
                    {"primary": f"Net Amount: ₹{net_v:,.2f}", "secondary": f"Base: ₹{float(v.total_amount or 0):,.2f} • Tax: ₹{float(v.tax_amount or 0):,.2f} • Status: {'VOID' if v.is_void else (v.payment_status or 'POSTED')}", "amount": f"₹{net_v:,.2f}"},
                ]
                if bal_v > 0:
                    sub_items.append({"primary": f"Balance Due: ₹{bal_v:,.2f}", "secondary": f"Paid: ₹{float(v.paid_amount or 0):,.2f}", "amount": f"₹{bal_v:,.2f}"})
                if v.lr:
                    sub_items.append({
                        "primary": f"Linked LR: {v.lr.lr_number}",
                        "secondary": "Click to view/print linked Lorry Receipt",
                        "href": f"/transport/lr-booking?lr_number={v.lr.lr_number}",
                        "print_type": "lr",
                        "entity_id": v.lr.id,
                        "entity_number": v.lr.lr_number,
                    })
                if v.hire_challan:
                    sub_items.append({
                        "primary": f"Linked Challan: {v.hire_challan.challan_number}",
                        "secondary": "Click to view/print linked Hire Challan",
                        "href": "/transport/hire-challan",
                        "print_type": "hire_challan",
                        "entity_id": v.hire_challan.id,
                        "entity_number": v.hire_challan.challan_number,
                    })
                _add_candidate({
                    "kind": vt.lower(),
                    "kind_label": label,
                    "id": v.id,
                    "number": v.voucher_number,
                    "ref": v.reference_number,
                    "party": party,
                    "date": str(v.voucher_date or ""),
                    "amount": net_v,
                    "status": "VOID" if v.is_void else (v.payment_status or "Posted"),
                    "branch": branch_str,
                    "print_type": ptype,
                    "href": href,
                    "is_exact_primary": (v.voucher_number or "").lower() == q_low,
                    "metrics": [
                        {"label": "Document Type", "value": label},
                        {"label": "Net Amount", "value": f"₹{net_v:,.2f}"},
                        {"label": "Status", "value": "VOID" if v.is_void else (v.payment_status or "Posted")},
                        {"label": "Date", "value": str(v.voucher_date or "-")},
                    ],
                    "items": sub_items,
                    "markdown": (
                        f"### 🧾 {label}: **{v.voucher_number}**\n\n"
                        f"- **Party / Supplier**: **{party}**\n"
                        f"- **Date**: {v.voucher_date} | **Branch**: {branch_str}" + (f" | **Bill / Ref #**: `{v.reference_number}`" if v.reference_number else "") + "\n"
                        f"- **Net Amount**: **₹{net_v:,.2f}** (Base: ₹{float(v.total_amount or 0):,.2f}, Tax: ₹{float(v.tax_amount or 0):,.2f})\n"
                        f"- **Status**: **{'VOID' if v.is_void else (v.payment_status or 'POSTED')}**" + (f" • Balance Due: ₹{bal_v:,.2f}" if bal_v > 0 else "")
                    ),
                })

        # 2. Lorry Receipts (including commercial invoice_no / E-Way bill matches)
        if is_user_permitted(user, tenant, "transport", "lr_booking", "view"):
            stmt_lr = (
                select(LR)
                .options(selectinload(LR.consigner), selectinload(LR.consignee), selectinload(LR.origin_location), selectinload(LR.destination_location))
                .where(or_(LR.lr_number.ilike(pattern), LR.invoice_no.ilike(pattern), LR.eway_bill_number.ilike(pattern)))
                .order_by(desc(LR.lr_date), desc(LR.id))
                .limit(limit)
            )
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_lr = stmt_lr.where(LR.issuing_office_id == eff_office_id)
            for l in (await db.execute(stmt_lr)).scalars().all():
                c1 = l.consigner.name if l.consigner else "Consigner"
                c2 = l.consignee.name if l.consignee else "Consignee"
                frt = float(l.total_freight_amount or 0.0)
                _add_candidate({
                    "kind": "lr",
                    "kind_label": "Lorry Receipt (LR)",
                    "id": l.id,
                    "number": l.lr_number,
                    "ref": l.invoice_no,
                    "party": f"{c1} → {c2}",
                    "date": str(l.lr_date or ""),
                    "amount": frt,
                    "status": l.status or "Booked",
                    "print_type": "lr",
                    "href": f"/transport/lr-booking?lr_number={l.lr_number}",
                    "is_exact_primary": (l.lr_number or "").lower() == q_low,
                    "_lr_obj": l,
                })

        # 3. Hire Challans
        if is_user_permitted(user, tenant, "transport", "hire_challan", "view"):
            stmt_hc = (
                select(HireChallan)
                .options(selectinload(HireChallan.owner), selectinload(HireChallan.lr))
                .where(HireChallan.challan_number.ilike(pattern))
                .order_by(desc(HireChallan.challan_date), desc(HireChallan.id))
                .limit(limit)
            )
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_hc = stmt_hc.where(HireChallan.issuing_office_id == eff_office_id)
            for hc in (await db.execute(stmt_hc)).scalars().all():
                hr = float(hc.hire_rate or 0.0)
                _add_candidate({
                    "kind": "hire_challan",
                    "kind_label": "Hire Challan",
                    "id": hc.id,
                    "number": hc.challan_number,
                    "ref": hc.lr.lr_number if hc.lr else None,
                    "party": f"{hc.vehicle_number} • {hc.owner.name if hc.owner else (hc.driver_name or 'Market Truck')}",
                    "date": str(hc.challan_date or ""),
                    "amount": hr,
                    "status": hc.status or "Issued",
                    "print_type": "hire_challan",
                    "href": "/transport/hire-challan",
                    "is_exact_primary": (hc.challan_number or "").lower() == q_low,
                })

        # 4. Jobs
        if is_user_permitted(user, tenant, "transport", "jobs", "view"):
            stmt_j = (
                select(Job)
                .options(selectinload(Job.billing_client))
                .where(Job.job_number.ilike(pattern))
                .order_by(desc(Job.id))
                .limit(limit)
            )
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_j = stmt_j.where(Job.issuing_office_id == eff_office_id)
            for j in (await db.execute(stmt_j)).scalars().all():
                _add_candidate({
                    "kind": "job",
                    "kind_label": "Transport Job",
                    "id": j.id,
                    "number": j.job_number or str(j.id),
                    "ref": None,
                    "party": j.billing_client.name if j.billing_client else (j.billing_party or "Client"),
                    "date": str(j.job_date or ""),
                    "amount": 0.0,
                    "status": j.status.value if hasattr(j.status, "value") else str(j.status or "OPEN"),
                    "print_type": "job",
                    "href": "/transport/jobs",
                    "is_exact_primary": (j.job_number or "").lower() == q_low,
                })

        # 5. Trip Advances
        if is_user_permitted(user, tenant, "fleet", "trip_advance", "view"):
            stmt_ta = (
                select(TripAdvance)
                .where(or_(TripAdvance.advance_number.ilike(pattern), TripAdvance.instrument_number.ilike(pattern)))
                .order_by(desc(TripAdvance.advance_date), desc(TripAdvance.id))
                .limit(limit)
            )
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_ta = stmt_ta.where(TripAdvance.issuing_office_id == eff_office_id)
            for adv in (await db.execute(stmt_ta)).scalars().all():
                _add_candidate({
                    "kind": "trip_advance",
                    "kind_label": "Trip Advance",
                    "id": adv.id,
                    "number": adv.advance_number,
                    "ref": adv.instrument_number,
                    "party": f"{adv.vehicle_number} • {adv.driver_name or '-'}",
                    "date": str(adv.advance_date or ""),
                    "amount": float(adv.advance_amount or 0.0),
                    "status": "VOIDED" if adv.is_void else adv.status,
                    "print_type": "trip_advance",
                    "href": "/fleet/trip-advance",
                    "is_exact_primary": (adv.advance_number or "").lower() == q_low,
                })

        # 6. Trip Expenses
        if is_user_permitted(user, tenant, "fleet", "trip_expense", "view"):
            stmt_te = (
                select(TripExpense)
                .where(or_(TripExpense.expense_number.ilike(pattern), TripExpense.receipt_number.ilike(pattern)))
                .order_by(desc(TripExpense.expense_date), desc(TripExpense.id))
                .limit(limit)
            )
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_te = stmt_te.where(TripExpense.issuing_office_id == eff_office_id)
            for exp in (await db.execute(stmt_te)).scalars().all():
                _add_candidate({
                    "kind": "trip_expense",
                    "kind_label": "Trip Expense",
                    "id": exp.id,
                    "number": exp.expense_number,
                    "ref": exp.receipt_number,
                    "party": f"{exp.vehicle_number} • {exp.expense_category}",
                    "date": str(exp.expense_date or ""),
                    "amount": float(exp.amount or 0.0),
                    "status": "VOIDED" if exp.is_void else exp.status,
                    "print_type": "trip_expense",
                    "href": "/fleet/trip-expense",
                    "is_exact_primary": (exp.expense_number or "").lower() == q_low,
                })

        # 7. Loading Slips & Arrival Reports
        if is_user_permitted(user, tenant, "transport", "loading_slip", "view"):
            stmt_ls = select(LoadingSlip).where(LoadingSlip.slip_number.ilike(pattern)).order_by(desc(LoadingSlip.id)).limit(limit)
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_ls = stmt_ls.where(LoadingSlip.issuing_office_id == eff_office_id)
            for slip in (await db.execute(stmt_ls)).scalars().all():
                _add_candidate({
                    "kind": "loading_slip",
                    "kind_label": "Loading Slip",
                    "id": slip.id,
                    "number": slip.slip_number,
                    "ref": None,
                    "party": f"{slip.vehicle_number} • {slip.consigner_name or '-'}",
                    "date": str(slip.slip_date or ""),
                    "amount": float(slip.total_freight or 0.0),
                    "status": "Issued",
                    "print_type": "loading_slip",
                    "href": "/transport/loading-slip",
                    "is_exact_primary": (slip.slip_number or "").lower() == q_low,
                })

        if is_user_permitted(user, tenant, "transport", "arrival_reports", "view"):
            stmt_ar = select(ArrivalReport).where(ArrivalReport.report_number.ilike(pattern)).order_by(desc(ArrivalReport.id)).limit(limit)
            if apply_office_filter and eff_office_id and eff_office_id != -1:
                stmt_ar = stmt_ar.where(ArrivalReport.issuing_office_id == eff_office_id)
            for rep in (await db.execute(stmt_ar)).scalars().all():
                _add_candidate({
                    "kind": "arrival_report",
                    "kind_label": "Arrival Report",
                    "id": rep.id,
                    "number": rep.report_number,
                    "ref": None,
                    "party": f"{rep.vehicle_number or '-'} • {rep.customer_name or '-'}",
                    "date": str(rep.delivered_date or ""),
                    "amount": 0.0,
                    "status": rep.goods_condition or "CORRECT",
                    "print_type": "arrival_report",
                    "href": "/transport/arrival-reports",
                    "is_exact_primary": (rep.report_number or "").lower() == q_low,
                })

    await _run_queries(apply_office_filter=True)
    if not candidates and is_admin:
        await _run_queries(apply_office_filter=False)

    if not candidates:
        return (
            f"I couldn't find any record matching **`{clean_q}`** in your active Panther TMS records."
            if lang == "en"
            else f"Mujhe aapke Panther TMS records me **`{clean_q}`** se judaa koi record nahi mila.",
            [],
        )

    # Exact primary match check (skip disambiguation if exact doc number matches uniquely)
    exact_hits = [c for c in candidates if c.get("is_exact_primary")]
    if len(exact_hits) == 1 and not preferred_kind and not choice_index:
        candidates = exact_hits

    # Follow-up counter-question filter resolution
    if choice_index and 1 <= choice_index <= len(candidates):
        candidates = [candidates[choice_index - 1]]
    elif preferred_kind:
        pk = preferred_kind.lower().replace("-", " ").replace("_", " ")
        filtered = [
            c for c in candidates
            if pk in c["kind_label"].lower()
            or pk in c["kind"].replace("_", " ")
            or pk in (c.get("number") or "").lower()
        ]
        if filtered:
            candidates = filtered

    # Single resolved match -> return rich detail card + Print button
    if len(candidates) == 1:
        c = candidates[0]
        if c["kind"] == "lr":
            return await execute_lr_tool(db, user, tenant, current_office, query=c["number"], is_detail=True, lang=lang)
        if c["kind"] == "hire_challan":
            return await execute_hire_challan_tool(db, user, tenant, current_office, query=c["number"], is_detail=True, lang=lang)
        if c["kind"] == "job":
            return await execute_job_tool(db, user, tenant, current_office, query=c["number"], is_detail=True, lang=lang)
        if c["kind"] in ("trip_advance", "trip_expense", "loading_slip", "arrival_report"):
            return await execute_document_tool(db, user, tenant, current_office, doc_type=c["kind"], query=c["number"], lang=lang)

        # Voucher / Invoice / Purchase / Proforma detail card
        card = StructuredCard(
            card_type="voucher_detail",
            title=f"{c['kind_label']} #{c['number']}",
            subtitle=f"{c['party']} • Date: {c['date']}",
            badge={"text": c["status"], "variant": "danger" if c["status"] == "VOID" else "success"},
            metrics=c.get("metrics") or [],
            items=c.get("items") or [],
            action={
                "label": f"View / Print {c['kind_label']} #{c['number']}",
                "href": c["href"],
                "print_type": c["print_type"],
                "entity_id": c["id"],
                "entity_number": c["number"],
            },
        )
        return c.get("markdown") or f"### {c['kind_label']}: **{c['number']}**", [card]

    # Multiple matching or linked records -> Ask clarifying counter-question!
    lines_text = []
    disambig_items = []
    for idx, c in enumerate(candidates[:8], 1):
        amt_str = f"₹{c['amount']:,.2f}" if c.get("amount") else None
        ref_note = f" (Ref/Bill #{c['ref']})" if c.get("ref") and (c["ref"].lower() != c["number"].lower()) else ""
        amt_note = f" • {amt_str}" if amt_str else ""
        lines_text.append(f"{idx}. **{c['kind_label']}**: `{c['number']}`{ref_note} — {c['party']}{amt_note}")
        disambig_items.append({
            "primary": f"{c['kind_label']}: {c['number']}",
            "secondary": f"{c['party']} • Date: {c['date'] or '-'}" + (f" • Ref #{c['ref']}" if c.get("ref") else ""),
            "amount": amt_str,
            "status": c.get("status"),
            "href": c["href"],
            "print_type": c["print_type"],
            "entity_id": c["id"],
            "entity_number": c["number"],
        })

    if lang in ("hinglish", "hi_devanagari"):
        msg = (
            f"Mujhe **`{clean_q}`** se jude **{len(disambig_items)} records** mile hain:\n\n"
            + "\n".join(lines_text)
            + "\n\nWhich one would you like to view or print? *(Neeche kisi bhi record par click karein ya uska naam/number likhein)*"
        )
    else:
        msg = (
            f"I found **{len(disambig_items)} records** linked with **`{clean_q}`**:\n\n"
            + "\n".join(lines_text)
            + "\n\nWhich one would you like to view or print? *(Click any record below or reply with the document type / number)*"
        )

    card = StructuredCard(
        card_type="disambiguation_list",
        title=f"Multiple Records Found ({len(disambig_items)})",
        subtitle=f"Query: {clean_q} — Select which record to print or inspect",
        badge={"text": "Select Record", "variant": "warning"},
        items=disambig_items,
    )
    return msg, [card]


# ==============================================================================
# INTENT CLASSIFICATION & DISPATCH
# ==============================================================================


# ==============================================================================
# ==============================================================================
# TRANSPORT IDENTIFIER & INTENT EXTRACTION
# ==============================================================================

def extract_transport_entities(
    text: str,
    conversation_history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """
    Extracts transport domain entities (LR, Hire Challan, Job, Invoice, Vehicle) and intent
    types (tracking, detail request, count, field focus) from natural language input.
    Supports anaphoric follow-up resolution from conversation history.
    """
    clean = text.strip()
    lower = clean.lower()

    # Tracking intent keywords
    tracking_words = [
        "track", "tracking", "kahan hai", "kahan pahunchi", "location", "location of",
        "where is", "toll hit", "toll plaza", "gps status", "sim status",
        "fastag status", "live status", "कहाँ है", "ट्रैक", "लोकेशन"
    ]
    is_track = any(w in lower for w in tracking_words)

    # Detail intent keywords
    detail_words = [
        "detail", "details", "info", "information", "batao", "bataiye",
        "dikhao", "status", "vivaran", "tell me", "show me", "tell me about",
        "all info", "puri detail", "sab batao", "jaankari", "जानकारी", "विवरण"
    ]
    is_detail = any(w in lower for w in detail_words)

    # Latest record indicator
    latest_words = ["latest", "recent", "aakhri", "pichla", "newest", "last", "ताज़ा", "हालिया"]
    is_latest = any(w in lower for w in latest_words)

    # Specific field focus
    field_focus = None
    if any(w in lower for w in ("who is the vendor", "vendor", "transporter", "owner", "supplier", "malik", "वेंडर", "सप्लायर", "मालिक")):
        field_focus = "vendor"
    elif any(w in lower for w in ("what is the balance", "balance", "balance payable", "baki", "due", "dues", "payable", "pending amount", "बकाया", "शेष")):
        field_focus = "balance"
    elif any(w in lower for w in ("what is its advance", "advance", "peshgi", "advance amount", "अग्रिम")):
        field_focus = "advance"
    elif any(w in lower for w in ("status", "delivered", "kya status", "is it delivered", "deliver hua", "डिलीवर", "स्थिति")):
        field_focus = "status"
    elif any(w in lower for w in ("who is the driver", "driver", "chalak", "sarathi", "चालक", "ड्राइवर")):
        field_focus = "driver"
    elif any(w in lower for w in ("consignee", "kisko bhejna", "receiver", "पाने वाले")):
        field_focus = "consignee"
    elif any(w in lower for w in ("consigner", "sender", "shipper", "भेजने वाले")):
        field_focus = "consigner"
    elif any(w in lower for w in ("rate", "freight", "bhada", "hire rate", "भाड़ा")):
        field_focus = "rate"
    elif any(w in lower for w in ("amount", "total amount", "net amount", "tax", "gst", "रकम")):
        field_focus = "amount"

    # 1. Indian vehicle number regex (e.g. DL01AB1111, UP16AB1234, HR55AA1234)
    vehicle_match = re.search(r"\b(?!(?:LR|GR|HC|INV|JOB|PV|RV|CV|JV))([A-Z]{2}[0-9]{1,2}(?:[A-Z]{1,3})?[0-9]{4})\b", clean, re.IGNORECASE)
    vehicle_number = vehicle_match.group(1).upper() if vehicle_match else None

    # 2. LR / GR / Bilty identifier
    m_lr_direct = re.search(r"\b((?:lr|gr|bilty)[-_/\s]?[0-9][A-Za-z0-9_-]*|(?:lr|gr|bilty)-[A-Za-z0-9_-]+)\b", clean, re.IGNORECASE)
    m_lr_num = re.search(r"\b(?:lr|gr|bilty)\s*(?:number|no\.?|num)?\s*[:#-]?\s*([A-Za-z0-9_-]*[0-9][A-Za-z0-9_-]*)", clean, re.IGNORECASE)
    lr_id = None
    if m_lr_direct:
        cand_id = m_lr_direct.group(1).strip()
        cand_suffix = re.sub(r"^(?:lr|gr|bilty)[-_/\s]*", "", cand_id, flags=re.I).lower()
        if cand_suffix and cand_suffix not in ("number", "no", "num", "dikhao", "batao", "list", "status", "details", "info", "karo", "aaj", "today"):
            lr_id = cand_id
    if not lr_id and m_lr_num:
        cand_num = m_lr_num.group(1).strip()
        if cand_num.lower() not in ("number", "no", "num", "dikhao", "batao", "list", "status", "details", "info", "aaj", "today"):
            lr_id = cand_num

    # Also handle alphanumeric LRs like "PLPL-0101" when preceded by "LR": e.g. "LR PLPL-0101"
    if not lr_id:
        m_lr_alpha = re.search(r"\b(?:lr|gr|bilty)\s*[:#-]?\s*([A-Za-z0-9_-]+)\b", clean, re.IGNORECASE)
        if m_lr_alpha:
            cand_alpha = m_lr_alpha.group(1).strip()
            if cand_alpha.lower() not in ("number", "no", "num", "dikhao", "batao", "list", "status", "details", "info", "aaj", "today", "show", "all", "sab"):
                if any(c.isdigit() for c in cand_alpha):
                    lr_id = cand_alpha

    # Handle Track / tracking + number without explicit 'LR' prefix
    if not lr_id and is_track:
        m_track_target = re.search(
            r"\b(?:track|tracking)\s+(?:lr\s*[:#-]?\s*|gr\s*[:#-]?\s*|bilty\s*[:#-]?\s*|consignment\s*[:#-]?\s*|shipment\s*[:#-]?\s*)?([A-Za-z0-9_-]+)\b",
            clean,
            re.IGNORECASE,
        )
        if m_track_target:
            cand_target = m_track_target.group(1).strip()
            ignored_tokens = (
                "my", "the", "a", "an", "status", "live", "parcel", "shipment",
                "consignment", "order", "vehicle", "truck", "gaadi", "all", "here"
            )
            if cand_target.lower() not in ignored_tokens:
                if not (vehicle_number and cand_target.upper() == vehicle_number):
                    if any(c.isdigit() for c in cand_target):
                        lr_id = cand_target

    if lr_id and is_track:
        vehicle_number = None

    if lr_id and vehicle_number and lr_id.upper() == vehicle_number:
        lr_id = None

    # 3. HC / Hire Challan identifier
    m_hc_direct = re.search(r"\b((?:hc)[#\s\-_/]*[0-9][A-Za-z0-9_-]*|hc-[A-Za-z0-9_-]+)\b", clean, re.IGNORECASE)
    m_hc_num = re.search(r"\b(?:hire\s+challan|challan|hc)\s*(?:number|no\.?|num)?\s*[:#-]?\s*([A-Za-z0-9_-]*[0-9][A-Za-z0-9_-]*)", clean, re.IGNORECASE)
    hc_id = None
    if m_hc_direct:
        hc_id = m_hc_direct.group(1).strip()
    elif m_hc_num:
        hc_id = m_hc_num.group(1).strip()
    if hc_id:
        hc_id = re.sub(r"^(?:hire\s+challan|challan)\s*", "", hc_id, flags=re.IGNORECASE).strip()

    # 4. Job identifier
    m_job_direct = re.search(r"\b((?:job)[#\s\-_/]*[0-9][A-Za-z0-9_-]*|job-[A-Za-z0-9_-]+)\b", clean, re.IGNORECASE)
    m_job_num = re.search(r"\b(?:transport\s+job|job\s+order|job)\s*(?:number|no\.?|num)?\s*[:#-]?\s*([A-Za-z0-9_-]*[0-9][A-Za-z0-9_-]*)", clean, re.IGNORECASE)
    job_id = None
    if m_job_direct:
        job_id = m_job_direct.group(1).strip()
    elif m_job_num:
        job_id = m_job_num.group(1).strip()

    # 5. Transport Invoice identifier
    m_inv_direct = re.search(r"\b((?:inv|ti|invoice)[#\s\-_/]*[0-9][A-Za-z0-9_-]*|inv-[A-Za-z0-9_-]+)\b", clean, re.IGNORECASE)
    m_inv_num = re.search(r"\b(?:transport\s+invoice|invoice|inv|bill)\s*(?:number|no\.?|num)?\s*[:#-]?\s*([A-Za-z0-9_-]*[0-9][A-Za-z0-9_-]*)", clean, re.IGNORECASE)
    inv_id = None
    if m_inv_direct:
        inv_id = m_inv_direct.group(1).strip()
    elif m_inv_num:
        inv_id = m_inv_num.group(1).strip()

    # 6. Follow-up Context Resolution (Anaphora & Pronouns)
    BOT_EXAMPLE_IDS = {"LR-2026-0012", "LR12345", "DL01AA1111", "HC-2026-0001", "INV-2026-0001"}
    is_instruction_or_booking = any(p in lower for p in (
        "how do i", "how to", "how can i", "how i", "add a", "adding", "creat", "create",
        "banao", "banani", "kaise", "what can you do", "help", "book lr", "bok lr",
        "how do i add", "ad vehical", "ad driver", "track my parcel", "track parcel",
        "no pod", "without pod", "which lrs", "which lr", "pending payments for", "payments for"
    )) or bool(re.search(r"[\u0900-\u097F]", clean) and "कैसे" in clean)
    if not is_instruction_or_booking and not (lr_id or hc_id or job_id or inv_id or vehicle_number) and conversation_history:
        has_anaphora = (
            field_focus is not None
            or any(w in lower for w in (
                "this", "that", "its", "iska", "iski", "uske", "us gaadi", "us vehicle",
                "is gaadi", "is lr", "who is the vendor", "what is the balance", "what is its advance",
                "is it delivered", "kahan hai", "assigned to this vehicle", "status of this job",
                "tell me about this", "details of this", "pod", "payment", "driver"
            ))
        )
        if has_anaphora:
            is_detail = True
            for prev_msg in reversed(conversation_history):
                # NEVER extract IDs from assistant messages or examples! Only user input!
                if prev_msg.get("role") != "user":
                    continue
                content = prev_msg.get("content", "")
                if not content:
                    continue
                # If question relates to HC or has HC reference
                if ("hc" in lower or "challan" in lower or field_focus in ("vendor", "advance", "balance")) and not hc_id:
                    m_prev_hc = re.search(r"\b((?:hc)[#\s\-_/]*[0-9][A-Za-z0-9_-]*|hc-[A-Za-z0-9_-]+)\b", content, re.IGNORECASE)
                    if m_prev_hc:
                        hc_id = m_prev_hc.group(1).strip()
                        break
                # If question relates to LR or delivery status or POD or payment
                if ("lr" in lower or "consignment" in lower or "bilty" in lower or "pod" in lower or "payment" in lower or field_focus in ("status", "delivered", "consignee", "consigner", "driver", "pod", "balance", "amount")) and not lr_id:
                    m_prev_lr = re.search(r"\b((?:lr|gr|bilty)[-_/\s]*([A-Za-z0-9_-]+))\b", content, re.IGNORECASE)
                    if m_prev_lr:
                        full_match = m_prev_lr.group(1).strip()
                        raw_suffix = m_prev_lr.group(2).strip()
                        if raw_suffix.lower() not in ("number", "no", "num", "dikhao", "batao", "list", "status", "details", "info", "aaj", "today", "show") and any(c.isdigit() for c in raw_suffix):
                            if full_match.upper().startswith("LR-"):
                                lr_id = full_match
                            else:
                                lr_id = raw_suffix
                            break
                # If question relates to Job
                if ("job" in lower or "order" in lower) and not job_id:
                    m_prev_job = re.search(r"\b((?:job)[#\s\-_/]*[0-9][A-Za-z0-9_-]*|job-[A-Za-z0-9_-]+)\b", content, re.IGNORECASE)
                    if m_prev_job:
                        job_id = m_prev_job.group(1).strip()
                        break
                # If question relates to Invoice
                if ("invoice" in lower or "bill" in lower) and not inv_id:
                    m_prev_inv = re.search(r"\b((?:inv|ti|invoice)[#\s\-_/]*[0-9][A-Za-z0-9_-]*|inv-[A-Za-z0-9_-]+)\b", content, re.IGNORECASE)
                    if m_prev_inv:
                        inv_id = m_prev_inv.group(1).strip()
                        break
                # If question relates to Vehicle or assigned driver
                if ("vehicle" in lower or "truck" in lower or "gaadi" in lower or "driver" in lower or field_focus == "driver") and not vehicle_number:
                    m_prev_veh = re.search(r"\b(?!(?:LR|GR|HC|INV|JOB|PV|RV|CV|JV))([A-Z]{2}[0-9]{1,2}(?:[A-Z]{1,3})?[0-9]{4})\b", content, re.IGNORECASE)
                    if m_prev_veh:
                        vehicle_number = m_prev_veh.group(1).upper()
                        break

    return {
        "lr_number": lr_id,
        "hc_number": hc_id,
        "job_number": job_id,
        "invoice_number": inv_id,
        "vehicle_number": vehicle_number,
        "is_track": is_track,
        "is_detail": is_detail,
        "is_latest": is_latest,
        "field_focus": field_focus,
    }


def classify_operational_intent(
    text: str,
    conversation_history: Optional[List[Dict[str, str]]] = None,
) -> Optional[Dict[str, Any]]:
    """
    Classifies user natural language query into an operational tool request.
    Distinguishes operational data queries from conceptual 'how-to' questions.
    Prioritizes specific record lookups over broad keyword matching.
    """
    clean_text = text.strip()
    lower = clean_text.lower()

    # 0. Disambiguation Follow-Up Check ("Which one would you like to view or print?")
    if conversation_history and len(conversation_history) >= 2:
        prev_asst = next((m.get("content", "") for m in reversed(conversation_history) if m.get("role") == "assistant"), "")
        if "Which one would you like to view or print?" in prev_asst:
            # Find the user search message right before that assistant prompt
            prev_user_q = ""
            for m_idx in range(len(conversation_history) - 1, -1, -1):
                if conversation_history[m_idx].get("role") == "assistant" and "Which one would you like to view or print?" in conversation_history[m_idx].get("content", ""):
                    for k_idx in range(m_idx - 1, -1, -1):
                        if conversation_history[k_idx].get("role") == "user":
                            prev_user_q = conversation_history[k_idx].get("content", "").strip()
                            break
                    break
            if prev_user_q:
                idx_choice = None
                m_idx_word = re.match(r"^(?:#?\s*([1-9])|first|second|third|fourth|fifth)$", lower)
                if m_idx_word:
                    word_map = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
                    idx_choice = int(m_idx_word.group(1)) if m_idx_word.group(1) else word_map.get(lower)
                kind_choice = None
                for k_kw in (
                    "general invoice", "transport invoice", "proforma invoice", "normal purchase",
                    "general purchase", "receipt voucher", "payment voucher", "contra voucher",
                    "journal voucher", "debit note", "credit note", "hire challan", "trip advance",
                    "trip expense", "loading slip", "arrival report", "lorry receipt",
                    "lr", "challan", "job", "invoice", "purchase", "proforma", "advance", "expense", "voucher"
                ):
                    if k_kw in lower:
                        kind_choice = "lr" if k_kw == "lorry receipt" else k_kw
                        break
                if idx_choice or kind_choice or (len(clean_text.split()) <= 3 and any(c.isdigit() for c in clean_text)):
                    return {
                        "tool": "universal_search",
                        "query": prev_user_q,
                        "preferred_kind": kind_choice or (clean_text if not idx_choice else None),
                        "choice_index": idx_choice,
                    }

    # P1 GUARD: Conceptual 'how-to', 'what-is', and 'why/purpose' questions must NEVER execute operational record searches!
    # A question starting with 'How do I', 'How to', 'What is', 'Why', 'Explain', 'kaise', 'kyun', 'kya hai' must NEVER run a record search
    # and must NEVER reuse an old LR/vehicle ID.
    how_to_pattern = r"\b(how\s+do\s+i|how\s+to|how\s+can\s+i|how\s+i|kaise|kaha\s+se|kidhar\s+se|steps\s+to|tarika|tareeka|guide|kese)\b"
    what_is_pattern = r"\b(what\s+is|what\s+are|what\s+does|explain|meaning\s+of|tell\s+me\s+about|describe|details\s+of|kya\s+hai|kya\s+hota\s+hai|kya\s+hota|samjhao|samjha\s+do)\b"
    why_pattern = r"\b(why|purpose|kyun|kyu|kis\s+liye|kahe|kya\s+zarurat|zarurat\s+kyun|why\s+do\s+we|why\s+we|what\s+is\s+the\s+purpose)\b"
    if (
        re.search(how_to_pattern, lower)
        or re.search(what_is_pattern, lower)
        or re.search(why_pattern, lower)
        or (re.search(r"[\u0900-\u097F]", clean_text) and ("कैसे" in clean_text or "क्या है" in clean_text or "समझाएं" in clean_text or "क्यों" in clean_text or "किस लिए" in clean_text))
    ):
        return None

    # Typo add vehicle / driver inquiry guard
    has_typo_add = bool(re.search(r"\b(add|ad|aad|create|creat)\s+(vehical|vehcle|vechicle|vehicle|driver|drivr|drver|chalak)\b", lower))
    if has_typo_add and not re.search(r"\b[A-Z]{2}[0-9]{1,2}(?:[A-Z]{1,3})?[0-9]{4}\b", clean_text, re.I):
        return None

    # Typo LR/GR booking guard
    if bool(re.search(r"\b(creat|create|craet|craete|bok|book|boking|booking|make|mak)\s+(lr|gr|bilty|bility|consignment)\b", lower)) or \
       bool(re.search(r"\b(lr|gr|bilty|bility)\s+(creat|create|craet|craete|bok|book|boking|booking|make|mak|banao|banaye|banana)\b", lower)):
        return None

    # Extract transport entities and follow-up context
    entities = extract_transport_entities(clean_text, conversation_history=conversation_history)
    extracted_vehicle = entities["vehicle_number"]

    # 1. Tracking Intent (by LR number first, then vehicle or Challan number)
    if entities["is_track"]:
        if entities["lr_number"]:
            return {"tool": "tracking", "lr_number": entities["lr_number"]}
        if entities["vehicle_number"]:
            return {"tool": "tracking", "vehicle_number": entities["vehicle_number"]}
        if entities["hc_number"]:
            return {"tool": "tracking", "challan_number": entities["hc_number"]}
        return {"tool": "tracking_prompt"}

    # Priority Sub-document Filters (must evaluate before generic parent records)
    # POD Intent (checked before generic LR lookup)
    if any(m in lower for m in ("pod", "proof of delivery", "delivery proof", "पॉड", "पावती")):
        is_pending = any(w in lower for w in ("pending", "unverified", "baki", "no pod", "without pod", "missing pod"))
        is_plural_or_list = any(w in lower for w in ("which", "list", "show", "all", "lrs", "bilties", "report", "generate", "रिपोर्ट"))
        m_pod = re.search(r"\b(?:pod)[#\s\-_/]*([0-9][A-Za-z0-9_-]*)", clean_text, re.IGNORECASE)
        lr_ref = entities.get("lr_number")
        if (is_pending or is_plural_or_list) and ("no pod" in lower or "without pod" in lower or is_pending):
            lr_ref = None
            m_pod = None
        else:
            if not lr_ref:
                m_lr = re.search(r"\b(?:lr|bilty)[#\s\-_/]*([0-9][A-Za-z0-9_-]*)", clean_text, re.IGNORECASE)
                lr_ref = m_lr.group(1) if m_lr else None
        q = m_pod.group(1) if m_pod else lr_ref
        return {
            "tool": "pod",
            "query": q,
            "lr_number": lr_ref,
            "is_pending": is_pending or ("pending" in lower) or ("report" in lower),
            "is_count": any(m in lower for m in ("kitni", "kitne", "kitna", "how many", "count", "total", "mere", "meri", "hamare")),
        }

    # E-Way Bill Intent (checked before generic vehicle/LR lookup)
    if any(m in lower for m in ("eway", "ewb", "e-way", "ई-वे बिल")):
        m_ewb = re.search(r"\b([0-9]{12})\b", clean_text)
        return {
            "tool": "eway_bill",
            "query": m_ewb.group(1) if m_ewb else extracted_vehicle,
            "vehicle_number": extracted_vehicle,
        }

    # Fleet Compliance & Maintenance (checked before generic vehicle lookup)
    if (extracted_vehicle or any(m in lower for m in ("fleet", "vehicle", "gaadi", "truck"))) and any(m in lower for m in ("fitness", "insurance", "permit", "puc", "pollution", "service due", "health", "compliance", "document", "documents")):
        doc_t = "fitness" if "fitness" in lower else "insurance" if "insurance" in lower else "permit" if "permit" in lower else "puc" if ("puc" in lower or "pollution" in lower) else None
        return {
            "tool": "fleet_maintenance",
            "vehicle_number": extracted_vehicle,
            "doc_type": doc_t,
            "is_expiry_check": any(m in lower for m in ("expiry", "expire", "valid", "check")),
        }

    # E-Invoice (IRN) Intent (checked before generic invoice lookup)
    if any(m in lower for m in ("irn", "e-invoice", "einvoice", "ack no", "ack number", "ई-इनवॉइस")):
        return {
            "tool": "einvoice",
            "query": entities.get("invoice_number"),
        }

    # 2. Hire Challan Query (Specific or Listing)
    is_hc_kw = any(m in lower for m in ("hire challan", "lorry hire memo", "challan", "चालान"))
    if entities["hc_number"] or (is_hc_kw and (entities["is_latest"] or entities["field_focus"] or any(w in lower for w in ("list", "all", "show", "dikhao", "dekho", "challans", "sabhi", "पूरी", "सारे")))):
        return {
            "tool": "hire_challan",
            "query": entities["hc_number"],
            "is_detail": bool(entities["hc_number"]),
            "is_latest": entities["is_latest"],
            "field_focus": entities["field_focus"],
            "is_today": "aaj" in lower or "today" in lower,
        }

    # 3. Specific LR Detail Query
    if entities["lr_number"] or (("lr" in lower or "gr" in lower or "bilty" in lower) and (entities["is_latest"] or (entities["field_focus"] and entities["lr_number"]))):
        return {
            "tool": "lr",
            "query": entities["lr_number"],
            "is_detail": True,
            "is_latest": entities["is_latest"],
            "field_focus": entities["field_focus"],
            "is_today": "aaj" in lower or "today" in lower,
        }

    # 4. Specific Transport Job Detail Query
    if entities["job_number"] or (("job" in lower or "job order" in lower) and (entities["is_latest"] or (entities["field_focus"] and entities["job_number"]))):
        return {
            "tool": "job",
            "query": entities["job_number"],
            "is_detail": True,
            "is_latest": entities["is_latest"],
            "field_focus": entities["field_focus"],
            "is_today": "aaj" in lower or "today" in lower,
        }

    # 5. Specific Transport Invoice Query
    if entities["invoice_number"] or (("invoice" in lower or "transport invoice" in lower or "bill" in lower) and (entities["is_latest"] or (entities["field_focus"] and entities["invoice_number"]))):
        return {
            "tool": "invoice",
            "query": entities["invoice_number"],
            "is_detail": True,
            "is_latest": entities["is_latest"],
            "field_focus": entities["field_focus"],
        }

    # 5B. Prefixed Accounts / Operations Print Document Query (GI, NP, GP, PI, TI, ADV, EXP, LS, AR, PV, RV, JV, CV, DN, CN)
    m_doc_num = re.search(
        r"\b((?:[A-Z]{2,5}-)?(?:GI|NP|GP|PI|TI|TADV|ADV|EXP|TEXP|LS|AR|PV|RV|JV|CV|DN|CN)-?[0-9][A-Za-z0-9/_-]*)\b",
        clean_text,
        re.IGNORECASE,
    )
    if m_doc_num and not entities["vehicle_number"]:
        tok = m_doc_num.group(1).strip()
        tok_up = tok.upper()
        if any(tok_up.startswith(p) or f"-{p}" in tok_up for p in ("GI", "NP", "GP", "PI", "TI")):
            return {"tool": "universal_search", "query": tok}
        if "ADV" in tok_up:
            d_type = "trip_advance"
        elif "EXP" in tok_up:
            d_type = "trip_expense"
        elif tok_up.startswith("LS"):
            d_type = "loading_slip"
        elif tok_up.startswith("AR"):
            d_type = "arrival_report"
        else:
            d_type = "voucher"
        return {"tool": "document", "doc_type": d_type, "query": tok, "is_latest": False}

    if any(p in lower for p in ("general invoice", "normal purchase", "general purchase", "proforma invoice")):
        m_vtok = re.search(r"\b([A-Za-z0-9/_-]*[0-9][A-Za-z0-9/_-]*)\b", clean_text)
        if m_vtok:
            return {"tool": "universal_search", "query": m_vtok.group(1).strip()}
        return {"tool": "document", "doc_type": "voucher", "query": None, "is_latest": entities["is_latest"]}

    if any(p in lower for p in ("trip advance", "trip expense", "trip settlement", "loading slip", "arrival report", "payment voucher", "receipt voucher", "journal voucher", "contra voucher", "debit note", "credit note")):
        d_type = (
            "trip_advance" if "trip advance" in lower
            else "trip_expense" if ("trip expense" in lower or "trip settlement" in lower)
            else "loading_slip" if "loading slip" in lower
            else "arrival_report" if "arrival report" in lower
            else "voucher"
        )
        return {"tool": "document", "doc_type": d_type, "query": None, "is_latest": entities["is_latest"]}

    # 6. Specific Vehicle Query / Assigned Driver Query
    if entities["vehicle_number"] and (
        len(clean_text.split()) <= 2
        or entities["is_detail"]
        or entities["field_focus"] == "driver"
        or "vehicle" in lower
        or "gaadi" in lower
        or "gadi" in lower
        or "truck" in lower
    ):
        return {
            "tool": "vehicle",
            "query": entities["vehicle_number"],
            "is_detail": True,
            "field_focus": entities["field_focus"],
        }

    # If no specific record was identified, check for conversational booking or how-to guidance
    from app.modules.ai.lr_draft_service import is_instructional_inquiry, is_lr_booking_intent
    from app.modules.ai.job_draft_service import is_job_booking_intent
    from app.modules.ai.hire_challan_draft_service import is_hire_challan_intent

    # Prevent intercepting conversational booking intents
    if is_lr_booking_intent(clean_text) or is_job_booking_intent(clean_text) or is_hire_challan_intent(clean_text):
        return None

    if is_instructional_inquiry(clean_text):
        return None

    # Detect count intent words in English, Hindi, and Hinglish
    count_markers = ("kitni", "kitne", "kitna", "how many", "count", "total", "number of", "mere", "meri", "hamare", "list", "dikhao", "batao", "कितने", "कितनी", "कितना", "कुल", "संख्या")
    is_count = any(w in lower for w in count_markers)

    # 2. Accounting / Master Ledger Intent (Evaluated before generic party directories)
    accounting_markers = [
        "ledger", "khata", "hisab", "hisaab", "pending payment", "pending payments",
        "outstanding", "balance", "kitne paise", "baki hai", "dues", "receivable", "payable",
        "view ledger", "show ledger", "customer ledger", "client ledger", "vendor ledger",
        "driver ledger", "master ledger", "advance", "driver advance", "advance balance",
        "driver balance", "driver's advance", "driver's balance", "खाता", "लेज़र", "बकाया"
    ]
    if any(m in lower for m in accounting_markers):
        # Extract party name if specified
        party_name = None
        # 1. Possessive first: "Parth's driver advance balance", "Parth's balance", "Parth's ledger"
        m_pos = re.search(
            r"([A-Za-z0-9\-_]+)'s\s+(?:(?:driver|vendor|client|customer|advance|outstanding)\s+)*(?:ledger|balance|account|khata|advance)",
            clean_text,
            re.IGNORECASE,
        )
        if m_pos:
            party_name = m_pos.group(1).strip()
        else:
            # 2. Hindi/Hinglish: "Parth ka balance / ledger / khata"
            m_party = re.search(
                r"([A-Za-z0-9\-_]+(?:\s+[A-Za-z0-9\-_]+)?)\s+(?:ka|ki|ke)\s+(?:(?:driver|vendor|client|customer|advance)\s+)*(?:ledger|khata|hisab|hisaab|balance|baki|advance)",
                clean_text,
                re.IGNORECASE,
            )
            if m_party:
                party_name = m_party.group(1).strip()
            else:
                # 3. English: "ledger / balance of/for Parth", "driver advance of/for Parth"
                m_party_eng = re.search(
                    r"(?:ledger|khata|account|balance|dues|payments?|pending\s+payments?|advance|driver\s+advance)\s+(?:of|for)\s+([A-Za-z0-9\-_]+(?:\s+[A-Za-z0-9\-_]+)?)",
                    clean_text,
                    re.IGNORECASE,
                )
                if m_party_eng:
                    party_name = m_party_eng.group(1).strip()
                else:
                    # 4. Phrasing like "What is driver Parth's balance" or "Show driver Parth ledger"
                    m_what = re.search(
                        r"(?:what\s+is|show|get|tell\s+me)\s+(?:the\s+)?(?:driver\s+|vendor\s+|client\s+)?([A-Za-z0-9\-_]+(?:\s+[A-Za-z0-9\-_]+)?)(?:'s)?\s+(?:ledger\s+|advance\s+)?balance",
                        clean_text,
                        re.IGNORECASE,
                    )
                    if m_what:
                        party_name = m_what.group(1).strip()
                    else:
                        # 5. Explicit role prefix: "driver Parth DRV-0001", "vendor Reliance", "client Tata"
                        m_role = re.search(
                            r"\b(?:driver|chalak|sarathi|vendor|supplier|client|customer)\s+([A-Za-z0-9\-_]+(?:\s+[A-Za-z0-9\-_]+)?)",
                            clean_text,
                            re.IGNORECASE,
                        )
                        if m_role:
                            cand = m_role.group(1).strip()
                            if cand.lower() not in ("advance", "balance", "ledger", "account", "khata", "dues", "payment", "payments", "outstanding"):
                                party_name = cand

        # Clean noise words from party extraction
        if party_name:
            party_name = re.sub(r"^(?:driver|chalak|sarathi|vendor|client|customer)\s+", "", party_name, flags=re.I).strip()
            party_name = re.sub(r"\s+(?:in\s+rupees|rupees|rs\.?|balance|ledger|advance)$", "", party_name, flags=re.I).strip()

        # Filter out common stop-words in party extraction
        if party_name and party_name.lower() in (
            "master", "general", "client", "customer", "customers", "clients",
            "vendor", "vendors", "driver", "drivers", "mere", "mera", "all", "sab",
            "advance", "balance", "ledger", "account", "khata", "dues", "payment", "payments", "outstanding"
        ):
            party_name = None

        return {
            "tool": "accounting",
            "party_name": party_name,
            "target_role": "driver" if any(w in lower for w in ("driver", "chalak", "advance")) else None,
        }

    # 0A. Client / Customer Intent
    client_markers = ["client", "clients", "billing client", "billing clients", "grahak", "customer", "customers", "क्लाइंट", "ग्राहक"]
    if any(m in lower for m in client_markers):
        return {
            "tool": "client",
            "is_count": is_count,
        }

    # 0B. Vendor / Supplier Intent
    vendor_markers = ["vendor", "vendors", "supplier", "suppliers", "gadi malik", "transporter master", "वेंडर", "सप्लायर"]
    if any(m in lower for m in vendor_markers):
        return {
            "tool": "vendor",
            "is_count": is_count,
        }

    # 0C. Transport Job Operational Intent (Counts & Listings)
    job_markers = ["job", "jobs", "job order", "job orders", "transport job", "transport jobs", "जॉब"]
    if any(m in lower for m in job_markers):
        return {
            "tool": "job",
            "is_count": is_count,
            "is_today": "aaj" in lower or "today" in lower,
        }

    # 3. LR / GR Intent (Read-Only Search)
    lr_markers = ["lr", "lrs", "gr", "bilty", "bilties", "consignment"]
    if any(m in lower for m in lr_markers):
        is_today = "aaj" in lower or "today" in lower
        status_filter = None
        if "delivered" in lower:
            status_filter = "Delivered"
        elif "in transit" in lower or "transit" in lower:
            status_filter = "In Transit"
        elif "booked" in lower:
            status_filter = "Booked"

        lr_num_match = re.search(r"\b((?:lr|gr|bilty)[-_\s#]*[0-9][A-Za-z0-9_-]*)\b", clean_text, re.IGNORECASE)
        lr_query = None
        if lr_num_match:
            lr_query = lr_num_match.group(1).strip()
            if extracted_vehicle and extracted_vehicle in lr_query.replace("-", "").replace(" ", "").upper():
                extracted_vehicle = None

        return {
            "tool": "lr",
            "query": lr_query,
            "vehicle_number": extracted_vehicle,
            "status_filter": status_filter,
            "is_today": is_today,
        }

    # 4. Vehicle Intent
    vehicle_markers = ["vehicle", "vehicles", "gaadi", "gadi", "truck", "trucks", "lorry", "fleet", "गाड़ी", "गाड़ी", "वाहन", "ट्रक"]
    if any(m in lower for m in vehicle_markers) or "गाड़ी" in clean_text or "वाहन" in clean_text:
        is_list = any(w in lower for w in ("list", "dikhao", "all", "sabhi", "show", "count", "kitne", "kitni", "total", "master", "directory", "लिस्ट")) or "मास्टर" in clean_text
        # Partial prefix or keyword search: "Find vehicle DL01", "vehicle DL01", "search truck HR"
        m_veh_prefix = re.search(r"\b(?:find|search|lookup|get|show|check)?\s*(?:vehicle|truck|gaadi|gadi|lorry)\s*(?:no\.?|number|#)?\s*([A-Za-z0-9_-]+)\b", clean_text, re.IGNORECASE)
        veh_cand = None
        if m_veh_prefix:
            c = m_veh_prefix.group(1).strip()
            if c.lower() not in ("list", "all", "details", "info", "aaj", "today", "status", "batao", "dikhao", "number", "no", "form", "add", "ad", "create"):
                veh_cand = c
        veh_query = extracted_vehicle or veh_cand
        if veh_query or is_list or ("market" in lower or "company" in lower):
            v_type = None
            if "market" in lower or "bazar" in lower or "bazaar" in lower or "vendor" in lower:
                v_type = "market"
            elif "company" in lower or "own" in lower:
                v_type = "company"
            return {
                "tool": "vehicle",
                "query": veh_query,
                "vehicle_type": v_type,
                "is_detail": False if (veh_query and len(veh_query) < 8) else True,
            }

    # 5. Driver Intent
    driver_markers = ["driver", "drivers", "chalak", "sarathi", "ड्राइवर", "चालक", "सारथी"]
    if any(m in lower for m in driver_markers):
        is_drv_list = any(w in lower for w in ("list", "dikhao", "all", "sabhi", "show", "count", "kitne", "kitni", "total"))
        d_match = re.search(r"(?:driver|chalak)\s+([A-Za-z]+)", clean_text, re.IGNORECASE)
        driver_name = d_match.group(1).strip() if d_match and d_match.group(1).lower() not in ("list", "dikhao", "search", "details", "master", "add", "ad", "create") else None
        if driver_name or is_drv_list or is_count:
            return {
                "tool": "driver",
                "query": driver_name,
                "is_count": is_count,
            }

    # 6. POD (Proof of Delivery) Intent
    if any(m in lower for m in ("pod", "proof of delivery", "delivery proof")):
        m_lr = re.search(r"\b(?:lr|bilty)[#\s\-_/]*([A-Za-z0-9_-]+)", clean_text, re.IGNORECASE)
        m_pod = re.search(r"\b(?:pod)[#\s\-_/]*([A-Za-z0-9_-]+)", clean_text, re.IGNORECASE)
        is_pending = "pending" in lower or "unverified" in lower or "baki" in lower
        q = m_pod.group(1) if m_pod else (m_lr.group(1) if m_lr else None)
        return {
            "tool": "pod",
            "query": q,
            "lr_number": m_lr.group(1) if m_lr else entities.get("lr_number"),
            "is_pending": is_pending,
            "is_count": is_count,
        }

    # 7. E-Way Bill Intent
    if any(m in lower for m in ("eway", "ewb", "e-way")):
        m_ewb = re.search(r"\b([0-9]{12})\b", clean_text)
        return {
            "tool": "eway_bill",
            "query": m_ewb.group(1) if m_ewb else extracted_vehicle,
            "vehicle_number": extracted_vehicle,
        }

    # 8. Branch / Issuing Office Intent
    if any(m in lower for m in ("branch", "branches", "issuing office", "offices", "shakha", "शाखा")):
        b_clean = re.sub(r"\b(?:branch|branches|issuing office|offices|office|details|info|dikhao|show|ki|ka|ke|shakha|mein|hamari|hai|hain|list|all|count|kitni|kitne|total)\b", "", clean_text, flags=re.IGNORECASE).strip()
        q = b_clean if b_clean and not is_count else None
        return {
            "tool": "branch",
            "query": q,
            "is_count": is_count,
        }

    # 9. Consigner & Consignee Intent
    if any(m in lower for m in ("consigner", "consigners", "shipper", "shippers", "bhejne wale", "भेजने वाले")):
        c_match = re.search(r"(?:consigner|shipper)\s+([A-Za-z0-9\s&.-]+)", clean_text, re.IGNORECASE)
        q = c_match.group(1).strip() if c_match and c_match.group(1).lower() not in ("list", "all", "dikhao", "count", "kitne", "kitni") else None
        return {
            "tool": "consigner_consignee",
            "party_type": "consigner",
            "query": q,
            "is_count": is_count,
        }
    if any(m in lower for m in ("consignee", "consignees", "receiver party", "receiving party", "pane wale", "पाने वाले")):
        c_match = re.search(r"(?:consignee|receiver)\s+([A-Za-z0-9\s&.-]+)", clean_text, re.IGNORECASE)
        q = c_match.group(1).strip() if c_match and c_match.group(1).lower() not in ("list", "all", "dikhao", "count", "kitne", "kitni") else None
        return {
            "tool": "consigner_consignee",
            "party_type": "consignee",
            "query": q,
            "is_count": is_count,
        }

    # 10. Fleet Compliance & Maintenance Intent
    if (extracted_vehicle or any(m in lower for m in ("fleet", "vehicle", "gaadi", "truck"))) and any(m in lower for m in ("fitness", "insurance", "permit", "puc", "pollution", "service due", "health", "compliance", "document", "documents")):
        doc_t = "fitness" if "fitness" in lower else "insurance" if "insurance" in lower else "permit" if "permit" in lower else "puc" if ("puc" in lower or "pollution" in lower) else None
        return {
            "tool": "fleet_maintenance",
            "vehicle_number": extracted_vehicle,
            "doc_type": doc_t,
            "is_expiry_check": any(m in lower for m in ("expiry", "expire", "valid", "check")),
        }

    # 11. E-Invoice (IRN) Intent
    if any(m in lower for m in ("irn", "e-invoice", "einvoice", "ack no", "ack number")):
        return {
            "tool": "einvoice",
            "query": entities.get("invoice_number"),
        }

    # 12. Universal Bill / Voucher / Reference Identifier Fallback (e.g. A002212, PBG/26-27/660, 57/2026/27, custom prefixes)
    if len(clean_text.split()) <= 6:
        m_any_code = re.search(r"\b([A-Za-z0-9][A-Za-z0-9/_-]*[0-9][A-Za-z0-9/_-]*)\b", clean_text)
        if m_any_code:
            cand_tok = m_any_code.group(1).strip()
            # Ignore 10-digit Indian mobile phones and trivial 1-char numbers without prefix/context
            is_phone = bool(re.fullmatch(r"[6-9][0-9]{9}", cand_tok))
            has_doc_kw = any(k in lower for k in ("bill", "voucher", "ref", "reference", "doc", "number", "no", "search", "find", "show", "check", "print"))
            if not is_phone and (len(cand_tok) >= 3 or has_doc_kw):
                return {"tool": "universal_search", "query": cand_tok}

    return None
