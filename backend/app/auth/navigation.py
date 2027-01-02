"""
Navigation and Plan Tier configuration.
Decoupled from database connections to allow fast imports and unit testing.
"""
from typing import Any, Optional

PLAN_TIERS = {
    "FREE": 1,
    "PRO": 2,
    "BUSINESS": 3,
    "ENTERPRISE": 4,
    "CUSTOM": 5,
}

MODULE_MIN_TIERS = {
    "home": 1,
    "general": 1,
    "transport": 1,
    "employee_management": 1,
    "accounts": 1,
    "misc": 1,
    "profile": 1,
    "settings": 1,
    "company": 1,
    "api_center": 1,
    "tracking": 2,           # PRO, BUSINESS, ENTERPRISE
    "transport_reports": 2,   # PRO, BUSINESS, ENTERPRISE
    "reports": 2,             # PRO, BUSINESS, ENTERPRISE
    "einvoicing": 3,          # BUSINESS, ENTERPRISE
    "fleet": 3,               # BUSINESS, ENTERPRISE
    "statements": 3,          # BUSINESS, ENTERPRISE
}

FEATURE_MIN_TIERS = {
    "eway_bill": 2,
    "eway_alerts": 2,
    "tracking": 2,
    "fastag_tracking": 2,
    "api_access": 3,
}

