"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  Plus,
  CheckCircle,
  RefreshCw,
  Eye,
  Pencil,
  Ban,
  FileSpreadsheet,
  Trash2,
  Scale,
  Landmark,
  Wallet,
  Banknote,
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
import { formatCurrency, formatDate } from "@/lib/utils";
import {
  TripAdvanceRecord,
  TripContextByHC,
  TripContextByLR,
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
  const [lrs, setLrs] = useState<any[]>([]);
  const [vendors, setVendors] = useState<any[]>([]);
  const [drivers, setDrivers] = useState<any[]>([]);
  const [vehicles, setVehicles] = useState<any[]>([]);
  const [accounts, setAccounts] = useState<any[]>([]);
  const [bankAccounts, setBankAccounts] = useState<any[]>([]);
  const [employees, setEmployees] = useState<any[]>([]);
  const [nextSeriesNumber, setNextSeriesNumber] = useState<string>("");

  // Form State
  const [formData, setFormData] = useState({
    advance_date: new Date().toISOString().split("T")[0],
    transaction_type: "BANK_PAYMENT",
    payment_type: "TRIP_ADVANCE",
    advance_number: "",
    lr_id: "",
    hire_challan_id: "",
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

  const fetchLookups = useCallback(async () => {
    const activeOff = getActiveOffice();
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const [hcRes, lrRes, vendRes, drvRes, cvRes, mvRes, accRes, bankRes, empRes, serRes] =
      await Promise.all([
        apiClient<any[]>(`/api/v1/transport/hire-challans${officeParam}`).catch(() => []),
        apiClient<any[]>(`/api/v1/transport/lrs${officeParam}`).catch(() => []),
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

  useEffect(() => {
    fetchLookups();
  }, [fetchLookups]);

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
    setFormData({
      advance_date: new Date().toISOString().split("T")[0],
      transaction_type: "BANK_PAYMENT",
      payment_type: "TRIP_ADVANCE",
      advance_number: "",
      lr_id: "",
      hire_challan_id: "",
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
    refreshNextSeries();
    setIsFormOpen(true);
  };

  const openEditForm = (adv: TripAdvanceRecord) => {
    setEditingItem(adv);
    setFormData({
      advance_date: adv.advance_date,
      transaction_type: adv.transaction_type || "BANK_PAYMENT",
      payment_type: adv.payment_type || "TRIP_ADVANCE",
      advance_number: adv.advance_number,
      lr_id: adv.lr_id ? String(adv.lr_id) : "",
      hire_challan_id: adv.hire_challan_id ? String(adv.hire_challan_id) : "",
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

  // Cascade handlers (LR -> HC -> Vendor/Vehicle/Driver/Accounts)
  const handleSelectLR = async (lrIdStr: string) => {
    setFormData((prev) => ({ ...prev, lr_id: lrIdStr }));
    if (!lrIdStr) return;
    try {
      const ctx = await apiClient<TripContextByLR>(`/api/v1/fleet/trip-context/by-lr/${lrIdStr}`);
      const firstHc = ctx.hire_challans?.[0];
      if (firstHc) {
        await handleSelectHC(String(firstHc.id), lrIdStr);
      } else {
        setFormData((prev) => ({
          ...prev,
          lr_id: lrIdStr,
          vehicle_number: ctx.vehicle_number || prev.vehicle_number,
          driver_name: ctx.driver_name || prev.driver_name,
        }));
      }
    } catch {
      // Fallback to local LR
      const lr = lrs.find((l) => String(l.id) === lrIdStr);
      if (lr) {
        setFormData((prev) => ({
          ...prev,
          lr_id: lrIdStr,
          vehicle_number: lr.vehicle_number || prev.vehicle_number,
          driver_name: lr.driver_name || prev.driver_name,
        }));
      }
    }
  };

  const handleSelectHC = async (hcIdStr: string, preserveLrId?: string) => {
    setFormData((prev) => ({ ...prev, hire_challan_id: hcIdStr }));
    if (!hcIdStr) return;
    try {
      const ctx = await apiClient<TripContextByHC>(`/api/v1/fleet/trip-context/by-hc/${hcIdStr}`);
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
        driver_id: ctx.driver_id ? String(ctx.driver_id) : prev.driver_id,
        driver_name: ctx.driver_name || prev.driver_name,
        driver_account_id: ctx.driver_account_id ? String(ctx.driver_account_id) : prev.driver_account_id,
        debit_account_id: suggestedDrAcc || prev.debit_account_id,
      }));
      if (suggestedDrAcc) {
        setLines((prev) =>
          prev.map((row, idx) =>
            idx === 0 ? { ...row, account_id: suggestedDrAcc, ref_no: ctx.challan_number } : row
          )
        );
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to load Hire Challan context.");
    }
  };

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
      cell: (row) => (
        <div className="text-xs">
          <div className="font-semibold text-slate-800 dark:text-slate-200">
            {(row.transaction_type || "BANK_PAYMENT").replaceAll("_", " ")}
          </div>
          <div className="text-[11px] text-slate-500 font-mono">
            {(row.payment_type || "TRIP_ADVANCE").replaceAll("_", " ")}
            {row.instrument_number ? ` · ${row.instrument_number}` : ""}
          </div>
        </div>
      ),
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
        <KpiCard title="Total Advances Disbursed" value={formatCurrency(totalDisbursed)} subtext={`${activeRows.length} active vouchers`} />
        <KpiCard title="Settled via Trip Sheets" value={formatCurrency(totalSettled)} subtext="Adjusted against trip expenses" />
        <KpiCard title="Open / Recoverable Due" value={formatCurrency(totalOutstanding)} subtext="Pending driver settlement" />
        <KpiCard
          title="Open Vouchers"
          value={`${activeRows.filter((a) => a.status !== "SETTLED").length}`}
          subtext="Awaiting trip expense settlement"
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
            <Input
              type="date"
              value={fromDate}
              onChange={(e) => setFromDate(e.target.value)}
              className="h-9 w-36 text-xs"
              title="From Date"
            />
            <span className="text-xs text-slate-400">to</span>
            <Input
              type="date"
              value={toDate}
              onChange={(e) => setToDate(e.target.value)}
              className="h-9 w-36 text-xs"
              title="To Date"
            />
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
      >
        <form id="trip-advance-form" onSubmit={handleSubmit} className="space-y-5">
          {/* Card 1: Voucher Header & Mode */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <h4 className="text-sm font-bold text-slate-900 dark:text-white">1. Voucher Details & Payment Source</h4>
              <div className="flex flex-wrap gap-1.5">
                {TRANSACTION_TYPE_OPTIONS.map((opt) => {
                  const active = formData.transaction_type === opt.value;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      onClick={() => handleTransactionTypeChange(opt.value)}
                      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all cursor-pointer ${
                        active
                          ? "bg-indigo-600 text-white border-indigo-700 shadow-2xs"
                          : "bg-slate-50 dark:bg-[#101013] text-slate-600 dark:text-slate-300 border-slate-200 dark:border-[#303036] hover:bg-slate-100"
                      }`}
                    >
                      {opt.value === "BANK_PAYMENT" && <Landmark className="w-3.5 h-3.5" />}
                      {opt.value === "CASH_PAYMENT" && <Banknote className="w-3.5 h-3.5" />}
                      {opt.value === "STAFF_PAYMENT" && <Wallet className="w-3.5 h-3.5" />}
                      {opt.label}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Voucher Date *</label>
                <Input
                  type="date"
                  required
                  value={formData.advance_date}
                  onChange={(e) => setFormData({ ...formData, advance_date: e.target.value })}
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Voucher # (Auto)</label>
                <Input
                  value={editingItem ? editingItem.advance_number : nextSeriesNumber || "Auto-generated"}
                  disabled
                  readOnly
                  tabIndex={-1}
                  className="bg-slate-100 dark:bg-[#151620] text-slate-500 dark:text-slate-400 border-slate-200 dark:border-[#27272E] font-mono cursor-not-allowed select-none"
                />
                <p className="text-[10px] text-slate-400 mt-1">Auto-generated from Series Master</p>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Payment Type *</label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.payment_type}
                  onChange={(val) => setFormData({ ...formData, payment_type: String(val) })}
                  options={PAYMENT_TYPE_OPTIONS}
                  placeholder="Select type..."
                />
              </div>

              {formData.transaction_type === "BANK_PAYMENT" && (
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Company Bank</label>
                  <SearchableSelect
                    portal
                    size="sm"
                    value={formData.company_bank_account_id}
                    onChange={(val) => {
                      const bId = String(val);
                      const crAcc = resolveCreditAccountForTx("BANK_PAYMENT", bId, formData.employee_id);
                      setFormData((prev) => ({ ...prev, company_bank_account_id: bId }));
                      if (crAcc) setLines((prev) => prev.map((r, i) => (i === 1 ? { ...r, account_id: crAcc } : r)));
                    }}
                    options={bankAccounts.map((b) => ({
                      value: String(b.id),
                      label: `${b.bank_name} (${b.account_number.slice(-4)})`,
                    }))}
                    placeholder="Select bank..."
                  />
                </div>
              )}

              {formData.transaction_type === "STAFF_PAYMENT" && (
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Staff Imprest Account</label>
                  <SearchableSelect
                    portal
                    size="sm"
                    value={formData.employee_id}
                    onChange={(val) => {
                      const eId = String(val);
                      const crAcc = resolveCreditAccountForTx("STAFF_PAYMENT", "", eId);
                      setFormData((prev) => ({ ...prev, employee_id: eId }));
                      if (crAcc) setLines((prev) => prev.map((r, i) => (i === 1 ? { ...r, account_id: crAcc } : r)));
                    }}
                    options={employees.map((emp) => ({
                      value: String(emp.id),
                      label: `${emp.name}${emp.employee_code ? ` (${emp.employee_code})` : ""}`,
                    }))}
                    placeholder="Select staff..."
                  />
                </div>
              )}
            </div>

            {formData.transaction_type === "BANK_PAYMENT" && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-1">
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Cheque / NEFT / RTGS / UPI</label>
                  <SearchableSelect
                    portal
                    size="sm"
                    value={formData.instrument_type}
                    onChange={(val) => setFormData({ ...formData, instrument_type: String(val) })}
                    options={INSTRUMENT_OPTIONS}
                    placeholder="Select mode..."
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Instrument / UTR No.</label>
                  <Input
                    placeholder="Cheque / UTR / Ref No."
                    value={formData.instrument_number}
                    onChange={(e) => setFormData({ ...formData, instrument_number: e.target.value })}
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Remarks</label>
                  <Input
                    placeholder="Purpose, route, or notes"
                    value={formData.remarks}
                    onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                  />
                </div>
              </div>
            )}

            {formData.transaction_type !== "BANK_PAYMENT" && (
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Remarks</label>
                <Input
                  placeholder="Purpose, route, or notes"
                  value={formData.remarks}
                  onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                />
              </div>
            )}
          </div>

          {/* Card 2: Trip & Account Linkage */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
            <h4 className="text-sm font-bold text-slate-900 dark:text-white border-b border-slate-100 dark:border-[#27272E] pb-3">
              2. Trip, Vehicle & Party Linkage
            </h4>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">LR No. (Optional Cascade)</label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.lr_id}
                  onChange={(val) => handleSelectLR(String(val))}
                  options={[
                    { value: "", label: "— None —" },
                    ...lrs.map((l) => ({
                      value: String(l.id),
                      label: `${l.lr_number}${l.vehicle_number ? ` · ${l.vehicle_number}` : ""}`,
                    })),
                  ]}
                  placeholder="Select LR..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">HC No. (Auto-fills Party & Truck)</label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.hire_challan_id}
                  onChange={(val) => handleSelectHC(String(val))}
                  options={[
                    { value: "", label: "— None —" },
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
                  placeholder="Select or type vehicle..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Vendor (Debit)</label>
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
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Driver</label>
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
                      debit_account_id: drvAcc ? String(drvAcc.id) : prev.debit_account_id,
                    }));
                    if (drvAcc) {
                      setLines((prev) => prev.map((r, i) => (i === 0 ? { ...r, account_id: String(drvAcc.id) } : r)));
                    }
                  }}
                  options={[
                    { value: "", label: "— Select Driver —" },
                    ...drivers.map((d) => ({ value: String(d.id), label: d.name })),
                  ]}
                  placeholder="Select driver..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Acc Name (Dr) · Syncs Row 1 *</label>
                <SearchableSelect
                  portal
                  size="sm"
                  value={formData.debit_account_id}
                  onChange={(val) => handleDebitAccountChange(String(val))}
                  options={accounts.map((a) => ({
                    value: String(a.id),
                    label: `${a.name}${a.code ? ` [${a.code}]` : ""}`,
                  }))}
                  placeholder="Select debit ledger..."
                />
              </div>
            </div>
          </div>

          {/* Card 3: Balanced Double-Entry Grid */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-2xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-center gap-2">
                <Scale className="w-4 h-4 text-indigo-600" />
                <h4 className="text-sm font-bold text-slate-900 dark:text-white">3. Double-Entry Accounting Lines</h4>
              </div>
              <div className="flex flex-wrap items-center gap-3 text-xs font-mono">
                <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                  Dr: <strong>{formatCurrency(drTotal)}</strong>
                </span>
                <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-[#101013] border border-slate-200 dark:border-[#303036]">
                  Cr: <strong>{formatCurrency(crTotal)}</strong>
                </span>
                <span
                  className={`px-2.5 py-1 rounded-lg font-bold border ${
                    isBalanced
                      ? "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800"
                      : "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800"
                  }`}
                >
                  {isBalanced ? "Balanced" : `Diff: ${formatCurrency(balanceDiff)}`}
                </span>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50 dark:bg-[#101013] text-slate-600 dark:text-slate-400 uppercase text-[10px] tracking-wider">
                    <th className="p-2.5 text-left border-b border-slate-200 dark:border-[#303036] w-[42%]">Account Ledger (A/C of)</th>
                    <th className="p-2.5 text-left border-b border-slate-200 dark:border-[#303036] w-[22%]">Ref No.</th>
                    <th className="p-2.5 text-center border-b border-slate-200 dark:border-[#303036] w-[12%]">Dr / Cr</th>
                    <th className="p-2.5 text-right border-b border-slate-200 dark:border-[#303036] w-[18%]">Amount (₹)</th>
                    <th className="p-2.5 border-b border-slate-200 dark:border-[#303036] w-[6%]"></th>
                  </tr>
                </thead>
                <tbody>
                  {lines.map((row, idx) => (
                    <tr key={idx} className="border-b border-slate-100 dark:border-[#27272E]">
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
                          options={accounts.map((a) => ({
                            value: String(a.id),
                            label: `${a.name}${a.code ? ` [${a.code}]` : ""}`,
                          }))}
                          placeholder={idx === 0 ? "Debit Account..." : "Credit Account (Bank / Cash / Imprest)..."}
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
                          className={`inline-block px-2.5 py-1 rounded-md font-mono font-bold text-[11px] ${
                            row.dr_cr === "DR"
                              ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300"
                              : "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300"
                          }`}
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
                            className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg"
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

            <div className="flex items-center justify-between pt-1">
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
              <span className="text-[11px] text-slate-500">
                Row 1 is Debit (Receiver); Row 2+ are Credit (Payment source(s)).
              </span>
            </div>
          </div>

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
              <div className="text-xs text-slate-600 dark:text-slate-400">
                Voucher Total: <strong className="font-mono text-slate-900 dark:text-white">{formatCurrency(drTotal)}</strong>
                {!isBalanced && <span className="ml-2 text-amber-600 font-medium">· Balance Dr & Cr to save</span>}
              </div>
            }
          />
        </form>
      </EntityDrawer>

      {/* Settle Advance Drawer */}
      <EntityDrawer
        isOpen={Boolean(settleItem)}
        onClose={() => setSettleItem(null)}
        title={settleItem ? `Settle Advance #${settleItem.advance_number}` : "Settle Advance"}
        description="Reconcile and adjust driver trip advance against cash return or trip expenses."
      >
        {settleItem && (
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-6 shadow-2xs max-w-xl">
            <form onSubmit={handleSettle} className="space-y-4">
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#303036] text-xs space-y-1.5 font-medium">
                <div><span className="text-slate-500">Vehicle:</span> <strong className="text-slate-900 dark:text-white">{settleItem.vehicle_number}</strong> ({settleItem.driver_name || "Unassigned"})</div>
                <div><span className="text-slate-500">Original Advance:</span> <strong className="font-mono">{formatCurrency(settleItem.advance_amount)}</strong></div>
                <div><span className="text-slate-500">Already Settled:</span> <strong className="font-mono">{formatCurrency(settleItem.settled_amount)}</strong></div>
                <div><span className="text-slate-500">Current Balance Due:</span> <strong className="text-amber-600 font-mono font-bold">{formatCurrency(settleItem.balance_due)}</strong></div>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Settlement Amount (₹) *</label>
                <Input
                  required
                  type="number"
                  step="0.01"
                  value={settleAmount}
                  onChange={(e) => setSettleAmount(e.target.value)}
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">Audit Notes / Voucher References</label>
                <Input
                  placeholder="Enter audit notes / voucher references"
                  value={settleNotes}
                  onChange={(e) => setSettleNotes(e.target.value)}
                />
              </div>
              <FormActionBar
                onCancel={() => setSettleItem(null)}
                submitLabel="Confirm Settlement"
              />
            </form>
          </div>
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
