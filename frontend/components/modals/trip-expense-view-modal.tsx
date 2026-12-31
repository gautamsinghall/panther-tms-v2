"use client";

import React from "react";
import { TripExpenseRecord } from "@/types/fleet-trip";
import { formatCurrency } from "@/lib/utils";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

interface TripExpenseViewModalProps {
  isOpen: boolean;
  expense: TripExpenseRecord | null;
  onClose: () => void;
  onEdit?: (expense: TripExpenseRecord) => void;
}

export function TripExpenseViewModal({
  isOpen,
  expense,
  onClose,
  onEdit,
}: TripExpenseViewModalProps) {
  if (!isOpen || !expense) return null;

  const lines = expense.lines || [];
  const linkedAdvances = expense.linked_advances || [];
  const isSettlement = Boolean(expense.is_settlement || lines.length > 0);

  const netSettlement = Number(expense.net_settlement_amount || 0);
  const netSignLabel =
    netSettlement > 0.01
      ? "PAYABLE TO DRIVER"
      : netSettlement < -0.01
        ? "RECOVERABLE FROM DRIVER"
        : "NIL / SETTLED";

  const rawStatus = expense.is_void ? "VOIDED" : expense.status || "RECORDED";
  const statusLabel = rawStatus.replace(/_/g, " ");
  const statusPillClass = expense.is_void
    ? "bg-rose-50 text-rose-700 border-rose-200"
    : rawStatus === "SETTLED" || rawStatus === "APPROVED"
      ? "bg-emerald-50 text-emerald-700 border-emerald-200"
      : rawStatus === "PENDING_APPROVAL"
        ? "bg-amber-50 text-amber-700 border-amber-200"
        : "bg-sky-50 text-sky-700 border-sky-200";

  const statusToneText = expense.is_void
    ? "text-rose-700"
    : rawStatus === "SETTLED" || rawStatus === "APPROVED"
      ? "text-emerald-700"
      : rawStatus === "PENDING_APPROVAL"
        ? "text-amber-700"
        : "text-sky-700";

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

  const tripPeriod =
    expense.from_date || expense.to_date
      ? `${expense.from_date ? formatDateDMY(expense.from_date) : "—"} to ${
          expense.to_date ? formatDateDMY(expense.to_date) : "—"
        }`
      : null;

  const hasKmRange =
    expense.opening_km != null || expense.closing_km != null || expense.total_km != null;
  const kmRangeStr =
    expense.opening_km != null || expense.closing_km != null
      ? `${expense.opening_km ?? "—"} -> ${expense.closing_km ?? "—"} km`
      : null;

  const fuelRatePerLiter =
    expense.fuel_liters && Number(expense.fuel_liters) > 0 && Number(expense.amount) > 0
      ? `₹${(Number(expense.amount) / Number(expense.fuel_liters)).toFixed(2)} / L`
      : null;

  const detailFields: Array<TripPrintFieldItem | false> = [
    {
      label: "Sheet Type",
      value: isSettlement ? "HC Trip Settlement Sheet" : "On-Road Expense Voucher",
    },
    Boolean(expense.expense_category) && {
      label: "Expense Category",
      value: expense.expense_category,
    },
    Boolean(expense.hc_number) && {
      label: "Hire Challan No.",
      value: expense.hc_number,
      mono: true,
      highlight: true,
    },
    Boolean(expense.otc_number) && {
      label: "Own Truck Challan",
      value: expense.otc_number,
      mono: true,
      highlight: true,
    },
    Boolean(expense.lr_number) && {
      label: "Linked LR / GR No.",
      value: expense.lr_number,
      mono: true,
      highlight: true,
    },
    Boolean(expense.paid_by) && {
      label: "Expense Paid By",
      value: expense.paid_by,
    },
    Boolean(Number(expense.fastag_amount || 0) > 0 && !isSettlement) && {
      label: "FASTag / Toll Amt",
      value: formatCurrency(expense.fastag_amount),
      mono: true,
    },
    Boolean(expense.driver_name) && {
      label: "Driver Name",
      value: expense.driver_name,
    },
    Boolean(expense.driver_account_name) && {
      label: "Driver Ledger A/C",
      value: expense.driver_account_name,
    },
    Boolean(expense.vendor_name) && {
      label: "Vendor / Broker",
      value: expense.vendor_name,
    },
    Boolean(tripPeriod) && {
      label: "Trip Period",
      value: tripPeriod,
      mono: true,
    },
    Boolean(kmRangeStr) && {
      label: "Odometer Range",
      value: kmRangeStr,
      mono: true,
    },
    Boolean(expense.total_km != null && Number(expense.total_km) > 0) && {
      label: "Total Distance Run",
      value: `${Number(expense.total_km).toLocaleString("en-IN")} km`,
      mono: true,
    },
    Boolean(expense.odometer_km != null && Number(expense.odometer_km) > 0 && !hasKmRange) && {
      label: "Odometer Reading",
      value: `${Number(expense.odometer_km).toLocaleString("en-IN")} km`,
      mono: true,
    },
    Boolean(expense.fuel_liters != null && Number(expense.fuel_liters) > 0) && {
      label: "Diesel Quantity",
      value: fuelRatePerLiter
        ? `${Number(expense.fuel_liters).toFixed(2)} L (${fuelRatePerLiter})`
        : `${Number(expense.fuel_liters).toFixed(2)} L`,
      mono: true,
    },
    Boolean(expense.plaza_name) && {
      label: "Toll Plaza",
      value: expense.plaza_name,
    },
    Boolean(expense.receipt_number) && {
      label: "Receipt / Bill No.",
      value: expense.receipt_number,
      mono: true,
    },
    Boolean(expense.payment_mode) && {
      label: "Payment Mode",
      value: expense.payment_mode,
    },
    Boolean(expense.voucher_number) && {
      label: "Ledger Voucher #",
      value: expense.voucher_number,
      mono: true,
      highlight: true,
    },
    Boolean(
      expense.driver_outstanding_balance != null &&
        Math.abs(Number(expense.driver_outstanding_balance)) > 0.01
    ) && {
      label: "Running Driver Bal",
      value: formatCurrency(expense.driver_outstanding_balance),
      mono: true,
    },
    Boolean(expense.issuing_office_name) && {
      label: "Issuing Office",
      value: expense.issuing_office_name,
    },
  ];

  const totalLinesAmount = lines.reduce(
    (acc, l) => acc + Number(l.expense_amount ?? l.amount_release ?? 0),
    0
  );
  const totalLinesKm = lines.reduce((acc, l) => acc + Number(l.total_km || 0), 0);
  const totalAdvAmount = linkedAdvances.reduce(
    (acc, a) => acc + Number(a.settled_amount ?? a.advance_amount ?? 0),
    0
  );

  const wordsAmount = isSettlement ? Math.abs(netSettlement) || expense.amount : expense.amount;
  const partyDisplay = expense.driver_name || expense.vendor_name || "—";

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      onEdit={onEdit && !expense.is_void ? () => onEdit(expense) : undefined}
      editLabel={isSettlement ? "Edit Settlement" : "Edit Expense"}
      topBarTitle={isSettlement ? "Trip Settlement" : "Trip Expense"}
      subBarText={`${isSettlement ? "Settlement Sheet" : "Expense Voucher"} #${expense.id} · Dated ${formatDateDMY(expense.expense_date)}`}
      docNumber={expense.expense_number}
      docDate={expense.expense_date}
      ribbonTitle={isSettlement ? "TRIP SETTLEMENT" : "TRIP EXPENSE"}
      footerDocLabel={isSettlement ? "Trip Settlement Sheet" : "Trip Expense Voucher"}
      copyTag={isSettlement ? "SETTLEMENT COPY" : "EXPENSE VOUCHER COPY"}
      pdfFileName={`Trip_Expense_${expense.expense_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      issuingOfficeId={expense.issuing_office_id}
      issuingOfficeName={expense.issuing_office_name}
      isVoid={expense.is_void}
      statusBadge={statusBadge}
      referencePill={referencePill}
      metaItems={[
        { label: "EXPENSE NO.", value: expense.expense_number, mono: true, colSpan: "col-span-3" },
        { label: "EXPENSE DATE", value: formatDateDMY(expense.expense_date), mono: true, colSpan: "col-span-2" },
        { label: "VEHICLE NO.", value: expense.vehicle_number || "—", mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: statusLabel, toneClass: `${statusToneText} uppercase`, colSpan: "col-span-2" },
      ]}
      highlightItems={[
        {
          label: "FROM / ORIGIN",
          value: expense.from_location || expense.hc_number || expense.expense_category || "—",
        },
        {
          label: "TO / DESTINATION",
          value: expense.to_location || expense.lr_number || expense.payment_mode || "—",
        },
        {
          label: "GROSS EXPENSE",
          value: formatCurrency(expense.amount),
          mono: true,
        },
      ]}
      fields={detailFields}
      remarks={expense.remarks}
      voidMessage="VOIDED RECORD: Trip expense sheet cancelled and associated ledger postings reversed."
      wordsAmount={wordsAmount}
      partyName={partyDisplay}
    >
      {/* Linked Trip Advances Adjusted */}
      {linkedAdvances.length > 0 ? (
        <div className="border-b border-slate-300">
          <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 flex items-center justify-between">
            <span>LINKED TRIP ADVANCES ADJUSTED</span>
            <span className="text-[10px] font-semibold text-slate-500 normal-case">
              {linkedAdvances.length} Advance {linkedAdvances.length === 1 ? "Voucher" : "Vouchers"}
            </span>
          </div>
          <table className="w-full text-[11px] border-collapse">
            <thead>
              <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
                <th className="py-1.5 px-2 text-center w-9 border-r border-slate-300">#</th>
                <th className="py-1.5 px-3 text-left border-r border-slate-300">ADVANCE VOUCHER #</th>
                <th className="py-1.5 px-3 text-left border-r border-slate-300">DATE</th>
                <th className="py-1.5 px-3 text-left border-r border-slate-300">PAYMENT MODE</th>
                <th className="py-1.5 px-3 text-right w-32">ADJUSTED (₹)</th>
              </tr>
            </thead>
            <tbody>
              {linkedAdvances.map((adv, idx) => (
                <tr
                  key={adv.id || idx}
                  className={`border-b border-slate-200 ${
                    idx % 2 === 1 ? "bg-slate-50/50" : "bg-white"
                  }`}
                >
                  <td className="py-1.5 px-2 text-center font-mono text-slate-500 border-r border-slate-200">
                    {idx + 1}
                  </td>
                  <td className="py-1.5 px-3 font-mono font-bold text-slate-900 border-r border-slate-200">
                    {adv.advance_number}
                  </td>
                  <td className="py-1.5 px-3 font-mono text-slate-700 border-r border-slate-200">
                    {formatDateDMY(adv.advance_date)}
                  </td>
                  <td className="py-1.5 px-3 text-slate-700 border-r border-slate-200">
                    {adv.payment_mode || "—"}
                  </td>
                  <td className="py-1.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                    {formatCurrency(adv.settled_amount ?? adv.advance_amount)}
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr className="bg-[#f8fafc] border-t border-slate-300 font-bold text-slate-900">
                <td
                  colSpan={4}
                  className="py-1.5 px-3 text-right uppercase tracking-wider text-[10px] border-r border-slate-300 text-slate-700"
                >
                  TOTAL ADVANCES ADJUSTED
                </td>
                <td className="py-1.5 px-3 text-right font-mono tabular-nums">
                  {formatCurrency(totalAdvAmount)}
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      ) : null}

      {/* Itemized Expense & Kilometer Details Table (Job Order table aesthetic) */}
      <div className="border-b border-slate-300">
        <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 flex items-center justify-between">
          <span>
            {lines.length > 0
              ? "ITEMIZED TRIP EXPENSE & KILOMETER DETAILS"
              : "EXPENSE VOUCHER PARTICULARS"}
          </span>
          {lines.length > 0 ? (
            <span className="text-[10px] font-semibold text-slate-500 normal-case">
              {lines.length} Line {lines.length === 1 ? "Item" : "Items"}
            </span>
          ) : null}
        </div>

        {lines.length > 0 ? (
          <table className="w-full text-[11px] border-collapse">
            <thead>
              <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
                <th className="py-2 px-2 text-center w-8 border-r border-slate-300">#</th>
                <th className="py-2 px-2.5 text-left border-r border-slate-300">LR / GR #</th>
                <th className="py-2 px-2.5 text-left border-r border-slate-300">
                  CATEGORY &amp; PARTICULARS
                </th>
                <th className="py-2 px-2 text-right w-16 border-r border-slate-300">OPEN KM</th>
                <th className="py-2 px-2 text-right w-16 border-r border-slate-300">CLOSE KM</th>
                <th className="py-2 px-2 text-right w-16 border-r border-slate-300">NET KM</th>
                <th className="py-2 px-2.5 text-left border-r border-slate-300">REMARKS</th>
                <th className="py-2 px-2.5 text-right w-24">AMOUNT (₹)</th>
              </tr>
            </thead>
            <tbody>
              {lines.map((line, idx) => (
                <tr
                  key={line.id || idx}
                  className={`border-b border-slate-200 ${
                    idx % 2 === 1 ? "bg-slate-50/50" : "bg-white"
                  }`}
                >
                  <td className="py-2 px-2 text-center font-mono text-slate-500 border-r border-slate-200">
                    {idx + 1}
                  </td>
                  <td className="py-2 px-2.5 font-mono font-bold text-slate-900 border-r border-slate-200">
                    {line.lr_number || "—"}
                  </td>
                  <td className="py-2 px-2.5 border-r border-slate-200">
                    <div className="font-semibold text-slate-900">
                      {line.expense_category || "Trip Expense"}
                    </div>
                    {line.particulars ? (
                      <div className="text-[9.5px] text-slate-500">{line.particulars}</div>
                    ) : null}
                  </td>
                  <td className="py-2 px-2 text-right font-mono text-slate-700 border-r border-slate-200 tabular-nums">
                    {line.opening_km != null ? Number(line.opening_km).toLocaleString("en-IN") : "—"}
                  </td>
                  <td className="py-2 px-2 text-right font-mono text-slate-700 border-r border-slate-200 tabular-nums">
                    {line.closing_km != null ? Number(line.closing_km).toLocaleString("en-IN") : "—"}
                  </td>
                  <td className="py-2 px-2 text-right font-mono font-bold text-slate-900 border-r border-slate-200 tabular-nums">
                    {line.total_km != null ? Number(line.total_km).toLocaleString("en-IN") : "—"}
                  </td>
                  <td className="py-2 px-2.5 text-slate-700 border-r border-slate-200">
                    {line.remarks || "—"}
                  </td>
                  <td className="py-2 px-2.5 text-right font-mono font-bold text-slate-900 tabular-nums">
                    {formatCurrency(line.expense_amount ?? line.amount_release ?? 0)}
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr className="bg-[#f8fafc] border-t border-slate-300 font-bold text-slate-900">
                <td
                  colSpan={5}
                  className="py-2 px-3 text-right uppercase tracking-wider text-[10px] border-r border-slate-300 text-slate-700"
                >
                  TOTAL BREAKDOWN
                </td>
                <td className="py-2 px-2 text-right font-mono border-r border-slate-300 tabular-nums">
                  {totalLinesKm > 0 ? totalLinesKm.toLocaleString("en-IN") : "—"}
                </td>
                <td className="py-2 px-2.5 border-r border-slate-300" />
                <td className="py-2 px-2.5 text-right font-mono tabular-nums">
                  {formatCurrency(totalLinesAmount)}
                </td>
              </tr>
            </tfoot>
          </table>
        ) : (
          <table className="w-full text-[11px] border-collapse">
            <thead>
              <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
                <th className="py-2 px-2.5 text-center w-9 border-r border-slate-300">#</th>
                <th className="py-2 px-3 text-left border-r border-slate-300">
                  EXPENSE CATEGORY &amp; DETAILS
                </th>
                <th className="py-2 px-3 text-left border-r border-slate-300">PAYMENT MODE</th>
                <th className="py-2 px-3 text-left border-r border-slate-300">RECEIPT / REF #</th>
                <th className="py-2 px-3 text-right w-32">AMOUNT (₹)</th>
              </tr>
            </thead>
            <tbody>
              <tr className="bg-white border-b border-slate-200">
                <td className="py-2.5 px-2.5 text-center font-mono text-slate-500 border-r border-slate-200">
                  1
                </td>
                <td className="py-2.5 px-3 border-r border-slate-200">
                  <div className="font-semibold text-slate-900">
                    {expense.expense_category || "Trip Expense"}
                  </div>
                  {expense.plaza_name ? (
                    <div className="text-[10px] text-slate-500">Plaza: {expense.plaza_name}</div>
                  ) : null}
                </td>
                <td className="py-2.5 px-3 font-medium text-slate-800 border-r border-slate-200">
                  {expense.payment_mode || "Cash"}
                </td>
                <td className="py-2.5 px-3 font-mono text-slate-700 border-r border-slate-200">
                  {expense.receipt_number || expense.hc_number || expense.lr_number || "—"}
                </td>
                <td className="py-2.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                  {formatCurrency(expense.amount)}
                </td>
              </tr>
            </tbody>
          </table>
        )}

        {/* 4-Cell Settlement Summary Strip (matches Job Order's 4-box metric strip) */}
        <div className="grid grid-cols-12 bg-[#eef4f9] border-t border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase text-center">
          <div className="col-span-3 py-1.5 px-2">
            {isSettlement ? "DRIVER EXPENSES" : "EXPENSE CATEGORY"}
          </div>
          <div className="col-span-3 py-1.5 px-2">
            {isSettlement ? "FASTAG / TOLLS" : "PAYMENT MODE"}
          </div>
          <div className="col-span-3 py-1.5 px-2">
            {isSettlement ? "ADVANCES ADJUSTED" : "GROSS AMOUNT"}
          </div>
          <div className="col-span-3 py-1.5 px-2">
            {isSettlement ? netSignLabel : "STATUS"}
          </div>
        </div>
        <div className="grid grid-cols-12 divide-x divide-slate-300 text-xs">
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {isSettlement
              ? formatCurrency(expense.driver_expense_total)
              : expense.expense_category || "Expense"}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {isSettlement
              ? formatCurrency(expense.fastag_amount)
              : expense.payment_mode || "Cash"}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-indigo-700 tabular-nums">
            {isSettlement
              ? formatCurrency(expense.advance_total)
              : formatCurrency(expense.amount)}
          </div>
          <div
            className={`col-span-3 p-2.5 text-center font-mono font-bold flex items-center justify-center tabular-nums ${
              expense.is_void
                ? "bg-rose-50 text-rose-700"
                : "bg-[#f0fdf4] text-emerald-700"
            }`}
          >
            {isSettlement ? formatCurrency(Math.abs(netSettlement)) : statusLabel}
          </div>
        </div>
      </div>
    </TripPrintShell>
  );
}
