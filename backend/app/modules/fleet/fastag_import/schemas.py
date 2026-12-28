from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class FastagIssuerAccountCreate(BaseModel):
    issuing_office_id: Optional[int] = None
    issuer_name: str = Field(..., min_length=2, max_length=80)
    account_label: str = Field(..., min_length=2, max_length=150)
    account_identifier: Optional[str] = Field(None, max_length=120)
    wallet_mode: str = Field(default="SHARED_POOL")  # SHARED_POOL or PER_VEHICLE
    wallet_account_id: Optional[int] = None
    low_balance_threshold: Decimal = Field(default=Decimal("5000.00"))
    opening_balance: Decimal = Field(default=Decimal("0.00"))
    opening_balance_type: str = Field(default="DR")


class FastagIssuerAccountUpdate(BaseModel):
    issuer_name: Optional[str] = Field(None, min_length=2, max_length=80)
    account_label: Optional[str] = Field(None, min_length=2, max_length=150)
    account_identifier: Optional[str] = Field(None, max_length=120)
    wallet_mode: Optional[str] = None
    wallet_account_id: Optional[int] = None
    low_balance_threshold: Optional[Decimal] = None
    opening_balance: Optional[Decimal] = None
    opening_balance_type: Optional[str] = None
    is_active: Optional[bool] = None


class FastagIssuerAccountResponse(BaseModel):
    id: int
    issuing_office_id: Optional[int] = None
    issuer_name: str
    account_label: str
    account_identifier: Optional[str] = None
    wallet_mode: str
    wallet_account_id: Optional[int] = None
    wallet_account_name: Optional[str] = None
    low_balance_threshold: Decimal
    opening_balance: Decimal = Decimal("0.00")
    opening_balance_type: str = "DR"
    is_low_balance: bool = False
    ledger_balance: Decimal = Decimal("0.00")
    last_statement_closing_balance: Optional[Decimal] = None
    last_statement_date: Optional[date] = None
    is_active: bool
    vehicle_wallet_balances: List[Dict[str, Any]] = Field(default_factory=list)


class FastagParserProfileMappingInput(BaseModel):
    profile_name: str = Field(..., min_length=2, max_length=150)
    header_row_index: int = Field(default=0, ge=0)
    date_format: str = Field(default="%d/%m/%Y %H:%M:%S")
    amount_style: str = Field(default="SEPARATE_CR_DR")  # SEPARATE_CR_DR, SINGLE_SIGNED, AMOUNT_DR_CR_COL
    column_mapping: Dict[str, str]
    footer_keywords: List[str] = Field(default_factory=lambda: ["Total"])
    sheet_pattern: Optional[str] = None
    save_for_account: bool = True


class FastagParserProfileResponse(BaseModel):
    id: int
    issuer_account_id: Optional[int] = None
    name: str
    issuer_name: str
    version: int
    header_fingerprint: str
    header_row_index: int
    file_type: str
    date_format: str
    amount_style: str
    column_mapping: Dict[str, str]
    is_builtin: bool
    is_active: bool


class FastagImportRowDecision(BaseModel):
    row_id: int
    row_type: Optional[str] = None  # Only used when OTHER needs classification
    company_vehicle_id: Optional[int] = None
    save_vehicle_alias: bool = True
    lr_id: Optional[int] = None
    mark_trip_unassigned: bool = False
    recharge_source: Optional[str] = None  # COMPANY_BANK, COMPANY_CASH, EMPLOYEE_IMPREST, EMPLOYEE_OWN_POCKET, DRIVER_ADVANCE, DRIVER_OWN_POCKET, SUSPENSE
    company_bank_account_id: Optional[int] = None
    employee_id: Optional[int] = None
    driver_id: Optional[int] = None
    target_account_id: Optional[int] = None  # For CA-confirmed TAX_PARKED or DEPOSIT override
    proof_attachment: Optional[str] = None
    save_payer_alias: bool = False
    mark_suspense: bool = False
    edited_amount: Optional[Decimal] = None
    edited_running_balance: Optional[Decimal] = None


class FastagResolveReviewRequest(BaseModel):
    decisions: List[FastagImportRowDecision]


class FastagPostBatchRequest(BaseModel):
    confirm_pdf_preview: bool = False
    decisions: List[FastagImportRowDecision] = Field(default_factory=list)


class FastagUndoBatchRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


class FastagSuspenseResolveRequest(BaseModel):
    recharge_source: str  # COMPANY_BANK, COMPANY_CASH, EMPLOYEE_IMPREST, EMPLOYEE_OWN_POCKET, DRIVER_ADVANCE, DRIVER_OWN_POCKET
    company_bank_account_id: Optional[int] = None
    employee_id: Optional[int] = None
    driver_id: Optional[int] = None
    proof_attachment: Optional[str] = None
    save_payer_alias: bool = False


class FastagClaimRejectRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


class FastagClaimRepayRequest(BaseModel):
    payment_date: date
    payment_mode: str = Field(default="BANK")  # BANK or CASH
    company_bank_account_id: Optional[int] = None
    reference_number: Optional[str] = Field(None, max_length=100)
    remarks: Optional[str] = Field(None, max_length=300)


class FastagPdfDraftRowInput(BaseModel):
    txn_datetime: str
    vehicle_no: Optional[str] = None
    tag_id: Optional[str] = None
    plaza: Optional[str] = None
    activity: Optional[str] = None
    description: Optional[str] = None
    txn_id: Optional[str] = None
    dr_cr: str = "DR"
    amount: Decimal
    running_balance: Optional[Decimal] = None


