"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect } from "react";
import { Download, Printer, RefreshCw } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef } from "@/types/table";
import { Input } from "@/components/ui/input";
import { Card } from "@/components/ui/card";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { formatCurrency, formatDate } from "@/lib/utils";
import { apiClient } from "@/lib/api-client";

interface AccountOption {
  id: number;
  code: string;
  name: string;
}

interface LedgerTransaction {
  id: number;
  entry_date: string;
  voucher_id: number;
  voucher_number: string;
  voucher_type: string;
  party_name?: string;
  particulars?: { account_name: string; debit_amount: number; credit_amount: number }[];
  debit_amount: number;
  credit_amount: number;
  narration?: string;
  running_balance: number;
  running_balance_type: string;
}

interface LedgerResponse {
  account_id: number;
  account_name: string;
  account_code: string;
  group_name: string;
  primary_group_name: string;
  opening_balance: number;
  opening_balance_type: string;
  transactions: LedgerTransaction[];
  period_debit: number;
  period_credit: number;
  closing_balance: number;
  closing_balance_type: string;
}

export default function LedgerReportPage() {
  const [accounts, setAccounts] = useState<AccountOption[]>([]);
  const [selectedAccountId, setSelectedAccountId] = useState<number | null>(null);
  const [ledgerData, setLedgerData] = useState<LedgerResponse | null>(null);
  const [isLoadingAccounts, setIsLoadingAccounts] = useState<boolean>(true);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Load account masters
  useEffect(() => {
    async function loadAccounts() {
      setIsLoadingAccounts(true);
      try {
        const accs = await apiClient<AccountOption[]>("/api/v1/misc/accounts");
        setAccounts(accs);
        if (accs.length > 0) {
          setSelectedAccountId(accs[0].id);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load accounts list");
      } finally {
        setIsLoadingAccounts(false);
      }
    }
    loadAccounts();
  }, []);

  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [revision, setRevision] = useState(0);
  const refresh = () => setRevision(value => value + 1);
  const invalidPeriod = Boolean(from && to && from > to);

  useEffect(() => {
    setLedgerData(null);
    if (!selectedAccountId || invalidPeriod) {
      setIsLoading(false);
      return;
    }
    let active = true;
    setIsLoading(true);
    setError(null);
    const params = new URLSearchParams({ account_id: String(selectedAccountId) });
    if (from) params.set("from_date", from);
    if (to) params.set("to_date", to);
    apiClient<LedgerResponse>(`/api/v1/reports/ledger?${params}`, { skipCache: true })
      .then(data => { if (active) setLedgerData(data); })
      .catch(err => { if (active) setError(err.message || "Failed to load ledger"); })
      .finally(() => { if (active) setIsLoading(false); });
    return () => { active = false; };
  }, [selectedAccountId, from, to, revision, invalidPeriod]);

  async function handleExport() {
    if (!selectedAccountId) return;
    setIsExporting(true);
    try {
      const job = await apiClient<any>("/api/v1/reports/export", {
        method: "POST",
        body: JSON.stringify({
          report_name: "ledger",
          format: "csv",
          filters: { account_id: selectedAccountId, from_date: from || undefined, to_date: to || undefined },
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

  const columns: ColumnDef<LedgerTransaction>[] = [
    {
      key: "entry_date",
      header: "Date",
      sortable: true,
      cell: (row) => <span className="text-xs text-[#475467]">{formatDate(row.entry_date)}</span>,
    },
    {
      key: "narration",
      header: "Particulars",
      cell: (row) => (
        <div className="min-w-52 max-w-md space-y-1 whitespace-normal text-xs">
          <div className="font-semibold text-gray-900">
            {row.particulars?.length === 1 ? row.particulars[0].account_name :
              row.particulars?.length ? "As per details" : row.party_name || row.narration || "—"}
          </div>
          {row.particulars && row.particulars.length > 1 && (
            <div className="space-y-1 border-l-2 border-primary-100 pl-3 text-gray-700">
              {row.particulars.map((line, index) => (
                <div key={index} className="flex justify-between gap-3">
                  <span>{line.account_name}</span>
                  <span className="whitespace-nowrap font-mono">
                    {Number(line.debit_amount) ? formatCurrency(Number(line.debit_amount)) + " Dr" : formatCurrency(Number(line.credit_amount)) + " Cr"}
                  </span>
                </div>
              ))}
            </div>
          )}
          {!!row.particulars?.length && row.party_name && row.party_name !== row.particulars[0].account_name && <div>{row.party_name}</div>}
          {(row.party_name || !!row.particulars?.length) && row.narration && <div className="text-[11px] text-gray-500">{row.narration}</div>}
        </div>
      ),
    },
    {
      key: "voucher_type",
      header: "Voucher type",
      cell: (row) => (
        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#F2F4F7] text-[#172033] font-medium border border-[#E4E7EC]">
          {row.voucher_type.replace(/_/g, " ")}
        </span>
      ),
    },
    {
      key: "voucher_number",
      header: "Voucher #",
      sortable: true,
      cell: (row) => (
        <span className="font-mono font-semibold text-xs text-[#172033]">
          {row.voucher_number}
        </span>
      ),
    },
    {
      key: "debit_amount",
      header: "Debit (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs font-medium text-[#172033]">
          {Number(row.debit_amount) > 0 ? formatCurrency(Number(row.debit_amount)) : "-"}
        </span>
      ),
    },
    {
      key: "credit_amount",
      header: "Credit (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs font-medium text-emerald-600">
          {Number(row.credit_amount) > 0 ? formatCurrency(Number(row.credit_amount)) : "-"}
        </span>
      ),
    },
    {
      key: "running_balance",
      header: "Balance (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <div className="text-right">
          <span className="font-mono text-xs font-bold text-[#172033] block">
            {formatCurrency(Number(row.running_balance))}
          </span>
          <span className="text-[10px] font-semibold text-[#667085] uppercase">
            {row.running_balance_type}
          </span>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Account Ledger"
        description="Account statement showing opening balance, debit/credit entries, and balances."
        breadcrumbs={[
          { label: "Reports", href: "/reports/daybook" },
          { label: "Ledger" },
        ]}
        primaryAction={{
          label: isExporting ? "Exporting..." : "Export CSV",
          icon: <Download className="w-4 h-4" />,
          onClick: handleExport,
          disabled: isExporting || !selectedAccountId || invalidPeriod,
        }}
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: refresh,
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            variant: "outline",
            onClick: () => window.print(),
          },
        ]}
      />

      {/* Account Selector Bar */}
      <Card className="p-4 flex flex-wrap items-center justify-between gap-4 bg-white border border-[#E4E7EC]">
        <div className="flex flex-wrap items-center gap-3 w-full sm:w-auto">
          <label htmlFor="ledger-account" className="text-xs font-bold text-[#344054] uppercase tracking-wider">
            Select Account Head:
          </label>
          <div className="w-full sm:w-auto sm:min-w-[260px]">
            <SearchableSelect
              id="ledger-account"
              size="sm"
              value={selectedAccountId || ""}
              onChange={(val) => setSelectedAccountId(val ? Number(val) : 0)}
              options={accounts.map((acc) => ({
                value: acc.id,
                label: `${acc.code} — ${acc.name}`,
              }))}
              placeholder="Select Account Head..."
              searchPlaceholder="Search account name or code..."
              required
            />
          </div>
        </div>

        <div className="flex gap-3">
          <Input type="date" label="From" value={from} max={to} onChange={e => setFrom(e.target.value)} />
          <Input type="date" label="To" value={to} min={from} onChange={e => setTo(e.target.value)} />
        </div>
        {invalidPeriod && <p role="alert" className="text-sm text-rose-600">Choose an end date on or after the start date.</p>}
        {ledgerData && (
          <div className="w-full flex flex-wrap justify-between gap-2 border-t border-gray-100 pt-3 text-sm font-semibold text-gray-800">
            <h2>{ledgerData.account_name} <span className="font-normal text-gray-500">· {ledgerData.group_name}</span></h2>
            <span>{from ? formatDate(from) : "Beginning"} – {to ? formatDate(to) : "Latest entry"}</span>
          </div>
        )}
      </Card>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
          {error}
        </div>
      )}

      <DataTable
        columns={columns}
        tableFooter={keys => ledgerData && (
          <tfoot className="bg-gray-50 text-right text-xs text-gray-700">
            {[
              ["Opening Balance", ledgerData.opening_balance_type === "DR" ? ledgerData.opening_balance : 0, ledgerData.opening_balance_type === "CR" ? ledgerData.opening_balance : 0],
              ["Current Total", ledgerData.period_debit, ledgerData.period_credit],
              ["Closing Balance", ledgerData.closing_balance_type === "DR" ? ledgerData.closing_balance : 0, ledgerData.closing_balance_type === "CR" ? ledgerData.closing_balance : 0],
            ].map(([label, debit, credit]) => (
              <tr key={label} className="last:bg-primary-50 last:font-bold last:text-primary-700">
                <th scope="row" colSpan={1 + keys.filter(key => ["entry_date", "narration", "voucher_type", "voucher_number"].includes(key)).length} className="px-3 py-2">{label}</th>
                {keys.includes("debit_amount") && <td className="px-3 font-mono">{Number(debit) ? formatCurrency(Number(debit)) : "—"}</td>}
                {keys.includes("credit_amount") && <td className="px-3 font-mono">{Number(credit) ? formatCurrency(Number(credit)) : "—"}</td>}
                {keys.includes("running_balance") && <td />}
              </tr>
            ))}
          </tfoot>
        )}
        data={ledgerData?.transactions || []}
        isLoading={isLoading || isLoadingAccounts}
        isError={Boolean(error)}
        errorMessage={error}
        onRetry={() => selectedAccountId ? refresh() : window.location.reload()}
        searchPlaceholder="Filter transactions by voucher number..."
        searchColumn="voucher_number"
        emptyKind={accounts.length === 0 ? "not-configured" : !selectedAccountId ? "not-selected" : "no-records"}
        emptyMessage={
          accounts.length === 0
            ? "No ledger accounts configured"
            : !selectedAccountId
            ? "Select an account head"
            : "No transactions for this account"
        }
        emptySubtext={
          accounts.length === 0
            ? "Create the required account masters before opening an account ledger."
            : !selectedAccountId
            ? "Choose an account above to load its statement."
            : "This account has no posted voucher entries for the available period."
        }
        emptyAction={accounts.length === 0 ? { label: "Open Account Masters", onClick: () => window.location.href = "/misc/subgroup" } : undefined}
      />
    </div>
  );
}
