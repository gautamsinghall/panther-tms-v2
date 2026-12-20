"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect } from "react";
import { ChevronRight, Download, Printer, RefreshCw, CheckCircle2, AlertTriangle } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Card } from "@/components/ui/card";
import { formatCurrency } from "@/lib/utils";
import { apiClient } from "@/lib/api-client";

interface AccountItem {
  account_id: number;
  account_code: string;
  account_name: string;
  amount: number;
}

interface GroupItem {
  group_name: string;
  accounts: AccountItem[];
  group_total: number;
}

interface BalanceSheetResponse {
  as_of_date: string;
  asset_groups: GroupItem[];
  total_assets: number;
  liability_groups: GroupItem[];
  total_liabilities: number;
  equity_groups: GroupItem[];
  net_profit_transferred: number;
  total_equity: number;
  total_liabilities_and_equity: number;
  difference: number;
  is_balanced: boolean;
}

function AccountGroups({ groups }: { groups: GroupItem[] }) {
  return (
    <div className="divide-y divide-gray-100">
      {groups?.map(group => <AccountGroup key={group.group_name} group={group} />)}
    </div>
  );
}

function AccountGroup({ group }: { group: GroupItem }) {
  const [expanded, setExpanded] = useState(false);
  const hasAccounts = !!group.accounts?.length;

  return (
    <div className="py-1 text-xs">
      <button
        type="button"
        disabled={!hasAccounts}
        aria-expanded={hasAccounts ? expanded : undefined}
        onClick={() => setExpanded(open => !open)}
        className="flex w-full items-center gap-2 rounded-lg py-3 pl-2 text-left font-semibold text-gray-800 transition-colors enabled:hover:bg-gray-50 focus-visible:ring-2 focus-visible:ring-primary aria-expanded:bg-primary-50 aria-expanded:text-primary-700 print:pl-0"
      >
        {hasAccounts && (
          <ChevronRight aria-hidden="true" className={`h-4 w-4 shrink-0 text-primary motion-safe:transition-transform print:hidden ${expanded ? "rotate-90" : ""}`} />
        )}
        <span className="min-w-0 flex-1 break-words">{group.group_name}</span>
        <span className="shrink-0 font-mono">{formatCurrency(Number(group.group_total))}</span>
      </button>
      <div className={`ml-4 border-l border-primary-100 pl-4 text-gray-600 print:block ${expanded ? "" : "hidden"}`}>
        {group.accounts?.map(account => (
          <div key={account.account_id} className="flex justify-between gap-2 py-1.5">
            <span className="min-w-0 break-words">{account.account_name}</span>
            <span className="shrink-0 font-mono text-gray-900">{formatCurrency(Number(account.amount))}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function BalanceSheetPage() {
  const [bsData, setBsData] = useState<BalanceSheetResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  async function loadBalanceSheet() {
    setIsLoading(true);
    setError(null);
    try {
      const data = await apiClient<BalanceSheetResponse>("/api/v1/reports/balance-sheet", { skipCache: true });
      setBsData(data);
    } catch (err: any) {
      setError(err?.message || "Failed to load Balance Sheet");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadBalanceSheet();
    const handleOfficeChange = () => loadBalanceSheet();
    window.addEventListener("panther_office_changed", handleOfficeChange);
    return () => window.removeEventListener("panther_office_changed", handleOfficeChange);
  }, []);

  async function handleExport() {
    setIsExporting(true);
    try {
      const job = await apiClient<any>("/api/v1/reports/export", {
        method: "POST",
        body: JSON.stringify({ report_name: "balance-sheet", format: "csv" }),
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

  return (
    <div className="space-y-6">
      <PageHeader
        title="Balance Sheet"
        description="Statement of assets, liabilities, and equity reserves from real ledger accounts."
        breadcrumbs={[
          { label: "Reports", href: "/reports/daybook" },
          { label: "Balance Sheet" },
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
            onClick: loadBalanceSheet,
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            variant: "outline",
            onClick: () => window.print(),
          },
        ]}
      />

      {/* Balance Equilibrium Banner */}
      {bsData && (
        <div className={`p-4 rounded-xl border flex items-center justify-between ${
          bsData.is_balanced
            ? "bg-[#ECFDF3] border-[#A6F4C5] text-[#027A48] dark:bg-emerald-950/40 dark:border-emerald-800/60 dark:text-emerald-300"
            : "bg-[#FEF3F2] border-[#FECDCA] text-[#B42318] dark:bg-rose-950/40 dark:border-rose-800/60 dark:text-rose-300"
        }`}>
          <div className="flex items-center gap-3">
            {bsData.is_balanced ? (
              <CheckCircle2 className="w-5 h-5 text-[#12B76A] shrink-0" />
            ) : (
              <AlertTriangle className="w-5 h-5 text-[#F04438] shrink-0" />
            )}
            <div>
              <h4 className="text-sm font-semibold">
                {bsData.is_balanced
                  ? "Balance Sheet Ties Out (Assets = Liabilities + Equity)"
                  : "Balance Sheet Out of Balance"}
              </h4>
              <p className="text-xs opacity-90">
                {bsData.is_balanced
                  ? `Total Assets ${formatCurrency(Number(bsData.total_assets))} exactly balance with Total Liabilities & Equity ${formatCurrency(Number(bsData.total_liabilities_and_equity))} as of ${bsData.as_of_date}.`
                  : `Variance of ${formatCurrency(Number(bsData.difference))} detected.`}
              </p>
            </div>
          </div>
          <div className="text-xs font-semibold">
            <span>As of: {bsData.as_of_date}</span>
          </div>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
          {error}
        </div>
      )}

      {isLoading && (
        <div className="p-12 text-center text-sm text-[#667085]">
          Computing real balance sheet from ledger entries...
        </div>
      )}

      {!isLoading && bsData && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Liabilities & Equity */}
          <Card className="p-6 space-y-5 bg-white border border-[#E4E7EC] shadow-xs">
            <div className="pb-3 border-b border-[#E4E7EC] flex justify-between items-center">
              <span className="font-bold text-sm text-[#172033] uppercase tracking-wide">
                Capital & Liabilities
              </span>
              <span className="text-xs font-semibold text-[#667085]">Amount (₹)</span>
            </div>

            {/* Equity Section */}
            <div className="space-y-3">
              <div className="text-xs font-bold text-[#172033] uppercase tracking-wider text-[11px] text-[#475467]">
                Equity & Reserves
              </div>
              <AccountGroups groups={bsData.equity_groups} />
              <div className="flex justify-between text-xs py-1 pl-2 bg-[#F8FAFC] rounded px-2">
                <span className="font-semibold text-[#344054]">Net Profit / (Loss) for Period</span>
                <span className={`font-mono font-bold ${bsData.net_profit_transferred >= 0 ? "text-emerald-700" : "text-rose-700"}`}>
                  {formatCurrency(Number(bsData.net_profit_transferred))}
                </span>
              </div>
            </div>

            {/* Liabilities Section */}
            <div className="space-y-3 pt-3 border-t border-[#F2F4F7]">
              <div className="text-xs font-bold text-[#172033] uppercase tracking-wider text-[11px] text-[#475467]">
                Liabilities
              </div>
              <AccountGroups groups={bsData.liability_groups} />
              {bsData.liability_groups?.length === 0 && (
                <div className="text-xs text-[#98A2B3] italic pl-2">No liabilities recorded</div>
              )}
            </div>

            {/* Total Liabilities & Equity */}
            <div className="pt-4 border-t-2 border-[#172033] flex justify-between items-center text-sm font-bold text-[#172033]">
              <span>Total Liabilities & Equity</span>
              <span className="font-mono font-black text-base text-[#027A48]">
                {formatCurrency(Number(bsData.total_liabilities_and_equity))}
              </span>
            </div>
          </Card>

          {/* Assets */}
          <Card className="p-6 space-y-5 bg-white border border-[#E4E7EC] shadow-xs">
            <div className="pb-3 border-b border-[#E4E7EC] flex justify-between items-center">
              <span className="font-bold text-sm text-[#172033] uppercase tracking-wide">
                Assets
              </span>
              <span className="text-xs font-semibold text-[#667085]">Amount (₹)</span>
            </div>

            <div>
              <AccountGroups groups={bsData.asset_groups} />
              {bsData.asset_groups?.length === 0 && (
                <div className="text-xs text-[#98A2B3] italic">No assets recorded</div>
              )}
            </div>

            {/* Total Assets */}
            <div className="pt-4 border-t-2 border-[#172033] flex justify-between items-center text-sm font-bold text-[#172033]">
              <span>Total Assets</span>
              <span className="font-mono font-black text-base text-[#027A48]">
                {formatCurrency(Number(bsData.total_assets))}
              </span>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
