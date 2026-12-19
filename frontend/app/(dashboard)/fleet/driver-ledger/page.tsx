"use client";

import React, { useCallback, useEffect, useState } from "react";
import { BookMarked, Download, RefreshCw, Eye } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { KpiCard } from "@/components/ui/kpi-card";
import { DataTable } from "@/components/tables/data-table";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { StatusBadge } from "@/components/ui/badge";
import { ColumnDef } from "@/types/table";
import { apiClient, downloadAuthenticatedCsv } from "@/lib/api-client";
import { useActiveFinancialYear } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatCurrency, formatDate } from "@/lib/utils";

interface DriverLedgerRow {
  driver_id: number;
  driver_name: string;
  phone?: string | null;
  license_number?: string | null;
  opening_balance: number;
  opening_balance_type: string;
  advances_paid: number;
  expenses_adjusted: number;
  additional_payments: number;
  refunds_received: number;
  settlement_count: number;
  closing_balance: number;
  closing_balance_type: string;
  status: string;
}

interface ReportSummary {
  total_drivers: number;
  total_advances_paid: number;
  total_expenses_adjusted: number;
  total_additional_payments: number;
  total_refunds_received: number;
  total_net_outstanding: number;
  items: DriverLedgerRow[];
}

export default function DriverLedgerReportPage() {
  const [activeFy] = useActiveFinancialYear();
  const [report, setReport] = useState<ReportSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const [selectedDriver, setSelectedDriver] = useState<DriverLedgerRow | null>(null);
  const [ledgerDetail, setLedgerDetail] = useState<any | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const [driverId, setDriverId] = useState("");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const [drivers, setDrivers] = useState<any[]>([]);

  useEffect(() => {
    apiClient<any[]>("/api/v1/transport/drivers")
      .then((res) => setDrivers(Array.isArray(res) ? res : []))
      .catch(() => []);
  }, []);

  const buildQs = useCallback(() => {
    const qs = new URLSearchParams();
    if (activeFy) qs.set("financial_year", activeFy);
    if (driverId) qs.set("driver_id", driverId);
    if (fromDate) qs.set("from_date", fromDate);
    if (toDate) qs.set("to_date", toDate);
    return qs.toString();
  }, [activeFy, driverId, fromDate, toDate]);

  const loadData = useCallback(async () => {
    setIsLoading(true);
    try {
      const res = await apiClient<ReportSummary>(`/api/v1/fleet/reports/driver-ledger?${buildQs()}`, { skipCache: true });
      setReport(res || null);
    } catch (err: any) {
      toast.error(err.message || "Failed to load Driver-Wise Ledger Report.");
    } finally {
      setIsLoading(false);
    }
  }, [buildQs]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const openStatement = async (row: DriverLedgerRow) => {
    setSelectedDriver(row);
    setDetailLoading(true);
    setLedgerDetail(null);
    try {
      const qs = new URLSearchParams();
      if (fromDate) qs.set("from_date", fromDate);
      if (toDate) qs.set("to_date", toDate);
      const res = await apiClient<any>(`/api/v1/accounts/master-ledgers/drivers/${row.driver_id}?${qs.toString()}`, { skipCache: true });
      setLedgerDetail(res);
    } catch (err: any) {
      toast.error(err.message || "Failed to load driver ledger statement.");
    } finally {
      setDetailLoading(false);
    }
  };

  const handleExport = async () => {
    try {
      await downloadAuthenticatedCsv(`/api/v1/fleet/reports/driver-ledger/export?${buildQs()}`, `driver_ledger_${activeFy}.csv`);
      toast.success("Driver Ledger CSV exported.");
    } catch (err: any) {
      toast.error(err.message || "Failed to export CSV.");
    }
  };

  const columns: ColumnDef<DriverLedgerRow>[] = [
    {
      key: "driver_name",
      header: "Driver Ledger",
      cell: (row) => (
        <div>
          <div className="font-semibold text-xs text-slate-900">{row.driver_name}</div>
          <div className="text-[11px] font-mono text-slate-500">
            Driver #{row.driver_id} {row.phone ? `· ${row.phone}` : ""}
          </div>
        </div>
      ),
    },
    {
      key: "opening_balance",
      header: "Opening",
      align: "right",
      cell: (row) => <span className="font-mono text-xs">{formatCurrency(row.opening_balance)} {row.opening_balance_type}</span>,
    },
    {
      key: "advances_paid",
      header: "ATD Advances (+)",
      align: "right",
      cell: (row) => <span className="font-mono text-xs text-amber-700 font-semibold">{formatCurrency(row.advances_paid)}</span>,
    },
    {
      key: "expenses_adjusted",
      header: "Expenses Adjusted (-)",
      align: "right",
      cell: (row) => <span className="font-mono text-xs text-emerald-700 font-semibold">{formatCurrency(row.expenses_adjusted)}</span>,
    },
    {
      key: "additional_payments",
      header: "Addl Pay / Refund",
      align: "right",
      cell: (row) => (
        <div className="text-right font-mono text-[11px]">
          <div>Pay: {formatCurrency(row.additional_payments)}</div>
          <div>Ref: {formatCurrency(row.refunds_received)}</div>
        </div>
      ),
    },
    {
      key: "closing_balance",
      header: "Closing Balance",
      align: "right",
      cell: (row) => (
        <span className={`font-mono text-xs font-bold ${row.closing_balance === 0 ? "text-emerald-700" : "text-indigo-700"}`}>
          {formatCurrency(row.closing_balance)} {row.closing_balance_type}
        </span>
      ),
    },
    {
      key: "status",
      header: "Status",
      align: "center",
      cell: (row) => <StatusBadge status={row.status} />,
    },
    {
      key: "driver_id",
      header: "Statement",
      align: "center",
      cell: (row) => (
        <button
          type="button"
          onClick={() => openStatement(row)}
          className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-700 hover:underline cursor-pointer"
        >
          <Eye className="w-3.5 h-3.5" />
          Ledger
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Driver-Wise Ledger & Settlement Report"
        description={`Opening balance, ATD advances, driver-paid expense adjustments, additional payouts, refunds, and closing driver balance • FY ${activeFy}`}
        secondaryActions={[
          { label: "Export CSV", icon: <Download className="w-4 h-4" />, variant: "outline", onClick: handleExport },
          { label: "Refresh", icon: <RefreshCw className="w-4 h-4" />, variant: "outline", onClick: loadData },
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <KpiCard title="Drivers" value={String(report?.total_drivers || 0)} subtext={`FY ${activeFy}`} icon={<BookMarked className="w-4 h-4 text-indigo-600" />} />
        <KpiCard title="Total Advances Paid" value={formatCurrency(report?.total_advances_paid || 0)} subtext="Driver imprest issued" />
        <KpiCard title="Expenses Adjusted" value={formatCurrency(report?.total_expenses_adjusted || 0)} subtext="Driver-paid trip bills" />
        <KpiCard title="Net Outstanding" value={formatCurrency(report?.total_net_outstanding || 0)} subtext="Open unsettled balance" />
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 p-4 grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
        <select value={driverId} onChange={(e) => setDriverId(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200 bg-white">
          <option value="">All Drivers</option>
          {drivers.map((d) => <option key={d.id} value={String(d.id)}>{d.name}</option>)}
        </select>
        <input type="date" value={fromDate} onChange={(e) => setFromDate(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200" />
        <input type="date" value={toDate} onChange={(e) => setToDate(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200" />
      </div>

      <DataTable columns={columns} data={report?.items || []} isLoading={isLoading} />

      <EntityDrawer
        isOpen={Boolean(selectedDriver)}
        onClose={() => setSelectedDriver(null)}
        title={selectedDriver ? `Driver Ledger Statement — ${selectedDriver.driver_name}` : ""}
        subtitle={selectedDriver ? `Closing Balance: ${formatCurrency(selectedDriver.closing_balance)} ${selectedDriver.closing_balance_type}` : ""}
        width="xl"
      >
        {detailLoading ? (
          <div className="p-6 text-center text-xs text-slate-500">Loading ledger entries...</div>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-200">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase text-[11px]">
                <tr>
                  <th className="py-2.5 px-3">Date</th>
                  <th className="py-2.5 px-3">Voucher</th>
                  <th className="py-2.5 px-3">Particulars</th>
                  <th className="py-2.5 px-3 text-right">Debit (+)</th>
                  <th className="py-2.5 px-3 text-right">Credit (-)</th>
                  <th className="py-2.5 px-3 text-right">Running Bal</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(ledgerDetail?.transactions || []).map((e: any, idx: number) => (
                  <tr key={idx}>
                    <td className="py-2 px-3 whitespace-nowrap">{formatDate(e.transaction_date || e.date)}</td>
                    <td className="py-2 px-3 font-mono font-semibold text-indigo-700">{e.voucher_number || e.reference_number || "—"}</td>
                    <td className="py-2 px-3 text-slate-700">{e.particulars || e.narration || e.transaction_type}</td>
                    <td className="py-2 px-3 text-right font-mono">{Number(e.debit_amount || 0) > 0 ? formatCurrency(e.debit_amount) : "—"}</td>
                    <td className="py-2 px-3 text-right font-mono">{Number(e.credit_amount || 0) > 0 ? formatCurrency(e.credit_amount) : "—"}</td>
                    <td className="py-2 px-3 text-right font-mono font-bold">{formatCurrency(e.running_balance || 0)} {e.running_balance_type || ""}</td>
                  </tr>
                ))}
                {(ledgerDetail?.transactions || []).length === 0 && (
                  <tr><td colSpan={6} className="py-6 text-center text-slate-500">No ledger movements in selected period.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </EntityDrawer>
    </div>
  );
}
