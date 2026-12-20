"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect } from "react";
import { ChevronRight, Download, Printer, CheckCircle2, AlertTriangle, RefreshCw } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef } from "@/types/table";
import { formatCurrency } from "@/lib/utils";
import { apiClient } from "@/lib/api-client";

interface TrialBalanceAccount {
  account_id: number;
  account_code: string;
  account_name: string;
  debit_balance: number;
  credit_balance: number;
  group_name?: string;
  primary_group_name?: string;
}

interface TrialBalanceGroup {
  group_id: number;
  group_name: string;
  group_code: string;
  accounts: TrialBalanceAccount[];
  group_debit: number;
  group_credit: number;
}

interface TrialBalancePrimaryGroup {
  primary_group_id: number;
  primary_group_name: string;
  primary_group_code: string;
  nature: string;
  groups: TrialBalanceGroup[];
  primary_debit: number;
  primary_credit: number;
}

interface TrialBalanceResponse {
  as_of_date: string;
  primary_groups: TrialBalancePrimaryGroup[];
  total_debit: number;
  total_credit: number;
  difference: number;
  is_balanced: boolean;
}

function Balances({ debit, credit }: { debit: number; credit: number }) {
  return (
    <>
      <td className="px-4 text-right font-mono whitespace-nowrap">{Number(debit) ? formatCurrency(Number(debit)) : "—"}</td>
      <td className="px-4 text-right font-mono whitespace-nowrap">{Number(credit) ? formatCurrency(Number(credit)) : "—"}</td>
    </>
  );
}

function GroupedBalance({ data }: { data: TrialBalanceResponse }) {
  const [expanded, setExpanded] = useState<string[]>([]);
  const groups = data.primary_groups.flatMap(primary =>
    primary.groups.map(group => ({
      group,
      primary: primary.primary_group_name,
      key: JSON.stringify([primary.primary_group_code, group.group_code]),
    }))
  );
  const allOpen = expanded.length === groups.length;

  return (
    <div className="overflow-hidden rounded-xl border border-gray-200 bg-white text-gray-800">
      <div className="flex items-center justify-between gap-2 px-4 py-3">
        <h2 className="text-sm font-semibold">Closing balance · {data.as_of_date}</h2>
        <Button size="sm" variant="outline" className="print:hidden" onClick={() => setExpanded(allOpen ? [] : groups.map(row => row.key))}>
          {allOpen ? "Collapse all" : "Expand all"}
        </Button>
      </div>
      <div className="overflow-auto max-h-[65vh] print:max-h-none print:overflow-visible">
        <table className="w-full text-left text-xs" aria-label="Trial balance by account group">
          <thead className="sticky top-0 z-10 bg-gray-50 text-gray-600">
            <tr>
              <th scope="col" className="px-4 py-3">Particulars</th>
              <th scope="col" className="w-1/5 px-4 text-right">Debit (₹)</th>
              <th scope="col" className="w-1/5 px-4 text-right">Credit (₹)</th>
            </tr>
          </thead>
          {groups.map(({ group, primary, key }) => {
            const open = expanded.includes(key);
            return (
              <tbody key={key} className="border-t border-gray-100">
                <tr className={`font-semibold hover:bg-primary-50 focus-within:bg-primary-50 ${open ? "bg-primary-50 text-primary-700" : ""}`}>
                  <th scope="row" className="font-semibold">
                    <button
                      type="button"
                      aria-expanded={open}
                      onClick={() => setExpanded(prev => prev.includes(key) ? prev.filter(id => id !== key) : [...prev, key])}
                      className="flex w-full min-w-48 items-center gap-2 px-4 py-3 text-left focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary"
                    >
                      <ChevronRight aria-hidden="true" className={`h-4 w-4 shrink-0 text-primary motion-safe:transition-transform print:hidden ${open ? "rotate-90" : ""}`} />
                      <span>{group.group_name} <span className="ml-1 text-[11px] font-normal text-gray-500">{primary}</span></span>
                    </button>
                  </th>
                  <Balances debit={group.group_debit} credit={group.group_credit} />
                </tr>
                {group.accounts.map(account => (
                  <tr key={account.account_id} className={open ? "text-gray-600 hover:bg-gray-50" : "hidden print:table-row"}>
                    <th scope="row" className="py-2 pl-12 pr-4 font-normal">
                      {account.account_name} <span className="ml-1 font-mono text-[10px] text-gray-500">{account.account_code}</span>
                    </th>
                    <Balances debit={account.debit_balance} credit={account.credit_balance} />
                  </tr>
                ))}
              </tbody>
            );
          })}
          <tfoot className="sticky bottom-0 bg-gray-50 text-sm font-bold">
            <tr className="border-t-2 border-gray-300">
              <th scope="row" className="px-4 py-3">Grand Total</th>
              <Balances debit={data.total_debit} credit={data.total_credit} />
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  );
}

