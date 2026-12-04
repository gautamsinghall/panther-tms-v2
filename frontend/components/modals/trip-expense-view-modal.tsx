"use client";

import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { X, Printer, Pencil, Receipt } from "lucide-react";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice } from "@/lib/auth";
import { formatCurrency, formatDate } from "@/lib/utils";
import { TripExpenseRecord, numberToIndianWords } from "@/types/fleet-trip";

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
  const [mounted, setMounted] = useState(false);
  const [company, setCompany] = useState<any>(null);
  const [branch, setBranch] = useState<any>(null);
  const printRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!isOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose]);

  useEffect(() => {
    if (!isOpen || !expense) return;
    let active = true;
    Promise.all([
      apiClient<any>("/api/v1/profile/company").catch(() => null),
      apiClient<any[]>("/api/v1/profile/branches").catch(() => []),
    ]).then(([comp, branches]) => {
      if (!active) return;
      setCompany(comp);
      const list = Array.isArray(branches) ? branches : [];
      const activeOff = getActiveOffice();
      const matched =
        list.find((b) => b.id === (expense.issuing_office_id || activeOff?.id)) ||
        list.find((b) => b.is_head_office) ||
        list[0] ||
        null;
      setBranch(matched);
    });
    return () => {
      active = false;
    };
  }, [isOpen, expense]);

  if (!mounted || !isOpen || !expense) return null;

  const handlePrint = () => {
    if (!printRef.current) return;
    const win = window.open("", "_blank", "width=1000,height=820");
    if (!win) {
      window.print();
      return;
    }
    win.document.write(`
      <!DOCTYPE html>
      <html>
        <head>
          <title>Trip Expense Sheet - ${expense.expense_number}</title>
          <style>
            * { box-sizing: border-box; font-family: Arial, Helvetica, sans-serif; }
            body { margin: 22px; color: #0f172a; font-size: 12px; }
            .sheet { border: 1.5px solid #0f172a; padding: 18px; }
            .header { display: flex; justify-content: space-between; border-bottom: 2px solid #0f172a; padding-bottom: 10px; margin-bottom: 12px; }
            .meta-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px 12px; padding: 10px; background: #f8fafc; border: 1px solid #cbd5e1; margin-bottom: 12px; }
            .meta-label { font-size: 10px; text-transform: uppercase; color: #475569; font-weight: 700; }
            .meta-val { font-size: 12px; font-weight: 600; margin-top: 2px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }
            th { background: #f1f5f9; font-size: 10px; text-transform: uppercase; font-weight: 700; }
            .num { text-align: right; font-family: monospace; }
            .summary-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 12px; }
            .summary-box { border: 1px solid #cbd5e1; padding: 8px 10px; background: #f8fafc; }
            .sigs { margin-top: 38px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; text-align: center; }
            .sig-line { border-top: 1px solid #334155; padding-top: 6px; font-size: 11px; font-weight: 600; }
            @media print { body { margin: 8px; } }
          </style>
        </head>
        <body>${printRef.current.innerHTML}</body>
      </html>
    `);
    win.document.close();
    win.focus();
    setTimeout(() => win.print(), 250);
  };

  const totalExp = Number(expense.amount || 0);
  const advTotal = Number(expense.advance_total || 0);
  const drvExp = Number(expense.driver_expense_total || 0);
  const fastag = Number(expense.fastag_amount || 0);
  const netSet = Number(expense.net_settlement_amount || 0);

  return createPortal(
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] rounded-2xl shadow-2xl w-full max-w-5xl max-h-[92vh] flex flex-col overflow-hidden">
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-slate-200 dark:border-[#303036] bg-slate-50 dark:bg-[#12131A]">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/70 dark:border-indigo-800/60 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
              <Receipt className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                {expense.is_settlement ? "Trip Expense Settlement Sheet" : "Trip Expense Voucher"} · {expense.expense_number}
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Vehicle {expense.vehicle_number} {expense.hc_number ? `· HC ${expense.hc_number}` : ""}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {onEdit && !expense.is_void && (
              <Button size="sm" variant="outline" onClick={() => { onClose(); onEdit(expense); }}>
                <Pencil className="w-3.5 h-3.5 mr-1" /> Edit
              </Button>
            )}
            <Button size="sm" onClick={handlePrint}>
              <Printer className="w-3.5 h-3.5 mr-1" /> Print Sheet
            </Button>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close modal"
              className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-200/70 dark:hover:bg-[#26262D] cursor-pointer transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        <div className="overflow-y-auto p-6 bg-slate-100/70 dark:bg-[#0D0D10]">
          <div ref={printRef} className="sheet bg-white text-slate-900 rounded-xl border border-slate-300 p-6 shadow-xs">
            <div className="header flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 border-b-2 border-slate-900 pb-4 mb-4">
              <div>
                <div className="text-lg font-extrabold tracking-tight uppercase">
                  {company?.company_name || "Transport Management System"}
                </div>
                <div className="text-xs text-slate-600 mt-0.5">
                  {branch?.name ? `${branch.name} (${branch.code})` : ""}
                  {branch?.address ? ` · ${branch.address}` : ""}
                </div>
              </div>
              <div className="sm:text-right">
                <div className="text-base font-extrabold uppercase tracking-wider text-indigo-700">
                  {expense.is_settlement ? "Trip Expense Settlement Sheet" : "Trip Expense Voucher"}
                </div>
                <div className="text-sm font-mono font-bold mt-1">{expense.expense_number}</div>
                <div className="text-xs text-slate-600">Date: {formatDate(expense.expense_date)}</div>
                <div className="mt-1 inline-block">
                  <StatusBadge
                    status={expense.status}
                    variant={
                      expense.status === "APPROVED"
                        ? "completed"
                        : expense.status === "PENDING"
                        ? "pending"
                        : "danger"
                    }
                  />
                </div>
              </div>
            </div>

            <div className="meta-grid grid grid-cols-2 sm:grid-cols-4 gap-3 p-3.5 rounded-lg bg-slate-50 border border-slate-200 mb-4 text-xs">
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">HC No. / LR No.</div>
                <div className="meta-val font-mono font-bold">
                  {expense.hc_number || "—"} {expense.lr_number ? `/ ${expense.lr_number}` : ""}
                </div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Vehicle No.</div>
                <div className="meta-val font-mono font-bold">{expense.vehicle_number}</div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Driver</div>
                <div className="meta-val">{expense.driver_name || expense.driver_account_name || "—"}</div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Vendor (Debit)</div>
                <div className="meta-val">{expense.vendor_name || "—"}</div>
              </div>
              {(expense.from_location || expense.to_location) && (
                <div>
                  <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Route</div>
                  <div className="meta-val">
                    {expense.from_location || "—"} → {expense.to_location || "—"}
                  </div>
                </div>
              )}
              {(expense.from_date || expense.to_date) && (
                <div>
                  <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Trip Period</div>
                  <div className="meta-val">
                    {formatDate(expense.from_date)} – {formatDate(expense.to_date)}
                  </div>
                </div>
              )}
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Total KMS</div>
                <div className="meta-val font-mono font-bold">
                  {expense.total_km != null ? `${expense.total_km} km` : expense.odometer_km ? `Odo: ${expense.odometer_km}` : "—"}
                </div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Ledger Voucher #</div>
                <div className="meta-val font-mono">{expense.voucher_number || "—"}</div>
              </div>
            </div>

            {expense.linked_advances && expense.linked_advances.length > 0 && (
              <div className="mb-4">
                <div className="text-[11px] font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Linked Trip Advances
                </div>
                <table className="w-full border-collapse border border-slate-300 text-xs">
                  <thead>
                    <tr className="bg-amber-50">
                      <th className="border border-slate-300 px-3 py-1.5 text-left">Advance Voucher #</th>
                      <th className="border border-slate-300 px-3 py-1.5 text-left">Date</th>
                      <th className="border border-slate-300 px-3 py-1.5 text-left">Type / Mode</th>
                      <th className="border border-slate-300 px-3 py-1.5 text-right">Amount (₹)</th>
                      <th className="border border-slate-300 px-3 py-1.5 text-right">Settled (₹)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {expense.linked_advances.map((a) => (
                      <tr key={a.id}>
                        <td className="border border-slate-300 px-3 py-1.5 font-mono font-semibold">{a.advance_number}</td>
                        <td className="border border-slate-300 px-3 py-1.5">{formatDate(a.advance_date)}</td>
                        <td className="border border-slate-300 px-3 py-1.5">{a.payment_type} · {a.payment_mode}</td>
                        <td className="border border-slate-300 px-3 py-1.5 text-right font-mono">{formatCurrency(a.advance_amount)}</td>
                        <td className="border border-slate-300 px-3 py-1.5 text-right font-mono">{formatCurrency(a.settled_amount)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {expense.lines && expense.lines.length > 0 ? (
              <div className="mb-4">
                <div className="text-[11px] font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Itemized Expense & Kilometer Details
                </div>
                <table className="w-full border-collapse border border-slate-300 text-xs">
                  <thead>
                    <tr className="bg-slate-100">
                      <th className="border border-slate-300 px-2.5 py-2 text-left">GR/LR No</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-left">Category</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-left">Particulars</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-right">Opening KM</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-right">Closing KM</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-right">Net KM</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-right">Amount (₹)</th>
                      <th className="border border-slate-300 px-2.5 py-2 text-left">Remarks</th>
                    </tr>
                  </thead>
                  <tbody>
                    {expense.lines.map((ln, idx) => (
                      <tr key={idx}>
                        <td className="border border-slate-300 px-2.5 py-1.5 font-mono">{ln.lr_number || "—"}</td>
                        <td className="border border-slate-300 px-2.5 py-1.5 font-semibold">{ln.expense_category}</td>
                        <td className="border border-slate-300 px-2.5 py-1.5">{ln.particulars || "—"}</td>
                        <td className="border border-slate-300 px-2.5 py-1.5 text-right font-mono">{ln.opening_km ?? "—"}</td>
                        <td className="border border-slate-300 px-2.5 py-1.5 text-right font-mono">{ln.closing_km ?? "—"}</td>
                        <td className="border border-slate-300 px-2.5 py-1.5 text-right font-mono">{ln.total_km ?? "—"}</td>
                        <td className="border border-slate-300 px-2.5 py-1.5 text-right font-mono font-semibold">
                          {formatCurrency(ln.expense_amount ?? ln.amount_release)}
                        </td>
                        <td className="border border-slate-300 px-2.5 py-1.5">{ln.remarks || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="p-3.5 rounded-lg border border-slate-200 mb-4 text-xs grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Category</div>
                  <div className="font-semibold">{expense.expense_category}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Payment Mode</div>
                  <div className="font-mono">{expense.payment_mode}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Receipt / Plaza</div>
                  <div>{expense.receipt_number || expense.plaza_name || "—"}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Fuel Liters</div>
                  <div className="font-mono">{expense.fuel_liters ? `${expense.fuel_liters} L` : "—"}</div>
                </div>
              </div>
            )}

            <div className="summary-grid grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4 text-xs">
              <div className="summary-box p-3 rounded-lg border border-slate-200 bg-slate-50">
                <div className="text-[10px] font-bold uppercase text-slate-500">Total Advances</div>
                <div className="text-sm font-mono font-bold mt-0.5">{formatCurrency(advTotal)}</div>
              </div>
              <div className="summary-box p-3 rounded-lg border border-slate-200 bg-slate-50">
                <div className="text-[10px] font-bold uppercase text-slate-500">Driver Expenses</div>
                <div className="text-sm font-mono font-bold mt-0.5">{formatCurrency(drvExp || totalExp - fastag)}</div>
              </div>
              <div className="summary-box p-3 rounded-lg border border-slate-200 bg-slate-50">
                <div className="text-[10px] font-bold uppercase text-slate-500">FASTag Tolls</div>
                <div className="text-sm font-mono font-bold mt-0.5">{formatCurrency(fastag)}</div>
              </div>
              <div className="summary-box p-3 rounded-lg border border-indigo-200 bg-indigo-50/70">
                <div className="text-[10px] font-bold uppercase text-indigo-700">Total Trip Expense</div>
                <div className="text-sm font-mono font-bold text-indigo-900 mt-0.5">{formatCurrency(totalExp)}</div>
              </div>
            </div>

            <div className="mt-3 pt-3 border-t border-slate-300 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 text-xs">
              <div>
                <span className="text-slate-500 font-semibold">Total in Words: </span>
                <span className="font-bold">{numberToIndianWords(totalExp)}</span>
                {expense.remarks && (
                  <div className="text-slate-600 mt-1"><span className="font-semibold">Remarks:</span> {expense.remarks}</div>
                )}
              </div>
              <div className="font-mono font-bold text-right">
                {netSet > 0 ? (
                  <span className="text-emerald-700">Payable to Driver: {formatCurrency(netSet)}</span>
                ) : netSet < 0 ? (
                  <span className="text-amber-700">Recoverable from Driver: {formatCurrency(Math.abs(netSet))}</span>
                ) : (
                  <span className="text-slate-600">Net Driver Balance: ₹0.00</span>
                )}
              </div>
            </div>

            <div className="sigs grid grid-cols-3 gap-8 mt-12 pt-4 text-center text-xs">
              <div className="sig-line border-t border-slate-400 pt-2 font-semibold text-slate-700">Prepared By</div>
              <div className="sig-line border-t border-slate-400 pt-2 font-semibold text-slate-700">Driver Signature</div>
              <div className="sig-line border-t border-slate-400 pt-2 font-semibold text-slate-700">Authorised Signatory</div>
            </div>
          </div>
        </div>
      </div>
    </div>,
    document.body
  );
}
