from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

# ==============================================================================
# Trip Expense Schemas
# ==============================================================================

class TripExpenseLineInput(BaseModel):
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    expense_category: str = Field("MISC", description="DIESEL, TOLL, MAINTENANCE, DRIVER_ALLOWANCE, POLICE_RTO, LOADING_UNLOADING, MISC")
    advance_amount: Decimal = Field(Decimal("0.00"), ge=0)
    amount_release: Decimal = Field(Decimal("0.00"), ge=0)
    particulars: Optional[str] = None
    expense_amount: Optional[Decimal] = Field(None, ge=0)
    opening_km: Optional[int] = Field(None, ge=0)
    closing_km: Optional[int] = Field(None, ge=0)
    remarks: Optional[str] = None


class TripExpenseLineResponse(BaseModel):
    id: int
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    expense_category: str
    advance_amount: Decimal
    amount_release: Decimal
    particulars: Optional[str] = None
    expense_amount: Decimal
    opening_km: Optional[int] = None
    closing_km: Optional[int] = None
    total_km: Optional[int] = None
    remarks: Optional[str] = None

    class Config:
        from_attributes = True


class TripExpenseBase(BaseModel):
    issuing_office_id: Optional[int] = None
    series_id: Optional[int] = None
    lr_id: Optional[int] = None
    job_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    own_truck_challan_id: Optional[int] = None
    company_vehicle_id: Optional[int] = None
    financial_year: Optional[str] = None
    paid_by: Optional[str] = Field(None, description="DRIVER or COMPANY")
    vendor_id: Optional[int] = None
    vehicle_number: str = Field(..., max_length=20)
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    credit_account_id: Optional[int] = None
    expense_category: str = Field("SETTLEMENT", description="DIESEL, TOLL, MAINTENANCE, DRIVER_ALLOWANCE, POLICE_RTO, LOADING_UNLOADING, MISC, SETTLEMENT")
    amount: Decimal = Field(Decimal("0.00"), ge=0)
    payment_mode: str = Field("PETROCARD", description="PETROCARD, FASTAG, CASH, BANK, UPI, DRIVER_SETTLEMENT")
    expense_date: date = Field(default_factory=date.today)
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    receipt_number: Optional[str] = None
    odometer_km: Optional[int] = None
    opening_km: Optional[int] = None
    closing_km: Optional[int] = None
    total_km: Optional[int] = None
    fuel_liters: Optional[Decimal] = None
    plaza_name: Optional[str] = None
    fastag_amount: Decimal = Field(Decimal("0.00"), ge=0)
    is_settlement: bool = False
    status: str = Field("APPROVED", description="APPROVED, PENDING, REJECTED, VOIDED")
    remarks: Optional[str] = None


class TripExpenseCreate(TripExpenseBase):
    expense_number: Optional[str] = None
    lines: List[TripExpenseLineInput] = Field(default_factory=list)
    settle_advance_ids: Optional[List[int]] = None
    auto_settle_advances: bool = True


class TripExpenseUpdate(BaseModel):
    issuing_office_id: Optional[int] = None
    lr_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    own_truck_challan_id: Optional[int] = None
    company_vehicle_id: Optional[int] = None
    financial_year: Optional[str] = None
    paid_by: Optional[str] = None
    vendor_id: Optional[int] = None
    vehicle_number: Optional[str] = None
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    credit_account_id: Optional[int] = None
    expense_category: Optional[str] = None
    amount: Optional[Decimal] = None
    payment_mode: Optional[str] = None
    expense_date: Optional[date] = None
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    receipt_number: Optional[str] = None
    odometer_km: Optional[int] = None
    opening_km: Optional[int] = None
    closing_km: Optional[int] = None
    total_km: Optional[int] = None
    fuel_liters: Optional[Decimal] = None
    plaza_name: Optional[str] = None
    fastag_amount: Optional[Decimal] = None
    is_settlement: Optional[bool] = None
    status: Optional[str] = None
    remarks: Optional[str] = None
    lines: Optional[List[TripExpenseLineInput]] = None
    settle_advance_ids: Optional[List[int]] = None
    auto_settle_advances: Optional[bool] = None


