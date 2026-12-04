"use client";

import React from "react";
import { TripAdvanceRecord } from "@/types/fleet-trip";
import { formatCurrency, formatDate } from "@/lib/utils";
import {
  TripPrintFieldItem,
  TripPrintRemarksBox,
  TripPrintShell,
  TripPrintSummarySplit,
  TripPrintWordsBanner,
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
  const statusClass = advance.is_void
    ? "bg-rose-100 text-rose-700 border-rose-200"
    : rawStatus === "SETTLED"
      ? "bg-emerald-100 text-emerald-700 border-emerald-200"
      : rawStatus === "PARTIALLY_SETTLED"
        ? "bg-amber-100 text-amber-700 border-amber-200"
        : "bg-sky-100 text-sky-700 border-sky-200";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded border ${statusClass}`}
    >
      {statusLabel}
    </span>
  );

  // Dynamically include every populated field on TripAdvanceRecord
  const detailFields: Array<TripPrintFieldItem | false> = [
    Boolean(advance.transaction_type) && {
      label: "Transaction Type",
      value: advance.transaction_type,
    },
    Boolean(advance.payment_type) && {
      label: "Payment Type",
      value: advance.payment_type,
    },
    Boolean(advance.hc_number) && {
      label: "Hire Challan #",
      value: advance.hc_number,
      mono: true,
    },
    Boolean(advance.lr_number) && {
      label: "LR / GR #",
      value: advance.lr_number,
      mono: true,
    },
    Boolean(advance.vehicle_number) && {
      label: "Vehicle Number",
      value: advance.vehicle_number,
      mono: true,
    },
    Boolean(advance.driver_name) && {
      label: "Driver",
      value: advance.driver_name,
    },
    Boolean(advance.driver_account_name) && {
      label: "Driver A/C",
      value: advance.driver_account_name,
    },
    Boolean(advance.debit_account_name) && {
      label: "Debit Ledger (A/C)",
      value: advance.debit_account_name,
    },
    Boolean(advance.vendor_name) && {
      label: "Vendor / Fleet Owner",
      value: advance.vendor_name,
    },
    Boolean(advance.employee_name) && {
      label: "Staff Imprest",
      value: advance.employee_name,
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
    Boolean(crSources) && {
      label: "Paid From (Cr)",
      value: crSources,
    },
    Boolean(advance.voucher_number) && {
      label: "Ledger Voucher #",
      value: advance.voucher_number,
      mono: true,
    },
    Boolean(advance.settlement_date) && {
      label: "Settlement Date",
      value: formatDate(advance.settlement_date!),
    },
    Boolean(advance.issuing_office_name) && {
      label: "Issuing Office",
      value: advance.issuing_office_name,
    },
  ];

  const hcLrRef = [advance.hc_number, advance.lr_number].filter(Boolean).join(" / ") || "-";

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      onEdit={onEdit && !advance.is_void ? () => onEdit(advance) : undefined}
      topBarTitle="Trip Advance Voucher"
      docNumber={advance.advance_number}
      docDate={advance.advance_date}
      bannerTitle="TRIP ADVANCE VOUCHER"
      bannerSubtitle="Fleet Advance Disbursement & Double-Entry Accounting Record"
      copyTag="VOUCHER COPY"
      pdfFileName={`Trip_Advance_${advance.advance_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      issuingOfficeId={advance.issuing_office_id}
      issuingOfficeName={advance.issuing_office_name}
      isVoid={advance.is_void}
      statusBadge={statusBadge}
      metaItems={[
        { label: "Vehicle No.", value: advance.vehicle_number || "-", mono: true },
        { label: "HC / LR Ref", value: hcLrRef, mono: true },
        { label: "Payment Mode", value: advance.payment_mode || "-" },
        { label: "Status", value: statusLabel },
      ]}
      thirdPartySignLabel="Receiver / Driver Signature"
      thirdPartySignSub={advance.driver_name || advance.vendor_name || "Sign & Thumb"}
    >
      {/* Dynamic Details + Financial Summary */}
      <TripPrintSummarySplit
        detailsTitle="Advance & Dispatch Particulars"
        fields={detailFields}
        totalsTitle="Advance Financial Summary"
        totals={[
          {
            label: "Gross Advance Disbursed",
            amount: formatCurrency(advance.advance_amount),
          },
          {
            label: "Settled / Adjusted Against Trip",
            amount: formatCurrency(advance.settled_amount),
            emphasis: Number(advance.settled_amount || 0) > 0 ? "positive" : "muted",
          },
          {
            label: "Unadjusted Balance Due",
            amount: formatCurrency(advance.balance_due),
            emphasis: Number(advance.balance_due || 0) > 0 ? "negative" : "muted",
          },
          {
            label: "Net Voucher Amount",
            amount: formatCurrency(advance.advance_amount),
            emphasis: "highlight",
          },
        ]}
        footerNote={
          advance.voucher_number
            ? `Auto-posted to General Ledger (${advance.voucher_number})`
            : undefined
        }
      />

      {/* Amount in Words */}
      <TripPrintWordsBanner amount={advance.advance_amount} />

      {/* Double-Entry Accounting Lines Table */}
      <div className="p-4">
        <div className="flex items-center justify-between mb-2">
          <p className="text-[9.5px] font-black uppercase tracking-widest text-slate-600">
            Double-Entry Accounting Breakdown
          </p>
          <span className="text-[10px] font-bold text-slate-500">
            {lines.length} Ledger {lines.length === 1 ? "Entry" : "Entries"}
          </span>
        </div>

        <div className="border border-slate-300 overflow-x-auto">
          <table className="w-full text-[11px] border-collapse">
            <thead>
              <tr className="bg-slate-900 text-white uppercase tracking-wider text-[9.5px]">
                <th className="py-2 px-2.5 text-center w-9 border-r border-slate-700">#</th>
                <th className="py-2 px-3 text-left border-r border-slate-700">
                  Account Ledger (A/C)
                </th>
                <th className="py-2 px-3 text-left border-r border-slate-700">Ref No.</th>
                <th className="py-2 px-2.5 text-center w-14 border-r border-slate-700">
                  Dr / Cr
                </th>
                <th className="py-2 px-3 text-right w-28 border-r border-slate-700">
                  Debit (₹)
                </th>
                <th className="py-2 px-3 text-right w-28">Credit (₹)</th>
              </tr>
            </thead>
            <tbody>
              {lines.length > 0 ? (
                lines.map((line, idx) => (
                  <tr
                    key={line.id || idx}
                    className={`border-b border-slate-200 ${
                      idx % 2 === 1 ? "bg-slate-50/70" : "bg-white"
                    }`}
                  >
                    <td className="py-2 px-2.5 text-center font-mono text-slate-500 border-r border-slate-200">
                      {idx + 1}
                    </td>
                    <td className="py-2 px-3 border-r border-slate-200">
                      <div className="font-bold text-slate-900">
                        {line.account_name || `Account #${line.account_id}`}
                      </div>
                      {line.account_code ? (
                        <div className="font-mono text-[9.5px] text-slate-500">
                          {line.account_code}
                        </div>
                      ) : null}
                    </td>
                    <td className="py-2 px-3 font-mono text-slate-700 border-r border-slate-200">
                      {line.ref_no || "-"}
                    </td>
                    <td className="py-2 px-2.5 text-center border-r border-slate-200">
                      <span
                        className={`inline-block font-mono text-[9.5px] font-black px-1.5 py-0.5 rounded ${
                          line.dr_cr === "DR"
                            ? "bg-indigo-100 text-indigo-800"
                            : "bg-emerald-100 text-emerald-800"
                        }`}
                      >
                        {line.dr_cr}
                      </span>
                    </td>
                    <td className="py-2 px-3 text-right font-mono font-bold text-slate-900 border-r border-slate-200 tabular-nums">
                      {line.dr_cr === "DR" ? formatCurrency(line.amount) : "-"}
                    </td>
                    <td className="py-2 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                      {line.dr_cr === "CR" ? formatCurrency(line.amount) : "-"}
                    </td>
                  </tr>
                ))
              ) : (
                <tr className="border-b border-slate-200 bg-white">
                  <td className="py-2 px-2.5 text-center font-mono text-slate-500 border-r border-slate-200">
                    1
                  </td>
                  <td className="py-2 px-3 font-bold text-slate-900 border-r border-slate-200">
                    {advance.debit_account_name ||
                      advance.driver_account_name ||
                      advance.driver_name ||
                      advance.vendor_name ||
                      "Driver / Party Advance A/C"}
                  </td>
                  <td className="py-2 px-3 font-mono text-slate-700 border-r border-slate-200">
                    {advance.instrument_number || advance.hc_number || "-"}
                  </td>
                  <td className="py-2 px-2.5 text-center border-r border-slate-200">
                    <span className="inline-block font-mono text-[9.5px] font-black px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-800">
                      DR
                    </span>
                  </td>
                  <td className="py-2 px-3 text-right font-mono font-bold text-slate-900 border-r border-slate-200 tabular-nums">
                    {formatCurrency(advance.advance_amount)}
                  </td>
                  <td className="py-2 px-3 text-right font-mono font-bold text-slate-500 tabular-nums">
                    -
                  </td>
                </tr>
              )}
            </tbody>
            <tfoot>
              <tr className="bg-slate-100 border-t-[1.5px] border-slate-900 font-black text-slate-950">
                <td
                  colSpan={4}
                  className="py-2 px-3 text-right uppercase tracking-wider text-[10px] border-r border-slate-300"
                >
                  Total Double-Entry Balance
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
        </div>
      </div>

      {/* Remarks & Void Banner */}
      <TripPrintRemarksBox
        remarks={advance.remarks}
        isVoid={advance.is_void}
        voidMessage="VOIDED RECORD: This advance voucher has been cancelled and any associated general ledger postings have been reversed."
      />
    </TripPrintShell>
  );
}
