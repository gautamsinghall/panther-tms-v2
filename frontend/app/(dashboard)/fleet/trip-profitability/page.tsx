"use client";

import React, { useCallback, useEffect, useState } from "react";
import { TrendingUp, Download, RefreshCw } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { KpiCard } from "@/components/ui/kpi-card";
import { DataTable } from "@/components/tables/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { ColumnDef } from "@/types/table";
import { apiClient, downloadAuthenticatedCsv } from "@/lib/api-client";
import { useActiveFinancialYear } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatCurrency, formatDate } from "@/lib/utils";

interface TripProfitRow {
  lr_id: number;
  lr_number: string;
  lr_date: string;
  financial_year?: string | null;
  vehicle_source: string;
  vehicle_number?: string | null;
  challan_number?: string | null;
  driver_name?: string | null;
  vendor_name?: string | null;
  customer_name?: string | null;
  origin_city?: string | null;
  destination_city?: string | null;
  customer_freight_revenue: number;
  actual_trip_cost: number;
  actual_trip_profit: number;
  saved_market_hire_rate: number;
  benchmark_profit: number;
  own_vs_market_difference: number;
  trip_status: string;
}

interface ReportResponse {
  total_trips: number;
  total_revenue: number;
  total_actual_cost: number;
  total_actual_profit: number;
  total_saved_market_benchmark: number;
  total_benchmark_profit: number;
  total_own_vs_market_difference: number;
  items: TripProfitRow[];
}

