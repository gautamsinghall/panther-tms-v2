from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = None

class UserProfileResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    phone: Optional[str] = None
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Branch Schemas
class BranchBase(BaseModel):
    code: str = Field(..., min_length=2, max_length=50)
    name: str = Field(..., min_length=2, max_length=255)
    city: str = Field("Headquarters", min_length=2, max_length=100)
    state: str = Field("Default State", min_length=2, max_length=100)
    address: Optional[str] = None
    pincode: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account_no: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_branch: Optional[str] = None
    document_notes: Optional[str] = None
    is_head_office: bool = False
    is_active: bool = True

    @model_validator(mode="before")
    @classmethod
    def map_branch_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "branch_code" in data and "code" not in data:
                data["code"] = data["branch_code"]
            if "branch_name" in data and "name" not in data:
                data["name"] = data["branch_name"]
            if "bank_account_number" in data and "bank_account_no" not in data:
                data["bank_account_no"] = data["bank_account_number"]
            if not data.get("city"):
                data["city"] = "Headquarters"
            if not data.get("state"):
                data["state"] = "Default State"
        return data

class BranchCreate(BranchBase):
    pass

class BranchUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=2, max_length=50)
    name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    address: Optional[str] = None
    pincode: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account_no: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_branch: Optional[str] = None
    document_notes: Optional[str] = None
    is_head_office: Optional[bool] = None
    is_active: Optional[bool] = None

    @model_validator(mode="before")
    @classmethod
    def map_branch_update_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "branch_code" in data and "code" not in data:
                data["code"] = data["branch_code"]
            if "branch_name" in data and "name" not in data:
                data["name"] = data["branch_name"]
            if "bank_account_number" in data and "bank_account_no" not in data:
                data["bank_account_no"] = data["bank_account_number"]
        return data

