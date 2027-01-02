"use client";

import React, { useState, useEffect, useMemo, useCallback } from "react";
import {
  Download,
  Printer,
  RefreshCw,
  CheckCircle2,
  AlertTriangle,
  Save,
  Upload,
  ArrowRightCircle,
  Lock,
  Unlock,
  Plus,
  History,
  FileSpreadsheet,
  Scale,
  Search,
  X,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { formatCurrency, formatDateTime12h } from "@/lib/utils";
import { apiClient, downloadAuthenticatedCsv } from "@/lib/api-client";
import { useActiveFinancialYear, getFinancialYearOptions } from "@/lib/auth";
import { toast } from "@/lib/toast";

interface OpeningBalanceAccount {
  account_id: number;
  account_code: string;
  account_name: string;
  group_name: string;
  group_code: string;
  primary_group_name: string;
  primary_group_code: string;
  subgroup_name?: string | null;
  category_key: string;
  opening_balance: number;
  opening_balance_type: "DR" | "CR";
  source: string;
  entry_mode: string;
  notes?: string | null;
  is_nominal: boolean;
  is_contra_nature: boolean;
}

interface CategorySummary {
  category_key: string;
  category_label: string;
  account_count: number;
  total_debit: number;
  total_credit: number;
  net_balance: number;
  net_type: string;
}

interface ValidationIssue {
  severity: "ERROR" | "WARNING";
  code: string;
  account_id?: number | null;
  account_code?: string | null;
  account_name?: string | null;
  message: string;
}

interface OpeningBalanceResponse {
  accounts: OpeningBalanceAccount[];
  total_debit: number;
  total_credit: number;
  difference: number;
  excess_side: string;
  is_balanced: boolean;
  account_count: number;
  financial_year?: string | null;
  accounting_framework: string;
  entity_type: string;
  is_closed: boolean;
  carry_forward_from_fy?: string | null;
  category_summary: CategorySummary[];
  validation_issues: ValidationIssue[];
}

interface AuditLogItem {
  id: number;
  financial_year: string;
  account_code?: string | null;
  account_name?: string | null;
  previous_balance: number;
  previous_type: string;
  new_balance: number;
  new_type: string;
  action: string;
  accounting_framework?: string | null;
  reason?: string | null;
  user_name?: string | null;
  created_at: string;
}

interface CarryForwardPreview {
  from_financial_year: string;
  to_financial_year: string;
  accounting_framework: string;
  entity_type: string;
  net_profit_transferred: number;
  profit_transfer_account_name: string;
  profit_transfer_type: string;
  total_debit: number;
  total_credit: number;
  difference: number;
  is_balanced: boolean;
  posted: boolean;
  lines: Array<{
    account_id: number;
    account_code: string;
    account_name: string;
    group_name: string;
    primary_group_name: string;
    opening_balance: number;
    opening_balance_type: string;
    note?: string | null;
  }>;
}

const CATEGORIES = [
  { key: "ALL", label: "All Ledgers" },
  { key: "ASSETS", label: "Assets" },
  { key: "CASH_BANK", label: "Cash & Bank" },
  { key: "SUNDRY_DEBTORS", label: "Sundry Debtors" },
  { key: "LOANS_ADVANCES", label: "Loans & Advances" },
  { key: "STOCK_INVENTORY", label: "Stock / Inventory" },
  { key: "LIABILITIES", label: "Liabilities" },
  { key: "SUNDRY_CREDITORS", label: "Sundry Creditors" },
  { key: "CAPITAL_EQUITY", label: "Capital & Equity" },
  { key: "INCOME_EXPENSE", label: "Income & Expenses" },
];

const FRAMEWORKS = [
  { value: "ICAI_AS", label: "ICAI AS (Proprietor / Partnership / LLP / MSME)" },
  { value: "COMPANIES_AS_SCH_III_DIV_I", label: "Companies Act AS — Schedule III Div I" },
  { value: "IND_AS_SCH_III_DIV_II", label: "Companies Ind AS — Schedule III Div II" },
];

const ENTITY_TYPES = [
  { value: "PROPRIETORSHIP", label: "Proprietorship" },
  { value: "PARTNERSHIP_LLP", label: "Partnership / LLP" },
  { value: "COMPANY_NON_INDAS", label: "Company (AS Non-Ind AS)" },
  { value: "COMPANY_INDAS", label: "Company (Ind AS Applicable)" },
];

function prevFyOf(fy: string): string {
  const parts = fy.split("-");
  if (parts.length === 2 && /^\d{4}$/.test(parts[0])) {
    const start = parseInt(parts[0], 10);
    return `${start - 1}-${start}`;
  }
  return "2025-2026";
}

export default function OpeningBalanceDetailsPage() {
  const [globalFy] = useActiveFinancialYear();
  const [selectedFy, setSelectedFy] = useState<string>(globalFy || "2026-2027");
  const fyOptions = useMemo(() => getFinancialYearOptions(5), []);

  const [data, setData] = useState<OpeningBalanceResponse | null>(null);
  const [audits, setAudits] = useState<AuditLogItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [activeTab, setActiveTab] = useState<"ENTRY" | "SUMMARY" | "TRIAL_BALANCE" | "DIFFERENCE" | "AUDIT">("ENTRY");
  const [categoryFilter, setCategoryFilter] = useState("ALL");
  const [searchTerm, setSearchTerm] = useState("");
  const [showZero, setShowZero] = useState(true);
  const [entryMode, setEntryMode] = useState<"FY_OPENING" | "MID_YEAR_MIGRATION">("FY_OPENING");
  const [saveReason, setSaveReason] = useState("");

  // Local edits keyed by account_id
  const [edits, setEdits] = useState<Record<number, { amount: string; type: "DR" | "CR"; notes: string }>>({});

  // Modals
  const [showCarryModal, setShowCarryModal] = useState(false);
  const [carryFromFy, setCarryFromFy] = useState(() => prevFyOf(globalFy || "2026-2027"));
  const [closeSourceFy, setCloseSourceFy] = useState(false);
  const [carryPreview, setCarryPreview] = useState<CarryForwardPreview | null>(null);
  const [carryLoading, setCarryLoading] = useState(false);

  const [showImportModal, setShowImportModal] = useState(false);
  const [csvText, setCsvText] = useState("account_code,account_name,opening_balance,dr_cr,notes\n");
  const [importPreview, setImportPreview] = useState<any | null>(null);
  const [importLoading, setImportLoading] = useState(false);

  const [showNewAccModal, setShowNewAccModal] = useState(false);
  const [groups, setGroups] = useState<any[]>([]);
  const [newAcc, setNewAcc] = useState({ name: "", code: "", group_id: "", opening_balance: "0.00", opening_balance_type: "DR" as "DR" | "CR" });

  useEffect(() => {
    if (globalFy) {
      setSelectedFy(globalFy);
      setCarryFromFy(prevFyOf(globalFy));
    }
  }, [globalFy]);

  const loadOpeningBalances = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await apiClient<OpeningBalanceResponse>(
        `/api/v1/statements/opening-balance?financial_year=${encodeURIComponent(selectedFy)}&include_zero=true`,
        { skipCache: true }
      );
      setData(res);
      const initial: Record<number, { amount: string; type: "DR" | "CR"; notes: string }> = {};
      (res.accounts || []).forEach((a) => {
        initial[a.account_id] = {
          amount: Number(a.opening_balance || 0) > 0 ? String(Number(a.opening_balance).toFixed(2)) : "",
          type: a.opening_balance_type === "CR" ? "CR" : "DR",
          notes: a.notes || "",
        };
      });
      setEdits(initial);
    } catch (err: any) {
      setError(err.message || "Failed to load Opening Balance schedule");
    } finally {
      setIsLoading(false);
    }
  }, [selectedFy]);

  const loadAudits = useCallback(async () => {
    try {
      const res = await apiClient<AuditLogItem[]>(
        `/api/v1/statements/opening-balance/audit?financial_year=${encodeURIComponent(selectedFy)}`,
        { skipCache: true }
      );
      setAudits(Array.isArray(res) ? res : []);
    } catch {
      setAudits([]);
    }
  }, [selectedFy]);

  useEffect(() => {
    loadOpeningBalances();
    loadAudits();
  }, [loadOpeningBalances, loadAudits]);

  // Live totals across all accounts including unsaved edits
  const liveTotals = useMemo(() => {
    if (!data) return { totalDr: 0, totalCr: 0, diff: 0, excessSide: "BALANCED", isBalanced: true, dirtyCount: 0 };
    let dr = 0;
    let cr = 0;
    let dirty = 0;
    for (const acc of data.accounts) {
      const ed = edits[acc.account_id];
      const rawAmt = ed ? parseFloat(ed.amount || "0") || 0 : Number(acc.opening_balance || 0);
      const bType = ed ? ed.type : acc.opening_balance_type;
      const amt = Math.max(0, Math.round(rawAmt * 100) / 100);
      if (amt > 0) {
        if (bType === "DR") dr += amt;
        else cr += amt;
      }
      if (
        ed &&
        (Math.abs(amt - Number(acc.opening_balance || 0)) >= 0.01 ||
          (amt > 0 && ed.type !== acc.opening_balance_type) ||
          (ed.notes || "") !== (acc.notes || ""))
      ) {
        dirty += 1;
      }
    }
    dr = Math.round(dr * 100) / 100;
    cr = Math.round(cr * 100) / 100;
    const diff = Math.round(Math.abs(dr - cr) * 100) / 100;
    return {
      totalDr: dr,
      totalCr: cr,
      diff,
      excessSide: diff < 0.01 ? "BALANCED" : dr > cr ? "DR" : "CR",
      isBalanced: diff < 0.01,
      dirtyCount: dirty,
    };
  }, [data, edits]);

  const filteredAccounts = useMemo(() => {
    if (!data) return [];
    const q = searchTerm.trim().toLowerCase();
    return data.accounts.filter((a) => {
      if (categoryFilter !== "ALL" && a.category_key !== categoryFilter) return false;
      const ed = edits[a.account_id];
      const curAmt = ed ? parseFloat(ed.amount || "0") || 0 : Number(a.opening_balance || 0);
      if (!showZero && curAmt <= 0) return false;
      if (q && !a.account_name.toLowerCase().trim().startsWith((q).trim()) && !a.account_code.toLowerCase().trim().startsWith((q).trim()) && !a.group_name.toLowerCase().trim().startsWith((q).trim())) {
        return false;
      }
      return true;
    });
  }, [data, edits, categoryFilter, searchTerm, showZero]);

  const handleSaveAll = async () => {
    if (!data) return;
    if (data.is_closed) {
      toast.error(`Financial Year ${selectedFy} is locked/closed.`);
      return;
    }
    if (!liveTotals.isBalanced) {
      toast.error(`Cannot post unbalanced opening balances. Difference of ${formatCurrency(liveTotals.diff)} (${liveTotals.excessSide}) must be ₹0.00.`);
      return;
    }
    const changed = data.accounts
      .map((a) => {
        const ed = edits[a.account_id];
        if (!ed) return null;
        const amt = Math.max(0, Math.round((parseFloat(ed.amount || "0") || 0) * 100) / 100);
        const isDirty =
          Math.abs(amt - Number(a.opening_balance || 0)) >= 0.01 ||
          (amt > 0 && ed.type !== a.opening_balance_type) ||
          (ed.notes || "") !== (a.notes || "");
        if (!isDirty) return null;
        return {
          account_id: a.account_id,
          opening_balance: amt,
          opening_balance_type: ed.type,
          notes: ed.notes || null,
        };
      })
      .filter(Boolean);

    if (changed.length === 0) {
      toast.info("No modified opening balances to save.");
      return;
    }

    setIsSaving(true);
    try {
      const updated = await apiClient.put<OpeningBalanceResponse>("/api/v1/statements/opening-balance/bulk", {
        financial_year: selectedFy,
        entry_mode: entryMode,
        accounting_framework: data.accounting_framework,
        entity_type: data.entity_type,
        reason: saveReason.trim() || `Bulk save for FY ${selectedFy}`,
        allow_unbalanced_draft: false,
        entries: changed,
      });
      setData(updated);
      setSaveReason("");
      toast.success(`Saved ${changed.length} opening balance(s) for FY ${selectedFy}.`);
      loadOpeningBalances();
      loadAudits();
    } catch (err: any) {
      toast.error(err.message || "Failed to save opening balances.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleUpdateFyConfig = async (patch: { accounting_framework?: string; entity_type?: string; is_closed?: boolean }) => {
    try {
      const updated = await apiClient.post<OpeningBalanceResponse>("/api/v1/statements/opening-balance/fy-config", {
        financial_year: selectedFy,
        ...patch,
      });
      setData(updated);
      toast.success(
        patch.is_closed !== undefined
          ? `Financial Year ${selectedFy} ${patch.is_closed ? "closed & locked" : "reopened"}.`
          : `Accounting standard settings updated for FY ${selectedFy}.`
      );
      loadAudits();
    } catch (err: any) {
      toast.error(err.message || "Failed to update FY configuration.");
    }
  };

  const handlePreviewCarryForward = async () => {
    setCarryLoading(true);
    try {
      const res = await apiClient.post<CarryForwardPreview>("/api/v1/statements/opening-balance/carry-forward", {
        from_financial_year: carryFromFy,
        to_financial_year: selectedFy,
        accounting_framework: data?.accounting_framework,
        entity_type: data?.entity_type,
        close_source_fy: closeSourceFy,
        dry_run: true,
      });
      setCarryPreview(res);
    } catch (err: any) {
      toast.error(err.message || "Failed to compute carry-forward balances.");
    } finally {
      setCarryLoading(false);
    }
  };

  const handlePostCarryForward = async () => {
    setCarryLoading(true);
    try {
      const res = await apiClient.post<CarryForwardPreview>("/api/v1/statements/opening-balance/carry-forward", {
        from_financial_year: carryFromFy,
        to_financial_year: selectedFy,
        accounting_framework: data?.accounting_framework,
        entity_type: data?.entity_type,
        close_source_fy: closeSourceFy,
        dry_run: false,
      });
      toast.success(`Carried forward ${res.lines.length} closing balances from FY ${carryFromFy} to FY ${selectedFy}.`);
      setShowCarryModal(false);
      setCarryPreview(null);
      loadOpeningBalances();
      loadAudits();
    } catch (err: any) {
      toast.error(err.message || "Carry forward failed.");
    } finally {
      setCarryLoading(false);
    }
  };

  const parseCsvRows = (text: string) => {
    const lines = text
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter(Boolean);
    const out: any[] = [];
    for (let i = 0; i < lines.length; i++) {
      const cols = lines[i].split(",").map((c) => c.trim().replace(/^"|"$/g, ""));
      if (i === 0 && /account_code|account_name|opening_balance/i.test(lines[i])) continue;
      if (cols.length < 3) continue;
      const amt = parseFloat(cols[2]) || 0;
      const drcr = (cols[3] || "DR").toUpperCase() === "CR" ? "CR" : "DR";
      out.push({
        account_code: cols[0] || null,
        account_name: cols[1] || null,
        opening_balance: Math.max(0, amt),
        opening_balance_type: drcr,
        notes: cols[4] || null,
      });
    }
    return out;
  };

  const handleImport = async (dryRun: boolean) => {
    const rows = parseCsvRows(csvText);
    if (rows.length === 0) {
      toast.warning("Paste or upload at least one valid CSV row first.");
      return;
    }
    setImportLoading(true);
    try {
      const res = await apiClient<any>("/api/v1/statements/opening-balance/import", {
        method: "POST",
        body: JSON.stringify({
          financial_year: selectedFy,
          entry_mode: entryMode,
          accounting_framework: data?.accounting_framework,
          entity_type: data?.entity_type,
          reason: "CSV / Legacy System Migration",
          dry_run: dryRun,
          rows,
        }),
      });
      setImportPreview(res);
      if (!dryRun && res.posted) {
        toast.success(`Imported ${res.matched_count} opening balances into FY ${selectedFy}.`);
        setShowImportModal(false);
        setImportPreview(null);
        loadOpeningBalances();
        loadAudits();
      }
    } catch (err: any) {
      toast.error(err.message || "Import failed.");
    } finally {
      setImportLoading(false);
    }
  };

  const openNewAccountModal = async () => {
    setShowNewAccModal(true);
    if (groups.length === 0) {
      try {
        const res = await apiClient<any[]>("/api/v1/misc/groups-in-primary");
        setGroups(Array.isArray(res) ? res : []);
      } catch {
        setGroups([]);
      }
    }
  };

  const handleCreateAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newAcc.name.trim() || !newAcc.code.trim() || !newAcc.group_id) {
      toast.warning("Name, Code, and Group are required.");
      return;
    }
    try {
      await apiClient.post("/api/v1/misc/accounts", {
        name: newAcc.name.trim(),
        code: newAcc.code.trim().toUpperCase(),
        group_id: parseInt(newAcc.group_id, 10),
        opening_balance: 0,
        opening_balance_type: newAcc.opening_balance_type,
      });
      toast.success(`Created ledger account '${newAcc.name.trim()}'.`);
      setShowNewAccModal(false);
      setNewAcc({ name: "", code: "", group_id: "", opening_balance: "0.00", opening_balance_type: "DR" });
      loadOpeningBalances();
    } catch (err: any) {
      toast.error(err.message || "Failed to create ledger account.");
    }
  };

  const handleExportCsv = async (reportType: string) => {
    try {
      await downloadAuthenticatedCsv(
        `/api/v1/statements/opening-balance/export?report_type=${reportType}&financial_year=${encodeURIComponent(selectedFy)}`,
        `opening_balance_${reportType.toLowerCase()}_${selectedFy}.csv`
      );
      toast.success("CSV exported.");
    } catch (err: any) {
      toast.error(err.message || "Export failed.");
    }
  };

  // Group non-zero accounts for Opening Trial Balance view
  const trialBalanceGroups = useMemo(() => {
    if (!data) return [];
    const nonZero = data.accounts.filter((a) => Number(a.opening_balance || 0) > 0);
    const map = new Map<string, { primary: string; group: string; dr: number; cr: number; rows: OpeningBalanceAccount[] }>();
    for (const r of nonZero) {
      const key = `${r.primary_group_name}__${r.group_name}`;
      if (!map.has(key)) {
        map.set(key, { primary: r.primary_group_name, group: r.group_name, dr: 0, cr: 0, rows: [] });
      }
      const g = map.get(key)!;
      if (r.opening_balance_type === "DR") g.dr += Number(r.opening_balance);
      else g.cr += Number(r.opening_balance);
      g.rows.push(r);
    }
    return Array.from(map.values());
  }, [data]);

  return (
    <div className="space-y-5">
      <PageHeader
        title="Opening Balance Management"
        description="Enter, verify, import, and carry forward ledger opening balances compliant with ICAI AS, Schedule III, and Ind AS."
        breadcrumbs={[
          { label: "Statements", href: "/statements/gst-output" },
          { label: "Opening Balance Details" },
        ]}
        primaryAction={{
          label: isSaving ? "Saving..." : `Save Balances${liveTotals.dirtyCount > 0 ? ` (${liveTotals.dirtyCount})` : ""}`,
          icon: <Save className="w-4 h-4" />,
          onClick: handleSaveAll,
          disabled: isSaving || Boolean(data?.is_closed),
        }}
        secondaryActions={[
          {
            label: "Carry Forward",
            icon: <ArrowRightCircle className="w-4 h-4" />,
            variant: "outline",
            onClick: () => {
              setCarryPreview(null);
              setShowCarryModal(true);
            },
          },
          {
            label: "Import CSV",
            icon: <Upload className="w-4 h-4" />,
            variant: "outline",
            onClick: () => {
              setImportPreview(null);
              setShowImportModal(true);
            },
          },
          {
            label: "Add Ledger",
            icon: <Plus className="w-4 h-4" />,
            variant: "outline",
            onClick: openNewAccountModal,
          },
          {
            label: "Export CSV",
            icon: <Download className="w-4 h-4" />,
            variant: "outline",
            onClick: () => handleExportCsv(activeTab === "AUDIT" ? "AUDIT" : activeTab === "SUMMARY" ? "SUMMARY" : activeTab === "DIFFERENCE" ? "DIFFERENCE" : "LEDGER_WISE"),
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            variant: "outline",
            onClick: () => window.print(),
          },
        ]}
      />

      {/* FY, Accounting Framework & Lock Controls */}
      <Card className="p-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
          <div>
            <label className="text-[11px] font-semibold text-slate-600 uppercase block mb-1">Financial Year</label>
            <select
              value={selectedFy}
              onChange={(e) => setSelectedFy(e.target.value)}
              className="w-full h-9 rounded-lg border border-slate-300 bg-white px-2.5 text-xs font-semibold text-slate-800"
            >
              {fyOptions.map((fy) => (
                <option key={fy} value={fy}>
                  FY {fy}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-[11px] font-semibold text-slate-600 uppercase block mb-1">Entity Type</label>
            <select
              value={data?.entity_type || "PROPRIETORSHIP"}
              disabled={Boolean(data?.is_closed)}
              onChange={(e) => handleUpdateFyConfig({ entity_type: e.target.value })}
              className="w-full h-9 rounded-lg border border-slate-300 bg-white px-2.5 text-xs text-slate-800"
            >
              {ENTITY_TYPES.map((et) => (
                <option key={et.value} value={et.value}>
                  {et.label}
                </option>
              ))}
            </select>
          </div>

          <div className="lg:col-span-2">
            <label className="text-[11px] font-semibold text-slate-600 uppercase block mb-1">Applicable Accounting Standard</label>
            <select
              value={data?.accounting_framework || "ICAI_AS"}
              disabled={Boolean(data?.is_closed)}
              onChange={(e) => handleUpdateFyConfig({ accounting_framework: e.target.value })}
              className="w-full h-9 rounded-lg border border-slate-300 bg-white px-2.5 text-xs text-slate-800"
            >
              {FRAMEWORKS.map((fw) => (
                <option key={fw.value} value={fw.value}>
                  {fw.label}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2 justify-end">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => handleUpdateFyConfig({ is_closed: !data?.is_closed })}
              className="h-9 text-xs gap-1.5"
            >
              {data?.is_closed ? <Unlock className="w-3.5 h-3.5 text-amber-600" /> : <Lock className="w-3.5 h-3.5 text-slate-600" />}
              {data?.is_closed ? "Reopen FY" : "Close / Lock FY"}
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={loadOpeningBalances} className="h-9 px-2.5">
              <RefreshCw className="w-3.5 h-3.5" />
            </Button>
          </div>
        </div>
      </Card>

      {/* Live Equilibrium & Validation Banner */}
      {data && (
        <div
          className={`p-4 rounded-xl border flex flex-col md:flex-row md:items-center justify-between gap-3 ${
            liveTotals.isBalanced
              ? "bg-[#ECFDF3] border-[#A6F4C5] text-[#027A48]"
              : "bg-[#FEF3F2] border-[#FECDCA] text-[#B42318]"
          }`}
        >
          <div className="flex items-start gap-3">
            {liveTotals.isBalanced ? (
              <CheckCircle2 className="w-5 h-5 text-[#12B76A] shrink-0 mt-0.5" />
            ) : (
              <AlertTriangle className="w-5 h-5 text-[#F04438] shrink-0 mt-0.5" />
            )}
            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <h4 className="text-sm font-semibold">
                  {liveTotals.isBalanced
                    ? `FY ${selectedFy} Opening Balances Balanced (Total Debit == Total Credit)`
                    : `Difference of ₹${liveTotals.diff.toLocaleString("en-IN", { minimumFractionDigits: 2 })} (Excess ${liveTotals.excessSide})`}
                </h4>
                {data.is_closed && <Badge variant="warning">FY LOCKED</Badge>}
                {data.carry_forward_from_fy && (
                  <Badge variant="neutral">Brought Forward from {data.carry_forward_from_fy}</Badge>
                )}
              </div>
              <p className="text-xs opacity-90 mt-0.5">
                {liveTotals.dirtyCount > 0
                  ? `${liveTotals.dirtyCount} unsaved edit(s) pending. Total Dr == Total Cr required before posting.`
                  : "All Opening Balances integrate automatically with Ledgers, Trial Balance, Balance Sheet, Cash/Bank Books, Debtors & Creditors."}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-6 font-mono text-xs font-bold shrink-0">
            <div>
              <span className="block text-[10px] uppercase opacity-75">Total Debit</span>
              <span>{formatCurrency(liveTotals.totalDr)}</span>
            </div>
            <div>
              <span className="block text-[10px] uppercase opacity-75">Total Credit</span>
              <span>{formatCurrency(liveTotals.totalCr)}</span>
            </div>
            <div>
              <span className="block text-[10px] uppercase opacity-75">Difference</span>
              <span>{formatCurrency(liveTotals.diff)}</span>
            </div>
          </div>
        </div>
      )}

      {error && <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs">{error}</div>}

      {/* Tabs */}
      <div className="flex flex-wrap gap-1.5 border-b border-slate-200 pb-2">
        {[
          { id: "ENTRY", label: "Opening Balance Entry", icon: Save },
          { id: "SUMMARY", label: "Group Summary", icon: FileSpreadsheet },
          { id: "TRIAL_BALANCE", label: "Opening Trial Balance", icon: Scale },
          {
            id: "DIFFERENCE",
            label: `Difference & Compliance (${data?.validation_issues?.length || 0})`,
            icon: AlertTriangle,
          },
          { id: "AUDIT", label: `Audit History (${audits.length})`, icon: History },
        ].map((t) => {
          const Icon = t.icon;
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTab(t.id as any)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors cursor-pointer ${
                active ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* TAB 1: ENTRY & LEDGER-WISE EDITOR */}
      {activeTab === "ENTRY" && (
        <Card className="p-4 space-y-4">
          {/* Category Pills & Controls */}
          <div className="flex flex-wrap gap-1.5">
            {CATEGORIES.map((c) => (
              <button
                key={c.key}
                type="button"
                onClick={() => setCategoryFilter(c.key)}
                className={`px-2.5 py-1 rounded-full text-xs font-medium border cursor-pointer transition-colors ${
                  categoryFilter === c.key
                    ? "bg-indigo-50 border-indigo-400 text-indigo-700 font-semibold"
                    : "bg-white border-slate-200 text-slate-600 hover:bg-slate-50"
                }`}
              >
                {c.label}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-3 justify-between">
            <div className="relative w-full md:w-72">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
              <Input
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search ledger name, code or group..."
                className="pl-8 h-8 text-xs"
              />
            </div>

            <div className="flex flex-wrap items-center gap-3 text-xs">
              <label className="flex items-center gap-1.5 text-slate-700 cursor-pointer">
                <input type="checkbox" checked={showZero} onChange={(e) => setShowZero(e.target.checked)} />
                Show ₹0.00 ledgers
              </label>

              <select
                value={entryMode}
                onChange={(e) => setEntryMode(e.target.value as any)}
                className="h-8 rounded-md border border-slate-300 bg-white px-2 text-xs text-slate-700"
              >
                <option value="FY_OPENING">Mode: New FY Opening (AS / Ind AS strict)</option>
                <option value="MID_YEAR_MIGRATION">Mode: Mid-Year System Migration</option>
              </select>

              <Input
                value={saveReason}
                onChange={(e) => setSaveReason(e.target.value)}
                placeholder="Audit reason / narration..."
                className="h-8 w-52 text-xs"
              />
            </div>
          </div>

          <div className="pt-table-root overflow-x-auto border border-[var(--pt-border)] rounded-[var(--pt-radius-card)] bg-[var(--pt-card)] shadow-[var(--pt-shadow-card)]">
            <table className="w-full text-[13.5px] pt-tabular">
              <thead className="pt-header-gradient">
                <tr className="h-[52px]">
                  <th className="py-3 px-4 text-left text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)]">Ledger Account</th>
                  <th className="py-3 px-4 text-left text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)]">Primary / Group</th>
                  <th className="py-3 px-4 text-right text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)] w-40">Opening Amount (₹)</th>
                  <th className="py-3 px-4 text-center text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)] w-28">Dr / Cr</th>
                  <th className="py-3 px-4 text-left text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)] w-52">Notes</th>
                  <th className="py-3 px-4 text-left text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)]">Source / Status</th>
                </tr>
                <tr>
                  <td colSpan={6} className="p-0"><div className="pt-header-accent-line w-full" /></td>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {isLoading ? (
                  <tr>
                    <td colSpan={6} className="py-8 text-center text-slate-500">
                      Loading ledger accounts...
                    </td>
                  </tr>
                ) : filteredAccounts.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="py-8 text-center text-slate-500">
                      No accounts match the selected filter.
                    </td>
                  </tr>
                ) : (
                  filteredAccounts.map((acc) => {
                    const ed = edits[acc.account_id] || { amount: "", type: acc.opening_balance_type, notes: "" };
                    const curAmt = parseFloat(ed.amount || "0") || 0;
                    const isModified =
                      Math.abs(curAmt - Number(acc.opening_balance || 0)) >= 0.01 ||
                      (curAmt > 0 && ed.type !== acc.opening_balance_type) ||
                      (ed.notes || "") !== (acc.notes || "");

                    return (
                      <tr key={acc.account_id} className={isModified ? "bg-amber-50/60" : "hover:bg-slate-50/70"}>
                        <td className="py-2 px-3">
                          <div className="font-semibold text-slate-900">{acc.account_name}</div>
                          <div className="text-[10px] font-mono text-slate-500">{acc.account_code}</div>
                        </td>
                        <td className="py-2 px-3">
                          <div className="font-medium text-slate-700">{acc.group_name}</div>
                          <div className="text-[10px] text-slate-500">{acc.primary_group_name}</div>
                        </td>
                        <td className="py-2 px-3">
                          <Input
                            type="number"
                            step="0.01"
                            min="0"
                            disabled={Boolean(data?.is_closed)}
                            value={ed.amount}
                            onChange={(e) =>
                              setEdits((prev) => ({
                                ...prev,
                                [acc.account_id]: { ...ed, amount: e.target.value },
                              }))
                            }
                            placeholder="0.00"
                            className="h-8 text-right font-mono text-xs"
                          />
                        </td>
                        <td className="py-2 px-3 text-center">
                          <div className="inline-flex rounded-md border border-slate-300 overflow-hidden">
                            {(["DR", "CR"] as const).map((side) => (
                              <button
                                key={side}
                                type="button"
                                disabled={Boolean(data?.is_closed)}
                                onClick={() =>
                                  setEdits((prev) => ({
                                    ...prev,
                                    [acc.account_id]: { ...ed, type: side },
                                  }))
                                }
                                className={`px-2.5 py-1 text-[11px] font-bold cursor-pointer ${
                                  ed.type === side
                                    ? side === "DR"
                                      ? "bg-blue-600 text-white"
                                      : "bg-emerald-600 text-white"
                                    : "bg-white text-slate-600 hover:bg-slate-100"
                                }`}
                              >
                                {side}
                              </button>
                            ))}
                          </div>
                        </td>
                        <td className="py-2 px-3">
                          <Input
                            disabled={Boolean(data?.is_closed)}
                            value={ed.notes}
                            onChange={(e) =>
                              setEdits((prev) => ({
                                ...prev,
                                [acc.account_id]: { ...ed, notes: e.target.value },
                              }))
                            }
                            placeholder="Optional remark"
                            className="h-8 text-xs"
                          />
                        </td>
                        <td className="py-2 px-3">
                          <div className="flex flex-wrap gap-1">
                            <Badge variant="neutral">{acc.source}</Badge>
                            {acc.is_nominal && curAmt > 0 && entryMode === "FY_OPENING" && (
                              <Badge variant="danger">Nominal</Badge>
                            )}
                            {acc.is_contra_nature && <Badge variant="warning">Contra</Badge>}
                          </div>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* TAB 2: GROUP SUMMARY */}
      {activeTab === "SUMMARY" && data && (
        <Card className="p-4">
          <h3 className="text-sm font-semibold text-slate-900 mb-3">
            Opening Balance Group Summary — FY {selectedFy}
          </h3>
          <div className="overflow-x-auto border border-slate-200 rounded-lg">
            <table className="w-full text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase text-[11px]">
                <tr>
                  <th className="py-2.5 px-3 text-left">Account Category</th>
                  <th className="py-2.5 px-3 text-center">Non-Zero Ledgers</th>
                  <th className="py-2.5 px-3 text-right">Total Debit (₹)</th>
                  <th className="py-2.5 px-3 text-right">Total Credit (₹)</th>
                  <th className="py-2.5 px-3 text-right">Net Position</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.category_summary.map((c) => (
                  <tr key={c.category_key} className="hover:bg-slate-50">
                    <td className="py-2.5 px-3 font-semibold text-slate-800">{c.category_label}</td>
                    <td className="py-2.5 px-3 text-center font-mono">{c.account_count}</td>
                    <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(c.total_debit)}</td>
                    <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(c.total_credit)}</td>
                    <td className="py-2.5 px-3 text-right font-mono font-bold">
                      {formatCurrency(c.net_balance)} {c.net_type !== "NIL" ? c.net_type : ""}
                    </td>
                  </tr>
                ))}
              </tbody>
              <tfoot className="bg-slate-100 font-bold border-t border-slate-300 font-mono">
                <tr>
                  <td className="py-2.5 px-3">TOTAL OPENING BALANCES</td>
                  <td className="py-2.5 px-3 text-center">{data.accounts.filter((a) => Number(a.opening_balance) > 0).length}</td>
                  <td className="py-2.5 px-3 text-right">{formatCurrency(data.total_debit)}</td>
                  <td className="py-2.5 px-3 text-right">{formatCurrency(data.total_credit)}</td>
                  <td className="py-2.5 px-3 text-right">
                    {data.is_balanced ? "BALANCED (₹0.00)" : `DIFF ${formatCurrency(data.difference)} ${data.excess_side}`}
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>
        </Card>
      )}

      {/* TAB 3: OPENING TRIAL BALANCE */}
      {activeTab === "TRIAL_BALANCE" && data && (
        <Card className="p-4">
          <h3 className="text-sm font-semibold text-slate-900 mb-3">
            Opening Trial Balance — FY {selectedFy} ({data.accounting_framework})
          </h3>
          <div className="overflow-x-auto border border-slate-200 rounded-lg">
            <table className="w-full text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase text-[11px]">
                <tr>
                  <th className="py-2.5 px-3 text-left">Particulars (Group / Ledger)</th>
                  <th className="py-2.5 px-3 text-left">Code</th>
                  <th className="py-2.5 px-3 text-right">Debit (₹)</th>
                  <th className="py-2.5 px-3 text-right">Credit (₹)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {trialBalanceGroups.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="py-8 text-center text-slate-500">
                      No non-zero opening balances entered for FY {selectedFy}.
                    </td>
                  </tr>
                ) : (
                  trialBalanceGroups.map((g) => (
                    <React.Fragment key={`${g.primary}-${g.group}`}>
                      <tr className="bg-slate-50/80 font-semibold text-slate-800">
                        <td className="py-2 px-3">
                          {g.primary} → {g.group}
                        </td>
                        <td className="py-2 px-3 text-slate-400">—</td>
                        <td className="py-2 px-3 text-right font-mono">{g.dr > 0 ? formatCurrency(g.dr) : "—"}</td>
                        <td className="py-2 px-3 text-right font-mono">{g.cr > 0 ? formatCurrency(g.cr) : "—"}</td>
                      </tr>
                      {g.rows.map((r) => (
                        <tr key={r.account_id} className="hover:bg-slate-50/50">
                          <td className="py-1.5 px-3 pl-7 text-slate-700">{r.account_name}</td>
                          <td className="py-1.5 px-3 font-mono text-[11px] text-slate-500">{r.account_code}</td>
                          <td className="py-1.5 px-3 text-right font-mono">
                            {r.opening_balance_type === "DR" ? formatCurrency(r.opening_balance) : "—"}
                          </td>
                          <td className="py-1.5 px-3 text-right font-mono">
                            {r.opening_balance_type === "CR" ? formatCurrency(r.opening_balance) : "—"}
                          </td>
                        </tr>
                      ))}
                    </React.Fragment>
                  ))
                )}
              </tbody>
              <tfoot className="bg-slate-100 font-bold border-t border-slate-300 font-mono">
                <tr>
                  <td colSpan={2} className="py-2.5 px-3">
                    GRAND TOTAL ({data.is_balanced ? "TALLIED" : `OUT OF BALANCE BY ${formatCurrency(data.difference)}`})
                  </td>
                  <td className="py-2.5 px-3 text-right">{formatCurrency(data.total_debit)}</td>
                  <td className="py-2.5 px-3 text-right">{formatCurrency(data.total_credit)}</td>
                </tr>
              </tfoot>
            </table>
          </div>
        </Card>
      )}

      {/* TAB 4: DEBIT / CREDIT DIFFERENCE & COMPLIANCE REPORT */}
      {activeTab === "DIFFERENCE" && data && (
        <Card className="p-4 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <div className="text-[11px] text-slate-500 uppercase font-semibold">Total Opening Debit</div>
              <div className="text-lg font-bold font-mono text-slate-900 mt-1">{formatCurrency(data.total_debit)}</div>
            </div>
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <div className="text-[11px] text-slate-500 uppercase font-semibold">Total Opening Credit</div>
              <div className="text-lg font-bold font-mono text-slate-900 mt-1">{formatCurrency(data.total_credit)}</div>
            </div>
            <div className={`p-3 rounded-lg border ${data.is_balanced ? "border-emerald-200 bg-emerald-50" : "border-red-200 bg-red-50"}`}>
              <div className="text-[11px] uppercase font-semibold text-slate-600">Dr / Cr Difference</div>
              <div className="text-lg font-bold font-mono mt-1">
                {formatCurrency(data.difference)} ({data.excess_side})
              </div>
            </div>
          </div>

          {data.validation_issues.length === 0 ? (
            <div className="p-6 text-center text-emerald-700 bg-emerald-50/50 border border-emerald-200 rounded-lg text-xs font-medium">
              Zero errors or compliance warnings under {data.accounting_framework}. Opening Trial Balance is ready.
            </div>
          ) : (
            <div className="space-y-2">
              {data.validation_issues.map((iss, idx) => (
                <div
                  key={`${iss.code}-${idx}`}
                  className={`p-3 rounded-lg border text-xs flex items-start gap-2.5 ${
                    iss.severity === "ERROR"
                      ? "bg-red-50 border-red-200 text-red-800"
                      : "bg-amber-50 border-amber-200 text-amber-800"
                  }`}
                >
                  <Badge variant={iss.severity === "ERROR" ? "danger" : "warning"}>{iss.severity}</Badge>
                  <div>
                    <div className="font-semibold">
                      {iss.code}
                      {iss.account_name ? ` — ${iss.account_name} (${iss.account_code})` : ""}
                    </div>
                    <div className="mt-0.5">{iss.message}</div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      {/* TAB 5: AUDIT HISTORY */}
      {activeTab === "AUDIT" && (
        <Card className="p-4">
          <h3 className="text-sm font-semibold text-slate-900 mb-3">Opening Balance Audit Trail — FY {selectedFy}</h3>
          <div className="overflow-x-auto border border-slate-200 rounded-lg">
            <table className="w-full text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase text-[11px]">
                <tr>
                  <th className="py-2.5 px-3 text-left">Timestamp</th>
                  <th className="py-2.5 px-3 text-left">Action</th>
                  <th className="py-2.5 px-3 text-left">Ledger Account</th>
                  <th className="py-2.5 px-3 text-right">Previous</th>
                  <th className="py-2.5 px-3 text-right">New</th>
                  <th className="py-2.5 px-3 text-left">Framework / Reason</th>
                  <th className="py-2.5 px-3 text-left">User</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {audits.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="py-8 text-center text-slate-500">
                      No opening balance audit events recorded yet for FY {selectedFy}.
                    </td>
                  </tr>
                ) : (
                  audits.map((a) => (
                    <tr key={a.id} className="hover:bg-slate-50">
                      <td className="py-2 px-3 font-mono text-[11px] text-slate-600">
                        {a.created_at ? formatDateTime12h(a.created_at) : "—"}
                      </td>
                      <td className="py-2 px-3">
                        <Badge variant="neutral">{a.action}</Badge>
                      </td>
                      <td className="py-2 px-3">
                        <div className="font-semibold text-slate-800">{a.account_name || "FY Configuration"}</div>
                        {a.account_code && <div className="text-[10px] font-mono text-slate-500">{a.account_code}</div>}
                      </td>
                      <td className="py-2 px-3 text-right font-mono">
                        {formatCurrency(a.previous_balance)} {a.previous_type}
                      </td>
                      <td className="py-2 px-3 text-right font-mono font-semibold">
                        {formatCurrency(a.new_balance)} {a.new_type}
                      </td>
                      <td className="py-2 px-3">
                        <div className="text-slate-700">{a.reason || "—"}</div>
                        {a.accounting_framework && (
                          <div className="text-[10px] text-slate-500">{a.accounting_framework}</div>
                        )}
                      </td>
                      <td className="py-2 px-3 text-slate-700">{a.user_name || "System"}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* CARRY FORWARD MODAL */}
      {showCarryModal && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl shadow-xl max-w-3xl w-full max-h-[85vh] overflow-y-auto p-5 space-y-4">
            <div className="flex items-center justify-between border-b pb-3">
              <div>
                <h3 className="text-base font-bold text-slate-900">Carry Forward Closing Balances → FY {selectedFy}</h3>
                <p className="text-xs text-slate-500">
                  Transfers previous FY Balance Sheet accounts & Net P&amp;L to Retained Earnings / Capital per {data?.accounting_framework}.
                </p>
              </div>
              <button type="button" onClick={() => setShowCarryModal(false)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-slate-700 block mb-1">Source Financial Year</label>
                <select
                  value={carryFromFy}
                  onChange={(e) => setCarryFromFy(e.target.value)}
                  className="w-full h-9 rounded-lg border border-slate-300 px-2.5 text-xs"
                >
                  {fyOptions.map((fy) => (
                    <option key={fy} value={fy}>
                      FY {fy}
                    </option>
                  ))}
                </select>
              </div>
              <label className="flex items-center gap-2 text-xs text-slate-700 pt-5">
                <input type="checkbox" checked={closeSourceFy} onChange={(e) => setCloseSourceFy(e.target.checked)} />
                Close &amp; Lock Source FY {carryFromFy} after carry-forward
              </label>
            </div>

            {carryPreview && (
              <div className="space-y-3 border rounded-lg p-3 bg-slate-50 text-xs">
                <div className="flex flex-wrap justify-between gap-2 font-semibold">
                  <span>
                    Net Profit/Loss Transferred to {carryPreview.profit_transfer_account_name}:{" "}
                    {formatCurrency(carryPreview.net_profit_transferred)} {carryPreview.profit_transfer_type}
                  </span>
                  <span>
                    Dr {formatCurrency(carryPreview.total_debit)} | Cr {formatCurrency(carryPreview.total_credit)}
                  </span>
                </div>
                <div className="max-h-56 overflow-y-auto border bg-white rounded">
                  <table className="w-full text-xs">
                    <thead className="bg-slate-50 border-b text-[11px] text-slate-600">
                      <tr>
                        <th className="py-1.5 px-2 text-left">Ledger</th>
                        <th className="py-1.5 px-2 text-left">Group</th>
                        <th className="py-1.5 px-2 text-right">Amount</th>
                        <th className="py-1.5 px-2 text-center">Dr/Cr</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y">
                      {carryPreview.lines.map((l) => (
                        <tr key={l.account_id}>
                          <td className="py-1.5 px-2 font-medium">{l.account_name}</td>
                          <td className="py-1.5 px-2 text-slate-500">{l.group_name}</td>
                          <td className="py-1.5 px-2 text-right font-mono">{formatCurrency(l.opening_balance)}</td>
                          <td className="py-1.5 px-2 text-center font-bold">{l.opening_balance_type}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            <div className="flex justify-end gap-2 pt-2 border-t">
              <Button type="button" variant="outline" onClick={() => setShowCarryModal(false)}>
                Cancel
              </Button>
              <Button type="button" variant="outline" disabled={carryLoading} onClick={handlePreviewCarryForward}>
                {carryLoading ? "Calculating..." : "Preview Closing Balances"}
              </Button>
              {carryPreview && carryPreview.is_balanced && (
                <Button type="button" disabled={carryLoading} onClick={handlePostCarryForward}>
                  Confirm &amp; Carry Forward
                </Button>
              )}
            </div>
          </div>
        </div>
      )}

      {/* IMPORT / MIGRATION CSV MODAL */}
      {showImportModal && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full p-5 space-y-4">
            <div className="flex items-center justify-between border-b pb-3">
              <div>
                <h3 className="text-base font-bold text-slate-900">Import Opening Balances (CSV / Legacy Migration)</h3>
                <p className="text-xs text-slate-500">Format: account_code,account_name,opening_balance,DR|CR,notes</p>
              </div>
              <button type="button" onClick={() => setShowImportModal(false)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>

            <input
              type="file"
              accept=".csv,.txt"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (!file) return;
                file.text().then((t) => setCsvText(t));
              }}
              className="text-xs"
            />
            <textarea
              value={csvText}
              onChange={(e) => setCsvText(e.target.value)}
              rows={7}
              className="w-full rounded-lg border border-slate-300 p-2.5 font-mono text-xs"
            />

            {importPreview && (
              <div className="p-3 rounded-lg border bg-slate-50 text-xs space-y-1">
                <div className="font-semibold">
                  Matched: {importPreview.matched_count} | Unmatched: {importPreview.unmatched_rows?.length || 0} | Dr:{" "}
                  {formatCurrency(importPreview.total_debit)} | Cr: {formatCurrency(importPreview.total_credit)} | Diff:{" "}
                  {formatCurrency(importPreview.difference)}
                </div>
                {importPreview.issues?.slice(0, 4).map((iss: ValidationIssue, i: number) => (
                  <div key={i} className={iss.severity === "ERROR" ? "text-red-700" : "text-amber-700"}>
                    [{iss.severity}] {iss.message}
                  </div>
                ))}
              </div>
            )}

            <div className="flex justify-end gap-2 pt-2 border-t">
              <Button type="button" variant="outline" onClick={() => setShowImportModal(false)}>
                Cancel
              </Button>
              <Button type="button" variant="outline" disabled={importLoading} onClick={() => handleImport(true)}>
                Validate Dry-Run
              </Button>
              <Button type="button" disabled={importLoading} onClick={() => handleImport(false)}>
                Import &amp; Post
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* NEW LEDGER ACCOUNT MODAL */}
      {showNewAccModal && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <form onSubmit={handleCreateAccount} className="bg-white rounded-xl shadow-xl max-w-md w-full p-5 space-y-3">
            <div className="flex items-center justify-between border-b pb-2.5">
              <h3 className="text-sm font-bold text-slate-900">Create Ledger Account</h3>
              <button type="button" onClick={() => setShowNewAccModal(false)} className="text-slate-400 hover:text-slate-700">
                <X className="w-4 h-4" />
              </button>
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-700 block mb-1">Account Name</label>
              <Input value={newAcc.name} onChange={(e) => setNewAcc({ ...newAcc, name: e.target.value })} required />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-700 block mb-1">Account Code</label>
              <Input value={newAcc.code} onChange={(e) => setNewAcc({ ...newAcc, code: e.target.value })} placeholder="e.g. ACC_STOCK_DIESEL" required />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-700 block mb-1">Accounting Group</label>
              <select
                value={newAcc.group_id}
                onChange={(e) => setNewAcc({ ...newAcc, group_id: e.target.value })}
                required
                className="w-full h-9 rounded-lg border border-slate-300 px-2.5 text-xs"
              >
                <option value="">Select Group...</option>
                {groups.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.name} ({g.code})
                  </option>
                ))}
              </select>
            </div>
            <div className="flex justify-end gap-2 pt-2 border-t">
              <Button type="button" variant="outline" onClick={() => setShowNewAccModal(false)}>
                Cancel
              </Button>
              <Button type="submit">Create Ledger</Button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
