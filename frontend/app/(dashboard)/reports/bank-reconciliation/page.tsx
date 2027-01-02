"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect, useMemo, useCallback } from "react";
import { CheckCircle2, Download, History, Landmark, Printer, RefreshCw, RotateCcw } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef } from "@/types/table";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { formatCurrency, formatDate } from "@/lib/utils";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice, getStoredAuth } from "@/lib/auth";
import { StatusBadge } from "@/components/ui/badge";

interface BankReconAccountOption {
  id: number;
  account_id: number;
  bank_name: string;
  custom_bank_name?: string | null;
  account_number_masked: string;
  account_type: string;
  ifsc_code: string;
  issuing_office_id: number;
  issuing_office_name?: string | null;
  is_default: boolean;
  is_active: boolean;
}

interface BankReconAuditItem {
  action: string;
  actor_name: string;
  created_at: string;
  clearance_date?: string | null;
  reason?: string | null;
}

interface BankReconTransaction {
  id: number;
  entry_date: string;
  voucher_id: number;
  voucher_number: string;
  voucher_type: string;
  party_name?: string;
  reference_number?: string;
  deposit_amount: number;
  withdrawal_amount: number;
  narration?: string;
  is_cleared: boolean;
  clearance_date?: string | null;
  cleared_at?: string | null;
  cleared_by_name?: string | null;
  audit_trail?: BankReconAuditItem[];
}

interface BankReconciliationResponse {
  account_id: number;
  company_bank_account_id?: number | null;
  account_name: string;
  from_date?: string | null;
  as_of_date: string;
  balance_as_per_books: number;
  unpresented_cheques: number;
  uncredited_cheques: number;
  computed_bank_statement_balance: number;
  cleared_balance: number;
  cleared_count: number;
  uncleared_count: number;
  bank_accounts: BankReconAccountOption[];
  transactions: BankReconTransaction[];
}

function getSelectionStorageKey() {
  const auth = getStoredAuth();
  const office = getActiveOffice();
  return `panther_brs_selected_cba_${auth?.companyCode || "default"}_${office?.id || "all"}`;
}

