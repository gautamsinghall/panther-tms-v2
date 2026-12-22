"use client";

import React, { useCallback, useEffect, useState } from "react";
import { ArrowUpRight, ArrowDownRight, RefreshCw, Download } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef } from "@/types/table";
import { KpiCard } from "@/components/ui/kpi-card";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { Button } from "@/components/ui/button";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { apiClient, downloadAuthenticatedCsv } from "@/lib/api-client";
import { useActiveFinancialYear } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatCurrency, formatDate } from "@/lib/utils";

interface TripDrilldown {
  lr_id: number;
  lr_number: string;
  lr_date: string;
  origin_city?: string;
  destination_city?: string;
  freight_revenue: number;
  diesel_cost: number;
  toll_cost: number;
  driver_cost: number;
  loading_unloading_cost?: number;
  maintenance_cost: number;
  other_cost: number;
  hire_challan_cost: number;
  total_expense: number;
  net_margin: number;
  margin_pct: number;
  market_hire_benchmark?: number;
  benchmark_profit?: number;
  own_vs_market_variance?: number;
}

interface TruckPnLVehicle {
  vehicle_number: string;
  vehicle_type: string;
  model: string;
  total_trips: number;
  total_revenue: number;
  fuel_cost: number;
  toll_cost: number;
  maintenance_cost: number;
  driver_cost: number;
  loading_unloading_cost?: number;
  hire_cost: number;
  other_cost: number;
  insurance_cost?: number;
  depreciation_cost?: number;
  loan_interest_cost?: number;
  total_operating_cost: number;
  net_profit: number;
  profit_margin_pct: number;
  market_hire_benchmark_total?: number;
  benchmark_comparison_diff?: number;
  trips: TripDrilldown[];
}

interface TruckPnLData {
  summary: {
    total_vehicles: number;
    total_trips: number;
    total_revenue: number;
    total_operating_costs: number;
    total_net_profit: number;
    avg_profit_margin_pct: number;
    total_market_benchmark?: number;
  };
  vehicles: TruckPnLVehicle[];
}

