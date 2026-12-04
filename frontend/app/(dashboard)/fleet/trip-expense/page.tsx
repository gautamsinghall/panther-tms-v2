"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  Plus,
  Fuel,
  CreditCard,
  FileSpreadsheet,
  RefreshCw,
  Eye,
  Pencil,
  Ban,
  CheckCircle2,
  Trash2,
  Route,
  AlertTriangle,
  Wallet,
  Calculator,
} from "lucide-react";
import { toast } from "@/lib/toast";
import { PageHeader } from "@/components/ui/page-header";
import { FilterBar } from "@/components/ui/filter-bar";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef, RowAction } from "@/types/table";
import { KpiCard } from "@/components/ui/kpi-card";
import { StatusBadge } from "@/components/ui/badge";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { FormActionBar } from "@/components/ui/form-action-bar";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { TripExpenseViewModal } from "@/components/modals/trip-expense-view-modal";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice } from "@/lib/auth";
import { formatCurrency, formatDate } from "@/lib/utils";
import { TripContextByHC, TripExpenseRecord } from "@/types/fleet-trip";

interface ExpenseLineRow {
  lr_id: string;
  lr_number: string;
  expense_category: string;
  particulars: string;
  advance_amount: string;
  amount_release: string;
  opening_km: string;
  closing_km: string;
  remarks: string;
}

const EXPENSE_CATEGORIES = [
  { value: "DIESEL", label: "Diesel / Fuel" },
  { value: "TOLL", label: "Toll / FASTag" },
  { value: "DRIVER_ALLOWANCE", label: "Driver Allowance / Fooding" },
  { value: "MAINTENANCE", label: "En-Route Repair / Maintenance" },
  { value: "LOADING_UNLOADING", label: "Loading / Unloading / Hamali" },
  { value: "POLICE_RTO", label: "Police / RTO / Border" },
  { value: "MISC", label: "Miscellaneous" },
];

const PAYMENT_MODES = [
  { value: "PETROCARD", label: "Petrocard" },
  { value: "FASTAG", label: "FASTag Wallet" },
  { value: "CASH", label: "Driver Cash" },
  { value: "BANK", label: "Company Bank" },
  { value: "UPI", label: "UPI" },
];

const EMPTY_LINE: ExpenseLineRow = {
  lr_id: "",
  lr_number: "",
  expense_category: "DIESEL",
  particulars: "",
  advance_amount: "",
  amount_release: "",
  opening_km: "",
  closing_km: "",
  remarks: "",
};

