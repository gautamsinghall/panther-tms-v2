export interface FastagIssuerAccount {
  id: number;
  issuing_office_id?: number | null;
  issuer_name: string;
  account_label: string;
  account_identifier?: string | null;
  wallet_mode: "SHARED_POOL" | "PER_VEHICLE";
  wallet_account_id?: number | null;
  wallet_account_name?: string | null;
  low_balance_threshold: number | string;
  is_low_balance: boolean;
  ledger_balance: number | string;
  last_statement_closing_balance?: number | string | null;
  last_statement_date?: string | null;
  is_active: boolean;
  vehicle_wallet_balances: Array<{
    account_id: number;
    account_name: string;
    vehicle_id: number;
    balance: number | string;
  }>;
}

export interface FastagImportRow {
  id: number;
  row_number: number;
  txn_datetime?: string | null;
  txn_date?: string | null;
  vehicle_no_raw?: string | null;
  vehicle_no_norm?: string | null;
  tag_id?: string | null;
  plaza_code?: string | null;
  plaza_name?: string | null;
  activity?: string | null;
  description?: string | null;
  txn_id?: string | null;
  row_type: "TOLL" | "RECHARGE" | "REFUND" | "FEE" | "TRANSFER" | "DEPOSIT" | "TAX_PARKED" | "OTHER";
  sub_type?: string | null;
  dr_cr: "DR" | "CR";
  amount: number | string;
  running_balance?: number | string | null;
  balance_chain_valid?: boolean | null;
  balance_chain_error?: string | null;
  company_vehicle_id?: number | null;
  matched_vehicle_number?: string | null;
  lr_id?: number | null;
  matched_lr_number?: string | null;
  own_truck_challan_id?: number | null;
  trip_match_status: string;
  candidate_trip_ids?: Array<{ lr_id: number; lr_number: string; lr_date: string }> | null;
  recharge_source?: string | null;
  company_bank_account_id?: number | null;
  bank_statement_line_id?: number | null;
  employee_id?: number | null;
  employee_name?: string | null;
  driver_id?: number | null;
  driver_name?: string | null;
  proof_attachment?: string | null;
  needs_review: boolean;
  review_question?: string | null;
  review_resolved: boolean;
  review_resolution?: string | null;
  status: string;
  duplicate_of_row_id?: number | null;
  alert_flags: string[];
  voucher_id?: number | null;
  voucher_number?: string | null;
  fastag_expense_id?: number | null;
  suspense_cleared: boolean;
}

export interface FastagImportBatch {
  id: number;
  batch_number: string;
  issuing_office_id?: number | null;
  issuer_account_id: number;
  issuer_account_label?: string | null;
  issuer_name?: string | null;
  wallet_mode?: string | null;
  parser_profile_id?: number | null;
  parser_profile_name?: string | null;
  file_name: string;
  file_type: string;
  file_size_bytes: number;
  is_pdf: boolean;
  is_scanned_pdf: boolean;
  requires_preview_confirmation: boolean;
  preview_confirmed: boolean;
  status: "NEEDS_MAPPING" | "IN_REVIEW" | "POSTED" | "UNDONE" | "REJECTED";
  opening_balance?: number | string | null;
  closing_balance?: number | string | null;
  expected_closing_balance?: number | string | null;
  footer_cr_total?: number | string | null;
  footer_dr_total?: number | string | null;
  parsed_cr_total: number | string;
  parsed_dr_total: number | string;
  total_rows: number;
  toll_rows: number;
  toll_total: number | string;
  recharge_rows: number;
  recharge_total: number | string;
  refund_rows: number;
  refund_total: number | string;
  fee_rows: number;
  fee_total: number | string;
  other_rows: number;
  duplicate_skipped_count: number;
  zero_amount_skipped_count: number;
  posted_count: number;
  review_pending_count: number;
  unknown_vehicle_count: number;
  unassigned_trip_count: number;
  reconciliation_passed: boolean;
  reconciliation_diff: number | string;
  reconciliation_message?: string | null;
  error_message?: string | null;
  uploaded_by_name?: string | null;
  posted_at?: string | null;
  undone_at?: string | null;
  undo_reason?: string | null;
  created_at: string;
  detected_headers: string[];
  sample_raw_rows: any[][];
  suggested_mapping: Record<string, string>;
  wallet_balance_after?: number | string | null;
  rows: FastagImportRow[];
}

export interface FastagReimbursementClaim {
  id: number;
  claim_number: string;
  import_row_id: number;
  batch_id: number;
  claimant_type: "EMPLOYEE" | "DRIVER";
  employee_id?: number | null;
  employee_name?: string | null;
  driver_id?: number | null;
  driver_name?: string | null;
  claimant_user_id?: number | null;
  claim_date: string;
  age_days: number;
  recharge_amount: number | string;
  imprest_deducted_amount: number | string;
  payable_amount: number | string;
  paid_amount: number | string;
  proof_attachment?: string | null;
  status: "PENDING_APPROVAL" | "APPROVED" | "PAID" | "REJECTED" | "REVERSED";
  repayment_voucher_number?: string | null;
  txn_id?: string | null;
  vehicle_no?: string | null;
  description?: string | null;
  rejection_reason?: string | null;
}

export interface FastagReportsOverview {
  wallets: Array<{
    issuer_account_id: number;
    issuer_name: string;
    account_label: string;
    wallet_mode: string;
    ledger_balance: number | string;
    statement_closing_balance?: number | string | null;
    reconciliation_diff?: number | string | null;
    last_statement_date?: string | null;
    low_balance_threshold: number | string;
    is_low_balance: boolean;
    vehicle_wallet_balances: Array<{
      account_id: number;
      account_name: string;
      vehicle_id: number;
      balance: number | string;
    }>;
  }>;
  vehicle_tolls: Array<any>;
  plaza_tolls: Array<any>;
  trip_tolls: Array<any>;
  unassigned_tolls: Array<any>;
  skipped_rows: Array<any>;
  suspense_aging: Array<any>;
  pending_reimbursements: Array<any>;
  imprest_balances: Array<any>;
  alerts: Array<any>;
  bank_reconciliation: {
    unmatched_fastag_recharges: Array<any>;
    unmatched_bank_fastag_debits: Array<any>;
  };
}
