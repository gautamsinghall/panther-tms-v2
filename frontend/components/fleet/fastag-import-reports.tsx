"use client";

import React from "react";
import {
  Download,
  ShieldAlert,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { getApiBaseUrl } from "@/lib/api-client";
import { getStoredAuth } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatCurrency, formatDate } from "@/lib/utils";
import type { FastagReportsOverview } from "@/types/fastag-import";

interface ReportsPanelProps {
  activeSection: "unassigned" | "reports";
  overview: FastagReportsOverview | null;
}

export function FastagImportReportsPanel({
  activeSection,
  overview,
}: ReportsPanelProps) {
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

  if (activeSection === "unassigned") {
    const unassignedList = overview?.unassigned_tolls || [];
    const skippedList = overview?.skipped_rows || [];

    return (
      <div className="space-y-6">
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

  // Toll & Anomaly Reports (wallet balance / closing diff omitted since Cr. recharges are ignored)
  const vehTolls = overview?.vehicle_tolls || [];
  const plazaTolls = overview?.plaza_tolls || [];
  const alerts = overview?.alerts || [];

  return (
    <div className="space-y-6">
      {/* Vehicle-wise & Plaza-wise Tolls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">Vehicle-Wise Toll Deductions</h3>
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
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {vehTolls.map((v) => (
                  <tr key={v.vehicle_number}>
                    <td className="py-2 px-2 font-medium">{v.vehicle_number}</td>
                    <td className="py-2 px-2 text-right">{v.toll_count}</td>
                    <td className="py-2 px-2 text-right font-semibold">{formatCurrency(Number(v.toll_amount))}</td>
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

      {/* Compliance & Anomaly Alerts */}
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
    </div>
  );
}