ALL_NAVIGATION_MODULES = [
    {
        "id": "home",
        "title": "Home",
        "items": [
            {"feature": "overview", "title": "Overview Dashboard", "href": "/"},
            {"feature": "consignment_360", "title": "Consignment 360°", "href": "/transport/consignment-360"},
            {"feature": "ledger", "title": "Ledger", "href": "/ledger"},
        ],
    },
    {
        "id": "general",
        "title": "General",
        "items": [
            {"feature": "billing_client", "title": "Billing Client", "href": "/general/billing-client"},
            {"feature": "consignee", "title": "Consignee", "href": "/general/consignee"},
            {"feature": "consigner", "title": "Consigner", "href": "/general/consigner"},
            {"feature": "vendor", "title": "Vendor", "href": "/general/vendor"},
            {"feature": "location", "title": "Location", "href": "/general/location"},
            {"feature": "industry", "title": "Industry", "href": "/general/industry"},
            {"feature": "group_company", "title": "Group Company", "href": "/general/group-company"},
            {"feature": "unit", "title": "Unit", "href": "/general/unit"},
            {"feature": "method_of_packing", "title": "Method of Packing", "href": "/general/packing-method"},
            {"feature": "load_type", "title": "Load Type", "href": "/general/load-type"},
            {"feature": "vehicle_type", "title": "Vehicle Type", "href": "/general/vehicle-type"},
        ],
    },
    {
        "id": "transport",
        "title": "Transport",
        "items": [
            {"feature": "jobs", "title": "Job Creation", "href": "/transport/jobs"},
            {"feature": "lr_booking", "title": "GR/LR Booking", "href": "/transport/lr-booking"},
            {"feature": "hire_challan", "title": "Hire Challan", "href": "/transport/hire-challan"},
            {"feature": "own_truck_challan", "title": "Own Truck Challan (OTC)", "href": "/transport/own-truck-challan"},
            {"feature": "drivers", "title": "Manage Driver", "href": "/transport/drivers"},
            {"feature": "company_vehicles", "title": "Company Vehicle", "href": "/transport/company-vehicles"},
            {"feature": "market_vehicles", "title": "Market Vehicle", "href": "/transport/market-vehicles"},
            {"feature": "vehicle_owners", "title": "Vehicle Owner", "href": "/transport/vehicle-owners"},
            {"feature": "arrival_reports", "title": "Arrival Report", "href": "/transport/arrival-reports"},
            {"feature": "pod_records", "title": "POD Records", "href": "/transport/pod-records"},
            {"feature": "loading_slip", "title": "Loading Slip", "href": "/transport/loading-slip"},
            {"feature": "eway_bill", "title": "Update E-Way", "href": "/transport/eway-bill"},
        ],
    },
    {
        "id": "tracking",
        "title": "Tracking",
        "items": [
            {"feature": "fastag_tracking", "title": "FASTag Tracking", "href": "/tracking/fastag"},

            {"feature": "tracking", "title": "Sim Based Tracking", "href": "/tracking/sim"},
            {"feature": "gps_tracking", "title": "GPS Tracking", "href": "/tracking/gps"},
        ],
    },
    {
        "id": "transport-reports",
        "title": "Transport Reports",
        "items": [
            {"feature": "lr_register", "title": "LR Booking Register", "href": "/transport-reports/lr-register"},
            {"feature": "invoice_register", "title": "Invoice Register", "href": "/transport-reports/invoice-register"},
            {"feature": "lr_client_wise", "title": "LR Client-Wise", "href": "/transport-reports/lr-client-wise"},
            {"feature": "hc_register", "title": "Hire Challan Register", "href": "/transport-reports/hc-register"},
            {"feature": "pending_hc", "title": "Pending HC Report", "href": "/transport-reports/pending-hc"},
            {"feature": "otc_register", "title": "OTC Register", "href": "/transport-reports/otc-register"},
            {"feature": "pending_otc", "title": "Pending OTC Report", "href": "/transport-reports/pending-otc"},
            {"feature": "unbilled", "title": "Unbilled Reports", "href": "/transport-reports/unbilled"},
            {"feature": "arrival_register", "title": "Arrival Report Register", "href": "/transport-reports/arrival-register"},
            {"feature": "unused_series", "title": "Unused GR/LR Series", "href": "/transport-reports/unused-series"},
        ],
    },
    {
        "id": "einvoicing",
        "title": "E-Invoicing",
        "items": [
            {"feature": "generate_irn", "title": "Generate IRN", "href": "/einvoicing/generate-irn"},
            {"feature": "irn_list", "title": "IRN Generated List", "href": "/einvoicing/irn-list"},
            {"feature": "cancel_irn", "title": "Cancel IRN", "href": "/einvoicing/cancel-irn"},
            {"feature": "taxpayer", "title": "Taxpayer Details", "href": "/einvoicing/taxpayer"},
        ],
    },
    {
        "id": "accounts",
        "title": "Accounts",
        "items": [
            {"feature": "transport_invoice", "title": "Transport Invoice", "href": "/accounts/transport-invoice"},
            {"feature": "general_invoice", "title": "General Invoice", "href": "/accounts/general-invoice"},
            {"feature": "proforma_invoice", "title": "Proforma Invoice", "href": "/accounts/proforma-invoice"},
            {"feature": "purchases", "title": "Normal Purchase", "href": "/accounts/normal-purchase"},
            {"feature": "purchases", "title": "General Purchase", "href": "/accounts/general-purchase"},
            {"feature": "receipt_voucher", "title": "Receipt Voucher", "href": "/accounts/receipt-voucher"},
            {"feature": "payment_voucher", "title": "Payment Voucher", "href": "/accounts/payment-voucher"},
            {"feature": "contra_voucher", "title": "Contra Voucher", "href": "/accounts/contra-voucher"},
            {"feature": "credit_debit_notes", "title": "Credit / Debit Note", "href": "/accounts/credit-debit-notes"},
            {"feature": "fastag_ledger", "title": "Fastag Ledger", "href": "/accounts/fastag-ledger"},
            {"feature": "master_ledger", "title": "Master Ledger", "href": "/accounts/master-ledger"},
        ],
    },
    {
        "id": "employee_management",
        "title": "Employee Management",
        "items": [
            {"feature": "employee_master", "title": "Employee Master", "href": "/employee-management/employee-master"},
            {"feature": "employee_imprest", "title": "Employee Imprest", "href": "/employee-management/employee-imprest"},
        ],
    },
    {
        "id": "misc",
        "title": "Misc (Masters)",
        "items": [
            {"feature": "primary_group", "title": "Primary Group", "href": "/misc/primary-group"},
            {"feature": "group_in_primary", "title": "Group in Primary", "href": "/misc/group-in-primary"},
            {"feature": "subgroup", "title": "Subgroup in Group", "href": "/misc/subgroup"},
            {"feature": "account", "title": "Ledger / Account", "href": "/misc/account"},
            {"feature": "charge_head", "title": "Charge Head", "href": "/misc/charge-head"},
            {"feature": "tax_category", "title": "Tax Category", "href": "/misc/tax-category"},
        ],
    },
    {
        "id": "reports",
        "title": "Reports (Financial)",
        "items": [
            {"feature": "account_dashboard", "title": "Account Dashboard", "href": "/reports/account-dashboard"},
            {"feature": "daybook", "title": "Daybook", "href": "/reports/daybook"},
            {"feature": "ledger", "title": "Ledger", "href": "/reports/ledger"},
            {"feature": "trial_balance", "title": "Trial Balance", "href": "/reports/trial-balance"},
            {"feature": "balance_sheet", "title": "Balance Sheet", "href": "/reports/balance-sheet"},
            {"feature": "profit_loss", "title": "Profit & Loss", "href": "/reports/profit-loss"},
            {"feature": "sales_register", "title": "Sales Register", "href": "/reports/sales-register"},
            {"feature": "purchase_register", "title": "Purchase Register", "href": "/reports/purchase-register"},
            {"feature": "bank_reconciliation", "title": "Bank Reconciliation", "href": "/reports/bank-reconciliation"},
            {"feature": "special_report", "title": "Special Report", "href": "/reports/special-report"},
        ],
    },
    {
        "id": "statements",
        "title": "Statements",
        "items": [
            {"feature": "gst_output", "title": "GST Output", "href": "/statements/gst-output"},
            {"feature": "gst_input", "title": "GST Input", "href": "/statements/gst-input"},
            {"feature": "os_debtor", "title": "O/S Debtor", "href": "/statements/os-debtor"},
            {"feature": "os_creditor", "title": "O/S Creditor", "href": "/statements/os-creditor"},
            {"feature": "tds_payable", "title": "TDS Payable", "href": "/statements/tds-payable"},
            {"feature": "tds_return", "title": "TDS Return", "href": "/statements/tds-return"},
            {"feature": "opening_balance", "title": "Opening Balance Details", "href": "/statements/opening-balance"},
        ],
    },
    {
        "id": "fleet",
        "title": "Fleet Management",
        "items": [
            {"feature": "trip_expense", "title": "Trip Expense", "href": "/fleet/trip-expense"},
            {"feature": "trip_advance", "title": "Trip Advance", "href": "/fleet/trip-advance"},
            {"feature": "driver_settlement", "title": "Driver Settlement", "href": "/fleet/driver-settlement"},
            {"feature": "fastag_expense", "title": "FASTag Expense", "href": "/fleet/fastag-expense"},
            {"feature": "fastag_expense", "title": "Import FASTag Statement", "href": "/fleet/fastag-import"},
            {"feature": "expense_register", "title": "Trip Expense Register", "href": "/fleet/trip-expense-register"},
            {"feature": "truck_pnl", "title": "Truck-Wise P&L", "href": "/fleet/truck-pnl"},
            {"feature": "driver_ledger", "title": "Driver-Wise Ledger", "href": "/fleet/driver-ledger"},
            {"feature": "trip_profitability", "title": "Trip Profitability & Benchmark", "href": "/fleet/trip-profitability"},
            {"feature": "vehicle_health", "title": "Vehicle Health", "href": "/fleet/vehicle-health"},
            {"feature": "documents", "title": "Vehicle Documents", "href": "/fleet/documents"},
            {"feature": "tyre", "title": "Tyre Management", "href": "/fleet/tyre"},
            {"feature": "service", "title": "Repair & Service", "href": "/fleet/service"},
        ],
    },
    {
        "id": "api_center",
        "title": "API Center",
        "items": [
            {"feature": "eway_bill_api", "title": "E-Way Bill API", "href": "/api-center/eway-bill"},
            {"feature": "gst_api", "title": "GST API", "href": "/api-center/gst"},
            {"feature": "pan_api", "title": "PAN API", "href": "/api-center/pan"},
            {"feature": "rc_api", "title": "RC Verification API", "href": "/api-center/rc"},
            {"feature": "dl_api", "title": "DL Verification API", "href": "/api-center/dl"},
            {"feature": "gps_tracking_api", "title": "GPS Tracking API", "href": "/api-center/gps"},
            {"feature": "fastag_tracking_api", "title": "FASTag Tracking API", "href": "/api-center/fastag"},
            {"feature": "sim_tracking_api", "title": "SIM Based Tracking API", "href": "/api-center/sim"},
        ],
    },
    {
        "id": "company",
        "title": "Company Settings",
        "items": [
            {"feature": "company_details", "title": "Company Details", "href": "/company/details"},
            {"feature": "company_details", "title": "Company Nature", "href": "/company/nature"},
            {"feature": "branch", "title": "Issuing Offices / Branches", "href": "/company/branches"},
            {"feature": "users", "title": "User Management", "href": "/company/users"},
            {"feature": "roles", "title": "Roles & Permissions", "href": "/company/roles"},
        ],
    },
    {
        "id": "settings",
        "title": "Settings",
        "items": [
            {"feature": "series_master", "title": "Series Master", "href": "/settings/series-master"},
            {"feature": "admin_setting", "title": "Admin Setting", "href": "/settings/admin"},
            {"feature": "activity", "title": "User Activity Log", "href": "/settings/activity"},
            {"feature": "email_settings", "title": "Email Settings", "href": "/settings/email-settings"},
        ],
    },
    {
        "id": "profile",
        "title": "Profile",
        "items": [
            {"feature": "account", "title": "User Account", "href": "/profile/account"},
            {"feature": "change_password", "title": "Change Password", "href": "/profile/change-password"},
            {"feature": "monthly_pnl", "title": "Monthly P&L", "href": "/profile/monthly-pnl"},
        ],
    },
]


