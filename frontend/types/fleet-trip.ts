export interface TripAdvanceLineItem {
  id?: number;
  account_id: number;
  account_name?: string | null;
  account_code?: string | null;
  ref_no?: string | null;
  dr_cr: "DR" | "CR";
  amount: number | string;
  narration?: string | null;
}

export interface TripAdvanceRecord {
  id: number;
  advance_number: string;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  series_id?: number | null;
  lr_id?: number | null;
  lr_number?: string | null;
  hire_challan_id?: number | null;
  hc_number?: string | null;
  vendor_id?: number | null;
  vendor_name?: string | null;
  vehicle_number: string;
  driver_id?: number | null;
  driver_name?: string | null;
  driver_account_id?: number | null;
  driver_account_name?: string | null;
  debit_account_id?: number | null;
  debit_account_name?: string | null;
  employee_id?: number | null;
  employee_name?: string | null;
  company_bank_account_id?: number | null;
  payment_type: string;
  transaction_type: string;
  instrument_type?: string | null;
  instrument_number?: string | null;
  advance_amount: number | string;
  settled_amount: number | string;
  balance_due: number | string;
  payment_mode: string;
  advance_date: string;
  settlement_date?: string | null;
  trip_expense_id?: number | null;
  voucher_id?: number | null;
  voucher_number?: string | null;
  status: string;
  is_void: boolean;
  remarks?: string | null;
  lines: TripAdvanceLineItem[];
  created_at?: string;
  updated_at?: string;
}

export interface TripExpenseLineItem {
  id?: number;
  lr_id?: number | null;
  lr_number?: string | null;
  expense_category: string;
  advance_amount: number | string;
  amount_release: number | string;
  particulars?: string | null;
  expense_amount?: number | string;
  opening_km?: number | null;
  closing_km?: number | null;
  total_km?: number | null;
  remarks?: string | null;
}

export interface LinkedAdvanceSummary {
  id: number;
  advance_number: string;
  advance_date: string;
  payment_type: string;
  payment_mode: string;
  advance_amount: number | string;
  settled_amount: number | string;
  balance_due: number | string;
  status: string;
}

export interface TripExpenseRecord {
  id: number;
  expense_number: string;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  series_id?: number | null;
  lr_id?: number | null;
  lr_number?: string | null;
  job_id?: number | null;
  hire_challan_id?: number | null;
  hc_number?: string | null;
  from_location?: string | null;
  to_location?: string | null;
  vendor_id?: number | null;
  vendor_name?: string | null;
  vehicle_number: string;
  driver_id?: number | null;
  driver_name?: string | null;
  driver_account_id?: number | null;
  driver_account_name?: string | null;
  credit_account_id?: number | null;
  expense_category: string;
  amount: number | string;
  payment_mode: string;
  expense_date: string;
  from_date?: string | null;
  to_date?: string | null;
  receipt_number?: string | null;
  odometer_km?: number | null;
  opening_km?: number | null;
  closing_km?: number | null;
  total_km?: number | null;
  fuel_liters?: number | string | null;
  plaza_name?: string | null;
  advance_total: number | string;
  driver_expense_total: number | string;
  fastag_amount: number | string;
  net_settlement_amount: number | string;
  driver_outstanding_balance: number | string;
  is_settlement: boolean;
  voucher_id?: number | null;
  voucher_number?: string | null;
  status: string;
  is_void: boolean;
  remarks?: string | null;
  lines: TripExpenseLineItem[];
  linked_advances: LinkedAdvanceSummary[];
  created_at?: string;
  updated_at?: string;
}

export interface TripContextHCOption {
  id: number;
  challan_number: string;
  challan_date: string;
  vehicle_number: string;
  vendor_id?: number | null;
  vendor_name?: string | null;
  driver_id?: number | null;
  driver_name?: string | null;
  from_location?: string | null;
  to_location?: string | null;
  status: string;
}

export interface TripContextByLR {
  lr_id: number;
  lr_number: string;
  vehicle_number?: string | null;
  driver_name?: string | null;
  hire_challans: TripContextHCOption[];
}

