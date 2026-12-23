from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional, Literal
from pydantic import BaseModel, ConfigDict, Field


# ==============================================================================
# 1. GST Output Statement Schemas (GSTR-1 outward supplies)
# ==============================================================================

class GSTOutputItem(BaseModel):
    voucher_id: int
    voucher_number: str
    voucher_date: date
    customer_name: Optional[str] = None
    customer_gstin: Optional[str] = None
    place_of_supply: Optional[str] = None
    invoice_type: str  # B2B, B2C, RCM
    is_rcm: bool
    taxable_value: Decimal
    cgst_rate: Decimal
    cgst_amount: Decimal
    sgst_rate: Decimal
    sgst_amount: Decimal
    igst_rate: Decimal
    igst_amount: Decimal
    total_tax: Decimal
    total_invoice_value: Decimal
    irn: Optional[str] = None


class GSTOutputResponse(BaseModel):
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    records: List[GSTOutputItem]
    b2b_count: int
    b2b_taxable: Decimal
    b2b_tax: Decimal
    rcm_count: int
    rcm_taxable: Decimal
    rcm_tax: Decimal
    total_taxable: Decimal
    total_cgst: Decimal
    total_sgst: Decimal
    total_igst: Decimal
    total_tax: Decimal
    total_invoice_value: Decimal


# ==============================================================================
# 2. GST Input Statement Schemas (GSTR-2B inward supplies / ITC)
# ==============================================================================

class GSTInputItem(BaseModel):
    voucher_id: int
    voucher_number: str
    voucher_date: date
    supplier_name: Optional[str] = None
    supplier_gstin: Optional[str] = None
    reference_number: Optional[str] = None
    reference_date: Optional[date] = None
    taxable_value: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_tax: Decimal
    total_amount: Decimal
    itc_eligible: bool = True
    itc_remarks: Optional[str] = "Eligible ITC"


class GSTInputResponse(BaseModel):
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    records: List[GSTInputItem]
    total_taxable: Decimal
    total_cgst: Decimal
    total_sgst: Decimal
    total_igst: Decimal
    total_tax: Decimal
    total_amount: Decimal
    total_itc_eligible: Decimal
    record_count: int


# ==============================================================================
# 3. O/S Debtor Statement Schemas (Accounts Receivable Aging)
# ==============================================================================

class OSDebtorItem(BaseModel):
    account_id: int
    debtor_name: str
    debtor_code: str
    phone: Optional[str] = None
    gstin: Optional[str] = None
    current_balance: Decimal
    bucket_0_30: Decimal
    bucket_31_60: Decimal
    bucket_61_90: Decimal
    bucket_over_90: Decimal
    latest_invoice_date: Optional[date] = None
    days_overdue: int = 0


class OSDebtorResponse(BaseModel):
    as_of_date: date
    debtors: List[OSDebtorItem]
    total_outstanding: Decimal
    total_bucket_0_30: Decimal
    total_bucket_31_60: Decimal
    total_bucket_61_90: Decimal
    total_bucket_over_90: Decimal
    debtor_count: int


# ==============================================================================
# 4. O/S Creditor Statement Schemas (Accounts Payable Aging)
# ==============================================================================

class OSCreditorItem(BaseModel):
    account_id: int
    creditor_name: str
    creditor_code: str
    phone: Optional[str] = None
    gstin: Optional[str] = None
    current_balance: Decimal
    bucket_0_30: Decimal
    bucket_31_60: Decimal
    bucket_61_90: Decimal
    bucket_over_90: Decimal
    latest_bill_date: Optional[date] = None
    days_overdue: int = 0


class OSCreditorResponse(BaseModel):
    as_of_date: date
    creditors: List[OSCreditorItem]
    total_outstanding: Decimal
    total_bucket_0_30: Decimal
    total_bucket_31_60: Decimal
    total_bucket_61_90: Decimal
    total_bucket_over_90: Decimal
    creditor_count: int


