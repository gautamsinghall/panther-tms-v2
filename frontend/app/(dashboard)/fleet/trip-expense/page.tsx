"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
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
  Lock,
  Receipt,
  Clock,
  Truck,
  Copy,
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
import { cn, formatCurrency, formatDate, formatNumber } from "@/lib/utils";
import { TripContextByHC, TripExpenseRecord, numberToIndianWords } from "@/types/fleet-trip";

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
  { value: "DRIVER_ALLOWANCE", label: "Driver Batta / Allowance / Fooding" },
  { value: "PARKING", label: "Parking / Weighbridge / Yard" },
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
  const searchParams = useSearchParams();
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
  const [otcs, setOtcs] = useState<any[]>([]);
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
  const [fastagSyncInfo, setFastagSyncInfo] = useState<{ count: number; loading: boolean } | null>(null);
  const skipEditFastagKeyRef = useRef<string | null>(null);

  const todayStr = new Date().toISOString().split("T")[0];

  const [formData, setFormData] = useState({
    expense_date: todayStr,
    expense_number: "",
    hire_challan_id: "",
    own_truck_challan_id: "",
    paid_by: "DRIVER",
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

  const fetchData = useCallback(async (skipCache = false) => {
    setIsLoading(true);
    try {
      const params = new URLSearchParams();
      if (activeTab === "SETTLEMENTS") params.append("is_settlement", "true");
      else if (activeTab === "FASTAG") params.append("is_fastag", "true");
      else if (activeTab === "PENDING") params.append("is_pending", "true");
      if (categoryFilter !== "ALL") params.append("category", categoryFilter);
      if (fromDate) params.append("from_date", fromDate);
      if (toDate) params.append("to_date", toDate);
      params.append("limit", "200");

      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiClient<TripExpenseRecord[]>(`/api/v1/fleet/trip-expenses${qs}`, { skipCache });
      setData(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error("Failed to load trip expenses:", e);
      toast.error("Failed to load trip expenses.");
    } finally {
      setIsLoading(false);
    }
  }, [activeTab, categoryFilter, fromDate, toDate]);

  const lookupsLoadedRef = useRef(false);

  const fetchLookups = useCallback(async () => {
    if (lookupsLoadedRef.current) return;
    lookupsLoadedRef.current = true;
    const activeOff = getActiveOffice();
    const lrQs = activeOff?.id ? `?office_id=${activeOff.id}&limit=200` : "?limit=200";
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const [otcRes, lrRes, vendRes, drvRes, cvRes, mvRes, accRes, serRes] = await Promise.all([
      apiClient<any[]>("/api/v1/transport/own-truck-challans").catch(() => []),
      apiClient<any[]>(`/api/v1/transport/lrs${lrQs}`).catch(() => []),
      apiClient<any[]>("/api/v1/general/vendors").catch(() => []),
      apiClient<any[]>("/api/v1/transport/drivers").catch(() => []),
      apiClient<any[]>("/api/v1/transport/company-vehicles").catch(() => []),
      apiClient<any[]>("/api/v1/transport/market-vehicles").catch(() => []),
      apiClient<any[]>("/api/v1/misc/accounts").catch(() => []),
      apiClient<any>(`/api/v1/settings/series/check/TRIP_EXPENSE${officeParam}`).catch(() => null),
    ]);
    setOtcs(Array.isArray(otcRes) ? otcRes : []);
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

  const resetForm = (mode: "SETTLEMENT" | "QUICK" = "SETTLEMENT") => {
    setEditingItem(null);
    setEntryMode(mode);
    setHcContext(null);
    setSelectedAdvanceIds([]);
    setAutoSettleAdvances(true);
    setFastagSyncInfo(null);
    skipEditFastagKeyRef.current = null;
    setFormData({
      expense_date: todayStr,
      expense_number: "",
      hire_challan_id: "",
      own_truck_challan_id: "",
      paid_by: "DRIVER",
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
    setIsFormOpen(true);
    const wasLoaded = lookupsLoadedRef.current;
    fetchLookups();
    if (wasLoaded) refreshNextSeries();
  };

  const loadHcContext = async (hcIdStr: string, excludeExpenseId?: number, populateLines = true) => {
    if (!hcIdStr) {
      setHcContext(null);
      setSelectedAdvanceIds([]);
      return;
    }
    try {
      const qs = excludeExpenseId ? `?exclude_expense_id=${excludeExpenseId}` : "";
      const ctx = await apiClient<TripContextByHC>(`/api/v1/fleet/trip-context/by-hc/${hcIdStr}${qs}`, { skipCache: true });
      setHcContext(ctx);
      setSelectedAdvanceIds(ctx.advances.filter((a) => Number(a.balance_due) > 0 || Boolean(excludeExpenseId)).map((a) => a.id));

      setFormData((prev) => ({
        ...prev,
        hire_challan_id: hcIdStr,
        own_truck_challan_id: "",
        lr_id: ctx.lrs?.[0]?.id ? String(ctx.lrs[0].id) : prev.lr_id,
        vendor_id: ctx.vendor_id ? String(ctx.vendor_id) : prev.vendor_id,
        vehicle_number: ctx.vehicle_number || prev.vehicle_number,
        driver_id: ctx.driver_id ? String(ctx.driver_id) : prev.driver_id,
        driver_name: ctx.driver_name || prev.driver_name,
        driver_account_id: ctx.driver_account_id ? String(ctx.driver_account_id) : prev.driver_account_id,
        from_date: ctx.challan_date || prev.from_date,
        fastag_amount: excludeExpenseId ? prev.fastag_amount : String(ctx.recorded_fastag_toll_amount || 0),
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
    fetchLookups();
    setEditingItem(exp);
    const mode: "SETTLEMENT" | "QUICK" = exp.is_settlement || (exp.lines && exp.lines.length > 0) ? "SETTLEMENT" : "QUICK";
    setEntryMode(mode);
    const initFromDate = exp.from_date || exp.expense_date;
    const initToDate = exp.to_date || exp.expense_date;
    skipEditFastagKeyRef.current =
      Number(exp.fastag_amount || 0) > 0
        ? `${(exp.vehicle_number || "").trim().toUpperCase()}|${initFromDate}|${initToDate}`
        : null;
    setFastagSyncInfo(null);
    setFormData({
      expense_date: exp.expense_date,
      expense_number: exp.expense_number,
      hire_challan_id: exp.hire_challan_id ? String(exp.hire_challan_id) : "",
      own_truck_challan_id: (exp as any).own_truck_challan_id ? String((exp as any).own_truck_challan_id) : "",
      paid_by: (exp as any).paid_by || "DRIVER",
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
    } else if ((exp as any).own_truck_challan_id) {
      await handleSelectOTC(String((exp as any).own_truck_challan_id), exp.id, false);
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

  const handleSelectOTC = async (otcIdStr: string, excludeExpenseId?: number, populateLines = true) => {
    if (!otcIdStr) {
      setHcContext(null);
      setSelectedAdvanceIds([]);
      setFormData((prev) => ({ ...prev, own_truck_challan_id: "" }));
      return;
    }
    try {
      const qs = excludeExpenseId ? `?exclude_expense_id=${excludeExpenseId}` : "";
      const ctx = await apiClient<TripContextByHC>(`/api/v1/fleet/trip-context/by-otc/${otcIdStr}${qs}`, { skipCache: true });
      setHcContext(ctx);
      setSelectedAdvanceIds(ctx.advances.filter((a) => Number(a.balance_due) > 0 || Boolean(excludeExpenseId)).map((a) => a.id));

      setFormData((prev) => ({
        ...prev,
        own_truck_challan_id: otcIdStr,
        hire_challan_id: "",
        lr_id: ctx.lrs?.[0]?.id ? String(ctx.lrs[0].id) : prev.lr_id,
        vendor_id: "",
        vehicle_number: ctx.vehicle_number || prev.vehicle_number,
        driver_id: ctx.driver_id ? String(ctx.driver_id) : prev.driver_id,
        driver_name: ctx.driver_name || prev.driver_name,
        driver_account_id: ctx.driver_account_id ? String(ctx.driver_account_id) : prev.driver_account_id,
        from_date: ctx.challan_date || prev.from_date,
        fastag_amount: excludeExpenseId ? prev.fastag_amount : String(ctx.recorded_fastag_toll_amount || 0),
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
      const otc = otcs.find((o) => String(o.id) === String(otcIdStr));
      if (!otc) {
        toast.error(err?.message || "Failed to load Own Truck Challan context.");
        return;
      }
      const drvId = otc.driver_id ? String(otc.driver_id) : "";
      const drv = drivers.find((d) => String(d.id) === drvId);
      const drvAcc = accounts.find((a) => String(a.driver_id) === drvId);
      setHcContext(null);
      setSelectedAdvanceIds([]);
      setFormData((prev) => ({
        ...prev,
        own_truck_challan_id: String(otc.id),
        hire_challan_id: "",
        lr_id: otc.lr_id ? String(otc.lr_id) : prev.lr_id,
        vendor_id: "",
        vehicle_number: otc.vehicle_number || prev.vehicle_number,
        driver_id: drvId,
        driver_name: drv?.name || otc.driver_name || "",
        driver_account_id: drvAcc ? String(drvAcc.id) : prev.driver_account_id,
      }));
    }
  };

  useEffect(() => {
    const otcParam = searchParams.get("otc_id");
    if (!otcParam) return;
    openCreateForm("SETTLEMENT");
    handleSelectOTC(otcParam, undefined, true);
  }, [searchParams]);

  // Automatically calculate & autofill FASTag Toll Amount from FastagExpense by Vehicle No, From Date & To Date
  useEffect(() => {
    if (!isFormOpen || entryMode !== "SETTLEMENT") return;
    const veh = formData.vehicle_number.trim().toUpperCase();
    if (!veh) {
      setFastagSyncInfo(null);
      return;
    }

    const syncKey = `${veh}|${formData.from_date}|${formData.to_date}`;
    if (skipEditFastagKeyRef.current === syncKey) {
      skipEditFastagKeyRef.current = null;
      return;
    }
    skipEditFastagKeyRef.current = null;

    if (formData.from_date && formData.to_date && formData.to_date < formData.from_date) {
      setFastagSyncInfo({ count: 0, loading: false });
      setFormData((prev) => ({ ...prev, fastag_amount: "0" }));
      return;
    }

    let cancelled = false;
    const timer = setTimeout(async () => {
      setFastagSyncInfo((prev) => ({ count: prev?.count ?? 0, loading: true }));
      try {
        const params = new URLSearchParams({ vehicle_number: veh });
        if (formData.from_date) params.append("from_date", formData.from_date);
        if (formData.to_date) params.append("to_date", formData.to_date);
        const res = await apiClient<{ total_amount: string | number; count: number }>(
          `/api/v1/fleet/fastag-expenses/summary?${params.toString()}`,
          { skipCache: true }
        );
        if (cancelled) return;
        const totalNum = Number(res?.total_amount || 0);
        setFastagSyncInfo({ count: Number(res?.count || 0), loading: false });
        setFormData((prev) => ({
          ...prev,
          fastag_amount: totalNum > 0 ? totalNum.toFixed(2) : "0",
        }));
      } catch {
        if (!cancelled) setFastagSyncInfo(null);
      }
    }, 150);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [isFormOpen, entryMode, formData.vehicle_number, formData.from_date, formData.to_date]);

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
      own_truck_challan_id: formData.own_truck_challan_id ? Number(formData.own_truck_challan_id) : null,
      paid_by: formData.paid_by || (formData.payment_mode === "PETROCARD" || formData.payment_mode === "FASTAG" || formData.payment_mode === "BANK" ? "COMPANY" : "DRIVER"),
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
        r.expense_number.toLowerCase().trim().startsWith((q).trim()) ||
        r.vehicle_number.toLowerCase().trim().startsWith((q).trim()) ||
        (r.driver_name || "").toLowerCase().trim().startsWith((q).trim()) ||
        (r.hc_number || "").toLowerCase().trim().startsWith((q).trim()) ||
        ((r as any).otc_number || "").toLowerCase().trim().startsWith((q).trim()) ||
        (r.lr_number || "").toLowerCase().trim().startsWith((q).trim()) ||
        (r.vendor_name || "").toLowerCase().trim().startsWith((q).trim())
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
      r.hc_number || (r as any).otc_number || "",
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

  // KPIs (memoized so drawer keystrokes don't re-scan table rows)
  const { totalAmount, totalAdvances, totalFastag, dieselAmount, pendingCount } = useMemo(() => {
    let amt = 0;
    let adv = 0;
    let ft = 0;
    let dsl = 0;
    let pend = 0;
    for (const d of filteredData) {
      const dAmt = Number(d.amount || 0);
      amt += dAmt;
      adv += Number(d.advance_total || 0);
      ft += Number(d.fastag_amount || 0) + (d.expense_category === "TOLL" || d.payment_mode === "FASTAG" ? dAmt : 0);
      if (d.lines && d.lines.length > 0) {
        for (const l of d.lines) {
          if (l.expense_category === "DIESEL") {
            dsl += Number(l.expense_amount ?? l.amount_release ?? 0);
          }
        }
      } else if (d.expense_category === "DIESEL") {
        dsl += dAmt;
      }
      if (d.status === "PENDING") pend += 1;
    }
    return { totalAmount: amt, totalAdvances: adv, totalFastag: ft, dieselAmount: dsl, pendingCount: pend };
  }, [filteredData]);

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

  const columns: ColumnDef<TripExpenseRecord>[] = useMemo(() => [
    {
      key: "expense_number",
      header: "Trip Exp #",
      sortable: true,
      cell: (row) => (
        <div>
          <button
            type="button"
            onClick={() => setViewItem(row)}
            className="font-mono font-bold text-indigo-600 dark:text-indigo-400 hover:underline text-left cursor-pointer"
          >
            {row.expense_number}
          </button>
          <div className="flex items-center gap-1.5 text-[11px] text-slate-500 mt-0.5">
            <span>{formatDate(row.expense_date)}</span>
            <span className="text-[10px] px-1.5 py-0.2 rounded bg-slate-100 dark:bg-[#202028] text-slate-600 dark:text-slate-400 font-medium">
              {row.is_settlement ? "Sheet" : row.expense_category.replaceAll("_", " ")}
            </span>
          </div>
        </div>
      ),
    },
    {
      key: "hc_number",
      header: "Challan (HC / OTC) / LR #",
      cell: (row) => (
        <div className="text-xs font-mono">
          {row.hc_number ? (
            <div className="font-semibold text-slate-900 dark:text-slate-100">{row.hc_number}</div>
          ) : (row as any).otc_number ? (
            <div className="inline-flex items-center gap-1 font-semibold text-indigo-700 dark:text-indigo-300">
              <span className="text-[9px] px-1 py-0.2 rounded bg-indigo-50 border border-indigo-200">OTC</span>
              {(row as any).otc_number}
            </div>
          ) : (
            <div className="font-semibold text-slate-400">—</div>
          )}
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
      key: "net_settlement_amount",
      header: "Net Balance",
      align: "right",
      isNumeric: true,
      cell: (row) => {
        if (!row.is_settlement) return <span className="text-xs text-slate-400">—</span>;
        const net = Number(row.net_settlement_amount || 0);
        if (net > 0) {
          return (
            <span className="font-mono text-xs font-semibold text-emerald-600 dark:text-emerald-400">
              +{formatCurrency(net)}
            </span>
          );
        }
        if (net < 0) {
          return (
            <span className="font-mono text-xs font-semibold text-amber-600 dark:text-amber-400">
              -{formatCurrency(Math.abs(net))}
            </span>
          );
        }
        return <span className="font-mono text-xs text-slate-400">₹0.00</span>;
      },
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
  ], []);

  const rowActions: RowAction<TripExpenseRecord>[] = useMemo(() => [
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
  ], []);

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
            onClick: () => fetchData(true),
          },
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
        <KpiCard
          title="Total Trip Expenses"
          value={formatCurrency(totalAmount)}
          subtext={`${filteredData.length} records`}
          icon={<Receipt className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />}
        />
        <KpiCard
          title="Fuel / Diesel Cost"
          value={formatCurrency(dieselAmount)}
          subtext="Line & direct fuel entries"
          icon={<Fuel className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />}
        />
        <KpiCard
          title="FASTag & Tolls"
          value={formatCurrency(totalFastag)}
          subtext="Highway toll plaza debits"
          icon={<CreditCard className="w-4 h-4 text-blue-600 dark:text-blue-400" />}
        />
        <KpiCard
          title="Advances Adjusted"
          value={formatCurrency(totalAdvances)}
          subtext="Settled against trip sheets"
          icon={<Wallet className="w-4 h-4 text-purple-600 dark:text-purple-400" />}
        />
        <KpiCard
          title="Pending Approvals"
          value={`${pendingCount}`}
          subtext="Awaiting manager audit"
          icon={<Clock className="w-4 h-4 text-amber-600 dark:text-amber-400" />}
        />
      </div>

      {/* Segmented View Tabs */}
      <div className="inline-flex flex-wrap items-center p-1 rounded-xl bg-slate-100/90 dark:bg-[#101013] border border-slate-200/80 dark:border-[#303036] shadow-2xs gap-1">
        {[
          { id: "ALL", label: "All Records", count: data.length },
          { id: "SETTLEMENTS", label: "HC Trip Settlements" },
          { id: "FASTAG", label: "FASTag & Tolls" },
          { id: "PENDING", label: "Pending Audit" },
        ].map((t) => {
          const isActive = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTab(t.id as any)}
              className={cn(
                "inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer",
                isActive
                  ? "bg-white dark:bg-[#17171B] text-slate-900 dark:text-white shadow-2xs border border-slate-200/60 dark:border-[#303036]"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-white/50 dark:hover:bg-[#17171B]/50"
              )}
            >
              <span>{t.label}</span>
              {t.count !== undefined && (
                <span
                  className={cn(
                    "px-1.5 py-0.2 rounded-full text-[10px] font-mono font-bold",
                    isActive
                      ? "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border border-indigo-200/60 dark:border-indigo-800/60"
                      : "bg-slate-200/70 dark:bg-[#202028] text-slate-600 dark:text-slate-400"
                  )}
                >
                  {t.count}
                </span>
              )}
            </button>
          );
        })}
      </div>

      <DataTable
        columns={columns}
        data={filteredData}
        actions={rowActions}
        isLoading={isLoading}
        searchable={false}
        enableColumnToggle
        tableId="fleet-trip-expenses"
        filterBar={{
          searchValue: searchQuery,
          onSearchChange: setSearchQuery,
          searchPlaceholder: "Search Exp #, OTC #, LR #, vehicle, driver, vendor...",
          filters: [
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
          ],
          extraControls: (
            <div className="flex items-center gap-2">
              <div className="w-36">
                <Input
                  type="date"
                  value={fromDate}
                  onChange={(e) => setFromDate(e.target.value)}
                  className="h-9 text-xs"
                  title="From Date"
                  aria-label="From Date"
                />
              </div>
              <span className="text-xs text-slate-400 font-medium">to</span>
              <div className="w-36">
                <Input
                  type="date"
                  value={toDate}
                  onChange={(e) => setToDate(e.target.value)}
                  className="h-9 text-xs"
                  title="To Date"
                  aria-label="To Date"
                />
              </div>
            </div>
          ),
          onClear: () => {
            setSearchQuery("");
            setCategoryFilter("ALL");
            setFromDate("");
            setToDate("");
          },
          hasActiveFilters: Boolean(searchQuery || categoryFilter !== "ALL" || fromDate || toDate),
        }}
        emptyMessage={
          searchQuery || categoryFilter !== "ALL" || fromDate || toDate || activeTab !== "ALL"
            ? "No matching Trip Expense records"
            : "No Trip Expenses or Settlements yet"
        }
        emptySubtext={
          searchQuery || categoryFilter !== "ALL" || fromDate || toDate || activeTab !== "ALL"
            ? "Try adjusting your active filters or switching tabs."
            : "Create a Hire Challan Trip Settlement Sheet or record a Quick On-Road Expense."
        }
        emptyAction={
          searchQuery || categoryFilter !== "ALL" || fromDate || toDate || activeTab !== "ALL"
            ? {
                label: "Reset Filters",
                onClick: () => {
                  setActiveTab("ALL");
                  setSearchQuery("");
                  setCategoryFilter("ALL");
                  setFromDate("");
                  setToDate("");
                },
              }
            : {
                label: "New Trip Settlement",
                onClick: () => openCreateForm("SETTLEMENT"),
              }
        }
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
            : entryMode === "SETTLEMENT"
            ? "New Trip Settlement Sheet"
            : "Quick On-Road Trip Expense"
        }
        description="Link Hire Challan & Advances, record LR-wise expenses and odometer readings, or log quick on-road expenses."
        badge={editingItem ? editingItem.status : nextSeriesNumber || "AUTO"}
        contextLabel={
          editingItem
            ? "Edit Expense"
            : entryMode === "SETTLEMENT"
            ? "Trip Settlement Sheet"
            : "On-Road Expense"
        }
        icon={entryMode === "SETTLEMENT" ? FileSpreadsheet : Fuel}
        width="full"
        footer={
          <FormActionBar
            submitForm="trip-expense-form"
            onCancel={() => {
              setIsFormOpen(false);
              resetForm();
            }}
            submitLabel={editingItem ? "Update & Print Sheet" : "Save Trip Expense"}
            isSubmitting={isSaving}
            summary={
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-600 dark:text-slate-400">
                <span>
                  Total Trip Expense:{" "}
                  <strong className="font-mono text-sm text-slate-900 dark:text-white">
                    {formatCurrency(calc.grandTotal)}
                  </strong>
                </span>
                {entryMode === "SETTLEMENT" && (
                  <span>
                    Net Driver Balance:{" "}
                    <strong
                      className={cn(
                        "font-mono",
                        calc.netBalance > 0
                          ? "text-emerald-600 dark:text-emerald-400"
                          : calc.netBalance < 0
                          ? "text-amber-600 dark:text-amber-400"
                          : "text-slate-600 dark:text-slate-300"
                      )}
                    >
                      {calc.netBalance > 0
                        ? `Payable ${formatCurrency(calc.netBalance)}`
                        : calc.netBalance < 0
                        ? `Recoverable ${formatCurrency(Math.abs(calc.netBalance))}`
                        : "Settled (₹0.00)"}
                    </strong>
                  </span>
                )}
              </div>
            }
          />
        }
      >
        <form id="trip-expense-form" onSubmit={handleSubmit} className="space-y-6">
          {!editingItem && (
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="inline-flex rounded-xl bg-slate-100/90 dark:bg-[#101013] p-1 border border-slate-200/80 dark:border-[#303036] shadow-2xs">
                <button
                  type="button"
                  onClick={() => setEntryMode("SETTLEMENT")}
                  className={cn(
                    "inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer",
                    entryMode === "SETTLEMENT"
                      ? "bg-white dark:bg-[#17171B] text-indigo-600 dark:text-indigo-400 shadow-2xs border border-slate-200/60 dark:border-[#303036]"
                      : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                  )}
                >
                  <FileSpreadsheet className="w-3.5 h-3.5" />
                  HC Trip Settlement Sheet
                </button>
                <button
                  type="button"
                  onClick={() => setEntryMode("QUICK")}
                  className={cn(
                    "inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer",
                    entryMode === "QUICK"
                      ? "bg-white dark:bg-[#17171B] text-indigo-600 dark:text-indigo-400 shadow-2xs border border-slate-200/60 dark:border-[#303036]"
                      : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                  )}
                >
                  <Fuel className="w-3.5 h-3.5" />
                  Quick On-Road Expense
                </button>
              </div>
              <span className="text-xs text-slate-500 dark:text-slate-400">
                {entryMode === "SETTLEMENT"
                  ? "Reconcile Hire Challan advances, FASTag tolls, and LR-wise expenses."
                  : "Log a single fuel, toll, maintenance, or border voucher quickly."}
              </span>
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
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-start gap-2.5">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                  1
                </span>
                <div>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                    Trip, Vehicle &amp; Party Header
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {entryMode === "SETTLEMENT"
                      ? "Choose an Own Truck Challan (OTC) to automatically load linked LRs, Advances, FASTag tolls, and odometer reading."
                      : "Specify date, vehicle, driver, and optional OTC / LR reference."}
                  </p>
                </div>
              </div>
              {nextSeriesNumber && !editingItem && (
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036] text-[11px] font-mono font-semibold text-slate-700 dark:text-slate-300">
                  <Lock className="w-3 h-3 text-slate-400" />
                  Series Next: {nextSeriesNumber}
                </span>
              )}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Expense Date <span className="text-rose-500">*</span>
                </label>
                <Input
                  type="date"
                  required
                  value={formData.expense_date}
                  onChange={(e) => setFormData({ ...formData, expense_date: e.target.value })}
                />
              </div>

              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                    Trip Exp No
                  </label>
                  <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-[#101013] px-1.5 py-0.5 rounded border border-slate-200 dark:border-[#2B2E42]">
                    <Lock className="w-2.5 h-2.5" /> Auto / Locked
                  </span>
                </div>
                <div className="relative">
                  <Input
                    value={editingItem ? editingItem.expense_number : nextSeriesNumber || "Auto-generated"}
                    disabled
                    readOnly
                    tabIndex={-1}
                    className="pr-9 bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 border-slate-200 dark:border-[#27272E] font-mono font-bold cursor-not-allowed select-none"
                  />
                  <Lock className="w-3.5 h-3.5 text-slate-400 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-indigo-700 dark:text-indigo-300 block mb-1.5">
                  Own Truck Challan (OTC) {entryMode === "SETTLEMENT" ? "(Auto-loads Advances & LRs)" : "(Optional)"}
                </label>
                <SearchableSelect
                  portal
                  value={formData.own_truck_challan_id}
                  onChange={(val) => handleSelectOTC(String(val))}
                  options={[
                    { value: "", label: "— Select OTC (Own Truck) —" },
                    ...otcs.map((o) => ({
                      value: String(o.id),
                      label: `${o.otc_number} · ${o.vehicle_number} (${o.driver_name || "Driver"})`,
                    })),
                  ]}
                  placeholder="Select Own Truck Challan..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Vehicle No <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  portal
                  allowCustom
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
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Vendor Account (Debit)
                </label>
                <SearchableSelect
                  portal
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
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Driver (Credit)
                </label>
                <SearchableSelect
                  portal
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
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">From Date</label>
                    <Input
                      type="date"
                      value={formData.from_date}
                      onChange={(e) => setFormData({ ...formData, from_date: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">To Date</label>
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
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">LR No. (Optional)</label>
                    <SearchableSelect
                      portal
                      value={formData.lr_id}
                      onChange={(val) => setFormData({ ...formData, lr_id: String(val) })}
                      options={lrSelectOptions}
                      placeholder="Select LR..."
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">Approval Status</label>
                    <SearchableSelect
                      portal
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

            {hcContext && (
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200 dark:border-[#2B2E42] flex flex-wrap items-center justify-between gap-3 text-xs">
                <div className="flex flex-wrap items-center gap-3">
                  <span className="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200">
                    <Truck className="w-3.5 h-3.5 text-indigo-500" />
                    {formData.own_truck_challan_id ? `OTC ${hcContext.challan_number}` : `HC ${hcContext.challan_number}`}
                  </span>
                  {(hcContext.from_location || hcContext.to_location) && (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200/70 dark:border-indigo-800/60 text-indigo-700 dark:text-indigo-300 font-medium">
                      <Route className="w-3 h-3" />
                      {hcContext.from_location || "Origin"} → {hcContext.to_location || "Destination"}
                    </span>
                  )}
                  <span className="text-slate-500 dark:text-slate-400">
                    Linked LRs: <strong className="font-mono text-slate-800 dark:text-slate-200">{hcContext.lrs.length}</strong>
                  </span>
                  {hcContext.last_odometer_km != null && (
                    <span className="text-slate-500 dark:text-slate-400">
                      Last Odometer: <strong className="font-mono text-slate-800 dark:text-slate-200">{formatNumber(hcContext.last_odometer_km)} km</strong>
                    </span>
                  )}
                </div>
                {hcContext.driver_id && (
                  <span className="text-slate-500 dark:text-slate-400">
                    Driver Ledger:{" "}
                    <strong className="font-mono text-slate-900 dark:text-white">
                      {formatCurrency(hcContext.driver_ledger_balance)} {hcContext.driver_ledger_balance_type}
                    </strong>
                  </span>
                )}
              </div>
            )}
          </div>

          {entryMode === "SETTLEMENT" ? (
            <>
              {/* Card 2: Connected Trip Advances & FASTag Tolls */}
              <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
                  <div className="flex items-start gap-2.5">
                    <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                      2
                    </span>
                    <div>
                      <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                        <span>Linked Trip Advances &amp; FASTag Tolls</span>
                        <Wallet className="w-4 h-4 text-amber-500" />
                      </h4>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        Select advance vouchers to offset against this trip sheet and verify FASTag plaza tolls.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                  {/* Advances Table */}
                  <div className="lg:col-span-2 border border-slate-200 dark:border-[#303036] rounded-xl overflow-hidden flex flex-col justify-between">
                    <div>
                      <div className="px-3.5 py-2.5 bg-slate-50 dark:bg-[#101013] border-b border-slate-200 dark:border-[#303036] flex flex-wrap items-center justify-between gap-2 text-xs">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-slate-800 dark:text-slate-200 tracking-tight">
                            TRIP ADVANCE VOUCHERS
                          </span>
                          {hcContext && hcContext.advances.length > 0 && (
                            <button
                              type="button"
                              onClick={() => {
                                const allIds = hcContext.advances.map((a) => a.id);
                                setSelectedAdvanceIds((prev) => (prev.length === allIds.length ? [] : allIds));
                              }}
                              className="text-[11px] font-semibold text-indigo-600 dark:text-indigo-400 hover:underline cursor-pointer"
                            >
                              {selectedAdvanceIds.length === hcContext.advances.length ? "Clear All" : "Select All"}
                            </button>
                          )}
                        </div>
                        <label className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-slate-700 dark:text-slate-300 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={autoSettleAdvances}
                            onChange={(e) => setAutoSettleAdvances(e.target.checked)}
                            className="w-3.5 h-3.5 rounded border-slate-300 text-indigo-600 accent-indigo-600"
                          />
                          Auto-settle selected advances on save
                        </label>
                      </div>
                      <div className="overflow-x-auto">
                        <table className="w-full text-xs">
                          <thead>
                            <tr className="bg-slate-50/70 dark:bg-[#13141A] text-[10px] uppercase text-slate-500 border-b border-slate-200 dark:border-[#303036]">
                              <th className="p-2.5 text-center w-10">Use</th>
                              <th className="p-2.5 text-left">Voucher No.</th>
                              <th className="p-2.5 text-left">Date</th>
                              <th className="p-2.5 text-left">Mode / Type</th>
                              <th className="p-2.5 text-right">Amount</th>
                              <th className="p-2.5 text-right">Due</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100 dark:divide-[#27272E]">
                            {hcContext && hcContext.advances.length > 0 ? (
                              hcContext.advances.map((adv) => {
                                const checked = selectedAdvanceIds.includes(adv.id);
                                const toggleRow = () =>
                                  setSelectedAdvanceIds((prev) =>
                                    checked ? prev.filter((id) => id !== adv.id) : [...prev, adv.id]
                                  );
                                return (
                                  <tr
                                    key={adv.id}
                                    onClick={toggleRow}
                                    className={cn(
                                      "transition-colors cursor-pointer",
                                      checked
                                        ? "bg-indigo-50/50 dark:bg-indigo-950/25"
                                        : "hover:bg-slate-50/70 dark:hover:bg-[#1C1D24]"
                                    )}
                                  >
                                    <td className="p-2.5 text-center" onClick={(e) => e.stopPropagation()}>
                                      <input
                                        type="checkbox"
                                        checked={checked}
                                        onChange={toggleRow}
                                        className="w-3.5 h-3.5 rounded border-slate-300 text-indigo-600 accent-indigo-600 cursor-pointer"
                                      />
                                    </td>
                                    <td className="p-2.5 font-mono font-semibold text-indigo-600 dark:text-indigo-400">
                                      {adv.advance_number}
                                    </td>
                                    <td className="p-2.5">{formatDate(adv.advance_date)}</td>
                                    <td className="p-2.5 text-[11px] text-slate-600 dark:text-slate-400">
                                      {adv.payment_type.replaceAll("_", " ")} · {adv.payment_mode}
                                    </td>
                                    <td className="p-2.5 text-right font-mono font-semibold">
                                      {formatCurrency(adv.advance_amount)}
                                    </td>
                                    <td className="p-2.5 text-right font-mono text-amber-600 dark:text-amber-400">
                                      {formatCurrency(adv.balance_due)}
                                    </td>
                                  </tr>
                                );
                              })
                            ) : (
                              <tr>
                                <td colSpan={6} className="p-6 text-center text-slate-500">
                                  {formData.own_truck_challan_id || formData.hire_challan_id
                                    ? `No Trip Advances found for this ${formData.own_truck_challan_id ? "Own Truck Challan (OTC)" : "Hire Challan"}.`
                                    : "Select an Own Truck Challan (OTC) above to automatically fetch Trip Advances."}
                                </td>
                              </tr>
                            )}
                          </tbody>
                        </table>
                      </div>
                    </div>
                    <div className="px-3.5 py-2.5 bg-slate-50 dark:bg-[#101013] border-t border-slate-200 dark:border-[#303036] flex items-center justify-between text-xs font-bold">
                      <span className="text-slate-700 dark:text-slate-300">
                        TOTAL ADVANCES SELECTED ({selectedAdvanceIds.length})
                      </span>
                      <span className="font-mono text-slate-900 dark:text-white">{formatCurrency(calc.advTotal)}</span>
                    </div>
                  </div>

                  {/* FASTag Summary Box */}
                  <div className="border border-slate-200 dark:border-[#303036] rounded-xl p-4 bg-slate-50/70 dark:bg-[#101013] space-y-3.5">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-1.5 text-xs font-bold text-slate-800 dark:text-slate-200">
                        <CreditCard className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                        FASTag Tolls
                      </div>
                      <div className="flex items-center gap-1.5">
                        {hcContext?.fastag_trips && hcContext.fastag_trips.length > 0 && (
                          <span className="text-[11px] font-mono text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950/50 border border-blue-200 dark:border-blue-800/60 px-2 py-0.5 rounded-md font-semibold">
                            {hcContext.fastag_trips.reduce((s, t) => s + t.toll_count, 0)} plazas
                          </span>
                        )}
                      </div>
                    </div>
                    <div>
                      <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                        FASTag Toll Amount (₹)
                      </label>
                      <Input
                        type="number"
                        step="0.01"
                        min="0"
                        value={formData.fastag_amount}
                        onChange={(e) => setFormData({ ...formData, fastag_amount: e.target.value })}
                        className="font-mono font-semibold text-right"
                      />
                      {fastagSyncInfo && (
                        <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
                          {fastagSyncInfo.loading
                            ? "Calculating from FASTag Expenses..."
                            : fastagSyncInfo.count > 0
                            ? `Auto-filled from ${fastagSyncInfo.count} FASTag expense${fastagSyncInfo.count === 1 ? "" : "s"}`
                            : "No FASTag expenses for this vehicle & date range"}
                        </p>
                      )}
                    </div>
                    {hcContext?.fastag_trips && hcContext.fastag_trips.length > 0 && (
                      <div className="space-y-1.5 text-[11px] text-slate-600 dark:text-slate-400 max-h-24 overflow-y-auto pt-1">
                        {hcContext.fastag_trips.map((ft) => (
                          <div key={ft.id} className="flex justify-between border-t border-slate-200/70 dark:border-[#27272E] pt-1.5">
                            <span className="truncate">{ft.trip_number}: {ft.origin_name} → {ft.destination_name}</span>
                            <span className="font-mono shrink-0 ml-2 font-semibold">{ft.toll_count} tolls</span>
                          </div>
                        ))}
                      </div>
                    )}
                    <div>
                      <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                        Approval Status
                      </label>
                      <SearchableSelect
                        portal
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
              <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-[#27272E] pb-3">
                  <div className="flex items-start gap-2.5">
                    <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                      3
                    </span>
                    <div>
                      <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                        GR/LR Expense &amp; Odometer Details
                      </h4>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        Itemize trip expenses per GR/LR and log start/end odometer readings.
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 text-xs font-mono">
                    <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                      Lines: <strong>{lines.length}</strong>
                    </span>
                    <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                      Total KMs: <strong>{calc.totalKm} km</strong>
                    </span>
                  </div>
                </div>

                <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-[#303036]">
                  <table className="w-full table-fixed text-xs border-collapse min-w-[1220px]">
                    <thead>
                      <tr className="bg-slate-50 dark:bg-[#101013] text-[10px] uppercase tracking-wider text-slate-600 dark:text-slate-400 border-b border-slate-200 dark:border-[#303036]">
                        <th className="p-2.5 text-left w-[220px]">GR/LR No</th>
                        <th className="p-2.5 text-left w-[195px]">Category</th>
                        <th className="p-2.5 text-left w-[155px]">Particulars</th>
                        <th className="p-2.5 text-right w-[135px]">Amt Release (₹)</th>
                        <th className="p-2.5 text-right w-[110px]">Open KM</th>
                        <th className="p-2.5 text-right w-[110px]">Close KM</th>
                        <th className="p-2.5 text-right w-[80px]">Net KM</th>
                        <th className="p-2.5 text-left w-[150px]">Remarks</th>
                        <th className="p-2.5 w-[65px]"></th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-[#27272E] bg-white dark:bg-[#17171B]">
                      {lines.map((row, idx) => {
                        const openVal = parseInt(row.opening_km, 10);
                        const closeVal = parseInt(row.closing_km, 10);
                        const hasBothKms = !isNaN(openVal) && !isNaN(closeVal);
                        const kmInvalid = hasBothKms && closeVal < openVal;
                        const rowKm = hasBothKms && !kmInvalid ? closeVal - openVal : null;
                        return (
                          <tr key={idx} className="hover:bg-slate-50/70 dark:hover:bg-[#1D1D24] transition-colors">
                            <td className="p-2">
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
                            <td className="p-2">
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
                            <td className="p-2">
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
                            <td className="p-2">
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
                                className="h-9 text-xs text-right font-mono font-semibold tabular-nums [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
                              />
                            </td>
                            <td className="p-2">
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
                                className="h-9 text-xs text-right font-mono tabular-nums [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
                              />
                            </td>
                            <td className="p-2">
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
                                className={cn(
                                  "h-9 text-xs text-right font-mono tabular-nums [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none",
                                  kmInvalid && "border-rose-400 focus-visible:border-rose-500"
                                )}
                              />
                            </td>
                            <td className="p-2 text-right font-mono">
                              {kmInvalid ? (
                                <span className="text-[10px] font-semibold text-rose-600 dark:text-rose-400">
                                  Invalid
                                </span>
                              ) : rowKm != null ? (
                                <span className="text-[11px] font-semibold text-emerald-600 dark:text-emerald-400">
                                  {rowKm} km
                                </span>
                              ) : (
                                <span className="text-slate-400">—</span>
                              )}
                            </td>
                            <td className="p-2">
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
                            <td className="p-2 text-center">
                              <div className="inline-flex items-center gap-0.5">
                                <button
                                  type="button"
                                  onClick={() =>
                                    setLines((prev) => {
                                      const copy = {
                                        ...row,
                                        opening_km: row.closing_km || row.opening_km,
                                        closing_km: "",
                                      };
                                      const next = [...prev];
                                      next.splice(idx + 1, 0, copy);
                                      return next;
                                    })
                                  }
                                  className="p-1 text-slate-400 hover:text-indigo-600 rounded cursor-pointer"
                                  title="Duplicate row"
                                >
                                  <Copy className="w-3.5 h-3.5" />
                                </button>
                                {lines.length > 1 && (
                                  <button
                                    type="button"
                                    onClick={() => setLines((prev) => prev.filter((_, i) => i !== idx))}
                                    className="p-1 text-slate-400 hover:text-rose-600 rounded cursor-pointer"
                                    title="Remove row"
                                  >
                                    <Trash2 className="w-3.5 h-3.5" />
                                  </button>
                                )}
                              </div>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>

                <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pt-1">
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() =>
                      setLines((prev) => {
                        const last = prev[prev.length - 1];
                        return [
                          ...prev,
                          {
                            ...EMPTY_LINE,
                            lr_id: last?.lr_id || prev[0]?.lr_id || "",
                            lr_number: last?.lr_number || prev[0]?.lr_number || "",
                            opening_km: last?.closing_km || "",
                            expense_category: "DRIVER_ALLOWANCE",
                          },
                        ];
                      })
                    }
                  >
                    <Plus className="w-3.5 h-3.5 mr-1" /> Add Expense Row
                  </Button>
                  <div className="flex-1 max-w-xl">
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                      Overall Trip Settlement Remarks
                    </label>
                    <Input
                      placeholder="Route summary, driver settlement notes, or audit remarks..."
                      value={formData.remarks}
                      onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                    />
                  </div>
                </div>
              </div>

              {/* Card 4: Live Settlement Reconciliation */}
              <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-[#27272E] pb-3">
                  <div className="flex items-start gap-2.5">
                    <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                      4
                    </span>
                    <div>
                      <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                        <span>Live Settlement Reconciliation</span>
                        <Calculator className="w-4 h-4 text-indigo-500" />
                      </h4>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        Driver Balance = Driver Trip Expenses − Selected Advances. FASTag tolls are summed into Total Trip Expense.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                  <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42]">
                    <div className="text-[10px] font-bold uppercase text-slate-500">Total Advances</div>
                    <div className="text-base font-mono font-bold text-slate-900 dark:text-white mt-1">
                      {formatCurrency(calc.advTotal)}
                    </div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42]">
                    <div className="text-[10px] font-bold uppercase text-slate-500">Driver Trip Exp</div>
                    <div className="text-base font-mono font-bold text-slate-900 dark:text-white mt-1">
                      {formatCurrency(calc.driverExpTotal)}
                    </div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42]">
                    <div className="text-[10px] font-bold uppercase text-slate-500">FASTag Tolls</div>
                    <div className="text-base font-mono font-bold text-blue-600 dark:text-blue-400 mt-1">
                      {formatCurrency(calc.fastagTotal)}
                    </div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-indigo-50/70 dark:bg-indigo-950/30 border border-indigo-200/80 dark:border-indigo-800/60">
                    <div className="text-[10px] font-bold uppercase text-indigo-700 dark:text-indigo-300">
                      Total Trip Expense
                    </div>
                    <div className="text-base font-mono font-bold text-indigo-700 dark:text-indigo-300 mt-1">
                      {formatCurrency(calc.grandTotal)}
                    </div>
                  </div>
                  <div
                    className={cn(
                      "p-3.5 rounded-xl border",
                      calc.netBalance > 0
                        ? "bg-emerald-50/70 dark:bg-emerald-950/30 border-emerald-200/80 dark:border-emerald-800/60"
                        : calc.netBalance < 0
                        ? "bg-amber-50/70 dark:bg-amber-950/30 border-amber-200/80 dark:border-amber-800/60"
                        : "bg-slate-50 dark:bg-[#101013] border-slate-200/80 dark:border-[#2B2E42]"
                    )}
                  >
                    <div className="text-[10px] font-bold uppercase text-slate-500">Net Driver Balance</div>
                    <div
                      className={cn(
                        "text-sm font-mono font-bold mt-1",
                        calc.netBalance > 0
                          ? "text-emerald-700 dark:text-emerald-300"
                          : calc.netBalance < 0
                          ? "text-amber-700 dark:text-amber-300"
                          : "text-slate-700 dark:text-slate-300"
                      )}
                    >
                      {calc.netBalance > 0
                        ? `Payable ${formatCurrency(calc.netBalance)}`
                        : calc.netBalance < 0
                        ? `Recoverable ${formatCurrency(Math.abs(calc.netBalance))}`
                        : "₹0.00 (Settled)"}
                    </div>
                  </div>
                </div>

                {calc.grandTotal > 0 && (
                  <div className="text-xs text-slate-600 dark:text-slate-400">
                    Total Expense in Words:{" "}
                    <strong className="text-slate-900 dark:text-slate-200">{numberToIndianWords(calc.grandTotal)}</strong>
                  </div>
                )}
              </div>
            </>
          ) : (
            /* Quick On-Road Expense Form */
            <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-[#27272E] pb-3">
                <div className="flex items-start gap-2.5">
                  <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                    2
                  </span>
                  <div>
                    <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                      Expense Voucher Details
                    </h4>
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      Enter category, amount, payment mode, and supporting receipt or odometer metrics.
                    </p>
                  </div>
                </div>
                {formData.expense_category === "DIESEL" &&
                  (parseFloat(formData.amount) || 0) > 0 &&
                  (parseFloat(formData.fuel_liters) || 0) > 0 && (
                    <span className="px-2.5 py-1 rounded-lg bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 text-xs font-mono font-semibold text-emerald-700 dark:text-emerald-300">
                      Avg Rate: {formatCurrency((parseFloat(formData.amount) || 0) / (parseFloat(formData.fuel_liters) || 1))} / L
                    </span>
                  )}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Category <span className="text-rose-500">*</span>
                  </label>
                  <SearchableSelect
                    portal
                    value={formData.expense_category}
                    onChange={(val) => setFormData({ ...formData, expense_category: String(val) })}
                    options={EXPENSE_CATEGORIES}
                    required
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Amount (₹) <span className="text-rose-500">*</span>
                  </label>
                  <Input
                    required
                    type="number"
                    step="0.01"
                    min="0"
                    placeholder="0.00"
                    value={formData.amount}
                    onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                    className="font-mono font-semibold"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Payment Mode
                  </label>
                  <SearchableSelect
                    portal
                    value={formData.payment_mode}
                    onChange={(val) => {
                      const pm = String(val);
                      setFormData((prev) => ({
                        ...prev,
                        payment_mode: pm,
                        paid_by: pm === "PETROCARD" || pm === "FASTAG" || pm === "BANK" ? "COMPANY" : "DRIVER",
                      }));
                    }}
                    options={PAYMENT_MODES}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Paid By (Ledger Allocation)
                  </label>
                  <SearchableSelect
                    portal
                    value={formData.paid_by}
                    onChange={(val) => setFormData({ ...formData, paid_by: String(val) })}
                    options={[
                      { value: "DRIVER", label: "Driver (Adjusts against Driver Advance)" },
                      { value: "COMPANY", label: "Company Direct (Bank / Petrocard / FASTag)" },
                    ]}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Receipt / Bill #
                  </label>
                  <Input
                    placeholder="Enter receipt / bill number"
                    value={formData.receipt_number}
                    onChange={(e) => setFormData({ ...formData, receipt_number: e.target.value })}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Odometer (KM)
                  </label>
                  <Input
                    type="number"
                    placeholder="Odometer reading"
                    value={formData.odometer_km}
                    onChange={(e) => setFormData({ ...formData, odometer_km: e.target.value })}
                    className="font-mono"
                  />
                </div>
                {formData.expense_category === "DIESEL" && (
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                      Fuel Liters
                    </label>
                    <Input
                      type="number"
                      step="0.01"
                      placeholder="Liters"
                      value={formData.fuel_liters}
                      onChange={(e) => setFormData({ ...formData, fuel_liters: e.target.value })}
                      className="font-mono"
                    />
                  </div>
                )}
                {formData.expense_category === "TOLL" && (
                  <div>
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                      Toll Plaza Name
                    </label>
                    <Input
                      placeholder="Toll plaza name"
                      value={formData.plaza_name}
                      onChange={(e) => setFormData({ ...formData, plaza_name: e.target.value })}
                    />
                  </div>
                )}
                <div className="sm:col-span-2 lg:col-span-3">
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Remarks
                  </label>
                  <Input
                    placeholder="Route, fuel station, or audit notes..."
                    value={formData.remarks}
                    onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                  />
                </div>
              </div>
            </div>
          )}
        </form>
      </EntityDrawer>

      {/* View / Print Modal */}
      <TripExpenseViewModal
        isOpen={Boolean(viewItem)}
        expense={viewItem}
        onClose={() => setViewItem(null)}
        onEdit={(exp) => {
          setViewItem(null);
          openEditForm(exp);
        }}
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