class LinkedAdvanceSummaryItem(BaseModel):
    id: int
    advance_number: str
    advance_date: date
    payment_type: str
    payment_mode: str
    advance_amount: Decimal
    settled_amount: Decimal
    balance_due: Decimal
    status: str


class TripExpenseResponse(TripExpenseBase):
    id: int
    expense_number: str
    advance_total: Decimal = Decimal("0.00")
    driver_expense_total: Decimal = Decimal("0.00")
    net_settlement_amount: Decimal = Decimal("0.00")
    driver_outstanding_balance: Decimal = Decimal("0.00")
    voucher_id: Optional[int] = None
    voucher_number: Optional[str] = None
    is_void: bool = False
    hc_number: Optional[str] = None
    otc_number: Optional[str] = None
    lr_number: Optional[str] = None
    vendor_name: Optional[str] = None
    driver_account_name: Optional[str] = None
    issuing_office_name: Optional[str] = None
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    lines: List[TripExpenseLineResponse] = Field(default_factory=list)
    linked_advances: List[LinkedAdvanceSummaryItem] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==============================================================================
# Trip Advance Schemas
# ==============================================================================

class TripAdvanceLineInput(BaseModel):
    account_id: int
    ref_no: Optional[str] = None
    dr_cr: str = Field(..., description="DR or CR")
    amount: Decimal = Field(..., gt=0)
    narration: Optional[str] = None


class TripAdvanceLineResponse(BaseModel):
    id: int
    account_id: int
    account_name: Optional[str] = None
    account_code: Optional[str] = None
    ref_no: Optional[str] = None
    dr_cr: str
    amount: Decimal
    narration: Optional[str] = None

    class Config:
        from_attributes = True


class TripAdvanceBase(BaseModel):
    issuing_office_id: Optional[int] = None
    series_id: Optional[int] = None
    lr_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    own_truck_challan_id: Optional[int] = None
    company_vehicle_id: Optional[int] = None
    financial_year: Optional[str] = None
    vendor_id: Optional[int] = None
    vehicle_number: str = Field(..., max_length=20)
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    debit_account_id: Optional[int] = None
    employee_id: Optional[int] = None
    company_bank_account_id: Optional[int] = None
    payment_type: str = Field("TRIP_ADVANCE", description="TRIP_ADVANCE, DRIVER_FOODING, OWNED_VEHICLE_FUEL, FASTAG, OTHERS")
    transaction_type: str = Field("BANK_PAYMENT", description="BANK_PAYMENT, CASH_PAYMENT, STAFF_PAYMENT")
    instrument_type: Optional[str] = None
    instrument_number: Optional[str] = None
    advance_amount: Decimal = Field(..., ge=0)
    payment_mode: str = Field("BANK_TRANSFER", description="BANK_TRANSFER, CASH, UPI, PETROCARD, STAFF_IMPREST")
    advance_date: date = Field(default_factory=date.today)
    remarks: Optional[str] = None


class TripAdvanceCreate(TripAdvanceBase):
    advance_number: Optional[str] = None
    lines: List[TripAdvanceLineInput] = Field(default_factory=list)


class TripAdvanceUpdate(BaseModel):
    issuing_office_id: Optional[int] = None
    lr_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    own_truck_challan_id: Optional[int] = None
    company_vehicle_id: Optional[int] = None
    financial_year: Optional[str] = None
    vendor_id: Optional[int] = None
    vehicle_number: Optional[str] = None
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    debit_account_id: Optional[int] = None
    employee_id: Optional[int] = None
    company_bank_account_id: Optional[int] = None
    payment_type: Optional[str] = None
    transaction_type: Optional[str] = None
    instrument_type: Optional[str] = None
    instrument_number: Optional[str] = None
    advance_amount: Optional[Decimal] = None
    payment_mode: Optional[str] = None
    advance_date: Optional[date] = None
    remarks: Optional[str] = None
    lines: Optional[List[TripAdvanceLineInput]] = None


class TripAdvanceSettle(BaseModel):
    settled_amount: Decimal = Field(..., ge=0)
    settlement_date: Optional[date] = Field(default_factory=date.today)
    remarks: Optional[str] = None


