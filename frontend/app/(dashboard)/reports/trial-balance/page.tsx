"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect, useMemo } from "react";
import { ChevronRight, Download, Printer, CheckCircle2, AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { apiClient } from "@/lib/api-client";
import {
  TableToolbar,
  StatusTabs,
  TableShell,
  IdentityCell,
  MoneyCell,
  SectionBar,
  PtColumnDef,
} from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";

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
      <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14px] font-bold text-[var(--pt-text)] pt-tabular whitespace-nowrap">
        {Number(debit) ? formatPtMoney(Number(debit), 2) : "—"}
      </td>
      <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14px] font-bold text-[var(--pt-text)] pt-tabular whitespace-nowrap">
        {Number(credit) ? formatPtMoney(Number(credit), 2) : "—"}
      </td>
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
    <div className="rounded-[var(--pt-radius-card)] border border-[var(--pt-border)] bg-[var(--pt-card)] shadow-[var(--pt-shadow-card)] overflow-hidden">
      <div className="flex items-center justify-between gap-2 px-5 sm:px-[26px] py-3.5 border-b border-[var(--pt-row-border)]">
        <span className="text-[13.5px] font-bold text-[var(--pt-text)]">
          Closing Balance · As of {formatPtDate(data.as_of_date)}
        </span>
        <Button size="sm" variant="outline" className="print:hidden" onClick={() => setExpanded(allOpen ? [] : groups.map(row => row.key))}>
          {allOpen ? "Collapse All" : "Expand All"}
        </Button>
      </div>
      <div className="overflow-auto max-h-[35vh] print:max-h-none print:overflow-visible">
        <table className="w-full text-left border-separate border-spacing-0" aria-label="Trial balance by account group">
          <thead className="sticky top-0 z-10 pt-header-gradient">
            <tr className="h-[56px]">
              <th scope="col" className="px-4 sm:px-[26px] text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)]">
                Particulars / Account Group
              </th>
              <th scope="col" className="w-1/5 px-4 sm:px-[26px] text-right text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)]">
                Debit ₹
              </th>
              <th scope="col" className="w-1/5 px-4 sm:px-[26px] text-right text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)]">
                Credit ₹
              </th>
            </tr>
            <tr>
              <td colSpan={3} className="p-0"><div className="pt-header-accent-line w-full" /></td>
            </tr>
          </thead>
          {groups.map(({ group, primary, key }, idx) => {
            const open = expanded.includes(key);
            return (
              <tbody key={key}>
                <tr
                  className={`pt-tr font-bold border-b border-[var(--pt-row-border)] transition-colors ${
                    open
                      ? "bg-[var(--pt-row-hover)] text-[var(--pt-blue)]"
                      : idx % 2 === 1
                      ? "bg-[var(--pt-row-alt)] text-[var(--pt-text)]"
                      : "bg-[var(--pt-card)] text-[var(--pt-text)]"
                  }`}
                >
                  <th scope="row" className="font-bold border-b border-[var(--pt-row-border)]">
                    <button
                      type="button"
                      aria-expanded={open}
                      onClick={() => setExpanded(prev => prev.includes(key) ? prev.filter(id => id !== key) : [...prev, key])}
                      className="pt-focus-ring flex w-full min-w-48 items-center gap-2.5 px-4 sm:px-[26px] py-3.5 text-left text-[14.5px] cursor-pointer"
                    >
                      <ChevronRight aria-hidden="true" className={`h-4 w-4 shrink-0 text-[var(--pt-blue)] motion-safe:transition-transform print:hidden ${open ? "rotate-90" : ""}`} />
                      <span>
                        {toTitleCase(group.group_name)}{" "}
                        <span className="ml-1.5 text-[12.5px] font-medium text-[var(--pt-muted)]">
                          · {toTitleCase(primary)}
                        </span>
                      </span>
                    </button>
                  </th>
                  <Balances debit={group.group_debit} credit={group.group_credit} />
                </tr>
                {group.accounts.map(account => (
                  <tr key={account.account_id} className={open ? "bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:bg-[var(--pt-row-hover)]" : "hidden print:table-row"}>
                    <th scope="row" className="py-2.5 pl-12 pr-4 font-semibold text-[13.5px] border-b border-[var(--pt-row-border)]">
                      {toTitleCase(account.account_name)}{" "}
                      <span className="ml-1.5 text-[12px] font-bold text-[var(--pt-blue)] pt-tabular">{account.account_code}</span>
                    </th>
                    <Balances debit={account.debit_balance} credit={account.credit_balance} />
                  </tr>
                ))}
              </tbody>
            );
          })}
          <tfoot>
            <tr className="pt-grandtotal-row pt-tabular">
              <th scope="row" className="px-4 sm:px-[26px] py-4 text-left text-[14px] font-extrabold text-[var(--pt-text)] uppercase tracking-wider">
                Grand Total
              </th>
              <td className="px-4 sm:px-[26px] py-4 text-right text-[15px] font-extrabold text-[var(--pt-blue)]">
                {formatPtMoney(Number(data.total_debit), 2)}
              </td>
              <td className="px-4 sm:px-[26px] py-4 text-right text-[15px] font-extrabold text-[var(--pt-green-text)]">
                {formatPtMoney(Number(data.total_credit), 2)}
              </td>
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

  const [searchQuery, setSearchQuery] = useState("");

  const filteredFlat = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return flatAccounts;
    return flatAccounts.filter((a) =>
      String(a.account_name || "").toLowerCase().includes(q) ||
      String(a.account_code || "").toLowerCase().includes(q) ||
      String(a.group_name || "").toLowerCase().includes(q) ||
      String(a.primary_group_name || "").toLowerCase().includes(q)
    );
  }, [flatAccounts, searchQuery]);

  const columns: PtColumnDef<TrialBalanceAccount>[] = [
    {
      key: "account_name",
      header: "Account Head",
      sortable: true,
      mobileRole: "identity",
      width: "280px",
      cell: (row) => (
        <IdentityCell
          idText={row.account_code}
          primaryName={toTitleCase(row.account_name)}
        />
      ),
    },
    {
      key: "primary_group_name",
      header: "Primary Group",
      sortable: true,
      mobileRole: "meta",
      width: "200px",
      cell: (row) => (
        <span className="text-[13.5px] font-bold text-[var(--pt-text)]">
          {toTitleCase(row.primary_group_name)}
        </span>
      ),
    },
    {
      key: "group_name",
      header: "Group",
      sortable: true,
      mobileRole: "detail",
      width: "200px",
      cell: (row) => (
        <span className="text-[13.5px] font-medium text-[var(--pt-muted)]">
          {toTitleCase(row.group_name)}
        </span>
      ),
    },
    {
      key: "debit_balance",
      header: "Debit ₹",
      align: "right",
      isNumeric: true,
      mobileRole: "primary",
      width: "180px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.debit_balance) > 0 ? Number(row.debit_balance) : null}
          decimals={2}
        />
      ),
    },
    {
      key: "credit_balance",
      header: "Credit ₹",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "180px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.credit_balance) > 0 ? Number(row.credit_balance) : null}
          decimals={2}
        />
      ),
    },
  ];

  const groupCount = tbData?.primary_groups?.reduce((s, pg) => s + (pg.groups?.length || 0), 0) || 0;

  return (
    <div className="pt-table-root space-y-5">
      <TableToolbar
        moduleLabel="FINANCIAL REPORTS · TRIAL BALANCE"
        title="Trial Balance"
        recordCount={ledgerView ? filteredFlat.length : groupCount}
        recordLabel={ledgerView ? "accounts" : "groups"}
        branchScope="All branches"
        periodLabel={tbData?.as_of_date ? `As of ${formatPtDate(tbData.as_of_date)}` : null}
        searchValue={ledgerView ? searchQuery : undefined}
        onSearchChange={ledgerView ? setSearchQuery : undefined}
        searchPlaceholder="Search account, code, group…"
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            onClick: loadTrialBalance,
            allowInViewOnly: true,
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            onClick: () => window.print(),
            allowInViewOnly: true,
          },
        ]}
        primaryAction={{
          label: isExporting ? "Exporting..." : "Export CSV",
          icon: <Download className="w-4 h-4" />,
          onClick: handleExport,
          disabled: isExporting,
          allowInViewOnly: true,
        }}
      />

      <StatusTabs
        tabs={[
          { value: "GROUP", label: "Group View", count: groupCount, tone: "blue" },
          { value: "LEDGER", label: "Ledger View", count: flatAccounts.length, tone: "grey" },
        ]}
        activeValue={ledgerView ? "LEDGER" : "GROUP"}
        onChange={(v) => setLedgerView(v === "LEDGER")}
      />

      {/* Equilibrium Status Banner */}
      {!isLoading && !error && tbData && flatAccounts.length > 0 && (
        <div
          className={`p-3 rounded-[var(--pt-radius-card)] border flex flex-wrap gap-3 items-center justify-between ${
            tbData.is_balanced
              ? "bg-[var(--pt-green-bg)] border-[var(--pt-green-border)] text-[var(--pt-green-text)]"
              : "bg-[var(--pt-red-bg)] border-[var(--pt-red-border)] text-[var(--pt-red-text)]"
          }`}
        >
          <div className="flex items-center gap-3">
            {tbData.is_balanced ? (
              <CheckCircle2 className="w-5 h-5 shrink-0" />
            ) : (
              <AlertTriangle className="w-5 h-5 shrink-0" />
            )}
            <div>
              <h4 className="text-sm font-extrabold">
                {tbData.is_balanced ? "Debits and Credits Match" : "Debits and Credits Differ"}
              </h4>
              <p className="text-xs opacity-90">
                {tbData.is_balanced
                  ? `Balanced as of ${formatPtDate(tbData.as_of_date)}`
                  : `Difference of ${formatPtMoney(Number(tbData.difference), 2)} as of ${formatPtDate(tbData.as_of_date)}`}
              </p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-5 text-[13.5px] font-extrabold pt-tabular">
            <span>Total DR: {formatPtMoney(Number(tbData.total_debit), 2)}</span>
            <span>Total CR: {formatPtMoney(Number(tbData.total_credit), 2)}</span>
          </div>
        </div>
      )}

      {!ledgerView && !isLoading && !error && tbData && flatAccounts.length > 0 ? (
        <GroupedBalance data={tbData} />
      ) : (
        <TableShell
          columns={columns}
          data={filteredFlat}
          getRowId={(r) => r.account_id}
          isLoading={isLoading}
          isError={Boolean(error)}
          errorMessage={error}
          onRetry={loadTrialBalance}
          hasActiveFilters={Boolean(searchQuery.trim())}
          onResetFilters={() => setSearchQuery("")}
          emptyTitle="No ledger accounts to verify"
          emptyDescription="Configure accounts and post vouchers before checking Trial Balance equilibrium."
          emptyAction={{ label: "Open Account Masters", onClick: () => (window.location.href = "/misc/subgroup") }}
          sectionBar={
            tbData ? (
              <SectionBar
                title="FLAT LEDGER TRIAL BALANCE"
                tone={tbData.is_balanced ? "green" : "red"}
                countText={`${filteredFlat.length} accounts`}
                hint={tbData.is_balanced ? "Balanced" : `Diff ${formatPtMoney(tbData.difference, 2)}`}
              />
            ) : undefined
          }
          accountingTotals={
            tbData && filteredFlat.length > 0 ? (
              <tr className="pt-grandtotal-row pt-tabular">
                <td colSpan={3} className="px-4 sm:px-[26px] py-3.5 text-[13.5px] font-extrabold text-[var(--pt-text)] uppercase tracking-wider">
                  Grand Total ({tbData.is_balanced ? "Balanced" : `Diff ${formatPtMoney(tbData.difference, 2)}`})
                </td>
                <td className="px-4 sm:px-[26px] py-3.5 text-right text-[15px] font-extrabold text-[var(--pt-blue)]">
                  {formatPtMoney(tbData.total_debit, 2)}
                </td>
                <td className="px-4 sm:px-[26px] py-3.5 text-right text-[15px] font-extrabold text-[var(--pt-green-text)]">
                  {formatPtMoney(tbData.total_credit, 2)}
                </td>
              </tr>
            ) : undefined
          }
          pageTotalChip={
            tbData
              ? `Total DR ${formatPtMoney(tbData.total_debit, 2)} · Total CR ${formatPtMoney(tbData.total_credit, 2)}`
              : null
          }
        />
      )}
    </div>
  );
}