export default function TripProfitabilityReportPage() {
  const [activeFy] = useActiveFinancialYear();
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const [vehicleNumber, setVehicleNumber] = useState("");
  const [vehicleSource, setVehicleSource] = useState("");
  const [lrNumber, setLrNumber] = useState("");
  const [driverId, setDriverId] = useState("");
  const [customerId, setCustomerId] = useState("");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");

  const [drivers, setDrivers] = useState<any[]>([]);
  const [customers, setCustomers] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([
      apiClient<any[]>("/api/v1/transport/drivers").catch(() => []),
      apiClient<any[]>("/api/v1/general/billing-clients").catch(() => []),
    ]).then(([d, c]) => {
      setDrivers(Array.isArray(d) ? d : []);
      setCustomers(Array.isArray(c) ? c : []);
    });
  }, []);

  const buildQs = useCallback(() => {
    const qs = new URLSearchParams();
    if (activeFy) qs.set("financial_year", activeFy);
    if (vehicleNumber.trim()) qs.set("vehicle_number", vehicleNumber.trim().toUpperCase());
    if (vehicleSource) qs.set("vehicle_source", vehicleSource);
    if (lrNumber.trim()) qs.set("lr_number", lrNumber.trim());
    if (driverId) qs.set("driver_id", driverId);
    if (customerId) qs.set("customer_id", customerId);
    if (fromDate) qs.set("from_date", fromDate);
    if (toDate) qs.set("to_date", toDate);
    return qs.toString();
  }, [activeFy, vehicleNumber, vehicleSource, lrNumber, driverId, customerId, fromDate, toDate]);

  const loadData = useCallback(async () => {
    setIsLoading(true);
    try {
      const res = await apiClient<ReportResponse>(
        `/api/v1/fleet/reports/trip-profitability?${buildQs()}`
      );
      setReport(res || null);
    } catch (err: any) {
      toast.error(err.message || "Failed to load Trip Profitability Report.");
    } finally {
      setIsLoading(false);
    }
  }, [buildQs]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      loadData();
    }, 300);
    return () => window.clearTimeout(timer);
  }, [loadData]);

  const handleExport = async () => {
    try {
      await downloadAuthenticatedCsv(`/api/v1/fleet/reports/trip-profitability/export?${buildQs()}`, `trip_profitability_${activeFy}.csv`);
      toast.success("Trip Profitability CSV exported.");
    } catch (err: any) {
      toast.error(err.message || "Failed to export CSV.");
    }
  };

  const columns: ColumnDef<TripProfitRow>[] = [
    {
      key: "lr_number",
      header: "LR / Challan",
      cell: (row) => (
        <div>
          <div className="font-mono font-bold text-xs text-slate-900">{row.lr_number}</div>
          <div className="text-[11px] text-slate-500">
            {formatDate(row.lr_date)} · {row.challan_number || "No Challan"}
          </div>
        </div>
      ),
    },
    {
      key: "vehicle_number",
      header: "Truck, Source & Driver",
      cell: (row) => (
        <div className="space-y-0.5">
          <VehiclePlate vehicleNumber={row.vehicle_number || "—"} source={row.vehicle_source === "COMPANY" ? "COMPANY" : "MARKET"} />
          <div className="text-[11px] text-slate-600">{row.driver_name || row.vendor_name || "—"} · {row.customer_name || "—"}</div>
        </div>
      ),
    },
    {
      key: "customer_freight_revenue",
      header: "Freight Revenue",
      align: "right",
      cell: (row) => <span className="font-mono text-xs font-semibold">{formatCurrency(row.customer_freight_revenue)}</span>,
    },
    {
      key: "actual_trip_cost",
      header: "Actual Trip Cost",
      align: "right",
      cell: (row) => <span className="font-mono text-xs text-rose-700">{formatCurrency(row.actual_trip_cost)}</span>,
    },
    {
      key: "actual_trip_profit",
      header: "Actual Profit",
      align: "right",
      cell: (row) => (
        <span className={`font-mono text-xs font-bold ${row.actual_trip_profit >= 0 ? "text-emerald-700" : "text-rose-600"}`}>
          {formatCurrency(row.actual_trip_profit)}
        </span>
      ),
    },
    {
      key: "saved_market_hire_rate",
      header: "Market Rate Benchmark",
      align: "right",
      cell: (row) => (
        <div className="text-right font-mono text-xs">
          <div className="text-amber-700">{formatCurrency(row.saved_market_hire_rate)}</div>
          <div className="text-[10px] text-slate-400">Bmk Profit: {formatCurrency(row.benchmark_profit)}</div>
        </div>
      ),
    },
    {
      key: "own_vs_market_difference",
      header: "Own vs Market Gain",
      align: "right",
      cell: (row) => (
        <span className={`font-mono text-xs font-bold ${row.own_vs_market_difference >= 0 ? "text-emerald-700" : "text-rose-600"}`}>
          {row.own_vs_market_difference >= 0 ? "+" : ""}
          {formatCurrency(row.own_vs_market_difference)}
        </span>
      ),
    },
    {
      key: "trip_status",
      header: "Status",
      align: "center",
      cell: (row) => <StatusBadge status={row.trip_status} />,
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trip / LR Profitability & Market Benchmark Comparison"
        description={`Compare actual own-truck contribution vs saved market hire rate benchmark (plus market truck hire profitability) • FY ${activeFy}`}
        secondaryActions={[
          { label: "Export CSV", icon: <Download className="w-4 h-4" />, variant: "outline", onClick: handleExport },
          { label: "Refresh", icon: <RefreshCw className="w-4 h-4" />, variant: "outline", onClick: loadData },
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <KpiCard title={`Freight Revenue (${report?.total_trips || 0} LRs)`} value={formatCurrency(report?.total_revenue || 0)} subtext={`FY ${activeFy}`} icon={<TrendingUp className="w-4 h-4 text-indigo-600" />} />
        <KpiCard title="Actual Trip Cost" value={formatCurrency(report?.total_actual_cost || 0)} subtext="Direct trip / hire expenses" />
        <KpiCard title="Actual Trip Profit" value={formatCurrency(report?.total_actual_profit || 0)} subtext={`Benchmark Profit: ${formatCurrency(report?.total_benchmark_profit || 0)}`} />
        <KpiCard
          title="Own-Truck Advantage"
          value={`${(report?.total_own_vs_market_difference || 0) >= 0 ? "+" : ""}${formatCurrency(report?.total_own_vs_market_difference || 0)}`}
          subtext={`Saved Benchmark: ${formatCurrency(report?.total_saved_market_benchmark || 0)}`}
        />
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 p-4 grid grid-cols-1 sm:grid-cols-4 lg:grid-cols-7 gap-3 text-xs">
        <input type="text" placeholder="LR No..." value={lrNumber} onChange={(e) => setLrNumber(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200" />
        <input type="text" placeholder="Truck No..." value={vehicleNumber} onChange={(e) => setVehicleNumber(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200" />
        <select value={vehicleSource} onChange={(e) => setVehicleSource(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200 bg-white">
          <option value="">All Trucks</option>
          <option value="COMPANY">Own Company Trucks</option>
          <option value="MARKET">Market Hired Trucks</option>
        </select>
        <select value={driverId} onChange={(e) => setDriverId(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200 bg-white">
          <option value="">All Drivers</option>
          {drivers.map((d) => <option key={d.id} value={String(d.id)}>{d.name}</option>)}
        </select>
        <select value={customerId} onChange={(e) => setCustomerId(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200 bg-white">
          <option value="">All Customers</option>
          {customers.map((c) => <option key={c.id} value={String(c.id)}>{c.name}</option>)}
        </select>
        <input type="date" value={fromDate} onChange={(e) => setFromDate(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200" />
        <input type="date" value={toDate} onChange={(e) => setToDate(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200" />
      </div>

      <DataTable columns={columns} data={report?.items || []} isLoading={isLoading} />
    </div>
  );
}
