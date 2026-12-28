"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  Banknote,
  CheckCircle2,
  Clock,
  Download,
  ExternalLink,
  ShieldAlert,
  Wallet,
  XCircle,
} from "lucide-react";

function toPlainError(err: any, fallback: string): string {
  const msg = String(err?.message || "").trim();
  if (!msg || (err?.status && err.status >= 500)) return fallback;
  const low = msg.toLowerCase();
  if (low.includes("traceback") || low.includes("keyword argument") || low.includes("sqlalchemy") || low.includes("psycopg")) {
    return fallback;
  }
  return msg;
}
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { apiClient, getApiBaseUrl } from "@/lib/api-client";
import { getStoredAuth } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatCurrency, formatDate } from "@/lib/utils";
import type { FastagReimbursementClaim, FastagReportsOverview } from "@/types/fastag-import";

interface ReportsPanelProps {
  activeSection: "reimbursements" | "suspense" | "reports";
  overview: FastagReportsOverview | null;
  claims: FastagReimbursementClaim[];
  bankAccounts: Array<{ id: number; bank_name: string; account_number?: string }>;
  employees: Array<{ id: number; name: string }>;
  drivers: Array<{ id: number; name: string }>;
  onRefresh: () => Promise<void>;
}

export function FastagImportReportsPanel({
  activeSection,
  overview,
  claims,
  bankAccounts,
  employees,
  drivers,
  onRefresh,
}: ReportsPanelProps) {
  const [repayClaim, setRepayClaim] = useState<FastagReimbursementClaim | null>(null);
  const [repayMode, setRepayMode] = useState<"BANK" | "CASH">("BANK");
  const [repayBankId, setRepayBankId] = useState<string>("");
  const [repayDate, setRepayDate] = useState<string>(new Date().toISOString().slice(0, 10));
  const [repayRef, setRepayRef] = useState<string>("");

  const [suspenseRowId, setSuspenseRowId] = useState<number | null>(null);
  const [suspSource, setSuspSource] = useState<string>("COMPANY_BANK");
  const [suspBankId, setSuspBankId] = useState<string>("");
  const [suspEmpId, setSuspEmpId] = useState<string>("");
  const [suspDrvId, setSuspDrvId] = useState<string>("");
  const [isBusy, setIsBusy] = useState(false);

  const handleExportSection = async (section: string) => {
    try {
      const auth = getStoredAuth();
      const url = `${getApiBaseUrl()}/api/v1/fleet/fastag-import/reports/export?section=${encodeURIComponent(section)}`;
      const res = await fetch(url, {
        headers: {
          ...(auth?.accessToken ? { Authorization: `Bearer ${auth.accessToken}` } : {}),
          ...(auth?.tenantId ? { "X-Tenant-ID": auth.tenantId } : {}),
          ...(auth?.activeOffice?.id ? { "X-Office-ID": String(auth.activeOffice.id) } : {}),
        },
      });
      if (!res.ok) throw new Error("Export failed");
      const blob = await res.blob();
      const dl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = dl;
      a.download = `fastag_${section}.csv`;
      a.click();
      URL.revokeObjectURL(dl);
    } catch {
      toast.error("Could not download CSV report.");
    }
  };

  const handleApproveClaim = async (claimId: number) => {
    setIsBusy(true);
    try {
      await apiClient(`/api/v1/fleet/fastag-import/reimbursements/${claimId}/approve`, { method: "POST" });
      toast.success("Claim approved for payout.");
      await onRefresh();
    } catch (e: any) {
      toast.error(toPlainError(e, "Approval could not be completed."));
    } finally {
      setIsBusy(false);
    }
  };

  const handleRejectClaim = async (claimId: number) => {
    const reason = window.prompt("Enter reason for rejecting this claim:");
    if (!reason || reason.trim().length < 3) return;
    setIsBusy(true);
    try {
      await apiClient(`/api/v1/fleet/fastag-import/reimbursements/${claimId}/reject`, {
        method: "POST",
        body: JSON.stringify({ reason }),
      });
      toast.success("Claim rejected.");
      await onRefresh();
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not reject claim."));
    } finally {
      setIsBusy(false);
    }
  };

  const handleRepaySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!repayClaim) return;
    setIsBusy(true);
    try {
      await apiClient(`/api/v1/fleet/fastag-import/reimbursements/${repayClaim.id}/repay`, {
        method: "POST",
        body: JSON.stringify({
          payment_date: repayDate,
          payment_mode: repayMode,
          company_bank_account_id: repayMode === "BANK" && repayBankId ? Number(repayBankId) : null,
          reference_number: repayRef || undefined,
        }),
      });
      toast.success("Repayment voucher created and payable settled.");
      setRepayClaim(null);
      await onRefresh();
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not record repayment."));
    } finally {
      setIsBusy(false);
    }
  };

  const handleResolveSuspense = async () => {
    if (!suspenseRowId) return;
    setIsBusy(true);
    try {
      await apiClient(`/api/v1/fleet/fastag-import/rows/${suspenseRowId}/resolve-suspense`, {
        method: "POST",
        body: JSON.stringify({
          recharge_source: suspSource,
          company_bank_account_id: suspBankId ? Number(suspBankId) : null,
          employee_id: suspEmpId ? Number(suspEmpId) : null,
          driver_id: suspDrvId ? Number(suspDrvId) : null,
          save_payer_alias: true,
        }),
      });
      toast.success("Suspense entry cleared with proper accounting voucher.");
      setSuspenseRowId(null);
      await onRefresh();
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not clear suspense row."));
    } finally {
      setIsBusy(false);
    }
  };

  if (activeSection === "reimbursements") {
    return (
      <div className="space-y-6">
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div>
              <h3 className="text-base font-semibold text-slate-900 dark:text-white">
                Employee &amp; Driver Reimbursements (Maker-Checker)
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Every claim links directly to a verified statement recharge row. Submitters cannot approve their own claim.
              </p>
            </div>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("pending_reimbursements")}>
              <Download className="w-3.5 h-3.5 mr-1.5" /> Export Pending CSV
            </Button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-[#303036] text-left text-slate-500 uppercase">
                  <th className="py-2.5 px-3">Claim #</th>
                  <th className="py-2.5 px-3">Date &amp; Age</th>
                  <th className="py-2.5 px-3">Claimant</th>
                  <th className="py-2.5 px-3">Statement Ref</th>
                  <th className="py-2.5 px-3 text-right">Recharge</th>
                  <th className="py-2.5 px-3 text-right">From Imprest</th>
                  <th className="py-2.5 px-3 text-right">Payable</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {claims.length === 0 && (
                  <tr>
                    <td colSpan={9} className="py-8 text-center text-slate-500">
                      No reimbursement claims recorded yet.
                    </td>
                  </tr>
                )}
                {claims.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50 dark:hover:bg-[#1E1E24]">
                    <td className="py-2.5 px-3 font-medium text-slate-900 dark:text-white">{c.claim_number}</td>
                    <td className="py-2.5 px-3">
                      {formatDate(c.claim_date)} <span className="text-slate-400">({c.age_days}d)</span>
                    </td>
                    <td className="py-2.5 px-3">
                      {c.employee_name || c.driver_name || "-"}
                      <span className="ml-1.5 text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-[#26262C]">
                        {c.claimant_type}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-600 dark:text-slate-300">
                      {c.vehicle_no || "-"} · {c.txn_id || "-"}
                    </td>
                    <td className="py-2.5 px-3 text-right">{formatCurrency(Number(c.recharge_amount))}</td>
                    <td className="py-2.5 px-3 text-right text-slate-500">{formatCurrency(Number(c.imprest_deducted_amount))}</td>
                    <td className="py-2.5 px-3 text-right font-semibold text-indigo-600 dark:text-indigo-400">
                      {formatCurrency(Number(c.payable_amount))}
                    </td>
                    <td className="py-2.5 px-3">
                      <Badge variant={c.status === "PAID" ? "success" : c.status === "APPROVED" ? "primary" : c.status === "REJECTED" ? "danger" : "warning"}>
                        {c.status.replace(/_/g, " ")}
                      </Badge>
                      {c.repayment_voucher_number && (
                        <div className="text-[10px] text-emerald-600 mt-0.5">{c.repayment_voucher_number}</div>
                      )}
                    </td>
                    <td className="py-2.5 px-3 text-right space-x-1.5">
                      {c.status === "PENDING_APPROVAL" && (
                        <>
                          <Button size="sm" variant="outline" disabled={isBusy} onClick={() => handleApproveClaim(c.id)}>
                            <CheckCircle2 className="w-3.5 h-3.5 mr-1 text-emerald-600" /> Approve
                          </Button>
                          <Button size="sm" variant="ghost" disabled={isBusy} onClick={() => handleRejectClaim(c.id)}>
                            <XCircle className="w-3.5 h-3.5 mr-1 text-rose-500" /> Reject
                          </Button>
                        </>
                      )}
                      {c.status === "APPROVED" && (
                        <Button size="sm" disabled={isBusy} onClick={() => { setRepayClaim(c); setRepayBankId(bankAccounts[0] ? String(bankAccounts[0].id) : ""); }}>
                          <Banknote className="w-3.5 h-3.5 mr-1" /> Pay Now
                        </Button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {repayClaim && (
          <form onSubmit={handleRepaySubmit} className="bg-indigo-50/70 dark:bg-indigo-950/20 rounded-2xl border border-indigo-200 dark:border-indigo-900 p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h4 className="font-semibold text-sm text-slate-900 dark:text-white">
                Record Repayment Voucher for {repayClaim.claim_number} ({formatCurrency(Number(repayClaim.payable_amount))})
              </h4>
              <Button type="button" size="sm" variant="ghost" onClick={() => setRepayClaim(null)}>Cancel</Button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
              <div>
                <label className="block text-xs font-medium mb-1">Payment Date</label>
                <Input type="date" value={repayDate} onChange={(e) => setRepayDate(e.target.value)} required />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Paid From</label>
                <select
                  value={repayMode}
                  onChange={(e) => setRepayMode(e.target.value as "BANK" | "CASH")}
                  className="w-full h-9 rounded-lg border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#17171B] px-2.5 text-xs"
                >
                  <option value="BANK">Company Bank</option>
                  <option value="CASH">Company Cash</option>
                </select>
              </div>
              {repayMode === "BANK" && (
                <div>
                  <label className="block text-xs font-medium mb-1">Bank Account</label>
                  {bankAccounts.length > 0 ? (
                    <select
                      value={repayBankId}
                      onChange={(e) => setRepayBankId(e.target.value)}
                      className="w-full h-9 rounded-lg border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#17171B] px-2.5 text-xs"
                      required
                    >
                      <option value="">Select bank account</option>
                      {bankAccounts.map((b) => (
                        <option key={b.id} value={b.id}>{b.bank_name} ({b.account_number || b.id})</option>
                      ))}
                    </select>
                  ) : (
                    <div className="h-9 flex items-center justify-between gap-2 rounded-lg border border-amber-300 bg-amber-50 dark:bg-amber-950/30 px-2.5 text-[11px] text-amber-800 dark:text-amber-200">
                      <span>No bank account found.</span>
                      <Link href="/accounts/bank-accounts" className="font-semibold text-indigo-600 dark:text-indigo-400 underline shrink-0">
                        Create Bank Account →
                      </Link>
                    </div>
                  )}
                </div>
              )}
              <div>
                <label className="block text-xs font-medium mb-1">Payment Reference / UTR</label>
                <Input value={repayRef} onChange={(e) => setRepayRef(e.target.value)} placeholder="UTR / Cheque / Cash Voucher #" />
              </div>
            </div>
            <div className="flex justify-end">
              <Button type="submit" disabled={isBusy}>Post Payment Voucher</Button>
            </div>
          </form>
        )}
      </div>
    );
  }

  if (activeSection === "suspense") {
    const suspenseList = overview?.suspense_aging || [];
    const unassignedList = overview?.unassigned_tolls || [];
    const skippedList = overview?.skipped_rows || [];

    return (
      <div className="space-y-6">
        {/* Suspense Aging Report */}
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-base font-semibold text-slate-900 dark:text-white flex items-center gap-2">
                <Clock className="w-4 h-4 text-amber-500" />
                Recharge Suspense Aging ({suspenseList.length})
              </h3>
              <p className="text-xs text-slate-500">
                Recharges parked under &quot;I don&apos;t know / Decide later&quot;. Identify who paid to clear Suspense automatically.
              </p>
            </div>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("suspense_aging")}>
              <Download className="w-3.5 h-3.5 mr-1.5" /> Export CSV
            </Button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-[#303036] text-left text-slate-500 uppercase">
                  <th className="py-2 px-3">Date &amp; Age</th>
                  <th className="py-2 px-3">Vehicle</th>
                  <th className="py-2 px-3">Description / Reference</th>
                  <th className="py-2 px-3 text-right">Amount</th>
                  <th className="py-2 px-3">Voucher</th>
                  <th className="py-2 px-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {suspenseList.length === 0 && (
                  <tr><td colSpan={6} className="py-6 text-center text-slate-500">No open recharge suspense entries.</td></tr>
                )}
                {suspenseList.map((s) => (
                  <tr key={s.row_id}>
                    <td className="py-2 px-3">{formatDate(s.txn_date)} · <Badge variant="warning">{s.age_bucket}</Badge></td>
                    <td className="py-2 px-3 font-medium">{s.vehicle_number}</td>
                    <td className="py-2 px-3">{s.description || s.txn_id || "-"}</td>
                    <td className="py-2 px-3 text-right font-semibold">{formatCurrency(Number(s.amount))}</td>
                    <td className="py-2 px-3 text-slate-500">{s.voucher_number || "-"}</td>
                    <td className="py-2 px-3 text-right">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => {
                          setSuspenseRowId(s.row_id);
                          setSuspSource("COMPANY_BANK");
                          setSuspBankId(bankAccounts[0] ? String(bankAccounts[0].id) : "");
                        }}
                      >
                        Identify Source
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {suspenseRowId && (
            <div className="mt-4 p-4 rounded-xl border border-amber-300 bg-amber-50/70 dark:bg-amber-950/20 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold">Identify Recharge Source (clears Suspense without editing original voucher)</span>
                <Button size="sm" variant="ghost" onClick={() => setSuspenseRowId(null)}>Close</Button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <select
                  value={suspSource}
                  onChange={(e) => {
                    const next = e.target.value;
                    setSuspSource(next);
                    if (next === "COMPANY_BANK" && !suspBankId && bankAccounts[0]) {
                      setSuspBankId(String(bankAccounts[0].id));
                    }
                  }}
                  className="h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]"
                >
                  <option value="COMPANY_BANK">Company Bank</option>
                  <option value="COMPANY_CASH">Company Cash</option>
                  <option value="EMPLOYEE_IMPREST">Employee (Imprest / Payable)</option>
                  <option value="EMPLOYEE_OWN_POCKET">Employee Own Pocket</option>
                  <option value="DRIVER_ADVANCE">Driver (Trip Advance / Payable)</option>
                  <option value="DRIVER_OWN_POCKET">Driver Own Pocket</option>
                </select>
                {suspSource === "COMPANY_BANK" && (
                  bankAccounts.length > 0 ? (
                    <select value={suspBankId} onChange={(e) => setSuspBankId(e.target.value)} className="h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]">
                      <option value="">Select Bank Account</option>
                      {bankAccounts.map((b) => <option key={b.id} value={b.id}>{b.bank_name}</option>)}
                    </select>
                  ) : (
                    <div className="h-9 flex items-center justify-between gap-2 rounded-lg border border-amber-300 bg-white dark:bg-[#17171B] px-2.5 text-[11px] text-amber-800 dark:text-amber-200">
                      <span>No bank account configured.</span>
                      <Link href="/accounts/bank-accounts" className="font-semibold text-indigo-600 dark:text-indigo-400 underline shrink-0">
                        Create Bank Account →
                      </Link>
                    </div>
                  )
                )}
                {(suspSource === "EMPLOYEE_IMPREST" || suspSource === "EMPLOYEE_OWN_POCKET") && (
                  <select value={suspEmpId} onChange={(e) => setSuspEmpId(e.target.value)} className="h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]">
                    <option value="">Select Employee</option>
                    {employees.map((emp) => <option key={emp.id} value={emp.id}>{emp.name}</option>)}
                  </select>
                )}
                {(suspSource === "DRIVER_ADVANCE" || suspSource === "DRIVER_OWN_POCKET") && (
                  <select value={suspDrvId} onChange={(e) => setSuspDrvId(e.target.value)} className="h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]">
                    <option value="">Select Driver</option>
                    {drivers.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
                  </select>
                )}
                <Button size="sm" disabled={isBusy} onClick={handleResolveSuspense}>Post Clearing Entry</Button>
              </div>
            </div>
          )}
        </div>

        {/* Unassigned Tolls Report */}
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-base font-semibold text-slate-900 dark:text-white">
              Unassigned Tolls — Posted to Vehicle Ledger ({unassignedList.length})
            </h3>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("unassigned_tolls")}>
              <Download className="w-3.5 h-3.5 mr-1.5" /> Export CSV
            </Button>
          </div>
          <div className="overflow-x-auto max-h-72">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-[#303036] text-left text-slate-500 uppercase">
                  <th className="py-2 px-3">Date</th>
                  <th className="py-2 px-3">Vehicle</th>
                  <th className="py-2 px-3">Toll Plaza</th>
                  <th className="py-2 px-3">Reference</th>
                  <th className="py-2 px-3 text-right">Amount</th>
                  <th className="py-2 px-3">Flags</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {unassignedList.length === 0 && (
                  <tr><td colSpan={6} className="py-6 text-center text-slate-500">All posted tolls are matched to trips.</td></tr>
                )}
                {unassignedList.map((u) => (
                  <tr key={u.row_id}>
                    <td className="py-2 px-3">{formatDate(u.txn_date)}</td>
                    <td className="py-2 px-3 font-medium">{u.vehicle_number}</td>
                    <td className="py-2 px-3">{u.plaza || "-"}</td>
                    <td className="py-2 px-3 text-slate-500">{u.txn_id || u.voucher_number || "-"}</td>
                    <td className="py-2 px-3 text-right font-medium">{formatCurrency(Number(u.amount))}</td>
                    <td className="py-2 px-3">
                      {(u.alert_flags || []).map((f: string) => <Badge key={f} variant="warning" className="mr-1">{f.replace(/_/g, " ")}</Badge>)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Skipped Rows Report */}
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-base font-semibold text-slate-900 dark:text-white">
              Skipped Rows Report ({skippedList.length})
            </h3>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("skipped_rows")}>
              <Download className="w-3.5 h-3.5 mr-1.5" /> Export CSV
            </Button>
          </div>
          <div className="overflow-x-auto max-h-64">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-[#303036] text-left text-slate-500 uppercase">
                  <th className="py-2 px-3">Date</th>
                  <th className="py-2 px-3">Vehicle</th>
                  <th className="py-2 px-3">Plaza</th>
                  <th className="py-2 px-3">Reference</th>
                  <th className="py-2 px-3 text-right">Amount</th>
                  <th className="py-2 px-3">Reason</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {skippedList.length === 0 && (
                  <tr><td colSpan={6} className="py-6 text-center text-slate-500">No skipped rows recorded.</td></tr>
                )}
                {skippedList.map((s) => (
                  <tr key={s.row_id}>
                    <td className="py-2 px-3">{formatDate(s.txn_date)}</td>
                    <td className="py-2 px-3">{s.vehicle_no || "-"}</td>
                    <td className="py-2 px-3">{s.plaza || "-"}</td>
                    <td className="py-2 px-3 text-slate-500">{s.txn_id || "-"}</td>
                    <td className="py-2 px-3 text-right">{formatCurrency(Number(s.amount))}</td>
                    <td className="py-2 px-3 text-amber-600">{s.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  }

  // Wallets & Analytical Reports
  const wallets = overview?.wallets || [];
  const vehTolls = overview?.vehicle_tolls || [];
  const plazaTolls = overview?.plaza_tolls || [];
  const tripTolls = overview?.trip_tolls || [];
  const alerts = overview?.alerts || [];
  const impList = overview?.imprest_balances || [];
  const unmatchedRech = overview?.bank_reconciliation?.unmatched_fastag_recharges || [];
  const unmatchedBank = overview?.bank_reconciliation?.unmatched_bank_fastag_debits || [];

  return (
    <div className="space-y-6">
      {/* Wallet Balances & Statement Reconciliation */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {wallets.map((w) => (
          <div key={w.issuer_account_id} className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-4 space-y-2">
            <div className="flex items-start justify-between">
              <div>
                <div className="text-xs font-medium text-slate-500">{w.issuer_name} · {w.wallet_mode === "PER_VEHICLE" ? "Per-Vehicle Wallets" : "Shared Pool Wallet"}</div>
                <div className="text-sm font-semibold text-slate-900 dark:text-white">{w.account_label}</div>
              </div>
              {w.is_low_balance ? (
                <Badge variant="danger">Low Balance</Badge>
              ) : (
                <Badge variant="success">Healthy</Badge>
              )}
            </div>
            <div className="text-2xl font-bold text-indigo-600 dark:text-indigo-400">
              {formatCurrency(Number(w.ledger_balance))}
            </div>
            <div className="text-xs text-slate-500 flex justify-between">
              <span>Opening: {formatCurrency(Number(w.opening_balance || 0))} {w.opening_balance_type || "DR"}</span>
              <span>Statement Closing: {w.statement_closing_balance !== null && w.statement_closing_balance !== undefined ? formatCurrency(Number(w.statement_closing_balance)) : "Not reported"}</span>
              {w.reconciliation_diff !== null && w.reconciliation_diff !== undefined && (
                <span className={Number(w.reconciliation_diff) === 0 ? "text-emerald-600" : "text-rose-600 font-medium"}>
                  Diff: {formatCurrency(Number(w.reconciliation_diff))}
                </span>
              )}
            </div>
          </div>
        ))}
      </div>

      {wallets.some((w) => w.wallet_mode === "PER_VEHICLE" && (w.vehicle_wallet_balances || []).length > 0) && (
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
              Per-Vehicle FASTag Wallets (Opening + Movement = Current Balance)
            </h3>
            <Link href="/accounts/fastag-ledger" className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline">
              Edit Vehicle Opening Balances in FASTag Ledger <ExternalLink className="w-3 h-3" />
            </Link>
          </div>
          <div className="overflow-x-auto max-h-72">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left text-slate-500 uppercase">
                  <th className="py-2 px-2">Vehicle Wallet</th>
                  <th className="py-2 px-2 text-right">Opening Balance</th>
                  <th className="py-2 px-2 text-right">Net Movement</th>
                  <th className="py-2 px-2 text-right">Current Balance</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {wallets.flatMap((w) => w.vehicle_wallet_balances || []).map((vw) => (
                  <tr key={vw.account_id}>
                    <td className="py-2 px-2 font-medium">{vw.account_name}</td>
                    <td className="py-2 px-2 text-right">{formatCurrency(Number(vw.opening_balance || 0))} {vw.opening_balance_type || "DR"}</td>
                    <td className="py-2 px-2 text-right">{formatCurrency(Number(vw.net_movement || 0))}</td>
                    <td className="py-2 px-2 text-right font-semibold text-indigo-600 dark:text-indigo-400">{formatCurrency(Number(vw.balance))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Vehicle-wise & Plaza-wise Tolls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">Vehicle-Wise Toll &amp; Recharges</h3>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("vehicle_tolls")}>
              <Download className="w-3.5 h-3.5 mr-1" /> CSV
            </Button>
          </div>
          <div className="overflow-x-auto max-h-72">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left text-slate-500 uppercase">
                  <th className="py-2 px-2">Vehicle</th>
                  <th className="py-2 px-2 text-right">Trips/Tolls</th>
                  <th className="py-2 px-2 text-right">Toll Debit</th>
                  <th className="py-2 px-2 text-right">Refund</th>
                  <th className="py-2 px-2 text-right">Net Toll</th>
                  <th className="py-2 px-2 text-right">Recharges</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {vehTolls.map((v) => (
                  <tr key={v.vehicle_number}>
                    <td className="py-2 px-2 font-medium">{v.vehicle_number}</td>
                    <td className="py-2 px-2 text-right">{v.toll_count}</td>
                    <td className="py-2 px-2 text-right">{formatCurrency(Number(v.toll_amount))}</td>
                    <td className="py-2 px-2 text-right text-emerald-600">{formatCurrency(Number(v.refund_amount))}</td>
                    <td className="py-2 px-2 text-right font-semibold">{formatCurrency(Number(v.net_toll_expense))}</td>
                    <td className="py-2 px-2 text-right text-indigo-600">{formatCurrency(Number(v.recharge_amount))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">Plaza-Wise Toll Summary</h3>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("plaza_tolls")}>
              <Download className="w-3.5 h-3.5 mr-1" /> CSV
            </Button>
          </div>
          <div className="overflow-x-auto max-h-72">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left text-slate-500 uppercase">
                  <th className="py-2 px-2">Toll Plaza</th>
                  <th className="py-2 px-2 text-right">Crossings</th>
                  <th className="py-2 px-2 text-right">Total Toll</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {plazaTolls.map((p) => (
                  <tr key={p.plaza}>
                    <td className="py-2 px-2 font-medium">{p.plaza}</td>
                    <td className="py-2 px-2 text-right">{p.count}</td>
                    <td className="py-2 px-2 text-right font-semibold">{formatCurrency(Number(p.amount))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Alerts & Driver Cash Conflicts + Bank Reconciliation + Staff Imprest Balances */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-white flex items-center gap-1.5">
              <ShieldAlert className="w-4 h-4 text-amber-500" /> Compliance &amp; Anomaly Alerts ({alerts.length})
            </h3>
            <Button variant="outline" size="sm" onClick={() => handleExportSection("alerts")}>
              <Download className="w-3.5 h-3.5 mr-1" /> CSV
            </Button>
          </div>
          <div className="space-y-2 max-h-60 overflow-y-auto text-xs">
            {alerts.length === 0 && <p className="text-slate-500 py-4 text-center">No duplicate-plaza, off-route, or cash-toll conflicts detected.</p>}
            {alerts.map((a, i) => (
              <div key={`${a.row_id}-${i}`} className="p-2.5 rounded-lg bg-amber-50/60 dark:bg-amber-950/20 border border-amber-200/70 flex justify-between items-center">
                <div>
                  <span className="font-semibold text-amber-800 dark:text-amber-300">{a.alert_type.replace(/_/g, " ")}</span>
                  <div className="text-slate-600 dark:text-slate-400">{a.vehicle_no} · {a.plaza || "-"} · {formatDate(a.txn_date)}</div>
                </div>
                <span className="font-semibold">{formatCurrency(Number(a.amount))}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-white mb-3 flex items-center gap-1.5">
            <Wallet className="w-4 h-4 text-indigo-500" /> Two-Way Bank Statement Reconciliation &amp; Imprest
          </h3>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 dark:bg-[#1E1E24]">
              <span>FASTag Recharges awaiting Bank debit match</span>
              <span className="font-semibold">{unmatchedRech.length}</span>
            </div>
            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 dark:bg-[#1E1E24]">
              <span>Bank FASTag debits awaiting Statement credit match</span>
              <span className="font-semibold">{unmatchedBank.length}</span>
            </div>
            {impList.length > 0 && (
              <div className="pt-2 border-t border-slate-200 dark:border-[#303036]">
                <div className="font-medium text-slate-700 dark:text-slate-300 mb-1.5">Current Employee Imprest Balances</div>
                <div className="space-y-1 max-h-32 overflow-y-auto">
                  {impList.map((imp) => (
                    <div key={imp.account_id} className="flex justify-between">
                      <span>{imp.employee_name}</span>
                      <span className="font-semibold">{formatCurrency(Number(imp.balance))} Dr</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
