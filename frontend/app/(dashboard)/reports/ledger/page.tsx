"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect, useMemo } from "react";
import { Download, Printer, RefreshCw } from "lucide-react";
import { Input } from "@/components/ui/input";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { apiClient } from "@/lib/api-client";
import {
  TableToolbar,
  TableShell,
  IdentityCell,
  PartyCell,
  MoneyCell,
  PtTooltipText,
  PtColumnDef,
} from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";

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

  const [searchQuery, setSearchQuery] = useState("");

  const transactions = useMemo(() => ledgerData?.transactions || [], [ledgerData]);

  const filteredTransactions = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return transactions;
    return transactions.filter((row) =>
      String(row.voucher_number || "").toLowerCase().includes(q) ||
      String(row.voucher_type || "").toLowerCase().includes(q) ||
      String(row.party_name || "").toLowerCase().includes(q) ||
      String(row.narration || "").toLowerCase().includes(q)
    );
  }, [transactions, searchQuery]);

  const columns: PtColumnDef<LedgerTransaction>[] = [
    {
      key: "voucher_number",
      header: "Voucher & Date",
      sortable: true,
      mobileRole: "identity",
      width: "210px",
      cell: (row) => (
        <IdentityCell
          idText={row.voucher_number}
          primaryName={row.voucher_type.replace(/_/g, " ")}
          meta={formatPtDate(row.entry_date)}
        />
      ),
    },
    {
      key: "party_name",
      header: "Party / Ledger",
      mobileRole: "meta",
      width: "260px",
      cell: (row) => {
        const mainAcc =
          row.particulars?.length === 1
            ? row.particulars[0].account_name
            : row.particulars?.length
            ? `${row.particulars[0].account_name} (+${row.particulars.length - 1})`
            : row.party_name || "As per details";
        return (
          <PartyCell
            primaryTag="A/C"
            primary={toTitleCase(mainAcc)}
            secondaryTag={row.party_name ? "PTY" : undefined}
            secondary={row.party_name ? toTitleCase(row.party_name) : undefined}
          />
        );
      },
    },
    {
      key: "narration",
      header: "Narration",
      mobileRole: "detail",
      width: "240px",
      cell: (row) => (
        <PtTooltipText
          text={row.narration || "—"}
          className="text-[13px] font-medium text-[var(--pt-muted)]"
        />
      ),
    },
    {
      key: "debit_amount",
      header: "Debit ₹",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "155px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.debit_amount) > 0 ? Number(row.debit_amount) : null}
          decimals={2}
        />
      ),
    },
    {
      key: "credit_amount",
      header: "Credit ₹",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "155px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.credit_amount) > 0 ? Number(row.credit_amount) : null}
          decimals={2}
        />
      ),
    },
    {
      key: "running_balance",
      header: "Balance ₹",
      align: "right",
      isNumeric: true,
      mobileRole: "primary",
      width: "175px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.running_balance)}
          decimals={2}
          subLabel={row.running_balance_type}
          subTone={row.running_balance_type === "CR" ? "green" : "blue"}
        />
      ),
    },
  ];

  const accountingTotals = ledgerData ? (
    <>
      <tr className="pt-subtotal-row pt-tabular">
        <td colSpan={3} className="px-4 sm:px-[26px] py-2.5 text-[13px] font-bold text-[var(--pt-text-2)] uppercase tracking-wider">
          Opening Balance ({ledgerData.opening_balance_type})
        </td>
        <td className="px-4 sm:px-[26px] py-2.5 text-right text-[13.5px] font-bold text-[var(--pt-text)]">
          {ledgerData.opening_balance_type === "DR" ? formatPtMoney(ledgerData.opening_balance, 2) : "—"}
        </td>
        <td className="px-4 sm:px-[26px] py-2.5 text-right text-[13.5px] font-bold text-[var(--pt-text)]">
          {ledgerData.opening_balance_type === "CR" ? formatPtMoney(ledgerData.opening_balance, 2) : "—"}
        </td>
        <td />
      </tr>
      <tr className="pt-subtotal-row pt-tabular">
        <td colSpan={3} className="px-4 sm:px-[26px] py-2.5 text-[13px] font-bold text-[var(--pt-text-2)] uppercase tracking-wider">
          Current Period Total
        </td>
        <td className="px-4 sm:px-[26px] py-2.5 text-right text-[13.5px] font-bold text-[var(--pt-text)]">
          {formatPtMoney(ledgerData.period_debit, 2)}
        </td>
        <td className="px-4 sm:px-[26px] py-2.5 text-right text-[13.5px] font-bold text-[var(--pt-green-text)]">
          {formatPtMoney(ledgerData.period_credit, 2)}
        </td>
        <td />
      </tr>
      <tr className="pt-grandtotal-row pt-tabular">
        <td colSpan={3} className="px-4 sm:px-[26px] py-3.5 text-[13.5px] font-extrabold text-[var(--pt-text)] uppercase tracking-wider">
          Closing Balance ({ledgerData.closing_balance_type})
        </td>
        <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14.5px] font-extrabold text-[var(--pt-blue)]">
          {ledgerData.closing_balance_type === "DR" ? formatPtMoney(ledgerData.closing_balance, 2) : "—"}
        </td>
        <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14.5px] font-extrabold text-[var(--pt-green-text)]">
          {ledgerData.closing_balance_type === "CR" ? formatPtMoney(ledgerData.closing_balance, 2) : "—"}
        </td>
        <td className="px-4 sm:px-[26px] py-3.5 text-right text-[15px] font-extrabold text-[var(--pt-text)]">
          {formatPtMoney(ledgerData.closing_balance, 2)} {ledgerData.closing_balance_type}
        </td>
      </tr>
    </>
  ) : undefined;

  return (
    <div className="pt-table-root space-y-5">
      <TableToolbar
        moduleLabel="FINANCIAL REPORTS · ACCOUNT LEDGER"
        title="Account Ledger"
        recordCount={filteredTransactions.length}
        recordLabel="entries"
        branchScope={ledgerData ? toTitleCase(ledgerData.account_name) : "Select account"}
        periodLabel={`${from ? formatPtDate(from) : "Beginning"} – ${to ? formatPtDate(to) : "Latest"}`}
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        searchPlaceholder="Search voucher #, party, narration…"
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            onClick: refresh,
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
          disabled: isExporting || !selectedAccountId || invalidPeriod,
          allowInViewOnly: true,
        }}
      />

      {/* Account Selector Bar */}
      <div className="p-4 flex flex-wrap items-end justify-between gap-4 bg-[var(--pt-card)] rounded-[var(--pt-radius-card)] border border-[var(--pt-border)] shadow-sm print:hidden">
        <div className="flex flex-col gap-1.5 w-full sm:w-auto sm:min-w-[300px]">
          <label htmlFor="ledger-account" className="text-[11px] font-extrabold text-[var(--pt-muted)] uppercase tracking-wider">
            Account Head
          </label>
          <SearchableSelect
            id="ledger-account"
            size="sm"
            value={selectedAccountId || ""}
            onChange={(val) => setSelectedAccountId(val ? Number(val) : 0)}
            options={accounts.map((acc) => ({
              value: acc.id,
              label: `${acc.code} — ${toTitleCase(acc.name)}`,
            }))}
            placeholder="Select Account Head..."
            searchPlaceholder="Search account name or code..."
            required
          />
        </div>

        <div className="flex flex-wrap gap-3">
          <Input type="date" label="From" value={from} max={to} onChange={e => setFrom(e.target.value)} />
          <Input type="date" label="To" value={to} min={from} onChange={e => setTo(e.target.value)} />
        </div>
        {invalidPeriod && (
          <p role="alert" className="text-sm font-semibold text-[var(--pt-red-text)]">
            Choose an end date on or after the start date.
          </p>
        )}
        {ledgerData && (
          <div className="w-full flex flex-wrap justify-between gap-2 border-t border-[var(--pt-row-border)] pt-3 text-sm font-bold text-[var(--pt-text)]">
            <span>
              {toTitleCase(ledgerData.account_name)}{" "}
              <span className="font-medium text-[var(--pt-muted)]">· {toTitleCase(ledgerData.group_name)}</span>
            </span>
            <span className="text-[var(--pt-muted)] pt-tabular">
              Closing: <strong className="text-[var(--pt-text)]">{formatPtMoney(ledgerData.closing_balance, 2)} {ledgerData.closing_balance_type}</strong>
            </span>
          </div>
        )}
      </div>

      <TableShell
        columns={columns}
        data={filteredTransactions}
        getRowId={(r) => r.id}
        isLoading={isLoading || isLoadingAccounts}
        isError={Boolean(error)}
        errorMessage={error}
        onRetry={() => selectedAccountId ? refresh() : window.location.reload()}
        hasActiveFilters={Boolean(searchQuery.trim())}
        onResetFilters={() => setSearchQuery("")}
        emptyTitle={
          accounts.length === 0
            ? "No ledger accounts configured"
            : !selectedAccountId
            ? "Select an account head"
            : "No transactions for this account"
        }
        emptyDescription={
          accounts.length === 0
            ? "Create the required account masters before opening an account ledger."
            : !selectedAccountId
            ? "Choose an account above to load its statement."
            : "This account has no posted voucher entries for the selected period."
        }
        emptyAction={
          accounts.length === 0
            ? { label: "Open Account Masters", onClick: () => (window.location.href = "/misc/subgroup") }
            : undefined
        }
        accountingTotals={accountingTotals}
        pageTotalChip={
          ledgerData
            ? `Period DR ${formatPtMoney(ledgerData.period_debit, 2)} · CR ${formatPtMoney(ledgerData.period_credit, 2)}`
            : null
        }
      />
    </div>
  );
}