class FastagPdfDraftUploadRequest(BaseModel):
    issuer_account_id: int
    issuing_office_id: Optional[int] = None
    file_name: str = "scanned_statement.pdf"
    opening_balance: Optional[Decimal] = None
    closing_balance: Optional[Decimal] = None
    is_scanned_pdf: bool = True
    rows: List[FastagPdfDraftRowInput]


class FastagImportRowResponse(BaseModel):
    id: int
    row_number: int
    txn_datetime: Optional[datetime] = None
    txn_date: Optional[date] = None
    vehicle_no_raw: Optional[str] = None
    vehicle_no_norm: Optional[str] = None
    tag_id: Optional[str] = None
    plaza_code: Optional[str] = None
    plaza_name: Optional[str] = None
    activity: Optional[str] = None
    description: Optional[str] = None
    txn_id: Optional[str] = None
    row_type: str
    sub_type: Optional[str] = None
    dr_cr: str
    amount: Decimal
    running_balance: Optional[Decimal] = None
    balance_chain_valid: Optional[bool] = None
    balance_chain_error: Optional[str] = None
    company_vehicle_id: Optional[int] = None
    matched_vehicle_number: Optional[str] = None
    lr_id: Optional[int] = None
    matched_lr_number: Optional[str] = None
    own_truck_challan_id: Optional[int] = None
    trip_match_status: str
    candidate_trip_ids: Optional[List[Dict[str, Any]]] = None
    recharge_source: Optional[str] = None
    company_bank_account_id: Optional[int] = None
    bank_statement_line_id: Optional[int] = None
    employee_id: Optional[int] = None
    employee_name: Optional[str] = None
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    proof_attachment: Optional[str] = None
    needs_review: bool
    review_question: Optional[str] = None
    review_resolved: bool
    review_resolution: Optional[str] = None
    status: str
    duplicate_of_row_id: Optional[int] = None
    alert_flags: List[str] = Field(default_factory=list)
    voucher_id: Optional[int] = None
    voucher_number: Optional[str] = None
    fastag_expense_id: Optional[int] = None
    suspense_cleared: bool = False


class FastagImportBatchResponse(BaseModel):
    id: int
    batch_number: str
    issuing_office_id: Optional[int] = None
    issuer_account_id: int
    issuer_account_label: Optional[str] = None
    issuer_name: Optional[str] = None
    wallet_mode: Optional[str] = None
    parser_profile_id: Optional[int] = None
    parser_profile_name: Optional[str] = None
    file_name: str
    file_type: str
    file_size_bytes: int
    is_pdf: bool
    is_scanned_pdf: bool
    requires_preview_confirmation: bool
    preview_confirmed: bool
    status: str
    opening_balance: Optional[Decimal] = None
    closing_balance: Optional[Decimal] = None
    expected_closing_balance: Optional[Decimal] = None
    footer_cr_total: Optional[Decimal] = None
    footer_dr_total: Optional[Decimal] = None
    parsed_cr_total: Decimal
    parsed_dr_total: Decimal
    total_rows: int
    toll_rows: int
    toll_total: Decimal
    recharge_rows: int
    recharge_total: Decimal
    refund_rows: int
    refund_total: Decimal
    fee_rows: int
    fee_total: Decimal
    other_rows: int
    adjustment_cr_rows: int = 0
    adjustment_cr_total: Decimal = Decimal("0.00")
    adjustment_dr_rows: int = 0
    adjustment_dr_total: Decimal = Decimal("0.00")
    statement_net_total: Decimal = Decimal("0.00")
    duplicate_skipped_count: int
    zero_amount_skipped_count: int
    posted_count: int
    review_pending_count: int
    unknown_vehicle_count: int
    unassigned_trip_count: int
    reconciliation_passed: bool
    reconciliation_diff: Decimal
    reconciliation_message: Optional[str] = None
    error_message: Optional[str] = None
    uploaded_by_name: Optional[str] = None
    posted_at: Optional[datetime] = None
    undone_at: Optional[datetime] = None
    undo_reason: Optional[str] = None
    created_at: datetime
    detected_headers: List[str] = Field(default_factory=list)
    sample_raw_rows: List[List[Any]] = Field(default_factory=list)
    suggested_mapping: Dict[str, str] = Field(default_factory=dict)
    wallet_balance_after: Optional[Decimal] = None
    rows: List[FastagImportRowResponse] = Field(default_factory=list)


class FastagReimbursementClaimResponse(BaseModel):
    id: int
    claim_number: str
    issuing_office_id: Optional[int] = None
    import_row_id: int
    batch_id: int
    claimant_type: str
    employee_id: Optional[int] = None
    employee_name: Optional[str] = None
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    claimant_user_id: Optional[int] = None
    claim_date: date
    age_days: int = 0
    recharge_amount: Decimal
    imprest_deducted_amount: Decimal
    payable_amount: Decimal
    paid_amount: Decimal
    proof_attachment: Optional[str] = None
    status: str
    approved_by_id: Optional[int] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    accrual_voucher_id: Optional[int] = None
    repayment_voucher_id: Optional[int] = None
    repayment_voucher_number: Optional[str] = None
    txn_id: Optional[str] = None
    vehicle_no: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime
