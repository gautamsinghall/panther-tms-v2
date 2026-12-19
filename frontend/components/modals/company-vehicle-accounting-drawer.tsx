"use client";

import React, { useEffect, useState } from "react";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { Button } from "@/components/ui/button";
import { apiClient } from "@/lib/api-client";
import { useActiveFinancialYear } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatDate } from "@/lib/utils";
import { Landmark, IndianRupee, ShieldCheck, Wrench, TrendingDown, CheckCircle2 } from "lucide-react";

interface VehicleAccountingSummary {
  company_vehicle_id: number;
  vehicle_number: string;
  asset_account_id?: number | null;
  asset_gross_cost: number;
  accumulated_depreciation: number;
  net_book_value: number;
  loan_outstanding: number;
  purchase_payable_outstanding: number;
  total_interest_paid: number;
  total_insurance_cost: number;
  total_repair_cost: number;
  vouchers: {
    id: number;
    voucher_number: string;
    voucher_date: string;
    voucher_type: string;
    total_amount: number;
    narration?: string | null;
  }[];
}

interface Props {
  isOpen: boolean;
  onClose: () => void;
  vehicleId: number | null;
  vehicleNumber: string;
}

const ENTRY_TYPES = [
  { value: "VEHICLE_PURCHASE", label: "Vehicle Purchase (Asset Capitalization)" },
  { value: "PURCHASE_PAYABLE_PAYMENT", label: "Vehicle Purchase Payable Settlement" },
  { value: "VEHICLE_LOAN_RECEIPT", label: "Vehicle Loan Disbursement" },
  { value: "LOAN_EMI_REPAYMENT", label: "Loan EMI Repayment (Principal + Interest)" },
  { value: "VEHICLE_DEPRECIATION", label: "Depreciation Entry" },
  { value: "VEHICLE_INSURANCE", label: "Vehicle Insurance Expense" },
  { value: "VEHICLE_REPAIR", label: "Vehicle Repairs & Maintenance" },
];

export function CompanyVehicleAccountingDrawer({ isOpen, onClose, vehicleId, vehicleNumber }: Props) {
  const [activeFy] = useActiveFinancialYear();
  const [summary, setSummary] = useState<VehicleAccountingSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [bankAccounts, setBankAccounts] = useState<{ id: number; bank_name?: string; name?: string }[]>([]);

  const [entryType, setEntryType] = useState("VEHICLE_PURCHASE");
  const [voucherDate, setVoucherDate] = useState(() => new Date().toISOString().split("T")[0]);
  const [totalAmount, setTotalAmount] = useState("");
  const [principalAmount, setPrincipalAmount] = useState("");
  const [interestAmount, setInterestAmount] = useState("");
  const [paymentMode, setPaymentMode] = useState("PAYABLE");
  const [bankAccountId, setBankAccountId] = useState("");
  const [referenceNo, setReferenceNo] = useState("");
  const [narration, setNarration] = useState("");

  const loadSummary = async () => {
    if (!vehicleId) return;
    setLoading(true);
    try {
      const [sumRes, banksRes] = await Promise.all([
        apiClient<VehicleAccountingSummary>(
          `/api/v1/fleet/company-vehicles/${vehicleId}/accounting?financial_year=${encodeURIComponent(activeFy)}`,
          { skipCache: true }
        ),
        apiClient<any[]>("/api/v1/accounts/bank-accounts").catch(() => []),
      ]);
      setSummary(sumRes);
      setBankAccounts(Array.isArray(banksRes) ? banksRes : []);
    } catch (err: any) {
      toast.error(err.message || "Failed to load vehicle asset & loan summary.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen && vehicleId) {
      loadSummary();
    }
  }, [isOpen, vehicleId, activeFy]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!vehicleId) return;
    setSubmitting(true);
    try {
      const amt = parseFloat(totalAmount || "0");
      const prin = parseFloat(principalAmount || "0");
      const intr = parseFloat(interestAmount || "0");
      await apiClient.post(`/api/v1/fleet/company-vehicles/${vehicleId}/accounting`, {
        entry_type: entryType,
        voucher_date: voucherDate,
        financial_year: activeFy,
        total_amount: entryType === "LOAN_EMI_REPAYMENT" ? prin + intr : amt,
        payable_amount: entryType === "VEHICLE_PURCHASE" && paymentMode === "PAYABLE" ? amt : 0,
        down_payment_amount: entryType === "VEHICLE_PURCHASE" && paymentMode !== "PAYABLE" ? amt : 0,
        principal_amount: entryType === "LOAN_EMI_REPAYMENT" ? prin : 0,
        interest_amount: entryType === "LOAN_EMI_REPAYMENT" ? intr : 0,
        payment_mode: paymentMode,
        company_bank_account_id: bankAccountId ? parseInt(bankAccountId, 10) : null,
        reference_number: referenceNo.trim() || null,
        narration: narration.trim() || null,
      });
      toast.success("Vehicle accounting voucher posted successfully.");
      setTotalAmount("");
      setPrincipalAmount("");
      setInterestAmount("");
      setReferenceNo("");
      setNarration("");
      await loadSummary();
    } catch (err: any) {
      toast.error(err.message || "Failed to post vehicle accounting voucher.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <EntityDrawer
      isOpen={isOpen}
      onClose={onClose}
      title={`Asset, Loan & Ownership Accounting — ${vehicleNumber}`}
      subtitle={`Dedicated truck ledgers & double-entry vouchers (FY ${activeFy})`}
      width="xl"
    >
      <div className="space-y-5 p-1">
        {loading && !summary ? (
          <div className="p-6 text-center text-sm text-slate-500">Loading vehicle ledgers...</div>
        ) : summary ? (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
                <span className="text-[11px] font-semibold text-slate-500 block">Gross Asset Value</span>
                <span className="text-base font-bold text-slate-900">
                  ₹{Number(summary.asset_gross_cost || 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                </span>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
                <span className="text-[11px] font-semibold text-slate-500 block">Net Book Value</span>
                <span className="text-base font-bold text-indigo-700">
                  ₹{Number(summary.net_book_value || 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                </span>
                <span className="text-[10px] text-slate-400 block">
                  Accum. Dep: ₹{Number(summary.accumulated_depreciation || 0).toLocaleString("en-IN")}
                </span>
              </div>
              <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3">
                <span className="text-[11px] font-semibold text-amber-700 block">Purchase Payable</span>
                <span className="text-base font-bold text-amber-900">
                  ₹{Number(summary.purchase_payable_outstanding || 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                </span>
              </div>
              <div className="rounded-xl border border-rose-200 bg-rose-50/70 p-3">
                <span className="text-[11px] font-semibold text-rose-700 block">Loan Outstanding</span>
                <span className="text-base font-bold text-rose-900">
                  ₹{Number(summary.loan_outstanding || 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
              <div className="rounded-lg border border-slate-200 p-2.5 flex items-center gap-2">
                <Landmark className="w-4 h-4 text-slate-500" />
                <div>
                  <div className="text-slate-400">Loan Interest</div>
                  <div className="font-semibold">₹{Number(summary.total_interest_paid || 0).toLocaleString("en-IN")}</div>
                </div>
              </div>
              <div className="rounded-lg border border-slate-200 p-2.5 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-slate-500" />
                <div>
                  <div className="text-slate-400">Insurance Cost</div>
                  <div className="font-semibold">₹{Number(summary.total_insurance_cost || 0).toLocaleString("en-IN")}</div>
                </div>
              </div>
              <div className="rounded-lg border border-slate-200 p-2.5 flex items-center gap-2">
                <Wrench className="w-4 h-4 text-slate-500" />
                <div>
                  <div className="text-slate-400">Workshop Repair</div>
                  <div className="font-semibold">₹{Number(summary.total_repair_cost || 0).toLocaleString("en-IN")}</div>
                </div>
              </div>
            </div>
          </>
        ) : null}

        <form onSubmit={handleSubmit} className="rounded-2xl border border-slate-200 bg-white p-4 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-2">
            <h4 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <IndianRupee className="w-4 h-4 text-indigo-600" />
              Post Double-Entry Truck Voucher
            </h4>
            <span className="text-[11px] text-slate-500">Purchase/Loan/Dep do not duplicate trip expenses</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Accounting Entry Type</label>
              <select
                value={entryType}
                onChange={(e) => {
                  const val = e.target.value;
                  setEntryType(val);
                  if (val === "PURCHASE_PAYABLE_PAYMENT" || val === "LOAN_EMI_REPAYMENT" || val === "VEHICLE_INSURANCE" || val === "VEHICLE_REPAIR") {
                    setPaymentMode("BANK");
                  } else if (val === "VEHICLE_PURCHASE") {
                    setPaymentMode("PAYABLE");
                  }
                }}
                className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs font-medium bg-white"
              >
                {ENTRY_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>{t.label}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Voucher Date</label>
              <input
                type="date"
                required
                value={voucherDate}
                onChange={(e) => setVoucherDate(e.target.value)}
                className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs"
              />
            </div>

            {entryType === "LOAN_EMI_REPAYMENT" ? (
              <>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Loan Principal Component (₹)</label>
                  <input
                    type="number"
                    min="0"
                    step="0.01"
                    required
                    value={principalAmount}
                    onChange={(e) => setPrincipalAmount(e.target.value)}
                    placeholder="e.g. 42000"
                    className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Loan Interest Expense (₹)</label>
                  <input
                    type="number"
                    min="0"
                    step="0.01"
                    required
                    value={interestAmount}
                    onChange={(e) => setInterestAmount(e.target.value)}
                    placeholder="e.g. 8500"
                    className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs"
                  />
                </div>
              </>
            ) : (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Amount (₹)</label>
                <input
                  type="number"
                  min="0.01"
                  step="0.01"
                  required
                  value={totalAmount}
                  onChange={(e) => setTotalAmount(e.target.value)}
                  placeholder="Enter amount in INR"
                  className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs"
                />
              </div>
            )}

            {entryType !== "VEHICLE_DEPRECIATION" && (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Settlement / Account Mode</label>
                <select
                  value={paymentMode}
                  onChange={(e) => setPaymentMode(e.target.value)}
                  className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs bg-white"
                >
                  {(entryType === "VEHICLE_PURCHASE" || entryType === "VEHICLE_LOAN_RECEIPT" || entryType === "VEHICLE_INSURANCE" || entryType === "VEHICLE_REPAIR") && (
                    <option value="PAYABLE">Purchase Payable Ledger</option>
                  )}
                  <option value="BANK">Bank Transfer / Cheque / NEFT</option>
                  <option value="CASH">Cash</option>
                </select>
              </div>
            )}

            {paymentMode === "BANK" && bankAccounts.length > 0 && (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Bank Account</label>
                <select
                  value={bankAccountId}
                  onChange={(e) => setBankAccountId(e.target.value)}
                  className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs bg-white"
                >
                  <option value="">Default Bank Ledger</option>
                  {bankAccounts.map((b) => (
                    <option key={b.id} value={String(b.id)}>{b.bank_name || b.name}</option>
                  ))}
                </select>
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Reference / Policy / Invoice No.</label>
              <input
                type="text"
                value={referenceNo}
                onChange={(e) => setReferenceNo(e.target.value)}
                placeholder="Dealer Inv / Policy No / UTR"
                className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Narration</label>
              <input
                type="text"
                value={narration}
                onChange={(e) => setNarration(e.target.value)}
                placeholder="Optional accounting remarks"
                className="w-full h-9 px-3 rounded-lg border border-slate-200 text-xs"
              />
            </div>
          </div>

          <div className="flex justify-end">
            <Button type="submit" disabled={submitting} size="sm" className="gap-1.5">
              <CheckCircle2 className="w-4 h-4" />
              {submitting ? "Posting Voucher..." : "Post Truck Voucher"}
            </Button>
          </div>
        </form>

        {summary && summary.vouchers.length > 0 && (
          <div className="rounded-xl border border-slate-200 overflow-hidden">
            <div className="bg-slate-50 px-3 py-2 text-xs font-bold text-slate-700 border-b border-slate-200">
              Recent Truck Ownership & Financing Vouchers
            </div>
            <div className="divide-y divide-slate-100 max-h-56 overflow-y-auto">
              {summary.vouchers.map((v) => (
                <div key={v.id} className="px-3 py-2 text-xs flex items-center justify-between gap-2">
                  <div>
                    <div className="font-semibold text-slate-800">{v.voucher_number} · <span className="text-indigo-700">{v.voucher_type}</span></div>
                    <div className="text-[11px] text-slate-500">{formatDate(v.voucher_date)} — {v.narration || "—"}</div>
                  </div>
                  <div className="font-mono font-bold text-slate-900">
                    ₹{Number(v.total_amount || 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </EntityDrawer>
  );
}