class BranchResponse(BranchBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Company Setting Schemas
class CompanySettingUpdate(BaseModel):
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    gstin: Optional[str] = None
    pan: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    bank_name: Optional[str] = None
    bank_account_no: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_branch: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    signature_url: Optional[str] = None
    signing_authority_name: Optional[str] = None
    signing_authority_designation: Optional[str] = None
    issuing_office: Optional[str] = None
    default_issuing_office_id: Optional[int] = None
    nature_transport: Optional[bool] = None
    nature_packing: Optional[bool] = None
    nature_warehouse: Optional[bool] = None

    @model_validator(mode="before")
    @classmethod
    def map_company_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "bank_account_number" in data and "bank_account_no" not in data:
                data["bank_account_no"] = data["bank_account_number"]
        return data

class CompanySettingResponse(BaseModel):
    id: int
    company_name: str
    gstin: Optional[str] = None
    pan: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account_no: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_branch: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    signature_url: Optional[str] = None
    signing_authority_name: Optional[str] = None
    signing_authority_designation: Optional[str] = None
    issuing_office: Optional[str] = None
    default_issuing_office_id: Optional[int] = None
    nature_transport: bool = True
    nature_packing: bool = False
    nature_warehouse: bool = False
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Email Setting Schemas
class EmailSettingUpdate(BaseModel):
    smtp_host: str
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    sender_email: EmailStr
    sender_name: str = "PantherTMS Dispatch"
    use_tls: bool = True
    use_ssl: bool = False
    is_active: bool = True

    @model_validator(mode="before")
    @classmethod
    def map_email_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "from_email" in data and "sender_email" not in data:
                data["sender_email"] = data["from_email"]
            if "from_name" in data and "sender_name" not in data:
                data["sender_name"] = data["from_name"]
            if "smtp_username" in data and "smtp_user" not in data:
                data["smtp_user"] = data["smtp_username"]
        return data

class EmailSettingResponse(BaseModel):
    id: int
    smtp_host: str
    smtp_port: int
    smtp_user: Optional[str] = None
    smtp_username: Optional[str] = None
    sender_email: str
    from_email: Optional[str] = None
    sender_name: str
    from_name: Optional[str] = None
    use_tls: bool = True
    use_ssl: bool = False
    is_active: bool
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def populate_aliases(cls, data: Any) -> Any:
        if hasattr(data, "sender_email") and not hasattr(data, "from_email"):
            setattr(data, "from_email", getattr(data, "sender_email", None))
            setattr(data, "from_name", getattr(data, "sender_name", None))
            setattr(data, "smtp_username", getattr(data, "smtp_user", None))
        elif isinstance(data, dict):
            if "sender_email" in data and "from_email" not in data:
                data["from_email"] = data["sender_email"]
            if "sender_name" in data and "from_name" not in data:
                data["from_name"] = data["sender_name"]
            if "smtp_user" in data and "smtp_username" not in data:
                data["smtp_username"] = data["smtp_user"]
        return data

# Monthly P&L Schemas
class MonthlyPnLItem(BaseModel):
    month: str
    revenue: float
    expenses: float
    net_profit: float
    margin_percent: float

class MonthlyPnLResponse(BaseModel):
    period: Optional[str] = None
    total_revenue: float
    total_expenses: float
    net_profit: float
    margin_percent: float
    profit_margin_pct: Optional[float] = None
    revenue_breakdown: dict[str, float] = Field(default_factory=dict)
    expense_breakdown: dict[str, float] = Field(default_factory=dict)
    branches_included: List[str] = Field(default_factory=list)
    months: List[MonthlyPnLItem] = Field(default_factory=list)
    branch_count: int = 1


# API Center, E-Way Bill, GST & PAN Schemas
class ApiCenterSettingResponse(BaseModel):
    id: Optional[int] = 1
    ewb_username: Optional[str] = None
    ewb_password: Optional[str] = None  # Retained as None to prevent credential leakage
    has_ewb_password: bool = False
    ewb_gstin: Optional[str] = None
    is_ewb_active: bool = True
    is_gst_active: bool = True
    is_pan_active: bool = True
    gsp_client_id_override: Optional[str] = None
    gsp_base_url_override: Optional[str] = None
    has_gsp_secret_override: bool = False
    platform_gsp_configured: bool = True
    platform_gsp_base_url: str = "https://gsp.adaequare.com"
    # Freight Tiger SIM Tracking Integration
    ft_base_url: Optional[str] = "https://api.freighttiger.com/api/tether"
    has_ft_auth_token: bool = False
    is_ft_active: bool = True
    # WheelsEye GPS Tracking Integration
    wheelseye_base_url: Optional[str] = "https://api.wheelseye.com"
    wheelseye_api_token: Optional[str] = None
    has_wheelseye_token: bool = False
    is_wheelseye_active: bool = True
    # Telemetry Gateways Status (Dokploy & panther_control)
    fastag_configured: bool = False
    google_maps_configured: bool = False
    gst_credits_left: int = 0
    pan_credits_left: int = 0
    rc_credits_left: int = 0
    dl_credits_left: int = 0
    fastag_credits_left: int = 0
    fastag_rate_per_fetch: float = 1.50
    fastag_cooldown_minutes: int = 10
    is_rc_active: bool = True
    is_dl_active: bool = True
    has_rc_key_override: bool = False
    has_dl_key_override: bool = False
    rc_api_url_override: Optional[str] = None
    dl_api_url_override: Optional[str] = None
    platform_rc_configured: bool = False
    platform_dl_configured: bool = False


class ApiCenterSettingUpdate(BaseModel):
    ewb_username: Optional[str] = None
    ewb_password: Optional[str] = None
    ewb_gstin: Optional[str] = None
    is_ewb_active: Optional[bool] = True
    is_gst_active: Optional[bool] = True
    is_pan_active: Optional[bool] = True
    is_rc_active: Optional[bool] = True
    is_dl_active: Optional[bool] = True
    gsp_client_id_override: Optional[str] = None
    gsp_client_secret_override: Optional[str] = None
    gsp_base_url_override: Optional[str] = None
    rc_api_key_override: Optional[str] = None
    dl_api_key_override: Optional[str] = None
    rc_api_url_override: Optional[str] = None
    dl_api_url_override: Optional[str] = None
    ft_base_url: Optional[str] = None
    ft_auth_token: Optional[str] = None
    is_ft_active: Optional[bool] = None
    fastag_cooldown_minutes: Optional[int] = None
    # WheelsEye GPS Tracking
    wheelseye_api_token: Optional[str] = None
    wheelseye_base_url: Optional[str] = None
    is_wheelseye_active: Optional[bool] = None


class GSTLookupResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    incorporation_date: Optional[str] = None
    legal_status: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    state_code: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = "India"
    billing_state: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class PANLookupResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    pan: Optional[str] = None
    gstin: Optional[str] = None
    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    incorporation_date: Optional[str] = None
    legal_status: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    state_code: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = "India"
    billing_state: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class GSTTestRequest(BaseModel):
    gstin: str
    gsp_client_id: Optional[str] = None
    gsp_client_secret: Optional[str] = None
    gsp_base_url: Optional[str] = None


class GSTTestResponse(BaseModel):
    success: bool
    message: str
    gstin: Optional[str] = None
    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class PANTestRequest(BaseModel):
    pan: str
    state_cd: Optional[str] = "07"
    gsp_client_id: Optional[str] = None
    gsp_client_secret: Optional[str] = None
    gsp_base_url: Optional[str] = None


class PANTestResponse(BaseModel):
    success: bool
    message: str
    pan: Optional[str] = None
    gstin: Optional[str] = None
    legal_name: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class RCLookupResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    vehicle_number: Optional[str] = None
    owner_name: Optional[str] = None
    vehicle_description: Optional[str] = None
    vehicle_class: Optional[str] = None
    fuel_type: Optional[str] = None
    engine_number: Optional[str] = None
    chassis_number: Optional[str] = None
    rc_status: Optional[str] = None
    financier: Optional[str] = None
    gvw_kg: Optional[float] = None
    unladen_weight_kg: Optional[float] = None
    color: Optional[str] = None
    emission_norms: Optional[str] = None
    cylinders: Optional[int] = None
    seating_capacity: Optional[int] = None
    registration_date: Optional[str] = None
    fitness_expiry: Optional[str] = None
    insurance_expiry: Optional[str] = None
    tax_validity: Optional[str] = None
    puc_expiry: Optional[str] = None
    permit_validity: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class DLLookupResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    dlnumber: Optional[str] = None
    dob: Optional[str] = None
    driver_name: Optional[str] = None
    driver_mobile: Optional[str] = None
    dl_status: Optional[str] = None
    valid_from: Optional[str] = None
    valid_upto: Optional[str] = None
    vehicle_classes: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class RCTestRequest(BaseModel):
    vehicle_number: str
    rc_api_key: Optional[str] = None
    rc_api_url: Optional[str] = None


class RCTestResponse(BaseModel):
    success: bool
    message: str
    vehicle_number: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class DLTestRequest(BaseModel):
    dlnumber: str
    dob: str
    dl_api_key: Optional[str] = None
    dl_api_url: Optional[str] = None


class DLTestResponse(BaseModel):
    success: bool
    message: str
    dlnumber: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class TaxApiTransactionItem(BaseModel):
    id: int
    api_type: str
    query_value: str
    state_code: Optional[str] = None
    trade_name: Optional[str] = None
    legal_name: Optional[str] = None
    status: str
    source: Optional[str] = "API_CENTER"
    description: Optional[str] = None
    credits_deducted: int = 1
    balance_after: Optional[int] = None
    counter_after: int = 1
    created_at: str


class TaxApiCounterResponse(BaseModel):
    api_calls_left: int = 0
    total_lookups: int = 0
    successful_lookups: int = 0
    failed_lookups: int = 0
    is_active: bool = True
    pricing_notice: str = "Standard tariff: 1 Credit per taxpayer verification. Calls are blocked when balance reaches 0. Recharges are managed in panther_control."
    transactions: List[TaxApiTransactionItem] = []


class WheelsEyeTestRequest(BaseModel):
    wheelseye_api_token: Optional[str] = None
    wheelseye_base_url: Optional[str] = None


class WheelsEyeTestResponse(BaseModel):
    success: bool
    message: str
    total_vehicles_detected: Optional[int] = None
    details: Optional[Dict[str, Any]] = None


class ApiCenterTestRequest(BaseModel):
    ewb_username: Optional[str] = None
    ewb_password: Optional[str] = None
    ewb_gstin: Optional[str] = None
    gsp_client_id: Optional[str] = None
    gsp_client_secret: Optional[str] = None
    gsp_base_url: Optional[str] = None


class ApiCenterTestResponse(BaseModel):
    success: bool
    message: str
    token_preview: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


# FASTag Wallet Schemas (panther_control)
class FastagWalletTransactionItem(BaseModel):
    id: int
    created_at: datetime
    transaction_type: str
    api_calls_count: int
    rate_per_call: float
    amount: float
    vehicle_number: Optional[str] = None
    description: str
    balance_after: int


class FastagWalletResponse(BaseModel):
    api_calls_left: int = 0
    rate_per_fetch: float = 1.50
    equivalent_balance_inr: float = 0.00
    is_exhausted: bool = True
    pricing_notice: str = "Standard tariff: ₹1.50 per vehicle fetch. Calls are blocked when balance reaches 0. Recharges are managed by system administrator."
    cooldown_minutes: int = 10
    transactions: List[FastagWalletTransactionItem] = Field(default_factory=list)


class FastagCooldownUpdate(BaseModel):
    cooldown_minutes: int = Field(..., ge=1, le=1440, description="Cooldown interval in minutes")


# SIM Tracking Wallet Schemas (panther_control & tenant DB)
class SimWalletTransactionItem(BaseModel):
    id: int
    created_at: datetime
    transaction_type: str
    amount: float
    rate_per_day: float = 8.50
    days_billed: int = 1
    vehicle_number: Optional[str] = None
    trip_id: Optional[str] = None
    description: str
    balance_after: float


class SimWalletResponse(BaseModel):
    balance_inr: float = 0.00
    rate_per_day: float = 8.50
    active_trips_count: int = 0
    is_exhausted: bool = True
    pricing_notice: str = "Standard tariff: ₹8.50 per trip per 24 hours (unlimited location fetch in a day). Wallet balance is maintained directly in database by system administrator."
    transactions: List[SimWalletTransactionItem] = Field(default_factory=list)

