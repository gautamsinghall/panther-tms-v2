"use client";

import React, { useState, useEffect, useMemo, useRef } from "react";
import {
  Plus,
  PackageCheck,
  AlertTriangle,
  Printer,
  Pencil,
  Trash2,
  Truck,
  TrendingDown,
  TrendingUp,
  MapPin,
  Calendar,
  User,
  Package,
  CheckCircle2,
  Info,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { FilterBar } from "@/components/ui/filter-bar";
import { DataTable } from "@/components/tables/data-table";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { StatusBadge } from "@/components/ui/badge";
import { KpiCard } from "@/components/ui/kpi-card";
import { ColumnDef, RowAction } from "@/types/table";
import { Form } from "@/components/forms/form";
import { FormSectionDef, FormFieldOption } from "@/types/form";
import {
  ArrivalReportViewModal,
  ArrivalReportRecord,
} from "@/components/modals/arrival-report-view-modal";
import { apiClient } from "@/lib/api-client";
import { formatDate, formatCurrency } from "@/lib/utils";
import { toast } from "@/lib/toast";

// ------------------------------------------------------------------------------
// Types & Interfaces
// ------------------------------------------------------------------------------

export type { ArrivalReportRecord };

export interface LinkedHireChallan {
  id: number;
  challan_number: string;
  vehicle_number: string;
  driver_name?: string | null;
  driver_phone?: string | null;
  issued_by: string;
  challan_date?: string | null;
  vendor_id?: number | null;
  vendor_name?: string | null;
}

export interface ArrivalLROption {
  id: number;
  lr_number: string;
  lr_date?: string | null;
  customer_name: string;
  vendor_id?: number | null;
  vendor_name?: string | null;
  from_location: string;
  to_location: string;
  transit_days: number;
  eta: string;
  package_count: number;
  weight: number;
  hcs: LinkedHireChallan[];
}

export interface VendorOption {
  id: number;
  name: string;
  pan?: string | null;
}

export interface SeriesCheckInfo {
  configured: boolean;
  document_type: string;
  display_name: string;
  series_mode: string;
  next_number_formatted: string;
  id?: number;
  series_id?: number;
  series_options?: Array<{
    id: number;
    series_name: string;
    prefix: string;
    next_number_formatted?: string;
    display_label?: string;
  }>;
}

export default function ArrivalReportsPage() {
  const [data, setData] = useState<ArrivalReportRecord[]>([]);
  const [lrOptions, setLrOptions] = useState<ArrivalLROption[]>([]);
  const [vendors, setVendors] = useState<VendorOption[]>([]);
  const [seriesInfo, setSeriesInfo] = useState<SeriesCheckInfo | null>(null);

  const [isLoading, setIsLoading] = useState(true);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [editingReport, setEditingReport] = useState<ArrivalReportRecord | null>(null);
  const [selectedReport, setSelectedReport] = useState<ArrivalReportRecord | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  // Form State
  const [selectedSeriesId, setSelectedSeriesId] = useState<number | undefined>(undefined);
  const [selectedLrId, setSelectedLrId] = useState<string>("");
  const [selectedHcId, setSelectedHcId] = useState<string>("");
  const [selectedVendorId, setSelectedVendorId] = useState<string>("");
  const [selectedGoodsCondition, setSelectedGoodsCondition] = useState<string>("CORRECT");

  // Deductions & Payables tracking for live computation badges
  const [dedShortage, setDedShortage] = useState<string>("0");
  const [dedOthers, setDedOthers] = useState<string>("0");
  const [dedDamage, setDedDamage] = useState<string>("0");
  const [dedDelay, setDedDelay] = useState<string>("0");

  const [payDetention, setPayDetention] = useState<string>("0");
  const [payMisOthers, setPayMisOthers] = useState<string>("0");
  const [payLabour, setPayLabour] = useState<string>("0");
  const [payBorderExpense, setPayBorderExpense] = useState<string>("0");

  const formSetFieldValueRef = useRef<((name: string, value: any) => void) | null>(null);
  const currentFormValuesRef = useRef<Record<string, any>>({});

  // ----------------------------------------------------------------------------
  // Data Loaders
  // ----------------------------------------------------------------------------

  const loadData = async () => {
    setIsLoading(true);
    setIsError(false);
    setErrorMessage(null);
    try {
      const [reportsRes, lrOptsRes, seriesRes, vendorsRes] = await Promise.all([
        apiClient<ArrivalReportRecord[]>("/api/v1/transport/arrival-reports").catch(() => []),
        apiClient<ArrivalLROption[]>("/api/v1/transport/arrival-reports/lr-options").catch(() => []),
        apiClient<SeriesCheckInfo>("/api/v1/transport/arrival-reports/next-number").catch(() => null),
        apiClient<VendorOption[]>("/api/v1/general/vendors").catch(() => []),
      ]);
      setData(Array.isArray(reportsRes) ? reportsRes : []);
      setLrOptions(Array.isArray(lrOptsRes) ? lrOptsRes : []);
      setVendors(Array.isArray(vendorsRes) ? vendorsRes : []);
      if (seriesRes) {
        setSeriesInfo(seriesRes);
        const sid = seriesRes.id || (seriesRes as any).series_id;
        if (sid) {
          setSelectedSeriesId(Number(sid));
        }
      }
    } catch (err: any) {
      setIsError(true);
      setErrorMessage(err.message || "Failed to load arrival reports.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // ----------------------------------------------------------------------------
  // Selected LR & HC Derived Computations
  // ----------------------------------------------------------------------------

  const currentLR = useMemo(() => {
    if (!selectedLrId) return null;
    return lrOptions.find((l) => String(l.id) === String(selectedLrId)) || null;
  }, [selectedLrId, lrOptions]);

  const availableHCs = useMemo(() => {
    if (!currentLR) return [];
    return currentLR.hcs || [];
  }, [currentLR]);

  const currentHC = useMemo(() => {
    if (!selectedHcId || !availableHCs.length) return null;
    return availableHCs.find((h) => String(h.id) === String(selectedHcId)) || null;
  }, [selectedHcId, availableHCs]);

  const lrFieldOptions: FormFieldOption[] = useMemo(() => {
    const opts: FormFieldOption[] = lrOptions.map((l) => ({
      label: `${l.lr_number} • ${l.customer_name || "Client"} • ${l.from_location} → ${l.to_location} (${l.package_count} pkgs)`,
      value: String(l.id),
    }));
    if (editingReport && !opts.some((o) => String(o.value) === String(editingReport.lr_id))) {
      opts.unshift({
        label: `${editingReport.lr_number || `LR #${editingReport.lr_id}`} • ${editingReport.customer_name || "Client"} (Current Record)`,
        value: String(editingReport.lr_id),
      });
    }
    return opts;
  }, [lrOptions, editingReport]);

  const hcFieldOptions: FormFieldOption[] = useMemo(() => {
    const opts: FormFieldOption[] = availableHCs.map((h) => ({
      label: `${h.challan_number} • Truck: ${h.vehicle_number} • Issued By: ${h.issued_by}${h.vendor_name ? ` • Vendor: ${h.vendor_name}` : ""}`,
      value: String(h.id),
    }));
    if (
      editingReport?.hire_challan_id &&
      !opts.some((o) => String(o.value) === String(editingReport.hire_challan_id))
    ) {
      opts.unshift({
        label: `${editingReport.challan_number || `HC #${editingReport.hire_challan_id}`} • Truck: ${editingReport.vehicle_number || "—"} (Current Record)`,
        value: String(editingReport.hire_challan_id),
      });
    }
    return opts;
  }, [availableHCs, editingReport]);

  const vendorFieldOptions: FormFieldOption[] = useMemo(() => {
    const opts: FormFieldOption[] = vendors.map((v) => ({
      label: v.pan ? `${v.name} (${v.pan})` : v.name,
      value: String(v.id),
    }));
    if (editingReport?.vendor_id && !opts.some((o) => String(o.value) === String(editingReport.vendor_id))) {
      opts.unshift({
        label: `${editingReport.vendor_name || `Vendor #${editingReport.vendor_id}`} (Current Record)`,
        value: String(editingReport.vendor_id),
      });
    }
    return opts;
  }, [vendors, editingReport]);

  const currentVendorName = useMemo(() => {
    if (selectedVendorId) {
      const v = vendors.find((vend) => String(vend.id) === String(selectedVendorId));
      if (v) return v.name;
    }
    return currentHC?.vendor_name || currentLR?.vendor_name || editingReport?.vendor_name || "";
  }, [selectedVendorId, vendors, currentHC, currentLR, editingReport]);

  const handleLrChange = (lrId: string) => {
    setSelectedLrId(lrId);
    const lr = lrOptions.find((l) => String(l.id) === String(lrId));
    if (lr && formSetFieldValueRef.current) {
      formSetFieldValueRef.current("delivered_packages", lr.package_count || 0);
      formSetFieldValueRef.current("delivered_weight", lr.weight || 0);
      formSetFieldValueRef.current("shortage_packages", 0);
      formSetFieldValueRef.current("shortage_weight", 0);

      const defaultVendor = lr.hcs?.[0]?.vendor_id || lr.vendor_id;
      if (defaultVendor) {
        setSelectedVendorId(String(defaultVendor));
        formSetFieldValueRef.current("vendor_id", String(defaultVendor));
      }

      if (lr.hcs && lr.hcs.length === 1) {
        setSelectedHcId(String(lr.hcs[0].id));
        formSetFieldValueRef.current("hire_challan_id", String(lr.hcs[0].id));
        if (lr.hcs[0].vendor_id) {
          setSelectedVendorId(String(lr.hcs[0].vendor_id));
          formSetFieldValueRef.current("vendor_id", String(lr.hcs[0].vendor_id));
        }
      } else {
        setSelectedHcId("");
        formSetFieldValueRef.current("hire_challan_id", "");
      }
    } else if (formSetFieldValueRef.current) {
      setSelectedHcId("");
      formSetFieldValueRef.current("hire_challan_id", "");
      formSetFieldValueRef.current("delivered_packages", 0);
      formSetFieldValueRef.current("delivered_weight", "0.000");
      formSetFieldValueRef.current("shortage_packages", 0);
      formSetFieldValueRef.current("shortage_weight", "0.000");
    }
  };

  const handleFormValuesChange = (vals: Record<string, any>) => {
    currentFormValuesRef.current = vals;
    if (vals.lr_id !== selectedLrId) {
      setSelectedLrId(vals.lr_id || "");
    }
    if (vals.hire_challan_id !== selectedHcId) {
      setSelectedHcId(vals.hire_challan_id || "");
    }
    if (vals.vendor_id !== selectedVendorId) {
      setSelectedVendorId(vals.vendor_id || "");
    }
    if (vals.goods_condition !== selectedGoodsCondition) {
      setSelectedGoodsCondition(vals.goods_condition || "CORRECT");
    }
    setDedShortage(String(vals.deduction_shortage || 0));
    setDedOthers(String(vals.deduction_others || 0));
    setDedDamage(String(vals.deduction_damage || 0));
    setDedDelay(String(vals.deduction_delay || 0));

    setPayDetention(String(vals.payable_detention || 0));
    setPayMisOthers(String(vals.payable_mis_others || 0));
    setPayLabour(String(vals.payable_labour || 0));
    setPayBorderExpense(String(vals.payable_border_expense || 0));
  };

  // Financial Sums
  const totalDeductionsCalc = useMemo(() => {
    const s = parseFloat(dedShortage) || 0;
    const o = parseFloat(dedOthers) || 0;
    const d = parseFloat(dedDamage) || 0;
    const del = parseFloat(dedDelay) || 0;
    return s + o + d + del;
  }, [dedShortage, dedOthers, dedDamage, dedDelay]);

  const totalAdditionalPayableCalc = useMemo(() => {
    const det = parseFloat(payDetention) || 0;
    const mis = parseFloat(payMisOthers) || 0;
    const lab = parseFloat(payLabour) || 0;
    const bor = parseFloat(payBorderExpense) || 0;
    return det + mis + lab + bor;
  }, [payDetention, payMisOthers, payLabour, payBorderExpense]);

  const netBalanceCalc = useMemo(() => {
    return totalAdditionalPayableCalc - totalDeductionsCalc;
  }, [totalAdditionalPayableCalc, totalDeductionsCalc]);

  const formInitialValues = useMemo(() => {
    if (editingReport) {
      return {
        arrival_date: editingReport.arrival_date ? editingReport.arrival_date.split("T")[0] : new Date().toISOString().split("T")[0],
        delivered_date: editingReport.delivered_date
          ? editingReport.delivered_date.split("T")[0]
          : editingReport.arrival_date
          ? editingReport.arrival_date.split("T")[0]
          : new Date().toISOString().split("T")[0],
        delivered_time: editingReport.delivered_time || new Date().toTimeString().slice(0, 5),
        goods_condition: editingReport.goods_condition || "CORRECT",
        vendor_id: editingReport.vendor_id ? String(editingReport.vendor_id) : "",
        report_number: editingReport.report_number || "",
        series_id: editingReport.series_id ? String(editingReport.series_id) : "",
        lr_id: editingReport.lr_id ? String(editingReport.lr_id) : "",
        hire_challan_id: editingReport.hire_challan_id ? String(editingReport.hire_challan_id) : "",
        delivered_packages: editingReport.delivered_packages ?? 0,
        delivered_weight: editingReport.delivered_weight ?? "0.000",
        shortage_packages: editingReport.shortage_packages ?? 0,
        shortage_weight: editingReport.shortage_weight ?? "0.000",
        damage_packages: editingReport.damage_packages ?? 0,
        damage_remarks: editingReport.damage_remarks || "",
        deduction_shortage: editingReport.deduction_shortage ?? 0,
        deduction_damage: editingReport.deduction_damage ?? 0,
        deduction_delay: editingReport.deduction_delay ?? 0,
        deduction_others: editingReport.deduction_others ?? 0,
        payable_detention: editingReport.payable_detention ?? 0,
        payable_mis_others: editingReport.payable_mis_others ?? 0,
        payable_labour: editingReport.payable_labour ?? 0,
        payable_border_expense: editingReport.payable_border_expense ?? 0,
        condition_remarks: editingReport.condition_remarks || "",
      };
    }
    return {
      arrival_date: new Date().toISOString().split("T")[0],
      delivered_date: new Date().toISOString().split("T")[0],
      delivered_time: new Date().toTimeString().slice(0, 5),
      goods_condition: "CORRECT",
      vendor_id: "",
      report_number: seriesInfo?.next_number_formatted || "",
      series_id: selectedSeriesId ? String(selectedSeriesId) : "",
      lr_id: "",
      hire_challan_id: "",
      delivered_packages: 0,
      delivered_weight: "0.000",
      shortage_packages: 0,
      shortage_weight: "0.000",
      damage_packages: 0,
      damage_remarks: "",
      deduction_shortage: 0,
      deduction_damage: 0,
      deduction_delay: 0,
      deduction_others: 0,
      payable_detention: 0,
      payable_mis_others: 0,
      payable_labour: 0,
      payable_border_expense: 0,
      condition_remarks: "",
    };
  }, [editingReport, seriesInfo, selectedSeriesId]);

  // ----------------------------------------------------------------------------
  // Standardized Global Form Sections (4 Canonical Enterprise Groups)
  // ----------------------------------------------------------------------------

  const formSections: FormSectionDef[] = useMemo(() => [
    {
      id: "sec_doc_consignment",
      title: "1. Document & Consignment Details",
      description: "Automatic series sequence allocation, unloading dates, linked LR, tagged hire challan, and vendor attribution",
      columns: 4,
      customContent: (currentLR || editingReport) ? (
        <div className="bg-slate-50 dark:bg-slate-800/40 rounded-xl p-3.5 border border-slate-200 dark:border-slate-700 space-y-2 mt-2">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700 dark:text-slate-300">
            <Info className="w-3.5 h-3.5 text-indigo-500" />
            Consignment &amp; Vendor Snapshot:
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div>
              <span className="block text-[11px] text-gray-500 dark:text-gray-400">Vendor Name</span>
              <span className="font-semibold text-gray-900 dark:text-gray-100 block truncate" title={currentVendorName || "—"}>
                {currentVendorName || "—"}
              </span>
            </div>

            <div>
              <span className="block text-[11px] text-gray-500 dark:text-gray-400">Route (From → To)</span>
              <span className="font-semibold text-gray-900 dark:text-gray-100">
                {currentLR?.from_location || editingReport?.from_location || "Origin"} → {currentLR?.to_location || editingReport?.to_location || "Dest"}
              </span>
            </div>

            <div>
              <span className="block text-[11px] text-gray-500 dark:text-gray-400">Booked Cargo</span>
              <span className="font-mono font-bold text-gray-900 dark:text-gray-100">
                {currentLR?.package_count ?? editingReport?.booked_packages ?? 0} Pkgs • {currentLR?.weight ?? editingReport?.booked_weight ?? 0} MT
              </span>
            </div>

            <div>
              <span className="block text-[11px] text-gray-500 dark:text-gray-400">Truck &amp; Issued By</span>
              <span className="font-mono font-bold text-gray-900 dark:text-gray-100 flex items-center gap-1">
                <Truck className="w-3 h-3 text-gray-500" />
                {currentHC?.vehicle_number || currentLR?.hcs?.[0]?.vehicle_number || editingReport?.vehicle_number || "Direct"}
              </span>
            </div>
          </div>
        </div>
      ) : null,
      fields: [
        {
          name: "report_number",
          label: "Arrival No. (Auto)",
          type: "text",
          disabled: true,
          disabledReason: "Auto-generated automatically from the configured Arrival Report series.",
          placeholder: seriesInfo?.next_number_formatted || "Auto-generated from series",
          helperText: `Next: ${seriesInfo?.next_number_formatted || "Auto-allocated upon save"}`,
          colSpan: 1,
        },
        {
          name: "arrival_date",
          label: "Arrival Date",
          type: "date",
          required: true,
          defaultValue: new Date().toISOString().split("T")[0],
          colSpan: 1,
        },
        {
          name: "delivered_date",
          label: "Delivered Date",
          type: "date",
          required: true,
          defaultValue: new Date().toISOString().split("T")[0],
          colSpan: 1,
        },
        {
          name: "delivered_time",
          label: "Delivered Time",
          type: "text",
          placeholder: "HH:MM (e.g. 14:30)",
          colSpan: 1,
        },
        {
          name: "lr_id",
          label: "Select Consignment (LR)",
          type: "select",
          required: true,
          options: lrFieldOptions,
          placeholder: "Choose Consignment (LR/GR)",
          onChange: (newLrId) => {
            handleLrChange(String(newLrId || ""));
          },
          colSpan: 2,
        },
        {
          name: "hire_challan_id",
          label: "Tagged Hire Challan (HC)",
          type: "select",
          options: hcFieldOptions,
          disabled: !selectedLrId || (hcFieldOptions.length === 0 && !editingReport?.hire_challan_id),
          disabledReason: !selectedLrId
            ? "Please select a Consignment (LR) first"
            : hcFieldOptions.length === 0
            ? "No Hire Challans tagged to this LR (Direct/Company vehicle)"
            : undefined,
          placeholder: !selectedLrId
            ? "Please select LR first"
            : hcFieldOptions.length === 0
            ? "No Hire Challans tagged to this LR"
            : "Choose Tagged Hire Challan",
          onChange: (newHcId) => {
            setSelectedHcId(String(newHcId || ""));
            const hc = availableHCs.find((h) => String(h.id) === String(newHcId));
            if (hc?.vendor_id && formSetFieldValueRef.current) {
              setSelectedVendorId(String(hc.vendor_id));
              formSetFieldValueRef.current("vendor_id", String(hc.vendor_id));
            }
          },
          colSpan: 2,
        },
        {
          name: "vendor_id",
          label: "Vendor Name",
          type: "select",
          options: vendorFieldOptions,
          placeholder: "Select Vendor / Transporter",
          helperText: "Deductions & Additions automatically post to this Vendor's Ledger",
          onChange: (newVId) => {
            setSelectedVendorId(String(newVId || ""));
          },
          colSpan: 2,
        },
        {
          name: "goods_condition",
          label: "Goods Condition",
          type: "select",
          required: true,
          options: [
            { label: "CORRECT - Goods in Perfect Condition", value: "CORRECT" },
            { label: "SHORTAGE - Quantity Discrepancy", value: "SHORTAGE" },
            { label: "DAMAGED - Cargo Damage Detected", value: "DAMAGED" },
          ],
          colSpan: 2,
        },
      ],
    },
    {
      id: "sec_cargo_inspection",
      title: "2. Cargo Unloading & Inspection",
      description: "Delivered package tally, scale weight reconciliation, and transit shortage or damage detection",
      columns: 4,
      fields: [
        {
          name: "delivered_packages",
          label: "Delivered Packages",
          type: "number",
          required: true,
          colSpan: 1,
          onChange: (val) => {
            if (currentLR && formSetFieldValueRef.current) {
              const booked = currentLR.package_count || 0;
              const delivered = parseInt(String(val || 0), 10);
              const diff = Math.max(0, booked - delivered);
              formSetFieldValueRef.current("shortage_packages", diff);
              if (diff > 0) {
                formSetFieldValueRef.current("goods_condition", "SHORTAGE");
                setSelectedGoodsCondition("SHORTAGE");
              }
            }
          },
        },
        {
          name: "delivered_weight",
          label: "Delivered Weight (MT)",
          type: "number",
          required: true,
          colSpan: 1,
          onChange: (val) => {
            if (currentLR && formSetFieldValueRef.current) {
              const booked = currentLR.weight || 0;
              const delivered = parseFloat(String(val || 0));
              const diff = Math.max(0, parseFloat((booked - delivered).toFixed(3)));
              formSetFieldValueRef.current("shortage_weight", diff);
            }
          },
        },
        {
          name: "shortage_packages",
          label: "Shortage Packages",
          type: "number",
          colSpan: 1,
          helperText: "Auto-calculated: Booked - Delivered",
        },
        {
          name: "shortage_weight",
          label: "Shortage Weight (MT)",
          type: "number",
          colSpan: 1,
          helperText: "Auto-calculated: Booked - Delivered",
        },
        {
          name: "damage_packages",
          label: "Damaged Package Count",
          type: "number",
          colSpan: 1,
          placeholder: "0",
          onChange: (val) => {
            const dmg = parseInt(String(val || 0), 10);
            if (dmg > 0 && formSetFieldValueRef.current) {
              formSetFieldValueRef.current("goods_condition", "DAMAGED");
              setSelectedGoodsCondition("DAMAGED");
            }
          },
        },
        {
          name: "damage_remarks",
          label: "Damage Remarks / Seal Notes",
          type: "text",
          colSpan: 3,
          placeholder: "e.g. Moisture damage on 1 box, seal intact upon arrival",
        },
      ],
    },
    {
      id: "sec_settlement_commercials",
      title: "3. Deductions & Additional Payables",
      description: "Transit debits (shortage, damage, delay) and additional operational unloading expenses (auto-posted to Vendor Ledger)",
      columns: 4,
      customContent: (
        <div className="space-y-2 mt-2">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 p-3 bg-slate-50 dark:bg-slate-800/60 rounded-xl border border-slate-200 dark:border-slate-700 font-mono text-xs">
            <div className="flex flex-wrap items-center gap-3">
              <span className="text-rose-600 dark:text-rose-400 font-semibold">
                Total Deductions: -{formatCurrency(totalDeductionsCalc)}
              </span>
              <span className="text-gray-300 dark:text-gray-600">|</span>
              <span className="text-emerald-600 dark:text-emerald-400 font-semibold">
                Total Additions: +{formatCurrency(totalAdditionalPayableCalc)}
              </span>
            </div>
            <div className="font-bold">
              Net Settlement Impact:{" "}
              <span className={netBalanceCalc >= 0 ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"}>
                {netBalanceCalc >= 0 ? "+" : ""}{formatCurrency(netBalanceCalc)}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-1.5 text-[11px] font-sans text-indigo-700 dark:text-indigo-400 font-medium px-1">
            <CheckCircle2 className="w-3.5 h-3.5 shrink-0 text-indigo-600" />
            <span>Any shortage, damage, or expense adjustment automatically generates and posts balanced Debit/Credit entries directly to the selected Vendor&apos;s Ledger.</span>
          </div>
        </div>
      ),
      fields: [
        {
          name: "deduction_shortage",
          label: "Shortage (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "deduction_damage",
          label: "Damage (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "deduction_delay",
          label: "Delay in Transit (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "deduction_others",
          label: "Other Deductions (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "payable_detention",
          label: "Detention (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "payable_mis_others",
          label: "MIS / Others (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "payable_labour",
          label: "Labour at Unloading (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "payable_border_expense",
          label: "Border Expense (₹)",
          type: "number",
          placeholder: "0.00",
        },
      ],
    },
    {
      id: "sec_remarks",
      title: "4. Remarks & Observations",
      description: "Warehouse bay notes, receiver acknowledgement, and general unloading observations",
      columns: 1,
      fields: [
        {
          name: "condition_remarks",
          label: "General Unloading & Gate Remarks",
          type: "textarea",
          placeholder: "Unloading supervisor notes, warehouse bay, vehicle detention log...",
        },
      ],
    },
  ], [
    seriesInfo,
    currentLR,
    editingReport,
    currentHC,
    lrFieldOptions,
    hcFieldOptions,
    vendorFieldOptions,
    selectedLrId,
    currentVendorName,
    availableHCs,
    totalDeductionsCalc,
    totalAdditionalPayableCalc,
    netBalanceCalc,
  ]);

  // Reset form when drawer opens/closes
  const resetForm = () => {
    setEditingReport(null);
    setSelectedLrId("");
    setSelectedHcId("");
    setSelectedVendorId("");
    setSelectedGoodsCondition("CORRECT");
    setDedShortage("0");
    setDedOthers("0");
    setDedDamage("0");
    setDedDelay("0");
    setPayDetention("0");
    setPayMisOthers("0");
    setPayLabour("0");
    setPayBorderExpense("0");
  };

  const handleOpenCreate = async () => {
    resetForm();
    setIsDrawerOpen(true);
    try {
      const s = await apiClient<SeriesCheckInfo>("/api/v1/transport/arrival-reports/next-number");
      if (s) {
        setSeriesInfo(s);
        const sid = s.id || (s as any).series_id;
        if (sid) {
          setSelectedSeriesId(Number(sid));
        }
      }
    } catch {
      // fallback
    }
  };

  const openEditDrawer = (report: ArrivalReportRecord) => {
    setEditingReport(report);
    if (report.series_id) {
      setSelectedSeriesId(report.series_id);
    }
    setSelectedLrId(String(report.lr_id));
    setSelectedHcId(report.hire_challan_id ? String(report.hire_challan_id) : "");
    setSelectedVendorId(report.vendor_id ? String(report.vendor_id) : "");
    setSelectedGoodsCondition(report.goods_condition || "CORRECT");

    setDedShortage(String(report.deduction_shortage ?? 0));
    setDedOthers(String(report.deduction_others ?? 0));
    setDedDamage(String(report.deduction_damage ?? 0));
    setDedDelay(String(report.deduction_delay ?? 0));

    setPayDetention(String(report.payable_detention ?? 0));
    setPayMisOthers(String(report.payable_mis_others ?? 0));
    setPayLabour(String(report.payable_labour ?? 0));
    setPayBorderExpense(String(report.payable_border_expense ?? 0));

    setIsDrawerOpen(true);
  };

  // ----------------------------------------------------------------------------
  // Submit Handler
  // ----------------------------------------------------------------------------

  const handleSaveArrivalReport = async (values: Record<string, any>) => {
    if (!values.lr_id) {
      toast.error("Please select a Consignment (LR) first.");
      return;
    }
    if (!values.arrival_date) {
      toast.error("Arrival Date is required.");
      return;
    }

    setIsSubmitting(true);
    try {
      const payload = {
        arrival_date: values.arrival_date,
        delivered_date: values.delivered_date || values.arrival_date,
        delivered_time: values.delivered_time ? String(values.delivered_time).trim() : undefined,
        goods_condition: values.goods_condition || selectedGoodsCondition || "CORRECT",
        report_number: values.report_number ? String(values.report_number).trim() : undefined,
        series_id: selectedSeriesId ? Number(selectedSeriesId) : undefined,
        lr_id: parseInt(values.lr_id, 10),
        hire_challan_id: values.hire_challan_id ? parseInt(values.hire_challan_id, 10) : undefined,

        vendor_id: values.vendor_id ? parseInt(values.vendor_id, 10) : (currentHC?.vendor_id || currentLR?.vendor_id || editingReport?.vendor_id || undefined),
        vendor_name: currentVendorName || currentHC?.vendor_name || currentLR?.vendor_name || editingReport?.vendor_name || undefined,
        customer_name: currentLR?.customer_name || editingReport?.customer_name,
        from_location: currentLR?.from_location || editingReport?.from_location,
        to_location: currentLR?.to_location || editingReport?.to_location,
        lr_date: currentLR?.lr_date || editingReport?.lr_date,
        transit_days: currentLR?.transit_days ?? editingReport?.transit_days ?? 0,
        eta: currentLR?.eta || editingReport?.eta,
        booked_packages: currentLR?.package_count ?? editingReport?.booked_packages ?? 0,
        booked_weight: currentLR?.weight ?? editingReport?.booked_weight ?? 0,
        issued_by: currentHC?.issued_by || editingReport?.issued_by || "Operations Executive",
        vehicle_number: currentHC?.vehicle_number || currentLR?.hcs?.[0]?.vehicle_number || editingReport?.vehicle_number || "",

        delivered_packages: parseInt(values.delivered_packages, 10) || 0,
        delivered_weight: parseFloat(values.delivered_weight) || 0,
        shortage_packages: parseInt(values.shortage_packages, 10) || 0,
        shortage_weight: parseFloat(values.shortage_weight) || 0,
        damage_packages: parseInt(values.damage_packages, 10) || 0,
        damage_remarks: values.damage_remarks ? String(values.damage_remarks).trim() : undefined,

        deduction_shortage: parseFloat(values.deduction_shortage) || 0,
        deduction_damage: parseFloat(values.deduction_damage) || 0,
        deduction_delay: parseFloat(values.deduction_delay) || 0,
        deduction_others: parseFloat(values.deduction_others) || 0,
        total_deductions: totalDeductionsCalc,

        payable_detention: parseFloat(values.payable_detention) || 0,
        payable_mis_others: parseFloat(values.payable_mis_others) || 0,
        payable_labour: parseFloat(values.payable_labour) || 0,
        payable_border_expense: parseFloat(values.payable_border_expense) || 0,
        total_additional_payable: totalAdditionalPayableCalc,

        net_amount: netBalanceCalc,
        condition_remarks: values.condition_remarks ? String(values.condition_remarks).trim() : undefined,
      };

      if (editingReport) {
        await apiClient(`/api/v1/transport/arrival-reports/${editingReport.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success(`Arrival Report ${editingReport.report_number} updated successfully.`);
      } else {
        await apiClient("/api/v1/transport/arrival-reports", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success("Arrival Report recorded successfully.");
      }

      setIsDrawerOpen(false);
      resetForm();
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to save arrival report.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (id: number, repNo: string) => {
    if (!confirm(`Are you sure you want to delete Arrival Report ${repNo}? This will revert cargo status.`)) {
      return;
    }
    try {
      await apiClient(`/api/v1/transport/arrival-reports/${id}`, {
        method: "DELETE",
      });
      toast.success(`Arrival Report ${repNo} deleted.`);
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to delete arrival report.");
    }
  };

  // ----------------------------------------------------------------------------
  // Filtered Table Data & KPIs
  // ----------------------------------------------------------------------------

  const filteredData = useMemo(() => {
    if (!searchQuery.trim()) return data;
    const q = searchQuery.toLowerCase().trim();
    return data.filter((r) => {
      return (
        r.report_number.toLowerCase().trim().startsWith((q).trim()) ||
        (r.lr_number && r.lr_number.toLowerCase().trim().startsWith((q).trim())) ||
        (r.challan_number && r.challan_number.toLowerCase().trim().startsWith((q).trim())) ||
        (r.vendor_name && r.vendor_name.toLowerCase().trim().startsWith((q).trim())) ||
        (r.customer_name && r.customer_name.toLowerCase().trim().startsWith((q).trim())) ||
        (r.goods_condition && r.goods_condition.toLowerCase().trim().startsWith((q).trim())) ||
        (r.vehicle_number && r.vehicle_number.toLowerCase().trim().startsWith((q).trim())) ||
        (r.from_location && r.from_location.toLowerCase().trim().startsWith((q).trim())) ||
        (r.to_location && r.to_location.toLowerCase().trim().startsWith((q).trim())) ||
        (r.issued_by && r.issued_by.toLowerCase().trim().startsWith((q).trim()))
      );
    });
  }, [data, searchQuery]);

  const kpis = useMemo(() => {
    const totalReports = data.length;
    let totalDeliveredPkgs = 0;
    let totalShortagePkgs = 0;
    let totalDamagePkgs = 0;
    let totalDeductions = 0;
    let totalPayables = 0;

    data.forEach((r) => {
      totalDeliveredPkgs += r.delivered_packages || 0;
      totalShortagePkgs += r.shortage_packages || 0;
      totalDamagePkgs += r.damage_packages || 0;
      totalDeductions += parseFloat(String(r.total_deductions || 0));
      totalPayables += parseFloat(String(r.total_additional_payable || 0));
    });

    return {
      totalReports,
      totalDeliveredPkgs,
      totalExceptions: totalShortagePkgs + totalDamagePkgs,
      totalDeductions,
      totalPayables,
    };
  }, [data]);

  // ----------------------------------------------------------------------------
  // Table Columns & Standard Row Actions
  // ----------------------------------------------------------------------------

  const columns: ColumnDef<ArrivalReportRecord>[] = [
    {
      key: "report_number",
      header: "Arrival No & Date",
      sortable: true,
      cell: (row) => (
        <div>
          <div className="flex items-center gap-1.5">
            <span
              onClick={() => setSelectedReport(row)}
              className="font-mono font-bold text-gray-900 dark:text-gray-100 text-sm hover:text-indigo-600 dark:hover:text-indigo-400 cursor-pointer hover:underline"
              title="Click to preview & print"
            >
              {row.report_number}
            </span>
            <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
              Auto Series
            </span>
          </div>
          <span className="block text-[11px] text-gray-500 dark:text-gray-400 mt-0.5 flex items-center gap-1">
            <Calendar className="w-3 h-3 text-gray-400" />
            {formatDate(row.arrival_date)} {row.delivered_time ? `• ${row.delivered_time}` : ""}
          </span>
        </div>
      ),
    },
    {
      key: "lr_number",
      header: "Consignment (LR)",
      sortable: true,
      cell: (row) => (
        <div>
          <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400 block">
            {row.lr_number || `LR #${row.lr_id}`}
          </span>
          {row.lr_date && (
            <span className="text-[11px] text-gray-500 dark:text-gray-400 block">
              Dated: {formatDate(row.lr_date)}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "hc_vehicle",
      header: "Hire Challan & Vehicle",
      cell: (row) => (
        <div>
          <div className="flex items-center gap-1.5">
            <span className="font-mono text-xs font-semibold text-gray-800 dark:text-gray-200">
              {row.challan_number || (row.hire_challan_id ? `HC #${row.hire_challan_id}` : "Direct")}
            </span>
          </div>
          {row.vehicle_number ? (
            <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 text-[11px] font-mono font-bold text-gray-700 dark:text-gray-300 mt-0.5">
              <Truck className="w-2.5 h-2.5 text-gray-500" />
              {row.vehicle_number}
            </span>
          ) : (
            <span className="text-[11px] text-gray-400 italic">No Vehicle</span>
          )}
        </div>
      ),
    },
    {
      key: "route_vendor",
      header: "Vendor & Route",
      cell: (row) => (
        <div className="max-w-[200px]">
          <span className="text-xs font-bold text-gray-900 dark:text-gray-100 block truncate" title={row.vendor_name || row.customer_name || ""}>
            {row.vendor_name || row.customer_name || "—"}
          </span>
          {(row.from_location || row.to_location) && (
            <span className="text-[11px] text-gray-500 dark:text-gray-400 flex items-center gap-1 mt-0.5">
              <MapPin className="w-2.5 h-2.5 text-gray-400 shrink-0" />
              <span className="truncate">{row.from_location || "Origin"} → {row.to_location || "Dest"}</span>
            </span>
          )}
        </div>
      ),
    },
    {
      key: "packages",
      header: "Delivered / Booked",
      isNumeric: true,
      cell: (row) => (
        <div className="font-mono text-xs text-right">
          <div className="font-bold text-emerald-600 dark:text-emerald-400">
            {row.delivered_packages} Pkgs
            <span className="text-[10px] text-gray-400 font-normal ml-1">
              / {row.booked_packages || row.delivered_packages}
            </span>
          </div>
          <div className="text-[11px] text-gray-500 dark:text-gray-400">
            {parseFloat(String(row.delivered_weight || 0)).toFixed(3)} MT
          </div>
        </div>
      ),
    },
    {
      key: "exceptions",
      header: "Condition & Exceptions",
      align: "center",
      cell: (row) => {
        const cond = row.goods_condition || "CORRECT";
        const hasShort = (row.shortage_packages || 0) > 0;
        const hasDmg = (row.damage_packages || 0) > 0;
        return (
          <div className="flex flex-col gap-1 items-center">
            <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-bold ${
              cond === "CORRECT"
                ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800"
                : cond === "SHORTAGE"
                ? "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300 border border-amber-200 dark:border-amber-800"
                : "bg-rose-50 text-rose-700 dark:bg-rose-950 dark:text-rose-300 border border-rose-200 dark:border-rose-800"
            }`}>
              {cond === "CORRECT" ? <CheckCircle2 className="w-2.5 h-2.5" /> : <AlertTriangle className="w-2.5 h-2.5" />}
              {cond}
            </span>
            {hasShort && (
              <span className="text-[10px] font-semibold text-amber-600 dark:text-amber-400">
                {row.shortage_packages} Short
              </span>
            )}
            {hasDmg && (
              <span className="text-[10px] font-semibold text-rose-600 dark:text-rose-400">
                {row.damage_packages} Damaged
              </span>
            )}
          </div>
        );
      },
    },
    {
      key: "financials",
      header: "Deduction / Addition",
      isNumeric: true,
      cell: (row) => {
        const ded = parseFloat(String(row.total_deductions || 0));
        const pay = parseFloat(String(row.total_additional_payable || 0));
        return (
          <div className="font-mono text-xs text-right">
            {pay > 0 && (
              <div className="text-emerald-600 dark:text-emerald-400 font-semibold flex items-center justify-end gap-1">
                <TrendingUp className="w-3 h-3" />
                +{formatCurrency(pay)}
              </div>
            )}
            {ded > 0 && (
              <div className="text-rose-600 dark:text-rose-400 font-semibold flex items-center justify-end gap-1">
                <TrendingDown className="w-3 h-3" />
                -{formatCurrency(ded)}
              </div>
            )}
            {pay === 0 && ded === 0 && (
              <span className="text-gray-400 text-[11px]">₹0.00</span>
            )}
            {row.debit_note_number && (
              <span className="block text-[9.5px] font-mono font-semibold text-rose-700 dark:text-rose-400 mt-0.5">
                DN: {row.debit_note_number}
              </span>
            )}
            {row.credit_note_number && (
              <span className="block text-[9.5px] font-mono font-semibold text-emerald-700 dark:text-emerald-400 mt-0.5">
                CN: {row.credit_note_number}
              </span>
            )}
          </div>
        );
      },
    },
    {
      key: "status",
      header: "Status",
      align: "center",
      cell: (row) => <StatusBadge status={row.status || "COMPLETED"} />,
    },
    {
      key: "issued_by",
      header: "Issued By",
      cell: (row) => (
        <div className="text-xs">
          <span className="font-medium text-gray-800 dark:text-gray-200 flex items-center gap-1">
            <User className="w-3 h-3 text-gray-400" />
            {row.issued_by || "Operations"}
          </span>
        </div>
      ),
    },
  ];

  const actions: RowAction<ArrivalReportRecord>[] = [
    {
      label: "Print Preview",
      icon: <Printer className="w-4 h-4 text-emerald-600" />,
      onClick: (row) => setSelectedReport(row),
    },
    {
      label: "Edit Arrival Report",
      icon: <Pencil className="w-4 h-4 text-blue-600" />,
      onClick: (row) => openEditDrawer(row),
    },
    {
      label: "Delete",
      icon: <Trash2 className="w-4 h-4 text-rose-600" />,
      variant: "danger",
      onClick: (row) => handleDelete(row.id, row.report_number),
    },
  ];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <PageHeader
        title="Destination Arrival Reports"
        description="Inspect destination vehicle arrivals, record physical unloading counts, log shortages/damages, and compute transit deductions & extra payables."
        breadcrumbs={[
          { label: "Transport", href: "/transport/arrival-reports" },
          { label: "Arrival Reports" },
        ]}
        primaryAction={{
          label: "File Arrival Report",
          icon: <Plus className="w-4 h-4" />,
          onClick: handleOpenCreate,
        }}
      />

      {/* KPI Stats Bar */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <KpiCard
          title="Total Arrivals"
          value={kpis.totalReports}
          icon={<PackageCheck className="w-4 h-4 text-indigo-600" />}
          subtext="Documented Hub Unloadings"
        />
        <KpiCard
          title="Delivered Cargo"
          value={`${kpis.totalDeliveredPkgs} Pkgs`}
          icon={<Package className="w-4 h-4 text-emerald-600" />}
          subtext="Physical Count Received"
        />
        <KpiCard
          title="Cargo Exceptions"
          value={kpis.totalExceptions}
          icon={<AlertTriangle className="w-4 h-4 text-amber-600" />}
          subtext="Shortages & Damages Logged"
        />
        <KpiCard
          title="Total Deductions"
          value={formatCurrency(kpis.totalDeductions)}
          icon={<TrendingDown className="w-4 h-4 text-rose-600" />}
          subtext="Damage / Shortage / Delay"
        />
        <KpiCard
          title="Additional Payable"
          value={formatCurrency(kpis.totalPayables)}
          icon={<TrendingUp className="w-4 h-4 text-teal-600" />}
          subtext="Detention, Labour & MIS"
        />
      </div>

      {/* Main Data Table with Unified Search & Filter Bar */}
      <DataTable
        columns={columns}
        data={filteredData}
        isLoading={isLoading}
        isError={isError}
        errorMessage={errorMessage}
        onRetry={loadData}
        actions={actions}
        searchable={false}
        filterBar={{
          searchValue: searchQuery,
          onSearchChange: setSearchQuery,
          searchPlaceholder: "Search report #, LR, challan, vendor, vehicle...",
          onClear: () => setSearchQuery(""),
          hasActiveFilters: Boolean(searchQuery.trim()),
        }}
        hasActiveFilters={Boolean(searchQuery.trim())}
        onResetFilters={() => setSearchQuery("")}
        emptyMessage="No arrival reports filed yet"
        emptySubtext="Record cargo arrival at destination hub to track unloading counts, transit shortages, damages, and detention deductions."
        emptyAction={{
          label: "File Arrival Report",
          onClick: handleOpenCreate,
        }}
      />

      {/* Create / Edit Arrival Report Form Drawer */}
      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => {
          setIsDrawerOpen(false);
          setEditingReport(null);
        }}
        title={editingReport ? `Edit Arrival Report: ${editingReport.report_number}` : "File Cargo Arrival Report"}
        description={
          editingReport
            ? "Update destination unloading tally, shortages, damages, and transit deductions."
            : "Inspect destination unloading, record tally, and document cargo exceptions."
        }
        width="xl"
      >
        <Form
          key={editingReport ? `edit-${editingReport.id}` : `create-${selectedSeriesId || 'new'}`}
          sections={formSections}
          initialValues={formInitialValues}
          setFieldValueRef={formSetFieldValueRef}
          onChange={handleFormValuesChange}
          onSubmit={handleSaveArrivalReport}
          onCancel={() => {
            setIsDrawerOpen(false);
            setEditingReport(null);
          }}
          submitLabel={editingReport ? 'Update Arrival Report' : 'Record Arrival Report'}
          isLoading={isSubmitting}
        />
      </EntityDrawer>

      {/* View Detail Modal / Printable Arrival Slip */}
      <ArrivalReportViewModal
        isOpen={Boolean(selectedReport)}
        report={selectedReport}
        onClose={() => setSelectedReport(null)}
        onEdit={(rep) => {
          setSelectedReport(null);
          openEditDrawer(rep);
        }}
      />
    </div>
  );
}
