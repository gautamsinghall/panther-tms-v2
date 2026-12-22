"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  Plus,
  CheckCircle,
  CheckCircle2,
  RefreshCw,
  Eye,
  Pencil,
  Ban,
  FileSpreadsheet,
  FileText,
  Trash2,
  Scale,
  Landmark,
  Wallet,
  Banknote,
  Lock,
  Route,
  Clock,
  Truck,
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
import { TripAdvanceViewModal } from "@/components/modals/trip-advance-view-modal";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice } from "@/lib/auth";
import { cn, formatCurrency, formatDate } from "@/lib/utils";
import {
  TripAdvanceRecord,
  TripContextByHC,
  TripContextByLR,
  numberToIndianWords,
} from "@/types/fleet-trip";

interface DrCrRow {
  account_id: string;
  ref_no: string;
  dr_cr: "DR" | "CR";
  amount: string;
}

const PAYMENT_TYPE_OPTIONS = [
  { value: "TRIP_ADVANCE", label: "Trip Advance" },
  { value: "DRIVER_FOODING", label: "Driver Fooding" },
  { value: "OWNED_VEHICLE_FUEL", label: "Owned Vehicle Fuel" },
  { value: "FASTAG", label: "FASTag Recharge / Toll" },
  { value: "OTHERS", label: "Others" },
];

const TRANSACTION_TYPE_OPTIONS = [
  { value: "BANK_PAYMENT", label: "Bank Payment" },
  { value: "CASH_PAYMENT", label: "Cash Payment" },
  { value: "STAFF_PAYMENT", label: "Staff Payment (Imprest)" },
];

const INSTRUMENT_OPTIONS = [
  { value: "NEFT", label: "NEFT" },
  { value: "RTGS", label: "RTGS" },
  { value: "UPI", label: "UPI" },
  { value: "Cheque", label: "Cheque" },
];

