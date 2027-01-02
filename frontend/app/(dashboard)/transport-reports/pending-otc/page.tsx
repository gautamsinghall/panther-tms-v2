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
import {
  IdentityCell,
  RouteCell,
  VehiclePlate as PtVehiclePlate,
  MoneyCell,
  StatusNextCell,
  PtTooltipText,
} from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";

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
      header: "OTC & LR Ref",
      sortable: true,
      cell: (row) => (
        <IdentityCell
          idText={row.otc_number}
          primaryName={row.lr_number ? `LR #${row.lr_number}` : "Unlinked LR"}
          meta={formatPtDate(row.otc_date)}
          onIdClick={() => handleOpenOtc(row)}
        />
      ),
    },
    {
      key: "from_location",
      header: "Route",
      cell: (row) => (
        <RouteCell
          origin={toTitleCase(row.from_location)}
          destination={toTitleCase(row.to_location)}
        />
      ),
    },
    {
      key: "vehicle_number",
      header: "Own Truck & Driver",
      sortable: true,
      cell: (row) => (
        <PtVehiclePlate
          vehicleNumber={row.vehicle_number}
          metaText={`${toTitleCase(row.driver_name || "Unassigned")}${row.driver_phone ? ` · ${row.driver_phone}` : ""}`}
        />
      ),
    },
    {
      key: "total_trip_expenses",
      header: "Advances & Expenses",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.total_trip_expenses || 0)}
          subLabel={`ATD ${formatPtMoney(row.total_advances, 0)} · Open ${formatPtMoney(row.open_advance_balance, 0)}`}
          subTone={Number(row.open_advance_balance || 0) > 0 ? "amber" : "grey"}
          decimals={2}
        />
      ),
    },
    {
      key: "pending_reason",
      header: "Pending Blocker",
      cell: (row) => (
        <div className="max-w-[260px] space-y-0.5">
          <PtTooltipText
            text={row.pending_reason}
            className="text-[13.5px] font-bold text-[var(--pt-amber-text)] block"
          />
          {row.closure_blockers.length > 1 && (
            <span className="text-[12px] text-[var(--pt-muted)]">
              +{row.closure_blockers.length - 1} more{" "}
              {row.closure_blockers.length - 1 === 1 ? "item" : "items"}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "status",
      header: "Status & Next Step",
      cell: (row) => (
        <StatusNextCell
          status={row.status}
          nextLabel="View OTC"
          nextVariant="view"
          allowInViewOnly
          onNext={() => handleOpenOtc(row)}
        />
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
