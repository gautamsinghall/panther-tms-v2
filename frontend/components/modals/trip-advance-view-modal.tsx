"use client";

import React from "react";
import { TripAdvanceRecord } from "@/types/fleet-trip";
import { formatCurrency } from "@/lib/utils";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

interface TripAdvanceViewModalProps {
  isOpen: boolean;
  advance: TripAdvanceRecord | null;
  onClose: () => void;
  onEdit?: (advance: TripAdvanceRecord) => void;
}

export function TripAdvanceViewModal({
  isOpen,
  advance,
  onClose,
  onEdit,
}: TripAdvanceViewModalProps) {
  if (!isOpen || !advance) return null;

  const lines = advance.lines || [];
  const totalDr = lines
    .filter((l) => l.dr_cr === "DR")
    .reduce((acc, l) => acc + Number(l.amount || 0), 0);
  const totalCr = lines
    .filter((l) => l.dr_cr === "CR")
    .reduce((acc, l) => acc + Number(l.amount || 0), 0);

  const crSources = Array.from(
    new Set(
      lines
        .filter((l) => l.dr_cr === "CR" && l.account_name)
        .map((l) => l.account_name as string)
    )
  ).join(", ");

  const rawStatus = advance.is_void ? "VOIDED" : advance.status || "OPEN";
  const statusLabel = rawStatus.replace(/_/g, " ");
  const statusPillClass = advance.is_void
    ? "bg-rose-50 text-rose-700 border-rose-200"
    : rawStatus === "SETTLED"
      ? "bg-emerald-50 text-emerald-700 border-emerald-200"
      : rawStatus === "PARTIALLY_SETTLED"
        ? "bg-amber-50 text-amber-700 border-amber-200"
        : "bg-sky-50 text-sky-700 border-sky-200";

  const statusToneText = advance.is_void
    ? "text-rose-700"
    : rawStatus === "SETTLED"
      ? "text-emerald-700"
      : rawStatus === "PARTIALLY_SETTLED"
        ? "text-amber-700"
        : "text-sky-700";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${statusPillClass}`}
    >
      {statusLabel}
    </span>
  );

  const refLabel = advance.hc_number
    ? `HC #${advance.hc_number}`
    : advance.lr_number
      ? `LR #${advance.lr_number}`
      : null;

  const referencePill = refLabel ? (
    <span className="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
      {refLabel}
    </span>
  ) : null;

  const detailFields: Array<TripPrintFieldItem | false> = [
    Boolean(advance.hc_number) && {
      label: "Hire Challan No.",
      value: advance.hc_number,
      mono: true,
      highlight: true,
    },
    Boolean(advance.otc_number) && {
      label: "Own Truck Challan",
      value: advance.otc_number,
      mono: true,
      highlight: true,
    },
    Boolean(advance.lr_number) && {
      label: "Linked LR / GR No.",
      value: advance.lr_number,
      mono: true,
      highlight: true,
    },
    Boolean(advance.driver_name) && {
      label: "Driver Name",
      value: advance.driver_name,
    },
    Boolean(advance.driver_account_name) && {
      label: "Driver Account",
      value: advance.driver_account_name,
    },
    Boolean(advance.debit_account_name) && {
      label: "Debit Ledger (A/C)",
      value: advance.debit_account_name,
    },
    Boolean(crSources) && {
      label: "Paid From (Cr)",
      value: crSources,
    },
    Boolean(advance.vendor_name) && {
      label: advance.transaction_type === "VENDOR_PAYMENT" ? "Paid By Vendor" : "Vendor / Fleet Owner",
      value: advance.vendor_name,
    },
    Boolean(advance.employee_name) && {
      label: "Staff Imprest",
      value: advance.employee_name,
    },
    Boolean(advance.payment_type) && {
      label: "Payment Type",
      value: advance.payment_type,
    },
    Boolean(advance.instrument_type) && {
      label: "Instrument Type",
      value: advance.instrument_type,
    },
    Boolean(advance.instrument_number) && {
      label: "UTR / Cheque / Ref #",
      value: advance.instrument_number,
      mono: true,
    },
    Boolean(advance.voucher_number) && {
      label: "Ledger Voucher #",
      value: advance.voucher_number,
      mono: true,
      highlight: true,
    },
    Boolean(advance.settlement_date) && {
      label: "Settlement Date",
      value: formatDateDMY(advance.settlement_date),
      mono: true,
    },
    Boolean(advance.issuing_office_name) && {
      label: "Issuing Office",
      value: advance.issuing_office_name,
    },
  ];

  const partyDisplay =
    advance.driver_name ||
    advance.vendor_name ||
    advance.employee_name ||
    advance.debit_account_name ||
    "—";

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      onEdit={onEdit && !advance.is_void ? () => onEdit(advance) : undefined}
      editLabel="Edit Advance"
      topBarTitle="Trip Advance"
      subBarText={`Advance Voucher #${advance.id} · Dated ${formatDateDMY(advance.advance_date)}`}
      docNumber={advance.advance_number}
      docDate={advance.advance_date}
      ribbonTitle="TRIP ADVANCE"
      footerDocLabel="Trip Advance Voucher"
      copyTag="ACCOUNTS / DISPATCH COPY"
      pdfFileName={`Trip_Advance_${advance.advance_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      issuingOfficeId={advance.issuing_office_id}
      issuingOfficeName={advance.issuing_office_name}
      isVoid={advance.is_void}
      statusBadge={statusBadge}
      referencePill={referencePill}
      metaItems={[
        { label: "VOUCHER NO.", value: advance.advance_number, mono: true, colSpan: "col-span-3" },
        { label: "ADVANCE DATE", value: formatDateDMY(advance.advance_date), mono: true, colSpan: "col-span-2" },
        { label: "VEHICLE NO.", value: advance.vehicle_number || "—", mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: statusLabel, toneClass: `${statusToneText} uppercase`, colSpan: "col-span-2" },
      ]}
      highlightItems={[
        { label: "TRANSACTION TYPE", value: (advance.transaction_type || "Trip Advance").replace(/_/g, " ") },
        {
          label: "PAYMENT MODE",
          value: [advance.payment_mode, advance.instrument_type].filter(Boolean).join(" · ") || "—",
        },
        { label: "ADVANCE AMOUNT", value: formatCurrency(advance.advance_amount), mono: true },
      ]}
      fields={detailFields}
      remarks={advance.remarks}
      voidMessage="VOIDED RECORD: Advance voucher cancelled and associated ledger postings reversed."
      wordsAmount={advance.advance_amount}
      partyName={partyDisplay}
    >
      {/* Double-Entry Accounting Lines Table (Job Order table aesthetic) */}
      <div className="border-b border-slate-300">
        <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 flex items-center justify-between">
          <span>DOUBLE-ENTRY ACCOUNTING BREAKDOWN</span>
          <span className="text-[10px] font-semibold text-slate-500 normal-case">
            {lines.length} Ledger {lines.length === 1 ? "Entry" : "Entries"}
          </span>
        </div>

        <table className="w-full text-[11px] border-collapse">
          <thead>
            <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
              <th className="py-2 px-2 text-center w-9 border-r border-slate-300">#</th>
              <th className="py-2 px-3 text-left border-r border-slate-300">
                ACCOUNT LEDGER (A/C)
              </th>
              <th className="py-2 px-3 text-left border-r border-slate-300">REF NO.</th>
              <th className="py-2 px-2 text-center w-14 border-r border-slate-300">DR / CR</th>
              <th className="py-2 px-3 text-right w-28 border-r border-slate-300">DEBIT (₹)</th>
              <th className="py-2 px-3 text-right w-28">CREDIT (₹)</th>
            </tr>
          </thead>
          <tbody>
            {lines.length > 0 ? (
              lines.map((line, idx) => (
                <tr
                  key={line.id || idx}
                  className={`border-b border-slate-200 ${
                    idx % 2 === 1 ? "bg-slate-50/50" : "bg-white"
                  }`}
                >
                  <td className="py-2 px-2 text-center font-mono text-slate-500 border-r border-slate-200">
                    {idx + 1}
                  </td>
                  <td className="py-2 px-3 border-r border-slate-200">
                    <div className="font-semibold text-slate-900">
                      {line.account_name || `Account #${line.account_id}`}
                    </div>
                    {line.account_code ? (
                      <div className="font-mono text-[9.5px] text-slate-500">
                        {line.account_code}
                      </div>
                    ) : null}
                  </td>
                  <td className="py-2 px-3 font-mono text-slate-700 border-r border-slate-200">
                    {line.ref_no || "—"}
                  </td>
                  <td className="py-2 px-2 text-center border-r border-slate-200">
                    <span
                      className={`inline-block font-mono text-[9.5px] font-bold px-1.5 py-0.5 rounded ${
                        line.dr_cr === "DR"
                          ? "bg-indigo-50 text-indigo-700"
                          : "bg-emerald-50 text-emerald-700"
                      }`}
                    >
                      {line.dr_cr}
                    </span>
                  </td>
                  <td className="py-2 px-3 text-right font-mono font-bold text-slate-900 border-r border-slate-200 tabular-nums">
                    {line.dr_cr === "DR" ? formatCurrency(line.amount) : "—"}
                  </td>
                  <td className="py-2 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                    {line.dr_cr === "CR" ? formatCurrency(line.amount) : "—"}
                  </td>
                </tr>
              ))
            ) : (
              <tr className="border-b border-slate-200 bg-white">
                <td className="py-2 px-2 text-center font-mono text-slate-500 border-r border-slate-200">
                  1
                </td>
                <td className="py-2 px-3 font-semibold text-slate-900 border-r border-slate-200">
                  {advance.debit_account_name ||
                    advance.driver_account_name ||
                    partyDisplay}
                </td>
                <td className="py-2 px-3 font-mono text-slate-700 border-r border-slate-200">
                  {advance.instrument_number || advance.hc_number || "—"}
                </td>
                <td className="py-2 px-2 text-center border-r border-slate-200">
                  <span className="inline-block font-mono text-[9.5px] font-bold px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-700">
                    DR
                  </span>
                </td>
                <td className="py-2 px-3 text-right font-mono font-bold text-slate-900 border-r border-slate-200 tabular-nums">
                  {formatCurrency(advance.advance_amount)}
                </td>
                <td className="py-2 px-3 text-right font-mono text-slate-400 tabular-nums">
                  —
                </td>
              </tr>
            )}
          </tbody>
          <tfoot>
            <tr className="bg-[#f8fafc] border-t border-slate-300 font-bold text-slate-900">
              <td
                colSpan={4}
                className="py-2 px-3 text-right uppercase tracking-wider text-[10px] border-r border-slate-300 text-slate-700"
              >
                TOTAL DOUBLE-ENTRY BALANCE
              </td>
              <td className="py-2 px-3 text-right font-mono border-r border-slate-300 tabular-nums">
                {formatCurrency(lines.length > 0 ? totalDr : advance.advance_amount)}
              </td>
              <td className="py-2 px-3 text-right font-mono tabular-nums">
                {formatCurrency(lines.length > 0 ? totalCr : advance.advance_amount)}
              </td>
            </tr>
          </tfoot>
        </table>

        {/* 4-Cell Financial Settlement Strip (matches Job Order's 4-box metric strip) */}
        <div className="grid grid-cols-12 bg-[#eef4f9] border-t border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase text-center">
          <div className="col-span-3 py-1.5 px-2">GROSS ADVANCE</div>
          <div className="col-span-3 py-1.5 px-2">SETTLED / ADJUSTED</div>
          <div className="col-span-3 py-1.5 px-2">BALANCE DUE</div>
          <div className="col-span-3 py-1.5 px-2">VOUCHER STATUS</div>
        </div>
        <div className="grid grid-cols-12 divide-x divide-slate-300 text-xs">
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {formatCurrency(advance.advance_amount)}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-emerald-700 tabular-nums">
            {formatCurrency(advance.settled_amount)}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {formatCurrency(advance.balance_due)}
          </div>
          <div
            className={`col-span-3 p-2.5 text-center font-bold uppercase tracking-wide flex items-center justify-center ${
              advance.is_void ? "bg-rose-50 text-rose-700" : "bg-[#f0fdf4] text-emerald-700"
            }`}
          >
            {statusLabel}
          </div>
        </div>
      </div>
    </TripPrintShell>
  );
}
