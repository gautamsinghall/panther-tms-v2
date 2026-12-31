"use client";

import React from "react";
import { formatCurrency } from "@/lib/utils";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

export type FleetPrintPayload =
  | {
      kind: "service";
      record: {
        id: number;
        job_card_number: string;
        vehicle_number: string;
        service_type: string;
        workshop_name: string;
        service_date: string;
        completion_date?: string;
        odometer_km: number;
        description_of_work?: string;
        parts_cost: number;
        labor_cost: number;
        total_cost: number;
        invoice_number?: string;
        status: string;
        remarks?: string;
      };
    }
  | {
      kind: "tyre";
      record: {
        id: number;
        serial_number: string;
        brand: string;
        size: string;
        vehicle_number?: string;
        axle_position?: string;
        initial_tread_depth_mm: number;
        current_tread_depth_mm: number;
        installed_date?: string;
        installed_odometer_km: number;
        total_km_run: number;
        purchase_cost: number;
        status: string;
        remarks?: string;
      };
    }
  | {
      kind: "document";
      record: {
        id: number;
        vehicle_number: string;
        vehicle_type: string;
        doc_type: string;
        document_number: string;
        issuing_authority?: string;
        valid_from?: string;
        valid_till: string;
        days_to_expire: number;
        status: string;
        remarks?: string;
      };
    };

interface FleetRecordPrintModalProps {
  isOpen: boolean;
  payload: FleetPrintPayload | null;
  onClose: () => void;
}

