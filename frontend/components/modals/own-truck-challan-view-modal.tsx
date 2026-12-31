"use client";

import React from "react";
import { formatCurrency } from "@/lib/utils";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

export interface OwnTruckChallanPrintRecord {
  id: number;
  otc_number: string;
  otc_date: string;
  financial_year?: string | null;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  lr_id?: number | null;
  lr_number?: string | null;
  job_id?: number | null;
  job_number?: string | null;
  trip_number?: string | null;
  company_vehicle_id?: number;
  vehicle_number: string;
  vehicle_type?: string | null;
  driver_id?: number;
  driver_name?: string | null;
  driver_phone?: string | null;
  from_location: string;
  to_location: string;
  opening_odometer_km?: number | null;
  closing_odometer_km?: number | null;
  total_km?: number | null;
  estimated_km?: number | null;
  market_hire_benchmark: number;
  benchmark_notes?: string | null;
  status: string;
  remarks?: string | null;
  closure_remarks?: string | null;
  total_advances_paid?: number;
  total_trip_expenses?: number;
  driver_paid_expenses?: number;
  company_paid_expenses?: number;
  driver_settlement_amount?: number;
  driver_outstanding_balance?: number;
  lr_freight_revenue?: number;
  estimated_own_profit?: number;
  benchmark_profit?: number;
  own_vs_market_variance?: number;
  is_lr_billed?: boolean;
  has_settled_driver?: boolean;
  closure_blockers?: string[];
}

interface OwnTruckChallanViewModalProps {
  isOpen: boolean;
  challan: OwnTruckChallanPrintRecord | null;
  onClose: () => void;
  onEdit?: (challan: OwnTruckChallanPrintRecord) => void;
}

