"use client";

import React, { Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  Plus,
  CreditCard,
  RefreshCw,
  Eye,
  Pencil,
  Ban,
  FileSpreadsheet,
  Trash2,
  Scale,
  Lock,
  Truck,
  Route,
  CheckCircle2,
  Clock,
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
import { FastagExpenseViewModal } from "@/components/modals/fastag-expense-view-modal";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice } from "@/lib/auth";
import { cn, formatCurrency, formatDate } from "@/lib/utils";
import {
  FastagEligibleHC,
  FastagExpenseRecord,
  numberToIndianWords,
} from "@/types/fleet-trip";

interface DrCrRow {
  account_id: string;
  ref_no: string;
  dr_cr: "DR" | "CR";
  amount: string;
}

const cleanAlnum = (val?: string | null) =>
  (val || "").trim().toLowerCase().replace(/[^a-z0-9]/g, "");

function FastagExpenseContent() {
  const searchParams = useSearchParams();
  const autoHcHandledRef = useRef(false);

  const [data, setData] = useState<FastagExpenseRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);

  // Filters (aligned with reference table filters)
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");

  // Drawers & Modals
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<FastagExpenseRecord | null>(null);
  const [viewItem, setViewItem] = useState<FastagExpenseRecord | null>(null);
  const [voidItem, setVoidItem] = useState<FastagExpenseRecord | null>(null);
  const [voidReason, setVoidReason] = useState("Cancelled / Incorrect FASTag entry");

  // Lookups
  const [eligibleHcs, setEligibleHcs] = useState<FastagEligibleHC[]>([]);
  const [accounts, setAccounts] = useState<any[]>([]);
  const [nextSeriesNumber, setNextSeriesNumber] = useState("");

  const todayStr = new Date().toISOString().split("T")[0];

  const [formData, setFormData] = useState({
    expense_date: todayStr,
    expense_number: "",
    hire_challan_id: "",
    lr_id: "",
    trip_expense_id: "",
    trip_no: "",
    vehicle_number: "",
    from_location: "",
    to_location: "",
    from_date: "",
    to_date: "",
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
      if (statusFilter !== "ALL") params.append("status", statusFilter);
      if (fromDate) params.append("from_date", fromDate);
      if (toDate) params.append("to_date", toDate);
      if (statusFilter === "VOIDED") params.append("include_void", "true");

      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiClient<FastagExpenseRecord[]>(`/api/v1/fleet/fastag-expenses${qs}`);
      setData(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error("Failed to load FASTag expenses:", e);
      toast.error("Failed to load FASTag expenses.");
    } finally {
      setIsLoading(false);
    }
  }, [statusFilter, fromDate, toDate]);

  const fetchEligibleHcs = useCallback(async (excludeId?: number) => {
    const activeOff = getActiveOffice();
    const params = new URLSearchParams();
    if (activeOff?.id) params.append("office_id", String(activeOff.id));
    if (excludeId) params.append("exclude_id", String(excludeId));
    const qs = params.toString() ? `?${params.toString()}` : "";
    const hcRes = await apiClient<FastagEligibleHC[]>(`/api/v1/fleet/fastag-expenses/eligible-hcs${qs}`).catch(
      () => []
    );
    const list = Array.isArray(hcRes) ? hcRes : [];
    setEligibleHcs(list);
    return list;
  }, []);

  const fetchLookups = useCallback(async () => {
    const activeOff = getActiveOffice();
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const [accRes, serRes] = await Promise.all([
      apiClient<any[]>("/api/v1/misc/accounts").catch(() => []),
      apiClient<any>(`/api/v1/settings/series/check/FASTAG_EXPENSE${officeParam}`).catch(() => null),
    ]);
    setAccounts(Array.isArray(accRes) ? accRes : []);
    setNextSeriesNumber(serRes?.next_number_formatted || "");
    await fetchEligibleHcs();
  }, [fetchEligibleHcs]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    fetchLookups();
  }, [fetchLookups]);

  const refreshNextSeries = useCallback(async () => {
    const activeOff = getActiveOffice();
    const officeParam = activeOff?.id ? `?office_id=${activeOff.id}` : "";
    const serRes = await apiClient<any>(`/api/v1/settings/series/check/FASTAG_EXPENSE${officeParam}`).catch(() => null);
    setNextSeriesNumber(serRes?.next_number_formatted || "");
  }, []);

  const resetForm = useCallback(() => {
    setEditingItem(null);
    setFormData({
      expense_date: new Date().toISOString().split("T")[0],
      expense_number: "",
      hire_challan_id: "",
      lr_id: "",
      trip_expense_id: "",
      trip_no: "",
      vehicle_number: "",
      from_location: "",
      to_location: "",
      from_date: "",
      to_date: "",
      remarks: "",
    });
    setLines([
      { account_id: "", ref_no: "", dr_cr: "DR", amount: "" },
      { account_id: "", ref_no: "", dr_cr: "CR", amount: "" },
    ]);
  }, []);

  const autoMatchVehicleAccounts = useCallback(
    (vehicleNo: string, suggestedDr?: number | null, suggestedCr?: number | null) => {
      const pureVeh = cleanAlnum(vehicleNo);
      let drId = suggestedDr ? String(suggestedDr) : "";
      let crId = suggestedCr ? String(suggestedCr) : "";

      if (pureVeh && accounts.length > 0) {
        if (!drId) {
          const drMatch = accounts.find((a) => {
            const clean = cleanAlnum(a.name);
            return (clean === `truckpur${pureVeh}` || clean === pureVeh) && !clean.includes("fastag");
          });
          if (drMatch) drId = String(drMatch.id);
        }
        if (!crId) {
          const crMatch = accounts.find((a) => {
            if (String(a.id) === drId) return false;
            return cleanAlnum(a.name).includes(pureVeh);
          });
          if (crMatch) crId = String(crMatch.id);
        }
      }

      return { drId, crId };
    },
    [accounts]
  );

  const handleSelectHC = useCallback(
    async (hcIdStr: string) => {
      if (!hcIdStr) {
        setFormData((prev) => ({
          ...prev,
          hire_challan_id: "",
          lr_id: "",
          trip_expense_id: "",
          trip_no: "",
          vehicle_number: "",
          from_location: "",
          to_location: "",
          from_date: "",
          to_date: "",
        }));
        setLines((prev) =>
          prev.map((row, idx) => (idx <= 1 ? { ...row, account_id: "" } : row))
        );
        return;
      }

      try {
        const ctx = await apiClient<FastagEligibleHC>(`/api/v1/fleet/fastag-expenses/hc-context/${hcIdStr}`);
        const { drId, crId } = autoMatchVehicleAccounts(
          ctx.vehicle_number,
          ctx.suggested_dr_account_id,
          ctx.suggested_cr_account_id
        );

        setFormData((prev) => ({
          ...prev,
          hire_challan_id: hcIdStr,
          lr_id: ctx.lr_id ? String(ctx.lr_id) : "",
          trip_expense_id: ctx.trip_expense_id ? String(ctx.trip_expense_id) : "",
          trip_no: ctx.trip_no || "",
          vehicle_number: ctx.vehicle_number || "",
          from_location: ctx.from_location || "",
          to_location: ctx.to_location || "",
          from_date: ctx.challan_date || "",
          // Keep End Date blank on fresh HC selection so user fills it manually
          to_date: editingItem ? prev.to_date : "",
        }));

        setLines((prev) => {
          const next = [...prev];
          if (next.length < 2) {
            next.push({ account_id: "", ref_no: "", dr_cr: "CR", amount: "" });
          }
          next[0] = { ...next[0], account_id: drId || next[0].account_id, dr_cr: "DR" };
          next[1] = { ...next[1], account_id: crId || next[1].account_id, dr_cr: "CR" };
          return next;
        });
      } catch (err: any) {
        toast.error(err.message || "Failed to load Hire Challan details.");
      }
    },
    [autoMatchVehicleAccounts, editingItem]
  );

  const openCreateForm = useCallback(async () => {
    resetForm();
    setIsFormOpen(true);
    await Promise.all([fetchEligibleHcs(), refreshNextSeries()]);
  }, [fetchEligibleHcs, refreshNextSeries, resetForm]);

  const openEditForm = async (item: FastagExpenseRecord) => {
    setEditingItem(item);
    setFormData({
      expense_date: item.expense_date,
      expense_number: item.expense_number,
      hire_challan_id: item.hire_challan_id ? String(item.hire_challan_id) : "",
      lr_id: item.lr_id ? String(item.lr_id) : "",
      trip_expense_id: item.trip_expense_id ? String(item.trip_expense_id) : "",
      trip_no: item.trip_no || item.trip_expense_number || "",
      vehicle_number: item.vehicle_number,
      from_location: item.from_location || "",
      to_location: item.to_location || "",
      from_date: item.from_date || "",
      to_date: item.to_date || "",
      remarks: item.remarks || "",
    });
    if (item.lines && item.lines.length >= 2) {
      setLines(
        item.lines.map((l) => ({
          account_id: String(l.account_id),
          ref_no: l.ref_no || "",
          dr_cr: l.dr_cr,
          amount: String(l.amount),
        }))
      );
    } else {
      setLines([
        { account_id: "", ref_no: "", dr_cr: "DR", amount: String(item.amount || "") },
        { account_id: "", ref_no: "", dr_cr: "CR", amount: String(item.amount || "") },
      ]);
    }
    setIsFormOpen(true);
    await fetchEligibleHcs(item.id);
  };

  // Auto-select HC when navigated with ?auto_hc=<hc_id> (mirrors PHP auto_hc flow)
  useEffect(() => {
    const autoHc = searchParams.get("auto_hc");
    if (autoHc && !autoHcHandledRef.current && accounts.length >= 0) {
      autoHcHandledRef.current = true;
      openCreateForm().then(() => {
        handleSelectHC(autoHc);
      });
    }
  }, [searchParams, accounts.length, openCreateForm, handleSelectHC]);

  const handleLineChange = (index: number, patch: Partial<DrCrRow>) => {
    setLines((prev) => {
      const next = prev.map((r, i) => (i === index ? { ...r, ...patch } : r));
      if (index === 0 && patch.amount !== undefined && next.length === 2) {
        const oldAmt = prev[0].amount;
        if (!next[1].amount || next[1].amount === oldAmt) {
          next[1] = { ...next[1], amount: patch.amount };
        }
      }
      return next;
    });
  };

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
    if (!formData.hire_challan_id) {
      toast.error("Please select a Company Vehicle Hire Challan (HC No.).");
      return;
    }
    if (!formData.vehicle_number.trim()) {
      toast.error("Vehicle number is required.");
      return;
    }
    if (formData.from_date && formData.to_date && formData.to_date < formData.from_date) {
      toast.error("FASTag End Date cannot be earlier than Start Date.");
      return;
    }
    if (!isBalanced) {
      toast.error("Dr Total and Cr Total must be greater than zero and exactly balanced.");
      return;
    }
    const validLines = lines.filter((l) => l.account_id && (parseFloat(l.amount) || 0) > 0);
    if (validLines.length < 2) {
      toast.error("Please select ledger accounts and valid amounts for both Debit and Credit rows.");
      return;
    }

    const payload: any = {
      expense_date: formData.expense_date,
      hire_challan_id: Number(formData.hire_challan_id),
      lr_id: formData.lr_id ? Number(formData.lr_id) : null,
      trip_expense_id: formData.trip_expense_id ? Number(formData.trip_expense_id) : null,
      trip_no: formData.trip_no || null,
      vehicle_number: formData.vehicle_number.trim().toUpperCase(),
      from_location: formData.from_location || null,
      to_location: formData.to_location || null,
      from_date: formData.from_date || null,
      to_date: formData.to_date || null,
      remarks: formData.remarks || null,
      lines: validLines.map((l) => ({
        account_id: Number(l.account_id),
        ref_no: l.ref_no || null,
        dr_cr: l.dr_cr,
        amount: parseFloat(l.amount),
      })),
    };

    if (!editingItem && formData.expense_number.trim()) {
      payload.expense_number = formData.expense_number.trim();
    }

    setIsSaving(true);
    try {
      let saved: FastagExpenseRecord;
      if (editingItem) {
        saved = await apiClient<FastagExpenseRecord>(`/api/v1/fleet/fastag-expenses/${editingItem.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success(`FASTag Expense ${saved.expense_number} updated.`);
      } else {
        saved = await apiClient<FastagExpenseRecord>("/api/v1/fleet/fastag-expenses", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success(`FASTag Expense ${saved.expense_number} generated.`);
      }
      setIsFormOpen(false);
      resetForm();
      await Promise.all([fetchData(), fetchEligibleHcs(), refreshNextSeries()]);
      setViewItem(saved);
    } catch (err: any) {
      toast.error(err.message || "Failed to save FASTag Expense.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleVoid = async () => {
    if (!voidItem) return;
    try {
      await apiClient(`/api/v1/fleet/fastag-expenses/${voidItem.id}/void`, {
        method: "POST",
        body: JSON.stringify({ reason: voidReason || "Voided by user" }),
      });
      toast.success(`FASTag Expense ${voidItem.expense_number} voided.`);
      setVoidItem(null);
      await Promise.all([fetchData(), fetchEligibleHcs()]);
    } catch (err: any) {
      toast.error(err.message || "Failed to void FASTag Expense.");
    }
  };

  const filteredData = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return data;
    return data.filter(
      (r) =>
        r.expense_number.toLowerCase().includes(q) ||
        r.vehicle_number.toLowerCase().includes(q) ||
        (r.hc_number || "").toLowerCase().includes(q) ||
        (r.trip_expense_number || "").toLowerCase().includes(q) ||
        (r.trip_no || "").toLowerCase().includes(q) ||
        r.dr_account_names.some((n) => n.toLowerCase().includes(q)) ||
        r.cr_account_names.some((n) => n.toLowerCase().includes(q))
    );
  }, [data, searchQuery]);

  const handleExportCSV = () => {
    if (!filteredData.length) {
      toast.error("No records to export.");
      return;
    }
    const headers = [
      "Fastag Exp Voucher No.",
      "Date",
      "Amount",
      "Trip Exp",
      "Trip Date",
      "HC#",
      "DR",
      "Vehicle",
      "CR",
      "Fastag Start Date",
      "Fastag End Date",
      "Total Expense",
      "Status",
    ];
    const rows = filteredData.map((r) => [
      r.expense_number,
      r.expense_date,
      r.amount,
      r.trip_expense_number || r.trip_no || "",
      r.trip_expense_date || "",
      r.hc_number || "",
      `"${r.dr_account_names.join("; ").replace(/"/g, '""')}"`,
      r.vehicle_number,
      `"${r.cr_account_names.join("; ").replace(/"/g, '""')}"`,
      r.from_date || "",
      r.to_date || "",
      r.trip_expense_total ?? "",
      r.status,
    ]);
    const csv = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const link = document.createElement("a");
    link.setAttribute("href", encodeURI(csv));
    link.setAttribute("download", `Fastag_Expenses_${new Date().toISOString().split("T")[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // KPIs
  const activeRows = filteredData.filter((d) => !d.is_void);
  const totalFastagBooked = activeRows.reduce((sum, d) => sum + Number(d.amount || 0), 0);
  const linkedRows = activeRows.filter((d) => Boolean(d.trip_expense_number));
  const unlinkedCount = activeRows.length - linkedRows.length;
  const distinctVehicles = new Set(activeRows.map((d) => d.vehicle_number)).size;

  // Table Columns aligned with reference column names
  const columns: ColumnDef<FastagExpenseRecord>[] = [
    {
      key: "expense_number",
      header: "Fastag Exp Voucher No.",
      align: "center",
      sortable: true,
      cell: (row) => (
        <div className="flex items-center justify-center gap-2 whitespace-nowrap">
          <button
            type="button"
            onClick={() => setViewItem(row)}
            className="font-mono font-bold text-indigo-600 dark:text-indigo-400 hover:underline cursor-pointer"
          >
            {row.expense_number}
          </button>
          {row.is_void && <StatusBadge status="VOIDED" variant="danger" />}
        </div>
      ),
    },
    {
      key: "expense_date",
      header: "Date",
      align: "center",
      sortable: true,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-700 dark:text-slate-300 whitespace-nowrap">
          {formatDate(row.expense_date)}
        </span>
      ),
    },
    {
      key: "amount",
      header: "Amount",
      align: "center",
      isNumeric: true,
      sortable: true,
      cell: (row) => (
        <span className="font-mono font-bold text-slate-900 dark:text-white whitespace-nowrap">
          {formatCurrency(row.amount)}
        </span>
      ),
    },
    {
      key: "trip_expense_number",
      header: "Trip Exp",
      align: "center",
      cell: (row) => (
        <span className="font-mono text-xs font-semibold text-slate-800 dark:text-slate-200 whitespace-nowrap">
          {row.trip_expense_number || row.trip_no || "—"}
        </span>
      ),
    },
    {
      key: "trip_expense_date",
      header: "Trip Date",
      align: "center",
      cell: (row) => (
        <span className="text-xs font-mono text-slate-600 dark:text-slate-400 whitespace-nowrap">
          {row.trip_expense_date ? formatDate(row.trip_expense_date) : "—"}
        </span>
      ),
    },
    {
      key: "hc_number",
      header: "HC#",
      align: "center",
      sortable: true,
      cell: (row) => (
        <span className="font-mono text-xs font-semibold text-slate-900 dark:text-slate-100 whitespace-nowrap">
          {row.hc_number || "—"}
        </span>
      ),
    },
    {
      key: "dr_account_names",
      header: "DR",
      align: "center",
      cell: (row) => (
        <div
          className="text-xs max-w-[180px] mx-auto truncate text-rose-700 dark:text-rose-300 font-medium"
          title={row.dr_account_names.join(", ")}
        >
          {row.dr_account_names.length ? row.dr_account_names.join(", ") : "—"}
        </div>
      ),
    },
    {
      key: "vehicle_number",
      header: "Vehicle",
      align: "center",
      sortable: true,
      cell: (row) => (
        <div className="flex justify-center">
          <VehiclePlate vehicleNumber={row.vehicle_number} />
        </div>
      ),
    },
    {
      key: "cr_account_names",
      header: "CR",
      align: "center",
      cell: (row) => (
        <div
          className="text-xs max-w-[180px] mx-auto truncate text-emerald-700 dark:text-emerald-300 font-medium"
          title={row.cr_account_names.join(", ")}
        >
          {row.cr_account_names.length ? row.cr_account_names.join(", ") : "—"}
        </div>
      ),
    },
    {
      key: "from_date",
      header: "Fastag Start Date",
      align: "center",
      cell: (row) => (
        <span className="text-xs font-mono text-slate-600 dark:text-slate-400 whitespace-nowrap">
          {row.from_date ? formatDate(row.from_date) : "—"}
        </span>
      ),
    },
    {
      key: "to_date",
      header: "Fastag End Date",
      align: "center",
      cell: (row) => (
        <span className="text-xs font-mono text-slate-600 dark:text-slate-400 whitespace-nowrap">
          {row.to_date ? formatDate(row.to_date) : "—"}
        </span>
      ),
    },
    {
      key: "trip_expense_total",
      header: "Total Expense",
      align: "center",
      isNumeric: true,
      cell: (row) => (
        <span className="font-mono text-xs font-semibold text-slate-800 dark:text-slate-200 whitespace-nowrap">
          {row.trip_expense_total != null ? formatCurrency(row.trip_expense_total) : "—"}
        </span>
      ),
    },
  ];

  const rowActions: RowAction<FastagExpenseRecord>[] = [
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
      label: "Void Voucher",
      icon: <Ban className="w-3.5 h-3.5" />,
      variant: "danger",
      hidden: (row) => row.is_void || row.status === "VOIDED",
      onClick: (row) => setVoidItem(row),
    },
  ];

  const accountOptions = useMemo(
    () =>
      accounts.map((a) => ({
        value: String(a.id),
        label: `${a.name}${a.code ? ` [${a.code}]` : ""}`,
      })),
    [accounts]
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title="FASTag Expense Records"
        description="Book company vehicle FASTag toll expenses against Hire Challans with balanced double-entry ledger postings."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "FASTag Expense" },
        ]}
        primaryAction={{
          label: "Add New",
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
          title="Total FASTag Expense"
          value={formatCurrency(totalFastagBooked)}
          subtext={`${activeRows.length} active vouchers`}
          icon={<CreditCard className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />}
        />
        <KpiCard
          title="Linked to Trip Settlement"
          value={`${linkedRows.length}`}
          subtext="Synced with Trip Expense sheets"
          icon={<CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />}
        />
        <KpiCard
          title="Awaiting Trip Settlement"
          value={`${unlinkedCount}`}
          subtext="Pending Trip Exp linkage"
          icon={<Clock className="w-4 h-4 text-amber-600 dark:text-amber-400" />}
        />
        <KpiCard
          title="Company Vehicles Covered"
          value={`${distinctVehicles}`}
          subtext="Distinct trucks with toll bookings"
          icon={<Truck className="w-4 h-4 text-blue-600 dark:text-blue-400" />}
        />
      </div>

      <FilterBar
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        searchPlaceholder="Search Fastag Exp #, HC #, Trip Exp #, vehicle, DR/CR..."
        filters={[
          {
            id: "status",
            label: "Status",
            value: statusFilter,
            onChange: setStatusFilter,
            options: [
              { value: "ALL", label: "All Active" },
              { value: "POSTED", label: "Posted" },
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
          setStatusFilter("ALL");
          setFromDate("");
          setToDate("");
        }}
        hasActiveFilters={Boolean(searchQuery || statusFilter !== "ALL" || fromDate || toDate)}
      />

      <DataTable
        columns={columns}
        data={filteredData}
        actions={rowActions}
        isLoading={isLoading}
        searchable={false}
        enableColumnToggle
        tableId="fleet-fastag-expenses"
        emptyMessage={
          searchQuery || statusFilter !== "ALL" || fromDate || toDate
            ? "No matching FASTag Expense records"
            : "No FASTag Expense records yet"
        }
        emptySubtext={
          searchQuery || statusFilter !== "ALL" || fromDate || toDate
            ? "Try broadening your search terms or clearing active date and status filters."
            : "Book FASTag toll expenses against Company Vehicle Hire Challans."
        }
        emptyAction={
          searchQuery || statusFilter !== "ALL" || fromDate || toDate
            ? {
                label: "Reset Filters",
                onClick: () => {
                  setSearchQuery("");
                  setStatusFilter("ALL");
                  setFromDate("");
                  setToDate("");
                },
              }
            : {
                label: "Add New FASTag Expense",
                onClick: openCreateForm,
              }
        }
      />

      {/* Create / Edit FASTag Expense Drawer */}
      <EntityDrawer
        isOpen={isFormOpen}
        onClose={() => {
          setIsFormOpen(false);
          resetForm();
        }}
        title={
          editingItem
            ? `Edit FASTag Expense · ${editingItem.expense_number}`
            : "FASTag Expense Booking"
        }
        description="Select an eligible Company Vehicle Hire Challan and post balanced Debit / Credit toll entries."
        badge={editingItem ? editingItem.status : nextSeriesNumber || "AUTO"}
        contextLabel={editingItem ? "Edit Voucher" : "FASTag Expense"}
        icon={CreditCard}
        width="full"
        footer={
          <FormActionBar
            submitForm="fastag-expense-form"
            onCancel={() => {
              setIsFormOpen(false);
              resetForm();
            }}
            submitLabel={editingItem ? "Update & Print Voucher" : "Submit & Print Voucher"}
            isSubmitting={isSaving}
            submitDisabled={!isBalanced}
            summary={
              <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-600 dark:text-slate-400">
                <span>
                  FASTag Total:{" "}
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
                    Balance Dr &amp; Cr to submit
                  </span>
                )}
              </div>
            }
          />
        }
      >
        <form id="fastag-expense-form" onSubmit={handleSubmit} className="space-y-6">
          {/* Card 1: Voucher & Hire Challan Details */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-start gap-2.5">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                  1
                </span>
                <div>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                    Hire Challan &amp; Trip Details
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Only Company Vehicle Hire Challans without an existing FASTag Expense are listed.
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
                  Date <span className="text-rose-500">*</span>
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
                    Fastag Exp No.
                  </label>
                  <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-[#101013] px-1.5 py-0.5 rounded border border-slate-200 dark:border-[#2B2E42]">
                    <Lock className="w-2.5 h-2.5" /> Auto / Locked
                  </span>
                </div>
                <div className="relative">
                  <Input
                    value={editingItem ? editingItem.expense_number : nextSeriesNumber || "New (Auto)"}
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
                  HC No. <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  portal
                  value={formData.hire_challan_id}
                  onChange={(val) => handleSelectHC(String(val))}
                  options={[
                    { value: "", label: "— Select Company HC —" },
                    ...eligibleHcs.map((h) => ({
                      value: String(h.id),
                      label: `${h.challan_number} · ${h.vehicle_number}`,
                      subLabel:
                        h.from_location || h.to_location
                          ? `${h.from_location || "Origin"} → ${h.to_location || "Dest"}`
                          : undefined,
                    })),
                  ]}
                  placeholder="Select HC No..."
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Trip No.
                </label>
                <Input
                  value={formData.trip_no}
                  readOnly
                  tabIndex={-1}
                  placeholder="Auto from HC"
                  className="bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 font-mono cursor-not-allowed"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Truck No.
                </label>
                <Input
                  value={formData.vehicle_number}
                  readOnly
                  tabIndex={-1}
                  placeholder="Auto from HC"
                  className="bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 font-mono font-bold cursor-not-allowed"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Origin
                </label>
                <Input
                  value={formData.from_location}
                  readOnly
                  tabIndex={-1}
                  placeholder="Auto from HC"
                  className="bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 cursor-not-allowed"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Destination
                </label>
                <Input
                  value={formData.to_location}
                  readOnly
                  tabIndex={-1}
                  placeholder="Auto from HC"
                  className="bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 cursor-not-allowed"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Start Date (Auto from HC)
                </label>
                <Input
                  type="date"
                  value={formData.from_date}
                  readOnly
                  tabIndex={-1}
                  className="bg-slate-100/90 dark:bg-[#151620] text-slate-700 dark:text-slate-300 cursor-not-allowed"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  End Date
                </label>
                <Input
                  type="date"
                  value={formData.to_date}
                  min={formData.from_date || undefined}
                  onChange={(e) => setFormData({ ...formData, to_date: e.target.value })}
                />
              </div>

              <div className="sm:col-span-2 lg:col-span-3">
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1.5">
                  Remarks
                </label>
                <Input
                  placeholder="Toll corridor, plaza notes, or FASTag statement remarks..."
                  value={formData.remarks}
                  onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                />
              </div>
            </div>

            {formData.hire_challan_id && (
              <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-[#101013] border border-slate-200 dark:border-[#2B2E42] flex flex-wrap items-center gap-3 text-xs">
                <span className="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200">
                  <Truck className="w-3.5 h-3.5 text-indigo-500" />
                  {formData.vehicle_number}
                </span>
                {(formData.from_location || formData.to_location) && (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200/70 dark:border-indigo-800/60 text-indigo-700 dark:text-indigo-300 font-medium">
                    <Route className="w-3 h-3" />
                    {formData.from_location || "Origin"} → {formData.to_location || "Destination"}
                  </span>
                )}
                {formData.trip_no && (
                  <span className="text-slate-500 dark:text-slate-400">
                    Trip / Exp Ref: <strong className="font-mono text-slate-800 dark:text-slate-200">{formData.trip_no}</strong>
                  </span>
                )}
              </div>
            )}
          </div>

          {/* Card 2: Double-Entry Accounting Grid */}
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 shadow-2xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-[#27272E] pb-3">
              <div className="flex items-start gap-2.5">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200/60 dark:border-indigo-800/60 text-xs font-bold text-indigo-700 dark:text-indigo-300 shrink-0 mt-0.5">
                  2
                </span>
                <div>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                    <span>Accounting Entries (Dr / Cr)</span>
                    <Scale className="w-4 h-4 text-indigo-500" />
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Row 1 debits the Truck / Toll Expense account; Row 2+ credit the FASTag / Bank account(s).
                  </p>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
                <span className="px-2.5 py-1 rounded-lg bg-rose-50/70 dark:bg-rose-950/30 border border-rose-200/80 dark:border-rose-800/60 text-rose-700 dark:text-rose-300">
                  Dr Total: <strong>{formatCurrency(drTotal)}</strong>
                </span>
                <span className="px-2.5 py-1 rounded-lg bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200/80 dark:border-emerald-800/60 text-emerald-700 dark:text-emerald-300">
                  Cr Total: <strong>{formatCurrency(crTotal)}</strong>
                </span>
                <span
                  className={cn(
                    "px-2.5 py-1 rounded-lg font-bold border",
                    isBalanced
                      ? "bg-indigo-50 text-indigo-700 border-indigo-200 dark:bg-indigo-950/40 dark:text-indigo-300 dark:border-indigo-800"
                      : "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800"
                  )}
                >
                  {isBalanced ? "Balance: ₹0.00 (Balanced)" : `Balance: ${formatCurrency(balanceDiff)}`}
                </span>
              </div>
            </div>

            <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-[#303036]">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50 dark:bg-[#101013] text-slate-600 dark:text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-200 dark:border-[#303036]">
                    <th className="p-2.5 text-left w-[40%]">A/C of</th>
                    <th className="p-2.5 text-left w-[24%]">Ref No</th>
                    <th className="p-2.5 text-center w-[12%]">Dr/Cr</th>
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
                          onChange={(val) => handleLineChange(idx, { account_id: String(val) })}
                          options={accountOptions}
                          placeholder={
                            idx === 0
                              ? "Select Debit Account (Truck / Toll Expense)..."
                              : "Select Credit Account (FASTag / Bank)..."
                          }
                        />
                      </td>
                      <td className="p-2">
                        <Input
                          placeholder="Ref No"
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
                <Plus className="w-3.5 h-3.5 mr-1" /> Add Row
              </Button>
              {drTotal > 0 && (
                <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium">
                  In Words: <strong className="text-slate-900 dark:text-slate-200">{numberToIndianWords(drTotal)}</strong>
                </span>
              )}
            </div>
          </div>
        </form>
      </EntityDrawer>

      {/* View / Print Modal */}
      <FastagExpenseViewModal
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
        title={`Void FASTag Expense ${voidItem?.expense_number || ""}?`}
        consequence="This will mark the voucher as VOIDED, post reversing double-entry ledger entries, and free up the Hire Challan."
        confirmLabel="Void Voucher"
        variant="danger"
      >
        <div className="mt-3">
          <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
            Reason for Voiding
          </label>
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

export default function FastagExpensePage() {
  return (
    <Suspense fallback={<div className="p-6 text-sm text-slate-500">Loading FASTag Expense...</div>}>
      <FastagExpenseContent />
    </Suspense>
  );
}
