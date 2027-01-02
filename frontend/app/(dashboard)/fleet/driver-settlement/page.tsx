"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Scale, Plus, CheckCircle2, Ban, Banknote, Fuel, ArrowRightLeft, Printer } from "lucide-react";
import { DriverSettlementViewModal } from "@/components/modals/driver-settlement-view-modal";
import {
  TableShell,
  TableToolbar,
  StatusTabs,
  StatusNextCell,
  VehiclePlate,
  IdentityCell,
  MoneyCell,
  PtColumnDef,
} from "@/components/panther-table";
import { toTitleCase, formatPtDate, formatPtMoney } from "@/lib/panther-format";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { Button } from "@/components/ui/button";
import { RowAction, SortDirection } from "@/types/table";
import { apiClient } from "@/lib/api-client";
import { useActiveFinancialYear } from "@/lib/auth";
import { confirmModal, toast } from "@/lib/toast";
import { formatCurrency, formatDate } from "@/lib/utils";

interface DriverSettlementRow {
  id: number;
  settlement_number: string;
  settlement_date: string;
  financial_year?: string;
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
  status: string;
  remarks?: string | null;
}

interface PreviewData {
  driver_id: number;
  driver_name: string;
  own_truck_challan_id?: number | null;
  otc_number?: string | null;
  lr_id?: number | null;
  vehicle_number?: string | null;
  total_advance: number;
  total_driver_expenses: number;
  net_difference: number;
  suggested_additional_payment: number;
  suggested_refund_received: number;
  current_driver_ledger_balance: number;
  current_driver_ledger_balance_type: string;
  advances: any[];
  expenses: any[];
}

