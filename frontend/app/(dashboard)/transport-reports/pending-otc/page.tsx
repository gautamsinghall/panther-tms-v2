"use client";

import React, { useState, useEffect } from "react";
import { RefreshCw, Eye } from "lucide-react";
import { DataTable } from "@/components/tables/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import {
  OwnTruckChallanViewModal,
  OwnTruckChallanPrintRecord,
} from "@/components/modals/own-truck-challan-view-modal";
import { ColumnDef } from "@/types/table";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate } from "@/lib/utils";

interface PendingOTCRow {
  id: number;
  otc_number: string;
  otc_date: string;
  issuing_office_name?: string | null;
  vehicle_number: string;
  vehicle_type?: string | null;
  driver_name?: string | null;
  driver_phone?: string | null;
  lr_id?: number | null;
  lr_number?: string | null;
  from_location?: string | null;
  to_location?: string | null;
  total_advances: string | number;
  open_advance_balance: string | number;
  total_trip_expenses: string | number;
  market_hire_benchmark: string | number;
  driver_settled: boolean;
  is_billed: boolean;
  closure_blockers: string[];
  pending_reason: string;
  status: string;
}

function toPrintRecord(r: any): OwnTruckChallanPrintRecord {
  const totExp = Number(r.total_trip_expenses || 0);
  const bench = Number(r.market_hire_benchmark || 0);
  const rev = Number(r.lr_freight_revenue ?? r.freight_revenue ?? 0);
  return {
    ...r,
    from_location: r.from_location || "",
    to_location: r.to_location || "",
    total_advances_paid: Number(r.total_advances_paid ?? r.total_advances ?? 0),
    lr_freight_revenue: rev,
    estimated_own_profit: r.estimated_own_profit ?? rev - totExp,
    benchmark_profit: r.benchmark_profit ?? rev - bench,
    own_vs_market_variance: r.own_vs_market_variance ?? bench - totExp,
    is_lr_billed: Boolean(r.is_lr_billed ?? r.is_billed),
    has_settled_driver: Boolean(r.has_settled_driver ?? r.driver_settled),
  };
}

export default function PendingOTCPage() {
  const [data, setData] = useState<PendingOTCRow[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [selectedOtc, setSelectedOtc] = useState<OwnTruckChallanPrintRecord | null>(null);

  const loadData = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const res = await apiClient<PendingOTCRow[]>("/api/v1/transport-reports/pending-otc");
      setData(Array.isArray(res) ? res : []);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to load pending own truck challans.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleOpenOtc = async (row: PendingOTCRow) => {
    try {
      const full = await apiClient<any>(`/api/v1/transport/own-truck-challans/${row.id}`);
      setSelectedOtc(toPrintRecord(full || row));
    } catch {
      setSelectedOtc(toPrintRecord(row));
    }
  };

  const columns: ColumnDef<PendingOTCRow>[] = [
    {
      key: "otc_number",
      header: "OTC No.",
      sortable: true,
      cell: (row) => (
        <div>
          <button
            type="button"
            onClick={() => handleOpenOtc(row)}
            className="font-mono font-semibold text-indigo-600 dark:text-indigo-400 hover:underline cursor-pointer"
          >
            {row.otc_number}
          </button>
          <span className="block text-[11px] text-slate-500 dark:text-slate-400">
            {formatDate(row.otc_date)}
          </span>
        </div>
      ),
    },
    {
      key: "vehicle_number",
      header: "Company Vehicle",
      sortable: true,
      cell: (row) => (
        <div>
          <span className="font-mono font-semibold uppercase text-slate-900 dark:text-slate-100 block">
            {row.vehicle_number}
          </span>
          {row.vehicle_type && (
            <span className="text-[11px] text-slate-500 dark:text-slate-400">{row.vehicle_type}</span>
          )}
        </div>
      ),
    },
    {
      key: "driver_name",
      header: "Driver",
      cell: (row) => (
        <div>
          <span className="text-slate-800 dark:text-slate-200 font-medium block">
            {row.driver_name || "Unassigned"}
          </span>
          {row.driver_phone && (
            <span className="text-[11px] font-mono text-slate-500 dark:text-slate-400">{row.driver_phone}</span>
          )}
        </div>
      ),
    },
    {
      key: "lr_number",
      header: "LR & Route",
      cell: (row) => (
        <div>
          <span className="font-mono text-xs text-slate-800 dark:text-slate-200 block">
            {row.lr_number || "Unlinked LR"}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">
            {row.from_location || "-"} → {row.to_location || "-"}
          </span>
        </div>
      ),
    },
    {
      key: "total_advances",
      header: "Advance (ATD)",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono tabular-nums text-slate-700 dark:text-slate-300">
          {formatCurrency(row.total_advances)}
        </span>
      ),
    },
    {
      key: "open_advance_balance",
      header: "Open Advance",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono font-semibold tabular-nums text-rose-600 dark:text-rose-400">
          {formatCurrency(row.open_advance_balance)}
        </span>
      ),
    },
    {
      key: "total_trip_expenses",
      header: "Trip Expenses",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono tabular-nums text-slate-700 dark:text-slate-300">
          {formatCurrency(row.total_trip_expenses)}
        </span>
      ),
    },
    {
      key: "pending_reason",
      header: "Pending Action / Blockers",
      cell: (row) => (
        <div className="max-w-[260px]">
          <span className="text-xs font-medium text-amber-700 dark:text-amber-300 block">
            {row.pending_reason}
          </span>
          {row.closure_blockers.length > 1 && (
            <span className="text-[11px] text-slate-500 dark:text-slate-400">
              +{row.closure_blockers.length - 1} more{" "}
              {row.closure_blockers.length - 1 === 1 ? "item" : "items"}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "status",
      header: "Status",
      cell: (row) => <StatusBadge status={row.status} />,
    },
    {
      key: "id",
      header: "View",
      cell: (row) => (
        <Button size="sm" variant="outline" onClick={() => handleOpenOtc(row)} className="h-7 px-2 text-xs gap-1">
          <Eye className="w-3.5 h-3.5" />
          View
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Dashboard", href: "/" },
          { label: "Transport Reports", href: "/transport-reports" },
          { label: "Pending OTC Report" },
        ]}
        title="Pending OTC Report"
        description="Open Own Truck Challans awaiting trip closure, closing odometer reading, expense approval, or driver settlement."
        primaryAction={{
          label: "Refresh Report",
          icon: RefreshCw,
          onClick: loadData,
        }}
      />

      {errorMessage && (
        <div className="p-3 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 text-rose-700 dark:text-rose-300 text-xs rounded-lg font-medium">
          {errorMessage}
        </div>
      )}

      <DataTable
        columns={columns}
        data={data}
        isLoading={isLoading}
        searchPlaceholder="Filter by OTC number, vehicle, driver, LR, or blocker..."
        emptyMessage="No pending Own Truck Challans"
        emptySubtext="All company vehicle trips are currently closed or settled."
      />

      <OwnTruckChallanViewModal
        isOpen={Boolean(selectedOtc)}
        challan={selectedOtc}
        onClose={() => setSelectedOtc(null)}
      />
    </div>
  );
}