export default function TrialBalancePage() {
  const [ledgerView, setLedgerView] = useState(false);
  const [tbData, setTbData] = useState<TrialBalanceResponse | null>(null);
  const [flatAccounts, setFlatAccounts] = useState<TrialBalanceAccount[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  async function loadTrialBalance() {
    setIsLoading(true);
    setError(null);
    try {
      const data = await apiClient<TrialBalanceResponse>("/api/v1/reports/trial-balance", { skipCache: true });
      setTbData(data);

      // Flatten for the table view
      const flat: TrialBalanceAccount[] = [];
      data.primary_groups?.forEach((pg: TrialBalancePrimaryGroup) => {
        pg.groups?.forEach((g: TrialBalanceGroup) => {
          g.accounts?.forEach((a: TrialBalanceAccount) => {
            flat.push({
              ...a,
              group_name: g.group_name,
              primary_group_name: pg.primary_group_name,
            });
          });
        });
      });
      setFlatAccounts(flat);
    } catch (err: any) {
      setError(err?.message || "Failed to load Trial Balance from server");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadTrialBalance();
    const handleOfficeChange = () => loadTrialBalance();
    window.addEventListener("panther_office_changed", handleOfficeChange);
    return () => window.removeEventListener("panther_office_changed", handleOfficeChange);
  }, []);

  async function handleExport() {
    setIsExporting(true);
    try {
      const job = await apiClient<any>("/api/v1/reports/export", {
        method: "POST",
        body: JSON.stringify({
          report_name: "trial-balance",
          format: "csv",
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

  const columns: ColumnDef<TrialBalanceAccount>[] = [
    {
      key: "primary_group_name",
      header: "Primary Group",
      sortable: true,
      cell: (row) => (
        <span className="text-xs font-semibold text-[#344054] tracking-tight">
          {row.primary_group_name}
        </span>
      ),
    },
    {
      key: "group_name",
      header: "Group",
      sortable: true,
      cell: (row) => (
        <span className="text-xs text-[#667085] font-medium">
          {row.group_name}
        </span>
      ),
    },
    {
      key: "account_name",
      header: "Account Head",
      sortable: true,
      cell: (row) => (
        <div>
          <span className="font-semibold text-xs text-[#172033] block">
            {row.account_name}
          </span>
          <span className="text-[10px] text-[#98A2B3] font-mono">
            {row.account_code}
          </span>
        </div>
      ),
    },
    {
      key: "debit_balance",
      header: "Debit (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-[#172033] font-medium">
          {Number(row.debit_balance) > 0 ? formatCurrency(Number(row.debit_balance)) : "-"}
        </span>
      ),
    },
    {
      key: "credit_balance",
      header: "Credit (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-[#172033] font-medium">
          {Number(row.credit_balance) > 0 ? formatCurrency(Number(row.credit_balance)) : "-"}
        </span>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trial Balance"
        description="Review closing debits and credits by group or ledger."
        breadcrumbs={[
          { label: "Reports", href: "/reports/daybook" },
          { label: "Trial Balance" },
        ]}
        primaryAction={{
          label: isExporting ? "Exporting..." : "Export CSV",
          icon: <Download className="w-4 h-4" />,
          onClick: handleExport,
          disabled: isExporting,
        }}
        secondaryActions={[
          {
            label: ledgerView ? "Group view" : "Ledger view",
            variant: "outline",
            onClick: () => setLedgerView(value => !value),
          },
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: loadTrialBalance,
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            variant: "outline",
            onClick: () => window.print(),
          },
        ]}
      />

      {/* Equilibrium Status Banner */}
      {!isLoading && !error && tbData && flatAccounts.length > 0 && (
        <div className={`p-4 rounded-xl border flex flex-wrap gap-3 items-center justify-between ${
          tbData.is_balanced
            ? "bg-[#ECFDF3] border-[#A6F4C5] text-[#027A48] dark:bg-emerald-950/40 dark:border-emerald-800/60 dark:text-emerald-300"
            : "bg-[#FEF3F2] border-[#FECDCA] text-[#B42318] dark:bg-rose-950/40 dark:border-rose-800/60 dark:text-rose-300"
        }`}>
          <div className="flex items-center gap-3">
            {tbData.is_balanced ? (
              <CheckCircle2 className="w-5 h-5 text-[#12B76A] shrink-0" />
            ) : (
              <AlertTriangle className="w-5 h-5 text-[#F04438] shrink-0" />
            )}
            <div>
              <h4 className="text-sm font-semibold">
                {tbData.is_balanced
                  ? "Debits and credits match"
                  : "Debits and credits differ"}
              </h4>
              <p className="text-xs opacity-90">
                {tbData.is_balanced
                  ? `As of ${tbData.as_of_date}`
                  : `Difference of ${formatCurrency(Number(tbData.difference))} as of ${tbData.as_of_date}`}
              </p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-4 text-xs font-semibold">
            <span>Total DR: {formatCurrency(Number(tbData.total_debit))}</span>
            <span>Total CR: {formatCurrency(Number(tbData.total_credit))}</span>
          </div>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
          {error}
        </div>
      )}

      {!ledgerView && !isLoading && !error && tbData && flatAccounts.length > 0 ? (
        <GroupedBalance data={tbData} />
      ) : (
        <DataTable
          columns={columns}
          data={flatAccounts}
          isLoading={isLoading}
          isError={Boolean(error)}
          errorMessage={error}
          onRetry={loadTrialBalance}
          searchPlaceholder="Filter accounts by name or code..."
          emptyKind="not-configured"
          emptyMessage="No ledger accounts to verify"
          emptySubtext="A zero total without ledger accounts is not a verified trial balance. Configure accounts and post vouchers before checking equilibrium."
          emptyAction={{ label: "Open Account Masters", onClick: () => window.location.href = "/misc/subgroup" }}
        />
      )}

      {/* Bottom Summary Bar */}
      {ledgerView && !isLoading && !error && tbData && flatAccounts.length > 0 && (
        <div className="flex items-center justify-between p-4 bg-[#F8FAFC] border border-[#E4E7EC] rounded-xl text-sm font-semibold text-[#172033]">
          <span>Equilibrium Summary</span>
          <div className="flex items-center gap-8 font-mono">
            <div>
              <span className="text-xs text-[#667085] mr-2">Total Debits:</span>
              <span className="text-[#027A48]">{formatCurrency(Number(tbData.total_debit))}</span>
            </div>
            <div>
              <span className="text-xs text-[#667085] mr-2">Total Credits:</span>
              <span className="text-[#027A48]">{formatCurrency(Number(tbData.total_credit))}</span>
            </div>
            <div>
              <span className="text-xs text-[#667085] mr-2">Difference:</span>
              <span className={Number(tbData.difference) === 0 ? "text-[#027A48]" : "text-[#B42318]"}>
                {formatCurrency(Number(tbData.difference))}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