# ==============================================================================
# 5. TDS Payable Report Schemas
# ==============================================================================

class TDSPayableItem(BaseModel):
    voucher_id: int
    voucher_number: str
    voucher_date: date
    party_name: Optional[str] = None
    pan: Optional[str] = None
    section: str  # e.g., "194C", "194J"
    gross_amount: Decimal
    tds_rate: Decimal
    tds_amount: Decimal
    is_deposited: bool = False
    challan_number: Optional[str] = None
    deposit_date: Optional[date] = None


class TDSPayableResponse(BaseModel):
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    records: List[TDSPayableItem]
    total_gross_amount: Decimal
    total_tds_deducted: Decimal
    total_tds_deposited: Decimal
    total_tds_pending: Decimal
    record_count: int


# ==============================================================================
# 6. TDS Return Report Schemas (Form 26Q Quarterly Summary)
# ==============================================================================

class TDSReturnSectionSummary(BaseModel):
    section: str
    description: str
    deductee_count: int
    total_amount_paid: Decimal
    total_tds_deducted: Decimal
    total_tds_deposited: Decimal


class TDSReturnResponse(BaseModel):
    financial_year: str
    quarter: str
    sections: List[TDSReturnSectionSummary]
    total_deductees: int
    total_amount_paid: Decimal
    total_tax_deducted: Decimal
    total_tax_deposited: Decimal


# ==============================================================================
# 7. Opening Balance Details Schemas
# ==============================================================================

class OpeningBalanceAccount(BaseModel):
    account_id: int
    account_code: str
    account_name: str
    group_name: str
    group_code: str = ""
    primary_group_name: str
    primary_group_code: str = ""
    subgroup_name: Optional[str] = None
    category_key: str = "OTHER"
    opening_balance: Decimal
    opening_balance_type: str  # "DR" or "CR"
    source: str = "MANUAL"
    entry_mode: str = "FY_OPENING"
    notes: Optional[str] = None
    is_nominal: bool = False
    is_contra_nature: bool = False


class OpeningBalanceCategorySummary(BaseModel):
    category_key: str
    category_label: str
    account_count: int
    total_debit: Decimal
    total_credit: Decimal
    net_balance: Decimal
    net_type: str  # DR, CR, NIL


class OpeningBalanceValidationIssue(BaseModel):
    severity: Literal["ERROR", "WARNING"]
    code: str
    account_id: Optional[int] = None
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    message: str


class OpeningBalanceResponse(BaseModel):
    accounts: List[OpeningBalanceAccount]
    total_debit: Decimal
    total_credit: Decimal
    difference: Decimal
    excess_side: str = "BALANCED"  # DR, CR, BALANCED
    is_balanced: bool
    account_count: int
    financial_year: Optional[str] = None
    accounting_framework: str = "ICAI_AS"
    entity_type: str = "PROPRIETORSHIP"
    is_closed: bool = False
    carry_forward_from_fy: Optional[str] = None
    category_summary: List[OpeningBalanceCategorySummary] = Field(default_factory=list)
    validation_issues: List[OpeningBalanceValidationIssue] = Field(default_factory=list)


class OpeningBalanceLineInput(BaseModel):
    account_id: int
    opening_balance: Decimal = Field(ge=Decimal("0.00"))
    opening_balance_type: Literal["DR", "CR"] = "DR"
    notes: Optional[str] = None


class OpeningBalanceBulkSaveRequest(BaseModel):
    financial_year: str
    entry_mode: Literal["FY_OPENING", "MID_YEAR_MIGRATION"] = "FY_OPENING"
    accounting_framework: Optional[Literal["ICAI_AS", "COMPANIES_AS_SCH_III_DIV_I", "IND_AS_SCH_III_DIV_II"]] = None
    entity_type: Optional[Literal["PROPRIETORSHIP", "PARTNERSHIP_LLP", "COMPANY_NON_INDAS", "COMPANY_INDAS"]] = None
    reason: Optional[str] = None
    allow_unbalanced_draft: bool = False
    entries: List[OpeningBalanceLineInput]


