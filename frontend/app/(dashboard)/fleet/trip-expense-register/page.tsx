"use client";

import React, { useCallback, useEffect, useState } from "react";
import { FileSpreadsheet, RefreshCw, Filter } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef } from "@/types/table";
import { KpiCard } from "@/components/ui/kpi-card";
import { StatusBadge } from "@/components/ui/badge";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { apiClient } from "@/lib/api-client";
import { formatCurrency } from "@/lib/utils";
import { IdentityCell, MoneyCell, PtTooltipText } from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";

interface RegisterItem {
  id: number;
  expense_number: string;
  expense_date: string;
  vehicle_number: string;
  vehicle_type: string;
  trip_no?: string;
  hc_number?: string;
  vendor_name?: string;
  driver_name?: string;
  expense_category: string;
  amount: number;
  advance_total: number;
  driver_expense_total: number;
  fastag_amount: number;
  net_settlement_amount: number;
  total_km?: number;
  payment_mode: string;
  receipt_number?: string;
  odometer_km?: number;
  fuel_liters?: number;
  plaza_name?: string;
  status: string;
  remarks?: string;
}

interface RegisterResponse {
  total_records: number;
  total_amount: number;
  fuel_total: number;
  toll_total: number;
  maintenance_total: number;
  driver_allowance_total: number;
  other_total: number;
  total_advance_adjusted: number;
  total_driver_expense: number;
  total_fastag_amount: number;
  total_km_sum: number;
  category_subtotals: {
    category: string;
    total_amount: number;
    voucher_count: number;
  }[];
  items: RegisterItem[];
}

