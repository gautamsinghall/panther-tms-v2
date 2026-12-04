"use client";

import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { X, Printer, Pencil, Truck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice } from "@/lib/auth";
import { formatCurrency, formatDate } from "@/lib/utils";
import { TripAdvanceRecord, numberToIndianWords } from "@/types/fleet-trip";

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
    if (!isOpen || !advance) return;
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
        list.find((b) => b.id === (advance.issuing_office_id || activeOff?.id)) ||
        list.find((b) => b.is_head_office) ||
        list[0] ||
        null;
      setBranch(matched);
    });
    return () => {
      active = false;
    };
  }, [isOpen, advance]);

  if (!mounted || !isOpen || !advance) return null;

  const handlePrint = () => {
    if (!printRef.current) return;
    const win = window.open("", "_blank", "width=950,height=780");
    if (!win) {
      window.print();
      return;
    }
    win.document.write(`
      <!DOCTYPE html>
      <html>
        <head>
          <title>Trip Advance Voucher - ${advance.advance_number}</title>
          <style>
            * { box-sizing: border-box; font-family: Arial, Helvetica, sans-serif; }
            body { margin: 24px; color: #0f172a; font-size: 12px; }
            .sheet { border: 1.5px solid #0f172a; padding: 20px; }
            .header { display: flex; justify-content: space-between; border-bottom: 2px solid #0f172a; padding-bottom: 12px; margin-bottom: 14px; }
            .title { font-size: 18px; font-weight: 800; letter-spacing: 0.04em; text-transform: uppercase; }
            .meta-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px 14px; padding: 10px 12px; background: #f8fafc; border: 1px solid #cbd5e1; margin-bottom: 14px; }
            .meta-label { font-size: 10px; text-transform: uppercase; color: #475569; font-weight: 700; }
            .meta-val { font-size: 12px; font-weight: 600; color: #0f172a; margin-top: 2px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { border: 1px solid #cbd5e1; padding: 7px 10px; text-align: left; }
            th { background: #f1f5f9; font-size: 10px; text-transform: uppercase; font-weight: 700; }
            .num { text-align: right; font-family: monospace; }
            .totals { margin-top: 14px; display: flex; justify-content: space-between; align-items: center; border-top: 1.5px solid #0f172a; padding-top: 10px; }
            .sigs { margin-top: 40px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; text-align: center; }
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

  const advAmt = Number(advance.advance_amount || 0);
  const settledAmt = Number(advance.settled_amount || 0);
  const dueAmt = Number(advance.balance_due || 0);

  return createPortal(
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] rounded-2xl shadow-2xl w-full max-w-4xl max-h-[92vh] flex flex-col overflow-hidden">
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-slate-200 dark:border-[#303036] bg-slate-50 dark:bg-[#12131A]">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/70 dark:border-indigo-800/60 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
              <Truck className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                Trip Advance Voucher · {advance.advance_number}
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                {advance.transaction_type.replaceAll("_", " ")} · {advance.payment_type.replaceAll("_", " ")}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {onEdit && !advance.is_void && (
              <Button size="sm" variant="outline" onClick={() => { onClose(); onEdit(advance); }}>
                <Pencil className="w-3.5 h-3.5 mr-1" /> Edit
              </Button>
            )}
            <Button size="sm" onClick={handlePrint}>
              <Printer className="w-3.5 h-3.5 mr-1" /> Print Voucher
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
                <div className="text-lg font-extrabold tracking-tight text-slate-900 uppercase">
                  {company?.company_name || "Transport Management System"}
                </div>
                <div className="text-xs text-slate-600 mt-0.5">
                  {branch?.name ? `${branch.name} (${branch.code})` : ""}
                  {branch?.address ? ` · ${branch.address}` : ""}
                </div>
                {(company?.gstin || branch?.gstin) && (
                  <div className="text-[11px] font-mono text-slate-700 mt-0.5">
                    GSTIN: {branch?.gstin || company?.gstin}
                  </div>
                )}
              </div>
              <div className="sm:text-right">
                <div className="title text-base font-extrabold uppercase tracking-wider text-indigo-700">
                  Trip Advance Voucher (TADV)
                </div>
                <div className="text-sm font-mono font-bold mt-1">{advance.advance_number}</div>
                <div className="text-xs text-slate-600">Date: {formatDate(advance.advance_date)}</div>
                <div className="mt-1 inline-block">
                  <StatusBadge
                    status={advance.status}
                    variant={
                      advance.status === "SETTLED"
                        ? "completed"
                        : advance.status === "VOIDED"
                        ? "danger"
                        : advance.status === "OPEN"
                        ? "pending"
                        : "in_progress"
                    }
                  />
                </div>
              </div>
            </div>

            <div className="meta-grid grid grid-cols-2 sm:grid-cols-3 gap-3 p-3.5 rounded-lg bg-slate-50 border border-slate-200 mb-4 text-xs">
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Vehicle No.</div>
                <div className="meta-val font-mono font-bold">{advance.vehicle_number}</div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">HC No. / LR No.</div>
                <div className="meta-val font-mono">
                  {advance.hc_number || "—"} {advance.lr_number ? `/ ${advance.lr_number}` : ""}
                </div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Transaction Type</div>
                <div className="meta-val">{advance.transaction_type.replaceAll("_", " ")}</div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Driver</div>
                <div className="meta-val">{advance.driver_name || advance.driver_account_name || "—"}</div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Vendor (Debit)</div>
                <div className="meta-val">{advance.vendor_name || "—"}</div>
              </div>
              <div>
                <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Payment / Instrument</div>
                <div className="meta-val font-mono">
                  {advance.payment_mode}
                  {advance.instrument_type ? ` (${advance.instrument_type}${advance.instrument_number ? `: ${advance.instrument_number}` : ""})` : ""}
                </div>
              </div>
              {advance.employee_name && (
                <div>
                  <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Staff Imprest</div>
                  <div className="meta-val">{advance.employee_name}</div>
                </div>
              )}
              {advance.voucher_number && (
                <div>
                  <div className="meta-label text-[10px] font-bold uppercase text-slate-500">Ledger Voucher #</div>
                  <div className="meta-val font-mono">{advance.voucher_number}</div>
                </div>
              )}
            </div>

            {advance.lines && advance.lines.length > 0 && (
              <table className="w-full border-collapse border border-slate-300 text-xs mb-4">
                <thead>
                  <tr className="bg-slate-100">
                    <th className="border border-slate-300 px-3 py-2 text-left">Account Ledger</th>
                    <th className="border border-slate-300 px-3 py-2 text-left">Ref No.</th>
                    <th className="border border-slate-300 px-3 py-2 text-center w-16">Dr/Cr</th>
                    <th className="border border-slate-300 px-3 py-2 text-right w-32">Debit (₹)</th>
                    <th className="border border-slate-300 px-3 py-2 text-right w-32">Credit (₹)</th>
                  </tr>
                </thead>
                <tbody>
                  {advance.lines.map((ln, idx) => (
                    <tr key={idx}>
                      <td className="border border-slate-300 px-3 py-2 font-medium">
                        {ln.account_name || `Account #${ln.account_id}`}
                      </td>
                      <td className="border border-slate-300 px-3 py-2 font-mono">{ln.ref_no || "—"}</td>
                      <td className="border border-slate-300 px-3 py-2 text-center font-bold">{ln.dr_cr}</td>
                      <td className="border border-slate-300 px-3 py-2 text-right font-mono">
                        {ln.dr_cr === "DR" ? formatCurrency(ln.amount) : "—"}
                      </td>
                      <td className="border border-slate-300 px-3 py-2 text-right font-mono">
                        {ln.dr_cr === "CR" ? formatCurrency(ln.amount) : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            <div className="totals flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-t border-slate-300 pt-3 text-xs">
              <div>
                <span className="text-slate-500 font-semibold">Amount in Words: </span>
                <span className="font-bold text-slate-900">{numberToIndianWords(advAmt)}</span>
                {advance.remarks && (
                  <div className="text-slate-600 mt-1">
                    <span className="font-semibold">Remarks:</span> {advance.remarks}
                  </div>
                )}
              </div>
              <div className="flex items-center gap-5 font-mono">
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Advance</div>
                  <div className="text-sm font-bold">{formatCurrency(advAmt)}</div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Settled</div>
                  <div className="text-sm font-bold text-emerald-700">{formatCurrency(settledAmt)}</div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Balance Due</div>
                  <div className="text-sm font-bold text-amber-700">{formatCurrency(dueAmt)}</div>
                </div>
              </div>
            </div>

            <div className="sigs grid grid-cols-3 gap-8 mt-12 pt-4 text-center text-xs">
              <div className="sig-line border-t border-slate-400 pt-2 font-semibold text-slate-700">Prepared By</div>
              <div className="sig-line border-t border-slate-400 pt-2 font-semibold text-slate-700">Driver / Receiver Signature</div>
              <div className="sig-line border-t border-slate-400 pt-2 font-semibold text-slate-700">Authorised Signatory</div>
            </div>
          </div>
        </div>
      </div>
    </div>,
    document.body
  );
}