def get_permissions_schema() -> list:
    """
    Dynamically generates the permissions matrix schema from ALL_NAVIGATION_MODULES.
    Filters out workspace-only views (like 'home') and normalizes module & feature identifiers.
    Any new menu item added to ALL_NAVIGATION_MODULES will automatically appear in Edit Role & Permissions.
    """
    schema = []
    for mod in ALL_NAVIGATION_MODULES:
        if mod.get("id") == "home":
            continue

        norm_mod_id = mod["id"].replace("-", "_")
        features = []
        for it in mod.get("items", []):
            feat_id = it.get("feature", "")
            if norm_mod_id == "tracking" and feat_id == "tracking":
                feat_id = "sim_tracking"
            features.append({
                "id": feat_id,
                "label": it.get("title", feat_id),
            })

        schema.append({
            "id": norm_mod_id,
            "title": mod.get("title", norm_mod_id),
            "features": features,
        })
    return schema


def build_user_navigation(
    current_user: Any,
    tenant: Any,
    active_office_id: Optional[int] = None,
) -> list:
    """
    Builds data-driven sidebar navigation filtered by both tenant plan entitlements
    and user's active RBAC permissions per rules.md §5 and architecture.md §5–6.
    Includes plan tier hierarchy so higher-tier plans inherit lower-tier features.
    """
    user_plan_code = (tenant.plan.code or "FREE").upper().strip() if (tenant and tenant.plan) else "FREE"
    user_tier = PLAN_TIERS.get(user_plan_code, 1)

    entitled_modules = set()
    disabled_features = set()
    if tenant and tenant.plan and tenant.plan.entitlements:
        for ent in tenant.plan.entitlements:
            if ent.is_enabled:
                if ent.limit_value.lower() in ("true", "1", "yes"):
                    if ent.feature_key.startswith("module_"):
                        entitled_modules.add(ent.feature_key[len("module_"):])
                    if ent.feature_key == "module_all":
                        entitled_modules.add("all")
                elif ent.limit_value.lower() in ("false", "0", "no"):
                    if ent.feature_key.startswith("feature_"):
                        disabled_features.add(ent.feature_key[len("feature_"):])

    def is_module_entitled(mod_id: str) -> bool:
        norm = mod_id.replace("-", "_").lower()
        if norm in ("home", "profile", "company"):
            return True
        if "all" in entitled_modules or norm in entitled_modules:
            return True
        min_tier = MODULE_MIN_TIERS.get(norm, 1)
        if user_tier >= min_tier:
            return True
        return False

    def map_item(it: dict) -> dict:
        feat_norm = it["feature"].replace("-", "_").lower()
        min_tier = FEATURE_MIN_TIERS.get(feat_norm, 1)

        if feat_norm in disabled_features and user_tier < min_tier:
            req_plan = "BUSINESS" if min_tier >= 3 else "PRO"
            return {**it, "is_locked": True, "required_plan": req_plan}

        if user_tier < min_tier:
            req_plan = "BUSINESS" if min_tier >= 3 else "PRO"
            return {**it, "is_locked": True, "required_plan": req_plan}

        return {**it, "is_locked": False}

    result = []
    from app.auth.dependencies import is_admin_user, get_effective_role
    is_admin = is_admin_user(current_user)

    allowed_features = set()
    custom_role = get_effective_role(current_user, active_office_id)
    if not is_admin and custom_role and getattr(custom_role, "permissions", None):
        for p in custom_role.permissions:
            if p.is_allowed and p.permission in ("view", "all"):
                mod_norm = p.module.lower().strip()
                feat_norm = p.feature.lower().strip()
                allowed_features.add((mod_norm, feat_norm))
                allowed_features.add((mod_norm.replace("_", "-"), feat_norm))
                allowed_features.add((mod_norm.replace("-", "_"), feat_norm))
                if (mod_norm in ("transport", "home") and feat_norm in ("lr_booking", "jobs", "hire_challan", "consignment_360", "overview")) or mod_norm == "home":
                    allowed_features.add(("home", "consignment_360"))
                    allowed_features.add(("transport", "consignment_360"))
                if (mod_norm == "general" and feat_norm == "load_type") or (mod_norm == "transport" and feat_norm == "jobs"):
                    allowed_features.add(("general", "vehicle_type"))
                if mod_norm == "transport" and feat_norm in ("truck_hiring_note", "loading_slip"):
                    allowed_features.add(("transport", "loading_slip"))
                if mod_norm == "transport" and feat_norm in ("hire_challan", "lr_booking"):
                    allowed_features.add(("transport", "own_truck_challan"))
                if mod_norm == "fleet" and feat_norm in ("trip_advance", "trip_expense"):
                    allowed_features.add(("fleet", "driver_settlement"))
                if mod_norm == "fleet" and feat_norm == "truck_pnl":
                    allowed_features.add(("fleet", "driver_ledger"))
                    allowed_features.add(("fleet", "trip_profitability"))
                if mod_norm in ("tracking", "transport") and feat_norm in ("tracking", "sim_tracking"):
                    allowed_features.add(("tracking", "tracking"))
                    allowed_features.add(("tracking", "sim_tracking"))
                    allowed_features.add(("transport", "tracking"))
                if mod_norm in ("tracking", "transport") and feat_norm in ("fastag_tracking", "fastag"):
                    allowed_features.add(("tracking", "fastag_tracking"))
                    allowed_features.add(("transport", "fastag_tracking"))
                if mod_norm in ("company", "settings") and feat_norm in ("users", "roles"):
                    allowed_features.add(("company", feat_norm))
                    allowed_features.add(("settings", feat_norm))
                if mod_norm in ("company", "profile") and feat_norm in ("company", "company_details"):
                    allowed_features.add(("company", "company_details"))
                    allowed_features.add(("profile", "company"))
                if mod_norm in ("company", "profile") and feat_norm == "branch":
                    allowed_features.add(("company", "branch"))
                    allowed_features.add(("profile", "branch"))
                if mod_norm in ("settings", "profile") and feat_norm in ("email", "email_settings"):
                    allowed_features.add(("settings", "email_settings"))
                    allowed_features.add(("profile", "email"))
                    allowed_features.add(("profile", "email_settings"))
                if mod_norm in ("api_center", "api-center", "company"):
                    if feat_norm in ("eway_bill_api", "eway_bill", "ewb"):
                        allowed_features.add(("api_center", "eway_bill_api"))
                        allowed_features.add(("api-center", "eway_bill_api"))
                    elif feat_norm in ("gst_api", "gst"):
                        allowed_features.add(("api_center", "gst_api"))
                        allowed_features.add(("api-center", "gst_api"))
                    elif feat_norm in ("pan_api", "pan"):
                        allowed_features.add(("api_center", "pan_api"))
                        allowed_features.add(("api-center", "pan_api"))
                    elif feat_norm in ("fastag_tracking_api", "fastag_tracking", "fastag"):
                        allowed_features.add(("api_center", "fastag_tracking_api"))
                        allowed_features.add(("api-center", "fastag_tracking_api"))
                    elif feat_norm in ("gps_tracking_api", "gps_tracking", "gps"):
                        allowed_features.add(("api_center", "gps_tracking_api"))
                        allowed_features.add(("api-center", "gps_tracking_api"))
                    elif feat_norm in ("sim_tracking_api", "sim_tracking", "sim"):
                        allowed_features.add(("api_center", "sim_tracking_api"))
                        allowed_features.add(("api-center", "sim_tracking_api"))

    for mod in ALL_NAVIGATION_MODULES:
        entitled = is_module_entitled(mod["id"])

        if not entitled:
            if is_admin:
                min_tier = MODULE_MIN_TIERS.get(mod["id"].replace("-", "_").lower(), 2)
                required_plan = "ENTERPRISE" if min_tier >= 4 else "BUSINESS" if min_tier >= 3 else "PRO"
                result.append({
                    "id": mod["id"],
                    "title": mod["title"],
                    "is_locked": True,
                    "required_plan": required_plan,
                    "items": [
                        {**it, "is_locked": True, "required_plan": required_plan} for it in mod["items"]
                    ],
                })
            continue

        if is_admin:
            result.append({
                "id": mod["id"],
                "title": mod["title"],
                "is_locked": False,
                "items": [
                    map_item(it) for it in mod["items"]
                ],
            })
        else:
            if mod["id"] == "home":
                result.append({**mod, "is_locked": False})
            elif mod["id"] == "profile":
                allowed_items = [
                    map_item(it) for it in mod["items"]
                    if it["feature"] in ("account", "change_password")
                    or (mod["id"], it["feature"]) in allowed_features
                    or ("profile", it["feature"]) in allowed_features
                    or (it["feature"] == "branch" and (("company", "branch") in allowed_features or ("profile", "branch") in allowed_features))
                    or (it["feature"] == "email" and (("profile", "email") in allowed_features or ("settings", "admin_setting") in allowed_features))
                    or (it["feature"] == "monthly_pnl" and (("profile", "monthly_pnl") in allowed_features or ("reports", "profit_loss") in allowed_features))
                ]
                if allowed_items:
                    result.append({"id": mod["id"], "title": mod["title"], "is_locked": False, "items": allowed_items})
            elif mod["id"] in ("api_center", "api-center"):
                allowed_items = [
                    map_item(it) for it in mod["items"]
                    if (mod["id"], it["feature"]) in allowed_features
                    or ("api_center", it["feature"]) in allowed_features
                    or ("api-center", it["feature"]) in allowed_features
                ]
                if allowed_items:
                    result.append({"id": mod["id"], "title": mod["title"], "is_locked": False, "items": allowed_items})
            elif mod["id"] == "company":
                allowed_items = [
                    map_item(it) for it in mod["items"]
                    if (mod["id"], it["feature"]) in allowed_features
                    or (it["feature"] == "company_details" and ("profile", "company") in allowed_features)
                    or (it["feature"] == "branch" and ("profile", "branch") in allowed_features)
                    or (it["feature"] in ("users", "roles") and (("settings", it["feature"]) in allowed_features or ("company", it["feature"]) in allowed_features))
                ]
                if allowed_items:
                    result.append({"id": mod["id"], "title": mod["title"], "is_locked": False, "items": allowed_items})
            elif mod["id"] == "tracking":
                allowed_items = [
                    map_item(it) for it in mod["items"]
                    if (mod["id"], it["feature"]) in allowed_features
                    or ("tracking", it["feature"]) in allowed_features
                    or (it["feature"] in ("sim_tracking", "tracking") and (("tracking", "sim_tracking") in allowed_features or ("tracking", "tracking") in allowed_features or ("transport", "tracking") in allowed_features))
                    or (it["feature"] in ("fastag_tracking", "fastag") and (("tracking", "fastag_tracking") in allowed_features or ("tracking", "fastag") in allowed_features or ("transport", "fastag_tracking") in allowed_features))
                    or (it["feature"] in ("gps_tracking", "gps") and (("tracking", "gps_tracking") in allowed_features or ("tracking", "gps") in allowed_features or ("transport", "gps_tracking") in allowed_features or is_admin))
                ]
                if allowed_items:
                    result.append({"id": mod["id"], "title": mod["title"], "is_locked": False, "items": allowed_items})
            elif mod["id"] in ("transport-reports", "transport_reports"):
                allowed_items = [
                    map_item(it) for it in mod["items"]
                    if (mod["id"], it["feature"]) in allowed_features
                    or ("transport_reports", it["feature"]) in allowed_features
                    or ("transport-reports", it["feature"]) in allowed_features
                ]
                if allowed_items:
                    result.append({"id": mod["id"], "title": mod["title"], "is_locked": False, "items": allowed_items})
            else:
                allowed_items = [
                    map_item(it) for it in mod["items"]
                    if (mod["id"], it["feature"]) in allowed_features
                    or (mod["id"].replace("-", "_"), it["feature"]) in allowed_features
                    or (mod["id"].replace("_", "-"), it["feature"]) in allowed_features
                ]
                if allowed_items:
                    result.append({"id": mod["id"], "title": mod["title"], "is_locked": False, "items": allowed_items})

    return result