export interface TripContextByHC {
  hc_id: number;
  challan_number: string;
  challan_date: string;
  issuing_office_id?: number | null;
  vehicle_number: string;
  from_location?: string | null;
  to_location?: string | null;
  vendor_id?: number | null;
  vendor_name?: string | null;
  vendor_account_id?: number | null;
  vendor_account_name?: string | null;
  vendor_account_code?: string | null;
  driver_id?: number | null;
  driver_name?: string | null;
  driver_account_id?: number | null;
  driver_account_name?: string | null;
  driver_account_code?: string | null;
  driver_ledger_balance: number | string;
  driver_ledger_balance_type: string;
  last_odometer_km?: number | null;
  lrs: {
    id: number;
    lr_number: string;
    lr_date?: string | null;
    origin_city?: string | null;
    destination_city?: string | null;
    vehicle_number?: string | null;
    driver_name?: string | null;
  }[];
  advances: LinkedAdvanceSummary[];
  total_advance_amount: number | string;
  total_open_advance_balance: number | string;
  fastag_trips: {
    id: number;
    trip_number: string;
    origin_name: string;
    destination_name: string;
    toll_count: number;
    status: string;
    last_toll_name?: string | null;
    start_date?: string | null;
  }[];
  recorded_fastag_toll_amount: number | string;
  existing_settlement_expense_id?: number | null;
  existing_settlement_expense_number?: string | null;
}

export interface FastagExpenseLineItem {
  id?: number;
  account_id: number;
  account_name?: string | null;
  account_code?: string | null;
  ref_no?: string | null;
  dr_cr: "DR" | "CR";
  amount: number | string;
  narration?: string | null;
}

export interface FastagExpenseRecord {
  id: number;
  expense_number: string;
  expense_date: string;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  series_id?: number | null;
  hire_challan_id?: number | null;
  hc_number?: string | null;
  lr_id?: number | null;
  lr_number?: string | null;
  trip_expense_id?: number | null;
  trip_expense_number?: string | null;
  trip_expense_date?: string | null;
  trip_expense_total?: number | string | null;
  trip_no?: string | null;
  vehicle_number: string;
  from_location?: string | null;
  to_location?: string | null;
  from_date?: string | null;
  to_date?: string | null;
  amount: number | string;
  dr_account_names: string[];
  cr_account_names: string[];
  voucher_id?: number | null;
  voucher_number?: string | null;
  status: string;
  is_void: boolean;
  remarks?: string | null;
  lines: FastagExpenseLineItem[];
  created_at?: string;
  updated_at?: string;
}

export interface FastagEligibleHC {
  id: number;
  challan_number: string;
  challan_date: string;
  vehicle_number: string;
  from_location?: string | null;
  to_location?: string | null;
  lr_id?: number | null;
  lr_number?: string | null;
  trip_no?: string | null;
  trip_expense_id?: number | null;
  trip_expense_number?: string | null;
  trip_expense_date?: string | null;
  trip_expense_total?: number | string | null;
  suggested_dr_account_id?: number | null;
  suggested_cr_account_id?: number | null;
}

export function numberToIndianWords(num: number): string {
  const a = [
    "", "One ", "Two ", "Three ", "Four ", "Five ", "Six ", "Seven ", "Eight ", "Nine ", "Ten ",
    "Eleven ", "Twelve ", "Thirteen ", "Fourteen ", "Fifteen ", "Sixteen ", "Seventeen ", "Eighteen ", "Nineteen ",
  ];
  const b = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"];
  const n = Math.floor(Math.abs(num));
  const paise = Math.round((Math.abs(num) - n) * 100);
  if (n === 0 && paise === 0) return "Zero Rupees Only";

  const inWords = (val: number): string => {
    let str = "";
    if (val >= 10000000) {
      str += inWords(Math.floor(val / 10000000)) + "Crore ";
      val %= 10000000;
    }
    if (val >= 100000) {
      str += inWords(Math.floor(val / 100000)) + "Lakh ";
      val %= 100000;
    }
    if (val >= 1000) {
      str += inWords(Math.floor(val / 1000)) + "Thousand ";
      val %= 1000;
    }
    if (val >= 100) {
      str += inWords(Math.floor(val / 100)) + "Hundred ";
      val %= 100;
    }
    if (val > 0) {
      if (val < 20) str += a[val];
      else {
        str += b[Math.floor(val / 10)] + " ";
        if (val % 10) str += a[val % 10];
      }
    }
    return str;
  };

  let res = "";
  if (n > 0) res = `Rupees ${inWords(n).trim()}`;
  if (paise > 0) res += `${res ? " and " : ""}${inWords(paise).trim()} Paise`;
  return (res + " Only").trim();
}