export default function BankReconciliationPage() {
  const [data, setData] = useState<BankReconciliationResponse | null>(null);
  const [selectedBankId, setSelectedBankId] = useState<string>("");
  const [fromDate, setFromDate] = useState<string>("");
  const [asOfDate, setAsOfDate] = useState<string>(new Date().toISOString().split("T")[0]);
  const [statusFilter, setStatusFilter] = useState<"ALL" | "UNCLEARED" | "CLEARED">("ALL");
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [busyEntryId, setBusyEntryId] = useState<number | null>(null);
  const [clearTarget, setClearTarget] = useState<BankReconTransaction | null>(null);
  const [clearDateInput, setClearDateInput] = useState<string>("");
  const [historyTarget, setHistoryTarget] = useState<BankReconTransaction | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [setupRequired, setSetupRequired] = useState(false);

  const loadBankRecon = useCallback(
    async (explicitCbaId?: string, overrideFrom?: string, overrideAsOf?: string) => {
      setIsLoading(true);
      setError(null);
      setSetupRequired(false);
      try {
        const stored = typeof window !== "undefined" ? localStorage.getItem(getSelectionStorageKey()) || "" : "";
        const cbaId = explicitCbaId !== undefined ? explicitCbaId : (selectedBankId || stored);
        const params = new URLSearchParams();
        if (cbaId) params.set("company_bank_account_id", cbaId);
        const effFrom = overrideFrom !== undefined ? overrideFrom : fromDate;
        const effAsOf = overrideAsOf !== undefined ? overrideAsOf : asOfDate;
        if (effFrom) params.set("from_date", effFrom);
        if (effAsOf) params.set("as_of_date", effAsOf);

        const qs = params.toString();
        const res = await apiClient<BankReconciliationResponse>(
          `/api/v1/reports/bank-reconciliation${qs ? `?${qs}` : ""}`
        );
        setData(res);
        if (res.company_bank_account_id) {
          const idStr = String(res.company_bank_account_id);
          setSelectedBankId(idStr);
          if (typeof window !== "undefined") {
            localStorage.setItem(getSelectionStorageKey(), idStr);
          }
        }
      } catch (err: any) {
        const message = err.message || "Failed to load Bank Reconciliation";
        // If stored ID no longer exists in this office/tenant, retry with default
        if (explicitCbaId === undefined && selectedBankId === "" && typeof window !== "undefined" && localStorage.getItem(getSelectionStorageKey())) {
          localStorage.removeItem(getSelectionStorageKey());
          return loadBankRecon("", overrideFrom, overrideAsOf);
        }
        if (err?.status === 404 || message.toLowerCase().includes("bank account")) {
          setSetupRequired(true);
          setData(null);
        } else {
          setError(message);
        }
      } finally {
        setIsLoading(false);
      }
    },
    [selectedBankId, fromDate, asOfDate]
  );

  useEffect(() => {
    loadBankRecon();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSelectBank = (cbaId: string) => {
    setSelectedBankId(cbaId);
    if (typeof window !== "undefined") {
      if (cbaId) localStorage.setItem(getSelectionStorageKey(), cbaId);
      else localStorage.removeItem(getSelectionStorageKey());
    }
    loadBankRecon(cbaId);
  };

  async function handleConfirmClear() {
    if (!clearTarget) return;
    setBusyEntryId(clearTarget.id);
    try {
      await apiClient<BankReconTransaction>(`/api/v1/reports/bank-reconciliation/entries/${clearTarget.id}/clear`, {
        method: "POST",
        body: JSON.stringify({ clearance_date: clearDateInput || clearTarget.entry_date }),
      });
      toast.success(`Marked ${clearTarget.voucher_number} as cleared`);
      setClearTarget(null);
      await loadBankRecon(selectedBankId);
    } catch (err: any) {
      toast.error(err.message || "Failed to mark entry cleared");
    } finally {
      setBusyEntryId(null);
    }
  }

  async function handleUnclear(row: BankReconTransaction) {
    setBusyEntryId(row.id);
    try {
      await apiClient<BankReconTransaction>(`/api/v1/reports/bank-reconciliation/entries/${row.id}/unclear`, {
        method: "POST",
        body: JSON.stringify({ reason: "Unmarked in Bank Reconciliation" }),
      });
      toast.success(`Marked ${row.voucher_number} as uncleared`);
      await loadBankRecon(selectedBankId);
    } catch (err: any) {
      toast.error(err.message || "Failed to unmark entry");
    } finally {
      setBusyEntryId(null);
    }
  }

  async function handleExport() {
    setIsExporting(true);
    try {
      const job = await apiClient<any>("/api/v1/reports/export", {
        method: "POST",
        body: JSON.stringify({
          report_name: "ledger",
          format: "csv",
          filters: {
            account_id: data?.account_id,
            from_date: fromDate || undefined,
            to_date: asOfDate || undefined,
          },
        }),
      });
      if (job.download_url) {
        window.open(job.download_url, "_blank");
      }
    } catch (err: any) {
      toast.error("Export failed: " + err.message);
    } finally {
      setIsExporting(false);
    }
  }

  const filteredTransactions = useMemo(() => {
    const txs = data?.transactions || [];
    if (statusFilter === "UNCLEARED") return txs.filter((t) => !t.is_cleared);
    if (statusFilter === "CLEARED") return txs.filter((t) => t.is_cleared);
    return txs;
  }, [data, statusFilter]);

  const columns: ColumnDef<BankReconTransaction>[] = [
    {
      key: "entry_date",
      header: "Date",
      sortable: true,
      cell: (row) => <span className="text-xs text-slate-600 dark:text-slate-300">{formatDate(row.entry_date)}</span>,
    },
    {
      key: "voucher_number",
      header: "Voucher #",
      sortable: true,
      cell: (row) => (
        <span className="font-mono font-semibold text-xs text-slate-900 dark:text-white">
          {row.voucher_number}
        </span>
      ),
    },
    {
      key: "voucher_type",
      header: "Type",
      cell: (row) => (
        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-[#202025] text-slate-800 dark:text-slate-200 font-medium border border-slate-200 dark:border-[#303036]">
          {row.voucher_type.replace(/_/g, " ")}
        </span>
      ),
    },
    {
      key: "narration",
      header: "Particulars / Party",
      cell: (row) => (
        <div>
          {row.party_name && (
            <div className="font-semibold text-xs text-slate-900 dark:text-white">{row.party_name}</div>
          )}
          <div className="text-[11px] text-slate-500 dark:text-slate-400 truncate max-w-xs">
            {row.reference_number ? `Ref: ${row.reference_number} · ` : ""}
            {row.narration || "Bank posting"}
          </div>
        </div>
      ),
    },
    {
      key: "deposit_amount",
      header: "Deposit (Dr) (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-emerald-600 dark:text-emerald-400 font-medium">
          {Number(row.deposit_amount) > 0 ? formatCurrency(Number(row.deposit_amount)) : "-"}
        </span>
      ),
    },
    {
      key: "withdrawal_amount",
      header: "Withdrawal (Cr) (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-rose-600 dark:text-rose-400 font-medium">
          {Number(row.withdrawal_amount) > 0 ? formatCurrency(Number(row.withdrawal_amount)) : "-"}
        </span>
      ),
    },
    {
      key: "is_cleared",
      header: "Clearance Status",
      cell: (row) => {
        const latestAudit = row.audit_trail?.[0];
        return (
          <div className="flex flex-col gap-0.5">
            <StatusBadge
              status={row.is_cleared ? "Cleared" : "Uncleared"}
              variant={row.is_cleared ? "reconciled" : "pending"}
              className="whitespace-nowrap w-fit"
            />
            {row.is_cleared && row.clearance_date && (
              <span className="text-[10px] text-slate-500 dark:text-slate-400">
                {formatDate(row.clearance_date)}
                {row.cleared_by_name ? ` · ${row.cleared_by_name}` : ""}
              </span>
            )}
            {!row.is_cleared && latestAudit && (
              <span className="text-[10px] text-amber-700 dark:text-amber-400">
                {latestAudit.action === "BANK_ENTRY_MARKED_UNCLEARED" ? "Unmarked" : "Updated"} by {latestAudit.actor_name} · {formatDate(latestAudit.created_at)}
              </span>
            )}
            {(row.audit_trail?.length || 0) > 0 && (
              <button
                type="button"
                onClick={() => setHistoryTarget(row)}
                className="inline-flex items-center gap-1 text-[10px] font-medium text-indigo-600 dark:text-indigo-400 hover:underline w-fit mt-0.5"
              >
                <History className="w-3 h-3" />
                History ({row.audit_trail!.length})
              </button>
            )}
          </div>
        );
      },
    },
    {
      key: "actions",
      header: "Action",
      align: "right",
      cell: (row) =>
        row.is_cleared ? (
          <Button
            size="sm"
            variant="outline"
            disabled={busyEntryId === row.id}
            onClick={() => handleUnclear(row)}
            className="h-7 px-2.5 text-xs gap-1"
          >
            <RotateCcw className="w-3 h-3" />
            Unmark
          </Button>
        ) : (
          <Button
            size="sm"
            variant="outline"
            disabled={busyEntryId === row.id}
            onClick={() => {
              setClearTarget(row);
              setClearDateInput(row.entry_date);
            }}
            className="h-7 px-2.5 text-xs gap-1 text-emerald-700 border-emerald-200 hover:bg-emerald-50 dark:text-emerald-400 dark:border-emerald-800 dark:hover:bg-emerald-950/40"
          >
            <CheckCircle2 className="w-3 h-3" />
            Mark Cleared
          </Button>
        ),
    },
  ];

  const bankOptions = data?.bank_accounts || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Bank Reconciliation"
        description="Reconcile company bank ledger postings against bank statements and clearance dates."
        breadcrumbs={[
          { label: "Reports", href: "/reports/daybook" },
          { label: "Bank Reconciliation" },
        ]}
        primaryAction={{
          label: isExporting ? "Exporting..." : "Export CSV",
          icon: <Download className="w-4 h-4" />,
          onClick: handleExport,
          disabled: isExporting,
        }}
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: () => loadBankRecon(selectedBankId),
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            variant: "outline",
            onClick: () => window.print(),
          },
        ]}
      />

      {/* Bank Account Selector & Filters */}
      <Card className="p-4 bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036]">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 items-end">
          <div className="sm:col-span-2 lg:col-span-1">
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
              Bank Account
            </label>
            <div className="relative">
              <Landmark className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
              <select
                aria-label="Bank Account"
                value={selectedBankId}
                onChange={(e) => handleSelectBank(e.target.value)}
                disabled={bankOptions.length === 0}
                className="w-full h-9 pl-9 pr-3 text-xs font-medium rounded-lg border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              >
                {bankOptions.length === 0 ? (
                  <option value="">{data?.account_name || "No company bank account"}</option>
                ) : (
                  bankOptions.map((ba) => (
                    <option key={ba.id} value={String(ba.id)}>
                      {(ba.custom_bank_name || ba.bank_name)} ({ba.account_number_masked})
                      {ba.is_default ? " ★" : ""}
                    </option>
                  ))
                )}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
              From Date
            </label>
            <input
              type="date"
              value={fromDate}
              onChange={(e) => {
                const v = e.target.value;
                setFromDate(v);
                loadBankRecon(selectedBankId, v, asOfDate);
              }}
              className="w-full h-9 px-3 text-xs font-medium rounded-lg border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
            />
          </div>

          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
              As of Date
            </label>
            <input
              type="date"
              value={asOfDate}
              onChange={(e) => {
                const v = e.target.value;
                setAsOfDate(v);
                loadBankRecon(selectedBankId, fromDate, v);
              }}
              className="w-full h-9 px-3 text-xs font-medium rounded-lg border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
            />
          </div>

          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
              Status Filter
            </label>
            <select
              aria-label="Clearance Status Filter"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as any)}
              className="w-full h-9 px-3 text-xs font-medium rounded-lg border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
            >
              <option value="ALL">All Entries ({data?.transactions.length ?? 0})</option>
              <option value="UNCLEARED">Uncleared ({data?.uncleared_count ?? 0})</option>
              <option value="CLEARED">Cleared ({data?.cleared_count ?? 0})</option>
            </select>
          </div>
        </div>
      </Card>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 text-red-700 dark:text-red-300 text-sm">
          {error}
        </div>
      )}

      {data && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="p-4 bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036]">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
              Balance as per Books
            </span>
            <div className="text-xl font-bold font-mono text-slate-900 dark:text-white mt-1">
              {formatCurrency(data.balance_as_per_books)}
            </div>
            <span className="text-[11px] text-slate-500 dark:text-slate-400 block mt-1 truncate">
              {data.account_name}
            </span>
          </Card>

          <Card className="p-4 bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036]">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
              Cleared Bank Balance
            </span>
            <div className="text-xl font-bold font-mono text-emerald-700 dark:text-emerald-400 mt-1">
              {formatCurrency(data.computed_bank_statement_balance)}
            </div>
            <span className="text-[11px] text-slate-500 dark:text-slate-400 block mt-1 font-medium">
              {data.uncleared_count === 0
                ? `All entries reconciled as of ${formatDate(data.as_of_date)}`
                : `${data.uncleared_count} uncleared item(s) pending`}
            </span>
          </Card>

          <Card className="p-4 bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036]">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
              Uncleared Deposits
            </span>
            <div className="text-xl font-bold font-mono text-amber-600 dark:text-amber-400 mt-1">
              {formatCurrency(Number(data.uncredited_cheques || 0))}
            </div>
            <span className="text-[11px] text-slate-500 dark:text-slate-400 block mt-1">
              Receipts / transfers not yet credited in bank
            </span>
          </Card>

          <Card className="p-4 bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036]">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
              Uncleared Withdrawals
            </span>
            <div className="text-xl font-bold font-mono text-rose-600 dark:text-rose-400 mt-1">
              {formatCurrency(Number(data.unpresented_cheques || 0))}
            </div>
            <span className="text-[11px] text-slate-500 dark:text-slate-400 block mt-1">
              Payments / cheques issued not yet debited
            </span>
          </Card>
        </div>
      )}

      <DataTable
        columns={columns}
        data={filteredTransactions}
        isLoading={isLoading}
        isError={Boolean(error)}
        errorMessage={error}
        onRetry={() => loadBankRecon(selectedBankId)}
        searchPlaceholder="Filter bank transactions by voucher number..."
        searchColumn="voucher_number"
        emptyKind={setupRequired ? "not-configured" : "no-records"}
        emptyMessage={setupRequired ? "No operating bank account configured" : "No bank transactions to reconcile"}
        emptySubtext={
          setupRequired
            ? "Create a company bank account before running bank reconciliation."
            : "No posted transactions match the selected bank account and filters."
        }
        emptyAction={setupRequired ? { label: "Open Bank Accounts", onClick: () => (window.location.href = "/accounts/bank-accounts") } : undefined}
      />

      {/* Clearance Audit History Modal */}
      {historyTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] p-5 shadow-xl space-y-4">
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">Reconciliation History</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                {historyTarget.voucher_number} · {formatCurrency(Number(historyTarget.deposit_amount) || Number(historyTarget.withdrawal_amount))}
              </p>
            </div>
            <div className="max-h-64 overflow-y-auto divide-y divide-slate-100 dark:divide-[#303036]">
              {(historyTarget.audit_trail || []).map((item, idx) => (
                <div key={idx} className="py-2.5 text-xs space-y-0.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-slate-900 dark:text-white">
                      {item.action === "BANK_ENTRY_MARKED_CLEARED" ? "Marked Cleared" : "Unmarked (Uncleared)"}
                    </span>
                    <span className="text-[11px] text-slate-500 dark:text-slate-400">
                      {new Date(item.created_at).toLocaleString()}
                    </span>
                  </div>
                  <div className="text-slate-600 dark:text-slate-300">
                    By {item.actor_name}
                    {item.clearance_date ? ` · Clearance date: ${formatDate(item.clearance_date)}` : ""}
                  </div>
                  {item.reason && (
                    <div className="text-[11px] text-slate-500 dark:text-slate-400">{item.reason}</div>
                  )}
                </div>
              ))}
            </div>
            <div className="flex justify-end pt-1">
              <Button variant="outline" size="sm" onClick={() => setHistoryTarget(null)}>
                Close
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Mark Cleared Date Modal */}
      {clearTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] p-5 shadow-xl space-y-4">
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">Mark Entry Cleared</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                {clearTarget.voucher_number} · {formatCurrency(Number(clearTarget.deposit_amount) || Number(clearTarget.withdrawal_amount))}
              </p>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Bank Clearance Date
              </label>
              <input
                type="date"
                value={clearDateInput}
                min={clearTarget.entry_date}
                onChange={(e) => setClearDateInput(e.target.value)}
                className="w-full h-10 px-3 text-sm rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white"
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <Button variant="outline" size="sm" onClick={() => setClearTarget(null)}>
                Cancel
              </Button>
              <Button
                size="sm"
                disabled={busyEntryId === clearTarget.id || !clearDateInput}
                onClick={handleConfirmClear}
              >
                {busyEntryId === clearTarget.id ? "Saving..." : "Confirm Cleared"}
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
