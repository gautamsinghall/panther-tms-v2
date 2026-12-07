"use client";

import React from "react";
import { FastagExpenseRecord } from "@/types/fleet-trip";
import { formatCurrency } from "@/lib/utils";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

interface FastagExpenseViewModalProps {
  isOpen: boolean;
  expense: FastagExpenseRecord | null;
  onClose: () => void;
  onEdit?: (expense: FastagExpenseRecord) => void;
}

export function FastagExpenseViewModal({
  isOpen,
  expense,
  onClose,
  onEdit,
}: FastagExpenseViewModalProps) {
  if (!isOpen || !expense) return null;

  const lines = expense.lines || [];
  const totalDr = lines
    .filter((l) => l.dr_cr === "DR")
    .reduce((acc, l) => acc + Number(l.amount || 0), 0);
  const totalCr = lines
    .filter((l) => l.dr_cr === "CR")
    .reduce((acc, l) => acc + Number(l.amount || 0), 0);

  const rawStatus = expense.is_void ? "VOIDED" : expense.status || "POSTED";
  const statusLabel = rawStatus.replace(/_/g, " ");
  const statusPillClass = expense.is_void
    ? "bg-rose-50 text-rose-700 border-rose-200"
    : "bg-emerald-50 text-emerald-700 border-emerald-200";
  const statusToneText = expense.is_void ? "text-rose-700" : "text-emerald-700";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${statusPillClass}`}
    >
      {statusLabel}
    </span>
  );

  const refLabel = expense.hc_number
    ? `HC #${expense.hc_number}`
    : expense.lr_number
      ? `LR #${expense.lr_number}`
      : null;

  const referencePill = refLabel ? (
    <span className="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
      {refLabel}
    </span>
  ) : null;

  const drSummary = expense.dr_account_names?.join(", ") || "—";
  const crSummary = expense.cr_account_names?.join(", ") || "—";

  const detailFields: Array<TripPrintFieldItem | false> = [
    Boolean(expense.hc_number) && {
      label: "Hire Challan No.",
      value: expense.hc_number,
      mono: true,
      highlight: true,
    },
    Boolean(expense.trip_no || expense.trip_expense_number) && {
      label: "Trip / Exp No.",
      value: expense.trip_expense_number || expense.trip_no,
      mono: true,
      highlight: true,
    },
    Boolean(expense.trip_expense_date) && {
      label: "Trip Exp Date",
      value: formatDateDMY(expense.trip_expense_date),
      mono: true,
    },
    Boolean(expense.trip_expense_total != null) && {
      label: "Total Trip Expense",
      value: formatCurrency(expense.trip_expense_total),
      mono: true,
    },
    Boolean(expense.lr_number) && {
      label: "Linked LR / GR No.",
      value: expense.lr_number,
      mono: true,
    },
    {
      label: "Debit A/C (DR)",
      value: drSummary,
    },
    {
      label: "Credit A/C (CR)",
      value: crSummary,
    },
    Boolean(expense.from_date) && {
      label: "FASTag Start Date",
      value: formatDateDMY(expense.from_date),
      mono: true,
    },
    Boolean(expense.to_date) && {
      label: "FASTag End Date",
      value: formatDateDMY(expense.to_date),
      mono: true,
    },
    Boolean(expense.voucher_number) && {
      label: "Ledger Voucher #",
      value: expense.voucher_number,
      mono: true,
      highlight: true,
    },
    Boolean(expense.issuing_office_name) && {
      label: "Issuing Office",
      value: expense.issuing_office_name,
    },
  ];

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      onEdit={onEdit && !expense.is_void ? () => onEdit(expense) : undefined}
      topBarTitle="FASTag Expense"
      subBarText={`FASTag Expense Voucher #${expense.id} · Dated ${formatDateDMY(expense.expense_date)}`}
      docNumber={expense.expense_number}
      docDate={expense.expense_date}
      ribbonTitle="FASTAG EXPENSE"
      footerDocLabel="FASTag Expense Voucher"
      copyTag="ACCOUNTS / FLEET COPY"
      pdfFileName={`Fastag_Expense_${expense.expense_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      issuingOfficeId={expense.issuing_office_id}
      issuingOfficeName={expense.issuing_office_name}
      isVoid={expense.is_void}
      statusBadge={statusBadge}
      referencePill={referencePill}
      metaItems={[
        { label: "VOUCHER NO.", value: expense.expense_number, mono: true, colSpan: "col-span-3" },
        { label: "BOOKING DATE", value: formatDateDMY(expense.expense_date), mono: true, colSpan: "col-span-2" },
        { label: "VEHICLE NO.", value: expense.vehicle_number || "—", mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: statusLabel, toneClass: `${statusToneText} uppercase`, colSpan: "col-span-2" },
      ]}
      highlightItems={[
        { label: "ORIGIN", value: expense.from_location || "—" },
        { label: "DESTINATION", value: expense.to_location || "—" },
        { label: "FASTAG AMOUNT", value: formatCurrency(expense.amount), mono: true },
      ]}
      fields={detailFields}
      remarks={expense.remarks}
      voidMessage="VOIDED RECORD: FASTag expense voucher cancelled and associated ledger postings reversed."
      wordsAmount={expense.amount}
      partyName={expense.vehicle_number || "—"}
    >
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
              <th className="py-2 px-3 text-left border-r border-slate-300">ACCOUNT LEDGER (A/C OF)</th>
              <th className="py-2 px-3 text-left border-r border-slate-300">REF NO.</th>
              <th className="py-2 px-2 text-center w-14 border-r border-slate-300">DR / CR</th>
              <th className="py-2 px-3 text-right w-28 border-r border-slate-300">DEBIT (₹)</th>
              <th className="py-2 px-3 text-right w-28">CREDIT (₹)</th>
            </tr>
          </thead>
          <tbody>
            {lines.map((line, idx) => (
              <tr
                key={line.id || idx}
                className={`border-b border-slate-200 ${idx % 2 === 1 ? "bg-slate-50/50" : "bg-white"}`}
              >
                <td className="py-2 px-2 text-center font-mono text-slate-500 border-r border-slate-200">
                  {idx + 1}
                </td>
                <td className="py-2 px-3 border-r border-slate-200">
                  <div className="font-semibold text-slate-900">
                    {line.account_name || `Account #${line.account_id}`}
                  </div>
                  {line.account_code ? (
                    <div className="font-mono text-[9.5px] text-slate-500">{line.account_code}</div>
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
            ))}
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
                {formatCurrency(totalDr)}
              </td>
              <td className="py-2 px-3 text-right font-mono tabular-nums">
                {formatCurrency(totalCr)}
              </td>
            </tr>
          </tfoot>
        </table>
      </div>
    </TripPrintShell>
  );
}
