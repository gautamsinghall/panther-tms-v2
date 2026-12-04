"use client";

import React from "react";
import { TripExpenseRecord } from "@/types/fleet-trip";
import { formatCurrency, formatDate } from "@/lib/utils";
import {
  TripPrintFieldItem,
  TripPrintRemarksBox,
  TripPrintShell,
  TripPrintSummarySplit,
  TripPrintTotalRow,
  TripPrintWordsBanner,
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
      ? "Payable to Driver"
      : netSettlement < -0.01
        ? "Recoverable from Driver"
        : "Nil / Fully Settled";

  const rawStatus = expense.is_void ? "VOIDED" : expense.status || "RECORDED";
  const statusLabel = rawStatus.replace(/_/g, " ");
  const statusClass = expense.is_void
    ? "bg-rose-100 text-rose-700 border-rose-200"
    : rawStatus === "SETTLED" || rawStatus === "APPROVED"
      ? "bg-emerald-100 text-emerald-700 border-emerald-200"
      : rawStatus === "PENDING_APPROVAL"
        ? "bg-amber-100 text-amber-700 border-amber-200"
        : "bg-sky-100 text-sky-700 border-sky-200";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded border ${statusClass}`}
    >
      {statusLabel}
    </span>
  );

  const routeStr =
    expense.from_location || expense.to_location
      ? `${expense.from_location || "?"} -> ${expense.to_location || "?"}`
      : null;

  const tripPeriod =
    expense.from_date || expense.to_date
      ? `${expense.from_date ? formatDate(expense.from_date) : "-"} to ${
          expense.to_date ? formatDate(expense.to_date) : "-"
        }`
      : null;

  const hasKmRange =
    expense.opening_km != null || expense.closing_km != null || expense.total_km != null;
  const kmRangeStr =
    expense.opening_km != null || expense.closing_km != null
      ? `${expense.opening_km ?? "-"} -> ${expense.closing_km ?? "-"} km`
      : null;

  const fuelRatePerLiter =
    expense.fuel_liters && Number(expense.fuel_liters) > 0 && Number(expense.amount) > 0
      ? `₹${(Number(expense.amount) / Number(expense.fuel_liters)).toFixed(2)} / L`
      : null;

  // Dynamically include every populated field on TripExpenseRecord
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
      label: "Hire Challan #",
      value: expense.hc_number,
      mono: true,
    },
    Boolean(expense.lr_number) && {
      label: "LR / GR #",
      value: expense.lr_number,
      mono: true,
    },
    Boolean(expense.vehicle_number) && {
      label: "Vehicle Number",
      value: expense.vehicle_number,
      mono: true,
    },
    Boolean(routeStr) && {
      label: "Trip Route",
      value: routeStr,
    },
    Boolean(tripPeriod) && {
      label: "Trip Period",
      value: tripPeriod,
    },
    Boolean(expense.driver_name) && {
      label: "Driver",
      value: expense.driver_name,
    },
    Boolean(expense.driver_account_name) && {
      label: "Driver Ledger A/C",
      value: expense.driver_account_name,
    },
    Boolean(expense.vendor_name) && {
      label: "Vendor / Fleet Broker",
      value: expense.vendor_name,
    },
    Boolean(expense.receipt_number) && {
      label: "Receipt / Bill #",
      value: expense.receipt_number,
      mono: true,
    },
    Boolean(expense.plaza_name) && {
      label: "Toll Plaza",
      value: expense.plaza_name,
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
    Boolean(expense.voucher_number) && {
      label: "Ledger Voucher #",
      value: expense.voucher_number,
      mono: true,
    },
    Boolean(expense.issuing_office_name) && {
      label: "Issuing Office",
      value: expense.issuing_office_name,
    },
  ];

  const totalRows: Array<TripPrintTotalRow | false> = isSettlement
    ? [
        {
          label: "Driver Trip Expenses",
          amount: formatCurrency(expense.driver_expense_total),
        },
        Boolean(Number(expense.fastag_amount || 0) > 0) && {
          label: "FASTag / Automated Tolls",
          amount: formatCurrency(expense.fastag_amount),
        },
        {
          label: "Gross Trip Expense Total",
          amount: formatCurrency(expense.amount),
        },
        {
          label: "Less: Trip Advances Adjusted",
          amount: `- ${formatCurrency(expense.advance_total)}`,
          emphasis: "positive",
        },
        {
          label: netSignLabel,
          amount: formatCurrency(Math.abs(netSettlement)),
          emphasis: "highlight",
        },
        Boolean(
          expense.driver_outstanding_balance != null &&
            Math.abs(Number(expense.driver_outstanding_balance)) > 0.01
        ) && {
          label: "Running Driver Ledger Balance",
          amount: formatCurrency(expense.driver_outstanding_balance),
          emphasis: "muted",
        },
      ]
    : [
        {
          label: "Category",
          amount: expense.expense_category || "Expense",
        },
        {
          label: "Payment Mode",
          amount: expense.payment_mode || "Cash",
        },
        Boolean(Number(expense.fastag_amount || 0) > 0) && {
          label: "FASTag Amount",
          amount: formatCurrency(expense.fastag_amount),
        },
        {
          label: "Total Voucher Amount",
          amount: formatCurrency(expense.amount),
          emphasis: "highlight",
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

  const hcLrRef = [expense.hc_number, expense.lr_number].filter(Boolean).join(" / ") || "-";
  const wordsAmount = isSettlement ? Math.abs(netSettlement) || expense.amount : expense.amount;
  const wordsLabel = isSettlement
    ? `${netSignLabel} (In Words)`
    : "Voucher Amount in Words";

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      onEdit={onEdit && !expense.is_void ? () => onEdit(expense) : undefined}
      topBarTitle={isSettlement ? "Trip Settlement Sheet" : "Trip Expense Voucher"}
      docNumber={expense.expense_number}
      docDate={expense.expense_date}
      bannerTitle={isSettlement ? "TRIP EXPENSE & SETTLEMENT SHEET" : "TRIP EXPENSE VOUCHER"}
      bannerSubtitle={
        isSettlement
          ? "Hire Challan Trip Reconciliation, Kilometers & Driver Settlement Statement"
          : "Fleet On-Road Operating Expense & Ledger Record"
      }
      copyTag={isSettlement ? "SETTLEMENT COPY" : "EXPENSE VOUCHER"}
      pdfFileName={`Trip_Expense_${expense.expense_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      issuingOfficeId={expense.issuing_office_id}
      issuingOfficeName={expense.issuing_office_name}
      isVoid={expense.is_void}
      statusBadge={statusBadge}
      metaItems={[
        { label: "Vehicle No.", value: expense.vehicle_number || "-", mono: true },
        { label: "HC / LR Ref", value: hcLrRef, mono: true },
        {
          label: "Driver / Party",
          value: expense.driver_name || expense.vendor_name || "-",
        },
        { label: "Settlement Status", value: statusLabel },
      ]}
      thirdPartySignLabel="Driver / Claimant Signature"
      thirdPartySignSub={expense.driver_name || expense.vendor_name || "Sign & Verified"}
    >
      {/* Dynamic Details + Reconciliation Totals */}
      <TripPrintSummarySplit
        detailsTitle="Trip & Operational Particulars"
        fields={detailFields}
        totalsTitle={isSettlement ? "Trip Settlement Summary" : "Expense Financial Summary"}
        totals={totalRows}
        footerNote={
          expense.voucher_number
            ? `Auto-posted to General Ledger (${expense.voucher_number})`
            : undefined
        }
      />

      {/* Amount in Words */}
      <TripPrintWordsBanner label={wordsLabel} amount={wordsAmount} />

      {/* Linked Trip Advances Adjusted */}
      {linkedAdvances.length > 0 ? (
        <div className="px-4 pt-4 pb-2">
          <div className="flex items-center justify-between mb-1.5">
            <p className="text-[9.5px] font-black uppercase tracking-widest text-slate-600">
              Linked Trip Advances Adjusted
            </p>
            <span className="text-[10px] font-bold text-slate-500">
              {linkedAdvances.length} Advance {linkedAdvances.length === 1 ? "Voucher" : "Vouchers"}
            </span>
          </div>
          <div className="border border-slate-300 overflow-x-auto">
            <table className="w-full text-[11px] border-collapse">
              <thead>
                <tr className="bg-slate-800 text-white uppercase tracking-wider text-[9.5px]">
                  <th className="py-1.5 px-2.5 text-center w-9 border-r border-slate-700">#</th>
                  <th className="py-1.5 px-3 text-left border-r border-slate-700">
                    Advance Voucher #
                  </th>
                  <th className="py-1.5 px-3 text-left border-r border-slate-700">Date</th>
                  <th className="py-1.5 px-3 text-left border-r border-slate-700">Payment Mode</th>
                  <th className="py-1.5 px-3 text-right w-32">Adjusted Amount (₹)</th>
                </tr>
              </thead>
              <tbody>
                {linkedAdvances.map((adv, idx) => (
                  <tr
                    key={adv.id || idx}
                    className={`border-b border-slate-200 ${
                      idx % 2 === 1 ? "bg-slate-50/70" : "bg-white"
                    }`}
                  >
                    <td className="py-1.5 px-2.5 text-center font-mono text-slate-500 border-r border-slate-200">
                      {idx + 1}
                    </td>
                    <td className="py-1.5 px-3 font-mono font-bold text-slate-900 border-r border-slate-200">
                      {adv.advance_number}
                    </td>
                    <td className="py-1.5 px-3 text-slate-700 border-r border-slate-200">
                      {adv.advance_date ? formatDate(adv.advance_date) : "-"}
                    </td>
                    <td className="py-1.5 px-3 text-slate-700 border-r border-slate-200">
                      {adv.payment_mode || "-"}
                    </td>
                    <td className="py-1.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                      {formatCurrency(adv.settled_amount ?? adv.advance_amount)}
                    </td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr className="bg-slate-100 border-t border-slate-400 font-black text-slate-950">
                  <td
                    colSpan={4}
                    className="py-1.5 px-3 text-right uppercase tracking-wider text-[9.5px] border-r border-slate-300"
                  >
                    Total Advances Adjusted
                  </td>
                  <td className="py-1.5 px-3 text-right font-mono tabular-nums">
                    {formatCurrency(totalAdvAmount)}
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>
        </div>
      ) : null}

      {/* Itemized GR / LR Expense Breakdown OR On-Road Voucher Row */}
      <div className="p-4">
        <div className="flex items-center justify-between mb-2">
          <p className="text-[9.5px] font-black uppercase tracking-widest text-slate-600">
            {lines.length > 0
              ? "Itemized Trip Expense & Kilometer Breakdown"
              : "Expense Particulars"}
          </p>
          {lines.length > 0 ? (
            <span className="text-[10px] font-bold text-slate-500">
              {lines.length} Line {lines.length === 1 ? "Item" : "Items"}
            </span>
          ) : null}
        </div>

        <div className="border border-slate-300 overflow-x-auto">
          {lines.length > 0 ? (
            <table className="w-full text-[11px] border-collapse">
              <thead>
                <tr className="bg-slate-900 text-white uppercase tracking-wider text-[9.5px]">
                  <th className="py-2 px-2 text-center w-8 border-r border-slate-700">#</th>
                  <th className="py-2 px-2.5 text-left border-r border-slate-700">LR / GR #</th>
                  <th className="py-2 px-2.5 text-left border-r border-slate-700">
                    Category & Particulars
                  </th>
                  <th className="py-2 px-2 text-right w-20 border-r border-slate-700">Open KM</th>
                  <th className="py-2 px-2 text-right w-20 border-r border-slate-700">Close KM</th>
                  <th className="py-2 px-2 text-right w-16 border-r border-slate-700">Net KM</th>
                  <th className="py-2 px-2.5 text-left border-r border-slate-700">Remarks</th>
                  <th className="py-2 px-2.5 text-right w-28">Amount (₹)</th>
                </tr>
              </thead>
              <tbody>
                {lines.map((line, idx) => (
                  <tr
                    key={line.id || idx}
                    className={`border-b border-slate-200 ${
                      idx % 2 === 1 ? "bg-slate-50/70" : "bg-white"
                    }`}
                  >
                    <td className="py-2 px-2 text-center font-mono text-slate-500 border-r border-slate-200">
                      {idx + 1}
                    </td>
                    <td className="py-2 px-2.5 font-mono font-bold text-slate-900 border-r border-slate-200">
                      {line.lr_number || "-"}
                    </td>
                    <td className="py-2 px-2.5 border-r border-slate-200">
                      <div className="font-bold text-slate-900">
                        {line.expense_category || "Trip Expense"}
                      </div>
                      {line.particulars ? (
                        <div className="text-[9.5px] text-slate-500 font-medium">
                          {line.particulars}
                        </div>
                      ) : null}
                    </td>
                    <td className="py-2 px-2 text-right font-mono text-slate-700 border-r border-slate-200 tabular-nums">
                      {line.opening_km != null ? Number(line.opening_km).toLocaleString("en-IN") : "-"}
                    </td>
                    <td className="py-2 px-2 text-right font-mono text-slate-700 border-r border-slate-200 tabular-nums">
                      {line.closing_km != null ? Number(line.closing_km).toLocaleString("en-IN") : "-"}
                    </td>
                    <td className="py-2 px-2 text-right font-mono font-bold text-slate-900 border-r border-slate-200 tabular-nums">
                      {line.total_km != null ? Number(line.total_km).toLocaleString("en-IN") : "-"}
                    </td>
                    <td className="py-2 px-2.5 text-slate-700 border-r border-slate-200">
                      {line.remarks || "-"}
                    </td>
                    <td className="py-2 px-2.5 text-right font-mono font-bold text-slate-900 tabular-nums">
                      {formatCurrency(line.expense_amount ?? line.amount_release ?? 0)}
                    </td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr className="bg-slate-100 border-t-[1.5px] border-slate-900 font-black text-slate-950">
                  <td
                    colSpan={5}
                    className="py-2 px-3 text-right uppercase tracking-wider text-[10px] border-r border-slate-300"
                  >
                    Total Breakdown
                  </td>
                  <td className="py-2 px-2 text-right font-mono border-r border-slate-300 tabular-nums">
                    {totalLinesKm > 0 ? totalLinesKm.toLocaleString("en-IN") : "-"}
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
                <tr className="bg-slate-900 text-white uppercase tracking-wider text-[9.5px]">
                  <th className="py-2 px-2.5 text-center w-9 border-r border-slate-700">#</th>
                  <th className="py-2 px-3 text-left border-r border-slate-700">
                    Expense Category & Details
                  </th>
                  <th className="py-2 px-3 text-left border-r border-slate-700">Payment Mode</th>
                  <th className="py-2 px-3 text-left border-r border-slate-700">Receipt / Ref #</th>
                  <th className="py-2 px-3 text-right w-32">Amount (₹)</th>
                </tr>
              </thead>
              <tbody>
                <tr className="bg-white border-b border-slate-200">
                  <td className="py-2.5 px-2.5 text-center font-mono text-slate-500 border-r border-slate-200">
                    1
                  </td>
                  <td className="py-2.5 px-3 border-r border-slate-200">
                    <div className="font-bold text-slate-900">
                      {expense.expense_category || "Trip Expense"}
                    </div>
                    {expense.plaza_name ? (
                      <div className="text-[10px] text-slate-500">
                        Plaza: {expense.plaza_name}
                      </div>
                    ) : null}
                  </td>
                  <td className="py-2.5 px-3 font-semibold text-slate-800 border-r border-slate-200">
                    {expense.payment_mode || "Cash"}
                  </td>
                  <td className="py-2.5 px-3 font-mono text-slate-700 border-r border-slate-200">
                    {expense.receipt_number || expense.hc_number || expense.lr_number || "-"}
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                    {formatCurrency(expense.amount)}
                  </td>
                </tr>
              </tbody>
              <tfoot>
                <tr className="bg-slate-100 border-t-[1.5px] border-slate-900 font-black text-slate-950">
                  <td
                    colSpan={4}
                    className="py-2 px-3 text-right uppercase tracking-wider text-[10px] border-r border-slate-300"
                  >
                    Total Voucher Amount
                  </td>
                  <td className="py-2 px-3 text-right font-mono tabular-nums">
                    {formatCurrency(expense.amount)}
                  </td>
                </tr>
              </tfoot>
            </table>
          )}
        </div>
      </div>

      {/* Remarks & Void Banner */}
      <TripPrintRemarksBox
        remarks={expense.remarks}
        isVoid={expense.is_void}
        voidMessage="VOIDED RECORD: This trip expense sheet has been cancelled and any associated general ledger postings have been reversed."
      />
    </TripPrintShell>
  );
}