export default function TripExpensePage() {
  const [data, setData] = useState<TripExpenseRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);

  // Filters & Tabs
  const [activeTab, setActiveTab] = useState<"ALL" | "SETTLEMENTS" | "FASTAG" | "PENDING">("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("ALL");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");

  // Modals & Drawers
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [entryMode, setEntryMode] = useState<"SETTLEMENT" | "QUICK">("SETTLEMENT");
  const [editingItem, setEditingItem] = useState<TripExpenseRecord | null>(null);
  const [viewItem, setViewItem] = useState<TripExpenseRecord | null>(null);
  const [voidItem, setVoidItem] = useState<TripExpenseRecord | null>(null);
  const [voidReason, setVoidReason] = useState("Cancelled / Incorrect entry");

  // Master Lookups
  const [hcs, setHcs] = useState<any[]>([]);
  const [lrs, setLrs] = useState<any[]>([]);
  const [vendors, setVendors] = useState<any[]>([]);
  const [drivers, setDrivers] = useState<any[]>([]);
  const [vehicles, setVehicles] = useState<any[]>([]);
  const [accounts, setAccounts] = useState<any[]>([]);
  const [nextSeriesNumber, setNextSeriesNumber] = useState("");

  // Selected HC Context (Advances, LRs, FASTag, Odometer)
  const [hcContext, setHcContext] = useState<TripContextByHC | null>(null);
  const [selectedAdvanceIds, setSelectedAdvanceIds] = useState<number[]>([]);
  const [autoSettleAdvances, setAutoSettleAdvances] = useState(true);

  const todayStr = new Date().toISOString().split("T")[0];

  const [formData, setFormData] = useState({
    expense_date: todayStr,
    expense_number: "",
    hire_challan_id: "",
    lr_id: "",
    vendor_id: "",
    vehicle_number: "",
    driver_id: "",
    driver_name: "",
    driver_account_id: "",
    from_date: todayStr,
    to_date: todayStr,
    fastag_amount: "0",
    expense_category: "DIESEL",
    amount: "",
    payment_mode: "PETROCARD",
    receipt_number: "",
    odometer_km: "",
    fuel_liters: "",
    plaza_name: "",
    status: "APPROVED",
    remarks: "",
  });

  const [lines, setLines] = useState<ExpenseLineRow[]>([{ ...EMPTY_LINE }]);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const params = new URLSearchParams();
      if (activeTab === "SETTLEMENTS") params.append("is_settlement", "true");
      else if (activeTab === "FASTAG") params.append("is_fastag", "true");
      else if (activeTab === "PENDING") params.append("is_pending", "true");
      if (categoryFilter !== "ALL") params.append("category", categoryFilter);
      if (fromDate) params.append("from_date", fromDate);
      if (toDate) params.append("to_date", toDate);

      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiClient<TripExpenseRecord[]>(`/api/v1/fleet/trip-expenses${qs}`);
      setData(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error("Failed to load trip expenses:", e);
      toast.error("Failed to load trip expenses.");
    } finally {
      setIsLoading(false);
    }
  }, [activeTab, categoryFilter, fromDate, toDate]);

  const fetchLookups = useCallback(async () => {
    const activeOff = getActiveOffice();
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const [hcRes, lrRes, vendRes, drvRes, cvRes, mvRes, accRes, serRes] = await Promise.all([
      apiClient<any[]>(`/api/v1/transport/hire-challans${officeParam}`).catch(() => []),
      apiClient<any[]>(`/api/v1/transport/lrs${officeParam}`).catch(() => []),
      apiClient<any[]>("/api/v1/general/vendors").catch(() => []),
      apiClient<any[]>("/api/v1/transport/drivers").catch(() => []),
      apiClient<any[]>("/api/v1/transport/company-vehicles").catch(() => []),
      apiClient<any[]>("/api/v1/transport/market-vehicles").catch(() => []),
      apiClient<any[]>("/api/v1/misc/accounts").catch(() => []),
      apiClient<any>(`/api/v1/settings/series/check/TRIP_EXPENSE${officeParam}`).catch(() => null),
    ]);
    setHcs(Array.isArray(hcRes) ? hcRes : []);
    setLrs(Array.isArray(lrRes) ? lrRes : []);
    setVendors(Array.isArray(vendRes) ? vendRes : []);
    setDrivers(Array.isArray(drvRes) ? drvRes : []);
    setVehicles([...(Array.isArray(cvRes) ? cvRes : []), ...(Array.isArray(mvRes) ? mvRes : [])]);
    setAccounts(Array.isArray(accRes) ? accRes : []);
    setNextSeriesNumber(serRes?.next_number_formatted || "");
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    fetchLookups();
  }, [fetchLookups]);

  const resetForm = (mode: "SETTLEMENT" | "QUICK" = "SETTLEMENT") => {
    setEditingItem(null);
    setEntryMode(mode);
    setHcContext(null);
    setSelectedAdvanceIds([]);
    setAutoSettleAdvances(true);
    setFormData({
      expense_date: todayStr,
      expense_number: "",
      hire_challan_id: "",
      lr_id: "",
      vendor_id: "",
      vehicle_number: "",
      driver_id: "",
      driver_name: "",
      driver_account_id: "",
      from_date: todayStr,
      to_date: todayStr,
      fastag_amount: "0",
      expense_category: "DIESEL",
      amount: "",
      payment_mode: "PETROCARD",
      receipt_number: "",
      odometer_km: "",
      fuel_liters: "",
      plaza_name: "",
      status: "APPROVED",
      remarks: "",
    });
    setLines([{ ...EMPTY_LINE }]);
  };

  const refreshNextSeries = useCallback(async () => {
    const activeOff = getActiveOffice();
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const serRes = await apiClient<any>(`/api/v1/settings/series/check/TRIP_EXPENSE${officeParam}`).catch(() => null);
    setNextSeriesNumber(serRes?.next_number_formatted || "");
  }, []);

  const openCreateForm = (mode: "SETTLEMENT" | "QUICK" = "SETTLEMENT") => {
    resetForm(mode);
    refreshNextSeries();
    setIsFormOpen(true);
  };

  const loadHcContext = async (hcIdStr: string, excludeExpenseId?: number, populateLines = true) => {
    if (!hcIdStr) {
      setHcContext(null);
      setSelectedAdvanceIds([]);
      return;
    }
    try {
      const qs = excludeExpenseId ? `?exclude_expense_id=${excludeExpenseId}` : "";
      const ctx = await apiClient<TripContextByHC>(`/api/v1/fleet/trip-context/by-hc/${hcIdStr}${qs}`);
      setHcContext(ctx);
      setSelectedAdvanceIds(ctx.advances.filter((a) => Number(a.balance_due) > 0 || Boolean(excludeExpenseId)).map((a) => a.id));

      setFormData((prev) => ({
        ...prev,
        hire_challan_id: hcIdStr,
        lr_id: ctx.lrs?.[0]?.id ? String(ctx.lrs[0].id) : prev.lr_id,
        vendor_id: ctx.vendor_id ? String(ctx.vendor_id) : prev.vendor_id,
        vehicle_number: ctx.vehicle_number || prev.vehicle_number,
        driver_id: ctx.driver_id ? String(ctx.driver_id) : prev.driver_id,
        driver_name: ctx.driver_name || prev.driver_name,
        driver_account_id: ctx.driver_account_id ? String(ctx.driver_account_id) : prev.driver_account_id,
        from_date: ctx.challan_date || prev.from_date,
        fastag_amount:
          prev.fastag_amount && Number(prev.fastag_amount) > 0
            ? prev.fastag_amount
            : String(ctx.recorded_fastag_toll_amount || 0),
      }));

      if (populateLines) {
        const firstLr = ctx.lrs?.[0];
        setLines([
          {
            lr_id: firstLr ? String(firstLr.id) : "",
            lr_number: firstLr ? firstLr.lr_number : "",
            expense_category: "DIESEL",
            particulars: "Diesel & Route Expense",
            advance_amount: String(ctx.total_advance_amount || 0),
            amount_release: "",
            opening_km: ctx.last_odometer_km ? String(ctx.last_odometer_km) : "",
            closing_km: "",
            remarks: "",
          },
        ]);
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to load Hire Challan context.");
    }
  };

  const openEditForm = async (exp: TripExpenseRecord) => {
    setEditingItem(exp);
    const mode: "SETTLEMENT" | "QUICK" = exp.is_settlement || (exp.lines && exp.lines.length > 0) ? "SETTLEMENT" : "QUICK";
    setEntryMode(mode);
    setFormData({
      expense_date: exp.expense_date,
      expense_number: exp.expense_number,
      hire_challan_id: exp.hire_challan_id ? String(exp.hire_challan_id) : "",
      lr_id: exp.lr_id ? String(exp.lr_id) : "",
      vendor_id: exp.vendor_id ? String(exp.vendor_id) : "",
      vehicle_number: exp.vehicle_number,
      driver_id: exp.driver_id ? String(exp.driver_id) : "",
      driver_name: exp.driver_name || "",
      driver_account_id: exp.driver_account_id ? String(exp.driver_account_id) : "",
      from_date: exp.from_date || exp.expense_date,
      to_date: exp.to_date || exp.expense_date,
      fastag_amount: String(exp.fastag_amount || 0),
      expense_category: exp.expense_category,
      amount: String(exp.amount || 0),
      payment_mode: exp.payment_mode,
      receipt_number: exp.receipt_number || "",
      odometer_km: exp.odometer_km ? String(exp.odometer_km) : "",
      fuel_liters: exp.fuel_liters ? String(exp.fuel_liters) : "",
      plaza_name: exp.plaza_name || "",
      status: exp.status,
      remarks: exp.remarks || "",
    });
    if (exp.lines && exp.lines.length > 0) {
      setLines(
        exp.lines.map((l) => ({
          lr_id: l.lr_id ? String(l.lr_id) : "",
          lr_number: l.lr_number || "",
          expense_category: l.expense_category || "MISC",
          particulars: l.particulars || "",
          advance_amount: String(l.advance_amount || 0),
          amount_release: String(l.expense_amount ?? l.amount_release ?? ""),
          opening_km: l.opening_km != null ? String(l.opening_km) : "",
          closing_km: l.closing_km != null ? String(l.closing_km) : "",
          remarks: l.remarks || "",
        }))
      );
    } else {
      setLines([{ ...EMPTY_LINE }]);
    }
    setIsFormOpen(true);
    if (exp.hire_challan_id) {
      await loadHcContext(String(exp.hire_challan_id), exp.id, false);
    } else {
      setHcContext(null);
    }
  };

  // Live Settlement Calculations
  const calc = useMemo(() => {
    if (entryMode === "QUICK") {
      const amt = parseFloat(formData.amount) || 0;
      const ft = parseFloat(formData.fastag_amount) || 0;
      return {
        advTotal: 0,
        driverExpTotal: amt,
        fastagTotal: ft,
        grandTotal: amt + ft,
        netBalance: amt,
        totalKm: 0,
      };
    }

    const driverExpTotal = lines.reduce((s, l) => s + (parseFloat(l.amount_release) || 0), 0);
    const fastagTotal = parseFloat(formData.fastag_amount) || 0;
    const grandTotal = driverExpTotal + fastagTotal;

    const advFromContext = hcContext
      ? hcContext.advances
          .filter((a) => selectedAdvanceIds.includes(a.id))
          .reduce((s, a) => s + Number(a.advance_amount || 0), 0)
      : 0;
    const advFromLines = lines.reduce((s, l) => s + (parseFloat(l.advance_amount) || 0), 0);
    const advTotal = advFromContext > 0 ? advFromContext : advFromLines;

    let totalKm = 0;
    for (const l of lines) {
      const o = parseInt(l.opening_km, 10);
      const c = parseInt(l.closing_km, 10);
      if (!isNaN(o) && !isNaN(c) && c >= o) {
        totalKm += c - o;
      }
    }

    return {
      advTotal,
      driverExpTotal,
      fastagTotal,
      grandTotal,
      netBalance: driverExpTotal - advTotal,
      totalKm,
    };
  }, [entryMode, formData.amount, formData.fastag_amount, hcContext, lines, selectedAdvanceIds]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.vehicle_number.trim()) {
      toast.error("Vehicle number is required.");
      return;
    }

    if (entryMode === "SETTLEMENT") {
      if (hcContext?.existing_settlement_expense_id && hcContext.existing_settlement_expense_id !== editingItem?.id) {
        toast.error(
          `Hire Challan ${hcContext.challan_number} already has settlement ${hcContext.existing_settlement_expense_number}. Edit that record instead.`
        );
        return;
      }
      for (let i = 0; i < lines.length; i++) {
        const o = parseInt(lines[i].opening_km, 10);
        const c = parseInt(lines[i].closing_km, 10);
        if (!isNaN(o) && !isNaN(c) && c < o) {
          toast.error(`Row ${i + 1}: Closing KM (${c}) cannot be less than Opening KM (${o}).`);
          return;
        }
      }
      if (calc.grandTotal <= 0) {
        toast.error("Enter at least one expense amount or FASTag toll amount.");
        return;
      }
    }

    const payload: any = {
      expense_date: formData.expense_date,
      hire_challan_id: formData.hire_challan_id ? Number(formData.hire_challan_id) : null,
      lr_id: formData.lr_id ? Number(formData.lr_id) : null,
      vendor_id: formData.vendor_id ? Number(formData.vendor_id) : null,
      vehicle_number: formData.vehicle_number.trim().toUpperCase(),
      driver_id: formData.driver_id ? Number(formData.driver_id) : null,
      driver_name: formData.driver_name || null,
      driver_account_id: formData.driver_account_id ? Number(formData.driver_account_id) : null,
      from_date: entryMode === "SETTLEMENT" ? formData.from_date || null : null,
      to_date: entryMode === "SETTLEMENT" ? formData.to_date || null : null,
      expense_category: entryMode === "SETTLEMENT" ? "SETTLEMENT" : formData.expense_category,
      amount: entryMode === "SETTLEMENT" ? calc.grandTotal : parseFloat(formData.amount) || 0,
      payment_mode: entryMode === "SETTLEMENT" ? "DRIVER_SETTLEMENT" : formData.payment_mode,
      fastag_amount: entryMode === "SETTLEMENT" ? calc.fastagTotal : 0,
      total_km: entryMode === "SETTLEMENT" && calc.totalKm > 0 ? calc.totalKm : null,
      receipt_number: formData.receipt_number || null,
      odometer_km: formData.odometer_km ? parseInt(formData.odometer_km, 10) : null,
      fuel_liters: formData.fuel_liters ? parseFloat(formData.fuel_liters) : null,
      plaza_name: formData.plaza_name || null,
      is_settlement: entryMode === "SETTLEMENT",
      status: formData.status,
      remarks: formData.remarks || null,
      auto_settle_advances: entryMode === "SETTLEMENT" ? autoSettleAdvances : false,
      settle_advance_ids: entryMode === "SETTLEMENT" ? selectedAdvanceIds : null,
      lines:
        entryMode === "SETTLEMENT"
          ? lines
              .filter((l) => (parseFloat(l.amount_release) || 0) > 0 || l.particulars || l.lr_id || (l.opening_km && l.closing_km))
              .map((l) => ({
                lr_id: l.lr_id ? Number(l.lr_id) : null,
                lr_number: l.lr_number || null,
                expense_category: l.expense_category || "MISC",
                advance_amount: parseFloat(l.advance_amount) || 0,
                amount_release: parseFloat(l.amount_release) || 0,
                expense_amount: parseFloat(l.amount_release) || 0,
                particulars: l.particulars || null,
                opening_km: l.opening_km ? parseInt(l.opening_km, 10) : null,
                closing_km: l.closing_km ? parseInt(l.closing_km, 10) : null,
                remarks: l.remarks || null,
              }))
          : [],
    };

    if (!editingItem && formData.expense_number.trim()) {
      payload.expense_number = formData.expense_number.trim();
    }

    setIsSaving(true);
    try {
      let saved: TripExpenseRecord;
      if (editingItem) {
        saved = await apiClient<TripExpenseRecord>(`/api/v1/fleet/trip-expenses/${editingItem.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success(`Trip Expense ${saved.expense_number} updated.`);
      } else {
        saved = await apiClient<TripExpenseRecord>("/api/v1/fleet/trip-expenses", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success(`Trip Expense ${saved.expense_number} saved.`);
      }
      setIsFormOpen(false);
      resetForm();
      await Promise.all([fetchData(), refreshNextSeries()]);
      setViewItem(saved);
    } catch (err: any) {
      toast.error(err.message || "Failed to save trip expense.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleApprove = async (row: TripExpenseRecord) => {
    try {
      await apiClient(`/api/v1/fleet/trip-expenses/${row.id}`, {
        method: "PUT",
        body: JSON.stringify({ status: "APPROVED" }),
      });
      toast.success(`Approved ${row.expense_number}.`);
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to approve trip expense.");
    }
  };

  const handleVoid = async () => {
    if (!voidItem) return;
    try {
      await apiClient(`/api/v1/fleet/trip-expenses/${voidItem.id}/void`, {
        method: "POST",
        body: JSON.stringify({ reason: voidReason || "Voided by user" }),
      });
      toast.success(`Voided ${voidItem.expense_number} and reversed advance settlements.`);
      setVoidItem(null);
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to void trip expense.");
    }
  };

  const filteredData = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return data;
    return data.filter(
      (r) =>
        r.expense_number.toLowerCase().includes(q) ||
        r.vehicle_number.toLowerCase().includes(q) ||
        (r.driver_name || "").toLowerCase().includes(q) ||
        (r.hc_number || "").toLowerCase().includes(q) ||
        (r.lr_number || "").toLowerCase().includes(q) ||
        (r.vendor_name || "").toLowerCase().includes(q)
    );
  }, [data, searchQuery]);

  const handleExportCSV = () => {
    if (!filteredData.length) {
      toast.error("No records to export.");
      return;
    }
    const headers = [
      "Trip Exp #",
      "Date",
      "HC #",
      "LR #",
      "Vendor",
      "Vehicle",
      "Driver",
      "Total KM",
      "Advances",
      "Driver Trip Exp",
      "FASTag Amount",
      "Total Trip Expense",
      "Net Balance",
      "Status",
    ];
    const rows = filteredData.map((r) => [
      r.expense_number,
      r.expense_date,
      r.hc_number || "",
      r.lr_number || "",
      `"${(r.vendor_name || "").replace(/"/g, '""')}"`,
      r.vehicle_number,
      `"${(r.driver_name || "").replace(/"/g, '""')}"`,
      r.total_km ?? "",
      r.advance_total,
      r.driver_expense_total,
      r.fastag_amount,
      r.amount,
      r.net_settlement_amount,
      r.status,
    ]);
    const csv = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const link = document.createElement("a");
    link.setAttribute("href", encodeURI(csv));
    link.setAttribute("download", `Trip_Expenses_${new Date().toISOString().split("T")[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // KPIs
  const totalAmount = filteredData.reduce((s, d) => s + Number(d.amount || 0), 0);
  const totalAdvances = filteredData.reduce((s, d) => s + Number(d.advance_total || 0), 0);
  const totalFastag = filteredData.reduce(
    (s, d) => s + Number(d.fastag_amount || 0) + (d.expense_category === "TOLL" || d.payment_mode === "FASTAG" ? Number(d.amount || 0) : 0),
    0
  );
  const dieselAmount = filteredData.reduce((s, d) => {
    if (d.lines && d.lines.length > 0) {
      return (
        s +
        d.lines
          .filter((l) => l.expense_category === "DIESEL")
          .reduce((ls, l) => ls + Number(l.expense_amount ?? l.amount_release ?? 0), 0)
      );
    }
    return d.expense_category === "DIESEL" ? s + Number(d.amount || 0) : s;
  }, 0);
  const pendingCount = filteredData.filter((d) => d.status === "PENDING").length;

  const lrSelectOptions = useMemo(() => {
    if (hcContext && hcContext.lrs.length > 0) {
      return [
        { value: "", label: "— Select LR —" },
        ...hcContext.lrs.map((l) => ({
          value: String(l.id),
          label: `${l.lr_number}${l.origin_city ? ` (${l.origin_city} → ${l.destination_city || ""})` : ""}`,
        })),
      ];
    }
    return [
      { value: "", label: "— Select LR —" },
      ...lrs.map((l) => ({
        value: String(l.id),
        label: `${l.lr_number}${l.vehicle_number ? ` · ${l.vehicle_number}` : ""}`,
      })),
    ];
  }, [hcContext, lrs]);

  const columns: ColumnDef<TripExpenseRecord>[] = [
    {
      key: "expense_number",
      header: "Trip Exp #",
      sortable: true,
      cell: (row) => (
        <div>
          <button
            type="button"
            onClick={() => setViewItem(row)}
            className="font-mono font-bold text-indigo-600 dark:text-indigo-400 hover:underline text-left"
          >
            {row.expense_number}
          </button>
          <div className="text-[11px] text-slate-500">{formatDate(row.expense_date)}</div>
        </div>
      ),
    },
    {
      key: "hc_number",
      header: "HC # / LR #",
      cell: (row) => (
        <div className="text-xs font-mono">
          <div className="font-semibold text-slate-900 dark:text-slate-100">{row.hc_number || "—"}</div>
          {row.lr_number && <div className="text-[11px] text-slate-500">{row.lr_number}</div>}
        </div>
      ),
    },
    {
      key: "vehicle_number",
      header: "Vehicle & Driver",
      sortable: true,
      cell: (row) => (
        <div>
          <VehiclePlate vehicleNumber={row.vehicle_number} />
          <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">{row.driver_name || "Unassigned"}</div>
        </div>
      ),
    },
    {
      key: "vendor_name",
      header: "Broker / Vendor",
      cell: (row) => <span className="text-xs text-slate-700 dark:text-slate-300">{row.vendor_name || "—"}</span>,
    },
    {
      key: "total_km",
      header: "Total KM",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-slate-700 dark:text-slate-300">
          {row.total_km != null ? `${row.total_km} km` : row.odometer_km ? `${row.odometer_km}` : "—"}
        </span>
      ),
    },
    {
      key: "advance_total",
      header: "Advance (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-slate-600 dark:text-slate-400">
          {formatCurrency(row.advance_total)}
        </span>
      ),
    },
    {
      key: "driver_expense_total",
      header: "Driver Exp (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs font-medium text-slate-800 dark:text-slate-200">
          {formatCurrency(Number(row.driver_expense_total) > 0 ? row.driver_expense_total : row.amount)}
        </span>
      ),
    },
    {
      key: "fastag_amount",
      header: "FASTag (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs text-blue-600 dark:text-blue-400">
          {formatCurrency(row.fastag_amount)}
        </span>
      ),
    },
    {
      key: "amount",
      header: "Total Exp (₹)",
      align: "right",
      isNumeric: true,
      sortable: true,
      cell: (row) => <span className="font-mono font-bold text-slate-900 dark:text-white">{formatCurrency(row.amount)}</span>,
    },
    {
      key: "status",
      header: "Status",
      cell: (row) => (
        <StatusBadge
          status={row.status}
          variant={row.status === "APPROVED" ? "completed" : row.status === "PENDING" ? "pending" : "danger"}
        />
      ),
    },
  ];

  const rowActions: RowAction<TripExpenseRecord>[] = [
    {
      label: "View / Print Sheet",
      icon: <Eye className="w-3.5 h-3.5" />,
      onClick: (row) => setViewItem(row),
    },
    {
      label: "Edit Record",
      icon: <Pencil className="w-3.5 h-3.5" />,
      hidden: (row) => row.is_void || row.status === "VOIDED",
      onClick: (row) => openEditForm(row),
    },
    {
      label: "Approve Voucher",
      icon: <CheckCircle2 className="w-3.5 h-3.5" />,
      hidden: (row) => row.is_void || row.status !== "PENDING",
      onClick: (row) => handleApprove(row),
    },
    {
      label: "Void & Reverse",
      icon: <Ban className="w-3.5 h-3.5" />,
      variant: "danger",
      hidden: (row) => row.is_void || row.status === "VOIDED",
      onClick: (row) => setVoidItem(row),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trip Expense & Settlement"
        description="Reconcile Hire Challan trips against Trip Advances, FASTag tolls, odometer KMs, and on-road expenses."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "Trip Expense" },
        ]}
        primaryAction={{
          label: "New Trip Settlement",
          icon: <Plus className="w-4 h-4" />,
          onClick: () => openCreateForm("SETTLEMENT"),
        }}
        secondaryActions={[
          {
            label: "Quick On-Road Expense",
            icon: <Fuel className="w-4 h-4" />,
            variant: "outline",
            onClick: () => openCreateForm("QUICK"),
          },
          {
            label: "Export CSV",
            icon: <FileSpreadsheet className="w-4 h-4" />,
            variant: "outline",
            onClick: handleExportCSV,
          },
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: fetchData,
          },
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
        <KpiCard title="Total Trip Expenses" value={formatCurrency(totalAmount)} subtext={`${filteredData.length} records`} />
        <KpiCard title="Fuel / Diesel Cost" value={formatCurrency(dieselAmount)} subtext="Line & direct fuel entries" />
        <KpiCard title="FASTag & Tolls" value={formatCurrency(totalFastag)} subtext="Highway toll plaza debits" />
        <KpiCard title="Advances Adjusted" value={formatCurrency(totalAdvances)} subtext="Settled against trip sheets" />
        <KpiCard title="Pending Approvals" value={`${pendingCount}`} subtext="Awaiting manager audit" />
      </div>

      {/* Filter Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 dark:border-[#303036] pb-2">
        {[
          { id: "ALL", label: `All Records (${data.length})` },
          { id: "SETTLEMENTS", label: "HC Trip Settlements" },
          { id: "FASTAG", label: "FASTag & Tolls" },
          { id: "PENDING", label: "Pending Audit" },
        ].map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => setActiveTab(t.id as any)}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-colors cursor-pointer ${
              activeTab === t.id
                ? "bg-indigo-600 text-white shadow-2xs"
                : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-[#1F2133]"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <FilterBar
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        searchPlaceholder="Search Exp #, HC #, LR #, vehicle, driver, vendor..."
        filters={[
          {
            id: "category",
            label: "Category",
            value: categoryFilter,
            onChange: setCategoryFilter,
            options: [
              { value: "ALL", label: "All Categories" },
              { value: "SETTLEMENT", label: "Trip Settlement Sheets" },
              ...EXPENSE_CATEGORIES,
            ],
          },
        ]}
        extraControls={
          <div className="flex items-center gap-2">
            <Input type="date" value={fromDate} onChange={(e) => setFromDate(e.target.value)} className="h-9 w-36 text-xs" />
            <span className="text-xs text-slate-400">to</span>
            <Input type="date" value={toDate} onChange={(e) => setToDate(e.target.value)} className="h-9 w-36 text-xs" />
          </div>
        }
        onClear={() => {
          setSearchQuery("");
          setCategoryFilter("ALL");
          setFromDate("");
          setToDate("");
        }}
        hasActiveFilters={Boolean(searchQuery || categoryFilter !== "ALL" || fromDate || toDate)}
      />

      <DataTable
        columns={columns}
        data={filteredData}
        actions={rowActions}
        isLoading={isLoading}
        searchable={false}
        enableColumnToggle
        tableId="fleet-trip-expenses"
      />

      {/* Create / Edit Workspace */}
      <EntityDrawer
        isOpen={isFormOpen}
        onClose={() => {
          setIsFormOpen(false);
          resetForm();
        }}
        title={
          editingItem
            ? `Edit Trip Expense · ${editingItem.expense_number}`
            : "New Trip Expense & Settlement"
        }
        description="Link Hire Challan & Advances, record LR-wise expenses and odometer readings, or log quick on-road expenses."
        badge={editingItem ? editingItem.status : nextSeriesNumber || "AUTO"}
      >
        <form id="trip-expense-form" onSubmit={handleSubmit} className="space-y-5">
          {!editingItem && (
            <div className="inline-flex rounded-xl bg-slate-100 dark:bg-[#101013] p-1 border border-slate-200 dark:border-[#303036]">
              <button
                type="button"
                onClick={() => setEntryMode("SETTLEMENT")}
                className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                  entryMode === "SETTLEMENT"
                    ? "bg-white dark:bg-[#17171B] text-indigo-600 dark:text-indigo-400 shadow-2xs"
                    : "text-slate-600 dark:text-slate-400"
                }`}
              >
                HC Trip Settlement Sheet
              </button>
              <button
                type="button"
                onClick={() => setEntryMode("QUICK")}
                className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                  entryMode === "QUICK"
                    ? "bg-white dark:bg-[#17171B] text-indigo-600 dark:text-indigo-400 shadow-2xs"
                    : "text-slate-600 dark:text-slate-400"
                }`}
              >
                Quick On-Road Expense
              </button>
            </div>
          )}

          {/* Duplicate HC Warning */}
          {entryMode === "SETTLEMENT" &&
            hcContext?.existing_settlement_expense_id &&
            hcContext.existing_settlement_expense_id !== editingItem?.id && (
              <div className="p-3.5 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-300 dark:border-amber-800 flex items-center gap-3 text-xs text-amber-800 dark:text-amber-200">
                <AlertTriangle className="w-4 h-4 shrink-0 text-amber-600" />
                <div>
                  Hire Challan <strong>{hcContext.challan_number}</strong> already has an active settlement sheet (
                  <span className="font-mono font-bold">{hcContext.existing_settlement_expense_number}</span>). Please edit that record or choose another HC.
                </div>
              </div>
            )}

          {/* Card 1: Header & Trip Linkage */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
            <h4 className="text-sm font-bold text-slate-900 dark:text-white border-b border-slate-100 dark:border-[#27272E] pb-3">
              1. Trip, Vehicle & Party Header
            </h4>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Expense Date *</label>
                <Input
                  type="date"
                  required
                  value={formData.expense_date}
                  onChange={(e) => setFormData({ ...formData, expense_date: e.target.value })}
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Trip Exp No (Auto)</label>
                <Input
                  value={editingItem ? editingItem.expense_number : nextSeriesNumber || "Auto-generated"}
                  disabled
                  readOnly
                  tabIndex={-1}
                  className="bg-slate-100 dark:bg-[#151620] text-slate-500 dark:text-slate-400 border-slate-200 dark:border-[#27272E] font-mono cursor-not-allowed select-none"
                />
                <p className="text-[10px] text-slate-400 mt-1">Auto-generated from Series Master</p>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                  HC No. {entryMode === "SETTLEMENT" ? "(Auto-loads Advances & LRs)" : "(Optional)"}
                </label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.hire_challan_id}
                  onChange={(val) => loadHcContext(String(val), editingItem?.id, true)}
                  options={[
                    { value: "", label: "— Select HC —" },
                    ...hcs.map((h) => ({
                      value: String(h.id),
                      label: `${h.challan_number} · ${h.vehicle_number}`,
                    })),
                  ]}
                  placeholder="Select Hire Challan..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Vehicle No *</label>
                <SearchableSelect
                  portal
                  allowCustom
                  size="sm"
                  value={formData.vehicle_number}
                  onChange={(val) => setFormData({ ...formData, vehicle_number: String(val).toUpperCase() })}
                  options={Array.from(new Set(vehicles.map((v) => v.vehicle_number))).map((vn) => ({
                    value: vn,
                    label: vn,
                  }))}
                  placeholder="Select vehicle..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Vendor Account (Debit)</label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.vendor_id}
                  onChange={(val) => setFormData({ ...formData, vendor_id: String(val) })}
                  options={[
                    { value: "", label: "— None —" },
                    ...vendors.map((v) => ({ value: String(v.id), label: v.name })),
                  ]}
                  placeholder="Select vendor..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Driver (Credit)</label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.driver_id}
                  onChange={(val) => {
                    const dId = String(val);
                    const drv = drivers.find((d) => String(d.id) === dId);
                    const drvAcc = accounts.find((a) => String(a.driver_id) === dId);
                    setFormData((prev) => ({
                      ...prev,
                      driver_id: dId,
                      driver_name: drv?.name || "",
                      driver_account_id: drvAcc ? String(drvAcc.id) : prev.driver_account_id,
                    }));
                  }}
                  options={[
                    { value: "", label: "— Select Driver —" },
                    ...drivers.map((d) => ({ value: String(d.id), label: d.name })),
                  ]}
                  placeholder="Select driver..."
                />
              </div>

              {entryMode === "SETTLEMENT" ? (
                <>
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">From Date</label>
                    <Input
                      type="date"
                      value={formData.from_date}
                      onChange={(e) => setFormData({ ...formData, from_date: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">To Date</label>
                    <Input
                      type="date"
                      value={formData.to_date}
                      onChange={(e) => setFormData({ ...formData, to_date: e.target.value })}
                    />
                  </div>
                </>
              ) : (
                <>
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">LR No. (Optional)</label>
                    <SearchableSelect
                      portal
                      size="sm"
                      value={formData.lr_id}
                      onChange={(val) => setFormData({ ...formData, lr_id: String(val) })}
                      options={lrSelectOptions}
                      placeholder="Select LR..."
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Approval Status</label>
                    <SearchableSelect
                      portal
                      size="sm"
                      value={formData.status}
                      onChange={(val) => setFormData({ ...formData, status: String(val) })}
                      options={[
                        { value: "APPROVED", label: "APPROVED" },
                        { value: "PENDING", label: "PENDING AUDIT" },
                      ]}
                    />
                  </div>
                </>
              )}
            </div>
          </div>

          {entryMode === "SETTLEMENT" ? (
            <>
              {/* Card 2: Connected Trip Advances & FASTag Tolls */}
              <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
                  <div className="flex items-center gap-2">
                    <Wallet className="w-4 h-4 text-amber-600" />
                    <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                      2. Linked Trip Advances & FASTag Tolls
                    </h4>
                    {hcContext && (hcContext.from_location || hcContext.to_location) && (
                      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-300 border border-amber-200 dark:border-amber-800">
                        <Route className="w-3 h-3" />
                        {hcContext.from_location || "Origin"} → {hcContext.to_location || "Destination"}
                      </span>
                    )}
                  </div>

                  {hcContext && hcContext.driver_id && (
                    <span className="text-xs font-mono px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                      Driver Ledger: <strong>{formatCurrency(hcContext.driver_ledger_balance)} {hcContext.driver_ledger_balance_type}</strong>
                    </span>
                  )}
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                  {/* Advances Table */}
                  <div className="lg:col-span-2 border border-slate-200 dark:border-[#303036] rounded-xl overflow-hidden">
                    <div className="px-3.5 py-2 bg-amber-50/80 dark:bg-amber-950/30 border-b border-slate-200 dark:border-[#303036] flex items-center justify-between text-xs">
                      <span className="font-bold text-slate-800 dark:text-slate-200">TRIP ADVANCE VOUCHERS</span>
                      <label className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-slate-700 dark:text-slate-300 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={autoSettleAdvances}
                          onChange={(e) => setAutoSettleAdvances(e.target.checked)}
                          className="rounded border-slate-300 text-indigo-600"
                        />
                        Auto-settle selected advances on save
                      </label>
                    </div>
                    <div className="overflow-x-auto">
                      <table className="w-full text-xs">
                        <thead>
                          <tr className="bg-slate-50 dark:bg-[#101013] text-[10px] uppercase text-slate-500 border-b border-slate-200 dark:border-[#303036]">
                            <th className="p-2 text-center w-8">Use</th>
                            <th className="p-2 text-left">Voucher No.</th>
                            <th className="p-2 text-left">Date</th>
                            <th className="p-2 text-left">Mode / Type</th>
                            <th className="p-2 text-right">Amount</th>
                            <th className="p-2 text-right">Due</th>
                          </tr>
                        </thead>
                        <tbody>
                          {hcContext && hcContext.advances.length > 0 ? (
                            hcContext.advances.map((adv) => {
                              const checked = selectedAdvanceIds.includes(adv.id);
                              return (
                                <tr key={adv.id} className="border-b border-slate-100 dark:border-[#27272E]">
                                  <td className="p-2 text-center">
                                    <input
                                      type="checkbox"
                                      checked={checked}
                                      onChange={(e) =>
                                        setSelectedAdvanceIds((prev) =>
                                          e.target.checked ? [...prev, adv.id] : prev.filter((id) => id !== adv.id)
                                        )
                                      }
                                    />
                                  </td>
                                  <td className="p-2 font-mono font-semibold text-indigo-600 dark:text-indigo-400">
                                    {adv.advance_number}
                                  </td>
                                  <td className="p-2">{formatDate(adv.advance_date)}</td>
                                  <td className="p-2 text-[11px] text-slate-600 dark:text-slate-400">
                                    {adv.payment_type.replaceAll("_", " ")} · {adv.payment_mode}
                                  </td>
                                  <td className="p-2 text-right font-mono font-semibold">
                                    {formatCurrency(adv.advance_amount)}
                                  </td>
                                  <td className="p-2 text-right font-mono text-amber-600">
                                    {formatCurrency(adv.balance_due)}
                                  </td>
                                </tr>
                              );
                            })
                          ) : (
                            <tr>
                              <td colSpan={6} className="p-4 text-center text-slate-500">
                                {formData.hire_challan_id
                                  ? "No Trip Advances found for this Hire Challan."
                                  : "Select an HC No. above to automatically fetch Trip Advances."}
                              </td>
                            </tr>
                          )}
                        </tbody>
                        <tfoot>
                          <tr className="bg-slate-50 dark:bg-[#101013] font-bold">
                            <td colSpan={4} className="p-2 text-left">TOTAL ADVANCES SELECTED</td>
                            <td colSpan={2} className="p-2 text-right font-mono">{formatCurrency(calc.advTotal)}</td>
                          </tr>
                        </tfoot>
                      </table>
                    </div>
                  </div>

                  {/* FASTag Summary Box */}
                  <div className="border border-slate-200 dark:border-[#303036] rounded-xl p-3.5 bg-slate-50/70 dark:bg-[#101013] space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-1.5 text-xs font-bold text-slate-800 dark:text-slate-200">
                        <CreditCard className="w-3.5 h-3.5 text-blue-600" />
                        FASTag Tolls
                      </div>
                      {hcContext?.fastag_trips && hcContext.fastag_trips.length > 0 && (
                        <span className="text-[11px] font-mono text-blue-600 font-semibold">
                          {hcContext.fastag_trips.reduce((s, t) => s + t.toll_count, 0)} plazas crossed
                        </span>
                      )}
                    </div>
                    <div>
                      <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
                        FASTag Toll Amount (₹)
                      </label>
                      <Input
                        type="number"
                        step="0.01"
                        min="0"
                        value={formData.fastag_amount}
                        onChange={(e) => setFormData({ ...formData, fastag_amount: e.target.value })}
                        className="h-9 font-mono font-semibold text-right"
                      />
                    </div>
                    {hcContext?.fastag_trips && hcContext.fastag_trips.length > 0 && (
                      <div className="space-y-1 text-[11px] text-slate-600 dark:text-slate-400 max-h-24 overflow-y-auto">
                        {hcContext.fastag_trips.map((ft) => (
                          <div key={ft.id} className="flex justify-between border-t border-slate-200/70 dark:border-[#27272E] pt-1">
                            <span className="truncate">{ft.trip_number}: {ft.origin_name} → {ft.destination_name}</span>
                            <span className="font-mono shrink-0 ml-2">{ft.toll_count} tolls</span>
                          </div>
                        ))}
                      </div>
                    )}
                    <div>
                      <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
                        Approval Status
                      </label>
                      <SearchableSelect
                        portal
                        size="sm"
                        value={formData.status}
                        onChange={(val) => setFormData({ ...formData, status: String(val) })}
                        options={[
                          { value: "APPROVED", label: "APPROVED" },
                          { value: "PENDING", label: "PENDING AUDIT" },
                        ]}
                      />
                    </div>
                  </div>
                </div>
              </div>

              {/* Card 3: Expense & KM Grid */}
              <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-[#27272E] pb-3">
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">3. GR/LR Expense & Odometer Details</h4>
                  <span className="text-xs font-mono px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                    Total KMs: <strong>{calc.totalKm} km</strong>
                  </span>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-xs border-collapse min-w-[880px]">
                    <thead>
                      <tr className="bg-slate-50 dark:bg-[#101013] text-[10px] uppercase text-slate-500 border-b border-slate-200 dark:border-[#303036]">
                        <th className="p-2 text-left w-[17%]">GR/LR No</th>
                        <th className="p-2 text-left w-[16%]">Category</th>
                        <th className="p-2 text-left w-[18%]">Particulars</th>
                        <th className="p-2 text-right w-[12%]">Amt Release (₹)</th>
                        <th className="p-2 text-right w-[10%]">Opening KM</th>
                        <th className="p-2 text-right w-[10%]">Closing KM</th>
                        <th className="p-2 text-left w-[13%]">Remarks</th>
                        <th className="p-2 w-[4%]"></th>
                      </tr>
                    </thead>
                    <tbody>
                      {lines.map((row, idx) => (
                        <tr key={idx} className="border-b border-slate-100 dark:border-[#27272E]">
                          <td className="p-1.5">
                            <SearchableSelect
                              portal
                              size="sm"
                              value={row.lr_id}
                              onChange={(val) => {
                                const idStr = String(val);
                                const found =
                                  hcContext?.lrs.find((l) => String(l.id) === idStr) ||
                                  lrs.find((l) => String(l.id) === idStr);
                                setLines((prev) =>
                                  prev.map((r, i) =>
                                    i === idx ? { ...r, lr_id: idStr, lr_number: found?.lr_number || "" } : r
                                  )
                                );
                              }}
                              options={lrSelectOptions}
                              placeholder="GR/LR..."
                            />
                          </td>
                          <td className="p-1.5">
                            <SearchableSelect
                              portal
                              size="sm"
                              value={row.expense_category}
                              onChange={(val) =>
                                setLines((prev) =>
                                  prev.map((r, i) => (i === idx ? { ...r, expense_category: String(val) } : r))
                                )
                              }
                              options={EXPENSE_CATEGORIES}
                              placeholder="Category..."
                            />
                          </td>
                          <td className="p-1.5">
                            <Input
                              placeholder="Diesel, Fooding, etc."
                              value={row.particulars}
                              onChange={(e) =>
                                setLines((prev) =>
                                  prev.map((r, i) => (i === idx ? { ...r, particulars: e.target.value } : r))
                                )
                              }
                              className="h-9 text-xs"
                            />
                          </td>
                          <td className="p-1.5">
                            <Input
                              type="number"
                              step="0.01"
                              min="0"
                              placeholder="0.00"
                              value={row.amount_release}
                              onChange={(e) =>
                                setLines((prev) =>
                                  prev.map((r, i) => (i === idx ? { ...r, amount_release: e.target.value } : r))
                                )
                              }
                              className="h-9 text-xs text-right font-mono font-semibold"
                            />
                          </td>
                          <td className="p-1.5">
                            <Input
                              type="number"
                              min="0"
                              placeholder="Start"
                              value={row.opening_km}
                              onChange={(e) =>
                                setLines((prev) =>
                                  prev.map((r, i) => (i === idx ? { ...r, opening_km: e.target.value } : r))
                                )
                              }
                              className="h-9 text-xs text-right font-mono"
                            />
                          </td>
                          <td className="p-1.5">
                            <Input
                              type="number"
                              min="0"
                              placeholder="End"
                              value={row.closing_km}
                              onChange={(e) =>
                                setLines((prev) =>
                                  prev.map((r, i) => (i === idx ? { ...r, closing_km: e.target.value } : r))
                                )
                              }
                              className="h-9 text-xs text-right font-mono"
                            />
                          </td>
                          <td className="p-1.5">
                            <Input
                              placeholder="Notes..."
                              value={row.remarks}
                              onChange={(e) =>
                                setLines((prev) =>
                                  prev.map((r, i) => (i === idx ? { ...r, remarks: e.target.value } : r))
                                )
                              }
                              className="h-9 text-xs"
                            />
                          </td>
                          <td className="p-1.5 text-center">
                            {lines.length > 1 && (
                              <button
                                type="button"
                                onClick={() => setLines((prev) => prev.filter((_, i) => i !== idx))}
                                className="p-1 text-slate-400 hover:text-rose-600"
                              >
                                <Trash2 className="w-3.5 h-3.5" />
                              </button>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3">
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() =>
                      setLines((prev) => [
                        ...prev,
                        {
                          ...EMPTY_LINE,
                          lr_id: prev[0]?.lr_id || "",
                          lr_number: prev[0]?.lr_number || "",
                          expense_category: "DRIVER_ALLOWANCE",
                        },
                      ])
                    }
                  >
                    <Plus className="w-3.5 h-3.5 mr-1" /> Add Expense Row
                  </Button>
                  <div className="flex-1 max-w-md">
                    <Input
                      placeholder="Overall trip settlement remarks..."
                      value={formData.remarks}
                      onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                      className="h-9 text-xs"
                    />
                  </div>
                </div>
              </div>

              {/* Card 4: Live Settlement Reconciliation */}
              <div className="bg-slate-50 dark:bg-[#101013] rounded-2xl border border-slate-200 dark:border-[#303036] p-4 grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Total Advances</div>
                  <div className="text-sm font-mono font-bold mt-0.5">{formatCurrency(calc.advTotal)}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Driver Trip Exp</div>
                  <div className="text-sm font-mono font-bold mt-0.5">{formatCurrency(calc.driverExpTotal)}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">FASTag Tolls</div>
                  <div className="text-sm font-mono font-bold text-blue-600 mt-0.5">{formatCurrency(calc.fastagTotal)}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500">Total Trip Expense</div>
                  <div className="text-sm font-mono font-bold text-indigo-600 mt-0.5">{formatCurrency(calc.grandTotal)}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold uppercase text-slate-500 flex items-center gap-1">
                    <Calculator className="w-3 h-3" /> Net Driver Balance
                  </div>
                  <div
                    className={`text-sm font-mono font-bold mt-0.5 ${
                      calc.netBalance > 0
                        ? "text-emerald-600"
                        : calc.netBalance < 0
                        ? "text-amber-600"
                        : "text-slate-600"
                    }`}
                  >
                    {calc.netBalance > 0
                      ? `Payable ${formatCurrency(calc.netBalance)}`
                      : calc.netBalance < 0
                      ? `Recoverable ${formatCurrency(Math.abs(calc.netBalance))}`
                      : "₹0.00 (Settled)"}
                  </div>
                </div>
              </div>
            </>
          ) : (
            /* Quick On-Road Expense Form */
            <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
              <h4 className="text-sm font-bold text-slate-900 dark:text-white border-b border-slate-100 dark:border-[#27272E] pb-3">
                2. Expense Voucher Details
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Category *</label>
                  <SearchableSelect
                    portal
                    size="sm"
                    value={formData.expense_category}
                    onChange={(val) => setFormData({ ...formData, expense_category: String(val) })}
                    options={EXPENSE_CATEGORIES}
                    required
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Amount (₹) *</label>
                  <Input
                    required
                    type="number"
                    step="0.01"
                    min="0"
                    placeholder="0.00"
                    value={formData.amount}
                    onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Payment Mode</label>
                  <SearchableSelect
                    portal
                    size="sm"
                    value={formData.payment_mode}
                    onChange={(val) => setFormData({ ...formData, payment_mode: String(val) })}
                    options={PAYMENT_MODES}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Receipt / Bill #</label>
                  <Input
                    placeholder="Enter receipt / bill number"
                    value={formData.receipt_number}
                    onChange={(e) => setFormData({ ...formData, receipt_number: e.target.value })}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Odometer (KM)</label>
                  <Input
                    type="number"
                    placeholder="Odometer reading"
                    value={formData.odometer_km}
                    onChange={(e) => setFormData({ ...formData, odometer_km: e.target.value })}
                  />
                </div>
                {formData.expense_category === "DIESEL" && (
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Fuel Liters</label>
                    <Input
                      type="number"
                      step="0.01"
                      placeholder="Liters"
                      value={formData.fuel_liters}
                      onChange={(e) => setFormData({ ...formData, fuel_liters: e.target.value })}
                    />
                  </div>
                )}
                {formData.expense_category === "TOLL" && (
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Toll Plaza Name</label>
                    <Input
                      placeholder="Toll plaza name"
                      value={formData.plaza_name}
                      onChange={(e) => setFormData({ ...formData, plaza_name: e.target.value })}
                    />
                  </div>
                )}
                <div className="sm:col-span-2 lg:col-span-3">
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Remarks</label>
                  <Input
                    placeholder="Route, fuel station, or audit notes..."
                    value={formData.remarks}
                    onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                  />
                </div>
              </div>
            </div>
          )}

          <FormActionBar
            submitForm="trip-expense-form"
            onCancel={() => {
              setIsFormOpen(false);
              resetForm();
            }}
            submitLabel={editingItem ? "Update & Print Sheet" : "Save Trip Expense"}
            isSubmitting={isSaving}
            summary={
              <div className="text-xs text-slate-600 dark:text-slate-400">
                Total Trip Expense: <strong className="font-mono text-slate-900 dark:text-white">{formatCurrency(calc.grandTotal)}</strong>
              </div>
            }
          />
        </form>
      </EntityDrawer>

      {/* View / Print Modal */}
      <TripExpenseViewModal
        isOpen={Boolean(viewItem)}
        expense={viewItem}
        onClose={() => setViewItem(null)}
        onEdit={(exp) => openEditForm(exp)}
      />

      {/* Void Confirmation */}
      <ConfirmDialog
        isOpen={Boolean(voidItem)}
        onClose={() => setVoidItem(null)}
        onConfirm={handleVoid}
        title={`Void Trip Expense ${voidItem?.expense_number || ""}?`}
        consequence="This will mark the voucher as VOIDED, reverse any auto-settled Trip Advances, and post reversing ledger entries."
        confirmLabel="Void & Reverse"
        variant="danger"
      >
        <div className="mt-3">
          <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Reason for Voiding</label>
          <Input value={voidReason} onChange={(e) => setVoidReason(e.target.value)} placeholder="Reason..." />
        </div>
      </ConfirmDialog>
    </div>
  );
}