export default function TripAdvancePage() {
  const searchParams = useSearchParams();
  const [data, setData] = useState<TripAdvanceRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);

  // Filters
  const [searchQuery, setSearchQuery] = useState("");
  const [txFilter, setTxFilter] = useState("ALL");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");

  // Drawers & Modals
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<TripAdvanceRecord | null>(null);
  const [viewItem, setViewItem] = useState<TripAdvanceRecord | null>(null);
  const [settleItem, setSettleItem] = useState<TripAdvanceRecord | null>(null);
  const [voidItem, setVoidItem] = useState<TripAdvanceRecord | null>(null);
  const [voidReason, setVoidReason] = useState("Cancelled / Incorrect entry");
  const [settleAmount, setSettleAmount] = useState("");
  const [settleNotes, setSettleNotes] = useState("");

  // Master Lookups
  const [hcs, setHcs] = useState<any[]>([]);
  const [otcs, setOtcs] = useState<any[]>([]);
  const [lrs, setLrs] = useState<any[]>([]);
  const [vendors, setVendors] = useState<any[]>([]);
  const [drivers, setDrivers] = useState<any[]>([]);
  const [vehicles, setVehicles] = useState<any[]>([]);
  const [accounts, setAccounts] = useState<any[]>([]);
  const [bankAccounts, setBankAccounts] = useState<any[]>([]);
  const [employees, setEmployees] = useState<any[]>([]);
  const [nextSeriesNumber, setNextSeriesNumber] = useState<string>("");
  const [linkedHcContext, setLinkedHcContext] = useState<TripContextByHC | null>(null);
  const [isLoadingContext, setIsLoadingContext] = useState(false);
  const contextRequestRef = useRef(0);

  // Form State
  const [formData, setFormData] = useState({
    advance_date: new Date().toISOString().split("T")[0],
    transaction_type: "BANK_PAYMENT",
    payment_type: "TRIP_ADVANCE",
    advance_number: "",
    lr_id: "",
    hire_challan_id: "",
    own_truck_challan_id: "",
    voucher_type: "PAYMENT_ADVANCE",
    vendor_id: "",
    vehicle_number: "",
    driver_id: "",
    driver_name: "",
    debit_account_id: "",
    driver_account_id: "",
    employee_id: "",
    company_bank_account_id: "",
    instrument_type: "NEFT",
    instrument_number: "",
    remarks: "",
  });

  const [lines, setLines] = useState<DrCrRow[]>([
    { account_id: "", ref_no: "", dr_cr: "DR", amount: "" },
    { account_id: "", ref_no: "", dr_cr: "CR", amount: "" },
  ]);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const params = new URLSearchParams();
      if (txFilter !== "ALL") params.append("transaction_type", txFilter);
      if (statusFilter !== "ALL") params.append("status", statusFilter);
      if (fromDate) params.append("from_date", fromDate);
      if (toDate) params.append("to_date", toDate);
      if (statusFilter === "VOIDED") params.append("include_void", "true");
      params.append("limit", "200");

      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiClient<TripAdvanceRecord[]>(`/api/v1/fleet/trip-advances${qs}`);
      setData(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error("Failed to load trip advances:", e);
      toast.error("Failed to load trip advances.");
    } finally {
      setIsLoading(false);
    }
  }, [txFilter, statusFilter, fromDate, toDate]);

  const lookupsLoadedRef = useRef(false);

  const fetchLookups = useCallback(async () => {
    if (lookupsLoadedRef.current) return;
    lookupsLoadedRef.current = true;
    const activeOff = getActiveOffice();
    const hcQs = activeOff?.id ? `?office_id=${activeOff.id}&limit=200` : "?limit=200";
    const lrQs = activeOff?.id ? `?office_id=${activeOff.id}&limit=200` : "?limit=200";
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const [hcRes, otcRes, lrRes, vendRes, drvRes, cvRes, mvRes, accRes, bankRes, empRes, serRes] =
      await Promise.all([
        apiClient<any[]>(`/api/v1/transport/hire-challans${hcQs}`).catch(() => []),
        apiClient<any[]>("/api/v1/transport/own-truck-challans").catch(() => []),
        apiClient<any[]>(`/api/v1/transport/lrs${lrQs}`).catch(() => []),
        apiClient<any[]>("/api/v1/general/vendors").catch(() => []),
        apiClient<any[]>("/api/v1/transport/drivers").catch(() => []),
        apiClient<any[]>("/api/v1/transport/company-vehicles").catch(() => []),
        apiClient<any[]>("/api/v1/transport/market-vehicles").catch(() => []),
        apiClient<any[]>("/api/v1/misc/accounts").catch(() => []),
        apiClient<any[]>("/api/v1/accounts/bank-accounts").catch(() => []),
        apiClient<any[]>("/api/v1/misc/employees").catch(() => []),
        apiClient<any>(`/api/v1/settings/series/check/TRIP_ADVANCE${officeParam}`).catch(() => null),
      ]);

    setHcs(Array.isArray(hcRes) ? hcRes : []);
    setOtcs(Array.isArray(otcRes) ? otcRes : []);
    setLrs(Array.isArray(lrRes) ? lrRes : []);
    setVendors(Array.isArray(vendRes) ? vendRes : []);
    setDrivers(Array.isArray(drvRes) ? drvRes : []);
    setVehicles([...(Array.isArray(cvRes) ? cvRes : []), ...(Array.isArray(mvRes) ? mvRes : [])]);
    setAccounts(Array.isArray(accRes) ? accRes : []);
    setBankAccounts(Array.isArray(bankRes) ? bankRes : []);
    setEmployees(Array.isArray(empRes) ? empRes : []);
    setNextSeriesNumber(serRes?.next_number_formatted || "");
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const cashAccountId = useMemo(() => {
    const c = accounts.find((a) => a.code === "ACC_CASH") || accounts.find((a) => a.code === "ACC_PETTY_CASH");
    return c ? String(c.id) : "";
  }, [accounts]);

  const defaultBankAccId = useMemo(() => {
    const def = bankAccounts.find((b) => b.is_default && b.is_active) || bankAccounts.find((b) => b.is_active) || bankAccounts[0];
    return def ? String(def.id) : "";
  }, [bankAccounts]);

  const resolveCreditAccountForTx = useCallback(
    (txType: string, bankId: string, empId: string) => {
      if (txType === "CASH_PAYMENT") return cashAccountId;
      if (txType === "STAFF_PAYMENT") {
        const emp = employees.find((e) => String(e.id) === empId);
        if (emp?.imprest_account_id) return String(emp.imprest_account_id);
        const impAcc = accounts.find((a) => String(a.employee_id) === empId || a.code === `EMP_IMP_${String(empId).padStart(4, "0")}`);
        return impAcc ? String(impAcc.id) : "";
      }
      const bank = bankAccounts.find((b) => String(b.id) === bankId);
      return bank?.account_id ? String(bank.account_id) : "";
    },
    [accounts, bankAccounts, cashAccountId, employees]
  );

  const resetForm = () => {
    const crAcc = resolveCreditAccountForTx("BANK_PAYMENT", defaultBankAccId, "");
    setEditingItem(null);
    setLinkedHcContext(null);
    setFormData({
      advance_date: new Date().toISOString().split("T")[0],
      transaction_type: "BANK_PAYMENT",
      payment_type: "TRIP_ADVANCE",
      advance_number: "",
      lr_id: "",
      hire_challan_id: "",
      own_truck_challan_id: "",
      voucher_type: "PAYMENT_ADVANCE",
      vendor_id: "",
      vehicle_number: "",
      driver_id: "",
      driver_name: "",
      debit_account_id: "",
      driver_account_id: "",
      employee_id: "",
      company_bank_account_id: defaultBankAccId,
      instrument_type: "NEFT",
      instrument_number: "",
      remarks: "",
    });
    setLines([
      { account_id: "", ref_no: "", dr_cr: "DR", amount: "" },
      { account_id: crAcc, ref_no: "", dr_cr: "CR", amount: "" },
    ]);
  };

  const refreshNextSeries = useCallback(async () => {
    const activeOff = getActiveOffice();
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const serRes = await apiClient<any>(`/api/v1/settings/series/check/TRIP_ADVANCE${officeParam}`).catch(() => null);
    setNextSeriesNumber(serRes?.next_number_formatted || "");
  }, []);

  const openCreateForm = () => {
    resetForm();
    setIsFormOpen(true);
    const wasLoaded = lookupsLoadedRef.current;
    fetchLookups();
    if (wasLoaded) refreshNextSeries();
  };

  const openEditForm = (adv: TripAdvanceRecord) => {
    fetchLookups();
    setEditingItem(adv);
    setLinkedHcContext(null);
    if (adv.hire_challan_id) {
      apiClient<TripContextByHC>(`/api/v1/fleet/trip-context/by-hc/${adv.hire_challan_id}?lite=true`)
        .then((ctx) => setLinkedHcContext(ctx))
        .catch(() => {});
    }
    setFormData({
      advance_date: adv.advance_date,
      transaction_type: adv.transaction_type || "BANK_PAYMENT",
      payment_type: adv.payment_type || "TRIP_ADVANCE",
      advance_number: adv.advance_number,
      lr_id: adv.lr_id ? String(adv.lr_id) : "",
      hire_challan_id: adv.hire_challan_id ? String(adv.hire_challan_id) : "",
      own_truck_challan_id: (adv as any).own_truck_challan_id ? String((adv as any).own_truck_challan_id) : "",
      voucher_type: (adv as any).voucher_type || "PAYMENT_ADVANCE",
      vendor_id: adv.vendor_id ? String(adv.vendor_id) : "",
      vehicle_number: adv.vehicle_number,
      driver_id: adv.driver_id ? String(adv.driver_id) : "",
      driver_name: adv.driver_name || "",
      debit_account_id: adv.debit_account_id ? String(adv.debit_account_id) : "",
      driver_account_id: adv.driver_account_id ? String(adv.driver_account_id) : "",
      employee_id: adv.employee_id ? String(adv.employee_id) : "",
      company_bank_account_id: adv.company_bank_account_id ? String(adv.company_bank_account_id) : defaultBankAccId,
      instrument_type: adv.instrument_type || "NEFT",
      instrument_number: adv.instrument_number || "",
      remarks: adv.remarks || "",
    });

    if (adv.lines && adv.lines.length >= 2) {
      setLines(
        adv.lines.map((l) => ({
          account_id: String(l.account_id),
          ref_no: l.ref_no || "",
          dr_cr: l.dr_cr,
          amount: String(l.amount),
        }))
      );
    } else {
      const crAcc = resolveCreditAccountForTx(
        adv.transaction_type || "BANK_PAYMENT",
        adv.company_bank_account_id ? String(adv.company_bank_account_id) : defaultBankAccId,
        adv.employee_id ? String(adv.employee_id) : ""
      );
      setLines([
        {
          account_id: adv.debit_account_id ? String(adv.debit_account_id) : "",
          ref_no: adv.hc_number || "",
          dr_cr: "DR",
          amount: String(adv.advance_amount),
        },
        {
          account_id: crAcc,
          ref_no: adv.instrument_number || "",
          dr_cr: "CR",
          amount: String(adv.advance_amount),
        },
      ]);
    }
    setIsFormOpen(true);
  };

  const findDriverAccount = useCallback(
    (driverIdStr?: string, driverName?: string) => {
      if (!driverIdStr && !driverName) return undefined;
      const padded4 = driverIdStr ? driverIdStr.padStart(4, "0") : "";
      const normName = (driverName || "").trim().toLowerCase();
      return accounts.find(
        (a) =>
          (driverIdStr && String(a.driver_id || "") === driverIdStr) ||
          (driverIdStr && (a.code === `DRV_${driverIdStr}` || a.code === `DRV_${padded4}` || a.code === `DRV-${padded4}`)) ||
          (normName && (a.name.toLowerCase() === `driver - ${normName}` || a.name.toLowerCase() === normName))
      );
    },
    [accounts]
  );

  const ensureContextLookups = useCallback((ctx: TripContextByHC) => {
    setHcs((prev) => {
      if (prev.some((h) => Number(h.id) === Number(ctx.hc_id))) return prev;
      return [
        {
          id: ctx.hc_id,
          challan_number: ctx.challan_number,
          challan_date: ctx.challan_date,
          vehicle_number: ctx.vehicle_number,
          vendor_id: ctx.vendor_id,
          vendor_name: ctx.vendor_name,
          driver_id: ctx.driver_id,
          driver_name: ctx.driver_name,
          lr_id: ctx.lrs?.[0]?.id ?? null,
        },
        ...prev,
      ];
    });
    const additions: any[] = [];
    if (ctx.driver_account_id && ctx.driver_account_name) {
      additions.push({
        id: ctx.driver_account_id,
        name: ctx.driver_account_name,
        code: ctx.driver_account_code || (ctx.driver_id ? `DRV_${String(ctx.driver_id).padStart(4, "0")}` : ""),
        driver_id: ctx.driver_id,
      });
    }
    if (ctx.vendor_account_id && ctx.vendor_account_name) {
      additions.push({
        id: ctx.vendor_account_id,
        name: ctx.vendor_account_name,
        code: ctx.vendor_account_code || (ctx.vendor_id ? `VEND_${String(ctx.vendor_id).padStart(4, "0")}` : ""),
        vendor_id: ctx.vendor_id,
      });
    }
    if (additions.length > 0) {
      setAccounts((prev) => {
        const existingIds = new Set(prev.map((a) => Number(a.id)));
        const missing = additions.filter((a) => !existingIds.has(Number(a.id)));
        return missing.length > 0 ? [...prev, ...missing] : prev;
      });
    }
  }, []);

  // Cascade handlers: LR only resolves HC; HC is always fetched to autofill trip, party, driver & DR ledger
  const handleSelectHC = async (hcIdStr: string, preserveLrId?: string, activeReqId?: number) => {
    const reqId = activeReqId ?? ++contextRequestRef.current;
    if (!hcIdStr) {
      setLinkedHcContext(null);
      setIsLoadingContext(false);
      setFormData((prev) => ({
        ...prev,
        hire_challan_id: "",
        ...(preserveLrId !== undefined ? { lr_id: preserveLrId } : {}),
      }));
      return;
    }

    // Immediate optimistic fill from already-loaded HC row while backend context loads
    const localHc = hcs.find((h) => String(h.id) === hcIdStr);
    if (localHc) {
      const localDrvId = localHc.driver_id ? String(localHc.driver_id) : "";
      const localDrvName = localHc.driver_name || "";
      const localDrvAcc = findDriverAccount(localDrvId, localDrvName);
      const localDrvAccId = localDrvAcc ? String(localDrvAcc.id) : "";
      const localLrId = preserveLrId || (localHc.lr_id ? String(localHc.lr_id) : "");
      setFormData((prev) => ({
        ...prev,
        hire_challan_id: hcIdStr,
        lr_id: localLrId || prev.lr_id,
        vendor_id: localHc.vendor_id ? String(localHc.vendor_id) : "",
        vehicle_number: localHc.vehicle_number || prev.vehicle_number,
        driver_id: localDrvId,
        driver_name: localDrvName,
        driver_account_id: localDrvAccId,
        debit_account_id: localDrvAccId || prev.debit_account_id,
      }));
      if (localDrvAccId || localHc.challan_number) {
        setLines((prev) =>
          prev.map((row, idx) =>
            idx === 0
              ? {
                  ...row,
                  account_id: localDrvAccId || row.account_id,
                  ref_no: localHc.challan_number || row.ref_no,
                }
              : row
          )
        );
      }
    } else {
      setFormData((prev) => ({
        ...prev,
        hire_challan_id: hcIdStr,
        ...(preserveLrId ? { lr_id: preserveLrId } : {}),
      }));
    }

    setIsLoadingContext(true);
    try {
      const ctx = await apiClient<TripContextByHC>(`/api/v1/fleet/trip-context/by-hc/${hcIdStr}?lite=true`);
      if (reqId !== contextRequestRef.current) return;
      ensureContextLookups(ctx);
      setLinkedHcContext(ctx);
      const suggestedDrAcc = ctx.driver_account_id
        ? String(ctx.driver_account_id)
        : ctx.vendor_account_id
        ? String(ctx.vendor_account_id)
        : "";
      const firstLr = preserveLrId || (ctx.lrs?.[0]?.id ? String(ctx.lrs[0].id) : "");
      setFormData((prev) => ({
        ...prev,
        hire_challan_id: hcIdStr,
        lr_id: firstLr || prev.lr_id,
        vendor_id: ctx.vendor_id ? String(ctx.vendor_id) : "",
        vehicle_number: ctx.vehicle_number || prev.vehicle_number,
        driver_id: ctx.driver_id ? String(ctx.driver_id) : "",
        driver_name: ctx.driver_name || "",
        driver_account_id: ctx.driver_account_id ? String(ctx.driver_account_id) : "",
        debit_account_id: suggestedDrAcc,
      }));
      setLines((prev) =>
        prev.map((row, idx) =>
          idx === 0
            ? {
                ...row,
                account_id: suggestedDrAcc || "",
                ref_no: ctx.challan_number || row.ref_no,
              }
            : row
        )
      );
    } catch (err: any) {
      if (reqId !== contextRequestRef.current) return;
      toast.error(err.message || "Failed to load Hire Challan context.");
    } finally {
      if (reqId === contextRequestRef.current) {
        setIsLoadingContext(false);
      }
    }
  };

  const handleSelectLR = async (lrIdStr: string) => {
    const reqId = ++contextRequestRef.current;
    if (!lrIdStr) {
      setFormData((prev) => ({ ...prev, lr_id: "" }));
      return;
    }

    setFormData((prev) => ({ ...prev, lr_id: lrIdStr }));

    // Resolve HC from already-loaded LR/HC lists first to skip the /by-lr network hop; then fetch HC for details
    const selectedLr = lrs.find((l) => String(l.id) === lrIdStr);
    let matchedHcId = selectedLr?.challan_id ? String(selectedLr.challan_id) : "";
    if (!matchedHcId) {
      const localHc = hcs.find((h) => {
        if (h.lr_id && String(h.lr_id) === lrIdStr) return true;
        const items = [...(h.loading_expenses || []), ...(h.unloading_expenses || [])];
        return items.some(
          (it: any) =>
            it &&
            typeof it === "object" &&
            (String(it.lr_id || "") === lrIdStr ||
              (selectedLr?.lr_number && String(it.lr_no || "").trim() === selectedLr.lr_number))
        );
      });
      if (localHc) matchedHcId = String(localHc.id);
    }

    if (matchedHcId) {
      await handleSelectHC(matchedHcId, lrIdStr, reqId);
      return;
    }

    setIsLoadingContext(true);
    try {
      const ctx = await apiClient<TripContextByLR>(`/api/v1/fleet/trip-context/by-lr/${lrIdStr}`);
      if (reqId !== contextRequestRef.current) return;
      const firstHc = ctx.hire_challans?.[0];
      if (firstHc) {
        setHcs((prev) => {
          if (prev.some((h) => Number(h.id) === Number(firstHc.id))) return prev;
          return [{ ...firstHc, lr_id: Number(lrIdStr) }, ...prev];
        });
        await handleSelectHC(String(firstHc.id), lrIdStr, reqId);
      } else {
        setLinkedHcContext(null);
        setFormData((prev) => ({ ...prev, lr_id: lrIdStr, hire_challan_id: "" }));
        toast.info("No Hire Challan linked to this LR. Please select HC or enter details manually.");
        setIsLoadingContext(false);
      }
    } catch {
      if (reqId !== contextRequestRef.current) return;
      setIsLoadingContext(false);
    }
  };

  useEffect(() => {
    const otcParam = searchParams.get("otc_id");
    if (!otcParam) return;
    resetForm();
    setIsFormOpen(true);
    const wasLoaded = lookupsLoadedRef.current;
    fetchLookups();
    if (wasLoaded) refreshNextSeries();
  }, [searchParams]);

  const handleSelectOTC = (otcIdStr: string) => {
    if (!otcIdStr) {
      setFormData((prev) => ({ ...prev, own_truck_challan_id: "", voucher_type: "PAYMENT_ADVANCE" }));
      return;
    }
    const otc = otcs.find((o) => String(o.id) === String(otcIdStr));
    if (!otc) return;
    const drvId = otc.driver_id ? String(otc.driver_id) : "";
    const drv = drivers.find((d) => String(d.id) === drvId);
    const drvAcc = accounts.find((a) => String(a.driver_id) === drvId);
    setLinkedHcContext(null);
    setFormData((prev) => ({
      ...prev,
      own_truck_challan_id: String(otc.id),
      hire_challan_id: "",
      voucher_type: "PAYMENT_ATD",
      lr_id: otc.lr_id ? String(otc.lr_id) : prev.lr_id,
      vehicle_number: otc.vehicle_number || prev.vehicle_number,
      vendor_id: "",
      driver_id: drvId,
      driver_name: drv?.name || otc.driver_name || "",
      driver_account_id: drvAcc ? String(drvAcc.id) : prev.driver_account_id,
      debit_account_id: drvAcc ? String(drvAcc.id) : prev.debit_account_id,
    }));
    if (drvAcc) {
      setLines((prev) => prev.map((row, idx) => (idx === 0 ? { ...row, account_id: String(drvAcc.id), ref_no: otc.otc_number } : row)));
    }
  };

  useEffect(() => {
    const otcParam = searchParams.get("otc_id");
    if (otcParam && isFormOpen && otcs.length > 0 && formData.own_truck_challan_id !== otcParam) {
      handleSelectOTC(otcParam);
    }
  }, [searchParams, isFormOpen, otcs]);

  const handleTransactionTypeChange = (txType: string) => {
    const newBankId = txType === "BANK_PAYMENT" ? formData.company_bank_account_id || defaultBankAccId : "";
    const crAcc = resolveCreditAccountForTx(txType, newBankId, formData.employee_id);
    setFormData((prev) => ({
      ...prev,
      transaction_type: txType,
      company_bank_account_id: newBankId,
      instrument_type: txType === "BANK_PAYMENT" ? prev.instrument_type || "NEFT" : "",
      instrument_number: txType === "BANK_PAYMENT" ? prev.instrument_number : "",
    }));
    if (crAcc) {
      setLines((prev) => prev.map((row, idx) => (idx === 1 ? { ...row, account_id: crAcc } : row)));
    }
  };

  const handleDebitAccountChange = (accIdStr: string) => {
    const acc = accounts.find((a) => String(a.id) === accIdStr);
    const drvId = acc?.driver_id ? String(acc.driver_id) : formData.driver_id;
    const drvObj = drivers.find((d) => String(d.id) === drvId);
    setFormData((prev) => ({
      ...prev,
      debit_account_id: accIdStr,
      driver_id: drvId,
      driver_name: drvObj?.name || prev.driver_name,
      driver_account_id: acc?.driver_id ? accIdStr : prev.driver_account_id,
    }));
    setLines((prev) => prev.map((row, idx) => (idx === 0 ? { ...row, account_id: accIdStr } : row)));
  };

  const handleLineChange = (index: number, patch: Partial<DrCrRow>) => {
    setLines((prev) => {
      const next = prev.map((r, i) => (i === index ? { ...r, ...patch } : r));
      // Convenience: if editing Row 0 amount and there are only 2 rows & Row 1 is empty or previously synced, mirror amount
      if (index === 0 && patch.amount !== undefined && next.length === 2) {
        const oldAmt = prev[0].amount;
        if (!next[1].amount || next[1].amount === oldAmt) {
          next[1] = { ...next[1], amount: patch.amount };
        }
      }
      return next;
    });
  };

  const applyQuickAdvanceAmount = (val: number, mode: "set" | "add" = "set") => {
    setLines((prev) => {
      const currentDr = parseFloat(prev[0]?.amount || "0") || 0;
      const nextVal = mode === "add" ? currentDr + val : val;
      const formatted = nextVal > 0 ? String(Number(nextVal.toFixed(2))) : "";
      return prev.map((row, idx) => {
        if (idx === 0) return { ...row, amount: formatted };
        if (idx === 1 && prev.length === 2) return { ...row, amount: formatted };
        return row;
      });
    });
  };

  const lrOptions = useMemo(
    () => [
      { value: "", label: "— None —" },
      ...lrs.map((l) => ({
        value: String(l.id),
        label: `${l.lr_number}${l.vehicle_number ? ` · ${l.vehicle_number}` : ""}`,
      })),
    ],
    [lrs]
  );

  const hcOptions = useMemo(
    () => [
      { value: "", label: "— None —" },
      ...hcs.map((h) => ({
        value: String(h.id),
        label: `${h.challan_number} · ${h.vehicle_number}`,
      })),
    ],
    [hcs]
  );

  const vehicleOptions = useMemo(
    () =>
      Array.from(new Set(vehicles.map((v) => v.vehicle_number))).map((vn) => ({
        value: vn,
        label: vn,
      })),
    [vehicles]
  );

  const vendorOptions = useMemo(
    () => [
      { value: "", label: "— None —" },
      ...vendors.map((v) => ({ value: String(v.id), label: v.name })),
    ],
    [vendors]
  );

  const driverOptions = useMemo(
    () => [
      { value: "", label: "— Select Driver —" },
      ...drivers.map((d) => ({ value: String(d.id), label: d.name })),
    ],
    [drivers]
  );

  const accountOptions = useMemo(
    () =>
      accounts.map((a) => ({
        value: String(a.id),
        label: `${a.name}${a.code ? ` [${a.code}]` : ""}`,
      })),
    [accounts]
  );

  const crAccountOptions = useMemo(() => {
    const bankAccIds = new Set(
      bankAccounts
        .filter((b) => b.is_active !== false && b.account_id)
        .map((b) => String(b.account_id))
    );
    const empImprestAccIds = new Set(
      employees
        .filter((e) => e.imprest_account_id)
        .map((e) => String(e.imprest_account_id))
    );

    const matched = accounts.filter((a) => {
      const idStr = String(a.id);
      const code = (a.code || "").toUpperCase();
      const subName = (a.subgroup_name || "").toLowerCase();
      return (
        bankAccIds.has(idStr) ||
        empImprestAccIds.has(idStr) ||
        Boolean(a.employee_id) ||
        code.startsWith("EMP_IMP_") ||
        subName.includes("imprest")
      );
    });

    const opts = matched.map((a) => ({
      value: String(a.id),
      label: `${a.name}${a.code ? ` [${a.code}]` : ""}`,
    }));

    // Ensure any active CompanyBankAccount linked account_id is present even if accounts list omitted it
    const existingVals = new Set(opts.map((o) => o.value));
    for (const b of bankAccounts) {
      if (b.is_active !== false && b.account_id && !existingVals.has(String(b.account_id))) {
        opts.push({
          value: String(b.account_id),
          label: `${b.bank_name} (${String(b.account_number || "").slice(-4)})`,
        });
        existingVals.add(String(b.account_id));
      }
    }
    return opts;
  }, [accounts, bankAccounts, employees]);

  const bankAccountOptions = useMemo(
    () =>
      bankAccounts.map((b) => ({
        value: String(b.id),
        label: `${b.bank_name} (${b.account_number.slice(-4)})`,
      })),
    [bankAccounts]
  );

  const employeeOptions = useMemo(
    () =>
      employees.map((emp) => ({
        value: String(emp.id),
        label: `${emp.name}${emp.employee_code ? ` (${emp.employee_code})` : ""}`,
        subLabel: emp.is_imprest_active
          ? `Bal: ${formatCurrency(emp.current_imprest_balance || 0)}`
          : "No Imprest",
      })),
    [employees]
  );

  // Dr/Cr totals calculation
  const { drTotal, crTotal, balanceDiff, isBalanced } = useMemo(() => {
    let dr = 0;
    let cr = 0;
    for (const ln of lines) {
      const val = parseFloat(ln.amount) || 0;
      if (ln.dr_cr === "DR") dr += val;
      else cr += val;
    }
    const diff = Number((cr - dr).toFixed(2));
    return {
      drTotal: Number(dr.toFixed(2)),
      crTotal: Number(cr.toFixed(2)),
      balanceDiff: diff,
      isBalanced: dr > 0 && cr > 0 && Math.abs(diff) < 0.01,
    };
  }, [lines]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.vehicle_number.trim()) {
      toast.error("Vehicle number is required.");
      return;
    }
    if (!isBalanced) {
      toast.error("Dr Total and Cr Total must be greater than zero and exactly balanced.");
      return;
    }
    const validLines = lines.filter((l) => l.account_id && (parseFloat(l.amount) || 0) > 0);
    if (validLines.length < 2) {
      toast.error("Please select ledger accounts for both Debit and Credit rows.");
      return;
    }

    const pmode =
      formData.transaction_type === "CASH_PAYMENT"
        ? "CASH"
        : formData.transaction_type === "STAFF_PAYMENT"
        ? "STAFF_IMPREST"
        : formData.instrument_type === "UPI"
        ? "UPI"
        : "BANK_TRANSFER";

    const payload: any = {
      advance_date: formData.advance_date,
      transaction_type: formData.transaction_type,
      payment_type: formData.payment_type,
      payment_mode: pmode,
      advance_amount: drTotal,
      vehicle_number: formData.vehicle_number.trim().toUpperCase(),
      lr_id: formData.lr_id ? Number(formData.lr_id) : null,
      hire_challan_id: formData.hire_challan_id ? Number(formData.hire_challan_id) : null,
      own_truck_challan_id: formData.own_truck_challan_id ? Number(formData.own_truck_challan_id) : null,
      voucher_type: formData.own_truck_challan_id ? "PAYMENT_ATD" : (formData.voucher_type || "PAYMENT_ADVANCE"),
      vendor_id: formData.vendor_id ? Number(formData.vendor_id) : null,
      driver_id: formData.driver_id ? Number(formData.driver_id) : null,
      driver_name: formData.driver_name || null,
      debit_account_id: formData.debit_account_id ? Number(formData.debit_account_id) : Number(validLines[0].account_id),
      driver_account_id: formData.driver_account_id ? Number(formData.driver_account_id) : null,
      employee_id: formData.employee_id ? Number(formData.employee_id) : null,
      company_bank_account_id: formData.company_bank_account_id ? Number(formData.company_bank_account_id) : null,
      instrument_type: formData.transaction_type === "BANK_PAYMENT" ? formData.instrument_type : null,
      instrument_number: formData.transaction_type === "BANK_PAYMENT" ? formData.instrument_number : null,
      remarks: formData.remarks || null,
      lines: validLines.map((l) => ({
        account_id: Number(l.account_id),
        ref_no: l.ref_no || null,
        dr_cr: l.dr_cr,
        amount: parseFloat(l.amount),
      })),
    };

    if (!editingItem && formData.advance_number.trim()) {
      payload.advance_number = formData.advance_number.trim();
    }

    setIsSaving(true);
    try {
      let saved: TripAdvanceRecord;
      if (editingItem) {
        saved = await apiClient<TripAdvanceRecord>(`/api/v1/fleet/trip-advances/${editingItem.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success(`Trip Advance ${saved.advance_number} updated.`);
      } else {
        saved = await apiClient<TripAdvanceRecord>("/api/v1/fleet/trip-advances", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success(`Trip Advance ${saved.advance_number} generated.`);
      }
      setIsFormOpen(false);
      resetForm();
      await Promise.all([fetchData(), refreshNextSeries()]);
      setViewItem(saved);
    } catch (err: any) {
      toast.error(err.message || "Failed to save trip advance.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleSettle = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settleItem) return;
    try {
      await apiClient(`/api/v1/fleet/trip-advances/${settleItem.id}/settle`, {
        method: "POST",
        body: JSON.stringify({
          settled_amount: parseFloat(settleAmount) || 0,
          remarks: settleNotes,
        }),
      });
      toast.success(`Settled advance ${settleItem.advance_number}.`);
      setSettleItem(null);
      setSettleAmount("");
      setSettleNotes("");
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to settle trip advance.");
    }
  };

  const handleVoid = async () => {
    if (!voidItem) return;
    try {
      await apiClient(`/api/v1/fleet/trip-advances/${voidItem.id}/void`, {
        method: "POST",
        body: JSON.stringify({ reason: voidReason || "Voided by user" }),
      });
      toast.success(`Trip Advance ${voidItem.advance_number} voided.`);
      setVoidItem(null);
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to void trip advance.");
    }
  };

  const filteredData = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return data;
    return data.filter(
      (r) =>
        r.advance_number.toLowerCase().includes(q) ||
        r.vehicle_number.toLowerCase().includes(q) ||
        (r.driver_name || "").toLowerCase().includes(q) ||
        (r.hc_number || "").toLowerCase().includes(q) ||
        ((r as any).otc_number || "").toLowerCase().includes(q) ||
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
      "Advance #",
      "Date",
      "HC #",
      "LR #",
      "Vendor",
      "Vehicle",
      "Driver",
      "Transaction Type",
      "Payment Type",
      "Advance Amount",
      "Settled Amount",
      "Balance Due",
      "Status",
    ];
    const rows = filteredData.map((r) => [
      r.advance_number,
      r.advance_date,
      r.hc_number || "",
      r.lr_number || "",
      `"${(r.vendor_name || "").replace(/"/g, '""')}"`,
      r.vehicle_number,
      `"${(r.driver_name || "").replace(/"/g, '""')}"`,
      r.transaction_type,
      r.payment_type,
      r.advance_amount,
      r.settled_amount,
      r.balance_due,
      r.status,
    ]);
    const csv = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const link = document.createElement("a");
    link.setAttribute("href", encodeURI(csv));
    link.setAttribute("download", `Trip_Advances_${new Date().toISOString().split("T")[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // KPIs
  const activeRows = filteredData.filter((d) => !d.is_void);
  const totalDisbursed = activeRows.reduce((sum, d) => sum + Number(d.advance_amount || 0), 0);
  const totalSettled = activeRows.reduce((sum, d) => sum + Number(d.settled_amount || 0), 0);
  const totalOutstanding = activeRows.reduce((sum, d) => sum + Number(d.balance_due || 0), 0);

  const columns: ColumnDef<TripAdvanceRecord>[] = [
    {
      key: "advance_number",
      header: "Trip Adv #",
      sortable: true,
      cell: (row) => (
        <div>
          <button
            type="button"
            onClick={() => setViewItem(row)}
            className="font-mono font-bold text-indigo-600 dark:text-indigo-400 hover:underline text-left"
          >
            {row.advance_number}
          </button>
          <div className="text-[11px] text-slate-500">{formatDate(row.advance_date)}</div>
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
      header: "Vendor (Dr)",
      cell: (row) => (
        <div className="text-xs max-w-[160px] truncate" title={row.vendor_name || ""}>
          <div className="font-medium text-slate-800 dark:text-slate-200">{row.vendor_name || "—"}</div>
          {row.debit_account_name && (
            <div className="text-[11px] text-slate-500 truncate">{row.debit_account_name}</div>
          )}
        </div>
      ),
    },
    {
      key: "transaction_type",
      header: "Trans & Mode",
      cell: (row) => {
        const txLabel =
          row.transaction_type === "CASH_PAYMENT"
            ? "Cash Payment"
            : row.transaction_type === "STAFF_PAYMENT"
            ? "Staff Imprest"
            : "Bank Payment";
        const TxIcon =
          row.transaction_type === "CASH_PAYMENT"
            ? Banknote
            : row.transaction_type === "STAFF_PAYMENT"
            ? Wallet
            : Landmark;
        return (
          <div className="text-xs">
            <div className="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200">
              <TxIcon className="w-3.5 h-3.5 text-indigo-500 dark:text-indigo-400 shrink-0" />
              <span>{txLabel}</span>
            </div>
            <div className="text-[11px] text-slate-500 font-mono mt-0.5">
              {(row.payment_type || "TRIP_ADVANCE").replaceAll("_", " ")}
              {row.instrument_number ? ` · ${row.instrument_number}` : ""}
            </div>
          </div>
        );
      },
    },
    {
      key: "advance_amount",
      header: "Advance (₹)",
      align: "right",
      isNumeric: true,
      sortable: true,
      cell: (row) => <span className="font-mono font-bold text-slate-900 dark:text-white">{formatCurrency(row.advance_amount)}</span>,
    },
    {
      key: "settled_amount",
      header: "Settled (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => <span className="font-mono text-emerald-600 dark:text-emerald-400 font-semibold">{formatCurrency(row.settled_amount)}</span>,
    },
    {
      key: "balance_due",
      header: "Balance Due (₹)",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <span className={`font-mono font-semibold ${Number(row.balance_due) > 0 ? "text-amber-600 dark:text-amber-400" : "text-slate-400"}`}>
          {formatCurrency(row.balance_due)}
        </span>
      ),
    },
    {
      key: "status",
      header: "Status",
      cell: (row) => (
        <StatusBadge
          status={row.status}
          variant={
            row.status === "SETTLED"
              ? "completed"
              : row.status === "VOIDED"
              ? "danger"
              : row.status === "OPEN"
              ? "pending"
              : "in_progress"
          }
        />
      ),
    },
  ];

  const rowActions: RowAction<TripAdvanceRecord>[] = [
    {
      label: "View / Print Voucher",
      icon: <Eye className="w-3.5 h-3.5" />,
      onClick: (row) => setViewItem(row),
    },
    {
      label: "Edit Voucher",
      icon: <Pencil className="w-3.5 h-3.5" />,
      hidden: (row) => row.is_void || row.status === "VOIDED",
      onClick: (row) => openEditForm(row),
    },
    {
      label: "Settle Balance",
      icon: <CheckCircle className="w-3.5 h-3.5" />,
      hidden: (row) => row.is_void || row.status === "SETTLED" || Number(row.balance_due) <= 0,
      onClick: (row) => {
        setSettleItem(row);
        setSettleAmount(String(row.balance_due));
      },
    },
    {
      label: "Void Voucher",
      icon: <Ban className="w-3.5 h-3.5" />,
      variant: "danger",
      hidden: (row) => row.is_void || Number(row.settled_amount) > 0,
      onClick: (row) => setVoidItem(row),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trip Advance Vouchers (TADV)"
        description="Disburse driver & trip advances via Bank, Cash, or Staff Imprest with balanced double-entry ledger postings."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "Trip Advance" },
        ]}
        primaryAction={{
          label: "New Trip Advance",
          icon: <Plus className="w-4 h-4" />,
          onClick: openCreateForm,
        }}
        secondaryActions={[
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

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Total Advances Disbursed"
          value={formatCurrency(totalDisbursed)}
          subtext={`${activeRows.length} active vouchers`}
          icon={<Wallet className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />}
        />
        <KpiCard
          title="Settled via Trip Sheets"
          value={formatCurrency(totalSettled)}
          subtext="Adjusted against trip expenses"
          icon={<CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />}
        />
        <KpiCard
          title="Open / Recoverable Due"
          value={formatCurrency(totalOutstanding)}
          subtext="Pending driver settlement"
          icon={<Clock className="w-4 h-4 text-amber-600 dark:text-amber-400" />}
        />
        <KpiCard
          title="Open Vouchers"
          value={`${activeRows.filter((a) => a.status !== "SETTLED").length}`}
          subtext="Awaiting trip expense settlement"
          icon={<FileText className="w-4 h-4 text-blue-600 dark:text-blue-400" />}
        />
      </div>

      <FilterBar
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        searchPlaceholder="Search Adv #, HC #, LR #, vehicle, driver, vendor..."
        filters={[
          {
            id: "tx",
            label: "Trans Type",
            value: txFilter,
            onChange: setTxFilter,
            options: [{ value: "ALL", label: "All Trans Types" }, ...TRANSACTION_TYPE_OPTIONS],
          },
          {
            id: "status",
            label: "Status",
            value: statusFilter,
            onChange: setStatusFilter,
            options: [
              { value: "ALL", label: "All Active" },
              { value: "OPEN", label: "Open" },
              { value: "PARTIALLY_SETTLED", label: "Partially Settled" },
              { value: "SETTLED", label: "Settled" },
              { value: "VOIDED", label: "Voided" },
            ],
          },
        ]}
        extraControls={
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
        }
        onClear={() => {
          setSearchQuery("");
          setTxFilter("ALL");
          setStatusFilter("ALL");
          setFromDate("");
          setToDate("");
        }}
        hasActiveFilters={Boolean(searchQuery || txFilter !== "ALL" || statusFilter !== "ALL" || fromDate || toDate)}
      />

      <DataTable
        columns={columns}
        data={filteredData}
        actions={rowActions}
        isLoading={isLoading}
        searchable={false}
        enableColumnToggle
        tableId="fleet-trip-advances"
        emptyMessage={
          searchQuery || txFilter !== "ALL" || statusFilter !== "ALL" || fromDate || toDate
            ? "No matching Trip Advance vouchers"
            : "No Trip Advance vouchers yet"
        }
        emptySubtext={
          searchQuery || txFilter !== "ALL" || statusFilter !== "ALL" || fromDate || toDate
            ? "Try broadening your search terms or clearing active date and status filters."
            : "Disburse advances against Hire Challans or LRs via Bank, Cash, or Staff Imprest."
        }
        emptyAction={
          searchQuery || txFilter !== "ALL" || statusFilter !== "ALL" || fromDate || toDate
            ? {
                label: "Reset Filters",
                onClick: () => {
                  setSearchQuery("");
                  setTxFilter("ALL");
                  setStatusFilter("ALL");
                  setFromDate("");
                  setToDate("");
                },
              }
            : {
                label: "New Trip Advance",
                onClick: openCreateForm,
              }
        }
      />

      {/* Create / Edit Trip Advance Voucher Workspace */}
      <EntityDrawer
        isOpen={isFormOpen}
        onClose={() => {
          setIsFormOpen(false);
          resetForm();
        }}
        title={editingItem ? `Edit Trip Advance · ${editingItem.advance_number}` : "New Trip Advance Voucher (TADV)"}
        description="Link Hire Challan / LR, select payment source, and post balanced Dr/Cr ledger entries."
        badge={editingItem ? editingItem.status : nextSeriesNumber || "AUTO"}
        contextLabel={editingItem ? "Edit Voucher" : "Trip Advance Voucher"}
        icon={Wallet}
        width="full"
        footer={
          <FormActionBar
            submitForm="trip-advance-form"
            onCancel={() => {
              setIsFormOpen(false);
              resetForm();
            }}
            submitLabel={editingItem ? "Update & Print Voucher" : "Generate Advance Voucher"}
            isSubmitting={isSaving}
            submitDisabled={!isBalanced}
            summary={
              <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-600 dark:text-slate-400">
                <span>
                  Voucher Total:{" "}
                  <strong className="font-mono text-sm text-slate-900 dark:text-white">
                    {formatCurrency(drTotal)}
                  </strong>
                </span>
                {drTotal > 0 && (
                  <span className="text-[11px] text-slate-500 dark:text-slate-400">
                    ({numberToIndianWords(drTotal)})
                  </span>
                )}
                {!isBalanced && (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-md bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-800/60 text-amber-700 dark:text-amber-300 font-semibold text-[11px]">
                    Balance Dr &amp; Cr to save
                  </span>
                )}
              </div>
            }
          />
        }
      >
        <form id="trip-advance-form" onSubmit={handleSubmit} className="space-y-6">
          {/* Card 1: Voucher Header & Payment Source */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-start gap-2.5">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                  1
                </span>
                <div>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                    Payment Source &amp; Voucher Details
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Select how funds are disbursed and verify the auto-allocated voucher sequence.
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

            {/* Payment Source Selector Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {TRANSACTION_TYPE_OPTIONS.map((opt) => {
                const active = formData.transaction_type === opt.value;
                const hint =
                  opt.value === "BANK_PAYMENT"
                    ? "NEFT, RTGS, UPI or Cheque from company bank"
                    : opt.value === "CASH_PAYMENT"
                    ? "Disburse directly from cash / petty cash ledger"
                    : "Pay from employee staff imprest float";
                return (
                  <button
                    key={opt.value}
                    type="button"
                    onClick={() => handleTransactionTypeChange(opt.value)}
                    className={cn(
                      "p-3.5 rounded-xl border text-left transition-all cursor-pointer flex items-start gap-3 shadow-2xs",
                      active
                        ? "bg-indigo-50/80 dark:bg-indigo-950/40 border-indigo-500 dark:border-indigo-500/80 ring-1 ring-indigo-500/20"
                        : "bg-slate-50/60 dark:bg-[#101013] border-slate-200 dark:border-[#2B2E42] hover:bg-slate-100/70 dark:hover:bg-[#1A1D2B]"
                    )}
                  >
                    <div
                      className={cn(
                        "w-8 h-8 rounded-lg flex items-center justify-center shrink-0 border",
                        active
                          ? "bg-indigo-600 text-white border-indigo-700"
                          : "bg-white dark:bg-[#17171B] text-slate-500 dark:text-slate-400 border-slate-200 dark:border-[#303036]"
                      )}
                    >
                      {opt.value === "BANK_PAYMENT" && <Landmark className="w-4 h-4" />}
                      {opt.value === "CASH_PAYMENT" && <Banknote className="w-4 h-4" />}
                      {opt.value === "STAFF_PAYMENT" && <Wallet className="w-4 h-4" />}
                    </div>
                    <div className="min-w-0">
                      <div
                        className={cn(
                          "text-xs font-bold",
                          active ? "text-indigo-900 dark:text-indigo-200" : "text-slate-800 dark:text-slate-200"
                        )}
                      >
                        {opt.label}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 leading-snug">
                        {hint}
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Voucher Date <span className="text-rose-500">*</span>
                </label>
                <Input
                  type="date"
                  required
                  value={formData.advance_date}
                  onChange={(e) => setFormData({ ...formData, advance_date: e.target.value })}
                />
              </div>

              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                    Voucher #
                  </label>
                  <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-[#101013] px-1.5 py-0.5 rounded border border-slate-200 dark:border-[#2B2E42]">
                    <Lock className="w-2.5 h-2.5" /> Auto / Locked
                  </span>
                </div>
                <div className="relative">
                  <Input
                    value={editingItem ? editingItem.advance_number : nextSeriesNumber || "Auto-generated"}
                    disabled
                    readOnly
                    tabIndex={-1}
                    className="pr-9 bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 border-slate-200 dark:border-[#27272E] font-mono font-bold cursor-not-allowed select-none"
                  />
                  <Lock className="w-3.5 h-3.5 text-slate-400 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Payment Type <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  portal
                  value={formData.payment_type}
                  onChange={(val) => setFormData({ ...formData, payment_type: String(val) })}
                  options={PAYMENT_TYPE_OPTIONS}
                  placeholder="Select type..."
                />
              </div>

              {formData.transaction_type === "BANK_PAYMENT" && (
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Company Bank
                  </label>
                  <SearchableSelect
                    portal
                    value={formData.company_bank_account_id}
                    onChange={(val) => {
                      const bId = String(val);
                      const crAcc = resolveCreditAccountForTx("BANK_PAYMENT", bId, formData.employee_id);
                      setFormData((prev) => ({ ...prev, company_bank_account_id: bId }));
                      if (crAcc) setLines((prev) => prev.map((r, i) => (i === 1 ? { ...r, account_id: crAcc } : r)));
                    }}
                    options={bankAccountOptions}
                    placeholder="Select bank..."
                  />
                </div>
              )}

              {formData.transaction_type === "CASH_PAYMENT" && (
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Cash Ledger (Auto Cr)
                  </label>
                  <Input
                    value={accounts.find((a) => String(a.id) === cashAccountId)?.name || "Cash in Hand (ACC_CASH)"}
                    disabled
                    readOnly
                    tabIndex={-1}
                    className="bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 border-slate-200 dark:border-[#27272E] font-medium cursor-not-allowed"
                  />
                </div>
              )}

              {formData.transaction_type === "STAFF_PAYMENT" && (
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Staff Imprest Account
                  </label>
                  <SearchableSelect
                    portal
                    value={formData.employee_id}
                    onChange={(val) => {
                      const eId = String(val);
                      const crAcc = resolveCreditAccountForTx("STAFF_PAYMENT", "", eId);
                      setFormData((prev) => ({ ...prev, employee_id: eId }));
                      if (crAcc) setLines((prev) => prev.map((r, i) => (i === 1 ? { ...r, account_id: crAcc } : r)));
                    }}
                    options={employeeOptions}
                    placeholder="Select staff..."
                  />
                </div>
              )}
            </div>

            {formData.transaction_type === "BANK_PAYMENT" ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Instrument Mode
                  </label>
                  <SearchableSelect
                    portal
                    value={formData.instrument_type}
                    onChange={(val) => setFormData({ ...formData, instrument_type: String(val) })}
                    options={INSTRUMENT_OPTIONS}
                    placeholder="Select mode..."
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Instrument / UTR No.
                  </label>
                  <Input
                    placeholder="Cheque / UTR / Ref No."
                    value={formData.instrument_number}
                    onChange={(e) => setFormData({ ...formData, instrument_number: e.target.value })}
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Remarks / Purpose
                  </label>
                  <Input
                    placeholder="Purpose, transit corridor, fuel stop, or voucher notes..."
                    value={formData.remarks}
                    onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                  />
                </div>
              </div>
            ) : (
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Remarks / Purpose
                </label>
                <Input
                  placeholder="Purpose, transit corridor, fuel stop, or voucher notes..."
                  value={formData.remarks}
                  onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                />
              </div>
            )}
          </div>

          {/* Card 2: Trip & Account Linkage */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-start gap-2.5">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                  2
                </span>
                <div>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                    Trip, Vehicle &amp; Party Linkage
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Selecting an LR resolves the Hire Challan, then Hire Challan populates vehicle, vendor, driver, and debit ledger.
                  </p>
                </div>
              </div>
              {isLoadingContext && (
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200 dark:border-indigo-800/60 text-[11px] font-semibold text-indigo-700 dark:text-indigo-300">
                  <RefreshCw className="w-3 h-3 animate-spin" />
                  Fetching HC details...
                </span>
              )}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  LR No. (Auto-fills HC)
                </label>
                <SearchableSelect
                  portal
                  value={formData.lr_id}
                  onChange={(val) => handleSelectLR(String(val))}
                  options={lrOptions}
                  placeholder="Select LR..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  HC No. (Auto-fills Party, Driver &amp; Truck)
                </label>
                <SearchableSelect
                  portal
                  value={formData.hire_challan_id}
                  onChange={(val) => handleSelectHC(String(val))}
                  options={hcOptions}
                  placeholder="Select Hire Challan..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-indigo-700 dark:text-indigo-300 block mb-1.5">
                  Own Truck Challan (ATD — Own Vehicle)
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
                  options={vehicleOptions}
                  placeholder="Select or type vehicle..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Vendor (Debit)
                </label>
                <SearchableSelect
                  portal
                  value={formData.vendor_id}
                  onChange={(val) => setFormData({ ...formData, vendor_id: String(val) })}
                  options={vendorOptions}
                  placeholder="Select vendor..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Driver
                </label>
                <SearchableSelect
                  portal
                  value={formData.driver_id}
                  onChange={(val) => {
                    const dId = String(val);
                    const drv = drivers.find((d) => String(d.id) === dId);
                    const drvAcc = findDriverAccount(dId, drv?.name);
                    setFormData((prev) => ({
                      ...prev,
                      driver_id: dId,
                      driver_name: drv?.name || "",
                      driver_account_id: drvAcc ? String(drvAcc.id) : "",
                      debit_account_id: drvAcc ? String(drvAcc.id) : prev.debit_account_id,
                    }));
                    if (drvAcc) {
                      setLines((prev) => prev.map((r, i) => (i === 0 ? { ...r, account_id: String(drvAcc.id) } : r)));
                    }
                  }}
                  options={driverOptions}
                  placeholder="Select driver..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Acc Name (Dr) · Syncs Row 1 <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  portal
                  value={formData.debit_account_id}
                  onChange={(val) => handleDebitAccountChange(String(val))}
                  options={accountOptions}
                  placeholder="Select debit ledger..."
                />
              </div>
            </div>

            {linkedHcContext && (
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200 dark:border-[#2B2E42] flex flex-wrap items-center justify-between gap-3 text-xs">
                <div className="flex flex-wrap items-center gap-3">
                  <span className="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200">
                    <Truck className="w-3.5 h-3.5 text-indigo-500" />
                    HC {linkedHcContext.challan_number}
                  </span>
                  {(linkedHcContext.from_location || linkedHcContext.to_location) && (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200/70 dark:border-indigo-800/60 text-indigo-700 dark:text-indigo-300 font-medium">
                      <Route className="w-3 h-3" />
                      {linkedHcContext.from_location || "Origin"} → {linkedHcContext.to_location || "Destination"}
                    </span>
                  )}
                  <span className="text-slate-500 dark:text-slate-400">
                    Prior Advances:{" "}
                    <strong className="font-mono text-slate-800 dark:text-slate-200">
                      {linkedHcContext.advances.length} ({formatCurrency(linkedHcContext.total_advance_amount || 0)})
                    </strong>
                  </span>
                </div>
                {linkedHcContext.driver_id && (
                  <span className="text-slate-500 dark:text-slate-400">
                    Driver Ledger Balance:{" "}
                    <strong className="font-mono text-amber-600 dark:text-amber-400">
                      {formatCurrency(linkedHcContext.driver_ledger_balance || 0)} {linkedHcContext.driver_ledger_balance_type}
                    </strong>
                  </span>
                )}
              </div>
            )}
          </div>

          {/* Card 3: Balanced Double-Entry Grid */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-start gap-2.5">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                  3
                </span>
                <div>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                    <span>Double-Entry Accounting Lines</span>
                    <Scale className="w-4 h-4 text-indigo-500" />
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Row 1 debits the receiver; Row 2+ credit your payment source(s).
                  </p>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
                <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                  Dr: <strong>{formatCurrency(drTotal)}</strong>
                </span>
                <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                  Cr: <strong>{formatCurrency(crTotal)}</strong>
                </span>
                <span
                  className={cn(
                    "px-2.5 py-1 rounded-lg font-bold border",
                    isBalanced
                      ? "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800"
                      : "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800"
                  )}
                >
                  {isBalanced ? "Balanced" : `Diff: ${formatCurrency(balanceDiff)}`}
                </span>
              </div>
            </div>

            {/* Quick Advance Amount Bar */}
            <div className="p-3.5 rounded-xl bg-slate-50/90 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42] flex flex-col lg:flex-row lg:items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2.5">
                <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 whitespace-nowrap">
                  Quick Amount (₹):
                </span>
                <div className="w-40">
                  <Input
                    type="number"
                    step="0.01"
                    min="0"
                    placeholder="0.00"
                    value={lines[0]?.amount ?? ""}
                    onChange={(e) => applyQuickAdvanceAmount(parseFloat(e.target.value) || 0, "set")}
                    className="h-9 text-sm font-mono font-bold text-right"
                  />
                </div>
                <div className="flex flex-wrap items-center gap-1.5">
                  {[1000, 2000, 5000, 10000].map((preset) => (
                    <button
                      key={preset}
                      type="button"
                      onClick={() => applyQuickAdvanceAmount(preset, "add")}
                      className="px-2.5 py-1 rounded-lg text-[11px] font-mono font-semibold bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] text-slate-700 dark:text-slate-300 hover:border-indigo-400 hover:text-indigo-600 dark:hover:text-indigo-300 transition-colors cursor-pointer"
                    >
                      +₹{(preset / 1000).toFixed(0)}k
                    </button>
                  ))}
                </div>
              </div>
              {drTotal > 0 && (
                <div className="text-[11px] text-slate-600 dark:text-slate-400 font-medium">
                  In Words: <strong className="text-slate-900 dark:text-slate-200">{numberToIndianWords(drTotal)}</strong>
                </div>
              )}
            </div>

            <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-[#303036]">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50 dark:bg-[#101013] text-slate-600 dark:text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-200 dark:border-[#303036]">
                    <th className="p-2.5 text-left w-[42%]">Account Ledger (A/C of)</th>
                    <th className="p-2.5 text-left w-[22%]">Ref No.</th>
                    <th className="p-2.5 text-center w-[12%]">Dr / Cr</th>
                    <th className="p-2.5 text-right w-[18%]">Amount (₹)</th>
                    <th className="p-2.5 w-[6%]"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-[#27272E] bg-white dark:bg-[#17171B]">
                  {lines.map((row, idx) => (
                    <tr key={idx} className="hover:bg-slate-50/70 dark:hover:bg-[#1D1D24] transition-colors">
                      <td className="p-2">
                        <SearchableSelect
                          portal
                          size="sm"
                          value={row.account_id}
                          onChange={(val) => {
                            const accId = String(val);
                            handleLineChange(idx, { account_id: accId });
                            if (idx === 0) handleDebitAccountChange(accId);
                          }}
                          options={
                            row.dr_cr === "DR"
                              ? accountOptions
                              : row.account_id && !crAccountOptions.some((o) => o.value === String(row.account_id))
                              ? [
                                  ...accountOptions.filter((o) => o.value === String(row.account_id)),
                                  ...crAccountOptions,
                                ]
                              : crAccountOptions
                          }
                          placeholder={idx === 0 ? "Debit Account (Receiver)..." : "Credit Account (Bank / Staff Imprest)..."}
                        />
                      </td>
                      <td className="p-2">
                        <Input
                          placeholder="Ref / UTR / HC #"
                          value={row.ref_no}
                          onChange={(e) => handleLineChange(idx, { ref_no: e.target.value })}
                          className="h-9 text-xs"
                        />
                      </td>
                      <td className="p-2 text-center">
                        <span
                          className={cn(
                            "inline-block px-2.5 py-1 rounded-md font-mono font-bold text-[11px]",
                            row.dr_cr === "DR"
                              ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300"
                              : "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300"
                          )}
                        >
                          {row.dr_cr}
                        </span>
                      </td>
                      <td className="p-2">
                        <Input
                          type="number"
                          step="0.01"
                          min="0"
                          placeholder="0.00"
                          value={row.amount}
                          onChange={(e) => handleLineChange(idx, { amount: e.target.value })}
                          className="h-9 text-xs text-right font-mono font-semibold"
                        />
                      </td>
                      <td className="p-2 text-center">
                        {idx >= 2 && (
                          <button
                            type="button"
                            onClick={() => setLines((prev) => prev.filter((_, i) => i !== idx))}
                            className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg cursor-pointer"
                            title="Remove credit row"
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

            <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() =>
                  setLines((prev) => [...prev, { account_id: "", ref_no: "", dr_cr: "CR", amount: "" }])
                }
              >
                <Plus className="w-3.5 h-3.5 mr-1" /> Add Credit Split Row
              </Button>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                Split advances across multiple sources (e.g. Bank + Cash) using additional Credit rows.
              </span>
            </div>
          </div>
        </form>
      </EntityDrawer>

      {/* Settle Advance Drawer */}
      <EntityDrawer
        isOpen={Boolean(settleItem)}
        onClose={() => setSettleItem(null)}
        title={settleItem ? `Settle Advance · ${settleItem.advance_number}` : "Settle Advance"}
        description="Reconcile and adjust driver trip advance against cash return or trip expenses."
        badge={settleItem?.status}
        contextLabel="Advance Settlement"
        icon={CheckCircle2}
        footer={
          settleItem ? (
            <FormActionBar
              submitForm="trip-advance-settle-form"
              onCancel={() => setSettleItem(null)}
              submitLabel="Confirm Settlement"
              summary={
                <div className="text-xs text-slate-600 dark:text-slate-400">
                  Remaining Due After Settlement:{" "}
                  <strong className="font-mono text-slate-900 dark:text-white">
                    {formatCurrency(
                      Math.max(0, Number(settleItem.balance_due || 0) - (parseFloat(settleAmount) || 0))
                    )}
                  </strong>
                </div>
              }
            />
          ) : undefined
        }
      >
        {settleItem && (
          <form id="trip-advance-settle-form" onSubmit={handleSettle} className="space-y-5">
            <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-5 max-w-2xl">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42]">
                  <div className="text-[10px] font-bold uppercase text-slate-500">Vehicle</div>
                  <div className="text-xs font-mono font-bold text-slate-900 dark:text-white mt-1">
                    {settleItem.vehicle_number}
                  </div>
                  <div className="text-[11px] text-slate-500 truncate">{settleItem.driver_name || "Unassigned"}</div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42]">
                  <div className="text-[10px] font-bold uppercase text-slate-500">Original Advance</div>
                  <div className="text-sm font-mono font-bold text-slate-900 dark:text-white mt-1">
                    {formatCurrency(settleItem.advance_amount)}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#2B2E42]">
                  <div className="text-[10px] font-bold uppercase text-slate-500">Already Settled</div>
                  <div className="text-sm font-mono font-bold text-emerald-600 dark:text-emerald-400 mt-1">
                    {formatCurrency(settleItem.settled_amount)}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200/80 dark:border-amber-800/60">
                  <div className="text-[10px] font-bold uppercase text-amber-700 dark:text-amber-300">Balance Due</div>
                  <div className="text-sm font-mono font-bold text-amber-700 dark:text-amber-300 mt-1">
                    {formatCurrency(settleItem.balance_due)}
                  </div>
                </div>
              </div>

              <div className="space-y-4">
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                      Settlement Amount (₹) <span className="text-rose-500">*</span>
                    </label>
                    <button
                      type="button"
                      onClick={() => setSettleAmount(String(settleItem.balance_due))}
                      className="text-[11px] font-semibold text-indigo-600 dark:text-indigo-400 hover:underline cursor-pointer"
                    >
                      Fill Full Due ({formatCurrency(settleItem.balance_due)})
                    </button>
                  </div>
                  <Input
                    required
                    type="number"
                    step="0.01"
                    min="0"
                    value={settleAmount}
                    onChange={(e) => setSettleAmount(e.target.value)}
                    className="font-mono font-semibold"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                    Audit Notes / Voucher References
                  </label>
                  <Input
                    placeholder="Enter cash receipt #, trip sheet #, or adjustment remarks..."
                    value={settleNotes}
                    onChange={(e) => setSettleNotes(e.target.value)}
                  />
                </div>
              </div>
            </div>
          </form>
        )}
      </EntityDrawer>

      {/* View / Print Modal */}
      <TripAdvanceViewModal
        isOpen={Boolean(viewItem)}
        advance={viewItem}
        onClose={() => setViewItem(null)}
        onEdit={(adv) => openEditForm(adv)}
      />

      {/* Void Confirmation */}
      <ConfirmDialog
        isOpen={Boolean(voidItem)}
        onClose={() => setVoidItem(null)}
        onConfirm={handleVoid}
        title={`Void Trip Advance ${voidItem?.advance_number || ""}?`}
        consequence="This will mark the advance as VOIDED and post reversing entries in the double-entry ledger."
        confirmLabel="Void Advance"
        variant="danger"
      >
        <div className="mt-3">
          <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Reason for Voiding</label>
          <Input
            value={voidReason}
            onChange={(e) => setVoidReason(e.target.value)}
            placeholder="Reason..."
          />
        </div>
      </ConfirmDialog>
    </div>
  );
}