export default function DriverSettlementPage() {
  const searchParams = useSearchParams();
  const [activeFy] = useActiveFinancialYear();

  const [settlements, setSettlements] = useState<DriverSettlementRow[]>([]);
  const [drivers, setDrivers] = useState<any[]>([]);
  const [otcs, setOtcs] = useState<any[]>([]);
  const [bankAccounts, setBankAccounts] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");

  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [printingSettlement, setPrintingSettlement] = useState<DriverSettlementRow | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [preview, setPreview] = useState<PreviewData | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);

  const [driverId, setDriverId] = useState("");
  const [otcId, setOtcId] = useState("");
  const [settlementDate, setSettlementDate] = useState(() => new Date().toISOString().split("T")[0]);
  const [additionalPaid, setAdditionalPaid] = useState("0");
  const [refundReceived, setRefundReceived] = useState("0");
  const [paymentMode, setPaymentMode] = useState("CASH");
  const [bankAccountId, setBankAccountId] = useState("");
  const [referenceNo, setReferenceNo] = useState("");
  const [remarks, setRemarks] = useState("");

  const [lookupsFy, setLookupsFy] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setIsLoading(true);
    try {
      const dsRes = await apiClient<DriverSettlementRow[]>(
        `/api/v1/fleet/driver-settlements?financial_year=${encodeURIComponent(activeFy)}`
      );
      setSettlements(Array.isArray(dsRes) ? dsRes : []);
    } catch (err: any) {
      toast.error(err.message || "Failed to load driver settlements.");
    } finally {
      setIsLoading(false);
    }
  }, [activeFy]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Lazy-load drivers/OTCs/bank accounts only when drawer opens or query deep-links trigger it
  useEffect(() => {
    const needsLookups = isDrawerOpen || Boolean(searchParams.get("driver_id") || searchParams.get("otc_id"));
    if (!needsLookups || lookupsFy === activeFy) return;
    setLookupsFy(activeFy);
    Promise.all([
      apiClient<any[]>("/api/v1/transport/drivers").catch(() => []),
      apiClient<any[]>(`/api/v1/transport/own-truck-challans?financial_year=${encodeURIComponent(activeFy)}`).catch(() => []),
      apiClient<any[]>("/api/v1/accounts/bank-accounts").catch(() => []),
    ]).then(([drvRes, otcRes, bankRes]) => {
      setDrivers(Array.isArray(drvRes) ? drvRes : []);
      setOtcs(Array.isArray(otcRes) ? otcRes : []);
      setBankAccounts(Array.isArray(bankRes) ? bankRes : []);
    });
  }, [isDrawerOpen, activeFy, searchParams, lookupsFy]);

  const fetchPreview = useCallback(async (drvId: string, selectedOtcId: string) => {
    if (!drvId) {
      setPreview(null);
      return;
    }
    setPreviewLoading(true);
    try {
      const qs = new URLSearchParams({ driver_id: drvId });
      if (selectedOtcId) qs.set("own_truck_challan_id", selectedOtcId);
      const res = await apiClient<PreviewData>(`/api/v1/fleet/driver-settlements/preview?${qs.toString()}`, { skipCache: true });
      setPreview(res);
      setAdditionalPaid(String(Number(res.suggested_additional_payment || 0)));
      setRefundReceived(String(Number(res.suggested_refund_received || 0)));
    } catch (err: any) {
      toast.error(err.message || "Failed to preview driver ledger balance.");
    } finally {
      setPreviewLoading(false);
    }
  }, []);

  useEffect(() => {
    const paramDriver = searchParams.get("driver_id") || "";
    const paramOtc = searchParams.get("otc_id") || "";
    if (paramDriver || paramOtc) {
      if (paramDriver) setDriverId(paramDriver);
      if (paramOtc) setOtcId(paramOtc);
      setIsDrawerOpen(true);
      if (paramDriver) fetchPreview(paramDriver, paramOtc);
    }
  }, [searchParams, fetchPreview]);

  const handleOtcChange = (val: string) => {
    setOtcId(val);
    const matchedOtc = otcs.find((o) => String(o.id) === val);
    const nextDriverId = matchedOtc?.driver_id ? String(matchedOtc.driver_id) : driverId;
    if (matchedOtc?.driver_id) setDriverId(String(matchedOtc.driver_id));
    fetchPreview(nextDriverId, val);
  };

  const handleDriverChange = (val: string) => {
    setDriverId(val);
    fetchPreview(val, otcId);
  };

  const liveClosingBalance = useMemo(() => {
    if (!preview) return 0;
    const addPay = parseFloat(additionalPaid || "0") || 0;
    const refund = parseFloat(refundReceived || "0") || 0;
    const netDiff = Number(preview.total_driver_expenses || 0) - Number(preview.total_advance || 0);
    return Number((netDiff - addPay + refund).toFixed(2));
  }, [preview, additionalPaid, refundReceived]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!driverId) {
      toast.warning("Select a driver to settle.");
      return;
    }
    setIsSubmitting(true);
    try {
      const payload = {
        settlement_date: settlementDate,
        financial_year: activeFy,
        driver_id: parseInt(driverId, 10),
        own_truck_challan_id: otcId ? parseInt(otcId, 10) : null,
        lr_id: preview?.lr_id || null,
        vehicle_number: preview?.vehicle_number || null,
        additional_payment_amount: parseFloat(additionalPaid || "0") || 0,
        refund_received_amount: parseFloat(refundReceived || "0") || 0,
        payment_mode: paymentMode,
        company_bank_account_id: bankAccountId ? parseInt(bankAccountId, 10) : null,
        reference_number: referenceNo.trim() || null,
        remarks: remarks.trim() || null,
      };
      const created = await apiClient.post<DriverSettlementRow>("/api/v1/fleet/driver-settlements", payload);
      toast.success(`Driver Settlement ${created.settlement_number} posted & driver ledger updated.`);
      setIsDrawerOpen(false);
      setPreview(null);
      setAdditionalPaid("0");
      setRefundReceived("0");
      setReferenceNo("");
      setRemarks("");
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to create driver settlement.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const filtered = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return settlements.filter((s) => {
      if (!q) return true;
      return (
        s.settlement_number.toLowerCase().trim().startsWith((q).trim()) ||
        (s.driver_name || "").toLowerCase().trim().startsWith((q).trim()) ||
        (s.otc_number || "").toLowerCase().trim().startsWith((q).trim()) ||
        (s.vehicle_number || "").toLowerCase().trim().startsWith((q).trim())
      );
    });
  }, [settlements, searchQuery]);

  const kpis = useMemo(() => {
    const posted = settlements.filter((s) => s.status !== "VOIDED");
    const totalAdv = posted.reduce((s, r) => s + Number(r.total_advance || 0), 0);
    const totalExp = posted.reduce((s, r) => s + Number(r.total_driver_expenses || 0), 0);
    const totalPaidOrRecovered = posted.reduce(
      (s, r) => s + Number(r.additional_payment_amount || 0) + Number(r.refund_received_amount || 0),
      0
    );
    return { count: posted.length, totalAdv, totalExp, totalPaidOrRecovered };
  }, [settlements]);

  const [statusFilter, setStatusFilter] = useState("ALL");
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDirection, setSortDirection] = useState<SortDirection>(null);

  const tabFiltered = useMemo(() => {
    if (statusFilter === "ALL") return filtered;
    return filtered.filter((s) => (s.status || "").toUpperCase() === statusFilter);
  }, [filtered, statusFilter]);

  const columns: PtColumnDef<DriverSettlementRow>[] = [
    {
      key: "settlement_number",
      header: "SETTLEMENT & DRIVER",
      sortable: true,
      sticky: "left",
      minWidth: "170px",
      cell: (row) => (
        <IdentityCell
          idText={row.settlement_number}
          primaryName={row.driver_name || `Driver #${row.driver_id}`}
          meta={formatPtDate(row.settlement_date)}
          onIdClick={() => setPrintingSettlement(row)}
        />
      ),
    },
    {
      key: "vehicle_number",
      header: "OTC & TRUCK",
      nowrap: true,
      minWidth: "145px",
      cell: (row) => (
        <VehiclePlate
          vehicleNumber={row.vehicle_number}
          metaText={row.otc_number ? `OTC #${row.otc_number}` : "Open Advances"}
        />
      ),
    },
    {
      key: "total_advance",
      header: "ADVANCE (ATD)",
      sortable: true,
      isNumeric: true,
      align: "right",
      nowrap: true,
      minWidth: "130px",
      cell: (row) => <MoneyCell amount={row.total_advance} />,
    },
    {
      key: "total_driver_expenses",
      header: "EXPENSES",
      sortable: true,
      isNumeric: true,
      align: "right",
      nowrap: true,
      minWidth: "130px",
      cell: (row) => <MoneyCell amount={row.total_driver_expenses} />,
    },
    {
      key: "additional_payment_amount",
      header: "NET PAYOUT / REFUND",
      isNumeric: true,
      align: "right",
      nowrap: true,
      minWidth: "145px",
      cell: (row) => {
        const addPay = Number(row.additional_payment_amount || 0);
        const ref = Number(row.refund_received_amount || 0);
        if (addPay > 0) return <MoneyCell amount={addPay} subLabel="Paid to driver" subTone="amber" />;
        if (ref > 0) return <MoneyCell amount={ref} subLabel="Refund received" subTone="green" />;
        return <MoneyCell amount={0} subLabel="Zero diff" subTone="grey" />;
      },
    },
    {
      key: "status",
      header: "STATUS & NEXT STEP",
      nowrap: true,
      minWidth: "130px",
      cell: (row) => (
        <StatusNextCell
          status={row.status}
          nextLabel="Print"
          nextVariant="view"
          onNext={() => setPrintingSettlement(row)}
        />
      ),
    },
  ];

  const actions: RowAction<DriverSettlementRow>[] = [
    {
      label: "Print Voucher",
      icon: <Printer className="w-3.5 h-3.5 text-indigo-600" />,
      onClick: (row) => setPrintingSettlement(row),
    },
    {
      label: "Void Settlement",
      icon: <Ban className="w-3.5 h-3.5 text-rose-600" />,
      variant: "danger",
      disabled: (row) => row.status === "VOIDED",
      onClick: async (row) => {
        const ok = await confirmModal({
          title: `Void ${row.settlement_number}?`,
          description: "This will reverse the settlement voucher and reopen the linked ATD driver advances.",
          confirmText: "Void Settlement",
          variant: "danger",
        });
        if (!ok) return;
        try {
          await apiClient.post(`/api/v1/fleet/driver-settlements/${row.id}/void`, { reason: "Voided from UI" });
          toast.success(`Settlement ${row.settlement_number} voided.`);
          await loadData();
        } catch (err: any) {
          toast.error(err.message || "Failed to void driver settlement.");
        }
      },
    },
  ];

  return (
    <div className="space-y-6">
      <TableToolbar
        moduleLabel="FLEET & SETTLEMENT"
        title="Driver Settlements"
        recordCount={tabFiltered.length}
        recordLabel={tabFiltered.length === 1 ? "settlement" : "settlements"}
        periodLabel={`FY ${activeFy}`}
        searchValue={searchQuery}
        onSearchChange={(val) => {
          setSearchQuery(val);
          setCurrentPage(1);
        }}
        searchPlaceholder="Search settlement no, driver, OTC no, truck…"
        primaryAction={{
          label: "New Settlement",
          onClick: () => setIsDrawerOpen(true),
        }}
      />

      <StatusTabs
        tabs={[
          { value: "ALL", label: "All Settlements", count: settlements.length, tone: "grey" },
          { value: "POSTED", label: "Settled", count: settlements.filter((s) => s.status !== "VOIDED").length, tone: "green", hideZeroBadge: true },
          { value: "VOIDED", label: "Voided", count: settlements.filter((s) => s.status === "VOIDED").length, tone: "grey", hideZeroBadge: true },
        ]}
        activeValue={statusFilter}
        onChange={(v) => {
          setStatusFilter(v);
          setCurrentPage(1);
        }}
        onRefresh={() => loadData()}
        isRefreshing={isLoading}
        liveText="Live · Updated just now"
      />

      <TableShell
        columns={columns}
        data={tabFiltered}
        actions={actions}
        onRowClick={(row) => setPrintingSettlement(row)}
        isLoading={isLoading}
        hasActiveFilters={Boolean(searchQuery.trim() || statusFilter !== "ALL")}
        onResetFilters={() => {
          setSearchQuery("");
          setStatusFilter("ALL");
          setCurrentPage(1);
        }}
        emptyTitle="No driver settlements found"
        emptyDescription="Post a driver settlement to reconcile ATD advances and driver-paid expenses."
        emptyAction={{
          label: "New Settlement",
          onClick: () => setIsDrawerOpen(true),
        }}
        accountingTotals={
          tabFiltered.length > 0 ? (
            <tr className="pt-grandtotal-row">
              <td colSpan={2} className="px-4 2xl:px-[26px] py-3.5 text-[13px] font-extrabold uppercase tracking-[0.08em] text-[var(--pt-text)]">
                Grand Total ({tabFiltered.length} vouchers)
              </td>
              <td className="px-4 2xl:px-[26px] py-3.5 text-right pt-tabular text-[14px] font-extrabold text-[var(--pt-text)]">
                {formatPtMoney(kpis.totalAdv)}
              </td>
              <td className="px-4 2xl:px-[26px] py-3.5 text-right pt-tabular text-[14px] font-extrabold text-[var(--pt-text)]">
                {formatPtMoney(kpis.totalExp)}
              </td>
              <td className="px-4 2xl:px-[26px] py-3.5 text-right pt-tabular text-[14px] font-extrabold text-[var(--pt-text)]">
                {formatPtMoney(kpis.totalPaidOrRecovered)}
              </td>
              <td />
            </tr>
          ) : undefined
        }
        currentPage={currentPage}
        onPageChange={setCurrentPage}
        pageSize={pageSize}
        onPageSizeChange={(s) => {
          setPageSize(s);
          setCurrentPage(1);
        }}
        sortKey={sortKey}
        sortDirection={sortDirection}
        onSortChange={(k, d) => {
          setSortKey(k);
          setSortDirection(d);
        }}
      />

      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
        title="Post Driver Settlement Voucher"
        subtitle="Automatically fetches open ATD advances & driver-paid trip expenses, posts double-entry accounting, and zeroes the driver balance."
        width="xl"
      >
        <form onSubmit={handleSubmit} className="space-y-4 p-1">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Own Truck Challan (Optional)</label>
              <SearchableSelect
                portal
                value={otcId}
                onChange={(val) => handleOtcChange(String(val))}
                options={[
                  { value: "", label: "— All Open Driver Advances —" },
                  ...otcs.map((o) => ({
                    value: String(o.id),
                    label: `${o.otc_number} · ${o.vehicle_number} (${o.driver_name || "Driver"})`,
                  })),
                ]}
                placeholder="Select OTC..."
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Driver *</label>
              <SearchableSelect
                portal
                value={driverId}
                onChange={(val) => handleDriverChange(String(val))}
                options={drivers.map((d) => ({
                  value: String(d.id),
                  label: `${d.name}${d.phone ? ` (${d.phone})` : ""}`,
                }))}
                placeholder="Select driver..."
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Settlement Date *</label>
              <input
                type="date"
                required
                value={settlementDate}
                onChange={(e) => setSettlementDate(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Payment / Refund Mode</label>
              <select
                value={paymentMode}
                onChange={(e) => setPaymentMode(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs bg-white"
              >
                <option value="CASH">Cash</option>
                <option value="BANK">Bank Transfer / UPI</option>
                <option value="UPI">UPI</option>
              </select>
            </div>
          </div>

          {previewLoading ? (
            <div className="p-4 text-center text-xs text-slate-500">Calculating driver advances & expenses...</div>
          ) : preview ? (
            <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 space-y-3 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <div className="bg-white rounded-lg p-2.5 border border-slate-200">
                  <div className="text-[11px] text-slate-500">Open ATD Advances</div>
                  <div className="font-bold text-slate-900">₹{Number(preview.total_advance).toLocaleString("en-IN")}</div>
                </div>
                <div className="bg-white rounded-lg p-2.5 border border-slate-200">
                  <div className="text-[11px] text-slate-500">Driver-Paid Expenses</div>
                  <div className="font-bold text-indigo-700">₹{Number(preview.total_driver_expenses).toLocaleString("en-IN")}</div>
                </div>
                <div className="bg-white rounded-lg p-2.5 border border-indigo-200">
                  <div className="text-[11px] text-slate-500">Net Difference</div>
                  <div className={`font-bold ${preview.net_difference >= 0 ? "text-rose-700" : "text-emerald-700"}`}>
                    {preview.net_difference >= 0
                      ? `Pay Driver ₹${preview.net_difference.toLocaleString("en-IN")}`
                      : `Recover Refund ₹${Math.abs(preview.net_difference).toLocaleString("en-IN")}`}
                  </div>
                </div>
              </div>
              <div className="text-[11px] text-slate-500">
                Found {preview.advances.length} unsettled advance(s) and {preview.expenses.length} driver-paid expense bill(s). Company-paid items (Petrocard/FASTag) are excluded from driver recovery.
              </div>
            </div>
          ) : null}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Additional Payment to Driver (₹)</label>
              <input
                type="number"
                min="0"
                step="0.01"
                value={additionalPaid}
                onChange={(e) => setAdditionalPaid(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Excess Advance Refund from Driver (₹)</label>
              <input
                type="number"
                min="0"
                step="0.01"
                value={refundReceived}
                onChange={(e) => setRefundReceived(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            {paymentMode === "BANK" && bankAccounts.length > 0 && (
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Bank Account</label>
                <select
                  value={bankAccountId}
                  onChange={(e) => setBankAccountId(e.target.value)}
                  className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs bg-white"
                >
                  <option value="">Default Bank</option>
                  {bankAccounts.map((b) => (
                    <option key={b.id} value={String(b.id)}>{b.bank_name || b.name}</option>
                  ))}
                </select>
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">UTR / Receipt Reference</label>
              <input
                type="text"
                value={referenceNo}
                onChange={(e) => setReferenceNo(e.target.value)}
                placeholder="Optional reference number"
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Remarks</label>
              <input
                type="text"
                value={remarks}
                onChange={(e) => setRemarks(e.target.value)}
                placeholder="Trip settlement notes"
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>
          </div>

          <div className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-2 text-xs flex items-center justify-between">
            <span className="font-semibold text-indigo-900">Resulting Closing Driver Balance:</span>
            <span className="font-mono font-bold text-indigo-900">
              ₹{Math.abs(liveClosingBalance).toLocaleString("en-IN", { minimumFractionDigits: 2 })}{" "}
              {liveClosingBalance === 0 ? "(SETTLED)" : liveClosingBalance > 0 ? "(Payable)" : "(Recoverable)"}
            </span>
          </div>

          <div className="flex justify-end gap-2">
            <Button type="button" variant="outline" onClick={() => setIsDrawerOpen(false)}>Cancel</Button>
            <Button type="submit" disabled={isSubmitting} className="gap-1.5">
              <CheckCircle2 className="w-4 h-4" />
              {isSubmitting ? "Settling..." : "Post Driver Settlement"}
            </Button>
          </div>
        </form>
      </EntityDrawer>

      <DriverSettlementViewModal
        isOpen={Boolean(printingSettlement)}
        settlement={printingSettlement}
        onClose={() => setPrintingSettlement(null)}
      />
    </div>
  );
}