export default function TripExpenseRegisterPage() {
  const [data, setData] = useState<RegisterResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Filters
  const [vehicleFilter, setVehicleFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const params = new URLSearchParams();
      if (vehicleFilter) params.append("vehicle_number", vehicleFilter);
      if (categoryFilter) params.append("category", categoryFilter);
      if (fromDate) params.append("from_date", fromDate);
      if (toDate) params.append("to_date", toDate);

      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiClient<RegisterResponse>(`/api/v1/fleet/expense-register${qs}`);
      setData(res);
    } catch (e) {
      console.error("Failed to load trip expense register:", e);
    } finally {
      setIsLoading(false);
    }
  }, [vehicleFilter, categoryFilter, fromDate, toDate]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleExportCSV = () => {
    if (!data || !data.items.length) return;
    const headers = [
      "Expense #",
      "Date",
      "HC #",
      "LR #",
      "Vehicle Number",
      "Vendor / Broker",
      "Driver",
      "Category",
      "Total KM",
      "Advance Adjusted",
      "Driver Expense",
      "FASTag Amount",
      "Total Expense",
      "Net Balance",
      "Payment Mode",
      "Status",
    ];
    const rows = data.items.map((it) => [
      it.expense_number,
      it.expense_date,
      it.hc_number || "",
      it.trip_no || "",
      it.vehicle_number,
      `"${(it.vendor_name || "").replace(/"/g, '""')}"`,
      `"${(it.driver_name || "").replace(/"/g, '""')}"`,
      it.expense_category,
      it.total_km ?? "",
      it.advance_total ?? 0,
      it.driver_expense_total ?? 0,
      it.fastag_amount ?? 0,
      it.amount,
      it.net_settlement_amount ?? 0,
      it.payment_mode,
      it.status,
    ]);
    const csvContent =
      "data:text/csv;charset=utf-8," +
      [headers.join(","), ...rows.map((e) => e.join(","))].join("\n");
    const link = document.createElement("a");
    link.setAttribute("href", encodeURI(csvContent));
    link.setAttribute("download", `Trip_Expense_Register_${new Date().toISOString().split("T")[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const columns: ColumnDef<RegisterItem>[] = [
    {
      key: "expense_number",
      header: "Expense & Ref",
      sortable: true,
      cell: (row) => (
        <IdentityCell
          idText={row.expense_number}
          primaryName={row.hc_number ? `HC #${row.hc_number}` : row.trip_no || row.expense_category}
          meta={`${formatPtDate(row.expense_date)}${row.trip_no && row.hc_number ? ` · ${row.trip_no}` : ""}`}
        />
      ),
    },
    {
      key: "vehicle_number",
      header: "Vehicle & Driver",
      sortable: true,
      cell: (row) => (
        <div className="space-y-1">
          <VehiclePlate vehicleNumber={row.vehicle_number} />
          <div className="text-[12.5px] text-[var(--pt-muted)]">
            {toTitleCase(row.driver_name || "—")}{row.total_km != null ? ` · ${row.total_km} km` : ""}
          </div>
        </div>
      ),
    },
    {
      key: "vendor_name",
      header: "Broker / Category",
      cell: (row) => (
        <div className="space-y-0.5 min-w-0">
          <PtTooltipText
            text={toTitleCase(row.vendor_name || "—")}
            className="text-[14px] font-bold text-[var(--pt-text)] block"
          />
          <span className="text-[12.5px] text-[var(--pt-muted)] block">{toTitleCase(row.expense_category)}</span>
        </div>
      ),
    },
    {
      key: "advance_total",
      header: "Advance & FASTag",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.advance_total || 0)}
          subLabel={`FASTag ${formatPtMoney(row.fastag_amount, 0)}`}
          subTone={Number(row.fastag_amount || 0) > 0 ? "blue" : "grey"}
          decimals={2}
        />
      ),
    },
    {
      key: "amount",
      header: "Total Exp ₹",
      align: "right",
      isNumeric: true,
      sortable: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.amount || 0)}
          subLabel={`Net ${formatPtMoney(row.net_settlement_amount, 0)}`}
          subTone="grey"
          decimals={2}
        />
      ),
    },
    {
      key: "status",
      header: "Status",
      cell: (row) => (
        <StatusBadge
          status={row.status}
          variant={row.status === "APPROVED" ? "completed" : row.status === "PENDING" ? "pending" : "danger"}
        />
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trip Expense Register"
        description="Derived audit register across trip settlement sheets, fuel, FASTag tolls, and driver advances."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "Trip Expense Register" },
        ]}
        primaryAction={{
          label: "Export CSV",
          icon: <FileSpreadsheet className="w-4 h-4" />,
          onClick: handleExportCSV,
        }}
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: fetchData,
          },
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <KpiCard title="Total Register Outlay" value={formatCurrency(data?.total_amount || 0)} subtext={`${data?.total_records || 0} vouchers`} />
        <KpiCard title="Fuel / Diesel Total" value={formatCurrency(data?.fuel_total || 0)} subtext="Petrocard & cash diesel" />
        <KpiCard title="Tolls & FASTag Total" value={formatCurrency(data?.toll_total || 0)} subtext="Highway plaza debits" />
        <KpiCard title="Driver Allowances" value={formatCurrency(data?.driver_allowance_total || 0)} subtext="Food & halt bata" />
        <KpiCard title="Advances Adjusted" value={formatCurrency(data?.total_advance_adjusted || 0)} subtext="Settled on trip sheets" />
        <KpiCard title="Total Trip Distance" value={`${data?.total_km_sum || 0} km`} subtext="Recorded trip odometer" />
      </div>

      {/* Filter Bar */}
      <div className="p-4 rounded-2xl bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] flex flex-wrap items-center gap-3">
        <div className="flex-1 min-w-[160px]">
          <label className="text-[11px] font-semibold text-slate-500 uppercase block mb-1">Vehicle</label>
          <Input
            placeholder="Filter by vehicle number"
            value={vehicleFilter}
            onChange={(e) => setVehicleFilter(e.target.value)}
          />
        </div>

        <div className="w-48">
          <label className="text-[11px] font-semibold text-slate-500 uppercase block mb-1">Category</label>
          <SearchableSelect
            size="sm"
            value={categoryFilter}
            onChange={(val) => setCategoryFilter(String(val))}
            options={[
              { value: "", label: "All Categories" },
              { value: "SETTLEMENT", label: "TRIP SETTLEMENT" },
              { value: "DIESEL", label: "DIESEL" },
              { value: "TOLL", label: "TOLL / FASTAG" },
              { value: "MAINTENANCE", label: "MAINTENANCE" },
              { value: "DRIVER_ALLOWANCE", label: "DRIVER ALLOWANCE" },
              { value: "POLICE_RTO", label: "POLICE / RTO" },
              { value: "LOADING_UNLOADING", label: "LOADING / UNLOADING" },
              { value: "MISC", label: "MISCELLANEOUS" },
            ]}
            placeholder="All Categories"
          />
        </div>

        <div className="w-36">
          <label className="text-[11px] font-semibold text-slate-500 uppercase block mb-1">From Date</label>
          <Input type="date" value={fromDate} onChange={(e) => setFromDate(e.target.value)} />
        </div>

        <div className="w-36">
          <label className="text-[11px] font-semibold text-slate-500 uppercase block mb-1">To Date</label>
          <Input type="date" value={toDate} onChange={(e) => setToDate(e.target.value)} />
        </div>

        <div className="pt-5">
          <Button onClick={fetchData} size="sm" className="h-9 px-4">
            <Filter className="w-3.5 h-3.5 mr-1" /> Filter
          </Button>
        </div>
      </div>

      <DataTable
        columns={columns}
        data={data?.items || []}
        isLoading={isLoading}
        enableColumnToggle
        tableId="fleet-trip-expense-register"
      />
    </div>
  );
}