export function FleetRecordPrintModal({
  isOpen,
  payload,
  onClose,
}: FleetRecordPrintModalProps) {
  if (!isOpen || !payload) return null;

  if (payload.kind === "service") {
    const r = payload.record;
    const statusLabel = (r.status || "COMPLETED").replace(/_/g, " ");
    const fields: Array<TripPrintFieldItem | false> = [
      { label: "Service Type", value: r.service_type.replace(/_/g, " ") },
      { label: "Workshop Hub", value: r.workshop_name || "—" },
      { label: "Service Date", value: formatDateDMY(r.service_date), mono: true },
      Boolean(r.completion_date) && { label: "Completion Date", value: formatDateDMY(r.completion_date), mono: true },
      { label: "Odometer Reading", value: `${Number(r.odometer_km || 0).toLocaleString("en-IN")} KM`, mono: true },
      Boolean(r.invoice_number) && { label: "Workshop Invoice #", value: r.invoice_number, mono: true },
      Boolean(r.description_of_work) && { label: "Work Carried Out", value: r.description_of_work },
    ];

    return (
      <TripPrintShell
        isOpen={isOpen}
        onClose={onClose}
        topBarTitle="Workshop Job Card"
        subBarText={`Maintenance Record #${r.id} · Service Date ${formatDateDMY(r.service_date)}`}
        docNumber={r.job_card_number}
        docDate={r.service_date}
        ribbonTitle="WORKSHOP JOB CARD"
        footerDocLabel="Workshop Service Job Card"
        copyTag="FLEET MAINTENANCE COPY"
        pdfFileName={`Job_Card_${r.job_card_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
        statusBadge={<span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full border bg-indigo-50 text-indigo-700 border-indigo-200">{statusLabel}</span>}
        metaItems={[
          { label: "JOB CARD NO.", value: r.job_card_number, mono: true, colSpan: "col-span-3" },
          { label: "SERVICE DATE", value: formatDateDMY(r.service_date), mono: true, colSpan: "col-span-2" },
          { label: "VEHICLE NO.", value: r.vehicle_number, mono: true, colSpan: "col-span-2" },
          { label: "STATUS", value: statusLabel, toneClass: "text-indigo-700 uppercase", colSpan: "col-span-2" },
        ]}
        highlightItems={[
          { label: "WORKSHOP", value: r.workshop_name || "—" },
          { label: "CLASSIFICATION", value: r.service_type.replace(/_/g, " ") },
          { label: "TOTAL COST", value: formatCurrency(r.total_cost || 0), mono: true },
        ]}
        fields={fields}
        remarks={r.remarks || r.description_of_work}
        wordsAmount={r.total_cost || 0}
        partyName={r.workshop_name || r.vehicle_number}
      >
        <div className="border-b border-slate-300">
          <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300">
            REPAIR &amp; MAINTENANCE COST BREAKDOWN
          </div>
          <table className="w-full text-[11px] border-collapse">
            <thead>
              <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
                <th className="py-2 px-3 text-left border-r border-slate-300">COST COMPONENT</th>
                <th className="py-2 px-3 text-left border-r border-slate-300">WORK DESCRIPTION</th>
                <th className="py-2 px-3 text-right w-36">AMOUNT (₹)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              <tr>
                <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">Spare Parts &amp; Consumables</td>
                <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">{r.description_of_work || "Workshop parts"}</td>
                <td className="py-1.5 px-3 text-right font-mono font-semibold text-slate-900">{formatCurrency(r.parts_cost || 0)}</td>
              </tr>
              <tr className="bg-slate-50/50">
                <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">Workshop Labor &amp; Service Charges</td>
                <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">{r.workshop_name}</td>
                <td className="py-1.5 px-3 text-right font-mono font-semibold text-slate-900">{formatCurrency(r.labor_cost || 0)}</td>
              </tr>
              <tr className="bg-[#f8fafc] font-bold">
                <td colSpan={2} className="py-2 px-3 text-right uppercase text-[10px] border-r border-slate-200 text-slate-700">Total Workshop Job Cost</td>
                <td className="py-2 px-3 text-right font-mono text-indigo-700">{formatCurrency(r.total_cost || 0)}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </TripPrintShell>
    );
  }

  if (payload.kind === "tyre") {
    const r = payload.record;
    const statusLabel = (r.status || "MOUNTED_GOOD").replace(/_/g, " ");
    const fields: Array<TripPrintFieldItem | false> = [
      { label: "Tyre Serial No.", value: r.serial_number, mono: true, highlight: true },
      { label: "Brand & Size", value: `${r.brand} (${r.size})` },
      { label: "Mounted Vehicle", value: r.vehicle_number || "Depot Inventory", mono: true },
      { label: "Axle Position", value: r.axle_position || "Spare" },
      { label: "Initial Tread Depth", value: `${r.initial_tread_depth_mm} mm`, mono: true },
      { label: "Current Tread Depth", value: `${r.current_tread_depth_mm} mm`, mono: true },
      Boolean(r.installed_date) && { label: "Installed Date", value: formatDateDMY(r.installed_date), mono: true },
      { label: "Installed Odometer", value: `${Number(r.installed_odometer_km || 0).toLocaleString("en-IN")} KM`, mono: true },
      { label: "Total KM Run", value: `${Number(r.total_km_run || 0).toLocaleString("en-IN")} KM`, mono: true },
      { label: "Purchase Cost", value: formatCurrency(r.purchase_cost || 0), mono: true },
    ];

    return (
      <TripPrintShell
        isOpen={isOpen}
        onClose={onClose}
        topBarTitle="Tyre Asset Card"
        subBarText={`Tyre Lifecycle Record #${r.id} · ${r.brand} ${r.size}`}
        docNumber={r.serial_number}
        docDate={r.installed_date}
        ribbonTitle="TYRE ASSET CARD"
        footerDocLabel="Tyre Lifecycle Record"
        copyTag="FLEET INVENTORY COPY"
        pdfFileName={`Tyre_${r.serial_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
        statusBadge={<span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full border bg-indigo-50 text-indigo-700 border-indigo-200">{statusLabel}</span>}
        metaItems={[
          { label: "SERIAL NUMBER", value: r.serial_number, mono: true, colSpan: "col-span-3" },
          { label: "BRAND / SIZE", value: `${r.brand} · ${r.size}`, colSpan: "col-span-2" },
          { label: "VEHICLE NO.", value: r.vehicle_number || "DEPOT", mono: true, colSpan: "col-span-2" },
          { label: "STATUS", value: statusLabel, toneClass: "text-indigo-700 uppercase", colSpan: "col-span-2" },
        ]}
        highlightItems={[
          { label: "AXLE POSITION", value: r.axle_position || "Spare" },
          { label: "TREAD DEPTH", value: `${r.current_tread_depth_mm} / ${r.initial_tread_depth_mm} mm`, mono: true },
          { label: "PURCHASE COST", value: formatCurrency(r.purchase_cost || 0), mono: true },
        ]}
        fields={fields}
        remarks={r.remarks}
        wordsAmount={r.purchase_cost || 0}
        partyName={r.vehicle_number || "Depot Inventory"}
      >
        <div className="border-b border-slate-300 p-3 bg-white text-[11px]">
          <div className="grid grid-cols-3 gap-3 border border-slate-200 rounded p-2.5 bg-slate-50/50">
            <div>
              <span className="text-[9.5px] font-bold uppercase text-slate-500 block">Tread Wear</span>
              <span className="font-mono font-bold text-slate-900">
                {(Number(r.initial_tread_depth_mm || 0) - Number(r.current_tread_depth_mm || 0)).toFixed(1)} mm worn
              </span>
            </div>
            <div>
              <span className="text-[9.5px] font-bold uppercase text-slate-500 block">Total Distance Run</span>
              <span className="font-mono font-bold text-slate-900">{Number(r.total_km_run || 0).toLocaleString("en-IN")} KM</span>
            </div>
            <div>
              <span className="text-[9.5px] font-bold uppercase text-slate-500 block">Cost / KM</span>
              <span className="font-mono font-bold text-indigo-700">
                {r.total_km_run > 0 ? `₹${(Number(r.purchase_cost || 0) / r.total_km_run).toFixed(2)} / km` : "—"}
              </span>
            </div>
          </div>
        </div>
      </TripPrintShell>
    );
  }

  const d = payload.record;
  const docStatus = d.days_to_expire <= 0 ? "EXPIRED" : d.days_to_expire <= 30 ? "EXPIRING SOON" : "VALID";
  const fields: Array<TripPrintFieldItem | false> = [
    { label: "Vehicle Number", value: d.vehicle_number, mono: true, highlight: true },
    { label: "Vehicle Source", value: d.vehicle_type },
    { label: "Document Type", value: d.doc_type.replace(/_/g, " ") },
    { label: "Policy / Cert #", value: d.document_number, mono: true },
    Boolean(d.issuing_authority) && { label: "Issuing Authority", value: d.issuing_authority },
    Boolean(d.valid_from) && { label: "Valid From", value: formatDateDMY(d.valid_from), mono: true },
    { label: "Valid Till", value: formatDateDMY(d.valid_till), mono: true },
    { label: "Remaining Validity", value: d.days_to_expire > 0 ? `${d.days_to_expire} days` : "Expired", mono: true },
  ];

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      topBarTitle="Vehicle Compliance"
      subBarText={`Compliance Certificate #${d.id} · ${d.doc_type.replace(/_/g, " ")}`}
      docNumber={d.document_number}
      docDate={d.valid_from || d.valid_till}
      ribbonTitle="COMPLIANCE RECORD"
      footerDocLabel="Vehicle Compliance Record"
      copyTag="RTO / FLEET COMPLIANCE"
      pdfFileName={`Compliance_${d.vehicle_number}_${d.doc_type}.pdf`}
      isVoid={d.days_to_expire <= 0}
      statusBadge={<span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full border bg-indigo-50 text-indigo-700 border-indigo-200">{docStatus}</span>}
      metaItems={[
        { label: "POLICY / CERT NO.", value: d.document_number, mono: true, colSpan: "col-span-3" },
        { label: "VALID TILL", value: formatDateDMY(d.valid_till), mono: true, colSpan: "col-span-2" },
        { label: "VEHICLE NO.", value: d.vehicle_number, mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: docStatus, toneClass: d.days_to_expire <= 0 ? "text-rose-700 uppercase" : "text-emerald-700 uppercase", colSpan: "col-span-2" },
      ]}
      highlightItems={[
        { label: "DOCUMENT TYPE", value: d.doc_type.replace(/_/g, " ") },
        { label: "ISSUING AUTHORITY", value: d.issuing_authority || "—" },
        { label: "DAYS REMAINING", value: d.days_to_expire > 0 ? `${d.days_to_expire} Days` : "Expired", mono: true },
      ]}
      fields={fields}
      remarks={d.remarks}
      wordsAmount={0}
      partyName={d.vehicle_number}
    >
      <div className="border-b border-slate-300 p-3 bg-white text-[11px] text-slate-700">
        Recorded compliance certificate for <strong className="font-mono text-slate-900">{d.vehicle_number}</strong> ({d.vehicle_type}) valid until <strong className="font-mono text-slate-900">{formatDateDMY(d.valid_till)}</strong>.
      </div>
    </TripPrintShell>
  );
}