export function OwnTruckChallanViewModal({
  isOpen,
  challan,
  onClose,
  onEdit,
}: OwnTruckChallanViewModalProps) {
  if (!isOpen || !challan) return null;

  const isCancelled = challan.status === "CANCELLED";
  const isClosed = challan.status === "CLOSED";
  const statusLabel = (challan.status || "CREATED").replace(/_/g, " ");
  const statusPillClass = isCancelled
    ? "bg-rose-50 text-rose-700 border-rose-200"
    : isClosed
      ? "bg-emerald-50 text-emerald-700 border-emerald-200"
      : "bg-indigo-50 text-indigo-700 border-indigo-200";
  const statusToneText = isCancelled
    ? "text-rose-700"
    : isClosed
      ? "text-emerald-700"
      : "text-indigo-700";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${statusPillClass}`}
    >
      {statusLabel}
    </span>
  );

  const referencePill = challan.lr_number ? (
    <span className="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
      LR #{challan.lr_number}
    </span>
  ) : null;

  const runKm =
    challan.total_km ??
    (challan.opening_odometer_km != null && challan.closing_odometer_km != null
      ? Math.max(0, challan.closing_odometer_km - challan.opening_odometer_km)
      : null);

  const detailFields: Array<TripPrintFieldItem | false> = [
    Boolean(challan.lr_number) && {
      label: "Linked LR / GR No.",
      value: challan.lr_number,
      mono: true,
      highlight: true,
    },
    Boolean(challan.job_number) && {
      label: "Linked Job Order",
      value: challan.job_number,
      mono: true,
    },
    Boolean(challan.trip_number) && {
      label: "Trip Reference",
      value: challan.trip_number,
      mono: true,
    },
    Boolean(challan.vehicle_type) && {
      label: "Vehicle Type",
      value: challan.vehicle_type,
    },
    {
      label: "Assigned Driver",
      value: [challan.driver_name, challan.driver_phone].filter(Boolean).join(" · ") || "—",
    },
    Boolean(challan.financial_year) && {
      label: "Financial Year",
      value: challan.financial_year,
      mono: true,
    },
    {
      label: "Opening Odometer",
      value:
        challan.opening_odometer_km != null
          ? `${challan.opening_odometer_km.toLocaleString("en-IN")} km`
          : "—",
      mono: true,
    },
    {
      label: "Closing Odometer",
      value:
        challan.closing_odometer_km != null
          ? `${challan.closing_odometer_km.toLocaleString("en-IN")} km`
          : "Pending Closure",
      mono: true,
    },
    Boolean(runKm != null || challan.estimated_km != null) && {
      label: runKm != null ? "Actual Distance Run" : "Estimated Distance",
      value: `${Number(runKm ?? challan.estimated_km ?? 0).toLocaleString("en-IN")} km`,
      mono: true,
    },
    {
      label: "LR Billing Status",
      value: challan.is_lr_billed ? "Billed" : "Unbilled / Pending",
    },
    {
      label: "Driver Settlement",
      value: challan.has_settled_driver ? "Settled" : "Pending Settlement",
    },
    Boolean(challan.benchmark_notes) && {
      label: "Benchmark Source",
      value: challan.benchmark_notes,
    },
  ];

  const variance = Number(challan.own_vs_market_variance || 0);
  const combinedRemarks = [
    challan.remarks,
    challan.closure_remarks ? `Closure Note: ${challan.closure_remarks}` : null,
  ]
    .filter(Boolean)
    .join(" | ");

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      onEdit={
        onEdit && !isClosed && !isCancelled ? () => onEdit(challan) : undefined
      }
      editLabel="Edit Challan"
      topBarTitle="Own Truck Challan"
      subBarText={`Company Fleet Dispatch #${challan.id} · Dated ${formatDateDMY(challan.otc_date)}`}
      docNumber={challan.otc_number}
      docDate={challan.otc_date}
      ribbonTitle="OWN TRUCK CHALLAN"
      footerDocLabel="Own Truck Challan (OTC)"
      copyTag="FLEET DISPATCH COPY"
      pdfFileName={`OTC_${challan.otc_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      issuingOfficeId={challan.issuing_office_id}
      issuingOfficeName={challan.issuing_office_name}
      isVoid={isCancelled}
      statusBadge={statusBadge}
      referencePill={referencePill}
      metaItems={[
        { label: "OTC NUMBER", value: challan.otc_number, mono: true, colSpan: "col-span-3" },
        { label: "OTC DATE", value: formatDateDMY(challan.otc_date), mono: true, colSpan: "col-span-2" },
        { label: "OWN VEHICLE", value: challan.vehicle_number || "—", mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: statusLabel, toneClass: `${statusToneText} uppercase`, colSpan: "col-span-2" },
      ]}
      highlightItems={[
        { label: "ORIGIN HUB", value: challan.from_location || "—" },
        { label: "DESTINATION HUB", value: challan.to_location || "—" },
        {
          label: "ACTUAL TRIP COST",
          value: formatCurrency(challan.total_trip_expenses || 0),
          mono: true,
        },
      ]}
      fields={detailFields}
      remarks={combinedRemarks || null}
      voidMessage="CANCELLED OTC: Own Truck Challan has been cancelled."
      wordsAmount={challan.total_trip_expenses || challan.lr_freight_revenue || 0}
      partyName={challan.driver_name || challan.vehicle_number}
    >
      <div className="border-b border-slate-300">
        <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 flex items-center justify-between">
          <span>OWN TRUCK COST, ADVANCES &amp; BENCHMARK COMPARISON</span>
          <span className="text-[10px] font-semibold text-amber-700 normal-case">
            Market Benchmark is for comparison only (zero accounting payable)
          </span>
        </div>

        <table className="w-full text-[11px] border-collapse">
          <thead>
            <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
              <th className="py-2 px-3 text-left border-r border-slate-300">METRIC / COST HEAD</th>
              <th className="py-2 px-3 text-left border-r border-slate-300">NOTES</th>
              <th className="py-2 px-3 text-right w-36">AMOUNT (₹)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            <tr>
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                Customer Freight Revenue (Linked LR)
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                {challan.lr_number || "No linked LR"}
              </td>
              <td className="py-1.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                {formatCurrency(challan.lr_freight_revenue || 0)}
              </td>
            </tr>
            <tr className="bg-slate-50/50">
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                Driver Advances Paid (ATD)
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                Driver running open balance: {formatCurrency(challan.driver_outstanding_balance || 0)}
              </td>
              <td className="py-1.5 px-3 text-right font-mono font-semibold text-slate-900 tabular-nums">
                {formatCurrency(challan.total_advances_paid || 0)}
              </td>
            </tr>
            <tr>
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                Driver-Paid Trip Expenses
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                Reimbursable / settled via Driver Settlement
              </td>
              <td className="py-1.5 px-3 text-right font-mono text-slate-900 tabular-nums">
                {formatCurrency(challan.driver_paid_expenses || 0)}
              </td>
            </tr>
            <tr className="bg-slate-50/50">
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                Company-Paid Expenses (Diesel / FASTag)
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                Direct petrocard / FASTag wallet charges
              </td>
              <td className="py-1.5 px-3 text-right font-mono text-slate-900 tabular-nums">
                {formatCurrency(challan.company_paid_expenses || 0)}
              </td>
            </tr>
            <tr className="bg-[#f8fafc] font-bold">
              <td className="py-2 px-3 text-slate-900 border-r border-slate-200">
                Total Actual Own Truck Trip Cost
              </td>
              <td className="py-2 px-3 text-slate-600 font-normal border-r border-slate-200">
                Driver-paid + Company-paid trip expenses
              </td>
              <td className="py-2 px-3 text-right font-mono text-rose-700 tabular-nums">
                {formatCurrency(challan.total_trip_expenses || 0)}
              </td>
            </tr>
          </tbody>
        </table>

        <div className="grid grid-cols-12 bg-[#eef4f9] border-t border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase text-center">
          <div className="col-span-3 py-1.5 px-2">FREIGHT REVENUE</div>
          <div className="col-span-3 py-1.5 px-2">MARKET HIRE BENCHMARK</div>
          <div className="col-span-3 py-1.5 px-2">ACTUAL OWN COST</div>
          <div className="col-span-3 py-1.5 px-2">OWN VS MARKET SAVINGS</div>
        </div>
        <div className="grid grid-cols-12 divide-x divide-slate-300 text-xs">
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {formatCurrency(challan.lr_freight_revenue || 0)}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-amber-700 tabular-nums">
            {formatCurrency(challan.market_hire_benchmark || 0)}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-rose-700 tabular-nums">
            {formatCurrency(challan.total_trip_expenses || 0)}
          </div>
          <div
            className={`col-span-3 p-2.5 text-center font-mono font-bold tabular-nums ${
              variance >= 0 ? "bg-[#f0fdf4] text-emerald-700" : "bg-rose-50 text-rose-700"
            }`}
          >
            {variance >= 0 ? "+" : "-"}
            {formatCurrency(Math.abs(variance))}
          </div>
        </div>
      </div>
    </TripPrintShell>
  );
}