export default function TruckPnLPage() {
  const [activeFy] = useActiveFinancialYear();
  const [data, setData] = useState<TruckPnLData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedVehicle, setSelectedVehicle] = useState<TruckPnLVehicle | null>(null);

  const [vehicleNumber, setVehicleNumber] = useState("");
  const [vehicleSource, setVehicleSource] = useState("");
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

  const buildQueryString = useCallback(() => {
    const qs = new URLSearchParams();
    if (activeFy) qs.set("financial_year", activeFy);
    if (vehicleNumber.trim()) qs.set("vehicle_number", vehicleNumber.trim().toUpperCase());
    if (vehicleSource) qs.set("vehicle_source", vehicleSource);
    if (driverId) qs.set("driver_id", driverId);
    if (customerId) qs.set("customer_id", customerId);
    if (fromDate) qs.set("from_date", fromDate);
    if (toDate) qs.set("to_date", toDate);
    return qs.toString();
  }, [activeFy, vehicleNumber, vehicleSource, driverId, customerId, fromDate, toDate]);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const qs = buildQueryString();
      const res = await apiClient<TruckPnLData>(`/api/v1/fleet/truck-pnl?${qs}`);
      if (res && res.vehicles) setData(res);
    } catch (e: any) {
      toast.error(e.message || "Failed to load Truck-Wise P&L.");
    } finally {
      setIsLoading(false);
    }
  }, [buildQueryString]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      fetchData();
    }, 300);
    return () => window.clearTimeout(timer);
  }, [fetchData]);

  const handleExport = async () => {
    try {
      await downloadAuthenticatedCsv(`/api/v1/fleet/reports/truck-pnl/export?${buildQueryString()}`, `truck_pnl_${activeFy}.csv`);
      toast.success("Truck-Wise P&L CSV exported.");
    } catch (e: any) {
      toast.error(e.message || "Failed to export Truck-Wise P&L.");
    }
  };

  const columns: ColumnDef<TruckPnLVehicle>[] = [
    {
      key: "vehicle_number",
      header: "Vehicle & Ownership",
      sortable: true,
      cell: (row) => (
        <div>
          <div className="flex items-center gap-2">
            <VehiclePlate vehicleNumber={row.vehicle_number} source={row.vehicle_type === "COMPANY" ? "COMPANY" : "MARKET"} />
            <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-slate-100 border border-slate-200 text-slate-700">
              {row.vehicle_type}
            </span>
          </div>
          <div className="text-xs text-slate-500 mt-1 font-mono">{row.model} ({row.total_trips} trips)</div>
        </div>
      ),
    },
    {
      key: "total_revenue",
      header: "Freight Revenue",
      align: "right",
      isNumeric: true,
      sortable: true,
      cell: (row) => <span className="font-mono font-bold text-slate-900 tabular-nums">{formatCurrency(row.total_revenue)}</span>,
    },
    {
      key: "fuel_cost",
      header: "Diesel / Toll / Driver",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <div className="text-right font-mono text-[11px] text-slate-600 tabular-nums">
          <div>D: {formatCurrency(row.fuel_cost)} · T: {formatCurrency(row.toll_cost)}</div>
          <div>Drv: {formatCurrency(row.driver_cost)}</div>
        </div>
      ),
    },
    {
      key: "depreciation_cost",
      header: "Repairs / Ins / Dep / Int",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <div className="text-right font-mono text-[11px] text-slate-600 tabular-nums">
          <div>Rep: {formatCurrency(row.maintenance_cost)} · Ins: {formatCurrency(row.insurance_cost || 0)}</div>
          <div>Dep: {formatCurrency(row.depreciation_cost || 0)} · Int: {formatCurrency(row.loan_interest_cost || 0)}</div>
        </div>
      ),
    },
    {
      key: "total_operating_cost",
      header: "Total Cost",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs font-semibold text-slate-800 tabular-nums">
          {formatCurrency(row.total_operating_cost)}
        </span>
      ),
    },
    {
      key: "net_profit",
      header: "Actual Net Profit",
      align: "right",
      isNumeric: true,
      sortable: true,
      cell: (row) => {
        const isPos = row.net_profit >= 0;
        return (
          <span className={`font-mono font-bold tabular-nums ${isPos ? "text-emerald-600" : "text-rose-600"}`}>
            {formatCurrency(row.net_profit)}
          </span>
        );
      },
    },
    {
      key: "profit_margin_pct",
      header: "Margin & Benchmark Diff",
      align: "right",
      cell: (row) => {
        const isPos = row.profit_margin_pct >= 0;
        const diff = Number(row.benchmark_comparison_diff || 0);
        return (
          <div className="text-right space-y-0.5">
            <span
              className={`inline-flex items-center gap-0.5 font-mono text-xs font-bold px-2 py-0.5 rounded border ${
                isPos ? "bg-emerald-50 border-emerald-200 text-emerald-700" : "bg-rose-50 border-rose-200 text-rose-700"
              }`}
            >
              {isPos ? <ArrowUpRight className="w-3 h-3 text-emerald-600" /> : <ArrowDownRight className="w-3 h-3 text-rose-600" />}
              {row.profit_margin_pct}%
            </span>
            {Number(row.market_hire_benchmark_total || 0) > 0 && (
              <div className={`text-[10px] font-mono ${diff >= 0 ? "text-emerald-700" : "text-rose-600"}`}>
                vs Mkt: {diff >= 0 ? "+" : ""}{formatCurrency(diff)}
              </div>
            )}
          </div>
        );
      },
    },
    {
      key: "actions",
      header: "Trips",
      align: "center",
      minWidth: "100px",
      cell: (row) => (
        <Button
          size="sm"
          variant="outline"
          className="text-xs h-7 px-2.5 font-medium"
          onClick={() => setSelectedVehicle(row)}
        >
          Trips ({row.trips.length})
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Truck-Wise Profit & Loss"
        description={`Actual truck profitability across freight revenue, diesel, toll, repairs, driver costs, insurance, depreciation & loan interest • FY ${activeFy}`}
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "Truck P&L" },
        ]}
        secondaryActions={[
          { label: "Export CSV", icon: <Download className="w-4 h-4" />, variant: "outline", onClick: handleExport },
          { label: "Refresh", icon: <RefreshCw className="w-4 h-4" />, variant: "outline", onClick: fetchData },
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <KpiCard title={`Fleet Revenue (FY ${activeFy})`} value={formatCurrency(data?.summary.total_revenue || 0)} subtext={`${data?.summary.total_trips || 0} trips across ${data?.summary.total_vehicles || 0} trucks`} />
        <KpiCard title="Actual Costs & Overheads" value={formatCurrency(data?.summary.total_operating_costs || 0)} subtext="Trip expenses, repairs, ins, dep, int" />
        <KpiCard title="Actual Net Profit" value={formatCurrency(data?.summary.total_net_profit || 0)} subtext={`${data?.summary.avg_profit_margin_pct || 0}% avg margin`} />
        <KpiCard
          title="Own vs Market Benchmark"
          value={formatCurrency(data?.vehicles.reduce((s, v) => s + Number(v.benchmark_comparison_diff || 0), 0) || 0)}
          subtext={`Saved benchmark: ${formatCurrency(data?.summary.total_market_benchmark || 0)}`}
        />
      </div>

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-6 gap-3 text-xs">
        <input
          type="text"
          placeholder="Truck number..."
          value={vehicleNumber}
          onChange={(e) => setVehicleNumber(e.target.value)}
          className="h-9 px-3 rounded-lg border border-slate-200"
        />
        <select value={vehicleSource} onChange={(e) => setVehicleSource(e.target.value)} className="h-9 px-3 rounded-lg border border-slate-200 bg-white">
          <option value="">All Ownership</option>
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

      <DataTable columns={columns} data={data?.vehicles || []} isLoading={isLoading} />

      <EntityDrawer
        isOpen={Boolean(selectedVehicle)}
        onClose={() => setSelectedVehicle(null)}
        title={selectedVehicle ? `Trip P&L Drilldown: ${selectedVehicle.vehicle_number}` : "Trip Drilldown"}
        description="Trip-by-trip revenue vs actual expenses and market benchmark comparison"
        size="full"
      >
        {selectedVehicle && (
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 space-y-5">
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs bg-slate-50 p-4 rounded-xl border border-slate-200">
              <div><span className="text-slate-500 block">Revenue</span><strong className="font-mono">{formatCurrency(selectedVehicle.total_revenue)}</strong></div>
              <div><span className="text-slate-500 block">Total Cost</span><strong className="font-mono">{formatCurrency(selectedVehicle.total_operating_cost)}</strong></div>
              <div><span className="text-slate-500 block">Depreciation / Interest</span><strong className="font-mono">{formatCurrency((selectedVehicle.depreciation_cost || 0) + (selectedVehicle.loan_interest_cost || 0))}</strong></div>
              <div><span className="text-slate-500 block">Insurance / Repairs</span><strong className="font-mono">{formatCurrency((selectedVehicle.insurance_cost || 0) + selectedVehicle.maintenance_cost)}</strong></div>
              <div><span className="text-slate-500 block">Net Profit</span><strong className="font-mono text-emerald-700">{formatCurrency(selectedVehicle.net_profit)}</strong></div>
            </div>

            <div className="overflow-x-auto rounded-xl border border-slate-200">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold uppercase text-[11px]">
                  <tr>
                    <th className="py-2.5 px-3">LR #</th>
                    <th className="py-2.5 px-3">Route</th>
                    <th className="py-2.5 px-3 text-right">Freight</th>
                    <th className="py-2.5 px-3 text-right">Fuel</th>
                    <th className="py-2.5 px-3 text-right">Toll</th>
                    <th className="py-2.5 px-3 text-right">Driver</th>
                    <th className="py-2.5 px-3 text-right">Total Exp</th>
                    <th className="py-2.5 px-3 text-right">Actual Profit</th>
                    <th className="py-2.5 px-3 text-right">Mkt Benchmark</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {selectedVehicle.trips.map((trip) => (
                    <tr key={trip.lr_id}>
                      <td className="py-2.5 px-3 font-mono font-semibold">{trip.lr_number}<div className="text-[11px] text-slate-500">{formatDate(trip.lr_date)}</div></td>
                      <td className="py-2.5 px-3">{trip.origin_city} → {trip.destination_city}</td>
                      <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(trip.freight_revenue)}</td>
                      <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(trip.diesel_cost)}</td>
                      <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(trip.toll_cost)}</td>
                      <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(trip.driver_cost)}</td>
                      <td className="py-2.5 px-3 text-right font-mono">{formatCurrency(trip.total_expense)}</td>
                      <td className="py-2.5 px-3 text-right font-mono font-bold text-emerald-700">{formatCurrency(trip.net_margin)}</td>
                      <td className="py-2.5 px-3 text-right font-mono text-amber-700">{formatCurrency(trip.market_hire_benchmark || 0)}</td>
                    </tr>
                  ))}
                  {selectedVehicle.trips.length === 0 && (
                    <tr><td colSpan={9} className="py-6 text-center text-slate-500">No trip-linked LRs in this period.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </EntityDrawer>
    </div>
  );
}
