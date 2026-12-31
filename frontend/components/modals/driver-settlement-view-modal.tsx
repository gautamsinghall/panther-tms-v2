"use client";

import React from "react";
import { formatCurrency } from "@/lib/utils";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

export interface DriverSettlementPrintRecord {
  id: number;
  settlement_number: string;
  settlement_date: string;
  financial_year?: string | null;
  driver_id: number;
  driver_name?: string | null;
  own_truck_challan_id?: number | null;
  otc_number?: string | null;
  lr_id?: number | null;
  vehicle_number?: string | null;
  total_advance: number;
  total_driver_expenses: number;
  net_difference: number;
  additional_payment_amount: number;
  refund_received_amount: number;
  outstanding_after_settlement: number;
  payment_mode?: string | null;
  reference_number?: string | null;
  status: string;
  remarks?: string | null;
}

interface DriverSettlementViewModalProps {
  isOpen: boolean;
  settlement: DriverSettlementPrintRecord | null;
  onClose: () => void;
}

export function DriverSettlementViewModal({
  isOpen,
  settlement,
  onClose,
}: DriverSettlementViewModalProps) {
  if (!isOpen || !settlement) return null;

  const isVoid = settlement.status === "VOIDED";
  const statusLabel = (settlement.status || "POSTED").replace(/_/g, " ");
  const statusPillClass = isVoid
    ? "bg-rose-50 text-rose-700 border-rose-200"
    : "bg-emerald-50 text-emerald-700 border-emerald-200";
  const statusToneText = isVoid ? "text-rose-700" : "text-emerald-700";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${statusPillClass}`}
    >
      {statusLabel}
    </span>
  );

  const referencePill = settlement.otc_number ? (
    <span className="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
      OTC #{settlement.otc_number}
    </span>
  ) : null;

  const detailFields: Array<TripPrintFieldItem | false> = [
    {
      label: "Driver Name",
      value: settlement.driver_name || `Driver #${settlement.driver_id}`,
    },
    Boolean(settlement.otc_number) && {
      label: "Own Truck Challan",
      value: settlement.otc_number,
      mono: true,
      highlight: true,
    },
    Boolean(settlement.vehicle_number) && {
      label: "Vehicle Number",
      value: settlement.vehicle_number,
      mono: true,
    },
    Boolean(settlement.payment_mode) && {
      label: "Payment / Refund Mode",
      value: settlement.payment_mode,
    },
    Boolean(settlement.reference_number) && {
      label: "UTR / Receipt Ref #",
      value: settlement.reference_number,
      mono: true,
    },
    Boolean(settlement.financial_year) && {
      label: "Financial Year",
      value: settlement.financial_year,
      mono: true,
    },
  ];

  const netDiff = Number(settlement.net_difference || 0);
  const addPaid = Number(settlement.additional_payment_amount || 0);
  const refundRec = Number(settlement.refund_received_amount || 0);
  const wordsAmt =
    addPaid > 0
      ? addPaid
      : refundRec > 0
        ? refundRec
        : Math.abs(netDiff) || settlement.total_driver_expenses;

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      topBarTitle="Driver Settlement"
      subBarText={`Settlement Voucher #${settlement.id} · Dated ${formatDateDMY(settlement.settlement_date)}`}
      docNumber={settlement.settlement_number}
      docDate={settlement.settlement_date}
      ribbonTitle="DRIVER SETTLEMENT"
      footerDocLabel="Driver Settlement Voucher"
      copyTag="DRIVER / ACCOUNTS COPY"
      pdfFileName={`Driver_Settlement_${settlement.settlement_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      isVoid={isVoid}
      statusBadge={statusBadge}
      referencePill={referencePill}
      metaItems={[
        { label: "SETTLEMENT NO.", value: settlement.settlement_number, mono: true, colSpan: "col-span-3" },
        { label: "SETTLEMENT DATE", value: formatDateDMY(settlement.settlement_date), mono: true, colSpan: "col-span-2" },
        { label: "VEHICLE NO.", value: settlement.vehicle_number || "—", mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: statusLabel, toneClass: `${statusToneText} uppercase`, colSpan: "col-span-2" },
      ]}
      highlightItems={[
        { label: "DRIVER", value: settlement.driver_name || `Driver #${settlement.driver_id}` },
        { label: "SETTLEMENT MODE", value: settlement.payment_mode || "CASH" },
        {
          label: addPaid > 0 ? "PAID TO DRIVER" : refundRec > 0 ? "RECOVERED FROM DRIVER" : "NET DIFFERENCE",
          value: formatCurrency(addPaid > 0 ? addPaid : refundRec > 0 ? refundRec : Math.abs(netDiff)),
          mono: true,
        },
      ]}
      fields={detailFields}
      remarks={settlement.remarks}
      voidMessage="VOIDED VOUCHER: Driver settlement reversed and linked ATD advances reopened."
      wordsAmount={wordsAmt}
      partyName={settlement.driver_name || `Driver #${settlement.driver_id}`}
    >
      <div className="border-b border-slate-300">
        <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300">
          ADVANCE VS EXPENSE RECONCILIATION SCHEDULE
        </div>

        <table className="w-full text-[11px] border-collapse">
          <thead>
            <tr className="bg-[#eef4f9] border-b border-slate-300 text-[10px] font-bold text-slate-700 uppercase">
              <th className="py-2 px-3 text-left border-r border-slate-300">RECONCILIATION LINE</th>
              <th className="py-2 px-3 text-left border-r border-slate-300">DESCRIPTION</th>
              <th className="py-2 px-3 text-right w-36">AMOUNT (₹)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            <tr>
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                1. Total Trip Advances Adjusted (ATD)
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                Cash / bank / staff advances issued to driver
              </td>
              <td className="py-1.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                {formatCurrency(settlement.total_advance || 0)}
              </td>
            </tr>
            <tr className="bg-slate-50/50">
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                2. Total Driver-Paid Trip Expenses
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                Verified en-route bills paid by driver (excluding company Petrocard/FASTag)
              </td>
              <td className="py-1.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                {formatCurrency(settlement.total_driver_expenses || 0)}
              </td>
            </tr>
            <tr>
              <td className="py-1.5 px-3 font-semibold text-slate-900 border-r border-slate-200">
                3. Net Trip Difference (Expenses − Advances)
              </td>
              <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                {netDiff > 0 ? "Excess spent by driver (Payable)" : netDiff < 0 ? "Unspent advance (Recoverable)" : "Exact match"}
              </td>
              <td className="py-1.5 px-3 text-right font-mono font-bold text-slate-900 tabular-nums">
                {netDiff >= 0 ? "" : "- "}
                {formatCurrency(Math.abs(netDiff))}
              </td>
            </tr>
            {addPaid > 0 && (
              <tr className="bg-slate-50/50">
                <td className="py-1.5 px-3 font-semibold text-rose-700 border-r border-slate-200">
                  4. Additional Payout Disbursed to Driver
                </td>
                <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                  Mode: {settlement.payment_mode || "CASH"}{settlement.reference_number ? ` · Ref: ${settlement.reference_number}` : ""}
                </td>
                <td className="py-1.5 px-3 text-right font-mono font-bold text-rose-700 tabular-nums">
                  {formatCurrency(addPaid)}
                </td>
              </tr>
            )}
            {refundRec > 0 && (
              <tr className="bg-slate-50/50">
                <td className="py-1.5 px-3 font-semibold text-emerald-700 border-r border-slate-200">
                  4. Excess Advance Refund Recovered from Driver
                </td>
                <td className="py-1.5 px-3 text-slate-600 border-r border-slate-200">
                  Mode: {settlement.payment_mode || "CASH"}{settlement.reference_number ? ` · Ref: ${settlement.reference_number}` : ""}
                </td>
                <td className="py-1.5 px-3 text-right font-mono font-bold text-emerald-700 tabular-nums">
                  {formatCurrency(refundRec)}
                </td>
              </tr>
            )}
          </tbody>
        </table>

        <div className="grid grid-cols-12 bg-[#eef4f9] border-t border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase text-center">
          <div className="col-span-3 py-1.5 px-2">ATD ADVANCES</div>
          <div className="col-span-3 py-1.5 px-2">DRIVER EXPENSES</div>
          <div className="col-span-3 py-1.5 px-2">PAYOUT / REFUND</div>
          <div className="col-span-3 py-1.5 px-2">CLOSING DRIVER BALANCE</div>
        </div>
        <div className="grid grid-cols-12 divide-x divide-slate-300 text-xs">
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {formatCurrency(settlement.total_advance || 0)}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-slate-900 tabular-nums">
            {formatCurrency(settlement.total_driver_expenses || 0)}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold text-indigo-700 tabular-nums">
            {addPaid > 0
              ? `Paid ${formatCurrency(addPaid)}`
              : refundRec > 0
                ? `Refund ${formatCurrency(refundRec)}`
                : "₹0.00"}
          </div>
          <div className="col-span-3 p-2.5 text-center font-mono font-bold bg-[#f0fdf4] text-emerald-700 tabular-nums">
            {formatCurrency(Math.abs(Number(settlement.outstanding_after_settlement || 0)))}
          </div>
        </div>
      </div>
    </TripPrintShell>
  );
}
