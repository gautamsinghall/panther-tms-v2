from datetime import datetime, date
from decimal import Decimal
from typing import Any, List, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# --- Billing Client ---
class BillingClientBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    code: Optional[str] = None
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    tds_rate: Optional[float] = 0.00
    incorporation_date: Optional[date] = None
    billing_state: Optional[str] = None
    credit_period_days: Optional[int] = 30
    credit_limit: Optional[float] = 0.00
    payment_terms: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = "India"
    issuing_office_id: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def handle_county_alias(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
            if data.get("incorporation_date") == "":
                data["incorporation_date"] = None
        return data

class BillingClientCreate(BillingClientBase):
    is_active: bool = True

class BillingClientUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    tds_rate: Optional[float] = None
    incorporation_date: Optional[date] = None
    billing_state: Optional[str] = None
    credit_period_days: Optional[int] = None
    credit_limit: Optional[float] = None
    payment_terms: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = None
    issuing_office_id: Optional[int] = None
    is_active: Optional[bool] = None

    @model_validator(mode="before")
    @classmethod
    def handle_county_alias(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
            if data.get("incorporation_date") == "":
                data["incorporation_date"] = None
        return data

class BillingClientResponse(BillingClientBase):
    id: int
    is_active: bool
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    group_company_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Consignee ---
class ConsigneeBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    code: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    address: Optional[str] = None
    location_id: Optional[int] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = "India"
    issuing_office_id: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def handle_county_alias(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
        return data

class ConsigneeCreate(ConsigneeBase):
    is_active: bool = True

class ConsigneeUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    address: Optional[str] = None
    location_id: Optional[int] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = None
    issuing_office_id: Optional[int] = None
    is_active: Optional[bool] = None

    @model_validator(mode="before")
    @classmethod
    def handle_county_alias(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
        return data

class ConsigneeResponse(ConsigneeBase):
    id: int
    is_active: bool
    location_id: Optional[int] = None
    location_name: Optional[str] = None
    location_display: Optional[str] = None
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Consigner ---
class ConsignerBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    code: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    address: Optional[str] = None
    location_id: Optional[int] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = "India"
    issuing_office_id: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def handle_county_alias(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
        return data

class ConsignerCreate(ConsignerBase):
    is_active: bool = True

class ConsignerUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    address: Optional[str] = None
    location_id: Optional[int] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    country: Optional[str] = None
    issuing_office_id: Optional[int] = None
    is_active: Optional[bool] = None

    @model_validator(mode="before")
    @classmethod
    def handle_county_alias(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
        return data

class ConsignerResponse(ConsignerBase):
    id: int
    is_active: bool
    location_id: Optional[int] = None
    location_name: Optional[str] = None
    location_display: Optional[str] = None
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Location ---
class LocationBase(BaseModel):
    country: str = "India"
    state: str
    city_name: str
    location_code: Optional[str] = None
    is_pickup_point: bool = True
    is_drop_point: bool = True
    address: Optional[str] = None
    pincode: Optional[str] = None
    issuing_office_id: Optional[int] = None

class LocationCreate(LocationBase):
    is_active: bool = True

class LocationUpdate(BaseModel):
    country: Optional[str] = None
    state: Optional[str] = None
    city_name: Optional[str] = None
    location_code: Optional[str] = None
    is_pickup_point: Optional[bool] = None
    is_drop_point: Optional[bool] = None
    address: Optional[str] = None
    pincode: Optional[str] = None
    issuing_office_id: Optional[int] = None
    is_active: Optional[bool] = None

class LocationResponse(LocationBase):
    id: int
    is_active: bool
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LocationListResponse(BaseModel):
    items: List[LocationResponse]
    page: int
    page_size: int
    total: int

# --- Industry ---
class IndustryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    code: Optional[str] = None
    description: Optional[str] = None

class IndustryCreate(IndustryBase):
    is_active: bool = True

class IndustryUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class IndustryResponse(IndustryBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Group Company ---
class BillingClientRef(BaseModel):
    id: int
    name: str
    gstin: Optional[str] = None
    city: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class GroupCompanyCreate(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=255)
    billing_client_ids: List[int] = Field(default_factory=list)
    is_active: bool = True

class GroupCompanyUpdate(BaseModel):
    company_name: Optional[str] = None
    billing_client_ids: Optional[List[int]] = None
    is_active: Optional[bool] = None

class GroupCompanyResponse(BaseModel):
    id: int
    company_name: str
    is_active: bool
    billing_clients: List[BillingClientRef] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class GroupCompanyLedgerTransaction(BaseModel):
    id: Union[int, str]
    entry_date: date
    voucher_id: Optional[int] = None
    voucher_number: str
    voucher_type: str
    client_id: Optional[int] = None
    client_name: Optional[str] = None
    reference_number: Optional[str] = None
    particulars: str
    debit_amount: Decimal = Decimal("0.00")
    credit_amount: Decimal = Decimal("0.00")
    running_balance: Decimal = Decimal("0.00")
    balance_type: str = "DR"
    status: str = "POSTED"
    is_void: bool = False
    source_type: Optional[str] = None
    source_id: Optional[int] = None

class GroupCompanyLedgerResponse(BaseModel):
    group_company_id: int
    group_company_name: str
    billing_clients: List[BillingClientRef] = Field(default_factory=list)
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    opening_balance: Decimal = Decimal("0.00")
    opening_balance_type: str = "DR"
    total_debit: Decimal = Decimal("0.00")
    total_credit: Decimal = Decimal("0.00")
    closing_balance: Decimal = Decimal("0.00")
    closing_balance_type: str = "DR"
    total_transactions: int = 0
    transactions: List[GroupCompanyLedgerTransaction] = Field(default_factory=list)

# --- Unit ---
class UnitBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    code: str = Field(..., min_length=1, max_length=20)
    description: Optional[str] = None

class UnitCreate(UnitBase):
    is_active: bool = True

class UnitUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class UnitResponse(UnitBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Method of Packing ---
class MethodOfPackingBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    code: Optional[str] = None
    description: Optional[str] = None

class MethodOfPackingCreate(MethodOfPackingBase):
    is_active: bool = True

class MethodOfPackingUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class MethodOfPackingResponse(MethodOfPackingBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Load Type ---
class LoadTypeBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    code: Optional[str] = None
    description: Optional[str] = None

class LoadTypeCreate(LoadTypeBase):
    is_active: bool = True

class LoadTypeUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class LoadTypeResponse(LoadTypeBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Vehicle Type ---
class VehicleTypeBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    code: Optional[str] = None
    description: Optional[str] = None

class VehicleTypeCreate(VehicleTypeBase):
    is_active: bool = True

class VehicleTypeUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class VehicleTypeResponse(VehicleTypeBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Vendor ---
class RouteLaneItem(BaseModel):
    from_location_id: int
    from_location_name: Optional[str] = None
    to_location_id: int
    to_location_name: Optional[str] = None


class VendorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    incorporation_date: Optional[date] = None
    phone: Optional[str] = None
    email: Optional[str] = None

    pan: Optional[str] = None
    pan_state: Optional[str] = None
    tan_no: Optional[str] = None
    gstin: Optional[str] = None
    billing_state: Optional[str] = None
    gst_exempt: Optional[str] = "No"
    tds_declaration: Optional[str] = None

    address_type: Optional[str] = None
    address: Optional[str] = None
    country: Optional[str] = "India"
    state: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None

    secondary_address_type: Optional[str] = None
    secondary_address: Optional[str] = None
    secondary_country: Optional[str] = "India"
    secondary_state: Optional[str] = None
    secondary_city: Optional[str] = None
    secondary_pincode: Optional[str] = None

    fax: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    legal_status: Optional[str] = None
    group_company: Optional[str] = None
    account_status: Optional[str] = "Active"
    route_lanes: List[RouteLaneItem] = Field(default_factory=list)
    issuing_office_id: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def handle_vendor_defaults(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
            if "secondary_county" in data and "secondary_country" not in data:
                data["secondary_country"] = data["secondary_county"]
            for k in (
                "incorporation_date", "phone", "email", "pan", "pan_state", "tan_no",
                "gstin", "billing_state", "address", "state", "city", "pincode",
                "secondary_address", "secondary_state", "secondary_city", "secondary_pincode",
                "fax", "website", "group_company"
            ):
                if data.get(k) == "":
                    data[k] = None
            if data.get("route_lanes") is None:
                data["route_lanes"] = []
        return data

class VendorCreate(VendorBase):
    is_active: bool = True

class VendorUpdate(BaseModel):
    name: Optional[str] = None
    incorporation_date: Optional[date] = None
    phone: Optional[str] = None
    email: Optional[str] = None

    pan: Optional[str] = None
    pan_state: Optional[str] = None
    tan_no: Optional[str] = None
    gstin: Optional[str] = None
    billing_state: Optional[str] = None
    gst_exempt: Optional[str] = None
    tds_declaration: Optional[str] = None

    address_type: Optional[str] = None
    address: Optional[str] = None
    country: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None

    secondary_address_type: Optional[str] = None
    secondary_address: Optional[str] = None
    secondary_country: Optional[str] = None
    secondary_state: Optional[str] = None
    secondary_city: Optional[str] = None
    secondary_pincode: Optional[str] = None

    fax: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    legal_status: Optional[str] = None
    group_company: Optional[str] = None
    account_status: Optional[str] = None
    route_lanes: Optional[List[RouteLaneItem]] = None
    issuing_office_id: Optional[int] = None
    is_active: Optional[bool] = None

    @model_validator(mode="before")
    @classmethod
    def handle_vendor_defaults(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "county" in data and "country" not in data:
                data["country"] = data["county"]
            if "secondary_county" in data and "secondary_country" not in data:
                data["secondary_country"] = data["secondary_county"]
            for k in (
                "incorporation_date", "phone", "email", "pan", "pan_state", "tan_no",
                "gstin", "billing_state", "address", "state", "city", "pincode",
                "secondary_address", "secondary_state", "secondary_city", "secondary_pincode",
                "fax", "website", "group_company"
            ):
                if data.get(k) == "":
                    data[k] = None
        return data

class VendorResponse(VendorBase):
    id: int
    is_active: bool
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_validator("route_lanes", mode="before")
    @classmethod
    def coerce_route_lanes(cls, v: Any) -> Any:
        return v if v is not None else []

    model_config = ConfigDict(from_attributes=True)