class OpeningBalanceValidateResponse(BaseModel):
    financial_year: str
    accounting_framework: str
    entity_type: str
    total_debit: Decimal
    total_credit: Decimal
    difference: Decimal
    excess_side: str
    is_balanced: bool
    can_post: bool
    issues: List[OpeningBalanceValidationIssue] = Field(default_factory=list)


class OpeningBalanceImportRow(BaseModel):
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    opening_balance: Decimal = Field(ge=Decimal("0.00"))
    opening_balance_type: Literal["DR", "CR"] = "DR"
    notes: Optional[str] = None


class OpeningBalanceImportRequest(BaseModel):
    financial_year: str
    entry_mode: Literal["FY_OPENING", "MID_YEAR_MIGRATION"] = "FY_OPENING"
    accounting_framework: Optional[Literal["ICAI_AS", "COMPANIES_AS_SCH_III_DIV_I", "IND_AS_SCH_III_DIV_II"]] = None
    entity_type: Optional[Literal["PROPRIETORSHIP", "PARTNERSHIP_LLP", "COMPANY_NON_INDAS", "COMPANY_INDAS"]] = None
    reason: Optional[str] = None
    dry_run: bool = False
    rows: List[OpeningBalanceImportRow]


class OpeningBalanceImportResponse(BaseModel):
    financial_year: str
    matched_count: int
    unmatched_rows: List[str] = Field(default_factory=list)
    total_debit: Decimal
    total_credit: Decimal
    difference: Decimal
    is_balanced: bool
    posted: bool
    issues: List[OpeningBalanceValidationIssue] = Field(default_factory=list)


class CarryForwardRequest(BaseModel):
    from_financial_year: str
    to_financial_year: str
    accounting_framework: Optional[Literal["ICAI_AS", "COMPANIES_AS_SCH_III_DIV_I", "IND_AS_SCH_III_DIV_II"]] = None
    entity_type: Optional[Literal["PROPRIETORSHIP", "PARTNERSHIP_LLP", "COMPANY_NON_INDAS", "COMPANY_INDAS"]] = None
    close_source_fy: bool = False
    dry_run: bool = True
    reason: Optional[str] = None


class CarryForwardLinePreview(BaseModel):
    account_id: int
    account_code: str
    account_name: str
    group_name: str
    primary_group_name: str
    opening_balance: Decimal
    opening_balance_type: str
    note: Optional[str] = None


class CarryForwardResponse(BaseModel):
    from_financial_year: str
    to_financial_year: str
    accounting_framework: str
    entity_type: str
    net_profit_transferred: Decimal
    profit_transfer_account_name: str
    profit_transfer_type: str  # CR or DR
    total_debit: Decimal
    total_credit: Decimal
    difference: Decimal
    is_balanced: bool
    posted: bool
    lines: List[CarryForwardLinePreview] = Field(default_factory=list)


class FinancialYearConfigUpdateRequest(BaseModel):
    financial_year: str
    accounting_framework: Optional[Literal["ICAI_AS", "COMPANIES_AS_SCH_III_DIV_I", "IND_AS_SCH_III_DIV_II"]] = None
    entity_type: Optional[Literal["PROPRIETORSHIP", "PARTNERSHIP_LLP", "COMPANY_NON_INDAS", "COMPANY_INDAS"]] = None
    is_closed: Optional[bool] = None
    reason: Optional[str] = None


class OpeningBalanceAuditItem(BaseModel):
    id: int
    financial_year: str
    account_id: Optional[int] = None
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    previous_balance: Decimal
    previous_type: str
    new_balance: Decimal
    new_type: str
    action: str
    accounting_framework: Optional[str] = None
    reason: Optional[str] = None
    user_name: Optional[str] = None
    created_at: datetime
