"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect, useMemo } from "react";
import { Download, Printer, RefreshCw } from "lucide-react";
import { apiClient } from "@/lib/api-client";
import {
  TableToolbar,
  StatusTabs,
  TableShell,
  IdentityCell,
  MoneyCell,
  SectionBar,
  PtColumnDef,
  StatusTabItem,
  PtTone,
} from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";

interface OSCreditorItem {
  account_id: number;
  creditor_name: string;
  creditor_code: string;
  phone?: string;
  gstin?: string;
  current_balance: number;
  bucket_0_30: number;
  bucket_31_60: number;
  bucket_61_90: number;
  bucket_over_90: number;
  latest_bill_date?: string;
  days_overdue: number;
}

interface OSCreditorResponse {
  as_of_date: string;
  creditors: OSCreditorItem[];
  total_outstanding: number;
  total_bucket_0_30: number;
  total_bucket_31_60: number;
  total_bucket_61_90: number;
  total_bucket_over_90: number;
  creditor_count: number;
}

export default function OutstandingCreditorsPage() {
  const [data, setData] = useState<OSCreditorResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [agingTab, setAgingTab] = useState("ALL");

  async function loadCreditors() {
    setIsLoading(true);
    setError(null);
    try {
      const res = await apiClient<OSCreditorResponse>("/api/v1/statements/os-creditor");
      setData(res);
    } catch (err: any) {
      setError(err.message || "Failed to load Outstanding Creditors statement");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadCreditors();
  }, []);

  async function handleExport() {
    setIsExporting(true);
    try {
      const job = await apiClient<any>("/api/v1/reports/export", {
        method: "POST",
        body: JSON.stringify({ report_name: "os-creditor", format: "csv" }),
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

  const allCreditors = data?.creditors || [];

  const tabCounts = useMemo(() => {
    let current = 0;
    let due30 = 0;
    let critical = 0;
    for (const c of allCreditors) {
      if (c.days_overdue > 60) critical++;
      else if (c.days_overdue > 30) due30++;
      else current++;
    }
    return { all: allCreditors.length, current, due30, critical };
  }, [allCreditors]);

  const filteredCreditors = useMemo(() => {
    return allCreditors.filter((row) => {
      if (agingTab === "CURRENT" && row.days_overdue > 30) return false;
      if (agingTab === "FOLLOW_UP" && (row.days_overdue <= 30 || row.days_overdue > 60)) return false;
      if (agingTab === "CRITICAL" && row.days_overdue <= 60) return false;
      if (!searchQuery.trim()) return true;
      const q = searchQuery.toLowerCase().trim();
      return (
        String(row.creditor_name || "").toLowerCase().includes(q) ||
        String(row.creditor_code || "").toLowerCase().includes(q) ||
        String(row.gstin || "").toLowerCase().includes(q) ||
        String(row.phone || "").toLowerCase().includes(q)
      );
    });
  }, [allCreditors, agingTab, searchQuery]);

  const filteredTotals = useMemo(() => {
    return filteredCreditors.reduce(
      (acc, r) => ({
        b0: acc.b0 + (Number(r.bucket_0_30) || 0),
        b31: acc.b31 + (Number(r.bucket_31_60) || 0),
        b61: acc.b61 + (Number(r.bucket_61_90) || 0),
        b90: acc.b90 + (Number(r.bucket_over_90) || 0),
        total: acc.total + (Number(r.current_balance) || 0),
      }),
      { b0: 0, b31: 0, b61: 0, b90: 0, total: 0 }
    );
  }, [filteredCreditors]);

  const tabs: StatusTabItem[] = [
    { value: "ALL", label: "All Creditors", count: tabCounts.all, tone: "grey" },
    { value: "CURRENT", label: "0–30 Days", count: tabCounts.current, tone: "green" },
    { value: "FOLLOW_UP", label: "31–60 Days", count: tabCounts.due30, tone: "amber" },
    { value: "CRITICAL", label: "61+ Days Overdue", count: tabCounts.critical, tone: "red" },
  ];

  const columns: PtColumnDef<OSCreditorItem>[] = [
    {
      key: "creditor_name",
      header: "Creditor / Code",
      sortable: true,
      mobileRole: "identity",
      width: "260px",
      cell: (row) => (
        <IdentityCell
          idText={row.creditor_code || `ACC-${row.account_id}`}
          primaryName={toTitleCase(row.creditor_name)}
          meta={
            row.latest_bill_date
              ? `Last Bill ${formatPtDate(row.latest_bill_date)}`
              : row.gstin || row.phone || "—"
          }
        />
      ),
    },
    {
      key: "bucket_0_30",
      header: "0–30 Days",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "145px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.bucket_0_30) > 0 ? Number(row.bucket_0_30) : null}
          decimals={2}
        />
      ),
    },
    {
      key: "bucket_31_60",
      header: "31–60 Days",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "145px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.bucket_31_60) > 0 ? Number(row.bucket_31_60) : null}
          decimals={2}
        />
      ),
    },
    {
      key: "bucket_61_90",
      header: "61–90 Days",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "145px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.bucket_61_90) > 0 ? Number(row.bucket_61_90) : null}
          subTone={Number(row.bucket_61_90) > 0 ? "amber" : "grey"}
          decimals={2}
        />
      ),
    },
    {
      key: "bucket_over_90",
      header: "90+ Days",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      width: "145px",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.bucket_over_90) > 0 ? Number(row.bucket_over_90) : null}
          subLabel={Number(row.bucket_over_90) > 0 ? "Critical" : undefined}
          subTone="red"
          decimals={2}
        />
      ),
    },
    {
      key: "current_balance",
      header: "Total Payable",
      align: "right",
      isNumeric: true,
      mobileRole: "primary",
      width: "190px",
      cell: (row) => {
        const tone: PtTone =
          row.days_overdue > 60 ? "red" : row.days_overdue > 30 ? "amber" : "green";
        const sub =
          row.days_overdue > 60
            ? `Overdue · ${row.days_overdue} days`
            : row.days_overdue > 30
            ? `Due · ${row.days_overdue} days`
            : row.days_overdue > 0
            ? `Current · ${row.days_overdue} days`
            : "Current";
        return (
          <MoneyCell
            amount={Number(row.current_balance)}
            subLabel={sub}
            subTone={tone}
            decimals={2}
          />
        );
      },
    },
  ];

  const sectionBarNode =
    agingTab !== "ALL" ? (
      <SectionBar
        title={
          agingTab === "CURRENT"
            ? "CURRENT PAYABLES (0–30 DAYS)"
            : agingTab === "FOLLOW_UP"
            ? "PAYMENT DUE (31–60 DAYS)"
            : "CRITICAL OVERDUE PAYABLES (61+ DAYS)"
        }
        tone={agingTab === "CURRENT" ? "green" : agingTab === "FOLLOW_UP" ? "amber" : "red"}
        countText={`${filteredCreditors.length} ${filteredCreditors.length === 1 ? "creditor" : "creditors"}`}
        hint={`Total ${formatPtMoney(filteredTotals.total, 2)}`}
      />
    ) : undefined;

  const accountingTotals =
    filteredCreditors.length > 0 && data ? (
      <>
        <tr className="pt-subtotal-row pt-tabular">
          <td className="px-4 sm:px-[26px] py-3 text-[13px] font-bold text-[var(--pt-text-2)] uppercase tracking-wider">
            Filtered Subtotal
          </td>
          <td className="px-4 sm:px-[26px] py-3 text-right text-[13.5px] font-bold text-[var(--pt-text)]">
            {formatPtMoney(filteredTotals.b0, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3 text-right text-[13.5px] font-bold text-[var(--pt-text)]">
            {formatPtMoney(filteredTotals.b31, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3 text-right text-[13.5px] font-bold text-[var(--pt-amber-text)]">
            {formatPtMoney(filteredTotals.b61, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3 text-right text-[13.5px] font-bold text-[var(--pt-red-text)]">
            {formatPtMoney(filteredTotals.b90, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3 text-right text-[14.5px] font-extrabold text-[var(--pt-text)]">
            {formatPtMoney(filteredTotals.total, 2)}
          </td>
        </tr>
        <tr className="pt-grandtotal-row pt-tabular">
          <td className="px-4 sm:px-[26px] py-3.5 text-[13.5px] font-extrabold text-[var(--pt-text)] uppercase tracking-wider">
            Grand Total ({data.creditor_count} Creditors)
          </td>
          <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14px] font-extrabold text-[var(--pt-green-text)]">
            {formatPtMoney(data.total_bucket_0_30, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14px] font-extrabold text-[var(--pt-text)]">
            {formatPtMoney(data.total_bucket_31_60, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14px] font-extrabold text-[var(--pt-amber-text)]">
            {formatPtMoney(data.total_bucket_61_90, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14px] font-extrabold text-[var(--pt-red-text)]">
            {formatPtMoney(data.total_bucket_over_90, 2)}
          </td>
          <td className="px-4 sm:px-[26px] py-3.5 text-right text-[15px] font-extrabold text-[var(--pt-blue)]">
            {formatPtMoney(data.total_outstanding, 2)}
          </td>
        </tr>
      </>
    ) : undefined;

  return (
    <div className="pt-table-root space-y-5">
      <TableToolbar
        moduleLabel="STATEMENTS · ACCOUNTS PAYABLE"
        title="Outstanding Creditors"
        recordCount={filteredCreditors.length}
        recordLabel="creditors"
        branchScope="All branches"
        periodLabel={data?.as_of_date ? `As of ${formatPtDate(data.as_of_date)}` : null}
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        searchPlaceholder="Search creditor, code, GSTIN…"
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            onClick: loadCreditors,
            disabled: isLoading,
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
          label: isExporting ? "Exporting..." : "Export Aging CSV",
          icon: <Download className="w-4 h-4" />,
          onClick: handleExport,
          disabled: isExporting,
          allowInViewOnly: true,
        }}
      />

      <StatusTabs
        tabs={tabs}
        activeValue={agingTab}
        onChange={setAgingTab}
      />

      <TableShell
        columns={columns}
        data={filteredCreditors}
        getRowId={(r) => r.account_id}
        isLoading={isLoading}
        isError={Boolean(error)}
        errorMessage={error}
        onRetry={loadCreditors}
        hasActiveFilters={Boolean(searchQuery.trim() || agingTab !== "ALL")}
        onResetFilters={() => {
          setSearchQuery("");
          setAgingTab("ALL");
        }}
        emptyTitle="No outstanding payables found"
        emptyDescription="Settled transporter and supplier accounts will not show pending payable balances."
        sectionBar={sectionBarNode}
        accountingTotals={accountingTotals}
        pageTotalChip={
          data
            ? `Total Payable ${formatPtMoney(filteredTotals.total, 2)} · 90+ Days ${formatPtMoney(filteredTotals.b90, 2)}`
            : null
        }
      />
    </div>
  );
}