class TripVoidRequest(BaseModel):
    reason: Optional[str] = "Voided by user"


class TripAdvanceResponse(BaseModel):
    id: int
    advance_number: str
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    series_id: Optional[int] = None
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    hire_challan_id: Optional[int] = None
    hc_number: Optional[str] = None
    own_truck_challan_id: Optional[int] = None
    otc_number: Optional[str] = None
    company_vehicle_id: Optional[int] = None
    financial_year: Optional[str] = None
    vendor_id: Optional[int] = None
    vendor_name: Optional[str] = None
    vehicle_number: str
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    driver_account_name: Optional[str] = None
    debit_account_id: Optional[int] = None
    debit_account_name: Optional[str] = None
    employee_id: Optional[int] = None
    employee_name: Optional[str] = None
    company_bank_account_id: Optional[int] = None
    payment_type: str = "TRIP_ADVANCE"
    transaction_type: str = "BANK_PAYMENT"
    instrument_type: Optional[str] = None
    instrument_number: Optional[str] = None
    advance_amount: Decimal
    settled_amount: Decimal
    balance_due: Decimal
    payment_mode: str
    advance_date: date
    settlement_date: Optional[date] = None
    trip_expense_id: Optional[int] = None
    voucher_id: Optional[int] = None
    voucher_number: Optional[str] = None
    status: str
    is_void: bool = False
    remarks: Optional[str] = None
    lines: List[TripAdvanceLineResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==============================================================================
# Trip Context Lookup Schemas (LR <-> HC <-> Advances <-> FASTag)
# ==============================================================================

class TripContextLROption(BaseModel):
    id: int
    lr_number: str
    lr_date: Optional[date] = None
    origin_city: Optional[str] = None
    destination_city: Optional[str] = None
    vehicle_number: Optional[str] = None
    driver_name: Optional[str] = None


class TripContextHCOption(BaseModel):
    id: int
    challan_number: str
    challan_date: date
    vehicle_number: str
    vendor_id: Optional[int] = None
    vendor_name: Optional[str] = None
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    status: str


class TripContextByLRResponse(BaseModel):
    lr_id: int
    lr_number: str
    vehicle_number: Optional[str] = None
    driver_name: Optional[str] = None
    hire_challans: List[TripContextHCOption] = Field(default_factory=list)


class TripContextFastagTrip(BaseModel):
    id: int
    trip_number: str
    origin_name: str
    destination_name: str
    toll_count: int
    status: str
    last_toll_name: Optional[str] = None
    start_date: Optional[datetime] = None


class TripContextByHCResponse(BaseModel):
    hc_id: int
    challan_number: str
    challan_date: date
    issuing_office_id: Optional[int] = None
    vehicle_number: str
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    vendor_id: Optional[int] = None
    vendor_name: Optional[str] = None
    vendor_account_id: Optional[int] = None
    vendor_account_name: Optional[str] = None
    vendor_account_code: Optional[str] = None
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    driver_account_name: Optional[str] = None
    driver_account_code: Optional[str] = None
    driver_ledger_balance: Decimal = Decimal("0.00")
    driver_ledger_balance_type: str = "NIL"
    last_odometer_km: Optional[int] = None
    lrs: List[TripContextLROption] = Field(default_factory=list)
    advances: List[LinkedAdvanceSummaryItem] = Field(default_factory=list)
    total_advance_amount: Decimal = Decimal("0.00")
    total_open_advance_balance: Decimal = Decimal("0.00")
    fastag_trips: List[TripContextFastagTrip] = Field(default_factory=list)
    recorded_fastag_toll_amount: Decimal = Decimal("0.00")
    existing_settlement_expense_id: Optional[int] = None
    existing_settlement_expense_number: Optional[str] = None


# ==============================================================================
# Vehicle Documents & Compliance Schemas
# ==============================================================================

class VehicleDocumentBase(BaseModel):
    vehicle_number: str = Field(..., max_length=20)
    vehicle_type: str = Field("COMPANY", description="COMPANY or MARKET")
    doc_type: str = Field(..., description="FITNESS_CERT, INSURANCE, NATIONAL_PERMIT, PUC, ROAD_TAX, REGISTRATION_RC")
    document_number: str = Field(..., max_length=100)
    issuing_authority: Optional[str] = None
    valid_from: Optional[date] = None
    valid_till: date
    file_url: Optional[str] = None
    status: str = Field("VALID", description="VALID, EXPIRING_SOON, EXPIRED")
    remarks: Optional[str] = None


class VehicleDocumentCreate(VehicleDocumentBase):
    pass


class VehicleDocumentUpdate(BaseModel):
    document_number: Optional[str] = None
    issuing_authority: Optional[str] = None
    valid_from: Optional[date] = None
    valid_till: Optional[date] = None
    file_url: Optional[str] = None
    status: Optional[str] = None
    remarks: Optional[str] = None


class VehicleDocumentResponse(VehicleDocumentBase):
    id: int
    days_to_expire: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==============================================================================
# Vehicle Health & Telematics Schemas
# ==============================================================================

class VehicleHealthUpdate(BaseModel):
    odometer_km: Optional[int] = None
    engine_health: Optional[str] = None
    battery_status: Optional[str] = None
    last_service_km: Optional[int] = None
    last_service_date: Optional[date] = None
    next_service_km: Optional[int] = None
    next_service_due_date: Optional[date] = None
    fitness_expiry: Optional[date] = None
    insurance_expiry: Optional[date] = None
    puc_expiry: Optional[date] = None
    status: Optional[str] = None
    current_status: Optional[str] = None
    current_location: Optional[str] = None
    active_lr_id: Optional[int] = None
    active_driver_id: Optional[int] = None
    remarks: Optional[str] = None


class VehicleHealthResponse(BaseModel):
    id: int
    vehicle_number: str
    vehicle_type: Optional[str] = None
    odometer_km: int
    engine_health: str
    battery_status: str
    last_service_km: int
    last_service_date: Optional[date] = None
    next_service_km: int
    next_service_due_date: Optional[date] = None
    fitness_expiry: Optional[date] = None
    insurance_expiry: Optional[date] = None
    puc_expiry: Optional[date] = None
    status: str
    current_status: str
    current_location: Optional[str] = None
    active_lr_id: Optional[int] = None
    active_driver_id: Optional[int] = None
    last_inspected_at: Optional[datetime] = None
    remarks: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VehicleCurrentStatusResponse(BaseModel):
    vehicle_number: str
    vehicle_type: str  # COMPANY or MARKET
    current_status: str  # AVAILABLE, IN_TRANSIT, LOADING, UNLOADING, UNDER_MAINTENANCE
    health_status: str  # ROADWORTHY, IN_WORKSHOP, SERVICE_OVERDUE
    odometer_km: int
    current_location: Optional[str] = None
    active_driver_name: Optional[str] = None
    active_lr_number: Optional[str] = None


# ==============================================================================
# Tyre Management Schemas
# ==============================================================================

class TyreBase(BaseModel):
    serial_number: str = Field(..., max_length=50)
    brand: str = Field(..., max_length=100)
    size: str = Field(..., max_length=50)
    vehicle_number: Optional[str] = None
    axle_position: Optional[str] = None
    initial_tread_depth_mm: Decimal = Decimal("15.00")
    current_tread_depth_mm: Decimal = Decimal("15.00")
    installed_date: Optional[date] = None
    installed_odometer_km: int = 0
    total_km_run: int = 0
    purchase_cost: Decimal = Decimal("0.00")
    status: str = Field("MOUNTED_GOOD", description="MOUNTED_GOOD, RETREAD_DUE, RETREADED, SCRAPPED")
    remarks: Optional[str] = None


class TyreCreate(TyreBase):
    pass


class TyreUpdate(BaseModel):
    vehicle_number: Optional[str] = None
    axle_position: Optional[str] = None
    current_tread_depth_mm: Optional[Decimal] = None
    total_km_run: Optional[int] = None
    status: Optional[str] = None
    remarks: Optional[str] = None


class TyreResponse(TyreBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==============================================================================
# Workshop Repair & Service Schemas
# ==============================================================================

class RepairServiceBase(BaseModel):
    vehicle_number: str = Field(..., max_length=20)
    service_type: str = Field(..., description="SCHEDULED_PM, BREAKDOWN_REPAIR, OIL_CHANGE, BRAKE_OVERHAUL, TYRE_SERVICE, BODY_ACCIDENT")
    workshop_name: str = Field(..., max_length=150)
    service_date: date = Field(default_factory=date.today)
    completion_date: Optional[date] = None
    odometer_km: int = 0
    description_of_work: Optional[str] = None
    parts_cost: Decimal = Decimal("0.00")
    labor_cost: Decimal = Decimal("0.00")
    total_cost: Decimal = Decimal("0.00")
    invoice_number: Optional[str] = None
    status: str = Field("COMPLETED", description="SCHEDULED, IN_PROGRESS, COMPLETED")
    remarks: Optional[str] = None


class RepairServiceCreate(RepairServiceBase):
    job_card_number: Optional[str] = None


class RepairServiceUpdate(BaseModel):
    service_type: Optional[str] = None
    workshop_name: Optional[str] = None
    completion_date: Optional[date] = None
    odometer_km: Optional[int] = None
    description_of_work: Optional[str] = None
    parts_cost: Optional[Decimal] = None
    labor_cost: Optional[Decimal] = None
    total_cost: Optional[Decimal] = None
    invoice_number: Optional[str] = None
    status: Optional[str] = None
    remarks: Optional[str] = None


class RepairServiceResponse(RepairServiceBase):
    id: int
    job_card_number: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==============================================================================
# Derived Reporting Schemas (PRD §7.10, Architecture §9)
# ==============================================================================

class TruckPnLTripDrilldownItem(BaseModel):
    lr_id: int
    lr_number: str
    lr_date: date
    financial_year: Optional[str] = None
    vehicle_source: Optional[str] = None
    otc_number: Optional[str] = None
    driver_name: Optional[str] = None
    customer_name: Optional[str] = None
    origin_city: Optional[str] = None
    destination_city: Optional[str] = None
    freight_revenue: Decimal
    diesel_cost: Decimal
    toll_cost: Decimal
    driver_cost: Decimal
    loading_unloading_cost: Decimal = Decimal("0.00")
    maintenance_cost: Decimal
    other_cost: Decimal
    hire_challan_cost: Decimal
    total_expense: Decimal
    net_margin: Decimal
    margin_pct: Decimal
    market_hire_benchmark: Decimal = Decimal("0.00")
    benchmark_profit: Decimal = Decimal("0.00")
    variance_vs_market: Decimal = Decimal("0.00")


class TruckPnLVehicleItem(BaseModel):
    vehicle_number: str
    vehicle_type: str  # COMPANY or MARKET
    model: str
    total_trips: int
    total_revenue: Decimal
    fuel_cost: Decimal
    toll_cost: Decimal
    maintenance_cost: Decimal
    driver_cost: Decimal
    loading_unloading_cost: Decimal = Decimal("0.00")
    hire_cost: Decimal
    other_cost: Decimal
    insurance_cost: Decimal = Decimal("0.00")
    depreciation_cost: Decimal = Decimal("0.00")
    loan_interest_cost: Decimal = Decimal("0.00")
    actual_trip_expenses: Decimal = Decimal("0.00")
    total_ownership_overheads: Decimal = Decimal("0.00")
    total_operating_cost: Decimal
    net_profit: Decimal
    profit_margin_pct: Decimal
    market_hire_benchmark_total: Decimal = Decimal("0.00")
    benchmark_comparison_diff: Decimal = Decimal("0.00")
    trips: List[TruckPnLTripDrilldownItem] = []


class TruckPnLSummary(BaseModel):
    total_vehicles: int
    total_trips: int
    total_revenue: Decimal
    total_operating_costs: Decimal
    total_net_profit: Decimal
    avg_profit_margin_pct: Decimal
    total_insurance_cost: Decimal = Decimal("0.00")
    total_depreciation_cost: Decimal = Decimal("0.00")
    total_loan_interest_cost: Decimal = Decimal("0.00")
    total_market_benchmark: Decimal = Decimal("0.00")


class TruckPnLResponse(BaseModel):
    summary: TruckPnLSummary
    vehicles: List[TruckPnLVehicleItem]


# ==============================================================================
# Driver Settlement, Driver Report, Trip Profitability & Vehicle Accounting Schemas
# ==============================================================================

class DriverSettlementCreate(BaseModel):
    settlement_number: Optional[str] = None
    settlement_date: date = Field(default_factory=date.today)
    financial_year: Optional[str] = None
    issuing_office_id: Optional[int] = None
    series_id: Optional[int] = None
    own_truck_challan_id: Optional[int] = None
    lr_id: Optional[int] = None
    driver_id: int
    vehicle_number: Optional[str] = None
    additional_payment_amount: Optional[Decimal] = Field(None, ge=0)
    refund_received_amount: Optional[Decimal] = Field(None, ge=0)
    payment_mode: str = Field("CASH", description="CASH, BANK, UPI, ADJUSTMENT")
    company_bank_account_id: Optional[int] = None
    reference_number: Optional[str] = None
    remarks: Optional[str] = None


class DriverSettlementPreviewResponse(BaseModel):
    driver_id: int
    driver_name: str
    driver_account_id: Optional[int] = None
    own_truck_challan_id: Optional[int] = None
    otc_number: Optional[str] = None
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    vehicle_number: Optional[str] = None
    total_advance: Decimal = Decimal("0.00")
    total_driver_expenses: Decimal = Decimal("0.00")
    net_difference: Decimal = Decimal("0.00")  # expenses - advance (+ payable to driver, - refund due)
    suggested_additional_payment: Decimal = Decimal("0.00")
    suggested_refund_received: Decimal = Decimal("0.00")
    current_driver_ledger_balance: Decimal = Decimal("0.00")
    current_driver_ledger_balance_type: str = "NIL"
    advances: List[LinkedAdvanceSummaryItem] = Field(default_factory=list)
    expenses: List[TripExpenseResponse] = Field(default_factory=list)


class DriverSettlementResponse(BaseModel):
    id: int
    settlement_number: str
    settlement_date: date
    financial_year: Optional[str] = None
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    own_truck_challan_id: Optional[int] = None
    otc_number: Optional[str] = None
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    company_vehicle_id: Optional[int] = None
    vehicle_number: str
    driver_id: int
    driver_name: Optional[str] = None
    driver_account_id: Optional[int] = None
    total_advance: Decimal
    total_driver_expenses: Decimal
    net_difference: Decimal
    additional_payment_amount: Decimal
    refund_received_amount: Decimal
    outstanding_after_settlement: Decimal
    payment_mode: str
    company_bank_account_id: Optional[int] = None
    reference_number: Optional[str] = None
    voucher_id: Optional[int] = None
    voucher_number: Optional[str] = None
    status: str
    is_void: bool = False
    remarks: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CompanyVehicleAccountingCreate(BaseModel):
    entry_type: str = Field(
        ...,
        description="VEHICLE_PURCHASE, PURCHASE_PAYABLE_PAYMENT, VEHICLE_LOAN_RECEIPT, LOAN_EMI_REPAYMENT, VEHICLE_DEPRECIATION, VEHICLE_INSURANCE, VEHICLE_REPAIR",
    )
    voucher_date: date = Field(default_factory=date.today)
    financial_year: Optional[str] = None
    total_amount: Decimal = Field(Decimal("0.00"), ge=0)
    down_payment_amount: Decimal = Field(Decimal("0.00"), ge=0)
    loan_amount: Decimal = Field(Decimal("0.00"), ge=0)
    payable_amount: Decimal = Field(Decimal("0.00"), ge=0)
    principal_amount: Decimal = Field(Decimal("0.00"), ge=0)
    interest_amount: Decimal = Field(Decimal("0.00"), ge=0)
    payment_mode: str = Field("BANK", description="BANK, CASH, PAYABLE")
    company_bank_account_id: Optional[int] = None
    vendor_id: Optional[int] = None
    reference_number: Optional[str] = None
    narration: Optional[str] = None


class CompanyVehicleAccountingSummary(BaseModel):
    company_vehicle_id: int
    vehicle_number: str
    asset_account_id: Optional[int] = None
    asset_gross_cost: Decimal = Decimal("0.00")
    accumulated_depreciation: Decimal = Decimal("0.00")
    net_book_value: Decimal = Decimal("0.00")
    loan_outstanding: Decimal = Decimal("0.00")
    purchase_payable_outstanding: Decimal = Decimal("0.00")
    total_interest_paid: Decimal = Decimal("0.00")
    total_insurance_cost: Decimal = Decimal("0.00")
    total_repair_cost: Decimal = Decimal("0.00")
    vouchers: List[Dict[str, Any]] = Field(default_factory=list)


class DriverLedgerReportItem(BaseModel):
    driver_id: int
    driver_name: str
    phone: Optional[str] = None
    license_number: Optional[str] = None
    opening_balance: Decimal = Decimal("0.00")
    opening_balance_type: str = "DR"
    advances_paid: Decimal = Decimal("0.00")
    expenses_adjusted: Decimal = Decimal("0.00")
    additional_payments: Decimal = Decimal("0.00")
    refunds_received: Decimal = Decimal("0.00")
    settlement_count: int = 0
    closing_balance: Decimal = Decimal("0.00")
    closing_balance_type: str = "NIL"
    status: str = "SETTLED"


class DriverLedgerReportResponse(BaseModel):
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    financial_year: Optional[str] = None
    total_drivers: int = 0
    total_advances_paid: Decimal = Decimal("0.00")
    total_expenses_adjusted: Decimal = Decimal("0.00")
    total_additional_payments: Decimal = Decimal("0.00")
    total_refunds_received: Decimal = Decimal("0.00")
    total_net_outstanding: Decimal = Decimal("0.00")
    items: List[DriverLedgerReportItem] = Field(default_factory=list)


class TripProfitabilityItem(BaseModel):
    lr_id: int
    lr_number: str
    lr_date: date
    financial_year: Optional[str] = None
    vehicle_source: str
    vehicle_number: Optional[str] = None
    challan_number: Optional[str] = None
    driver_name: Optional[str] = None
    vendor_name: Optional[str] = None
    customer_name: Optional[str] = None
    origin_city: Optional[str] = None
    destination_city: Optional[str] = None
    customer_freight_revenue: Decimal = Decimal("0.00")
    diesel_cost: Decimal = Decimal("0.00")
    toll_cost: Decimal = Decimal("0.00")
    driver_bata_cost: Decimal = Decimal("0.00")
    loading_unloading_cost: Decimal = Decimal("0.00")
    repairs_cost: Decimal = Decimal("0.00")
    parking_other_cost: Decimal = Decimal("0.00")
    market_hire_cost: Decimal = Decimal("0.00")
    actual_trip_cost: Decimal = Decimal("0.00")
    actual_trip_profit: Decimal = Decimal("0.00")
    saved_market_hire_rate: Decimal = Decimal("0.00")
    benchmark_profit: Decimal = Decimal("0.00")
    own_vs_market_difference: Decimal = Decimal("0.00")
    is_billed: bool = False
    is_closed: bool = False
    trip_status: str = "OPEN"


class TripProfitabilityResponse(BaseModel):
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    financial_year: Optional[str] = None
    total_trips: int = 0
    total_revenue: Decimal = Decimal("0.00")
    total_actual_cost: Decimal = Decimal("0.00")
    total_actual_profit: Decimal = Decimal("0.00")
    total_saved_market_benchmark: Decimal = Decimal("0.00")
    total_benchmark_profit: Decimal = Decimal("0.00")
    total_own_vs_market_difference: Decimal = Decimal("0.00")
    items: List[TripProfitabilityItem] = Field(default_factory=list)


# Trip Expense Register Derived Reporting Schema
class TripExpenseRegisterItem(BaseModel):
    id: int
    expense_number: str
    expense_date: date
    vehicle_number: str
    vehicle_type: str
    trip_no: Optional[str] = None
    hc_number: Optional[str] = None
    vendor_name: Optional[str] = None
    driver_name: Optional[str] = None
    expense_category: str
    amount: Decimal
    advance_total: Decimal = Decimal("0.00")
    driver_expense_total: Decimal = Decimal("0.00")
    fastag_amount: Decimal = Decimal("0.00")
    net_settlement_amount: Decimal = Decimal("0.00")
    total_km: Optional[int] = None
    payment_mode: str
    receipt_number: Optional[str] = None
    odometer_km: Optional[int] = None
    fuel_liters: Optional[Decimal] = None
    plaza_name: Optional[str] = None
    status: str
    remarks: Optional[str] = None


class TripExpenseCategorySubtotal(BaseModel):
    category: str
    total_amount: Decimal
    voucher_count: int


class TripExpenseRegisterResponse(BaseModel):
    total_records: int
    total_amount: Decimal
    fuel_total: Decimal
    toll_total: Decimal
    maintenance_total: Decimal
    driver_allowance_total: Decimal
    other_total: Decimal
    total_advance_adjusted: Decimal = Decimal("0.00")
    total_driver_expense: Decimal = Decimal("0.00")
    total_fastag_amount: Decimal = Decimal("0.00")
    total_km_sum: int = 0
    category_subtotals: List[TripExpenseCategorySubtotal]
    items: List[TripExpenseRegisterItem]


# ==============================================================================
# FASTag Expense Schemas
# ==============================================================================

class FastagExpenseLineInput(BaseModel):
    account_id: int
    ref_no: Optional[str] = None
    dr_cr: str = Field(..., description="DR or CR")
    amount: Decimal = Field(..., gt=0)
    narration: Optional[str] = None


class FastagExpenseLineResponse(BaseModel):
    id: int
    account_id: int
    account_name: Optional[str] = None
    account_code: Optional[str] = None
    ref_no: Optional[str] = None
    dr_cr: str
    amount: Decimal
    narration: Optional[str] = None

    class Config:
        from_attributes = True


class FastagExpenseBase(BaseModel):
    expense_date: date = Field(default_factory=date.today)
    issuing_office_id: Optional[int] = None
    series_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    lr_id: Optional[int] = None
    trip_expense_id: Optional[int] = None
    trip_no: Optional[str] = None
    vehicle_number: Optional[str] = Field(None, max_length=20)
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    remarks: Optional[str] = None


class FastagExpenseCreate(FastagExpenseBase):
    expense_number: Optional[str] = None
    lines: List[FastagExpenseLineInput] = Field(..., min_length=2)


class FastagExpenseUpdate(BaseModel):
    expense_date: Optional[date] = None
    issuing_office_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    lr_id: Optional[int] = None
    trip_expense_id: Optional[int] = None
    trip_no: Optional[str] = None
    vehicle_number: Optional[str] = None
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    remarks: Optional[str] = None
    lines: Optional[List[FastagExpenseLineInput]] = None


class FastagExpenseResponse(BaseModel):
    id: int
    expense_number: str
    expense_date: date
    issuing_office_id: Optional[int] = None
    issuing_office_name: Optional[str] = None
    series_id: Optional[int] = None
    hire_challan_id: Optional[int] = None
    hc_number: Optional[str] = None
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    trip_expense_id: Optional[int] = None
    trip_expense_number: Optional[str] = None
    trip_expense_date: Optional[date] = None
    trip_expense_total: Optional[Decimal] = None
    trip_no: Optional[str] = None
    vehicle_number: str
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    amount: Decimal
    dr_account_names: List[str] = Field(default_factory=list)
    cr_account_names: List[str] = Field(default_factory=list)
    voucher_id: Optional[int] = None
    voucher_number: Optional[str] = None
    status: str
    is_void: bool = False
    remarks: Optional[str] = None
    lines: List[FastagExpenseLineResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FastagEligibleHCResponse(BaseModel):
    id: int
    challan_number: str
    challan_date: date
    vehicle_number: str
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    lr_id: Optional[int] = None
    lr_number: Optional[str] = None
    trip_no: Optional[str] = None
    trip_expense_id: Optional[int] = None
    trip_expense_number: Optional[str] = None
    trip_expense_date: Optional[date] = None
    trip_expense_total: Optional[Decimal] = None
    suggested_dr_account_id: Optional[int] = None
    suggested_cr_account_id: Optional[int] = None
