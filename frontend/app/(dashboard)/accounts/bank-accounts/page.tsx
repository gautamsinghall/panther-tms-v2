"use client";

import React, { useState, useEffect, useMemo } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  Landmark,
  Plus,
  Search,
  Filter,
  CheckCircle2,
  XCircle,
  Eye,
  EyeOff,
  Star,
  Edit,
  Trash2,
  RefreshCw,
  Building2,
  Check,
  ChevronDown,
  ChevronUp,
  CreditCard,
  BookOpen,
  ArrowRight,
  ShieldAlert,
  HelpCircle,
  AlertCircle,
  ExternalLink,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Button } from "@/components/ui/button";
import { Badge, StatusBadge } from "@/components/ui/badge";
import { KpiCard } from "@/components/ui/kpi-card";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice } from "@/lib/auth";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { toast } from "@/lib/toast";
import {
  TableShell,
  StatusTabs,
  IdentityCell,
  PartyCell,
  MoneyCell,
  StatusNextCell,
  SectionBar,
  PtColumnDef,
} from "@/components/panther-table";
import { formatPtMoney, toTitleCase } from "@/lib/panther-format";
import { RowAction } from "@/types/table";

const INDIAN_BANKS = [
  "State Bank of India",
  "HDFC Bank",
  "ICICI Bank",
  "Axis Bank",
  "Punjab National Bank",
  "Bank of Baroda",
  "Kotak Mahindra Bank",
  "Canara Bank",
  "Union Bank of India",
  "IndusInd Bank",
  "Yes Bank",
  "IDBI Bank",
  "Federal Bank",
  "Bank of India",
  "Central Bank of India",
  "Indian Bank",
  "UCO Bank",
  "Indian Overseas Bank",
  "Punjab & Sind Bank",
  "Bank of Maharashtra",
  "Standard Chartered Bank",
  "Other",
];

interface Branch {
  id: number;
  code: string;
  name: string;
  city?: string;
  state?: string;
}

interface CompanyBankAccount {
  id: number;
  bank_name: string;
  custom_bank_name?: string | null;
  account_holder_name: string;
  account_number: string;
  account_number_masked: string;
  account_type: "CURRENT" | "SAVINGS" | "OVERDRAFT" | "CASH_CREDIT" | "OTHER";
  ifsc_code: string;
  branch_name?: string | null;
  branch_address?: string | null;
  micr_code?: string | null;
  upi_id?: string | null;
  currency: string;
  issuing_office_id: number;
  issuing_office_code?: string | null;
  issuing_office_name?: string | null;
  issuing_office_city?: string | null;
  is_default: boolean;
  account_id?: number | null;
  ledger_name?: string | null;
  ledger_group?: string | null;
  opening_balance: string | number;
  opening_balance_date?: string | null;
  opening_balance_type: "DR" | "CR";
  reconciliation_start_date?: string | null;
  is_active: boolean;
  current_balance: string | number;
  balance_type: "DR" | "CR" | "NIL";
  created_at?: string;
  updated_at?: string;
}

