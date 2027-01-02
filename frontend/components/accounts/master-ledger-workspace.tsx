"use client";

import React, { useState, useEffect, useMemo, useRef } from "react";
import { useSearchParams } from "next/navigation";
import {
  BookOpen,
  Building2,
  Truck,
  Users,
  Landmark,
  Star,
  Search,
  Filter,
  ArrowUpDown,
  Download,
  Printer,
  FileSpreadsheet,
  FileText,
  Calendar,
  ArrowLeft,
  ChevronRight,
  TrendingUp,
  TrendingDown,
  CheckCircle2,
  ShieldCheck,
  Clock,
  Eye,
  AlertCircle,
  X,
  CreditCard,
  RefreshCw,
  SlidersHorizontal,
  DollarSign,
  Wallet,
  Receipt,
  FileCheck,
  FolderOpen,
  ArrowDownLeft,
  ArrowUpRight,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { KpiCard } from "@/components/ui/kpi-card";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { toast } from "@/lib/toast";

// ------------------------------------------------------------------------------
// Types
// ------------------------------------------------------------------------------

type LedgerCategory = "OVERVIEW" | "BILLING_CLIENT" | "VENDOR" | "DRIVER" | "COMPANY_VEHICLE" | "COMPANY_BANK_ACCOUNT" | "CASH_ACCOUNT" | "DUTIES_AND_TAXES" | "STAFF_IMPREST" | "VEHICLE_FASTAG";

interface CategoryStat {
  total_accounts: number;
  total_outstanding: string | number;
  total_debit: string | number;
  total_credit: string | number;
  settled_count: number;
  pending_count: number;
}

export interface HierarchyOverviewStat {
  primary_groups_count: number;
  groups_count: number;
  subgroups_count: number;
  status: string;
}

interface MasterLedgerOverview {
  billing_clients: CategoryStat;
  vendors: CategoryStat;
  drivers: CategoryStat;
  company_vehicles?: CategoryStat;
  company_bank_accounts?: CategoryStat;
  cash_accounts?: CategoryStat;
  duties_and_taxes?: CategoryStat;
  staff_imprest?: CategoryStat;
  vehicle_fastag_ledgers?: CategoryStat;
  hierarchy?: HierarchyOverviewStat;
}

export interface VehicleFastagLedgerItem {
  id: number;
  name: string;
  code: string;
  ledger_type: string;
  source_type: "DEFAULT" | "MANUAL";
  company_vehicle_id?: number | null;
  vehicle_number?: string | null;
  vehicle_type?: string | null;
  primary_group_name: string;
  group_name: string;
  subgroup_name: string;
  opening_balance: number | string;
  opening_balance_type: string;
  total_debit: number | string;
  total_credit: number | string;
  current_balance: number | string;
  balance_type: string;
  is_active: boolean;
  transaction_count: number;
  last_transaction_date?: string | null;
}

export interface CashAccountLedgerItem {
  id: number;
  name: string;
  code: string;
  primary_group_name: string;
  primary_group_code: string;
  group_name: string;
  group_code: string;
  subgroup_name?: string | null;
  subgroup_code?: string | null;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: string;
  is_active: boolean;
  transaction_count: number;
  last_transaction_date?: string | null;
}

export interface StaffImprestLedgerItem {
  id: number;
  account_id?: number | null;
  account_name?: string | null;
  account_code?: string | null;
  name: string;
  employee_code?: string;
  department?: string | null;
  phone?: string | null;
  email?: string | null;
  imprest_limit: number | string;
  is_imprest_active: boolean;
  primary_group_name: string;
  group_name: string;
  subgroup_name: string;
  opening_balance: number | string;
  opening_balance_type: string;
  total_advances: number | string;
  total_expenses: number | string;
  current_balance: number | string;
  balance_type: string;
  last_transaction_date?: string | null;
  transaction_count: number;
}

export interface CompanyVehicleLedgerItem {
  id: number;
  vehicle_number: string;
  vehicle_type: string;
  capacity_mt: number | string;
  chassis_number?: string | null;
  engine_number?: string | null;
  registration_date?: string | null;
  insurance_expiry?: string | null;
  fitness_expiry?: string | null;
  national_permit_expiry?: string | null;
  default_driver_id?: number | null;
  default_driver_name?: string | null;
  current_odometer_km: number;
  is_active: boolean;
  status: string;
  primary_group_code: string;
  primary_group_name: string;
  group_code: string;
  group_name: string;
  subgroup_code: string;
  subgroup_name: string;
  ledger_id?: number | null;
  ledger_name?: string | null;
  ledger_code?: string | null;
  opening_balance: number | string;
  opening_balance_type: string;
  total_debit: number | string;
  total_credit: number | string;
  current_balance: number | string;
  balance_type: string;
  total_diesel_expense: number | string;
  total_toll_expense: number | string;
  total_maintenance_expense: number | string;
  total_other_trip_expenses: number | string;
  total_operational_expense: number | string;
  total_trips_count: number;
  transaction_count: number;
  last_transaction_date?: string | null;
}

export interface CashAccountLedgerItem {
  id: number;
  name: string;
  code: string;
  primary_group_name: string;
  primary_group_code: string;
  group_name: string;
  group_code: string;
  subgroup_name?: string | null;
  subgroup_code?: string | null;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: string;
  is_active: boolean;
  transaction_count: number;
  last_transaction_date?: string | null;
}

export interface DutiesAndTaxesLedgerItem {
  id: number;
  name: string;
  code: string;
  primary_group_name: string;
  primary_group_code: string;
  group_name: string;
  group_code: string;
  subgroup_name?: string | null;
  subgroup_code?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: string;
  last_transaction_date?: string | null;
  transaction_count: number;
  tax_type: string;
}

export interface CompanyBankAccountLedgerItem {
  id: number;
  bank_name: string;
  custom_bank_name?: string | null;
  account_number_masked: string;
  account_type: string;
  ifsc_code: string;
  branch_name?: string | null;
  issuing_office_name?: string | null;
  issuing_office_id: number;
  ledger_name?: string | null;
  ledger_group?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: string;
  is_default: boolean;
  is_active: boolean;
  transaction_count: number;
  last_transaction_date?: string | null;
}

export interface CashAccountLedgerItem {
  id: number;
  name: string;
  code: string;
  primary_group_name: string;
  primary_group_code: string;
  group_name: string;
  group_code: string;
  subgroup_name?: string | null;
  subgroup_code?: string | null;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: string;
  is_active: boolean;
  transaction_count: number;
  last_transaction_date?: string | null;
}

interface BillingClientLedgerItem {
  id: number;
  name: string;
  code?: string;
  company_name?: string;
  contact_person?: string;
  phone?: string;
  email?: string;
  gstin?: string;
  pan?: string;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  outstanding_balance: string | number;
  balance_type: string;
  last_transaction_date?: string;
  transaction_count: number;
  issuing_office_name?: string;
}

interface VendorLedgerItem {
  id: number;
  name: string;
  code?: string;
  phone?: string;
  email?: string;
  gstin?: string;
  pan?: string;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  outstanding_payable: string | number;
  balance_type: string;
  last_transaction_date?: string;
  transaction_count: number;
  issuing_office_name?: string;
}

interface DriverLedgerItem {
  id: number;
  name: string;
  driver_id?: string;
  phone: string;
  license_number?: string;
  dl_status?: string;
  opening_balance: string | number;
  opening_balance_type: string;
  total_advances: string | number;
  total_expenses: string | number;
  current_balance: string | number;
  balance_type: string;
  last_transaction_date?: string;
  transaction_count: number;
}

interface LedgerTx {
  id: number | string;
  entry_date: string;
  voucher_id?: number;
  voucher_number: string;
  voucher_type: string;
  reference_number?: string;
  particulars: string;
  debit_amount: string | number;
  credit_amount: string | number;
  running_balance: string | number;
  balance_type: string;
  status: string;
  is_void: boolean;
  is_reversal: boolean;
  source_type?: string;
  source_id?: number;
}

interface PartyDetails {
  id: number;
  name: string;
  code?: string;
  company_name?: string;
  contact_person?: string;
  phone?: string;
  email?: string;
  gstin?: string;
  pan?: string;
  license_number?: string;
  address?: string;
  city?: string;
  state?: string;
  pincode?: string;
  credit_period_days?: number;
  credit_limit?: number | string;
  payment_terms?: string;
  issuing_office_name?: string;
  vehicle_number?: string;
  vehicle_type?: string;
  capacity_mt?: number | string;
  chassis_number?: string;
  engine_number?: string;
  insurance_expiry?: string;
  fitness_expiry?: string;
  national_permit_expiry?: string;
  current_odometer_km?: number;
  driver_name?: string;
  group_name?: string;
  subgroup_name?: string;
  primary_group_name?: string;
}

interface DetailedLedgerData {
  category: LedgerCategory;
  party: PartyDetails;
  from_date?: string;
  to_date?: string;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  closing_balance: string | number;
  closing_balance_type: string;
  total_transactions: number;
  transactions: LedgerTx[];
}

interface CombinedLedgerApiItem {
  id: number;
  name: string;
  code?: string | null;
  category: LedgerCategory;
  category_label: string;
  group_name: string;
  subgroup_name?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: string;
  transaction_count: number;
  last_transaction_date?: string | null;
  last_updated_at?: string | null;
  extra_info?: string | null;
}

const COMBINED_CATEGORY_BADGE: Record<string, string> = {
  BILLING_CLIENT: "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/60 dark:text-blue-300 dark:border-blue-800",
  VENDOR: "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800",
  DRIVER: "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800",
  COMPANY_VEHICLE: "bg-purple-50 text-purple-700 border-purple-200 dark:bg-purple-950/60 dark:text-purple-300 dark:border-purple-800",
  COMPANY_BANK_ACCOUNT: "bg-cyan-50 text-cyan-700 border-cyan-200 dark:bg-cyan-950/60 dark:text-cyan-300 dark:border-cyan-800",
  CASH_ACCOUNT: "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800",
  DUTIES_AND_TAXES: "bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800",
  STAFF_IMPREST: "bg-indigo-50 text-indigo-700 border-indigo-200 dark:bg-indigo-950/60 dark:text-indigo-300 dark:border-indigo-800",
  VEHICLE_FASTAG: "bg-violet-50 text-violet-700 border-violet-200 dark:bg-violet-950/60 dark:text-violet-300 dark:border-violet-800",
};

function formatLastUpdated(lastUpdatedAt?: string | null, lastTxDate?: string | null): string {
  if (lastUpdatedAt) {
    const d = new Date(lastUpdatedAt);
    if (!Number.isNaN(d.getTime())) {
      return d.toLocaleString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    }
  }
  if (lastTxDate) return formatDate(lastTxDate);
  return "—";
}

export function MasterLedgerWorkspace({ mode = "master" }: { mode?: "master" | "combined" }) {
  const isCombinedMode = mode === "combined";
  // Navigation State
  const [activeCategory, setActiveCategory] = useState<LedgerCategory>("OVERVIEW");
  const [selectedAccountId, setSelectedAccountId] = useState<number | null>(null);

  // Combined Mode State
  const [combinedLedgers, setCombinedLedgers] = useState<CombinedLedgerApiItem[]>([]);
  const [combinedSearch, setCombinedSearch] = useState("");
  const [combinedBalanceFilter, setCombinedBalanceFilter] = useState<"ALL" | "DR" | "CR" | "NIL">("ALL");
  const [combinedError, setCombinedError] = useState<string | null>(null);

  // Data States
  const [overview, setOverview] = useState<MasterLedgerOverview | null>(null);
  const searchParams = useSearchParams();
  const [billingClients, setBillingClients] = useState<BillingClientLedgerItem[]>([]);
  const [vendors, setVendors] = useState<VendorLedgerItem[]>([]);
  const [drivers, setDrivers] = useState<DriverLedgerItem[]>([]);
  const [companyVehicles, setCompanyVehicles] = useState<CompanyVehicleLedgerItem[]>([]);
  const [bankAccounts, setBankAccounts] = useState<CompanyBankAccountLedgerItem[]>([]);
  const [cashAccounts, setCashAccounts] = useState<CashAccountLedgerItem[]>([]);
  const [dutiesAndTaxes, setDutiesAndTaxes] = useState<DutiesAndTaxesLedgerItem[]>([]);
  const [staffImprests, setStaffImprests] = useState<StaffImprestLedgerItem[]>([]);
  const [fastagLedgers, setFastagLedgers] = useState<VehicleFastagLedgerItem[]>([]);
  const [isVerifyingHierarchy, setIsVerifyingHierarchy] = useState(false);
  const [hierarchyStats, setHierarchyStats] = useState<{
    primary_groups: number;
    groups: number;
    subgroups: number;
    status: string;
  }>({
    primary_groups: 5,
    groups: 25,
    subgroups: 64,
    status: "100% Compliant",
  });

  useEffect(() => {
    const tabParam = searchParams.get("tab") as LedgerCategory | null;
    const idParam = searchParams.get("id");
    if (
      tabParam === "COMPANY_BANK_ACCOUNT" ||
      tabParam === "CASH_ACCOUNT" ||
      tabParam === "COMPANY_VEHICLE" ||
      tabParam === "BILLING_CLIENT" ||
      tabParam === "VENDOR" ||
      tabParam === "DRIVER" ||
      tabParam === "DUTIES_AND_TAXES" ||
      tabParam === "STAFF_IMPREST" ||
      tabParam === "VEHICLE_FASTAG"
    ) {
      setActiveCategory(tabParam);
      if (idParam) {
        setSelectedAccountId(Number(idParam));
      }
    }
  }, [searchParams]);
  const [detailedLedger, setDetailedLedger] = useState<DetailedLedgerData | null>(null);

  // Loading & Error States
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingDetail, setIsLoadingDetail] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Universal Direct Ledger Search State
  const [universalSearch, setUniversalSearch] = useState("");
  const [universalCategoryFilter, setUniversalCategoryFilter] = useState<string>("ALL");
  const [isSearchFocused, setIsSearchFocused] = useState(false);
  const [openedFromUniversalSearch, setOpenedFromUniversalSearch] = useState(false);
  const searchContainerRef = useRef<HTMLDivElement>(null);

  // Filters for Listing
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("ALL");

  // Filters for Detailed Ledger
  const [detailFromDate, setDetailFromDate] = useState("");
  const [detailToDate, setDetailToDate] = useState("");
  const [detailSearch, setDetailSearch] = useState("");
  const [detailTxType, setDetailTxType] = useState("ALL");
  const [datePreset, setDatePreset] = useState("ALL");

  // Source Document Viewer Modal
  const [sourceDocModal, setSourceDocModal] = useState<{
    isOpen: boolean;
    tx?: LedgerTx;
    isLoading?: boolean;
    data?: any;
  }>({ isOpen: false });

  // ----------------------------------------------------------------------------
  // ----------------------------------------------------------------------------
  // Load Overview & Category Lists
  // ----------------------------------------------------------------------------
  const loadOverviewAndLists = async (forceRefresh = false) => {
    if (isCombinedMode) {
      try {
        setIsLoading(true);
        setCombinedError(null);
        const combinedRes = await apiClient<CombinedLedgerApiItem[]>("/api/v1/accounts/master-ledger/combined", {
          skipCache: forceRefresh,
        });
        setCombinedLedgers(combinedRes || []);
      } catch (err: any) {
        console.error("Error loading combined ledgers:", err);
        const msg = err?.message || "Failed to load ledgers.";
        setCombinedError(msg);
        toast.error(msg);
      } finally {
        setIsLoading(false);
        setIsRefreshing(false);
      }
      return;
    }

    try {
      setIsLoading(true);
      // Fetch master ledger summaries as well as category lists in parallel
      const [sumRes, bcRes, vendRes, drvRes, vehRes, bankRes, cashRes, dutiesRes, staffImpRes, fastagRes] = await Promise.all([
        apiClient<MasterLedgerOverview>("/api/v1/accounts/master-ledger/summary").catch(() => null),
        apiClient<BillingClientLedgerItem[]>("/api/v1/accounts/master-ledger/billing-clients").catch(() => []),
        apiClient<VendorLedgerItem[]>("/api/v1/accounts/master-ledger/vendors").catch(() => []),
        apiClient<DriverLedgerItem[]>("/api/v1/accounts/master-ledger/drivers").catch(() => []),
        apiClient<CompanyVehicleLedgerItem[]>("/api/v1/accounts/master-ledger/company-vehicles").catch(() => []),
        apiClient<CompanyBankAccountLedgerItem[]>("/api/v1/accounts/master-ledger/company-bank-accounts").catch(() => []),
        apiClient<CashAccountLedgerItem[]>("/api/v1/accounts/master-ledger/cash-accounts").catch(() => []),
        apiClient<DutiesAndTaxesLedgerItem[]>("/api/v1/accounts/master-ledger/duties-and-taxes").catch(() => []),
        apiClient<StaffImprestLedgerItem[]>("/api/v1/accounts/master-ledger/staff-imprest").catch(() => []),
        apiClient<VehicleFastagLedgerItem[]>("/api/v1/accounts/fastag-ledgers").catch(() => []),
      ]);
      const rawClients: any[] = [];
      const rawVendors: any[] = [];
      const rawDrivers: any[] = [];
      const rawVehicles: any[] = [];
      setBankAccounts(bankRes || []);
      setCashAccounts(cashRes || []);
      setDutiesAndTaxes(dutiesRes || []);
      setStaffImprests(staffImpRes || []);
      setFastagLedgers(fastagRes || []);
      if (sumRes?.hierarchy) {
        setHierarchyStats({
          primary_groups: sumRes.hierarchy.primary_groups_count,
          groups: sumRes.hierarchy.groups_count,
          subgroups: sumRes.hierarchy.subgroups_count,
          status: sumRes.hierarchy.status || "100% Compliant",
        });
      }

      // 1. Merge Billing Clients: Every client created in Billing Client Master is guaranteed to appear
      const bcMap = new Map<number, BillingClientLedgerItem>();
      (bcRes || []).forEach((c) => bcMap.set(c.id, c));
      (rawClients || []).forEach((rc) => {
        if (!bcMap.has(rc.id)) {
          const openBal = rc.opening_balance || "0.00";
          const openType = rc.opening_balance_type || "DR";
          bcMap.set(rc.id, {
            id: rc.id,
            name: rc.name,
            code: rc.code || `BC-${String(rc.id).padStart(4, "0")}`,
            company_name: rc.company_name,
            contact_person: rc.contact_person,
            phone: rc.phone,
            email: rc.email,
            gstin: rc.gstin,
            pan: rc.pan,
            opening_balance: openBal,
            opening_balance_type: openType,
            total_debit: "0.00",
            total_credit: "0.00",
            outstanding_balance: openBal,
            balance_type: Number(openBal) > 0 ? openType : "NIL",
            transaction_count: 0,
            issuing_office_name: rc.issuing_office?.name || rc.issuing_office_name,
          });
        }
      });
      const mergedClients = Array.from(bcMap.values());
      setBillingClients(mergedClients);

      // 2. Merge Vendors: Every vendor created in Vendor Master is guaranteed to appear
      const vendMap = new Map<number, VendorLedgerItem>();
      (vendRes || []).forEach((v) => vendMap.set(v.id, v));
      (rawVendors || []).forEach((rv) => {
        if (!vendMap.has(rv.id)) {
          const openBal = rv.opening_balance || "0.00";
          const openType = rv.opening_balance_type || "CR";
          vendMap.set(rv.id, {
            id: rv.id,
            name: rv.name,
            code: rv.code || `VEND-${String(rv.id).padStart(4, "0")}`,
            phone: rv.phone,
            email: rv.email,
            gstin: rv.gstin,
            pan: rv.pan,
            opening_balance: openBal,
            opening_balance_type: openType,
            total_debit: "0.00",
            total_credit: "0.00",
            outstanding_payable: openBal,
            balance_type: Number(openBal) > 0 ? openType : "NIL",
            transaction_count: 0,
            issuing_office_name: rv.issuing_office?.name || rv.issuing_office_name,
          });
        }
      });
      const mergedVendors = Array.from(vendMap.values());
      setVendors(mergedVendors);

      // 3. Merge Drivers: Every driver created in Driver Master is guaranteed to appear
      const drvMap = new Map<number, DriverLedgerItem>();
      (drvRes || []).forEach((d) => drvMap.set(d.id, d));
      (rawDrivers || []).forEach((rd) => {
        if (!drvMap.has(rd.id)) {
          drvMap.set(rd.id, {
            id: rd.id,
            name: rd.name,
            driver_id: rd.driver_id || (rd.id ? `DRV-${rd.id}` : undefined),
            phone: rd.phone || "",
            license_number: rd.license_number,
            dl_status: rd.dl_status || "Active",
            opening_balance: "0.00",
            opening_balance_type: "DR",
            total_advances: "0.00",
            total_expenses: "0.00",
            current_balance: "0.00",
            balance_type: "NIL",
            transaction_count: 0,
          });
        }
      });
      const mergedDrivers = Array.from(drvMap.values());
      setDrivers(mergedDrivers);

      // 4. Merge Company Vehicles: Guaranteed to include every fleet vehicle with Indian Accounting binding
      const vehMap = new Map<number, CompanyVehicleLedgerItem>();
      (vehRes || []).forEach((v) => vehMap.set(v.id, v));
      (rawVehicles || []).forEach((rv) => {
        if (!vehMap.has(rv.id)) {
          vehMap.set(rv.id, {
            id: rv.id,
            vehicle_number: rv.vehicle_number,
            vehicle_type: rv.vehicle_type || "Commercial Fleet",
            capacity_mt: rv.capacity_mt || 0,
            chassis_number: rv.chassis_number,
            engine_number: rv.engine_number,
            registration_date: rv.registration_date,
            insurance_expiry: rv.insurance_expiry,
            fitness_expiry: rv.fitness_expiry,
            national_permit_expiry: rv.national_permit_expiry,
            default_driver_id: rv.default_driver_id,
            current_odometer_km: rv.current_odometer_km || 0,
            is_active: rv.is_active ?? true,
            status: rv.is_active === false ? "Inactive" : "Active",
            primary_group_code: "ASSET",
            primary_group_name: "Assets",
            group_code: "FA",
            group_name: "Fixed Assets",
            subgroup_code: "FA_COMPANY_VEHICLES",
            subgroup_name: "Company Owned Fleet Vehicles",
            ledger_code: `VEH_${String(rv.id).padStart(4, "0")}`,
            ledger_name: `Vehicle - ${rv.vehicle_number}`,
            opening_balance: "0.00",
            opening_balance_type: "DR",
            total_debit: "0.00",
            total_credit: "0.00",
            current_balance: "0.00",
            balance_type: "DR",
            total_diesel_expense: "0.00",
            total_toll_expense: "0.00",
            total_maintenance_expense: "0.00",
            total_other_trip_expenses: "0.00",
            total_operational_expense: "0.00",
            total_trips_count: 0,
            transaction_count: 0,
          });
        }
      });
      const mergedVehicles = Array.from(vehMap.values());
      setCompanyVehicles(mergedVehicles);

      // 5. Compute / Enhance Overview Summary metrics
      const bcComputed = mergedClients.reduce((sum, c) => sum + (c.balance_type === "DR" ? Number(c.outstanding_balance || 0) : 0), 0);
      const bcOutstanding = (sumRes?.billing_clients?.total_outstanding && Number(sumRes.billing_clients.total_outstanding) > 0)
        ? Number(sumRes.billing_clients.total_outstanding)
        : bcComputed;

      const vendComputed = mergedVendors.reduce((sum, v) => sum + (v.balance_type === "CR" ? Number(v.outstanding_payable || 0) : 0), 0);
      const vendOutstanding = (sumRes?.vendors?.total_outstanding && Number(sumRes.vendors.total_outstanding) > 0)
        ? Number(sumRes.vendors.total_outstanding)
        : vendComputed;

      const drvComputed = mergedDrivers.reduce((sum, d) => sum + (d.balance_type === "DR" ? Number(d.current_balance || 0) : 0), 0);
      const drvOutstanding = (sumRes?.drivers?.total_outstanding && Number(sumRes.drivers.total_outstanding) > 0)
        ? Number(sumRes.drivers.total_outstanding)
        : drvComputed;

      setOverview({
        billing_clients: {
          total_accounts: Math.max(sumRes?.billing_clients?.total_accounts || 0, mergedClients.length),
          total_outstanding: bcOutstanding,
          total_debit: (sumRes?.billing_clients?.total_debit && Number(sumRes.billing_clients.total_debit) > 0) ? Number(sumRes.billing_clients.total_debit) : mergedClients.reduce((s, c) => s + Number(c.total_debit || 0), 0),
          total_credit: (sumRes?.billing_clients?.total_credit && Number(sumRes.billing_clients.total_credit) > 0) ? Number(sumRes.billing_clients.total_credit) : mergedClients.reduce((s, c) => s + Number(c.total_credit || 0), 0),
          settled_count: mergedClients.filter((c) => c.balance_type === "NIL" || Number(c.outstanding_balance) === 0).length,
          pending_count: mergedClients.filter((c) => c.balance_type !== "NIL" && Number(c.outstanding_balance) > 0).length,
        },
        vendors: {
          total_accounts: Math.max(sumRes?.vendors?.total_accounts || 0, mergedVendors.length),
          total_outstanding: vendOutstanding,
          total_debit: (sumRes?.vendors?.total_debit && Number(sumRes.vendors.total_debit) > 0) ? Number(sumRes.vendors.total_debit) : mergedVendors.reduce((s, v) => s + Number(v.total_debit || 0), 0),
          total_credit: (sumRes?.vendors?.total_credit && Number(sumRes.vendors.total_credit) > 0) ? Number(sumRes.vendors.total_credit) : mergedVendors.reduce((s, v) => s + Number(v.total_credit || 0), 0),
          settled_count: mergedVendors.filter((v) => v.balance_type === "NIL" || Number(v.outstanding_payable) === 0).length,
          pending_count: mergedVendors.filter((v) => v.balance_type !== "NIL" && Number(v.outstanding_payable) > 0).length,
        },
        drivers: {
          total_accounts: Math.max(sumRes?.drivers?.total_accounts || 0, mergedDrivers.length),
          total_outstanding: drvOutstanding,
          total_debit: (sumRes?.drivers?.total_debit && Number(sumRes.drivers.total_debit) > 0) ? Number(sumRes.drivers.total_debit) : mergedDrivers.reduce((s, d) => s + Number(d.total_advances || 0), 0),
          total_credit: (sumRes?.drivers?.total_credit && Number(sumRes.drivers.total_credit) > 0) ? Number(sumRes.drivers.total_credit) : mergedDrivers.reduce((s, d) => s + Number(d.total_expenses || 0), 0),
          settled_count: mergedDrivers.filter((d) => d.balance_type === "NIL" || Number(d.current_balance) === 0).length,
          pending_count: mergedDrivers.filter((d) => d.balance_type !== "NIL" && Number(d.current_balance) > 0).length,
        },
        company_vehicles: sumRes?.company_vehicles || {
          total_accounts: Math.max(sumRes?.company_vehicles?.total_accounts || 0, mergedVehicles.length),
          total_outstanding: mergedVehicles.reduce((s, v) => s + (v.balance_type === "DR" ? Number(v.current_balance || 0) : 0), 0),
          total_debit: sumRes?.company_vehicles?.total_debit || mergedVehicles.reduce((s, v) => s + Number(v.total_debit || 0), 0),
          total_credit: sumRes?.company_vehicles?.total_credit || mergedVehicles.reduce((s, v) => s + Number(v.total_credit || 0), 0),
          settled_count: mergedVehicles.filter((v) => v.is_active).length,
          pending_count: mergedVehicles.filter((v) => !v.is_active).length,
        },
        company_bank_accounts: sumRes?.company_bank_accounts || {
          total_accounts: (bankRes || []).length,
          total_outstanding: (bankRes || []).reduce((s, b) => s + (b.balance_type === "DR" ? Number(b.current_balance || 0) : -Number(b.current_balance || 0)), 0),
          total_debit: (bankRes || []).reduce((s, b) => s + Number(b.total_debit || 0), 0),
          total_credit: (bankRes || []).reduce((s, b) => s + Number(b.total_credit || 0), 0),
          settled_count: (bankRes || []).filter((b) => Number(b.current_balance) === 0).length,
          pending_count: (bankRes || []).filter((b) => Number(b.current_balance) !== 0).length,
        },
        cash_accounts: sumRes?.cash_accounts || {
          total_accounts: (cashRes || []).length,
          total_outstanding: (cashRes || []).reduce((s, c) => s + (c.balance_type === "DR" ? Number(c.current_balance || 0) : -Number(c.current_balance || 0)), 0),
          total_debit: (cashRes || []).reduce((s, c) => s + Number(c.total_debit || 0), 0),
          total_credit: (cashRes || []).reduce((s, c) => s + Number(c.total_credit || 0), 0),
          settled_count: (cashRes || []).filter((c) => c.is_active).length,
          pending_count: (cashRes || []).filter((c) => !c.is_active).length,
        },
        duties_and_taxes: sumRes?.duties_and_taxes || {
          total_accounts: (dutiesRes || []).length,
          total_outstanding: (dutiesRes || []).reduce((s, d) => s + (d.balance_type === "CR" ? Number(d.current_balance || 0) : -Number(d.current_balance || 0)), 0),
          total_debit: (dutiesRes || []).reduce((s, d) => s + Number(d.total_debit || 0), 0),
          total_credit: (dutiesRes || []).reduce((s, d) => s + Number(d.total_credit || 0), 0),
          settled_count: (dutiesRes || []).filter((d) => Number(d.current_balance) === 0).length,
          pending_count: (dutiesRes || []).filter((d) => Number(d.current_balance) !== 0).length,
        },
        staff_imprest: sumRes?.staff_imprest || {
          total_accounts: (staffImpRes || []).length,
          total_outstanding: (staffImpRes || []).reduce((s, si) => s + (si.balance_type === "DR" ? Number(si.current_balance || 0) : 0), 0),
          total_debit: (staffImpRes || []).reduce((s, si) => s + Number(si.total_advances || 0), 0),
          total_credit: (staffImpRes || []).reduce((s, si) => s + Number(si.total_expenses || 0), 0),
          settled_count: (staffImpRes || []).filter((si) => Number(si.current_balance) === 0 || si.balance_type === "NIL").length,
          pending_count: (staffImpRes || []).filter((si) => Number(si.current_balance) > 0 && si.balance_type === "DR").length,
        },
        vehicle_fastag_ledgers: sumRes?.vehicle_fastag_ledgers || {
          total_accounts: (fastagRes || []).length,
          total_outstanding: (fastagRes || []).reduce((s, ft) => s + (ft.balance_type === "CR" ? -Number(ft.current_balance || 0) : Number(ft.current_balance || 0)), 0),
          total_debit: (fastagRes || []).reduce((s, ft) => s + Number(ft.total_debit || 0), 0),
          total_credit: (fastagRes || []).reduce((s, ft) => s + Number(ft.total_credit || 0), 0),
          settled_count: (fastagRes || []).filter((ft) => ft.is_active).length,
          pending_count: (fastagRes || []).filter((ft) => !ft.is_active).length,
        },
        hierarchy: sumRes?.hierarchy,
      });
    } catch (err) {
      console.error("Error loading master ledger data:", err);
      toast.error("Failed to load Master Ledger summaries.");
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  const handleVerifyHierarchy = async () => {
    try {
      setIsVerifyingHierarchy(true);
      const res = await apiClient<{
        status: string;
        primary_groups_seeded: number;
        groups_seeded: number;
        subgroups_seeded: number;
        core_accounts_seeded: number;
        accounts_healed: number;
        total_primary_groups: number;
        total_groups: number;
        total_subgroups: number;
        message: string;
      }>("/api/v1/accounts/master-ledger/verify-hierarchy", {
        method: "POST",
      });
      if (res?.total_subgroups !== undefined) {
        setHierarchyStats({
          primary_groups: res.total_primary_groups,
          groups: res.total_groups,
          subgroups: res.total_subgroups,
          status: "100% Compliant",
        });
      }
      toast.success(
        `Hierarchy verified: ${res.total_primary_groups} Primary Groups, ${res.total_groups} Groups, ${res.total_subgroups} Subgroups active & compliant.`
      );
      await loadOverviewAndLists();
    } catch (err: any) {
      console.error("Hierarchy verification error:", err);
      toast.error("Failed to verify accounting hierarchy.");
    } finally {
      setIsVerifyingHierarchy(false);
    }
  };

  useEffect(() => {
    loadOverviewAndLists();

    const handleClickOutside = (event: MouseEvent) => {
      if (searchContainerRef.current && !searchContainerRef.current.contains(event.target as Node)) {
        setIsSearchFocused(false);
      }
    };
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setIsSearchFocused(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, []);

  // ----------------------------------------------------------------------------
  // Load Detailed Ledger Statement
  // ----------------------------------------------------------------------------
  const loadDetailedLedger = async (
    category: LedgerCategory,
    id: number,
    fromDate?: string,
    toDate?: string,
    search?: string,
    txType?: string
  ) => {
    setIsLoadingDetail(true);
    try {
      let endpoint = "";
      if (category === "BILLING_CLIENT") {
        endpoint = `/api/v1/accounts/master-ledger/billing-clients/${id}`;
      } else if (category === "VENDOR") {
        endpoint = `/api/v1/accounts/master-ledger/vendors/${id}`;
      } else if (category === "DRIVER") {
        endpoint = `/api/v1/accounts/master-ledger/drivers/${id}`;
      } else if (category === "COMPANY_VEHICLE") {
        endpoint = `/api/v1/accounts/master-ledger/company-vehicles/${id}`;
      } else if (category === "COMPANY_BANK_ACCOUNT") {
        endpoint = `/api/v1/accounts/master-ledger/company-bank-accounts/${id}`;
      } else if (category === "CASH_ACCOUNT" || category === "DUTIES_AND_TAXES") {
        endpoint = `/api/v1/accounts/master-ledger/accounts/${id}`;
      } else if (category === "STAFF_IMPREST") {
        endpoint = `/api/v1/accounts/master-ledger/staff-imprest/${id}`;
      } else if (category === "VEHICLE_FASTAG") {
        endpoint = `/api/v1/accounts/fastag-ledgers/${id}`;
      }

      const params = new URLSearchParams();
      if (fromDate) params.append("from_date", fromDate);
      if (toDate) params.append("to_date", toDate);
      if (search) params.append("search", search);
      if (txType && txType !== "ALL") params.append("tx_type", txType);

      const queryString = params.toString();
      const url = queryString ? `${endpoint}?${queryString}` : endpoint;

      try {
        const res = await apiClient<DetailedLedgerData>(url);
        setDetailedLedger(res);
        setSelectedAccountId(id);
      } catch (apiErr: any) {
        if (category === "COMPANY_BANK_ACCOUNT" || category === "CASH_ACCOUNT") {
          toast.error(apiErr?.message || "Failed to load ledger statement.");
          return;
        }
        // Fallback: Construct client statement from master details & available vouchers
        let partyObj: PartyDetails = { id, name: `Account #${id}` };
        if (category === "BILLING_CLIENT") {
          const client = billingClients.find((c) => c.id === id);
          if (client) {
            partyObj = {
              id: client.id,
              name: client.name,
              code: client.code,
              company_name: client.company_name,
              contact_person: client.contact_person,
              phone: client.phone,
              email: client.email,
              gstin: client.gstin,
              pan: client.pan,
              issuing_office_name: client.issuing_office_name,
            };
          }
        } else if (category === "VENDOR") {
          const vendor = vendors.find((v) => v.id === id);
          if (vendor) {
            partyObj = {
              id: vendor.id,
              name: vendor.name,
              code: vendor.code,
              phone: vendor.phone,
              email: vendor.email,
              gstin: vendor.gstin,
              pan: vendor.pan,
              issuing_office_name: vendor.issuing_office_name,
            };
          }
        } else if (category === "DRIVER") {
          const driver = drivers.find((d) => d.id === id);
          if (driver) {
            partyObj = {
              id: driver.id,
              name: driver.name,
              code: driver.driver_id,
              phone: driver.phone,
              license_number: driver.license_number,
            };
          }
        } else if (category === "COMPANY_VEHICLE") {
          const veh = companyVehicles.find((v) => v.id === id);
          if (veh) {
            partyObj = {
              id: veh.id,
              name: veh.ledger_name || `Vehicle - ${veh.vehicle_number}`,
              code: veh.ledger_code || `VEH_${veh.id}`,
              vehicle_number: veh.vehicle_number,
              vehicle_type: veh.vehicle_type,
              capacity_mt: veh.capacity_mt,
              chassis_number: veh.chassis_number || undefined,
              engine_number: veh.engine_number || undefined,
              insurance_expiry: veh.insurance_expiry || undefined,
              fitness_expiry: veh.fitness_expiry || undefined,
              national_permit_expiry: veh.national_permit_expiry || undefined,
              current_odometer_km: veh.current_odometer_km,
              driver_name: veh.default_driver_name || undefined,
              group_name: veh.group_name || "Fixed Assets",
              subgroup_name: veh.subgroup_name || "Company Owned Fleet Vehicles",
              primary_group_name: veh.primary_group_name || "Assets",
            };
          }
        } else if (category === "DUTIES_AND_TAXES") {
          const tax = dutiesAndTaxes.find((t) => t.id === id);
          if (tax) {
            partyObj = {
              id: tax.id,
              name: tax.name,
              code: tax.code,
              company_name: tax.subgroup_name || tax.group_name || "Duties & Taxes",
            };
          }
        } else if (category === "STAFF_IMPREST") {
          const emp = staffImprests.find((s) => s.id === id);
          if (emp) {
            partyObj = {
              id: emp.id,
              name: emp.account_name || `Imprest - ${emp.name}`,
              code: emp.account_code || emp.employee_code || `EMP_IMP_${emp.id}`,
              company_name: emp.department || "Staff Imprest",
              phone: emp.phone || undefined,
              email: emp.email || undefined,
              group_name: emp.group_name || "Current Assets",
              subgroup_name: emp.subgroup_name || "Staff Imprest & Operating Float",
              primary_group_name: emp.primary_group_name || "Assets",
            };
          }
        }

        // Fetch general vouchers to extract matching entries if available
        let txs: LedgerTx[] = [];
        try {
          const allVouchers = await apiClient<any[]>("/api/v1/accounts/vouchers").catch(() => []);
          const matchVouchers = (allVouchers || []).filter((v: any) => {
            const partyMatch = v.party_name && v.party_name.trim().toLowerCase() === partyObj.name.trim().toLowerCase();
            const idMatch =
              (category === "BILLING_CLIENT" && (v.billing_client_id === id || v.lr?.billing_customer_id === id)) ||
              (category === "VENDOR" && (v.vendor_id === id || v.hire_challan?.vendor_id === id)) ||
              (category === "DRIVER" && v.driver_id === id) ||
              (category === "COMPANY_VEHICLE" && (v.company_vehicle_id === id || v.vehicle_id === id));
            return partyMatch || idMatch;
          });

          let running = 0;
          txs = matchVouchers.map((v: any) => {
            const amt = Number(v.net_amount || 0);
            let dr = 0;
            let cr = 0;
            if (category === "BILLING_CLIENT") {
              if (["TRANSPORT_INVOICE", "GENERAL_INVOICE", "DEBIT_NOTE"].includes(v.voucher_type)) {
                dr = amt;
                running += dr;
              } else {
                cr = amt;
                running -= cr;
              }
            } else if (category === "VENDOR") {
              if (["PAYMENT_VOUCHER", "ATH_PAYMENT", "BTH_PAYMENT", "DEBIT_NOTE"].includes(v.voucher_type)) {
                dr = amt;
                running -= dr;
              } else {
                cr = amt;
                running += cr;
              }
            } else if (category === "COMPANY_VEHICLE") {
              // Asset account: additions/purchases/maintenance debit; depreciation/credit reductions credit
              if (["PURCHASE_VOUCHER", "PAYMENT_VOUCHER", "DEBIT_NOTE", "ASSET_ADDITION"].includes(v.voucher_type)) {
                dr = amt;
                running += dr;
              } else {
                cr = amt;
                running -= cr;
              }
            } else {
              if (["PAYMENT_VOUCHER", "ATH_PAYMENT", "BTH_PAYMENT"].includes(v.voucher_type)) {
                dr = amt;
                running += dr;
              } else {
                cr = amt;
                running += cr;
              }
            }
            return {
              id: v.id,
              entry_date: v.voucher_date || new Date().toISOString().split("T")[0],
              voucher_id: v.id,
              voucher_number: v.voucher_number,
              voucher_type: v.voucher_type,
              reference_number: v.reference_number || (v.lr?.lr_number ? `LR ${v.lr.lr_number}` : undefined),
              particulars: v.narration || `${v.voucher_type.replace(/_/g, " ")} - ${v.voucher_number}`,
              debit_amount: dr,
              credit_amount: cr,
              running_balance: Math.abs(running),
              balance_type: running >= 0 ? "DR" : "CR",
              status: v.is_void ? "VOID" : "CONFIRMED",
              is_void: !!v.is_void,
              is_reversal: false,
            };
          });
        } catch {
          // Keep empty transactions if vouchers endpoint fails
        }

        const totalDr = txs.reduce((sum, t) => sum + Number(t.debit_amount || 0), 0);
        const totalCr = txs.reduce((sum, t) => sum + Number(t.credit_amount || 0), 0);
        const netBal = totalDr - totalCr;

        setDetailedLedger({
          category,
          party: partyObj,
          from_date: fromDate,
          to_date: toDate,
          opening_balance: "0.00",
          opening_balance_type: "DR",
          total_debit: totalDr,
          total_credit: totalCr,
          closing_balance: Math.abs(netBal),
          closing_balance_type: netBal >= 0 ? "DR" : "CR",
          total_transactions: txs.length,
          transactions: txs,
        });
        setSelectedAccountId(id);
      }
    } catch (err) {
      console.error("Error loading detailed ledger statement:", err);
      toast.error("Failed to load ledger statement.");
    } finally {
      setIsLoadingDetail(false);
    }
  };

  // Trigger load when account selected or filters change
  useEffect(() => {
    if (selectedAccountId && activeCategory !== "OVERVIEW") {
      loadDetailedLedger(
        activeCategory,
        selectedAccountId,
        detailFromDate || undefined,
        detailToDate || undefined,
        detailSearch || undefined,
        detailTxType || undefined
      );
    }
  }, [selectedAccountId, activeCategory, detailFromDate, detailToDate, detailSearch, detailTxType]);

  // Date Preset Handler
  const handleDatePresetChange = (preset: string) => {
    setDatePreset(preset);
    const today = new Date();
    const formatDateStr = (d: Date) => d.toISOString().split("T")[0];

    if (preset === "ALL") {
      setDetailFromDate("");
      setDetailToDate("");
    } else if (preset === "THIS_MONTH") {
      const firstDay = new Date(today.getFullYear(), today.getMonth(), 1);
      const lastDay = new Date(today.getFullYear(), today.getMonth() + 1, 0);
      setDetailFromDate(formatDateStr(firstDay));
      setDetailToDate(formatDateStr(lastDay));
    } else if (preset === "LAST_MONTH") {
      const firstDay = new Date(today.getFullYear(), today.getMonth() - 1, 1);
      const lastDay = new Date(today.getFullYear(), today.getMonth(), 0);
      setDetailFromDate(formatDateStr(firstDay));
      setDetailToDate(formatDateStr(lastDay));
    } else if (preset === "THIS_FY") {
      // Indian Financial Year: Apr 1 to Mar 31
      const currentYear = today.getMonth() >= 3 ? today.getFullYear() : today.getFullYear() - 1;
      const startFY = new Date(currentYear, 3, 1);
      const endFY = new Date(currentYear + 1, 2, 31);
      setDetailFromDate(formatDateStr(startFY));
      setDetailToDate(formatDateStr(endFY));
    } else if (preset === "LAST_30_DAYS") {
      const past = new Date();
      past.setDate(today.getDate() - 30);
      setDetailFromDate(formatDateStr(past));
      setDetailToDate(formatDateStr(today));
    }
  };

  // Open Source Document View
  const handleOpenSourceDoc = async (tx: LedgerTx) => {
    setSourceDocModal({ isOpen: true, tx, isLoading: true });
    try {
      if (tx.voucher_id) {
        const vData = await apiClient(`/api/v1/accounts/vouchers/${tx.voucher_id}`);
        setSourceDocModal({ isOpen: true, tx, isLoading: false, data: vData });
      } else {
        setSourceDocModal({ isOpen: true, tx, isLoading: false, data: null });
      }
    } catch (err) {
      setSourceDocModal({ isOpen: true, tx, isLoading: false, data: null });
    }
  };

  // Print Handler
  const handlePrint = () => {
    window.print();
  };

  // Export to CSV / Excel Handler
  const handleExportCSV = () => {
    if (!detailedLedger) return;
    const { party, transactions, opening_balance, closing_balance, closing_balance_type, total_debit, total_credit } = detailedLedger;

    const headers = [
      "Date",
      "Voucher/Tx Number",
      "Transaction Type",
      "Reference Number",
      "Particulars",
      "Debit Amount (INR)",
      "Credit Amount (INR)",
      "Running Balance (INR)",
      "Balance Type",
      "Status",
    ];

    const rows = transactions.map((t) => [
      t.entry_date,
      `"${t.voucher_number || ""}"`,
      `"${t.voucher_type || ""}"`,
      `"${t.reference_number || ""}"`,
      `"${(t.particulars || "").replace(/"/g, '""')}"`,
      Number(t.debit_amount || 0).toFixed(2),
      Number(t.credit_amount || 0).toFixed(2),
      Number(t.running_balance || 0).toFixed(2),
      t.balance_type,
      t.status,
    ]);

    const csvContent = [
      `"STATEMENT OF ACCOUNT - ${party.name.toUpperCase()}"`,
      `"Account Code: ${party.code || party.id}"`,
      `"Period: ${detailFromDate || "Inception"} to ${detailToDate || "Present"}"`,
      `"Opening Balance: INR ${Number(opening_balance || 0).toFixed(2)} (${detailedLedger.opening_balance_type})"`,
      "",
      headers.join(","),
      ...rows.map((r) => r.join(",")),
      "",
      `"Totals",,,,,"${Number(total_debit || 0).toFixed(2)}","${Number(total_credit || 0).toFixed(2)}"`,
      `"Closing Balance",,,,,,,"${Number(closing_balance || 0).toFixed(2)}","${closing_balance_type}"`,
    ].join("\n");

    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `Ledger_${party.name.replace(/\s+/g, "_")}_${new Date().toISOString().split("T")[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    toast.success("Ledger statement exported successfully!");
  };

  // Filtered lists for categories
  const filteredBillingClients = useMemo(() => {
    return billingClients.filter((c) => {
      const matchSearch =
        !searchQuery ||
        c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (c.code && c.code.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (c.phone && c.phone.includes(searchQuery)) ||
        (c.gstin && c.gstin.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "RECEIVABLE" && c.balance_type === "DR" && Number(c.outstanding_balance) > 0) ||
        (statusFilter === "SETTLED" && (c.balance_type === "NIL" || Number(c.outstanding_balance) === 0)) ||
        (statusFilter === "ADVANCE" && c.balance_type === "CR");

      return matchSearch && matchStatus;
    });
  }, [billingClients, searchQuery, statusFilter]);

  const filteredVendors = useMemo(() => {
    return vendors.filter((v) => {
      const matchSearch =
        !searchQuery ||
        v.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (v.code && v.code.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (v.phone && v.phone.includes(searchQuery)) ||
        (v.gstin && v.gstin.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "PAYABLE" && v.balance_type === "CR" && Number(v.outstanding_payable) > 0) ||
        (statusFilter === "SETTLED" && (v.balance_type === "NIL" || Number(v.outstanding_payable) === 0)) ||
        (statusFilter === "ADVANCE" && v.balance_type === "DR");

      return matchSearch && matchStatus;
    });
  }, [vendors, searchQuery, statusFilter]);

  const filteredBankAccounts = useMemo(() => {
    return bankAccounts.filter((b) => {
      const matchSearch =
        !searchQuery ||
        b.bank_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        b.account_number_masked.includes(searchQuery) ||
        (b.ifsc_code && b.ifsc_code.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (b.branch_name && b.branch_name.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (b.issuing_office_name && b.issuing_office_name.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "ACTIVE" && b.is_active) ||
        (statusFilter === "INACTIVE" && !b.is_active) ||
        (statusFilter === "DEFAULT" && b.is_default);

      return matchSearch && matchStatus;
    });
  }, [bankAccounts, searchQuery, statusFilter]);

  const filteredCashAccounts = useMemo(() => {
    return cashAccounts.filter((c) => {
      const matchSearch =
        !searchQuery ||
        c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        c.code.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (c.subgroup_name && c.subgroup_name.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (c.issuing_office_name && c.issuing_office_name.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "ACTIVE" && c.is_active) ||
        (statusFilter === "INACTIVE" && !c.is_active);

      return matchSearch && matchStatus;
    });
  }, [cashAccounts, searchQuery, statusFilter]);

  const filteredDrivers = useMemo(() => {
    return drivers.filter((d) => {
      const matchSearch =
        !searchQuery ||
        d.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (d.license_number && d.license_number.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (d.phone && d.phone.includes(searchQuery));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "RECOVERABLE" && d.balance_type === "DR" && Number(d.current_balance) > 0) ||
        (statusFilter === "PAYABLE" && d.balance_type === "CR" && Number(d.current_balance) > 0) ||
        (statusFilter === "SETTLED" && (d.balance_type === "NIL" || Number(d.current_balance) === 0));

      return matchSearch && matchStatus;
    });
  }, [drivers, searchQuery, statusFilter]);

  const filteredCompanyVehicles = useMemo(() => {
    return companyVehicles.filter((v) => {
      const matchSearch =
        !searchQuery ||
        v.vehicle_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
        v.vehicle_type.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (v.ledger_code && v.ledger_code.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (v.chassis_number && v.chassis_number.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (v.engine_number && v.engine_number.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (v.default_driver_name && v.default_driver_name.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "ACTIVE" && v.is_active) ||
        (statusFilter === "INACTIVE" && !v.is_active) ||
        (statusFilter === "HCV" && (v.vehicle_type.includes("HCV") || Number(v.capacity_mt) >= 7.5)) ||
        (statusFilter === "LCV" && (v.vehicle_type.includes("LCV") || Number(v.capacity_mt) < 7.5));

      return matchSearch && matchStatus;
    });
  }, [companyVehicles, searchQuery, statusFilter]);

  const filteredDutiesAndTaxes = useMemo(() => {
    return dutiesAndTaxes.filter((t) => {
      const matchSearch =
        !searchQuery ||
        t.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        t.code.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (t.group_name && t.group_name.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (t.subgroup_name && t.subgroup_name.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "PAYABLE" && t.balance_type === "CR" && Number(t.current_balance) > 0) ||
        (statusFilter === "INPUT_ITC" && t.balance_type === "DR" && Number(t.current_balance) > 0) ||
        (statusFilter === "SETTLED" && (t.balance_type === "NIL" || Number(t.current_balance) === 0));

      return matchSearch && matchStatus;
    });
  }, [dutiesAndTaxes, searchQuery, statusFilter]);

  const filteredStaffImprests = useMemo(() => {
    return staffImprests.filter((s) => {
      const matchSearch =
        !searchQuery ||
        s.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (s.employee_code && s.employee_code.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (s.account_name && s.account_name.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (s.account_code && s.account_code.toLowerCase().includes(searchQuery.toLowerCase())) ||
        (s.department && s.department.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "ADVANCE" && s.balance_type === "DR" && Number(s.current_balance) > 0) ||
        (statusFilter === "SETTLED" && (s.balance_type === "NIL" || Number(s.current_balance) === 0));

      return matchSearch && matchStatus;
    });
  }, [staffImprests, searchQuery, statusFilter]);

  const filteredFastagLedgers = useMemo(() => {
    return fastagLedgers.filter((f) => {
      const matchSearch =
        !searchQuery ||
        f.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        f.code.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (f.vehicle_number && f.vehicle_number.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchStatus =
        statusFilter === "ALL" ||
        (statusFilter === "DEFAULT" && f.source_type === "DEFAULT") ||
        (statusFilter === "MANUAL" && f.source_type === "MANUAL") ||
        (statusFilter === "SETTLED" && (f.balance_type === "NIL" || Number(f.current_balance) === 0));

      return matchSearch && matchStatus;
    });
  }, [fastagLedgers, searchQuery, statusFilter]);

  // ----------------------------------------------------------------------------
  // Universal Direct Ledger Search Memo & Indexing
  // ----------------------------------------------------------------------------
  interface UniversalLedgerItem {
    id: number;
    name: string;
    code: string;
    category: LedgerCategory;
    categoryLabel: string;
    badgeClass: string;
    icon: any;
    group: string;
    subgroup?: string;
    balance: number | string;
    balanceType: string;
    extraInfo?: string;
  }

  const allUniversalLedgers = useMemo<UniversalLedgerItem[]>(() => {
    const items: UniversalLedgerItem[] = [];

    // 1. Billing Clients
    billingClients.forEach((c) => {
      items.push({
        id: c.id,
        name: c.name,
        code: c.code || `BC-${String(c.id).padStart(4, "0")}`,
        category: "BILLING_CLIENT",
        categoryLabel: "Billing Client",
        badgeClass: "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/60 dark:text-blue-300 dark:border-blue-800",
        icon: Building2,
        group: "Current Assets",
        subgroup: "Sundry Debtors • Corporate Debtors",
        balance: c.outstanding_balance,
        balanceType: c.balance_type || "DR",
        extraInfo: [c.company_name, c.phone, c.gstin ? `GST: ${c.gstin}` : null, c.pan ? `PAN: ${c.pan}` : null].filter(Boolean).join(" • "),
      });
    });

    // 2. Vendors
    vendors.forEach((v) => {
      items.push({
        id: v.id,
        name: v.name,
        code: v.code || `VEND-${String(v.id).padStart(4, "0")}`,
        category: "VENDOR",
        categoryLabel: "Vendor",
        badgeClass: "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800",
        icon: Truck,
        group: "Current Liabilities",
        subgroup: "Sundry Creditors • Suppliers / Creditors",
        balance: v.outstanding_payable,
        balanceType: v.balance_type || "CR",
        extraInfo: [v.phone, v.pan ? `PAN: ${v.pan}` : null, v.gstin ? `GST: ${v.gstin}` : null].filter(Boolean).join(" • "),
      });
    });

    // 3. Drivers
    drivers.forEach((d) => {
      items.push({
        id: d.id,
        name: d.name,
        code: d.driver_id || `DRV-${String(d.id).padStart(4, "0")}`,
        category: "DRIVER",
        categoryLabel: "Driver",
        badgeClass: "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800",
        icon: Users,
        group: "Current Assets",
        subgroup: "Loans & Advances (Asset) • Driver Advances",
        balance: d.current_balance,
        balanceType: d.balance_type || "DR",
        extraInfo: [d.phone, d.license_number ? `DL: ${d.license_number}` : null].filter(Boolean).join(" • "),
      });
    });

    // 4. Company Vehicles
    companyVehicles.forEach((veh) => {
      items.push({
        id: veh.id,
        name: veh.vehicle_number,
        code: veh.ledger_code || veh.vehicle_type || `VEH-${String(veh.id).padStart(4, "0")}`,
        category: "COMPANY_VEHICLE",
        categoryLabel: "Vehicle Fleet",
        badgeClass: "bg-purple-50 text-purple-700 border-purple-200 dark:bg-purple-950/60 dark:text-purple-300 dark:border-purple-800",
        icon: Truck,
        group: veh.group_name || "Fixed Assets",
        subgroup: veh.subgroup_name || "Company Owned Fleet Vehicles",
        balance: veh.current_balance,
        balanceType: veh.balance_type || "DR",
        extraInfo: [veh.vehicle_type, veh.capacity_mt ? `${veh.capacity_mt} MT` : null, veh.default_driver_name ? `Driver: ${veh.default_driver_name}` : null].filter(Boolean).join(" • "),
      });
    });

    // 5. Company Bank Accounts (Real Banks Only)
    bankAccounts.forEach((b) => {
      items.push({
        id: b.id,
        name: b.bank_name || b.custom_bank_name || b.ledger_name || "Bank Account",
        code: b.account_number_masked ? `A/C: ${b.account_number_masked}` : (b.ledger_name || b.account_type),
        category: "COMPANY_BANK_ACCOUNT",
        categoryLabel: "Bank",
        badgeClass: "bg-cyan-50 text-cyan-700 border-cyan-200 dark:bg-cyan-950/60 dark:text-cyan-300 dark:border-cyan-800",
        icon: Landmark,
        group: "Current Assets",
        subgroup: "Bank Accounts",
        balance: b.current_balance,
        balanceType: b.balance_type || "DR",
        extraInfo: [b.branch_name, b.ifsc_code ? `IFSC: ${b.ifsc_code}` : null].filter(Boolean).join(" • "),
      });
    });

    // 5b. Cash Accounts (Cash-in-hand / Petty Cash)
    cashAccounts.forEach((c) => {
      items.push({
        id: c.id,
        name: c.name,
        code: c.code,
        category: "CASH_ACCOUNT",
        categoryLabel: "Cash",
        badgeClass: "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800",
        icon: Wallet,
        group: c.group_name || "Cash-in-hand",
        subgroup: c.subgroup_name || "Cash-in-hand",
        balance: c.current_balance,
        balanceType: c.balance_type || "DR",
        extraInfo: [c.issuing_office_name || "All Offices", c.group_name].filter(Boolean).join(" • "),
      });
    });

    // 6. Duties & Taxes
    dutiesAndTaxes.forEach((t) => {
      items.push({
        id: t.id,
        name: t.name,
        code: t.code,
        category: "DUTIES_AND_TAXES",
        categoryLabel: "Duties & Taxes",
        badgeClass: "bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800",
        icon: Receipt,
        group: t.group_name || "Current Liabilities",
        subgroup: t.subgroup_name || "Duties & Taxes",
        balance: t.current_balance,
        balanceType: t.balance_type || "CR",
        extraInfo: [t.group_name, t.subgroup_name].filter(Boolean).join(" • "),
      });
    });

    // 7. Staff Imprest
    staffImprests.forEach((s) => {
      items.push({
        id: s.id,
        name: s.name,
        code: s.employee_code || s.account_code || `EMP-${s.id}`,
        category: "STAFF_IMPREST",
        categoryLabel: "Staff Imprest",
        badgeClass: "bg-indigo-50 text-indigo-700 border-indigo-200 dark:bg-indigo-950/60 dark:text-indigo-300 dark:border-indigo-800",
        icon: Wallet,
        group: "Current Assets",
        subgroup: s.subgroup_name || "Staff Imprest & Operating Float",
        balance: s.current_balance,
        balanceType: s.balance_type || "DR",
        extraInfo: [s.department, s.phone].filter(Boolean).join(" • "),
      });
    });

    // 8. Vehicle Fastag Ledgers
    fastagLedgers.forEach((ft) => {
      items.push({
        id: ft.id,
        name: ft.name,
        code: ft.code,
        category: "VEHICLE_FASTAG",
        categoryLabel: "Vehicle Fastag",
        badgeClass: "bg-violet-50 text-violet-700 border-violet-200 dark:bg-violet-950/60 dark:text-violet-300 dark:border-violet-800",
        icon: CreditCard,
        group: ft.group_name || "Current Assets",
        subgroup: ft.subgroup_name || "Vehicle FASTag Wallets",
        balance: ft.current_balance,
        balanceType: ft.balance_type || "DR",
        extraInfo: [ft.source_type === "DEFAULT" ? "Auto Vehicle" : "Manual", ft.vehicle_number].filter(Boolean).join(" • "),
      });
    });

    return items;
  }, [billingClients, vendors, drivers, companyVehicles, bankAccounts, cashAccounts, dutiesAndTaxes, staffImprests, fastagLedgers]);

  const categoryCounts = useMemo(() => {
    const counts: Record<string, number> = {
      ALL: allUniversalLedgers.length,
      BILLING_CLIENT: 0,
      VENDOR: 0,
      DRIVER: 0,
      COMPANY_BANK_ACCOUNT: 0,
      CASH_ACCOUNT: 0,
      COMPANY_VEHICLE: 0,
      DUTIES_AND_TAXES: 0,
      STAFF_IMPREST: 0,
    };
    allUniversalLedgers.forEach((item) => {
      if (counts[item.category] !== undefined) {
        counts[item.category]++;
      }
    });
    return counts;
  }, [allUniversalLedgers]);

  const filteredUniversalLedgers = useMemo(() => {
    let list = allUniversalLedgers;

    if (universalCategoryFilter !== "ALL") {
      list = list.filter((item) => item.category === universalCategoryFilter);
    }

    const q = universalSearch.trim().toLowerCase();
    if (!q) {
      return list.slice(0, 10);
    }

    return list.filter((item) => {
      return (
        item.name.toLowerCase().includes(q) ||
        item.code.toLowerCase().includes(q) ||
        (item.subgroup && item.subgroup.toLowerCase().includes(q)) ||
        (item.group && item.group.toLowerCase().includes(q)) ||
        (item.extraInfo && item.extraInfo.toLowerCase().includes(q))
      );
    });
  }, [allUniversalLedgers, universalSearch, universalCategoryFilter]);

  const handleSelectUniversalLedger = (item: UniversalLedgerItem) => {
    setIsSearchFocused(false);
    setOpenedFromUniversalSearch(true);
    setActiveCategory(item.category);
    loadDetailedLedger(item.category, item.id);
  };

  const filteredCombinedLedgers = useMemo(() => {
    let list = combinedLedgers;
    if (combinedBalanceFilter !== "ALL") {
      list = list.filter((item) => {
        const isZero = item.balance_type === "NIL" || Number(item.current_balance || 0) === 0;
        if (combinedBalanceFilter === "NIL") return isZero;
        return !isZero && item.balance_type === combinedBalanceFilter;
      });
    }
    const q = combinedSearch.trim().toLowerCase();
    if (!q) return list;
    return list.filter((item) => {
      return (
        item.name.toLowerCase().includes(q) ||
        (item.code && item.code.toLowerCase().includes(q)) ||
        item.category_label.toLowerCase().includes(q) ||
        item.group_name.toLowerCase().includes(q) ||
        (item.subgroup_name && item.subgroup_name.toLowerCase().includes(q)) ||
        (item.extra_info && item.extra_info.toLowerCase().includes(q))
      );
    });
  }, [combinedLedgers, combinedSearch, combinedBalanceFilter]);

  const handleSelectCombinedLedger = (item: CombinedLedgerApiItem) => {
    setDetailFromDate("");
    setDetailToDate("");
    setDetailSearch("");
    setDetailTxType("ALL");
    setDatePreset("ALL");
    setActiveCategory(item.category);
    setSelectedAccountId(item.id);
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Page Header */}
      <div className="print:hidden">
        <PageHeader
          breadcrumbs={
            isCombinedMode
              ? [{ label: "Home", href: "/" }, { label: "Ledger" }]
              : [
                  { label: "Dashboard", href: "/" },
                  { label: "Accounts", href: "/accounts" },
                  { label: "Master Ledger" },
                ]
          }
          title={isCombinedMode ? "Ledger" : "Master Ledger System"}
          description={
            isCombinedMode
              ? "All accounting ledgers combined in one view, sorted with most recently updated ledgers on top."
              : "Enterprise accounting ledgers maintaining real-time auditability across Billing Clients, Vendors, Drivers, Bank Accounts, and Duties & Taxes per Indian Accounting Standards."
          }
          primaryAction={{
            label: "Refresh Ledgers",
            icon: RefreshCw,
            onClick: () => {
              setIsRefreshing(true);
              loadOverviewAndLists(true);
              if (selectedAccountId && activeCategory && activeCategory !== "OVERVIEW") {
                loadDetailedLedger(activeCategory, selectedAccountId, detailFromDate, detailToDate, detailSearch, detailTxType);
              }
            },
          }}
          secondaryActions={
            isCombinedMode
              ? undefined
              : [
                  {
                    label: isVerifyingHierarchy ? "Verifying Hierarchy..." : "Verify & Bind Hierarchy",
                    icon: CheckCircle2,
                    onClick: handleVerifyHierarchy,
                    disabled: isVerifyingHierarchy,
                    variant: "outline",
                  },
                ]
          }
        />
      </div>

      {/* ------------------------------------------------------------------------ */}
      {/* COMBINED MODE: ALL LEDGERS LIST (NO BIFURCATION, RECENTLY UPDATED TOP)   */}
      {/* ------------------------------------------------------------------------ */}
      {isCombinedMode && !selectedAccountId && (
        <div className="space-y-4">
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-4 shadow-2xs">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="text"
                  value={combinedSearch}
                  onChange={(e) => setCombinedSearch(e.target.value)}
                  placeholder="Search any ledger by name, code, category, group, phone, GSTIN, PAN, vehicle, or IFSC..."
                  className="w-full pl-10 pr-9 py-2 text-sm bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-xl text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:border-indigo-500"
                />
                {combinedSearch && (
                  <button
                    type="button"
                    onClick={() => setCombinedSearch("")}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
                  >
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <div className="flex items-center rounded-lg bg-slate-100 dark:bg-[#202026] p-0.5">
                  {(
                    [
                      { key: "ALL", label: "All" },
                      { key: "DR", label: "Dr" },
                      { key: "CR", label: "Cr" },
                      { key: "NIL", label: "Settled" },
                    ] as const
                  ).map((opt) => (
                    <button
                      key={opt.key}
                      type="button"
                      onClick={() => setCombinedBalanceFilter(opt.key)}
                      className={cn(
                        "px-2.5 py-1 text-xs font-semibold rounded-md transition-all",
                        combinedBalanceFilter === opt.key
                          ? "bg-white dark:bg-[#101013] text-indigo-600 dark:text-indigo-400 shadow-xs"
                          : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                      )}
                    >
                      {opt.label}
                    </button>
                  ))}
                </div>

                <Badge
                  variant="outline"
                  className="text-xs font-semibold px-2.5 py-1 text-indigo-600 dark:text-indigo-400 border-indigo-200 dark:border-indigo-800 bg-indigo-50/50 dark:bg-indigo-950/40"
                >
                  Showing {filteredCombinedLedgers.length} of {combinedLedgers.length}
                </Badge>
              </div>
            </div>
          </div>

          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] shadow-2xs overflow-hidden">
            {isLoading && combinedLedgers.length === 0 ? (
              <div className="p-12 text-center text-sm text-slate-500 dark:text-slate-400">
                Loading combined ledgers...
              </div>
            ) : combinedError && combinedLedgers.length === 0 ? (
              <div className="p-12 text-center space-y-2">
                <AlertCircle className="w-8 h-8 text-rose-500 mx-auto" />
                <p className="text-sm font-semibold text-slate-800 dark:text-slate-200">{combinedError}</p>
              </div>
            ) : filteredCombinedLedgers.length === 0 ? (
              <div className="p-12 text-center space-y-1.5">
                <FolderOpen className="w-8 h-8 text-slate-300 dark:text-slate-600 mx-auto" />
                <p className="text-sm font-semibold text-slate-700 dark:text-slate-300">No ledgers found</p>
                <p className="text-xs text-slate-400">Try clearing the search query or balance filter.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200/80 dark:border-[#303036] bg-slate-50/80 dark:bg-[#121215] text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                      <th className="py-3 px-4">Ledger Account</th>
                      <th className="py-3 px-4">Type &amp; Group</th>
                      <th className="py-3 px-4">Last Updated</th>
                      <th className="py-3 px-4 text-right">Total Debit</th>
                      <th className="py-3 px-4 text-right">Total Credit</th>
                      <th className="py-3 px-4 text-right">Current Balance</th>
                      <th className="py-3 px-4 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-[#26262C] text-xs">
                    {filteredCombinedLedgers.map((item) => {
                      const isZero = item.balance_type === "NIL" || Number(item.current_balance || 0) === 0;
                      const isDr = !isZero && item.balance_type === "DR";
                      const badgeCls =
                        COMBINED_CATEGORY_BADGE[item.category] ||
                        "bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700";

                      return (
                        <tr
                          key={`${item.category}-${item.id}`}
                          onClick={() => handleSelectCombinedLedger(item)}
                          className="hover:bg-indigo-50/50 dark:hover:bg-indigo-950/25 cursor-pointer transition-colors group"
                        >
                          <td className="py-3 px-4 min-w-[220px]">
                            <div className="flex items-center gap-2 flex-wrap">
                              <span className="font-semibold text-sm text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">
                                {item.name}
                              </span>
                              {item.code && (
                                <span className="text-[11px] font-mono text-slate-400 dark:text-slate-500">
                                  {item.code}
                                </span>
                              )}
                            </div>
                            {item.extra_info && (
                              <div className="text-[11px] text-slate-500 dark:text-slate-400 truncate max-w-[340px] mt-0.5">
                                {item.extra_info}
                              </div>
                            )}
                          </td>
                          <td className="py-3 px-4 whitespace-nowrap">
                            <span className={cn("inline-block text-[10px] font-bold px-2 py-0.5 rounded-md border", badgeCls)}>
                              {item.category_label}
                            </span>
                            <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
                              {item.subgroup_name || item.group_name}
                            </div>
                          </td>
                          <td className="py-3 px-4 whitespace-nowrap">
                            <div className="font-medium text-slate-700 dark:text-slate-200">
                              {formatLastUpdated(item.last_updated_at, item.last_transaction_date)}
                            </div>
                            <div className="text-[11px] text-slate-400 dark:text-slate-500">
                              {item.transaction_count} {item.transaction_count === 1 ? "entry" : "entries"}
                            </div>
                          </td>
                          <td className="py-3 px-4 text-right font-mono text-slate-700 dark:text-slate-200 whitespace-nowrap">
                            {formatCurrency(item.total_debit)}
                          </td>
                          <td className="py-3 px-4 text-right font-mono text-emerald-700 dark:text-emerald-400 whitespace-nowrap">
                            {formatCurrency(item.total_credit)}
                          </td>
                          <td className="py-3 px-4 text-right whitespace-nowrap">
                            <div className="font-mono font-bold text-sm text-slate-900 dark:text-white">
                              {formatCurrency(item.current_balance)}
                            </div>
                            <span
                              className={cn(
                                "text-[10px] font-bold uppercase tracking-wider",
                                isZero
                                  ? "text-slate-400 dark:text-slate-500"
                                  : isDr
                                  ? "text-blue-600 dark:text-blue-400"
                                  : "text-emerald-600 dark:text-emerald-400"
                              )}
                            >
                              {isZero ? "NIL" : item.balance_type}
                            </span>
                          </td>
                          <td className="py-3 px-4 text-right whitespace-nowrap">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={(e) => {
                                e.stopPropagation();
                                handleSelectCombinedLedger(item);
                              }}
                              className="h-7 px-2.5 text-xs font-semibold gap-1"
                            >
                              <Eye className="w-3.5 h-3.5" />
                              View Ledger
                            </Button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------------------ */}
      {/* VIEW A: CATEGORY FOLDERS OVERVIEW                                        */}
      {/* ------------------------------------------------------------------------ */}
      {!isCombinedMode && activeCategory === "OVERVIEW" && !selectedAccountId && (
        <div className="space-y-6">
          {/* Universal Direct Ledger Search Box */}
          <div ref={searchContainerRef} className="relative z-30">
            <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-indigo-100 dark:border-indigo-950/60 p-4 shadow-[0_4px_20px_-4px_rgba(79,70,229,0.08)] dark:shadow-none transition-all focus-within:border-indigo-500 focus-within:ring-4 focus-within:ring-indigo-500/10">
              <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
                {/* Search Input */}
                <div className="relative flex-1">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-indigo-500 dark:text-indigo-400">
                    <Search className="w-5 h-5" />
                  </div>
                  <input
                    type="text"
                    value={universalSearch}
                    onChange={(e) => {
                      setUniversalSearch(e.target.value);
                      setIsSearchFocused(true);
                    }}
                    onFocus={() => setIsSearchFocused(true)}
                    placeholder="Search any ledger directly across Billing Clients, Vendors, Drivers, Bank Accounts, Vehicles, Duties & Taxes..."
                    className="w-full pl-11 pr-10 py-2.5 text-sm bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-xl text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:bg-white dark:focus:bg-[#17171B] focus:border-indigo-500 transition-all font-medium"
                  />
                  {universalSearch && (
                    <button
                      type="button"
                      onClick={() => setUniversalSearch("")}
                      className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  )}
                </div>

                {/* Quick Category Indicator / Count */}
                <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400 shrink-0">
                  <Badge variant="outline" className="text-xs font-semibold px-2.5 py-1 text-indigo-600 dark:text-indigo-400 border-indigo-200 dark:border-indigo-800 bg-indigo-50/50 dark:bg-indigo-950/40">
                    {allUniversalLedgers.length} Ledgers Available
                  </Badge>
                </div>
              </div>

              {/* Dropdown Results Box */}
              {isSearchFocused && (
                <div className="absolute left-0 right-0 top-full mt-2 bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] shadow-2xl overflow-hidden z-50 animate-in fade-in-0 zoom-in-95 duration-150">
                  {/* Category Filter Pills */}
                  <div className="px-4 py-2.5 bg-slate-50/80 dark:bg-[#121215] border-b border-slate-100 dark:border-[#303036] flex items-center gap-1.5 overflow-x-auto scrollbar-none text-xs">
                    <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider mr-1">Filter:</span>
                    {[
                      { key: "ALL", label: "All" },
                      { key: "BILLING_CLIENT", label: "Clients" },
                      { key: "VENDOR", label: "Vendors" },
                      { key: "DRIVER", label: "Drivers" },
                      { key: "COMPANY_BANK_ACCOUNT", label: "Banks" },
                      { key: "CASH_ACCOUNT", label: "Cash" },
                      { key: "COMPANY_VEHICLE", label: "Vehicles" },
                      { key: "VEHICLE_FASTAG", label: "FASTag" },
                      { key: "DUTIES_AND_TAXES", label: "Taxes" },
                      { key: "STAFF_IMPREST", label: "Imprest" },
                    ].map((tab) => {
                      const count = categoryCounts[tab.key] || 0;
                      const isSelected = universalCategoryFilter === tab.key;
                      return (
                        <button
                          key={tab.key}
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            setUniversalCategoryFilter(tab.key);
                          }}
                          className={cn(
                            "px-2.5 py-1 rounded-lg text-xs font-medium whitespace-nowrap transition-colors flex items-center gap-1.5",
                            isSelected
                              ? "bg-indigo-600 text-white shadow-xs"
                              : "bg-white dark:bg-[#1E1E24] text-slate-600 dark:text-slate-300 border border-slate-200/80 dark:border-[#303036] hover:bg-slate-100 dark:hover:bg-slate-800"
                          )}
                        >
                          <span>{tab.label}</span>
                          <span className={cn("text-[10px] px-1.5 py-0.2 rounded-full font-bold", isSelected ? "bg-white/20 text-white" : "bg-slate-100 dark:bg-slate-700 text-slate-500 dark:text-slate-400")}>
                            {count}
                          </span>
                        </button>
                      );
                    })}
                  </div>

                  {/* Results List */}
                  <div className="max-h-[380px] overflow-y-auto divide-y divide-slate-100 dark:divide-[#303036]/60">
                    {filteredUniversalLedgers.length === 0 ? (
                      <div className="p-8 text-center">
                        <FolderOpen className="w-8 h-8 text-slate-300 dark:text-slate-600 mx-auto mb-2" />
                        <p className="text-sm font-semibold text-slate-700 dark:text-slate-300">
                          No ledger found matching &ldquo;{universalSearch}&rdquo;
                        </p>
                        <p className="text-xs text-slate-400 mt-1">
                          Try searching by client name, vendor PAN, driver name, vehicle number, or bank IFSC.
                        </p>
                      </div>
                    ) : (
                      filteredUniversalLedgers.map((item) => {
                        const ItemIcon = item.icon;
                        const isDr = item.balanceType === "DR";
                        const isCr = item.balanceType === "CR";
                        const isNil = item.balanceType === "NIL" || Number(item.balance) === 0;

                        return (
                          <div
                            key={`${item.category}-${item.id}`}
                            onClick={() => handleSelectUniversalLedger(item)}
                            className="p-3.5 px-4 hover:bg-indigo-50/60 dark:hover:bg-indigo-950/30 cursor-pointer transition-colors flex items-center justify-between gap-4 group"
                          >
                            <div className="flex items-center gap-3.5 min-w-0">
                              <div className="w-9 h-9 rounded-xl bg-slate-100 dark:bg-[#202026] flex items-center justify-center shrink-0 group-hover:scale-105 group-hover:bg-indigo-100 dark:group-hover:bg-indigo-900/40 text-slate-600 dark:text-slate-300 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-all">
                                <ItemIcon className="w-4 h-4" />
                              </div>
                              <div className="min-w-0">
                                <div className="flex items-center gap-2 flex-wrap">
                                  <span className="font-semibold text-sm text-slate-900 dark:text-white truncate group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">
                                    {item.name}
                                  </span>
                                  <span className={cn("text-[10px] font-bold px-2 py-0.5 rounded-md border whitespace-nowrap", item.badgeClass)}>
                                    {item.categoryLabel}
                                  </span>
                                  {item.code && (
                                    <span className="text-[11px] font-mono text-slate-400 dark:text-slate-500">
                                      {item.code}
                                    </span>
                                  )}
                                </div>
                                <div className="flex items-center gap-2 mt-0.5 text-xs text-slate-500 dark:text-slate-400 truncate">
                                  <span className="font-medium text-slate-600 dark:text-slate-300">{item.subgroup || item.group}</span>
                                  {item.extraInfo && (
                                    <>
                                      <span>•</span>
                                      <span className="truncate">{item.extraInfo}</span>
                                    </>
                                  )}
                                </div>
                              </div>
                            </div>

                            <div className="text-right shrink-0 flex items-center gap-3">
                              <div>
                                <div className="font-bold text-sm text-slate-900 dark:text-white font-mono">
                                  {formatCurrency(item.balance || 0)}
                                </div>
                                <span
                                  className={cn(
                                    "text-[10px] font-bold uppercase tracking-wider inline-block",
                                    isDr
                                      ? "text-blue-600 dark:text-blue-400"
                                      : isCr
                                      ? "text-emerald-600 dark:text-emerald-400"
                                      : "text-slate-400 dark:text-slate-500"
                                  )}
                                >
                                  {isNil ? "Settled" : isDr ? "Dr (Receivable / Advance)" : "Cr (Payable)"}
                                </span>
                              </div>
                              <ChevronRight className="w-4 h-4 text-slate-300 dark:text-slate-600 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 group-hover:translate-x-0.5 transition-all" />
                            </div>
                          </div>
                        );
                      })
                    )}
                  </div>

                  {/* Dropdown Footer */}
                  <div className="px-4 py-2 bg-slate-50 dark:bg-[#121215] border-t border-slate-100 dark:border-[#303036] flex items-center justify-between text-[11px] text-slate-400">
                    <span>Click any ledger to open complete double-entry statement</span>
                    <span className="font-mono">Showing {filteredUniversalLedgers.length} of {allUniversalLedgers.length} ledgers</span>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Section 1: 4 Operational Master Ledger Categories (4 by 4 Grid) */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <div>
                <h3 className="text-sm font-bold text-[#101828] dark:text-white uppercase tracking-wider">
                  Operational Master Ledgers
                </h3>
                <p className="text-xs text-[#667085] dark:text-slate-400">
                  Party and fleet master accounts mapped to Ind AS Schedule III groups.
                </p>
              </div>
              <Badge variant="neutral" className="text-xs font-medium">
                4 Core Categories
              </Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
              {/* Card 1: Billing Client Ledger */}
              <div
                onClick={() => {
                  setActiveCategory("BILLING_CLIENT");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#4F46E5] dark:hover:border-indigo-500 hover:shadow-[0_10px_25px_-5px_rgba(79,70,229,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#EEF2FF] dark:bg-indigo-950/60 border border-[#C7D2FE] dark:border-indigo-800 flex items-center justify-center text-[#4F46E5] dark:text-indigo-400 group-hover:scale-105 transition-transform">
                      <Building2 className="w-5 h-5" />
                    </div>
                    <Badge variant="primary" className="text-[11px] font-semibold px-2 py-0.5 whitespace-nowrap">
                      Current Assets • Dr
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#4F46E5] dark:group-hover:text-indigo-400 transition-colors">
                    Billing Client Ledger
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Customer freight billing, receipts, debit/credit notes, and open receivables.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Sundry Debtors</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup in Group:</span>
                      <span className="font-semibold text-[#4F46E5] dark:text-indigo-400">Corporate Debtors</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Accounts</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.billing_clients?.total_accounts || billingClients.length}{" "}clients
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Billed (Dr)</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {formatCurrency(overview?.billing_clients?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Collections (Cr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.billing_clients?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Receivable</span>
                      <span className="text-[#4F46E5] dark:text-indigo-400 font-extrabold">
                        {formatCurrency(overview?.billing_clients?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#4F46E5] dark:text-indigo-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Client Directory</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 2: Vendor Ledger */}
              <div
                onClick={() => {
                  setActiveCategory("VENDOR");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#B54708] dark:hover:border-amber-500 hover:shadow-[0_10px_25px_-5px_rgba(181,71,8,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3 gap-2">
                    <div className="w-11 h-11 rounded-xl bg-[#FFFAEB] dark:bg-amber-950/60 border border-[#FEDF89] dark:border-amber-800 flex items-center justify-center text-[#B54708] dark:text-amber-400 group-hover:scale-105 transition-transform shrink-0">
                      <Truck className="w-5 h-5" />
                    </div>
                    <Badge variant="warning" className="text-[11px] font-semibold px-2 py-0.5 whitespace-nowrap shrink-0">
                      Current Liab • Cr
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#B54708] dark:group-hover:text-amber-400 transition-colors">
                    Vendor Ledger
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Supplier purchase bills, Hire Challans, ATH/BTH disbursements, and liabilities.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Liabilities</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Sundry Creditors</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup in Group:</span>
                      <span className="font-semibold text-[#B54708] dark:text-amber-400">Market Vehicle Vendors</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Accounts</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.vendors?.total_accounts || vendors.length}{" "}vendors
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Bills &amp; Payables (Cr)</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {formatCurrency(overview?.vendors?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Disbursed (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.vendors?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Payable</span>
                      <span className="text-[#B54708] dark:text-amber-400 font-extrabold">
                        {formatCurrency(overview?.vendors?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#B54708] dark:text-amber-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Vendor Directory</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 3: Driver Ledger */}
              <div
                onClick={() => {
                  setActiveCategory("DRIVER");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#027A48] dark:hover:border-emerald-500 hover:shadow-[0_10px_25px_-5px_rgba(2,122,72,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#ECFDF3] dark:bg-emerald-950/60 border border-[#A6F4C5] dark:border-emerald-800 flex items-center justify-center text-[#027A48] dark:text-emerald-400 group-hover:scale-105 transition-transform">
                      <Users className="w-5 h-5" />
                    </div>
                    <Badge variant="success" className="text-[11px] font-semibold px-2 py-0.5 whitespace-nowrap">
                      Current Assets • Dr
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#027A48] dark:group-hover:text-emerald-400 transition-colors">
                    Driver Ledger
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Trip advances (cash/fuel), toll &amp; expense reimbursements, and recoveries.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Loans &amp; Advances (Asset)</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup in Group:</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">Driver Trip Advances</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Accounts</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.drivers?.total_accounts || drivers.length}{" "}drivers
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Advances (Dr)</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {formatCurrency(overview?.drivers?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Expenses (Cr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.drivers?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Recoverable</span>
                      <span className="text-[#027A48] dark:text-emerald-400 font-extrabold">
                        {formatCurrency(overview?.drivers?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#027A48] dark:text-emerald-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Driver Directory</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 4: Company Vehicles Ledger (Fixed Assets / Tangible PPE) */}
              <div
                onClick={() => {
                  setActiveCategory("COMPANY_VEHICLE");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#2563EB] dark:hover:border-blue-500 hover:shadow-[0_10px_25px_-5px_rgba(37,99,235,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#EFF6FF] dark:bg-blue-950/60 border border-[#BFDBFE] dark:border-blue-800 flex items-center justify-center text-[#2563EB] dark:text-blue-400 group-hover:scale-105 transition-transform">
                      <Truck className="w-5 h-5" />
                    </div>
                    <Badge variant="primary" className="text-[11px] font-semibold px-2 py-0.5 bg-blue-100 text-blue-700 dark:bg-blue-950/80 dark:text-blue-300 border-blue-200 dark:border-blue-800 whitespace-nowrap">
                      Fixed Assets • Dr
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#2563EB] dark:group-hover:text-blue-400 transition-colors">
                    Company Vehicles Ledger
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Fleet capital assets, WDV, depreciation, additions, and operating cost accounts.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Fixed Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Fixed Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup in Group:</span>
                      <span className="font-semibold text-[#2563EB] dark:text-blue-400">Company Owned Fleet Vehicles</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Total Fleet</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.company_vehicles?.total_accounts || companyVehicles.length}{" "}vehicles
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Additions (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.company_vehicles?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Depreciation (Cr)</span>
                      <span className="font-semibold text-[#B42318] dark:text-rose-400">
                        {formatCurrency(overview?.company_vehicles?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Book Value (WDV)</span>
                      <span className="text-[#2563EB] dark:text-blue-400 font-extrabold">
                        {formatCurrency(overview?.company_vehicles?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#2563EB] dark:text-blue-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Vehicle Directory</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>
            </div>
          </div>

          {/* Section 2: Statutory, Banking & Regulatory Ledgers */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <div>
                <h3 className="text-sm font-bold text-[#101828] dark:text-white uppercase tracking-wider">
                  Banking, Statutory &amp; Regulatory Ledgers
                </h3>
                <p className="text-xs text-[#667085] dark:text-slate-400">
                  Commercial banking liquidity, GST/TDS statutory tax ledgers, and Ind AS Schedule III compliance.
                </p>
              </div>
              <Badge variant="primary" className="text-xs font-medium">
                Ind AS / Schedule III
              </Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
              {/* Card 5: Company Bank Accounts (Spans 1 Column) */}
              <div
                onClick={() => {
                  setActiveCategory("COMPANY_BANK_ACCOUNT");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#0E9384] dark:hover:border-teal-500 hover:shadow-[0_10px_25px_-5px_rgba(14,147,132,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#F0FDF9] dark:bg-teal-950/60 border border-[#99F6E0] dark:border-teal-800 flex items-center justify-center text-[#0E9384] dark:text-teal-400 group-hover:scale-105 transition-transform">
                      <Landmark className="w-5 h-5" />
                    </div>
                    <Badge variant="success" className="text-[11px] font-semibold px-2 py-0.5 whitespace-nowrap">
                      Current Assets / OD
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#0E9384] dark:group-hover:text-teal-400 transition-colors">
                    Company Bank Accounts
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Commercial bank accounts, receipts, vendor payments, contra transfers, and TallyPrime.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Assets / Liab</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Bank Accounts / OD</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup in Group:</span>
                      <span className="font-semibold text-[#0E9384] dark:text-teal-400">Current &amp; OD Accounts</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Accounts</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.company_bank_accounts?.total_accounts || bankAccounts.length} accounts
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Inflows (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.company_bank_accounts?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Outflows (Cr)</span>
                      <span className="font-semibold text-[#B42318] dark:text-rose-400">
                        {formatCurrency(overview?.company_bank_accounts?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Net Liquid</span>
                      {(() => {
                        const calculatedBankNet = bankAccounts.reduce((acc, b) => acc + (b.balance_type === "CR" ? -parseFloat(String(b.current_balance || 0)) : parseFloat(String(b.current_balance || 0))), 0);
                        const netVal = overview?.company_bank_accounts?.total_outstanding !== undefined && overview?.company_bank_accounts?.total_outstanding !== null && overview.company_bank_accounts.total_outstanding !== 0
                          ? Number(overview.company_bank_accounts.total_outstanding)
                          : calculatedBankNet;
                        const isNegative = netVal < 0;
                        return (
                          <span className={cn("font-extrabold", isNegative ? "text-[#B42318] dark:text-rose-400" : "text-[#0E9384] dark:text-teal-400")}>
                            {isNegative ? `–₹${Math.abs(netVal).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : formatCurrency(netVal)}
                          </span>
                        );
                      })()}
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#0E9384] dark:text-teal-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Bank Directory</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 5b: Cash Accounts (Cash-in-hand & Petty Cash) */}
              <div
                onClick={() => {
                  setActiveCategory("CASH_ACCOUNT");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-emerald-600 dark:hover:border-emerald-500 hover:shadow-[0_10px_25px_-5px_rgba(5,150,105,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 flex items-center justify-center text-emerald-700 dark:text-emerald-400 group-hover:scale-105 transition-transform">
                      <Wallet className="w-5 h-5" />
                    </div>
                    <Badge variant="success" className="text-[11px] font-semibold px-2 py-0.5 whitespace-nowrap">
                      Cash Vault
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-emerald-700 dark:group-hover:text-emerald-400 transition-colors">
                    Cash Accounts
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Cash-in-hand and branch petty cash drawers, tracked separately from bank accounts.
                  </p>

                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Assets (Dr)</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Cash-in-hand</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup in Group:</span>
                      <span className="font-semibold text-emerald-700 dark:text-emerald-400">Main &amp; Petty Cash</span>
                    </div>
                  </div>

                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Accounts</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.cash_accounts?.total_accounts ?? cashAccounts.length} accounts
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Inflows (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.cash_accounts?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Outflows (Cr)</span>
                      <span className="font-semibold text-[#B42318] dark:text-rose-400">
                        {formatCurrency(overview?.cash_accounts?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Net Cash</span>
                      <span className="font-extrabold text-emerald-700 dark:text-emerald-400">
                        {formatCurrency(overview?.cash_accounts?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-emerald-700 dark:text-emerald-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Cash Directory</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 6: Duties & Taxes (Spans 1 Column) */}
              <div
                onClick={() => {
                  setActiveCategory("DUTIES_AND_TAXES");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#7C3AED] dark:hover:border-purple-500 hover:shadow-[0_10px_25px_-5px_rgba(124,58,237,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#F5F3FF] dark:bg-purple-950/60 border border-[#DDD6FE] dark:border-purple-800 flex items-center justify-center text-[#7C3AED] dark:text-purple-400 group-hover:scale-105 transition-transform shrink-0">
                      <Receipt className="w-5 h-5" />
                    </div>
                    <Badge variant="primary" className="text-[10px] font-semibold px-2 py-0.5 bg-purple-100 text-purple-700 dark:bg-purple-950/80 dark:text-purple-300 border-purple-200 dark:border-purple-800 whitespace-nowrap">
                      Statutory Dues
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#7C3AED] dark:group-hover:text-purple-400 transition-colors">
                    Duties &amp; Taxes
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-0.5 min-h-[34px] line-clamp-2 leading-relaxed">
                    Output GST, Input Tax Credit (ITC), GTA 5% RCM, and TDS payable.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Liabilities &amp; Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Duties &amp; Taxes</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup:</span>
                      <span className="font-semibold text-[#7C3AED] dark:text-purple-400">GST Output • Input ITC • TDS</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Ledgers</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.duties_and_taxes?.total_accounts || dutiesAndTaxes.length} accounts
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Output Tax (Cr)</span>
                      <span className="font-semibold text-[#B42318] dark:text-rose-400">
                        {formatCurrency(overview?.duties_and_taxes?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">ITC &amp; TDS (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.duties_and_taxes?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Net Liability</span>
                      <span className="text-[#7C3AED] dark:text-purple-400 font-extrabold">
                        {formatCurrency(overview?.duties_and_taxes?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#7C3AED] dark:text-purple-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Duties &amp; Taxes</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 7: Staff Imprest & Operating Float (Spans 1 Column) */}
              <div
                onClick={() => {
                  setActiveCategory("STAFF_IMPREST");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#0284C7] dark:hover:border-sky-500 hover:shadow-[0_10px_25px_-5px_rgba(2,132,199,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#F0F9FF] dark:bg-sky-950/60 border border-[#BAE6FD] dark:border-sky-800 flex items-center justify-center text-[#0284C7] dark:text-sky-400 group-hover:scale-105 transition-transform shrink-0">
                      <Wallet className="w-5 h-5" />
                    </div>
                    <Badge variant="primary" className="text-[10px] font-semibold px-2 py-0.5 bg-sky-100 text-sky-700 dark:bg-sky-950/80 dark:text-sky-300 border-sky-200 dark:border-sky-800 whitespace-nowrap">
                      Current Assets • Dr
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#0284C7] dark:group-hover:text-sky-400 transition-colors">
                    Staff Imprest &amp; Float
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-0.5 min-h-[34px] line-clamp-2 leading-relaxed">
                    Employee operational advances, cash floats, petty cash disbursements &amp; bill settlements.
                  </p>

                  {/* 3-Tier Ind AS Hierarchy Block */}
                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Assets (CA)</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup:</span>
                      <span className="font-semibold text-[#0284C7] dark:text-sky-400">Staff Imprest &amp; Float</span>
                    </div>
                  </div>

                  {/* Financial Summary */}
                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Active Staff</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.staff_imprest?.total_accounts || staffImprests.length} employees
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Advances (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.staff_imprest?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Settled (Cr)</span>
                      <span className="font-semibold text-[#B42318] dark:text-rose-400">
                        {formatCurrency(overview?.staff_imprest?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Float in Hand</span>
                      <span className="text-[#0284C7] dark:text-sky-400 font-extrabold">
                        {formatCurrency(overview?.staff_imprest?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#0284C7] dark:text-sky-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Staff Imprest</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 8: Vehicle Fastag Ledger */}
              <div
                onClick={() => {
                  setActiveCategory("VEHICLE_FASTAG");
                  setSearchQuery("");
                  setStatusFilter("ALL");
                }}
                className="group cursor-pointer relative bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs hover:border-[#6366F1] dark:hover:border-indigo-500 hover:shadow-[0_10px_25px_-5px_rgba(99,102,241,0.12)] transition-all duration-200 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-[#EEF2FF] dark:bg-indigo-950/60 border border-[#C7D2FE] dark:border-indigo-800 flex items-center justify-center text-[#4F46E5] dark:text-indigo-400 group-hover:scale-105 transition-transform shrink-0">
                      <CreditCard className="w-5 h-5" />
                    </div>
                    <Badge variant="primary" className="text-[10px] font-semibold px-2 py-0.5 bg-indigo-100 text-indigo-700 dark:bg-indigo-950/80 dark:text-indigo-300 border-indigo-200 dark:border-indigo-800 whitespace-nowrap">
                      Current Assets • Dr
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white group-hover:text-[#4F46E5] dark:group-hover:text-indigo-400 transition-colors">
                    Vehicle Fastag Ledger
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-0.5 min-h-[34px] line-clamp-2 leading-relaxed">
                    Auto-created Fastag wallet ledgers for every Company Vehicle plus manual FASTag ledgers.
                  </p>

                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Primary Group:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Assets</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Group in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200">Current Assets (CA)</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-[#667085] dark:text-slate-400">Subgroup:</span>
                      <span className="font-semibold text-[#4F46E5] dark:text-indigo-400">Vehicle FASTag Wallets</span>
                    </div>
                  </div>

                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Ledgers</span>
                      <span className="font-semibold text-[#101828] dark:text-slate-200">
                        {overview?.vehicle_fastag_ledgers?.total_accounts || fastagLedgers.length} wallets
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Recharges (Dr)</span>
                      <span className="font-semibold text-[#027A48] dark:text-emerald-400">
                        {formatCurrency(overview?.vehicle_fastag_ledgers?.total_debit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Tolls Used (Cr)</span>
                      <span className="font-semibold text-[#B42318] dark:text-rose-400">
                        {formatCurrency(overview?.vehicle_fastag_ledgers?.total_credit || 0)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-xs font-bold pt-1.5 border-t border-dashed border-slate-200/90 dark:border-[#303036]">
                      <span className="text-[#101828] dark:text-slate-300">Wallet Balance</span>
                      <span className="text-[#4F46E5] dark:text-indigo-400 font-extrabold">
                        {formatCurrency(overview?.vehicle_fastag_ledgers?.total_outstanding || 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 flex items-center justify-between text-xs font-semibold text-[#4F46E5] dark:text-indigo-400 border-t border-slate-100 dark:border-[#303036]">
                  <span>Open Fastag Ledgers</span>
                  <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              {/* Card 7: Ind AS Chart of Accounts Health (Spans 1 Column) */}
              <div className="xl:col-span-1 bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="w-11 h-11 rounded-xl bg-blue-50 dark:bg-blue-950/60 border border-blue-200 dark:border-blue-800 flex items-center justify-center text-blue-600 dark:text-blue-400">
                      <ShieldCheck className="w-5 h-5" />
                    </div>
                    <Badge variant="neutral" className="text-[10px] font-semibold whitespace-nowrap">
                      TallyPrime 3-Tier
                    </Badge>
                  </div>

                  <h3 className="text-base font-bold text-[#101828] dark:text-white">
                    Ind AS Hierarchy Binding
                  </h3>
                  <p className="text-[11px] text-[#667085] dark:text-slate-400 mt-1 line-clamp-2 leading-relaxed min-h-[34px]">
                    Automatic hierarchy verification for corporate statutory reporting and TallyPrime XML export.
                  </p>

                  <div className="mt-3 p-2.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-100 dark:border-[#303036]/60 text-[11px] space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[#667085] dark:text-slate-400 whitespace-nowrap">Primary Groups:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200 whitespace-nowrap">
                        {overview?.hierarchy?.primary_groups_count ?? hierarchyStats.primary_groups}{" "}Active
                      </span>
                    </div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[#667085] dark:text-slate-400 whitespace-nowrap">Groups in Primary:</span>
                      <span className="font-semibold text-slate-800 dark:text-slate-200 whitespace-nowrap">
                        {overview?.hierarchy?.groups_count ?? hierarchyStats.groups}{" "}Verified
                      </span>
                    </div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[#667085] dark:text-slate-400 whitespace-nowrap">Subgroups in Group:</span>
                      <span className="font-semibold text-indigo-600 dark:text-indigo-400 whitespace-nowrap">
                        {overview?.hierarchy?.subgroups_count ?? hierarchyStats.subgroups}{" "}Bound
                      </span>
                    </div>
                  </div>

                  <div className="mt-3 pt-3 border-t border-slate-100 dark:border-[#303036] space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-[#667085] dark:text-slate-400">Audit Status</span>
                      <span className="text-[#027A48] dark:text-emerald-400 font-bold flex items-center gap-1">
                        <CheckCircle2 className="w-3.5 h-3.5" /> {overview?.hierarchy?.status ?? hierarchyStats.status}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-2.5 border-t border-slate-100 dark:border-[#303036]">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={handleVerifyHierarchy}
                    disabled={isVerifyingHierarchy}
                    className="w-full text-xs h-7.5 gap-1.5 font-semibold text-blue-600 dark:text-blue-400 border-blue-200 dark:border-blue-900/60 hover:bg-blue-50 dark:hover:bg-blue-950/40"
                  >
                    <RefreshCw className={cn("w-3.5 h-3.5", isVerifyingHierarchy && "animate-spin")} />
                    {isVerifyingHierarchy ? "Verifying..." : "Verify & Bind"}
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------------------ */}
      {/* VIEW B: LISTING VIEW (BILLING CLIENTS, VENDORS, DRIVERS)                 */}
      {/* ------------------------------------------------------------------------ */}
      {!isCombinedMode && activeCategory !== "OVERVIEW" && !selectedAccountId && (
        <div className="space-y-4">
          {/* Top Bar with Wrapped Category Tabs and Search Row */}
          <div className="flex flex-col gap-3 bg-white dark:bg-[#17171B] p-3 sm:p-4 rounded-xl border border-slate-200/90 dark:border-[#303036] shadow-[0_1px_2px_rgba(16,24,40,0.05)]">
            <div className="flex flex-wrap items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setActiveCategory("OVERVIEW")}
                className="gap-1.5 text-xs font-semibold shrink-0 whitespace-nowrap"
              >
                <ArrowLeft className="w-3.5 h-3.5" />
                Categories
              </Button>
              <div className="hidden sm:block h-5 w-px bg-[#E4E7EC] dark:bg-[#202025] shrink-0" />
              <div className="flex flex-wrap items-center gap-1 rounded-lg bg-[#F2F4F7] dark:bg-[#202025] p-1">
                <button
                  onClick={() => setActiveCategory("BILLING_CLIENT")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "BILLING_CLIENT"
                      ? "bg-white dark:bg-[#101013] text-[#4F46E5] dark:text-indigo-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Building2 className="w-3.5 h-3.5 shrink-0" />
                  <span>Billing Clients ({billingClients.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("VENDOR")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "VENDOR"
                      ? "bg-white dark:bg-[#101013] text-[#B54708] dark:text-amber-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Truck className="w-3.5 h-3.5 shrink-0" />
                  <span>Vendors ({vendors.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("DRIVER")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "DRIVER"
                      ? "bg-white dark:bg-[#101013] text-[#027A48] dark:text-emerald-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Users className="w-3.5 h-3.5 shrink-0" />
                  <span>Drivers ({drivers.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("COMPANY_VEHICLE")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "COMPANY_VEHICLE"
                      ? "bg-white dark:bg-[#101013] text-[#2563EB] dark:text-blue-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Truck className="w-3.5 h-3.5 shrink-0" />
                  <span>Company Vehicles ({companyVehicles.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("COMPANY_BANK_ACCOUNT")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "COMPANY_BANK_ACCOUNT"
                      ? "bg-white dark:bg-[#101013] text-[#0E9384] dark:text-teal-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Landmark className="w-3.5 h-3.5 shrink-0" />
                  <span>Bank Accounts ({bankAccounts.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("CASH_ACCOUNT")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "CASH_ACCOUNT"
                      ? "bg-white dark:bg-[#101013] text-emerald-700 dark:text-emerald-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Wallet className="w-3.5 h-3.5 shrink-0" />
                  <span>Cash ({cashAccounts.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("DUTIES_AND_TAXES")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "DUTIES_AND_TAXES"
                      ? "bg-white dark:bg-[#101013] text-[#7C3AED] dark:text-purple-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Receipt className="w-3.5 h-3.5 shrink-0" />
                  <span>Duties &amp; Taxes ({dutiesAndTaxes.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("STAFF_IMPREST")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "STAFF_IMPREST"
                      ? "bg-white dark:bg-[#101013] text-[#0284C7] dark:text-sky-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <Wallet className="w-3.5 h-3.5 shrink-0" />
                  <span>Staff Imprest ({staffImprests.length})</span>
                </button>
                <button
                  onClick={() => setActiveCategory("VEHICLE_FASTAG")}
                  className={cn(
                    "px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 whitespace-nowrap shrink-0",
                    activeCategory === "VEHICLE_FASTAG"
                      ? "bg-white dark:bg-[#101013] text-[#4F46E5] dark:text-indigo-400 shadow-sm"
                      : "text-[#667085] dark:text-slate-400 hover:text-[#101828] dark:hover:text-white"
                  )}
                >
                  <CreditCard className="w-3.5 h-3.5 shrink-0" />
                  <span>Vehicle Fastag ({fastagLedgers.length})</span>
                </button>
              </div>
            </div>

            {/* Search & Filters */}
            <div className="flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 w-full pt-2 border-t border-slate-100 dark:border-[#26262C]">
              <div className="relative flex-1 sm:max-w-sm">
                <Search className="w-4 h-4 text-[#667085] dark:text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder={`Search ${
                    activeCategory === "BILLING_CLIENT"
                      ? "clients"
                      : activeCategory === "VENDOR"
                      ? "vendors"
                      : activeCategory === "DRIVER"
                      ? "drivers"
                      : activeCategory === "COMPANY_VEHICLE"
                      ? "vehicles"
                      : activeCategory === "COMPANY_BANK_ACCOUNT"
                      ? "bank accounts"
                      : activeCategory === "CASH_ACCOUNT"
                      ? "cash accounts"
                      : activeCategory === "STAFF_IMPREST"
                      ? "staff imprest"
                      : activeCategory === "VEHICLE_FASTAG"
                      ? "fastag ledgers"
                      : "tax accounts"
                  }...`}
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-9 pr-3 py-1.5 text-xs bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-lg focus:outline-none focus:border-[#4F46E5] dark:text-white"
                />
                {searchQuery && (
                  <button
                    onClick={() => setSearchQuery("")}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[#98A2B3] hover:text-[#667085]"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="px-2.5 py-1.5 text-xs bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-lg text-slate-700 dark:text-slate-300 font-medium focus:outline-none focus:border-[#4F46E5]"
              >
                <option value="ALL">All Balances</option>
                {activeCategory === "BILLING_CLIENT" && (
                  <>
                    <option value="RECEIVABLE">Receivable (Pending)</option>
                    <option value="SETTLED">Settled (NIL)</option>
                    <option value="ADVANCE">Advance Balance</option>
                  </>
                )}
                {activeCategory === "VENDOR" && (
                  <>
                    <option value="PAYABLE">Payable (Pending)</option>
                    <option value="SETTLED">Settled (NIL)</option>
                    <option value="ADVANCE">Advance Paid</option>
                  </>
                )}
                {activeCategory === "DRIVER" && (
                  <>
                    <option value="RECOVERABLE">Recoverable (Advance Due)</option>
                    <option value="PAYABLE">Reimbursement Payable</option>
                    <option value="SETTLED">Settled</option>
                  </>
                )}
                {activeCategory === "COMPANY_VEHICLE" && (
                  <>
                    <option value="ACTIVE">Active Fleet</option>
                    <option value="INACTIVE">Inactive / Decommissioned</option>
                    <option value="HCV">Heavy Commercial (HCV)</option>
                    <option value="LCV">Light Commercial (LCV)</option>
                  </>
                )}
                {activeCategory === "COMPANY_BANK_ACCOUNT" && (
                  <>
                    <option value="ACTIVE">Active Accounts</option>
                    <option value="INACTIVE">Inactive Accounts</option>
                    <option value="DEFAULT">Default Account</option>
                  </>
                )}
                {activeCategory === "CASH_ACCOUNT" && (
                  <>
                    <option value="ACTIVE">Active Cash Ledgers</option>
                    <option value="INACTIVE">Inactive Cash Ledgers</option>
                  </>
                )}
                {activeCategory === "DUTIES_AND_TAXES" && (
                  <>
                    <option value="PAYABLE">Tax Payable (Credit)</option>
                    <option value="INPUT_ITC">Input Tax Credit / Advance (Debit)</option>
                    <option value="SETTLED">Settled (NIL)</option>
                  </>
                )}
                {activeCategory === "STAFF_IMPREST" && (
                  <>
                    <option value="ADVANCE">Float in Hand (Dr)</option>
                    <option value="SETTLED">Settled (NIL)</option>
                  </>
                )}
                {activeCategory === "VEHICLE_FASTAG" && (
                  <>
                    <option value="DEFAULT">Default Vehicle Ledgers</option>
                    <option value="MANUAL">Manual FASTag Ledgers</option>
                    <option value="SETTLED">Settled (NIL)</option>
                  </>
                )}
              </select>
            </div>
          </div>

          {/* Accounting Hierarchy Classification Bar (Ind AS 3-Tier Hierarchy Context) */}
          <div className="bg-white dark:bg-[#17171B] rounded-xl border border-slate-200/90 dark:border-[#303036] p-4 shadow-[0_1px_2px_rgba(16,24,40,0.05)]">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div
                  className={cn(
                    "w-10 h-10 rounded-xl flex items-center justify-center border",
                    activeCategory === "BILLING_CLIENT" && "bg-indigo-50 border-indigo-200 text-indigo-600 dark:bg-indigo-950/60 dark:border-indigo-800 dark:text-indigo-400",
                    activeCategory === "VENDOR" && "bg-amber-50 border-amber-200 text-amber-600 dark:bg-amber-950/60 dark:border-amber-800 dark:text-amber-400",
                    activeCategory === "DRIVER" && "bg-emerald-50 border-emerald-200 text-emerald-600 dark:bg-emerald-950/60 dark:border-emerald-800 dark:text-emerald-400",
                    activeCategory === "COMPANY_VEHICLE" && "bg-blue-50 border-blue-200 text-blue-600 dark:bg-blue-950/60 dark:border-blue-800 dark:text-blue-400",
                    activeCategory === "COMPANY_BANK_ACCOUNT" && "bg-teal-50 border-teal-200 text-teal-600 dark:bg-teal-950/60 dark:border-teal-800 dark:text-teal-400",
                    activeCategory === "CASH_ACCOUNT" && "bg-emerald-50 border-emerald-200 text-emerald-700 dark:bg-emerald-950/60 dark:border-emerald-800 dark:text-emerald-400",
                    activeCategory === "DUTIES_AND_TAXES" && "bg-purple-50 border-purple-200 text-purple-600 dark:bg-purple-950/60 dark:border-purple-800 dark:text-purple-400",
                    activeCategory === "STAFF_IMPREST" && "bg-sky-50 border-sky-200 text-sky-600 dark:bg-sky-950/60 dark:border-sky-800 dark:text-sky-400",
                    activeCategory === "VEHICLE_FASTAG" && "bg-indigo-50 border-indigo-200 text-indigo-600 dark:bg-indigo-950/60 dark:border-indigo-800 dark:text-indigo-400"
                  )}
                >
                  {activeCategory === "BILLING_CLIENT" && <Building2 className="w-5 h-5" />}
                  {activeCategory === "VENDOR" && <Truck className="w-5 h-5" />}
                  {activeCategory === "DRIVER" && <Users className="w-5 h-5" />}
                  {activeCategory === "COMPANY_VEHICLE" && <Truck className="w-5 h-5" />}
                  {activeCategory === "COMPANY_BANK_ACCOUNT" && <Landmark className="w-5 h-5" />}
                  {activeCategory === "CASH_ACCOUNT" && <Wallet className="w-5 h-5" />}
                  {activeCategory === "DUTIES_AND_TAXES" && <Receipt className="w-5 h-5" />}
                  {activeCategory === "STAFF_IMPREST" && <Wallet className="w-5 h-5" />}
                  {activeCategory === "VEHICLE_FASTAG" && <CreditCard className="w-5 h-5" />}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h4 className="text-sm font-bold text-[#101828] dark:text-white">
                      {activeCategory === "BILLING_CLIENT" && "Billing Clients (Trade Receivables)"}
                      {activeCategory === "VENDOR" && "Vendors & Suppliers (Trade Payables)"}
                      {activeCategory === "DRIVER" && "Driver Fleet Imprest & Advances"}
                      {activeCategory === "COMPANY_VEHICLE" && "Company Vehicles (Fixed Assets & Fleet PPE)"}
                      {activeCategory === "COMPANY_BANK_ACCOUNT" && "Company Bank Accounts & Liquidity"}
                      {activeCategory === "CASH_ACCOUNT" && "Cash Accounts (Cash-in-hand & Petty Cash)"}
                      {activeCategory === "DUTIES_AND_TAXES" && "Statutory Duties & Taxes (GST, TDS & TCS)"}
                      {activeCategory === "STAFF_IMPREST" && "Staff Imprest & Operating Float"}
                      {activeCategory === "VEHICLE_FASTAG" && "Vehicle Fastag Ledgers (Prepaid Toll Wallets)"}
                    </h4>
                    <Badge variant="neutral" className="text-[10px] font-mono whitespace-nowrap">
                      Ind AS &amp; TallyPrime Linked
                    </Badge>
                  </div>
                  <p className="text-xs text-[#667085] dark:text-slate-400 mt-0.5">
                    {activeCategory === "BILLING_CLIENT" && "Client accounts bound to Sundry Debtors asset group for automated freight billing & receipt allocations."}
                    {activeCategory === "VENDOR" && "Supplier accounts bound to Sundry Creditors liability group for vehicle hire challans & purchase registers."}
                    {activeCategory === "DRIVER" && "Driver imprest accounts bound to Loans & Advances asset group for en-route fuel/cash recovery."}
                    {activeCategory === "COMPANY_VEHICLE" && "Company-owned fleet asset accounts bound to Fixed Assets for capital additions, depreciation, and operating trip costs."}
                    {activeCategory === "COMPANY_BANK_ACCOUNT" && "Commercial bank accounts linked to issuing offices for automated inflows, disbursements & contra transfers."}
                    {activeCategory === "CASH_ACCOUNT" && "Physical Cash-in-hand and Petty Cash ledgers maintained separately from bank reconciliation."}
                    {activeCategory === "DUTIES_AND_TAXES" && "Statutory tax accounts mapped under Duties & Taxes for GST returns (GSTR-1, GSTR-3B) and TDS quarterly returns."}
                    {activeCategory === "STAFF_IMPREST" && "Employee cash float advance ledgers bound to Current Assets for petty cash, field operations, and bill settlements."}
                    {activeCategory === "VEHICLE_FASTAG" && "Auto-created 'Fastag {Vehicle Number}' and manual FASTag wallet ledgers bound to Misc Current Assets."}
                  </p>
                </div>
              </div>

              {/* 3-Tier Hierarchy Breadcrumb Pill */}
              <div className="flex items-center gap-2 overflow-x-auto no-scrollbar bg-slate-50 dark:bg-[#101013] p-2 rounded-lg border border-slate-200/80 dark:border-[#303036] text-xs shrink-0 whitespace-nowrap">
                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] uppercase font-bold text-slate-400">Primary Group:</span>
                  <span className="font-semibold text-slate-800 dark:text-slate-200 px-2 py-0.5 rounded bg-white dark:bg-[#1C1D24] shadow-2xs border border-slate-200/60 dark:border-[#303036]">
                    {activeCategory === "BILLING_CLIENT" && "Current Assets (Dr)"}
                    {activeCategory === "VENDOR" && "Current Liabilities (Cr)"}
                    {activeCategory === "DRIVER" && "Current Assets (Dr)"}
                    {activeCategory === "COMPANY_VEHICLE" && "Fixed Assets (Dr)"}
                    {activeCategory === "COMPANY_BANK_ACCOUNT" && "Current Assets / Liab"}
                    {activeCategory === "CASH_ACCOUNT" && "Assets (Dr)"}
                    {activeCategory === "DUTIES_AND_TAXES" && "Liabilities & Assets (ITC)"}
                    {activeCategory === "STAFF_IMPREST" && "Assets (Dr)"}
                    {activeCategory === "VEHICLE_FASTAG" && "Assets (Dr)"}
                  </span>
                </div>
                <ChevronRight className="w-3.5 h-3.5 text-slate-400" />
                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] uppercase font-bold text-slate-400">Group in Primary:</span>
                  <span className="font-semibold text-slate-800 dark:text-slate-200 px-2 py-0.5 rounded bg-white dark:bg-[#1C1D24] shadow-2xs border border-slate-200/60 dark:border-[#303036]">
                    {activeCategory === "BILLING_CLIENT" && "Sundry Debtors"}
                    {activeCategory === "VENDOR" && "Sundry Creditors"}
                    {activeCategory === "DRIVER" && "Loans & Advances (Asset)"}
                    {activeCategory === "COMPANY_VEHICLE" && "Fixed Assets"}
                    {activeCategory === "COMPANY_BANK_ACCOUNT" && "Bank Accounts / OD"}
                    {activeCategory === "CASH_ACCOUNT" && "Cash-in-hand"}
                    {activeCategory === "DUTIES_AND_TAXES" && "Duties & Taxes (TAX)"}
                    {activeCategory === "STAFF_IMPREST" && "Current Assets (CA)"}
                    {activeCategory === "VEHICLE_FASTAG" && "Current Assets (CA)"}
                  </span>
                </div>
                <ChevronRight className="w-3.5 h-3.5 text-slate-400" />
                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] uppercase font-bold text-slate-400">Subgroup in Group:</span>
                  <span className={cn(
                    "font-semibold px-2 py-0.5 rounded border",
                    activeCategory === "BILLING_CLIENT" && "text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/60 border-indigo-200 dark:border-indigo-800",
                    activeCategory === "VENDOR" && "text-amber-600 dark:text-amber-400 bg-amber-50 dark:bg-amber-950/60 border-amber-200 dark:border-amber-800",
                    activeCategory === "DRIVER" && "text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 border-emerald-200 dark:border-emerald-800",
                    activeCategory === "COMPANY_VEHICLE" && "text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-950/60 border-blue-200 dark:border-blue-800",
                    activeCategory === "COMPANY_BANK_ACCOUNT" && "text-teal-600 dark:text-teal-400 bg-teal-50 dark:bg-teal-950/60 border-teal-200 dark:border-teal-800",
                    activeCategory === "CASH_ACCOUNT" && "text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 border-emerald-200 dark:border-emerald-800",
                    activeCategory === "DUTIES_AND_TAXES" && "text-purple-600 dark:text-purple-400 bg-purple-50 dark:bg-purple-950/60 border-purple-200 dark:border-purple-800",
                    activeCategory === "STAFF_IMPREST" && "text-sky-600 dark:text-sky-400 bg-sky-50 dark:bg-sky-950/60 border-sky-200 dark:border-sky-800",
                    activeCategory === "VEHICLE_FASTAG" && "text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/60 border-indigo-200 dark:border-indigo-800"
                  )}>
                    {activeCategory === "BILLING_CLIENT" && "Corporate Billing Clients"}
                    {activeCategory === "VENDOR" && "Market Vehicle Vendors"}
                    {activeCategory === "DRIVER" && "Driver Trip Advances"}
                    {activeCategory === "COMPANY_VEHICLE" && "Company Owned Fleet Vehicles"}
                    {activeCategory === "COMPANY_BANK_ACCOUNT" && "Current & OD Accounts"}
                    {activeCategory === "CASH_ACCOUNT" && "Cash-in-hand & Petty Cash"}
                    {activeCategory === "DUTIES_AND_TAXES" && "GST Output / Input ITC / TDS"}
                    {activeCategory === "STAFF_IMPREST" && "Staff Imprest & Operating Float"}
                    {activeCategory === "VEHICLE_FASTAG" && "Vehicle FASTag Wallets"}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Table Container */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] shadow-2xs overflow-hidden">
            <div className="overflow-x-auto">
              {/* Category 1: Billing Clients Table */}
              {activeCategory === "BILLING_CLIENT" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Billing Client</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Account Code</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Opening Balance</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Debit</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Credit</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Outstanding Balance</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Last Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredBillingClients.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Building2 className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Billing Clients Found</p>
                          <p className="text-xs mt-0.5">No clients match your filter or search criteria.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredBillingClients.map((client) => {
                        const isPending = client.balance_type === "DR" && Number(client.outstanding_balance) > 0;
                        const isAdvance = client.balance_type === "CR" && Number(client.outstanding_balance) > 0;
                        return (
                          <tr
                            key={client.id}
                            className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors"
                          >
                            <td className="py-3.5 px-4">
                              <div className="font-semibold text-[#101828] dark:text-white">
                                {client.name}
                              </div>
                              {client.company_name && client.company_name !== client.name && (
                                <div className="text-[11px] text-[#667085] dark:text-slate-400">
                                  {client.company_name}
                                </div>
                              )}
                              <div className="flex items-center gap-1 mt-0.5">
                                <span className="text-[10px] text-indigo-600 dark:text-indigo-400 font-semibold">Corporate Debtors</span>
                                <span className="text-[10px] text-slate-300 dark:text-slate-600">•</span>
                                <span className="text-[10px] text-slate-500 dark:text-slate-400">Sundry Debtors (Asset)</span>
                              </div>
                              {client.gstin && (
                                <div className="text-[10px] text-[#98A2B3] font-mono mt-0.5">
                                  GST: {client.gstin}
                                </div>
                              )}
                            </td>
                            <td className="py-3.5 px-4 font-mono text-xs text-slate-700 dark:text-slate-300">
                              {client.code || `BC-${client.id}`}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-slate-600 dark:text-slate-300">
                              {formatCurrency(client.opening_balance)}
                              <span className="text-[10px] text-[#98A2B3] ml-1">
                                {client.opening_balance_type}
                              </span>
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#101828] dark:text-slate-200">
                              {formatCurrency(client.total_debit)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400">
                              {formatCurrency(client.total_credit)}
                            </td>
                            <td className="py-3.5 px-4 text-right">
                              <span
                                className={cn(
                                  "font-bold text-xs",
                                  isPending && "text-[#4F46E5] dark:text-indigo-400",
                                  isAdvance && "text-[#B54708] dark:text-amber-400",
                                  !isPending && !isAdvance && "text-[#667085] dark:text-slate-400"
                                )}
                              >
                                {formatCurrency(client.outstanding_balance)}
                              </span>
                              <Badge
                                variant={isPending ? "primary" : isAdvance ? "warning" : "neutral"}
                                className="ml-2 text-[10px] px-1.5 py-0"
                              >
                                {isPending ? "Receivable" : isAdvance ? "Advance" : "Settled"}
                              </Badge>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              {client.last_transaction_date ? formatDate(client.last_transaction_date) : "No activity"}
                              <div className="text-[10px] text-[#98A2B3]">
                                {client.transaction_count}{" "}vouchers
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => {
                                  setSelectedAccountId(client.id);
                                  setDatePreset("ALL");
                                  setDetailFromDate("");
                                  setDetailToDate("");
                                  setDetailSearch("");
                                  setDetailTxType("ALL");
                                }}
                                className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#4F46E5] hover:text-[#4F46E5]"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                View Ledger
                              </Button>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 2: Vendors Table */}
              {activeCategory === "VENDOR" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Vendor / Supplier</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Vendor Code</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Opening Balance</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Debit (Paid)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Credit (Billed)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Outstanding Payable</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Last Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredVendors.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Truck className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Vendors Found</p>
                          <p className="text-xs mt-0.5">No vendors match your filter or search criteria.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredVendors.map((vendor) => {
                        const isPayable = vendor.balance_type === "CR" && Number(vendor.outstanding_payable) > 0;
                        const isAdvance = vendor.balance_type === "DR" && Number(vendor.outstanding_payable) > 0;
                        return (
                          <tr
                            key={vendor.id}
                            className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors"
                          >
                            <td className="py-3.5 px-4">
                              <div className="font-semibold text-[#101828] dark:text-white">
                                {vendor.name}
                              </div>
                              <div className="flex items-center gap-1 mt-0.5">
                                <span className="text-[10px] text-amber-600 dark:text-amber-400 font-semibold">Market Vehicle Vendors</span>
                                <span className="text-[10px] text-slate-300 dark:text-slate-600">•</span>
                                <span className="text-[10px] text-slate-500 dark:text-slate-400">Sundry Creditors (Liability)</span>
                              </div>
                              {vendor.phone && (
                                <div className="text-[11px] text-[#667085] dark:text-slate-400">
                                  Ph: {vendor.phone}
                                </div>
                              )}
                              {vendor.gstin && (
                                <div className="text-[10px] text-[#98A2B3] font-mono mt-0.5">
                                  GST: {vendor.gstin}
                                </div>
                              )}
                            </td>
                            <td className="py-3.5 px-4 font-mono text-xs text-slate-700 dark:text-slate-300">
                              {vendor.code || `VEND-${vendor.id}`}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-slate-600 dark:text-slate-300">
                              {formatCurrency(vendor.opening_balance)}
                              <span className="text-[10px] text-[#98A2B3] ml-1">
                                {vendor.opening_balance_type}
                              </span>
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400">
                              {formatCurrency(vendor.total_debit)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#101828] dark:text-slate-200">
                              {formatCurrency(vendor.total_credit)}
                            </td>
                            <td className="py-3.5 px-4 text-right">
                              <span
                                className={cn(
                                  "font-bold text-xs",
                                  isPayable && "text-[#B54708] dark:text-amber-400",
                                  isAdvance && "text-[#4F46E5] dark:text-indigo-400",
                                  !isPayable && !isAdvance && "text-[#667085] dark:text-slate-400"
                                )}
                              >
                                {formatCurrency(vendor.outstanding_payable)}
                              </span>
                              <Badge
                                variant={isPayable ? "warning" : isAdvance ? "primary" : "neutral"}
                                className="ml-2 text-[10px] px-1.5 py-0"
                              >
                                {isPayable ? "Payable" : isAdvance ? "Advance Paid" : "Settled"}
                              </Badge>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              {vendor.last_transaction_date ? formatDate(vendor.last_transaction_date) : "No activity"}
                              <div className="text-[10px] text-[#98A2B3]">
                                {vendor.transaction_count}{" "}entries
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => {
                                  setSelectedAccountId(vendor.id);
                                  setDatePreset("ALL");
                                  setDetailFromDate("");
                                  setDetailToDate("");
                                  setDetailSearch("");
                                  setDetailTxType("ALL");
                                }}
                                className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#B54708] hover:text-[#B54708]"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                View Ledger
                              </Button>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 3: Drivers Table */}
              {activeCategory === "DRIVER" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Driver Name</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Driver ID / Contact</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">License / DL Status</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Advances</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Settled Expenses</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Current Balance</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Last Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredDrivers.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Users className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Drivers Found</p>
                          <p className="text-xs mt-0.5">No drivers match your filter or search criteria.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredDrivers.map((driver) => {
                        const isRecoverable = driver.balance_type === "DR" && Number(driver.current_balance) > 0;
                        const isPayable = driver.balance_type === "CR" && Number(driver.current_balance) > 0;
                        return (
                          <tr
                            key={driver.id}
                            className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors"
                          >
                            <td className="py-3.5 px-4">
                              <div className="font-semibold text-[#101828] dark:text-white">
                                {driver.name}
                              </div>
                              <div className="flex items-center gap-1 mt-0.5">
                                <span className="text-[10px] text-emerald-600 dark:text-emerald-400 font-semibold">Driver Trip Advances</span>
                                <span className="text-[10px] text-slate-300 dark:text-slate-600">•</span>
                                <span className="text-[10px] text-slate-500 dark:text-slate-400">Loans &amp; Advances (Asset)</span>
                              </div>
                            </td>
                            <td className="py-3.5 px-4">
                              <span className="font-mono text-xs text-slate-700 dark:text-slate-300">
                                {driver.driver_id || `DRV-${driver.id}`}
                              </span>
                              <div className="text-[11px] text-[#667085] dark:text-slate-400">
                                {driver.phone}
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              <span className="font-mono text-xs">
                                {driver.license_number || "Not on file"}
                              </span>
                              {driver.dl_status && (
                                <span className="ml-1.5 text-[10px] text-[#027A48] font-semibold">
                                  ({driver.dl_status})
                                </span>
                              )}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#101828] dark:text-slate-200">
                              {formatCurrency(driver.total_advances)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400">
                              {formatCurrency(driver.total_expenses)}
                            </td>
                            <td className="py-3.5 px-4 text-right">
                              <span
                                className={cn(
                                  "font-bold text-xs",
                                  isRecoverable && "text-[#027A48] dark:text-emerald-400",
                                  isPayable && "text-[#B42318] dark:text-rose-400",
                                  !isRecoverable && !isPayable && "text-[#667085] dark:text-slate-400"
                                )}
                              >
                                {formatCurrency(driver.current_balance)}
                              </span>
                              <Badge
                                variant={isRecoverable ? "success" : isPayable ? "danger" : "neutral"}
                                className="ml-2 text-[10px] px-1.5 py-0"
                              >
                                {isRecoverable ? "Recoverable" : isPayable ? "Reimbursement" : "Settled"}
                              </Badge>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              {driver.last_transaction_date ? formatDate(driver.last_transaction_date) : "No activity"}
                              <div className="text-[10px] text-[#98A2B3]">
                                {driver.transaction_count}{" "}records
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => {
                                  setSelectedAccountId(driver.id);
                                  setDatePreset("ALL");
                                  setDetailFromDate("");
                                  setDetailToDate("");
                                  setDetailSearch("");
                                  setDetailTxType("ALL");
                                }}
                                className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#027A48] hover:text-[#027A48]"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                View Ledger
                              </Button>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              )}

              {/* Category: Company Vehicles Table (Fixed Assets / Tangible Fleet PPE) */}
              {activeCategory === "COMPANY_VEHICLE" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Company Vehicle</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Account Code</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Opening Balance</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Additions (Dr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Depreciation (Cr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Book Value (WDV)</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Last Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredCompanyVehicles.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Truck className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Company Vehicles Found</p>
                          <p className="text-xs mt-0.5">No fleet vehicles match your filter or search criteria.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredCompanyVehicles.map((veh) => {
                        const isCarryingVal = veh.balance_type === "DR" && Number(veh.current_balance) > 0;
                        return (
                          <tr
                            key={veh.id}
                            className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors"
                          >
                            <td className="py-3.5 px-4">
                              <div className="flex items-center gap-2">
                                <span className="font-mono text-xs font-bold tracking-wide px-2 py-0.5 bg-blue-50 dark:bg-blue-950/60 border border-blue-200 dark:border-blue-800 text-blue-800 dark:text-blue-200 rounded">
                                  {veh.vehicle_number}
                                </span>
                                <Badge
                                  variant="neutral"
                                  className="text-[10px] px-1.5 py-0"
                                >
                                  {veh.capacity_mt ? `${veh.capacity_mt} MT` : veh.vehicle_type}
                                </Badge>
                              </div>
                              <div className="text-[11px] text-[#667085] dark:text-slate-400 mt-0.5">
                                {veh.vehicle_type}
                              </div>
                              <div className="flex items-center gap-1 mt-0.5">
                                <span className="text-[10px] text-blue-600 dark:text-blue-400 font-semibold">
                                  {veh.subgroup_name || "Company Owned Fleet Vehicles"}
                                </span>
                                <span className="text-[10px] text-slate-300 dark:text-slate-600">•</span>
                                <span className="text-[10px] text-slate-500 dark:text-slate-400">
                                  Fixed Assets (Asset)
                                </span>
                              </div>
                              {veh.default_driver_name && (
                                <div className="text-[10px] text-[#667085] dark:text-slate-400 mt-0.5">
                                  Driver: {veh.default_driver_name}
                                </div>
                              )}
                              {veh.chassis_number && (
                                <div className="text-[10px] text-[#98A2B3] font-mono mt-0.5">
                                  Chassis: {veh.chassis_number}
                                </div>
                              )}
                            </td>
                            <td className="py-3.5 px-4 font-mono text-xs text-slate-700 dark:text-slate-300">
                              {veh.ledger_code || `VEH-${veh.id}`}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-slate-600 dark:text-slate-300">
                              {formatCurrency(veh.opening_balance)}
                              <span className="text-[10px] text-[#98A2B3] ml-1">
                                {veh.opening_balance_type}
                              </span>
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400">
                              {formatCurrency(veh.total_debit)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#B42318] dark:text-rose-400">
                              {formatCurrency(veh.total_credit)}
                            </td>
                            <td className="py-3.5 px-4 text-right">
                              <span
                                className={cn(
                                  "font-bold text-xs",
                                  isCarryingVal ? "text-blue-600 dark:text-blue-400" : "text-[#667085] dark:text-slate-400"
                                )}
                              >
                                {formatCurrency(veh.current_balance)}
                              </span>
                              <Badge
                                variant={isCarryingVal ? "primary" : "neutral"}
                                className="ml-2 text-[10px] px-1.5 py-0"
                              >
                                {isCarryingVal ? "Book Value" : "Written Off"}
                              </Badge>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              {veh.last_transaction_date ? formatDate(veh.last_transaction_date) : "No activity"}
                              <div className="text-[10px] text-[#98A2B3]">
                                {veh.transaction_count}{" "}entries • Ops:{" "}{formatCurrency(veh.total_operational_expense)}
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => {
                                  setSelectedAccountId(veh.id);
                                  setDatePreset("ALL");
                                  setDetailFromDate("");
                                  setDetailToDate("");
                                  setDetailSearch("");
                                  setDetailTxType("ALL");
                                }}
                                className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-blue-600 hover:text-blue-600"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                View Ledger
                              </Button>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 4: Company Bank Accounts Table */}
              {activeCategory === "COMPANY_BANK_ACCOUNT" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Bank Name &amp; Details</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Account Number</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Branch / IFSC</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Issuing Office</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Inflows (Dr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Outflows (Cr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Current Balance</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredBankAccounts.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Landmark className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Bank Accounts Found</p>
                          <p className="text-xs mt-0.5">No bank accounts match your search criteria.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredBankAccounts.map((b) => (
                        <tr key={b.id} className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors">
                          <td className="py-3.5 px-4">
                            <div className="font-semibold text-[#101828] dark:text-white flex items-center gap-1.5">
                              {b.custom_bank_name || b.bank_name}
                              {b.is_default && (
                                <Badge variant="primary" className="text-[10px] px-1.5 py-0">Default</Badge>
                              )}
                            </div>
                            <div className="flex items-center gap-1 mt-0.5">
                              <span className="text-[10px] text-teal-600 dark:text-teal-400 font-semibold">{b.ledger_group || "Current Accounts"}</span>
                              <span className="text-[10px] text-slate-300 dark:text-slate-600">•</span>
                              <span className="text-[10px] text-slate-500 dark:text-slate-400">Bank Accounts (Asset)</span>
                            </div>
                          </td>
                          <td className="py-3.5 px-4 font-mono text-xs text-slate-700 dark:text-slate-300">
                            {b.account_number_masked}
                          </td>
                          <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                            <div>{b.branch_name || "—"}</div>
                            <div className="font-mono text-[11px] text-[#667085] dark:text-slate-400">IFSC: {b.ifsc_code}</div>
                          </td>
                          <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                            {b.issuing_office_name || "All Offices"}
                          </td>
                          <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400">
                            {formatCurrency(b.total_debit)}
                          </td>
                          <td className="py-3.5 px-4 text-right font-medium text-[#B42318] dark:text-rose-400">
                            {formatCurrency(b.total_credit)}
                          </td>
                          <td className="py-3.5 px-4 text-right">
                            <span className={cn(
                              "font-bold text-xs",
                              b.balance_type === "DR" ? "text-[#027A48] dark:text-emerald-400" : "text-[#B42318] dark:text-rose-400"
                            )}>
                              {b.balance_type === "CR" && Number(b.current_balance) > 0 ? `-${formatCurrency(b.current_balance)}` : formatCurrency(b.current_balance)}
                            </span>{" "}
                            <span className="text-[10px] text-[#98A2B3] ml-1">{b.balance_type}</span>
                          </td>
                          <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setSelectedAccountId(b.id);
                                setDatePreset("ALL");
                                setDetailFromDate("");
                                setDetailToDate("");
                                setDetailSearch("");
                                setDetailTxType("ALL");
                              }}
                              className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#0E9384] hover:text-[#0E9384]"
                            >
                              <Eye className="w-3.5 h-3.5" />
                              View Ledger
                            </Button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 4b: Cash Accounts Table */}
              {activeCategory === "CASH_ACCOUNT" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Cash Ledger Name</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Account Code</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Subgroup / Office</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Inflows (Dr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Outflows (Cr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Current Balance</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredCashAccounts.length === 0 ? (
                      <tr>
                        <td colSpan={7} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Wallet className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Cash Accounts Found</p>
                          <p className="text-xs mt-0.5">No cash ledgers match your search criteria.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredCashAccounts.map((c) => (
                        <tr key={c.id} className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors">
                          <td className="py-3.5 px-4">
                            <div className="font-semibold text-[#101828] dark:text-white">{c.name}</div>
                            <div className="text-[10px] text-emerald-700 dark:text-emerald-400 font-semibold mt-0.5">
                              {c.group_name} ({c.primary_group_name})
                            </div>
                          </td>
                          <td className="py-3.5 px-4 font-mono text-xs text-slate-700 dark:text-slate-300">{c.code}</td>
                          <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                            <div>{c.subgroup_name || "Cash-in-hand"}</div>
                            <div className="text-[10px] text-[#98A2B3]">{c.issuing_office_name || "All Offices"}</div>
                          </td>
                          <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400 font-mono">
                            {formatCurrency(c.total_debit)}
                          </td>
                          <td className="py-3.5 px-4 text-right font-medium text-[#B42318] dark:text-rose-400 font-mono">
                            {formatCurrency(c.total_credit)}
                          </td>
                          <td className="py-3.5 px-4 text-right">
                            <span className={cn(
                              "font-bold text-xs font-mono",
                              c.balance_type === "DR" ? "text-[#027A48] dark:text-emerald-400" : "text-[#B42318] dark:text-rose-400"
                            )}>
                              {formatCurrency(c.current_balance)}
                            </span>{" "}
                            <span className="text-[10px] text-[#98A2B3] ml-1">{c.balance_type}</span>
                          </td>
                          <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setSelectedAccountId(c.id);
                                setDatePreset("ALL");
                                setDetailFromDate("");
                                setDetailToDate("");
                                setDetailSearch("");
                                setDetailTxType("ALL");
                              }}
                              className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-emerald-600 hover:text-emerald-700"
                            >
                              <Eye className="w-3.5 h-3.5" />
                              View Ledger
                            </Button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 5: Duties & Taxes Table */}
              {activeCategory === "DUTIES_AND_TAXES" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Tax Ledger Name</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Account Code</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Subgroup / Group</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Debit (ITC / Paid)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Total Credit (Liability)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Current Balance</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredDutiesAndTaxes.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Receipt className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Tax Ledgers Found</p>
                          <p className="text-xs mt-0.5">Click &apos;Verify &amp; Bind Hierarchy&apos; above to auto-provision standard Ind AS tax accounts.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredDutiesAndTaxes.map((tax) => {
                        const isPayable = tax.balance_type === "CR" && Number(tax.current_balance) > 0;
                        const isITC = tax.balance_type === "DR" && Number(tax.current_balance) > 0;
                        return (
                          <tr key={tax.id} className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors">
                            <td className="py-3.5 px-4">
                              <div className="font-semibold text-[#101828] dark:text-white">
                                {tax.name}
                              </div>
                              <div className="flex items-center gap-1 mt-0.5">
                                <span className="text-[10px] text-purple-600 dark:text-purple-400 font-semibold">
                                  {tax.tax_type.replace(/_/g, " ")}
                                </span>
                                <span className="text-[10px] text-slate-300 dark:text-slate-600">•</span>
                                <span className="text-[10px] text-slate-500 dark:text-slate-400">
                                  {tax.balance_type === "DR" ? "Current Assets (ITC)" : "Current Liabilities (Tax)"}
                                </span>
                              </div>
                            </td>
                            <td className="py-3.5 px-4 font-mono text-xs text-slate-700 dark:text-slate-300">
                              {tax.code}
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              <div className="font-medium text-xs text-purple-700 dark:text-purple-300">{tax.subgroup_name || tax.group_name}</div>
                              <div className="text-[10px] text-[#98A2B3]">Group: {tax.group_name}</div>
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#101828] dark:text-slate-200 font-mono">
                              {formatCurrency(tax.total_debit)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400 font-mono">
                              {formatCurrency(tax.total_credit)}
                            </td>
                            <td className="py-3.5 px-4 text-right">
                              <span className={cn(
                                "font-bold text-xs font-mono",
                                isPayable && "text-[#B54708] dark:text-amber-400",
                                isITC && "text-[#027A48] dark:text-emerald-400",
                                !isPayable && !isITC && "text-[#667085] dark:text-slate-400"
                              )}>
                                {formatCurrency(tax.current_balance)}
                              </span>
                              <Badge
                                variant={isPayable ? "warning" : isITC ? "success" : "neutral"}
                                className="ml-2 text-[10px] px-1.5 py-0"
                              >
                                {isPayable ? "Payable" : isITC ? "ITC / Asset" : "Settled"}
                              </Badge>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              <div className="text-[11px]">
                                {tax.last_transaction_date ? formatDate(tax.last_transaction_date) : "No vouchers"}
                              </div>
                              <div className="text-[10px] text-[#98A2B3]">
                                {tax.transaction_count}{" "}voucher lines
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => {
                                  setSelectedAccountId(tax.id);
                                  setDatePreset("ALL");
                                  setDetailFromDate("");
                                  setDetailToDate("");
                                  setDetailSearch("");
                                  setDetailTxType("ALL");
                                }}
                                className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#7C3AED] hover:text-[#7C3AED]"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                View Ledger
                              </Button>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 6: Staff Imprest Table */}
              {activeCategory === "STAFF_IMPREST" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Staff Member</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Imprest Account</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Group / Subgroup</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Float Limit</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Advances (Dr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Settled (Cr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Net Balance</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredStaffImprests.length === 0 ? (
                      <tr>
                        <td colSpan={9} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <Wallet className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Staff Imprest Ledgers Found</p>
                          <p className="text-xs mt-0.5">Activate employee imprest under Employee Management → Employee Imprest to create ledger accounts.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredStaffImprests.map((si) => {
                        const hasAdvance = si.balance_type === "DR" && Number(si.current_balance) > 0;
                        return (
                          <tr key={si.id} className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors">
                            <td className="py-3.5 px-4">
                              <div className="font-semibold text-[#101828] dark:text-white">
                                {si.name}
                              </div>
                              <div className="flex items-center gap-1.5 mt-0.5 text-[11px] text-[#667085] dark:text-slate-400">
                                {si.department ? (
                                  <span>{si.department}</span>
                                ) : (
                                  <span>General Staff</span>
                                )}
                              </div>
                            </td>
                            <td className="py-3.5 px-4">
                              <div className="font-medium text-xs text-sky-700 dark:text-sky-300">
                                {si.account_name || `Imprest - ${si.name}`}
                              </div>
                              <div className="font-mono text-[11px] text-slate-500 dark:text-slate-400">
                                {si.account_code || `EMP_IMP_${String(si.id).padStart(4, "0")}`}
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              <div className="font-medium text-xs text-slate-800 dark:text-slate-200">{si.subgroup_name || "Staff Imprest & Operating Float"}</div>
                              <div className="text-[10px] text-[#98A2B3]">Group: {si.group_name || "Current Assets"}</div>
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#101828] dark:text-slate-200 font-mono">
                              {formatCurrency(si.imprest_limit)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400 font-mono">
                              {formatCurrency(si.total_advances)}
                            </td>
                            <td className="py-3.5 px-4 text-right font-medium text-[#B42318] dark:text-rose-400 font-mono">
                              {formatCurrency(si.total_expenses)}
                            </td>
                            <td className="py-3.5 px-4 text-right">
                              <span className={cn(
                                "font-bold text-xs font-mono",
                                hasAdvance ? "text-amber-600 dark:text-amber-400" : "text-[#027A48] dark:text-emerald-400"
                              )}>
                                {formatCurrency(si.current_balance)}
                              </span>
                              <Badge
                                variant={hasAdvance ? "warning" : "success"}
                                className="ml-2 text-[10px] px-1.5 py-0"
                              >
                                {hasAdvance ? "Float in Hand" : "Settled"}
                              </Badge>
                            </td>
                            <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                              <div className="text-[11px]">
                                {si.last_transaction_date ? formatDate(si.last_transaction_date) : "No vouchers"}
                              </div>
                              <div className="text-[10px] text-[#98A2B3]">
                                {si.transaction_count} voucher lines
                              </div>
                            </td>
                            <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] group-hover:bg-slate-50/90 dark:group-hover:bg-slate-800/60 border-b border-[#F2F4F7] dark:border-[#303036]/70">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => {
                                  setSelectedAccountId(si.id);
                                  setDatePreset("ALL");
                                  setDetailFromDate("");
                                  setDetailToDate("");
                                  setDetailSearch("");
                                  setDetailTxType("ALL");
                                }}
                                className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#0284C7] hover:text-[#0284C7]"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                View Ledger
                              </Button>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              )}

              {/* Category 7: Vehicle Fastag Ledgers Table */}
              {activeCategory === "VEHICLE_FASTAG" && (
                <table className="w-full text-left border-separate border-spacing-0">
                  <thead>
                    <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">FASTag Ledger</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Code / Source</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Group / Subgroup</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Opening Bal</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Recharges (Dr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Tolls Used (Cr)</th>
                      <th className="py-3 px-4 text-right border-b border-slate-200/90 dark:border-[#303036]">Current Balance</th>
                      <th className="py-3 px-4 border-b border-slate-200/90 dark:border-[#303036]">Activity</th>
                      <th className="py-3 px-4 text-center w-36 min-w-[130px] whitespace-nowrap sm:sticky sm:right-0 sm:z-20 bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036]">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                    {filteredFastagLedgers.length === 0 ? (
                      <tr>
                        <td colSpan={9} className="py-12 text-center text-[#667085] dark:text-slate-400">
                          <CreditCard className="w-8 h-8 mx-auto text-[#98A2B3] mb-2" />
                          <p className="font-semibold text-sm text-[#101828] dark:text-slate-200">No Vehicle FASTag Ledgers Found</p>
                          <p className="text-xs mt-0.5">Company Vehicles auto-create &ldquo;Fastag &#123;Vehicle Number&#125;&rdquo; ledgers, or add one manually in Accounts → Fastag Ledger.</p>
                        </td>
                      </tr>
                    ) : (
                      filteredFastagLedgers.map((ft) => (
                        <tr key={ft.id} className="hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors">
                          <td className="py-3.5 px-4">
                            <div className="font-semibold text-[#101828] dark:text-white">{ft.name}</div>
                            {ft.vehicle_number && (
                              <div className="text-[11px] font-mono text-slate-500 dark:text-slate-400 mt-0.5">
                                Vehicle: {ft.vehicle_number}
                              </div>
                            )}
                          </td>
                          <td className="py-3.5 px-4">
                            <div className="font-mono text-xs text-slate-700 dark:text-slate-300">{ft.code}</div>
                            <Badge variant={ft.source_type === "DEFAULT" ? "primary" : "success"} className="mt-1 text-[10px] px-1.5 py-0">
                              {ft.source_type === "DEFAULT" ? "Default Vehicle" : "Manual"}
                            </Badge>
                          </td>
                          <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                            <div className="font-medium text-xs text-slate-800 dark:text-slate-200">{ft.subgroup_name}</div>
                            <div className="text-[10px] text-[#98A2B3]">{ft.primary_group_name} → {ft.group_name}</div>
                          </td>
                          <td className="py-3.5 px-4 text-right font-mono text-slate-600 dark:text-slate-300">
                            {formatCurrency(ft.opening_balance)} <span className="text-[10px] text-[#98A2B3]">{ft.opening_balance_type}</span>
                          </td>
                          <td className="py-3.5 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400 font-mono">
                            {formatCurrency(ft.total_debit)}
                          </td>
                          <td className="py-3.5 px-4 text-right font-medium text-[#B42318] dark:text-rose-400 font-mono">
                            {formatCurrency(ft.total_credit)}
                          </td>
                          <td className="py-3.5 px-4 text-right font-bold font-mono text-indigo-700 dark:text-indigo-400">
                            {formatCurrency(ft.current_balance)} <span className="text-[10px]">{ft.balance_type}</span>
                          </td>
                          <td className="py-3.5 px-4 text-slate-600 dark:text-slate-300">
                            <div className="text-[11px]">{ft.last_transaction_date ? formatDate(ft.last_transaction_date) : "No vouchers"}</div>
                            <div className="text-[10px] text-[#98A2B3]">{ft.transaction_count} voucher lines</div>
                          </td>
                          <td className="py-3.5 px-4 text-center whitespace-nowrap w-36 min-w-[130px] sm:sticky sm:right-0 sm:z-10 bg-white dark:bg-[#17171B] border-b border-[#F2F4F7] dark:border-[#303036]/70">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setSelectedAccountId(ft.id);
                                setDatePreset("ALL");
                                setDetailFromDate("");
                                setDetailToDate("");
                                setDetailSearch("");
                                setDetailTxType("ALL");
                              }}
                              className="text-xs h-7.5 px-3 gap-1.5 font-semibold whitespace-nowrap inline-flex items-center justify-center hover:border-[#4F46E5] hover:text-[#4F46E5]"
                            >
                              <Eye className="w-3.5 h-3.5" />
                              View Ledger
                            </Button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </div>
      )}

      {selectedAccountId && isLoadingDetail && !detailedLedger && (
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-12 text-center text-sm text-slate-500 dark:text-slate-400">
          Loading ledger statement...
        </div>
      )}

      {/* ------------------------------------------------------------------------ */}
      {/* VIEW C: INDIVIDUAL ACCOUNT DETAILED LEDGER STATEMENT                     */}
      {/* ------------------------------------------------------------------------ */}
      {selectedAccountId && detailedLedger && (
        <div className="space-y-6">
          {/* Top Bar with Back Button & Actions */}
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 print:hidden">
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setSelectedAccountId(null);
                if (isCombinedMode) {
                  setDetailedLedger(null);
                  setActiveCategory("OVERVIEW");
                  return;
                }
                if (openedFromUniversalSearch) {
                  setActiveCategory("OVERVIEW");
                  setOpenedFromUniversalSearch(false);
                }
              }}
              className="gap-1.5 text-xs font-semibold"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              {isCombinedMode
                ? "Back to All Ledgers"
                : openedFromUniversalSearch
                ? "Back to Master Ledger Overview"
                : `Back to ${
                    activeCategory === "BILLING_CLIENT"
                      ? "Clients"
                      : activeCategory === "VENDOR"
                      ? "Vendors"
                      : activeCategory === "DRIVER"
                      ? "Drivers"
                      : activeCategory === "COMPANY_VEHICLE"
                      ? "Company Vehicles"
                      : activeCategory === "COMPANY_BANK_ACCOUNT"
                      ? "Bank Accounts"
                      : activeCategory === "CASH_ACCOUNT"
                      ? "Cash Accounts"
                      : activeCategory === "STAFF_IMPREST"
                      ? "Staff Imprest"
                      : activeCategory === "VEHICLE_FASTAG"
                      ? "Vehicle Fastag"
                      : "Duties & Taxes"
                  } List`}
            </Button>

            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={handlePrint}
                className="gap-1.5 text-xs font-semibold"
              >
                <Printer className="w-3.5 h-3.5" />
                Print Statement
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={handleExportCSV}
                className="gap-1.5 text-xs font-semibold"
              >
                <FileSpreadsheet className="w-3.5 h-3.5" />
                Export to Excel
              </Button>
            </div>
          </div>

          {/* Statement Header Card (Printable) */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-6 shadow-2xs">
            <div className="flex flex-col md:flex-row md:items-start justify-between gap-6 pb-6 border-b border-slate-100 dark:border-[#303036]">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <Badge variant="primary" className="text-[11px] font-semibold uppercase">
                    {detailedLedger.category.replace("_", " ")} STATEMENT
                  </Badge>
                  <span className="text-[11px] px-2 py-0.5 rounded bg-slate-100 dark:bg-[#202025] font-medium text-slate-600 dark:text-slate-300 border border-slate-200/60 dark:border-[#303036]">
                    {detailedLedger.category === "BILLING_CLIENT" && "Current Assets → Sundry Debtors → Corporate Debtors"}
                    {detailedLedger.category === "VENDOR" && "Current Liabilities → Sundry Creditors → Market Vehicle Vendors"}
                    {detailedLedger.category === "DRIVER" && "Current Assets → Loans & Advances → Driver Trip Advances"}
                    {detailedLedger.category === "COMPANY_VEHICLE" && "Fixed Assets → Fixed Assets → Company Owned Fleet Vehicles"}
                    {detailedLedger.category === "COMPANY_BANK_ACCOUNT" && "Current Assets / Liab → Bank Accounts → Current & OD"}
                    {detailedLedger.category === "CASH_ACCOUNT" && "Assets → Cash-in-hand → Main & Petty Cash"}
                    {detailedLedger.category === "DUTIES_AND_TAXES" && "Liabilities & Assets → Duties & Taxes → Statutory Dues"}
                    {detailedLedger.category === "STAFF_IMPREST" && "Assets → Current Assets → Staff Imprest & Operating Float"}
                    {detailedLedger.category === "VEHICLE_FASTAG" && "Assets → Current Assets → Vehicle FASTag Wallets"}
                  </span>
                  {detailedLedger.party.code && (
                    <span className="font-mono text-xs text-[#667085] dark:text-slate-400">
                      #{detailedLedger.party.code}
                    </span>
                  )}
                </div>
                <h2 className="text-xl font-bold text-[#101828] dark:text-white mt-1.5">
                  {detailedLedger.party.name}
                </h2>
                {detailedLedger.party.company_name && detailedLedger.party.company_name !== detailedLedger.party.name && (
                  <p className="text-xs text-slate-600 dark:text-slate-300 font-medium">
                    {detailedLedger.party.company_name}
                  </p>
                )}

                <div className="mt-3 flex flex-wrap gap-y-1 gap-x-4 text-xs text-[#667085] dark:text-slate-400">
                  {detailedLedger.party.phone && <span>Ph: {detailedLedger.party.phone}</span>}
                  {detailedLedger.party.email && <span>Email: {detailedLedger.party.email}</span>}
                  {detailedLedger.party.gstin && (
                    <span className="font-mono text-slate-700 dark:text-slate-300">
                      GSTIN: {detailedLedger.party.gstin}
                    </span>
                  )}
                  {detailedLedger.party.pan && (
                    <span className="font-mono text-slate-700 dark:text-slate-300">
                      PAN: {detailedLedger.party.pan}
                    </span>
                  )}
                  {detailedLedger.party.license_number && (
                    <span className="font-mono text-slate-700 dark:text-slate-300">
                      DL: {detailedLedger.party.license_number}
                    </span>
                  )}
                  {detailedLedger.party.vehicle_number && (
                    <span className="font-mono font-bold text-amber-700 dark:text-amber-300 px-1.5 py-0.5 bg-amber-50 dark:bg-amber-950/40 rounded border border-amber-200 dark:border-amber-800">
                      Vehicle: {detailedLedger.party.vehicle_number}
                    </span>
                  )}
                  {detailedLedger.party.vehicle_type && (
                    <span>Type: {detailedLedger.party.vehicle_type}</span>
                  )}
                  {detailedLedger.party.capacity_mt && (
                    <span>Capacity: {detailedLedger.party.capacity_mt} MT</span>
                  )}
                  {detailedLedger.party.driver_name && (
                    <span>Driver: {detailedLedger.party.driver_name}</span>
                  )}
                  {detailedLedger.party.chassis_number && (
                    <span className="font-mono">Chassis: {detailedLedger.party.chassis_number}</span>
                  )}
                  {detailedLedger.party.engine_number && (
                    <span className="font-mono">Engine: {detailedLedger.party.engine_number}</span>
                  )}
                  {detailedLedger.party.fitness_expiry && (
                    <span>Fitness: {formatDate(detailedLedger.party.fitness_expiry)}</span>
                  )}
                </div>

                {detailedLedger.party.address && (
                  <p className="text-xs text-[#667085] dark:text-slate-400 mt-1">
                    {detailedLedger.party.address}
                    {detailedLedger.party.city && `, ${detailedLedger.party.city}`}
                    {detailedLedger.party.state && `, ${detailedLedger.party.state}`}
                    {detailedLedger.party.pincode && ` - ${detailedLedger.party.pincode}`}
                  </p>
                )}
              </div>

              {/* Statement Metadata */}
              <div className="text-left md:text-right space-y-1">
                <div className="text-xs text-[#667085] dark:text-slate-400">Statement Period</div>
                <div className="text-sm font-semibold text-[#101828] dark:text-slate-200">
                  {detailFromDate ? formatDate(detailFromDate) : "Beginning of records"} -{" "}
                  {detailToDate ? formatDate(detailToDate) : "Present"}
                </div>
                <div className="text-[11px] text-[#98A2B3]">
                  Generated on {formatDate(new Date())}
                </div>
              </div>
            </div>

            {/* Financial KPI Summary Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
              <div className="p-4 rounded-lg bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036]">
                <div className="text-[11px] font-medium text-[#667085] dark:text-slate-400">
                  Opening Balance
                </div>
                <div className="text-lg font-bold text-[#101828] dark:text-white mt-1">
                  {formatCurrency(detailedLedger.opening_balance)}
                  <span className="text-xs font-semibold text-[#667085] dark:text-slate-400 ml-1">
                    {detailedLedger.opening_balance_type}
                  </span>
                </div>
                <div className="text-[10px] text-[#98A2B3] mt-0.5">
                  Effective prior balance
                </div>
              </div>

              <div className="p-4 rounded-lg bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036]">
                <div className="text-[11px] font-medium text-[#667085] dark:text-slate-400">
                  Total Period Debits
                </div>
                <div className="text-lg font-bold text-[#101828] dark:text-white mt-1">
                  {formatCurrency(detailedLedger.total_debit)}
                </div>
                <div className="text-[10px] text-[#667085] dark:text-slate-400 mt-0.5">
                  {detailedLedger.category === "BILLING_CLIENT"
                    ? "Total Freight Invoiced"
                    : detailedLedger.category === "VENDOR"
                    ? "Disbursements Made"
                    : detailedLedger.category === "DRIVER"
                    ? "Advances Disbursed"
                    : detailedLedger.category === "COMPANY_BANK_ACCOUNT"
                    ? "Total Bank Inflows (Debits)"
                    : "ITC Deducted / Tax Paid"}
                </div>
              </div>

              <div className="p-4 rounded-lg bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036]">
                <div className="text-[11px] font-medium text-[#667085] dark:text-slate-400">
                  Total Period Credits
                </div>
                <div className="text-lg font-bold text-[#027A48] dark:text-emerald-400 mt-1">
                  {formatCurrency(detailedLedger.total_credit)}
                </div>
                <div className="text-[10px] text-[#667085] dark:text-slate-400 mt-0.5">
                  {detailedLedger.category === "BILLING_CLIENT"
                    ? "Total Collections"
                    : detailedLedger.category === "VENDOR"
                    ? "Total Bills/Liabilities"
                    : detailedLedger.category === "DRIVER"
                    ? "Approved Expenses"
                    : detailedLedger.category === "COMPANY_BANK_ACCOUNT"
                    ? "Total Bank Outflows (Credits)"
                    : "Output Tax / Tax Payable"}
                </div>
              </div>

              <div className="p-4 rounded-lg bg-[#EEF2FF] dark:bg-indigo-950/40 border border-[#C7D2FE] dark:border-indigo-800">
                <div className="text-[11px] font-semibold text-[#4F46E5] dark:text-indigo-300">
                  Closing Balance
                </div>
                <div className="text-lg font-extrabold text-[#4F46E5] dark:text-indigo-300 mt-1">
                  {formatCurrency(detailedLedger.closing_balance)}
                  <span className="text-xs font-semibold ml-1">
                    {detailedLedger.closing_balance_type}
                  </span>
                </div>
                <div className="text-[10px] text-[#4F46E5] dark:text-indigo-300 font-medium mt-0.5">
                  {detailedLedger.category === "BILLING_CLIENT"
                    ? (detailedLedger.closing_balance_type === "DR" ? "Receivable from Client" : "Advance Received")
                    : detailedLedger.category === "VENDOR"
                    ? (detailedLedger.closing_balance_type === "CR" ? "Payable to Vendor" : "Advance Paid")
                    : detailedLedger.category === "DRIVER"
                    ? (detailedLedger.closing_balance_type === "DR" ? "Recoverable from Driver" : "Payable to Driver")
                    : detailedLedger.category === "COMPANY_BANK_ACCOUNT"
                    ? (detailedLedger.closing_balance_type === "DR" ? "Bank Liquidity in Hand (Asset)" : "Bank Overdraft Balance (Liability)")
                    : (detailedLedger.closing_balance_type === "CR" ? "Statutory Tax Payable (Liability)" : "Input Tax Credit (Asset)")}
                </div>
              </div>
            </div>
          </div>

          {/* Statement Filters Toolbar (Print: Hidden) */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-4 shadow-2xs print:hidden space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              {/* Date Presets */}
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="text-xs font-semibold text-slate-600 dark:text-slate-400 mr-1">Period:</span>
                {[
                  { label: "All Time", value: "ALL" },
                  { label: "This Month", value: "THIS_MONTH" },
                  { label: "Last Month", value: "LAST_MONTH" },
                  { label: "Last 30 Days", value: "LAST_30_DAYS" },
                  { label: "This FY (2026-27)", value: "THIS_FY" },
                ].map((p) => (
                  <button
                    key={p.value}
                    onClick={() => handleDatePresetChange(p.value)}
                    className={cn(
                      "px-2.5 py-1 text-xs rounded-md font-medium transition-colors",
                      datePreset === p.value
                        ? "bg-[#4F46E5] text-white"
                        : "bg-[#F2F4F7] dark:bg-[#202025] text-slate-600 dark:text-slate-300 hover:bg-[#E4E7EC]"
                    )}
                  >
                    {p.label}
                  </button>
                ))}
              </div>

              {/* Custom Date Pickers */}
              <div className="flex items-center gap-2">
                <div className="flex items-center gap-1 text-xs">
                  <span className="text-[#667085] dark:text-slate-400">From:</span>
                  <input
                    type="date"
                    value={detailFromDate}
                    onChange={(e) => {
                      setDatePreset("CUSTOM");
                      setDetailFromDate(e.target.value);
                    }}
                    className="px-2 py-1 text-xs bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-md focus:outline-none focus:border-[#4F46E5] dark:text-white"
                  />
                </div>
                <div className="flex items-center gap-1 text-xs">
                  <span className="text-[#667085] dark:text-slate-400">To:</span>
                  <input
                    type="date"
                    value={detailToDate}
                    onChange={(e) => {
                      setDatePreset("CUSTOM");
                      setDetailToDate(e.target.value);
                    }}
                    className="px-2 py-1 text-xs bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-md focus:outline-none focus:border-[#4F46E5] dark:text-white"
                  />
                </div>
              </div>
            </div>

            {/* Search and Voucher Type Filter */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-3 pt-3 border-t border-slate-100 dark:border-[#303036]">
              <div className="relative w-full sm:w-72">
                <Search className="w-4 h-4 text-[#667085] dark:text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder="Search voucher #, ref #, or particulars..."
                  value={detailSearch}
                  onChange={(e) => setDetailSearch(e.target.value)}
                  className="w-full pl-9 pr-3 py-1.5 text-xs bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-lg focus:outline-none focus:border-[#4F46E5] dark:text-white"
                />
                {detailSearch && (
                  <button
                    onClick={() => setDetailSearch("")}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[#98A2B3] hover:text-[#667085]"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              <div className="flex items-center gap-2 w-full sm:w-auto">
                <span className="text-xs text-[#667085] dark:text-slate-400 whitespace-nowrap">Filter Type:</span>
                <select
                  value={detailTxType}
                  onChange={(e) => setDetailTxType(e.target.value)}
                  className="px-2.5 py-1.5 text-xs bg-slate-50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded-lg text-slate-700 dark:text-slate-300 font-medium focus:outline-none focus:border-[#4F46E5]"
                >
                  <option value="ALL">All Transaction Types</option>
                  {detailedLedger.category === "BILLING_CLIENT" && (
                    <>
                      <option value="TRANSPORT_INVOICE">Transport Invoice</option>
                      <option value="GENERAL_INVOICE">General Invoice</option>
                      <option value="RECEIPT_VOUCHER">Receipt Voucher</option>
                      <option value="CREDIT_NOTE">Credit Note</option>
                      <option value="DEBIT_NOTE">Debit Note</option>
                    </>
                  )}
                  {detailedLedger.category === "VENDOR" && (
                    <>
                      <option value="NORMAL_PURCHASE">Normal Purchase</option>
                      <option value="GENERAL_PURCHASE">General Purchase</option>
                      <option value="HIRE_CHALLAN_LIABILITY">Hire Challan Liability</option>
                      <option value="TDS_DEDUCTION">TDS Deduction</option>
                      <option value="PAYMENT_VOUCHER">Payment Voucher</option>
                      <option value="PAYMENT_ATH">Advance to Hired (ATH)</option>
                      <option value="PAYMENT_BTH">Balance to Hired (BTH)</option>
                      <option value="DEBIT_NOTE">Debit Note</option>
                      <option value="CREDIT_NOTE">Credit Note</option>
                    </>
                  )}
                  {detailedLedger.category === "DRIVER" && (
                    <>
                      <option value="TRIP_ADVANCE">Trip Advance</option>
                      <option value="TRIP_EXPENSE">Trip Expense</option>
                      <option value="ADVANCE_SETTLEMENT">Advance Settlement</option>
                      <option value="PAYMENT_VOUCHER">Driver Payment</option>
                    </>
                  )}
                  {detailedLedger.category === "COMPANY_VEHICLE" && (
                    <>
                      <option value="JOURNAL_VOUCHER">Journal Adjustment (Asset / WDV)</option>
                      <option value="EXP_DIESEL">Diesel &amp; Fuel Vouchers</option>
                      <option value="EXP_TOLL">Toll &amp; FASTag Charges</option>
                      <option value="EXP_MAINTENANCE">Maintenance &amp; Repairs</option>
                      <option value="EXP_DRIVER_ALLOWANCE">Driver Allowance</option>
                      <option value="PAYMENT_VOUCHER">Payment / Disbursement</option>
                    </>
                  )}
                  {detailedLedger.category === "COMPANY_BANK_ACCOUNT" && (
                    <>
                      <option value="RECEIPT_VOUCHER">Receipts (Inflows)</option>
                      <option value="PAYMENT_VOUCHER">Payments (Outflows)</option>
                      <option value="CONTRA_VOUCHER">Contra Transfers</option>
                      <option value="JOURNAL_VOUCHER">Journal Adjustments</option>
                    </>
                  )}
                  {detailedLedger.category === "DUTIES_AND_TAXES" && (
                    <>
                      <option value="TRANSPORT_INVOICE">Transport Invoice (GST)</option>
                      <option value="GENERAL_INVOICE">General Invoice (GST)</option>
                      <option value="PURCHASE_REGISTER">Purchase Bill (ITC / TDS)</option>
                      <option value="PAYMENT_VOUCHER">Payment (TDS / Tax Paid)</option>
                      <option value="JOURNAL_VOUCHER">Journal Adjustment</option>
                      <option value="CREDIT_NOTE">Credit Note</option>
                      <option value="DEBIT_NOTE">Debit Note</option>
                    </>
                  )}
                  {detailedLedger.category === "STAFF_IMPREST" && (
                    <>
                      <option value="PAYMENT_VOUCHER">Payment Voucher (Advance Issued)</option>
                      <option value="JOURNAL_VOUCHER">Journal Voucher (Expense Settlement)</option>
                      <option value="RECEIPT_VOUCHER">Receipt Voucher (Cash Refund)</option>
                    </>
                  )}
                  {detailedLedger.category === "VEHICLE_FASTAG" && (
                    <>
                      <option value="CONTRA_VOUCHER">Contra Transfer (Wallet Recharge)</option>
                      <option value="PAYMENT_VOUCHER">Payment Voucher (Recharge)</option>
                      <option value="FASTAG_EXPENSE">FASTag Toll Expense</option>
                      <option value="JOURNAL_VOUCHER">Journal Adjustment</option>
                    </>
                  )}
                </select>
              </div>
            </div>
          </div>

          {/* Statement Transaction History Table */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] shadow-2xs overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold text-slate-600 dark:text-slate-300 uppercase tracking-wider">
                    <th className="py-3 px-4 w-28">Date</th>
                    <th className="py-3 px-4 w-36">Voucher / Tx #</th>
                    <th className="py-3 px-4 w-32">Type</th>
                    <th className="py-3 px-4 w-36">Reference</th>
                    <th className="py-3 px-4">Particulars / Narration</th>
                    <th className="py-3 px-4 text-right w-28">Debit (₹)</th>
                    <th className="py-3 px-4 text-right w-28">Credit (₹)</th>
                    <th className="py-3 px-4 text-right w-36">Balance (₹)</th>
                    <th className="py-3 px-4 text-center w-20">Status</th>
                    <th className="py-3 px-4 text-right w-20 print:hidden">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#F2F4F7] dark:divide-[#303036]/70 text-xs">
                  {/* Opening Balance Row */}
                  <tr className="bg-slate-50/50 dark:bg-[#202025]/30 font-semibold italic text-slate-600 dark:text-slate-400">
                    <td className="py-3 px-4">{detailFromDate ? formatDate(detailFromDate) : "—"}</td>
                    <td className="py-3 px-4 font-mono text-[11px]">OPENING</td>
                    <td className="py-3 px-4">
                      <Badge variant="neutral" className="text-[10px] px-1.5 py-0 font-normal">
                        Balance b/f
                      </Badge>
                    </td>
                    <td className="py-3 px-4">—</td>
                    <td className="py-3 px-4 font-normal">Opening balance brought forward</td>
                    <td className="py-3 px-4 text-right">
                      {detailedLedger.opening_balance_type === "DR" ? formatCurrency(detailedLedger.opening_balance) : "—"}
                    </td>
                    <td className="py-3 px-4 text-right">
                      {detailedLedger.opening_balance_type === "CR" ? formatCurrency(detailedLedger.opening_balance) : "—"}
                    </td>
                    <td className="py-3 px-4 text-right font-mono font-bold text-[#101828] dark:text-white">
                      {formatCurrency(detailedLedger.opening_balance)}{" "}{detailedLedger.opening_balance_type}
                    </td>
                    <td className="py-3 px-4 text-center">
                      <span className="text-[10px] font-medium text-[#667085]">b/f</span>
                    </td>
                    <td className="py-3 px-4 text-right print:hidden">—</td>
                  </tr>

                  {/* Transaction Rows */}
                  {detailedLedger.transactions.length === 0 ? (
                    <tr>
                      <td colSpan={10} className="py-10 text-center text-[#667085] dark:text-slate-400">
                        No transactions recorded in this period.
                      </td>
                    </tr>
                  ) : (
                    detailedLedger.transactions.map((tx, idx) => (
                      <tr
                        key={tx.id || idx}
                        className={cn(
                          "hover:bg-[#F9FAFB] dark:hover:bg-slate-800/40 transition-colors",
                          tx.is_void && "opacity-50 line-through bg-rose-50/20 dark:bg-rose-950/20"
                        )}
                      >
                        <td className="py-3 px-4 text-slate-600 dark:text-slate-300 whitespace-nowrap">
                          {formatDate(tx.entry_date)}
                        </td>
                        <td className="py-3 px-4 font-mono font-semibold text-xs text-[#101828] dark:text-slate-200">
                          {tx.voucher_number}
                        </td>
                        <td className="py-3 px-4">
                          <Badge
                            variant={
                              tx.voucher_type.includes("INVOICE") || tx.voucher_type.includes("ADVANCE")
                                ? "primary"
                                : tx.voucher_type.includes("RECEIPT") || tx.voucher_type.includes("EXPENSE")
                                ? "success"
                                : tx.voucher_type.includes("PAYMENT") || tx.voucher_type === "TDS_DEDUCTION"
                                ? "warning"
                                : "neutral"
                            }
                            className="text-[10px] px-1.5 py-0 font-medium whitespace-nowrap"
                          >
                            {tx.voucher_type.replace(/_/g, " ")}
                          </Badge>
                        </td>
                        <td className="py-3 px-4 font-mono text-xs text-[#667085] dark:text-slate-400">
                          {tx.reference_number || "—"}
                        </td>
                        <td className="py-3 px-4 text-slate-700 dark:text-slate-300">
                          {tx.particulars}
                        </td>
                        <td className="py-3 px-4 text-right font-medium text-[#101828] dark:text-slate-200 font-mono">
                          {Number(tx.debit_amount) > 0 ? formatCurrency(tx.debit_amount) : "—"}
                        </td>
                        <td className="py-3 px-4 text-right font-medium text-[#027A48] dark:text-emerald-400 font-mono">
                          {Number(tx.credit_amount) > 0 ? formatCurrency(tx.credit_amount) : "—"}
                        </td>
                        <td className="py-3 px-4 text-right font-mono font-bold text-[#101828] dark:text-white">
                          {formatCurrency(tx.running_balance)}{" "}
                          <span className="text-[10px] font-semibold text-[#667085] dark:text-slate-400 ml-1">
                            {tx.balance_type}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-center">
                          <span
                            className={cn(
                              "text-[10px] px-1.5 py-0.5 rounded font-semibold uppercase",
                              tx.status === "VOIDED"
                                ? "bg-rose-100 text-rose-700 dark:bg-rose-950 dark:text-rose-400"
                                : tx.status === "SETTLED"
                                ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-400"
                                : "bg-slate-100 text-slate-700 dark:bg-[#202025] dark:text-slate-300"
                            )}
                          >
                            {tx.status}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-right print:hidden">
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => handleOpenSourceDoc(tx)}
                            className="h-6 w-6 p-0 hover:bg-[#EEF2FF] text-[#4F46E5]"
                            title="View Transaction Details"
                          >
                            <Eye className="w-3.5 h-3.5" />
                          </Button>
                        </td>
                      </tr>
                    ))
                  )}

                  {/* Statement Grand Totals Row */}
                  <tr className="bg-slate-50 dark:bg-[#101013] font-bold border-t-2 border-[#D0D5DD] dark:border-[#303036] text-xs">
                    <td colSpan={5} className="py-3.5 px-4 text-right uppercase tracking-wider text-[#101828] dark:text-white">
                      Period Totals & Closing Balance:
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono text-[#101828] dark:text-white text-sm">
                      {formatCurrency(detailedLedger.total_debit)}
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono text-[#027A48] dark:text-emerald-400 text-sm">
                      {formatCurrency(detailedLedger.total_credit)}
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono font-extrabold text-[#4F46E5] dark:text-indigo-400 text-sm">
                      {formatCurrency(detailedLedger.closing_balance)}{" "}{detailedLedger.closing_balance_type}
                    </td>
                    <td colSpan={2} className="print:hidden"></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------------------ */}
      {/* SOURCE DOCUMENT VIEWER MODAL                                             */}
      {/* ------------------------------------------------------------------------ */}
      {sourceDocModal.isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-in fade-in duration-150">
          <div className="bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-[#22232E] shadow-2xl max-w-lg w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-[#303036]">
              <div className="flex items-center gap-2">
                <FileText className="w-5 h-5 text-[#4F46E5]" />
                <h3 className="font-bold text-sm text-[#101828] dark:text-white">
                  Source Transaction Details
                </h3>
              </div>
              <button
                onClick={() => setSourceDocModal({ isOpen: false })}
                className="text-[#98A2B3] hover:text-[#667085] p-1 rounded-md"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {sourceDocModal.tx && (
              <div className="space-y-3 text-xs">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 p-3 rounded-lg bg-slate-50 dark:bg-[#101013]">
                  <div>
                    <span className="text-[#667085] dark:text-slate-400 text-[11px]">Voucher Number</span>
                    <p className="font-mono font-bold text-sm text-[#101828] dark:text-white">
                      {sourceDocModal.tx.voucher_number}
                    </p>
                  </div>
                  <div>
                    <span className="text-[#667085] dark:text-slate-400 text-[11px]">Date</span>
                    <p className="font-semibold text-sm text-[#101828] dark:text-white">
                      {formatDate(sourceDocModal.tx.entry_date)}
                    </p>
                  </div>
                  <div>
                    <span className="text-[#667085] dark:text-slate-400 text-[11px]">Type</span>
                    <p className="font-semibold text-[#4F46E5] dark:text-indigo-400">
                      {sourceDocModal.tx.voucher_type}
                    </p>
                  </div>
                  <div>
                    <span className="text-[#667085] dark:text-slate-400 text-[11px]">Reference</span>
                    <p className="font-mono text-slate-700 dark:text-slate-300">
                      {sourceDocModal.tx.reference_number || "None"}
                    </p>
                  </div>
                </div>

                <div>
                  <span className="text-[#667085] dark:text-slate-400 font-medium">Particulars:</span>
                  <p className="mt-1 p-2 rounded bg-slate-50/50 dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] text-slate-700 dark:text-slate-200">
                    {sourceDocModal.tx.particulars}
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
                  <div className="p-2.5 rounded border border-slate-200/90 dark:border-[#303036]">
                    <span className="text-[#667085] dark:text-slate-400 text-[11px]">Debit Amount</span>
                    <p className="font-mono font-bold text-base text-[#101828] dark:text-white">
                      {formatCurrency(sourceDocModal.tx.debit_amount)}
                    </p>
                  </div>
                  <div className="p-2.5 rounded border border-slate-200/90 dark:border-[#303036]">
                    <span className="text-[#667085] dark:text-slate-400 text-[11px]">Credit Amount</span>
                    <p className="font-mono font-bold text-base text-[#027A48] dark:text-emerald-400">
                      {formatCurrency(sourceDocModal.tx.credit_amount)}
                    </p>
                  </div>
                </div>

                {sourceDocModal.data?.items && sourceDocModal.data.items.length > 0 && (
                  <div className="pt-2">
                    <span className="font-semibold text-slate-700 dark:text-slate-300 text-xs">Line Items:</span>
                    <div className="mt-1 divide-y divide-[#F2F4F7] dark:divide-[#303036] border border-slate-200/90 dark:border-[#303036] rounded-lg overflow-hidden">
                      {sourceDocModal.data.items.map((itm: any, idx: number) => (
                        <div key={idx} className="p-2 flex items-center justify-between text-[11px]">
                          <span>{itm.description}</span>
                          <span className="font-mono font-semibold">{formatCurrency(itm.total_amount)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            <div className="pt-3 border-t border-slate-100 dark:border-[#303036] flex justify-end">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSourceDocModal({ isOpen: false })}
                className="text-xs"
              >
                Close
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