export default function CompanyBankAccountsPage() {
  const router = useRouter();

  // Data states
  const [accounts, setAccounts] = useState<CompanyBankAccount[]>([]);
  const [branches, setBranches] = useState<Branch[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Filters
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedOfficeFilter, setSelectedOfficeFilter] = useState<string>("ALL");
  const [selectedTypeFilter, setSelectedTypeFilter] = useState<string>("ALL");
  const [selectedStatusFilter, setSelectedStatusFilter] = useState<string>("ALL");

  // Unmask state map { [accountId]: boolean }
  const [unmaskedAccounts, setUnmaskedAccounts] = useState<Record<number, boolean>>({});

  // Drawer / Form state
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [editingAccount, setEditingAccount] = useState<CompanyBankAccount | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isVerifyingIFSC, setIsVerifyingIFSC] = useState(false);
  const [showAdvancedDetails, setShowAdvancedDetails] = useState(false);

  // Form Fields
  const [formBankName, setFormBankName] = useState(INDIAN_BANKS[0]);
  const [formCustomBankName, setFormCustomBankName] = useState("");
  const [formAccountHolder, setFormAccountHolder] = useState("");
  const [formAccountNumber, setFormAccountNumber] = useState("");
  const [formConfirmAccountNumber, setFormConfirmAccountNumber] = useState("");
  const [formAccountType, setFormAccountType] = useState<"CURRENT" | "SAVINGS" | "OVERDRAFT" | "CASH_CREDIT" | "OTHER">("CURRENT");
  const [formIFSC, setFormIFSC] = useState("");
  const [formBranchName, setFormBranchName] = useState("");
  const [formBranchAddress, setFormBranchAddress] = useState("");
  const [formMICR, setFormMICR] = useState("");
  const [formUPI, setFormUPI] = useState("");
  const [formCurrency, setFormCurrency] = useState("INR");
  const [formOfficeId, setFormOfficeId] = useState<number | "">("");
  const [formIsDefault, setFormIsDefault] = useState(false);
  const [formLedgerName, setFormLedgerName] = useState("");
  const [formLedgerGroup, setFormLedgerGroup] = useState("Bank Accounts");
  const [formOpeningBalance, setFormOpeningBalance] = useState("0.00");
  const [formOpeningDate, setFormOpeningDate] = useState(new Date().toISOString().split("T")[0]);
  const [formOpeningType, setFormOpeningType] = useState<"DR" | "CR">("DR");
  const [formReconciliationDate, setFormReconciliationDate] = useState("");
  const [formIsActive, setFormIsActive] = useState(true);

  // Confirmation dialogs
  const [deleteDialog, setDeleteDialog] = useState<{
    isOpen: boolean;
    account?: CompanyBankAccount;
    isDeleting?: boolean;
  }>({ isOpen: false });

  // ---------------------------------------------------------------------------
  // Load Initial Data
  // ---------------------------------------------------------------------------
  const fetchData = async () => {
    try {
      setIsLoading(true);
      const [accRes, branchRes] = await Promise.all([
        apiClient<CompanyBankAccount[]>("/api/v1/accounts/bank-accounts").catch(() => []),
        apiClient<Branch[]>("/api/v1/profile/branches").catch(() => []),
      ]);
      setAccounts(accRes || []);
      setBranches(branchRes || []);
      if (!formOfficeId && branchRes && branchRes.length > 0) {
        const active = getActiveOffice();
        const activeId = active?.id && active.id > 0 && branchRes.some((b) => b.id === active.id)
          ? active.id
          : branchRes[0].id;
        setFormOfficeId(activeId);
      }
    } catch (err: any) {
      console.error("Failed to load bank accounts:", err);
      toast.error("Failed to load bank accounts.");
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  // Update default Ledger Group & Type when Account Type changes
  useEffect(() => {
    if (formAccountType === "OVERDRAFT") {
      setFormLedgerGroup("Bank OD A/c");
      setFormOpeningType("CR");
    } else if (formAccountType === "CASH_CREDIT") {
      setFormLedgerGroup("Bank OCC A/c");
      setFormOpeningType("CR");
    } else {
      setFormLedgerGroup("Bank Accounts");
      setFormOpeningType("DR");
    }
  }, [formAccountType]);

  // Auto-suggest Ledger Name if not modified manually
  useEffect(() => {
    if (!editingAccount) {
      const bankDisplay = formBankName === "Other" ? (formCustomBankName || "Bank") : formBankName;
      const office = branches.find((b) => b.id === Number(formOfficeId));
      const officeDisplay = office ? office.name : "";
      if (bankDisplay && officeDisplay) {
        setFormLedgerName(`${bankDisplay} - ${officeDisplay}`);
      } else if (bankDisplay) {
        setFormLedgerName(`${bankDisplay} A/c`);
      }
    }
  }, [formBankName, formCustomBankName, formOfficeId, branches, editingAccount]);

  // ---------------------------------------------------------------------------
  // IFSC Lookup
  // ---------------------------------------------------------------------------
  const handleVerifyIFSC = async () => {
    const cleanIFSC = formIFSC.trim().toUpperCase();
    if (!cleanIFSC || cleanIFSC.length !== 11) {
      toast.error("Please enter a valid 11-character IFSC code.");
      return;
    }
    setIsVerifyingIFSC(true);
    try {
      const res = await apiClient<{
        ifsc: string;
        bank: string;
        branch: string;
        address: string;
        city: string;
        state: string;
        micr?: string;
      }>(`/api/v1/accounts/bank-accounts/ifsc/${cleanIFSC}`);

      if (res && res.bank) {
        // Match bank name or set custom
        const matchedBank = INDIAN_BANKS.find(
          (b) => b.toLowerCase() === res.bank.toLowerCase() || res.bank.toLowerCase().includes(b.toLowerCase())
        );
        if (matchedBank) {
          setFormBankName(matchedBank);
        } else {
          setFormBankName("Other");
          setFormCustomBankName(res.bank);
        }
        if (res.branch) setFormBranchName(res.branch);
        if (res.address) setFormBranchAddress(res.address);
        if (res.micr) setFormMICR(res.micr);
        toast.success(`Verified: ${res.bank} (${res.branch})`);
      }
    } catch (err: any) {
      toast.error(err.message || "IFSC lookup failed. Please enter branch details manually.");
    } finally {
      setIsVerifyingIFSC(false);
    }
  };

  // ---------------------------------------------------------------------------
  // Open Add / Edit Drawer
  // ---------------------------------------------------------------------------
  const handleOpenAdd = () => {
    setEditingAccount(null);
    setFormBankName(INDIAN_BANKS[0]);
    setFormCustomBankName("");
    setFormAccountHolder("");
    setFormAccountNumber("");
    setFormConfirmAccountNumber("");
    setFormAccountType("CURRENT");
    setFormIFSC("");
    setFormBranchName("");
    setFormBranchAddress("");
    setFormMICR("");
    setFormUPI("");
    setFormCurrency("INR");
    const active = getActiveOffice();
    const defaultOfficeId = active?.id && active.id > 0 && branches.some((b) => b.id === active.id)
      ? active.id
      : (branches.length > 0 ? branches[0].id : "");
    setFormOfficeId(defaultOfficeId);
    setFormIsDefault(false);
    setFormLedgerName("");
    setFormLedgerGroup("Bank Accounts");
    setFormOpeningBalance("0.00");
    setFormOpeningDate(new Date().toISOString().split("T")[0]);
    setFormOpeningType("DR");
    setFormReconciliationDate("");
    setFormIsActive(true);
    setShowAdvancedDetails(false);
    setIsDrawerOpen(true);
  };

  const handleOpenEdit = (acc: CompanyBankAccount) => {
    setEditingAccount(acc);
    setFormBankName(INDIAN_BANKS.includes(acc.bank_name) ? acc.bank_name : "Other");
    setFormCustomBankName(acc.custom_bank_name || (!INDIAN_BANKS.includes(acc.bank_name) ? acc.bank_name : ""));
    setFormAccountHolder(acc.account_holder_name);
    setFormAccountNumber(acc.account_number);
    setFormConfirmAccountNumber(acc.account_number);
    setFormAccountType(acc.account_type);
    setFormIFSC(acc.ifsc_code);
    setFormBranchName(acc.branch_name || "");
    setFormBranchAddress(acc.branch_address || "");
    setFormMICR(acc.micr_code || "");
    setFormUPI(acc.upi_id || "");
    setFormCurrency(acc.currency || "INR");
    setFormOfficeId(acc.issuing_office_id);
    setFormIsDefault(acc.is_default);
    setFormLedgerName(acc.ledger_name || "");
    setFormLedgerGroup(acc.ledger_group || "Bank Accounts");
    setFormOpeningBalance(String(acc.opening_balance || "0.00"));
    setFormOpeningDate(acc.opening_balance_date || new Date().toISOString().split("T")[0]);
    setFormOpeningType(acc.opening_balance_type || "DR");
    setFormReconciliationDate(acc.reconciliation_start_date || "");
    setFormIsActive(acc.is_active);
    setShowAdvancedDetails(true);
    setIsDrawerOpen(true);
  };

  // ---------------------------------------------------------------------------
  // Save Bank Account (Create / Update)
  // ---------------------------------------------------------------------------
  const handleSaveAccount = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formAccountHolder.trim()) {
      toast.error("Account Holder Name is required.");
      return;
    }
    if (!formAccountNumber.trim()) {
      toast.error("Account Number is required.");
      return;
    }
    if (!editingAccount && formAccountNumber.trim() !== formConfirmAccountNumber.trim()) {
      toast.error("Account numbers do not match.");
      return;
    }
    if (!formIFSC.trim() || formIFSC.trim().length !== 11) {
      toast.error("Please enter a valid 11-digit IFSC code.");
      return;
    }
    if (!formOfficeId) {
      toast.error("Please select an Issuing Office.");
      return;
    }

    const payload: any = {
      bank_name: formBankName === "Other" ? (formCustomBankName.trim() || "Other Bank") : formBankName,
      custom_bank_name: formBankName === "Other" ? formCustomBankName.trim() : null,
      account_holder_name: formAccountHolder.trim(),
      account_number: formAccountNumber.trim(),
      account_type: formAccountType,
      ifsc_code: formIFSC.trim().toUpperCase(),
      branch_name: formBranchName.trim() || null,
      branch_address: formBranchAddress.trim() || null,
      micr_code: formMICR.trim() || null,
      upi_id: formUPI.trim() || null,
      currency: formCurrency || "INR",
      issuing_office_id: Number(formOfficeId),
      is_default: formIsDefault,
      ledger_name: formLedgerName.trim() || null,
      ledger_group: formLedgerGroup || null,
      opening_balance: parseFloat(formOpeningBalance) || 0,
      opening_balance_date: formOpeningDate || null,
      opening_balance_type: formOpeningType,
      reconciliation_start_date: formReconciliationDate || null,
      is_active: formIsActive,
    };

    setIsSubmitting(true);
    try {
      if (editingAccount) {
        await apiClient(`/api/v1/accounts/bank-accounts/${editingAccount.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success("Company bank account updated successfully.");
      } else {
        await apiClient("/api/v1/accounts/bank-accounts", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success("Company bank account created successfully.");
      }
      setIsDrawerOpen(false);
      fetchData();
    } catch (err: any) {
      console.error("Save account failed:", err);
      toast.error(err.message || "Failed to save bank account.");
    } finally {
      setIsSubmitting(false);
    }
  };

  // ---------------------------------------------------------------------------
  // Action Handlers
  // ---------------------------------------------------------------------------
  const handleToggleStatus = async (acc: CompanyBankAccount) => {
    setAccounts((prev) => prev.map((a) => (String(a.id) === String(acc.id) ? { ...a, is_active: !a.is_active } : a)));
    try {
      const res = await apiClient(`/api/v1/accounts/bank-accounts/${acc.id}/toggle-status`, {
        method: "PATCH",
      });
      if (res && typeof res === "object") {
        setAccounts((prev) => prev.map((a) => (String(a.id) === String(acc.id) ? { ...a, ...res } : a)));
      }
      toast.success(acc.is_active ? "Bank account deactivated." : "Bank account activated.");
    } catch (err: any) {
      setAccounts((prev) => prev.map((a) => (String(a.id) === String(acc.id) ? { ...a, is_active: acc.is_active } : a)));
      toast.error(err.message || "Failed to update account status.");
    }
  };

  const handleSetDefault = async (acc: CompanyBankAccount) => {
    try {
      await apiClient(`/api/v1/accounts/bank-accounts/${acc.id}/set-default`, {
        method: "PATCH",
      });
      toast.success(`Set as default bank account for ${acc.issuing_office_name || "Office"}.`);
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to set default account.");
    }
  };

  const handleDelete = async () => {
    if (!deleteDialog.account) return;
    setDeleteDialog((prev) => ({ ...prev, isDeleting: true }));
    try {
      await apiClient(`/api/v1/accounts/bank-accounts/${deleteDialog.account.id}`, {
        method: "DELETE",
      });
      toast.success("Bank account removed successfully.");
      setDeleteDialog({ isOpen: false });
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Cannot delete account with existing transactions.");
      setDeleteDialog((prev) => ({ ...prev, isDeleting: false }));
    }
  };

  // ---------------------------------------------------------------------------
  // Filtered Data
  // ---------------------------------------------------------------------------
  const filteredAccounts = useMemo(() => {
    return accounts.filter((acc) => {
      // Search filter
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchesBank = acc.bank_name.toLowerCase().trim().startsWith((q).trim());
        const matchesHolder = acc.account_holder_name.toLowerCase().trim().startsWith((q).trim());
        const matchesNumber = (acc.account_number || "").trim().startsWith((q).trim());
        const matchesMasked = (acc.account_number_masked || "").trim().startsWith((q).trim());
        const matchesIFSC = acc.ifsc_code.toLowerCase().trim().startsWith((q).trim());
        const matchesBranch = (acc.branch_name || "").toLowerCase().trim().startsWith((q).trim());
        const matchesOffice = (acc.issuing_office_name || "").toLowerCase().trim().startsWith((q).trim());
        if (!matchesBank && !matchesHolder && !matchesNumber && !matchesMasked && !matchesIFSC && !matchesBranch && !matchesOffice) {
          return false;
        }
      }

      // Office filter
      if (selectedOfficeFilter !== "ALL") {
        if (acc.issuing_office_id !== Number(selectedOfficeFilter)) return false;
      }

      // Type filter
      if (selectedTypeFilter !== "ALL") {
        if (acc.account_type !== selectedTypeFilter) return false;
      }

      // Status filter
      if (selectedStatusFilter !== "ALL") {
        const isActive = selectedStatusFilter === "ACTIVE";
        if (acc.is_active !== isActive) return false;
      }

      return true;
    });
  }, [accounts, searchQuery, selectedOfficeFilter, selectedTypeFilter, selectedStatusFilter]);

  // ---------------------------------------------------------------------------
  // KPI Metrics
  // ---------------------------------------------------------------------------
  const totalAccountsCount = accounts.length;
  const activeAccountsCount = accounts.filter((a) => a.is_active).length;
  const defaultAccountsCount = accounts.filter((a) => a.is_default).length;
  const netTotalLiquidity = accounts.reduce((acc, curr) => {
    const val = Number(curr.current_balance || 0);
    return curr.balance_type === "CR" ? acc - val : acc + val;
  }, 0);

  const selectedOfficeObj = branches.find((b) => b.id === Number(formOfficeId));

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        breadcrumbs={[
          { label: "Dashboard", href: "/" },
          { label: "Accounts", href: "/accounts" },
          { label: "Company Bank Accounts" },
        ]}
        title="Company Bank Accounts"
        description="Maintain company bank accounts linked to issuing offices, automated ledger creation, and balances."
        primaryAction={{
          label: "Add Bank Account",
          onClick: handleOpenAdd,
          icon: Plus,
        }}
        secondaryActions={[
          {
            label: isRefreshing ? "Refreshing..." : "Refresh",
            onClick: () => {
              setIsRefreshing(true);
              fetchData();
            },
            icon: RefreshCw,
          },
        ]}
      />

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Total Bank Accounts"
          value={totalAccountsCount}
          subtext="Registered company accounts"
          icon={<Landmark className="w-5 h-5 text-indigo-600" />}
        />
        <KpiCard
          title="Active Accounts"
          value={activeAccountsCount}
          subtext="Ready for receipts & payments"
          icon={<CheckCircle2 className="w-5 h-5 text-emerald-600" />}
        />
        <KpiCard
          title="Default Accounts"
          value={defaultAccountsCount}
          subtext="Assigned to issuing offices"
          icon={<Star className="w-5 h-5 text-amber-500" />}
        />
        <KpiCard
          title="Total Net Liquidity"
          value={formatCurrency(netTotalLiquidity)}
          subtext={netTotalLiquidity >= 0 ? "Consolidated Bank Balance (DR)" : "Consolidated Overdraft (CR)"}
          icon={<CreditCard className="w-5 h-5 text-blue-600" />}
        />
      </div>

      {/* Filter Bar */}
      <div className="bg-white dark:bg-[#17171B] rounded-2xl p-4 sm:p-5 border border-slate-200/90 dark:border-[#303036] shadow-2xs flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between">
        <div className="flex-1 relative">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search by Bank, Account No, IFSC, or Office..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full h-10 pl-9 pr-4 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-slate-50 dark:bg-[#101013] text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Office Filter */}
          <select
            value={selectedOfficeFilter}
            onChange={(e) => setSelectedOfficeFilter(e.target.value)}
            className="h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all cursor-pointer"
          >
            <option value="ALL">All Issuing Offices</option>
            {branches.map((b) => (
              <option key={b.id} value={b.id}>
                {b.name} ({b.code})
              </option>
            ))}
          </select>

          {/* Account Type Filter */}
          <select
            value={selectedTypeFilter}
            onChange={(e) => setSelectedTypeFilter(e.target.value)}
            className="h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all cursor-pointer"
          >
            <option value="ALL">All Account Types</option>
            <option value="CURRENT">Current Account</option>
            <option value="SAVINGS">Savings Account</option>
            <option value="OVERDRAFT">Overdraft (OD)</option>
            <option value="CASH_CREDIT">Cash Credit (CC)</option>
            <option value="OTHER">Other</option>
          </select>

          {/* Status Filter */}
          <select
            value={selectedStatusFilter}
            onChange={(e) => setSelectedStatusFilter(e.target.value)}
            className="h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all cursor-pointer"
          >
            <option value="ALL">All Statuses</option>
            <option value="ACTIVE">Active Only</option>
            <option value="INACTIVE">Inactive Only</option>
          </select>
        </div>
      </div>

      {/* Status Tabs & Bank Accounts Table */}
      <StatusTabs
        tabs={[
          { value: "ALL", label: "All Accounts", count: accounts.length, tone: "grey" },
          { value: "ACTIVE", label: "Active", count: activeAccountsCount, tone: "green" },
          { value: "INACTIVE", label: "Inactive", count: accounts.length - activeAccountsCount, tone: "amber" },
        ]}
        activeValue={selectedStatusFilter}
        onChange={setSelectedStatusFilter}
      />

      <TableShell
        columns={[
          {
            key: "bank_name",
            header: "Bank & Branch",
            sortable: true,
            mobileRole: "identity",
            width: "280px",
            cell: (acc) => (
              <IdentityCell
                idText={acc.ifsc_code || "—"}
                primaryName={toTitleCase(acc.bank_name)}
                badge={acc.is_default ? "Default" : undefined}
                meta={`${acc.branch_name ? `${toTitleCase(acc.branch_name)} · ` : ""}${toTitleCase(acc.account_holder_name)}`}
              />
            ),
          },
          {
            key: "account_number",
            header: "Account Number",
            mobileRole: "meta",
            width: "210px",
            cell: (acc) => {
              const isUnmasked = Boolean(unmaskedAccounts[acc.id]);
              return (
                <div className="space-y-0.5">
                  <div className="flex items-center gap-2 font-mono text-[13.5px] font-bold text-[var(--pt-text)] pt-tabular">
                    <span>{isUnmasked ? acc.account_number : acc.account_number_masked}</span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setUnmaskedAccounts((prev) => ({ ...prev, [acc.id]: !prev[acc.id] }));
                      }}
                      title={isUnmasked ? "Mask account number" : "Reveal full account number"}
                      aria-label={isUnmasked ? "Mask account number" : "Reveal full account number"}
                      className="pt-focus-ring p-1 rounded text-[var(--pt-faint)] hover:text-[var(--pt-blue)] cursor-pointer"
                    >
                      {isUnmasked ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                    </button>
                  </div>
                  {acc.upi_id && (
                    <div className="text-[12px] text-[var(--pt-muted)]">UPI: {acc.upi_id}</div>
                  )}
                </div>
              );
            },
          },
          {
            key: "issuing_office_name",
            header: "Office & Type",
            mobileRole: "detail",
            width: "220px",
            cell: (acc) => (
              <PartyCell
                primaryTag="OFC"
                primary={`${toTitleCase(acc.issuing_office_name || "Office")}${acc.issuing_office_code ? ` (${acc.issuing_office_code})` : ""}`}
                secondaryTag="TYP"
                secondary={acc.account_type.replace(/_/g, " ")}
              />
            ),
          },
          {
            key: "opening_balance",
            header: "Opening Balance",
            align: "right",
            isNumeric: true,
            mobileRole: "detail",
            width: "165px",
            cell: (acc) => (
              <MoneyCell
                amount={Number(acc.opening_balance || 0)}
                subLabel={acc.opening_balance_type}
                subTone="grey"
                decimals={2}
              />
            ),
          },
          {
            key: "current_balance",
            header: "Current Balance",
            align: "right",
            isNumeric: true,
            mobileRole: "primary",
            width: "180px",
            cell: (acc) => (
              <MoneyCell
                amount={Number(acc.current_balance || 0)}
                subLabel={acc.balance_type}
                subTone={acc.balance_type === "DR" ? "green" : acc.balance_type === "CR" ? "amber" : "grey"}
                decimals={2}
              />
            ),
          },
          {
            key: "is_active",
            header: "Status & Next Step",
            mobileRole: "status",
            width: "215px",
            cell: (acc) => (
              <StatusNextCell
                status={acc.is_active ? "ACTIVE" : "INACTIVE"}
                nextLabel="Ledger"
                nextVariant="view"
                allowInViewOnly
                onNext={() =>
                  router.push(`/accounts/master-ledger?tab=COMPANY_BANK_ACCOUNT&id=${acc.id}`)
                }
              />
            ),
          },
        ] as PtColumnDef<CompanyBankAccount>[]}
        data={filteredAccounts}
        getRowId={(r) => r.id}
        isLoading={isLoading}
        hasActiveFilters={Boolean(
          searchQuery.trim() || selectedOfficeFilter !== "ALL" || selectedTypeFilter !== "ALL" || selectedStatusFilter !== "ALL"
        )}
        onResetFilters={() => {
          setSearchQuery("");
          setSelectedOfficeFilter("ALL");
          setSelectedTypeFilter("ALL");
          setSelectedStatusFilter("ALL");
        }}
        emptyTitle="No company bank accounts found"
        emptyDescription="Register your company bank accounts to link them with issuing offices and vouchers."
        emptyAction={{ label: "+ Add Bank Account", onClick: handleOpenAdd }}
        actions={[
          {
            label: "View Bank Ledger",
            icon: <BookOpen className="w-3.5 h-3.5 text-indigo-600" />,
            onClick: (acc) => router.push(`/accounts/master-ledger?tab=COMPANY_BANK_ACCOUNT&id=${acc.id}`),
            allowInViewOnly: true,
          },
          {
            label: (acc) => (acc.is_active ? "Deactivate Account" : "Activate Account"),
            icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />,
            onClick: (acc) => handleToggleStatus(acc),
          },
          {
            label: "Set Default for Office",
            icon: <Star className="w-3.5 h-3.5 text-amber-500" />,
            hidden: (acc) => acc.is_default,
            onClick: (acc) => handleSetDefault(acc),
          },
          {
            label: "Edit Bank Account",
            icon: <Edit className="w-3.5 h-3.5 text-blue-600" />,
            onClick: (acc) => handleOpenEdit(acc),
          },
          {
            label: "Delete Bank Account",
            icon: <Trash2 className="w-3.5 h-3.5 text-rose-600" />,
            variant: "danger",
            onClick: (acc) => setDeleteDialog({ isOpen: true, account: acc }),
          },
        ] as RowAction<CompanyBankAccount>[]}
        sectionBar={
          selectedStatusFilter !== "ALL" ? (
            <SectionBar
              title={`${selectedStatusFilter} BANK ACCOUNTS`}
              tone={selectedStatusFilter === "ACTIVE" ? "green" : "amber"}
              countText={`${filteredAccounts.length} accounts`}
              hint={`Net Liquidity ${formatPtMoney(netTotalLiquidity, 2)}`}
            />
          ) : undefined
        }
        pageTotalChip={`Net Liquidity ${formatPtMoney(netTotalLiquidity, 2)}`}
      />

      {/* Add / Edit Drawer */}
      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
        title={editingAccount ? "Edit Company Bank Account" : "Add Company Bank Account"}
        subtitle="Configure company bank account linked to an issuing office and accounting ledger."
        width="lg"
      >
        <form onSubmit={handleSaveAccount} className="space-y-6 pb-12">
          {/* Section 1: Bank Information */}
          <div className="space-y-4">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 flex items-center gap-2">
              <Landmark className="w-4 h-4 text-indigo-600" />
              1. Bank Information
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Bank Name */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Bank Name <span className="text-rose-500">*</span>
                </label>
                <select
                  value={formBankName}
                  onChange={(e) => setFormBankName(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                >
                  {INDIAN_BANKS.map((b) => (
                    <option key={b} value={b}>
                      {b}
                    </option>
                  ))}
                </select>
              </div>

              {/* Custom Bank Name (if Other) */}
              {formBankName === "Other" && (
                <div>
                  <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Custom Bank Name <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="Enter full bank name"
                    value={formCustomBankName}
                    onChange={(e) => setFormCustomBankName(e.target.value)}
                    className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                  />
                </div>
              )}

              {/* Account Holder Name */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Account Holder Name <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  required
                  placeholder="Enter account holder name"
                  value={formAccountHolder}
                  onChange={(e) => setFormAccountHolder(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>

              {/* Account Type */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Account Type <span className="text-rose-500">*</span>
                </label>
                <select
                  value={formAccountType}
                  onChange={(e) => setFormAccountType(e.target.value as any)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                >
                  <option value="CURRENT">Current Account</option>
                  <option value="SAVINGS">Savings Account</option>
                  <option value="OVERDRAFT">Overdraft (OD)</option>
                  <option value="CASH_CREDIT">Cash Credit (CC)</option>
                  <option value="OTHER">Other</option>
                </select>
              </div>

              {/* Bank Account Number */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Bank Account Number <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  required
                  placeholder="Enter full account number"
                  value={formAccountNumber}
                  onChange={(e) => setFormAccountNumber(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>

              {/* Confirm Bank Account Number */}
              {!editingAccount && (
                <div>
                  <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Confirm Account Number <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="password"
                    required
                    placeholder="Re-enter account number"
                    value={formConfirmAccountNumber}
                    onChange={(e) => setFormConfirmAccountNumber(e.target.value)}
                    className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                  />
                  {formConfirmAccountNumber && formAccountNumber !== formConfirmAccountNumber && (
                    <span className="text-[11px] text-rose-500 mt-1 block">Account numbers do not match</span>
                  )}
                </div>
              )}

              {/* IFSC Code with Lookup */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  IFSC Code <span className="text-rose-500">*</span>
                </label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    required
                    maxLength={11}
                    placeholder="Enter 11-digit IFSC code"
                    value={formIFSC}
                    onChange={(e) => setFormIFSC(e.target.value.toUpperCase())}
                    className="flex-1 h-10 px-3.5 text-xs sm:text-sm font-mono font-medium uppercase rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                  />
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleVerifyIFSC}
                    disabled={isVerifyingIFSC || formIFSC.length !== 11}
                    className="whitespace-nowrap"
                  >
                    {isVerifyingIFSC ? "Verifying..." : "Verify"}
                  </Button>
                </div>
              </div>

              {/* Branch Name */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Branch Name
                </label>
                <input
                  type="text"
                  placeholder="Enter branch name"
                  value={formBranchName}
                  onChange={(e) => setFormBranchName(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>

              {/* Branch Address */}
              <div className="md:col-span-2">
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Bank Branch Address
                </label>
                <input
                  type="text"
                  placeholder="Branch street address, city, state"
                  value={formBranchAddress}
                  onChange={(e) => setFormBranchAddress(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>

              {/* MICR Code */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  MICR Code (Optional)
                </label>
                <input
                  type="text"
                  placeholder="9-digit MICR code"
                  value={formMICR}
                  onChange={(e) => setFormMICR(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>

              {/* UPI ID */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  UPI ID / VPA (Optional)
                </label>
                <input
                  type="text"
                  placeholder="Enter UPI ID (e.g. name@bank)"
                  value={formUPI}
                  onChange={(e) => setFormUPI(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
            </div>
          </div>

          {/* Section 2: Issuing Office Association */}
          <div className="space-y-4 pt-4 border-t border-slate-200/90 dark:border-[#22232E]">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 flex items-center gap-2">
              <Building2 className="w-4 h-4 text-indigo-600" />
              2. Issuing Office Association
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Issuing Office Dropdown */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Issuing Office <span className="text-rose-500">*</span>
                </label>
                <select
                  required
                  value={formOfficeId}
                  onChange={(e) => setFormOfficeId(Number(e.target.value))}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                >
                  <option value="">Select Issuing Office</option>
                  {branches.map((b) => (
                    <option key={b.id} value={b.id}>
                      {b.name} ({b.code})
                    </option>
                  ))}
                </select>
              </div>

              {/* Selected Office Info */}
              <div className="bg-white dark:bg-[#12131A] p-4 rounded-xl border border-slate-200/90 dark:border-[#22232E] text-xs space-y-1.5 shadow-2xs">
                <div className="text-gray-500">Office Code & Location:</div>
                <div className="font-semibold text-gray-800 dark:text-gray-200">
                  {selectedOfficeObj
                    ? `${selectedOfficeObj.code} • ${selectedOfficeObj.city || "Headquarters"}, ${selectedOfficeObj.state || ""}`
                    : "Please select an issuing office"}
                </div>
              </div>

              {/* Default Bank Account Toggle */}
              <div className="md:col-span-2 flex items-center gap-3 p-3 bg-amber-50/50 dark:bg-amber-950/20 rounded-md border border-amber-200/60 dark:border-amber-800/60">
                <input
                  type="checkbox"
                  id="formIsDefault"
                  checked={formIsDefault}
                  onChange={(e) => setFormIsDefault(e.target.checked)}
                  className="w-4 h-4 text-amber-600 rounded border-gray-300 focus:ring-amber-500"
                />
                <label htmlFor="formIsDefault" className="text-xs text-gray-700 dark:text-gray-300">
                  <span className="font-semibold block text-gray-900 dark:text-white">
                    Primary / Default Account for this Issuing Office
                  </span>
                  Automatically selected in receipts, payments, and contra transfers for this office.
                </label>
              </div>
            </div>
          </div>

          {/* Section 3: Expandable Advanced Accounting Details */}
          <div className="pt-4 border-t border-slate-200/90 dark:border-[#22232E]">
            <button
              type="button"
              onClick={() => setShowAdvancedDetails(!showAdvancedDetails)}
              className="w-full flex items-center justify-between text-left py-2 text-sm font-semibold text-indigo-600 dark:text-indigo-400 hover:text-indigo-700 transition-colors"
            >
              <span className="flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                Advanced Accounting Details (TallyPrime Integration)
              </span>
              {showAdvancedDetails ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>

            {showAdvancedDetails && (
              <div className="mt-3 space-y-4 p-5 bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-[#22232E] shadow-2xs">
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  Technical double-entry parameters automatically assigned per Indian accounting standards.
                </p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* Ledger Name */}
                  <div>
                    <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Accounting Ledger Name
                    </label>
                    <input
                      type="text"
                      placeholder="Enter ledger display name"
                      value={formLedgerName}
                      onChange={(e) => setFormLedgerName(e.target.value)}
                      className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                    />
                  </div>

                  {/* Ledger Group */}
                  <div>
                    <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Accounting Group (TallyPrime)
                    </label>
                    <input
                      type="text"
                      readOnly
                      value={formLedgerGroup}
                      className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-slate-100 dark:bg-[#17171B] text-slate-600 dark:text-slate-400 cursor-not-allowed shadow-2xs"
                    />
                  </div>

                  {/* Opening Balance */}
                  <div>
                    <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Opening Balance (₹)
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      placeholder="0.00"
                      value={formOpeningBalance}
                      onChange={(e) => setFormOpeningBalance(e.target.value)}
                      className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                    />
                  </div>

                  {/* Opening Balance Type */}
                  <div>
                    <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Opening Balance Type
                    </label>
                    <select
                      value={formOpeningType}
                      onChange={(e) => setFormOpeningType(e.target.value as "DR" | "CR")}
                      className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                    >
                      <option value="DR">Debit (Asset / In Hand)</option>
                      <option value="CR">Credit (Liability / Overdrawn)</option>
                    </select>
                  </div>

                  {/* Opening Date */}
                  <div>
                    <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Opening Balance Date
                    </label>
                    <input
                      type="date"
                      value={formOpeningDate}
                      onChange={(e) => setFormOpeningDate(e.target.value)}
                      className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                    />
                  </div>

                  {/* Bank Reconciliation Start Date */}
                  <div>
                    <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Reconciliation Start Date (Optional)
                    </label>
                    <input
                      type="date"
                      value={formReconciliationDate}
                      onChange={(e) => setFormReconciliationDate(e.target.value)}
                      className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                    />
                  </div>

                  {/* Account Status */}
                  <div className="flex items-center gap-3 md:col-span-2 pt-2">
                    <input
                      type="checkbox"
                      id="formIsActive"
                      checked={formIsActive}
                      onChange={(e) => setFormIsActive(e.target.checked)}
                      className="w-4 h-4 text-indigo-600 rounded border-gray-300 focus:ring-indigo-500"
                    />
                    <label htmlFor="formIsActive" className="text-xs font-medium text-gray-700 dark:text-gray-300">
                      Active Account (uncheck to deactivate without deleting transaction history)
                    </label>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Form Actions */}
          <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200/90 dark:border-[#22232E]">
            <Button
              type="button"
              variant="outline"
              onClick={() => setIsDrawerOpen(false)}
              disabled={isSubmitting}
              className="rounded-xl h-10 px-5 text-xs font-semibold cursor-pointer"
            >
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={isSubmitting}
              className="bg-indigo-600 hover:bg-indigo-700 text-white"
            >
              {isSubmitting ? "Saving..." : editingAccount ? "Update Bank Account" : "Save Bank Account"}
            </Button>
          </div>
        </form>
      </EntityDrawer>

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        onClose={() => setDeleteDialog({ isOpen: false })}
        onConfirm={handleDelete}
        title="Delete Bank Account"
        description={`Are you sure you want to delete ${deleteDialog.account?.bank_name} (${deleteDialog.account?.account_number_masked})?`}
        consequence="If this bank account has recorded vouchers or transactions, deletion will be blocked to maintain historical ledger integrity. You can deactivate it instead."
        confirmText={deleteDialog.isDeleting ? "Deleting..." : "Delete Account"}
        variant="danger"
        isLoading={deleteDialog.isDeleting}
      />
    </div>
  );
}
