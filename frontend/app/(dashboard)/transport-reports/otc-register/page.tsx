"use client";

import React, { useState, useEffect, useMemo, useRef, useCallback } from "react";
import Link from "next/link";
import {
  RefreshCw,
  Download,
  Printer,
  Search,
  SlidersHorizontal,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  ArrowUpDown,
  Calendar,
  X,
  AlertCircle,
  FileText,
  Truck,
  Wallet,
  Scale,
  Filter,
  FileSpreadsheet,
  IndianRupee,
  Eye,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { toast } from "@/lib/toast";
import {
  OwnTruckChallanViewModal,
  OwnTruckChallanPrintRecord,
} from "@/components/modals/own-truck-challan-view-modal";
import { Button } from "@/components/ui/button";

export interface OTCRegisterRow {
  id: number;
  otc_number: string;
  otc_date: string;
  status: string;
  issuing_office_id?: number | null;
  issuing_office_name?: string | null;
  issuing_office_code?: string | null;
  company_vehicle_id: number;
  vehicle_number: string;
  vehicle_type?: string | null;
  driver_id: number;
  driver_name?: string | null;
  driver_phone?: string | null;
  lr_id?: number | null;
  lr_number?: string | null;
  job_number?: string | null;
  trip_number?: string | null;
  from_location?: string | null;
  to_location?: string | null;
  opening_odometer_km?: number | null;
  closing_odometer_km?: number | null;
  total_km?: number | null;
  freight_revenue: string | number;
  total_advances: string | number;
  open_advance_balance: string | number;
  total_trip_expenses: string | number;
  driver_paid_expenses: string | number;
  company_paid_expenses: string | number;
  market_hire_benchmark: string | number;
  own_vs_market_variance: string | number;
  is_billed: boolean;
  driver_settled: boolean;
  remarks?: string | null;
  closure_remarks?: string | null;
  actions?: any;
}

interface VehicleOption {
  vehicle_number: string;
  vehicle_type?: string | null;
}

interface ColumnConfig {
  key: keyof OTCRegisterRow;
  label: string;
  defaultVisible: boolean;
  align?: "left" | "right" | "center";
  minWidth?: string;
}

const AVAILABLE_COLUMNS: ColumnConfig[] = [
  { key: "otc_number", label: "OTC No.", defaultVisible: true, minWidth: "130px" },
  { key: "otc_date", label: "Date", defaultVisible: true, minWidth: "105px" },
  { key: "issuing_office_name", label: "Issuing Office", defaultVisible: true, minWidth: "110px" },
  { key: "status", label: "Status", defaultVisible: true, minWidth: "100px" },
  { key: "vehicle_number", label: "Company Vehicle", defaultVisible: true, minWidth: "125px" },
  { key: "driver_name", label: "Driver", defaultVisible: true, minWidth: "135px" },
  { key: "lr_number", label: "Linked LR", defaultVisible: true, minWidth: "120px" },
  { key: "from_location", label: "From", defaultVisible: true, minWidth: "110px" },
  { key: "to_location", label: "To", defaultVisible: true, minWidth: "110px" },
  { key: "total_km", label: "Total KM", defaultVisible: true, align: "right", minWidth: "90px" },
  { key: "total_advances", label: "Advance (ATD)", defaultVisible: true, align: "right", minWidth: "110px" },
  { key: "total_trip_expenses", label: "Trip Expenses", defaultVisible: true, align: "right", minWidth: "115px" },
  { key: "freight_revenue", label: "Freight Revenue", defaultVisible: true, align: "right", minWidth: "120px" },
  { key: "market_hire_benchmark", label: "Market Benchmark", defaultVisible: true, align: "right", minWidth: "130px" },
  // Toggleable extra OTC columns
  { key: "own_vs_market_variance", label: "Own vs Market", defaultVisible: false, align: "right", minWidth: "120px" },
  { key: "open_advance_balance", label: "Open Advance Bal.", defaultVisible: false, align: "right", minWidth: "125px" },
  { key: "driver_paid_expenses", label: "Driver Paid Exp.", defaultVisible: false, align: "right", minWidth: "120px" },
  { key: "company_paid_expenses", label: "Company Paid Exp.", defaultVisible: false, align: "right", minWidth: "125px" },
  { key: "vehicle_type", label: "Vehicle Type", defaultVisible: false, minWidth: "110px" },
  { key: "driver_phone", label: "Driver Phone", defaultVisible: false, minWidth: "115px" },
  { key: "job_number", label: "Job No.", defaultVisible: false, minWidth: "120px" },
  { key: "trip_number", label: "Trip No.", defaultVisible: false, minWidth: "115px" },
  { key: "opening_odometer_km", label: "Opening KM", defaultVisible: false, align: "right", minWidth: "100px" },
  { key: "closing_odometer_km", label: "Closing KM", defaultVisible: false, align: "right", minWidth: "100px" },
  { key: "is_billed", label: "LR Billed", defaultVisible: false, align: "center", minWidth: "90px" },
  { key: "driver_settled", label: "Driver Settled", defaultVisible: false, align: "center", minWidth: "105px" },
  { key: "remarks", label: "Remarks", defaultVisible: false, minWidth: "160px" },
  { key: "actions", label: "Actions", defaultVisible: true, minWidth: "90px", align: "center" },
];

function formatOfficeName(name?: string | null): string {
  if (!name) return "Delhi";
  const cleaned = name.replace(/^HEAD OFFICE[\s\-_:]*/i, "").trim();
  if (!cleaned) return name;
  return cleaned.charAt(0).toUpperCase() + cleaned.slice(1).toLowerCase();
}

function getDefaultFinancialYearDates() {
  const now = new Date();
  const currentYear = now.getFullYear();
  const fyStartYear = now.getMonth() >= 3 ? currentYear : currentYear - 1;
  const fromDate = `${fyStartYear}-04-01`;
  const toMonth = String(now.getMonth() + 1).padStart(2, "0");
  const toDay = String(now.getDate()).padStart(2, "0");
  return { fromDate, toDate: `${currentYear}-${toMonth}-${toDay}` };
}

function toOtcPrintRecord(r: any): OwnTruckChallanPrintRecord {
  const totExp = Number(r.total_trip_expenses || 0);
  const bench = Number(r.market_hire_benchmark || 0);
  const rev = Number(r.lr_freight_revenue ?? r.freight_revenue ?? 0);
  return {
    ...r,
    from_location: r.from_location || "",
    to_location: r.to_location || "",
    total_advances_paid: Number(r.total_advances_paid ?? r.total_advances ?? 0),
    lr_freight_revenue: rev,
    estimated_own_profit: r.estimated_own_profit ?? rev - totExp,
    benchmark_profit: r.benchmark_profit ?? rev - bench,
    own_vs_market_variance: r.own_vs_market_variance ?? bench - totExp,
    is_lr_billed: Boolean(r.is_lr_billed ?? r.is_billed),
    has_settled_driver: Boolean(r.has_settled_driver ?? r.driver_settled),
  };
}

export default function OTCRegisterPage() {
  const defaultDates = useMemo(() => getDefaultFinancialYearDates(), []);
  const [fromDate, setFromDate] = useState<string>(defaultDates.fromDate);
  const [toDate, setToDate] = useState<string>(defaultDates.toDate);
  const [appliedFromDate, setAppliedFromDate] = useState<string>(defaultDates.fromDate);
  const [appliedToDate, setAppliedToDate] = useState<string>(defaultDates.toDate);

  const [selectedVehicle, setSelectedVehicle] = useState<string>("");
  const [selectedStatus, setSelectedStatus] = useState<string>("ALL");
  const [vehicles, setVehicles] = useState<VehicleOption[]>([]);

  const [data, setData] = useState<OTCRegisterRow[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [dateValidationError, setDateValidationError] = useState<string | null>(null);

  const [searchTerm, setSearchTerm] = useState("");
  const [sortKey, setSortKey] = useState<keyof OTCRegisterRow>("otc_number");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const [currentPage, setCurrentPage] = useState<number>(1);
  const [pageSize, setPageSize] = useState<number>(25);

  const [visibleColumns, setVisibleColumns] = useState<Record<string, boolean>>(() => {
    const initial: Record<string, boolean> = {};
    AVAILABLE_COLUMNS.forEach((col) => {
      initial[col.key] = col.defaultVisible;
    });
    return initial;
  });
  const [isColMenuOpen, setIsColMenuOpen] = useState(false);
  const colMenuRef = useRef<HTMLDivElement>(null);

  const tableContainerRef = useRef<HTMLDivElement>(null);
  const rafScrollRef = useRef<number | null>(null);
  const [canScrollHorizontally, setCanScrollHorizontally] = useState(false);
  const [scrollPosition, setScrollPosition] = useState(0);
  const [maxScrollLeft, setMaxScrollLeft] = useState(0);

  const [selectedOtcForView, setSelectedOtcForView] = useState<OwnTruckChallanPrintRecord | null>(null);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);

  const handleOpenOtcView = async (row: OTCRegisterRow) => {
    try {
      const full = await apiClient<any>(`/api/v1/transport/own-truck-challans/${row.id}`);
      setSelectedOtcForView(toOtcPrintRecord(full || row));
    } catch {
      setSelectedOtcForView(toOtcPrintRecord(row));
    }
    setIsViewModalOpen(true);
  };

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (colMenuRef.current && !colMenuRef.current.contains(event.target as Node)) {
        setIsColMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  useEffect(() => {
    apiClient<any[]>("/api/v1/transport/company-vehicles")
      .then((res) => {
        if (Array.isArray(res)) {
          setVehicles(res.map((v) => ({ vehicle_number: v.vehicle_number, vehicle_type: v.vehicle_type })));
        }
      })
      .catch(() => {});
  }, []);

  const loadData = async (
    fDate = fromDate,
    tDate = toDate,
    vehicleNum = selectedVehicle,
    statusVal = selectedStatus
  ) => {
    if (fDate && tDate && fDate > tDate) {
      setDateValidationError("From Date cannot be later than To Date.");
      return;
    }
    setDateValidationError(null);
    setIsLoading(true);
    setErrorMessage(null);

    try {
      const params = new URLSearchParams();
      if (fDate) params.append("from_date", fDate);
      if (tDate) params.append("to_date", tDate);
      if (vehicleNum) params.append("vehicle_number", vehicleNum);
      if (statusVal && statusVal !== "ALL") params.append("status", statusVal);

      const qs = params.toString();
      const res = await apiClient<OTCRegisterRow[]>(
        `/api/v1/transport-reports/otc-register${qs ? `?${qs}` : ""}`
      );
      const rows = Array.isArray(res) ? res : [];
      setData(rows);
      setAppliedFromDate(fDate);
      setAppliedToDate(tDate);
      setCurrentPage(1);

      setVehicles((prev) => {
        if (prev.length > 0) return prev;
        const seen = new Map<string, string | null | undefined>();
        rows.forEach((r) => {
          if (r.vehicle_number && !seen.has(r.vehicle_number)) {
            seen.set(r.vehicle_number, r.vehicle_type);
          }
        });
        return Array.from(seen.entries()).map(([vehicle_number, vehicle_type]) => ({
          vehicle_number,
          vehicle_type,
        }));
      });
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to load OTC register from server.");
    } finally {
      setIsLoading(false);
      setIsSubmitting(false);
    }
  };

  useEffect(() => {
    loadData(defaultDates.fromDate, defaultDates.toDate, "", "ALL");
  }, []);

  const handleFilterSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    loadData(fromDate, toDate, selectedVehicle, selectedStatus);
  };

  const handleResetFilters = () => {
    setFromDate(defaultDates.fromDate);
    setToDate(defaultDates.toDate);
    setSelectedVehicle("");
    setSelectedStatus("ALL");
    setDateValidationError(null);
    setSearchTerm("");
    setCurrentPage(1);
    loadData(defaultDates.fromDate, defaultDates.toDate, "", "ALL");
    toast.success("Filters reset to default reporting period");
  };

  const toggleColumn = (key: string) => {
    setVisibleColumns((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleResetColumns = () => {
    const reset: Record<string, boolean> = {};
    AVAILABLE_COLUMNS.forEach((col) => {
      reset[col.key] = col.defaultVisible;
    });
    setVisibleColumns(reset);
  };

  const handleSelectAllColumns = () => {
    const all: Record<string, boolean> = {};
    AVAILABLE_COLUMNS.forEach((col) => {
      all[col.key] = true;
    });
    setVisibleColumns(all);
  };

  const handleSort = (key: keyof OTCRegisterRow) => {
    if (sortKey === key) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc");
    } else {
      setSortKey(key);
      setSortOrder("asc");
    }
  };

  const filteredData = useMemo(() => {
    if (!searchTerm.trim()) return data;
    const term = searchTerm.toLowerCase().trim();
    return data.filter((row) =>
      [
        row.otc_number,
        row.vehicle_number,
        row.driver_name,
        row.driver_phone,
        row.lr_number,
        row.job_number,
        row.trip_number,
        row.from_location,
        row.to_location,
        row.issuing_office_name,
        row.status,
        row.remarks,
      ].some((v) => String(v || "").toLowerCase().includes(term))
    );
  }, [data, searchTerm]);

  const sortedData = useMemo(() => {
    return [...filteredData].sort((a, b) => {
      const aVal = a[sortKey];
      const bVal = b[sortKey];
      if (aVal === bVal) return 0;
      if (aVal === null || aVal === undefined) return 1;
      if (bVal === null || bVal === undefined) return -1;
      const comparison =
        typeof aVal === "number" && typeof bVal === "number"
          ? aVal - bVal
          : String(aVal).localeCompare(String(bVal), undefined, { numeric: true, sensitivity: "base" });
      return sortOrder === "asc" ? comparison : -comparison;
    });
  }, [filteredData, sortKey, sortOrder]);

  const totals = useMemo(() => {
    let freightRevenue = 0;
    let tripExpenses = 0;
    let advances = 0;
    let benchmark = 0;
    filteredData.forEach((row) => {
      if (row.status === "CANCELLED") return;
      freightRevenue += Number(row.freight_revenue) || 0;
      tripExpenses += Number(row.total_trip_expenses) || 0;
      advances += Number(row.total_advances) || 0;
      benchmark += Number(row.market_hire_benchmark) || 0;
    });
    return {
      count: filteredData.length,
      freightRevenue,
      tripExpenses,
      advances,
      benchmark,
    };
  }, [filteredData]);

  const totalEntries = sortedData.length;
  const isShowAll = pageSize === -1 || pageSize >= totalEntries;
  const totalPages = isShowAll ? 1 : Math.ceil(totalEntries / pageSize) || 1;
  const currentPageSafe = Math.min(Math.max(1, currentPage), totalPages);

  const paginatedData = useMemo(() => {
    if (isShowAll) return sortedData;
    const startIndex = (currentPageSafe - 1) * pageSize;
    return sortedData.slice(startIndex, startIndex + pageSize);
  }, [sortedData, currentPageSafe, pageSize, isShowAll]);

  const startIndexDisplay = totalEntries === 0 ? 0 : (currentPageSafe - 1) * (pageSize === -1 ? totalEntries : pageSize) + 1;
  const endIndexDisplay = isShowAll ? totalEntries : Math.min(currentPageSafe * pageSize, totalEntries);

  const checkScrollable = useCallback(() => {
    const el = tableContainerRef.current;
    if (!el) return;
    setCanScrollHorizontally(el.scrollWidth > el.clientWidth + 4);
    setMaxScrollLeft(Math.max(0, el.scrollWidth - el.clientWidth));
    setScrollPosition(el.scrollLeft);
  }, []);

  useEffect(() => {
    checkScrollable();
    const el = tableContainerRef.current;
    if (!el) return;
    const handleScroll = () => {
      if (rafScrollRef.current) cancelAnimationFrame(rafScrollRef.current);
      rafScrollRef.current = requestAnimationFrame(() => {
        if (tableContainerRef.current) setScrollPosition(tableContainerRef.current.scrollLeft);
      });
    };
    el.addEventListener("scroll", handleScroll, { passive: true });
    window.addEventListener("resize", checkScrollable);
    let ro: ResizeObserver | null = null;
    if (typeof ResizeObserver !== "undefined") {
      ro = new ResizeObserver(checkScrollable);
      ro.observe(el);
    }
    return () => {
      el.removeEventListener("scroll", handleScroll);
      window.removeEventListener("resize", checkScrollable);
      ro?.disconnect();
      if (rafScrollRef.current) cancelAnimationFrame(rafScrollRef.current);
    };
  }, [checkScrollable, visibleColumns, paginatedData, data]);

  const handleScrollBy = (offset: number) => {
    tableContainerRef.current?.scrollBy({ left: offset, behavior: "smooth" });
  };

  const handleSliderChange = (newVal: number) => {
    if (tableContainerRef.current) tableContainerRef.current.scrollLeft = newVal;
    setScrollPosition(newVal);
  };

  const handleExportExcel = () => {
    if (sortedData.length === 0) {
      toast.error("No records to export.");
      return;
    }
    const activeCols = AVAILABLE_COLUMNS.filter((col) => col.key !== "actions" && visibleColumns[col.key]);
    const headers = activeCols.map((c) => `"${c.label.replace(/"/g, '""')}"`).join(",");
    const rows = sortedData.map((row) =>
      activeCols
        .map((c) => {
          let val: any = row[c.key];
          if (c.key === "otc_date") val = formatDate(val);
          if (c.key === "issuing_office_name") val = formatOfficeName(val);
          if (typeof val === "boolean") val = val ? "Yes" : "No";
          if (val === null || val === undefined) val = "";
          return `"${String(val).replace(/"/g, '""')}"`;
        })
        .join(",")
    );
    const csvContent = "\uFEFF" + [headers, ...rows].join("\r\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `OTC_Register_${appliedFromDate}_to_${appliedToDate}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    toast.success(`Exported ${sortedData.length} OTC records to Excel/CSV`);
  };

  return (
    <div className="space-y-4 print:p-0 print:m-0 font-sans">
      {/* Header */}
      <div className="flex flex-col gap-2.5 print:hidden">
        <nav aria-label="Breadcrumb" className="flex items-center space-x-1.5 text-xs text-slate-500 dark:text-slate-400 font-medium">
          <Link href="/" className="hover:text-slate-900 dark:hover:text-slate-200 transition-colors">
            Dashboard
          </Link>
          <span>›</span>
          <Link href="/transport-reports" className="hover:text-slate-900 dark:hover:text-slate-200 transition-colors">
            Transport Reports
          </Link>
          <span>›</span>
          <span className="text-slate-900 dark:text-slate-200 font-semibold">OTC Register</span>
        </nav>

        <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 mt-1">
          <div>
            <h1 className="text-2xl sm:text-[28px] font-bold tracking-tight text-slate-900 dark:text-white leading-tight">
              OTC Register
            </h1>
            <div className="mt-2.5 inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-[#F1F3F6] dark:bg-[#15161D] border border-slate-200 dark:border-[#272835] text-xs font-medium text-slate-700 dark:text-slate-300">
              <Calendar className="w-3.5 h-3.5 text-slate-500 dark:text-slate-400 shrink-0" />
              <span>
                {formatDate(appliedFromDate)} – {formatDate(appliedToDate)}
              </span>
            </div>
            <p className="text-xs sm:text-[13px] text-slate-500 dark:text-slate-400 mt-2">
              Register of Own Truck Challans for company-owned vehicles: odometer KM, ATD advances, trip expenses, and market benchmark comparison.
            </p>
          </div>

          <div className="shrink-0 pt-0.5">
            <Button
              variant="outline"
              size="md"
              onClick={() => loadData(fromDate, toDate, selectedVehicle, selectedStatus)}
              disabled={isLoading}
              isLoading={isLoading}
              icon={<RefreshCw className={cn("w-3.5 h-3.5", isLoading && "animate-spin")} />}
            >
              Refresh Register
            </Button>
          </div>
        </div>
      </div>

      {/* Print Header */}
      <div className="hidden print:block mb-4 pb-2 border-b border-black">
        <h1 className="text-xl font-bold uppercase tracking-wide">OWN TRUCK CHALLAN (OTC) REGISTER</h1>
        <p className="text-xs text-gray-700 mt-1">
          Period: {formatDate(appliedFromDate)} – {formatDate(appliedToDate)} | Total OTCs: {totalEntries}
        </p>
      </div>

      {dateValidationError && (
        <div className="p-3 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 text-rose-700 dark:text-rose-300 text-xs rounded-xl font-medium flex items-center gap-2 print:hidden">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{dateValidationError}</span>
        </div>
      )}

      {errorMessage && (
        <div className="p-3 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 text-rose-700 dark:text-rose-300 text-xs rounded-xl font-medium flex items-center justify-between gap-2 print:hidden">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMessage}</span>
          </div>
          <Button variant="outline" size="sm" onClick={() => loadData(fromDate, toDate, selectedVehicle, selectedStatus)}>
            Retry
          </Button>
        </div>
      )}

      {/* Filter Bar */}
      <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] p-4 shadow-sm print:hidden">
        <form onSubmit={handleFilterSubmit} className="flex flex-wrap items-end gap-3 sm:gap-4">
          <div className="flex flex-col space-y-1.5">
            <label htmlFor="otc-from-date" className="text-xs font-medium text-slate-700 dark:text-slate-300">
              From Date
            </label>
            <input
              id="otc-from-date"
              type="date"
              value={fromDate}
              onChange={(e) => {
                setFromDate(e.target.value);
                setDateValidationError(null);
              }}
              className="h-10 w-44 sm:w-48 bg-slate-50 dark:bg-[#0D0E12] border border-slate-200 dark:border-[#2B2C37] rounded-xl px-3 text-xs sm:text-sm text-slate-800 dark:text-slate-200 font-medium focus:border-[#635BFF] focus:outline-none"
            />
          </div>

          <div className="flex flex-col space-y-1.5">
            <label htmlFor="otc-to-date" className="text-xs font-medium text-slate-700 dark:text-slate-300">
              To Date
            </label>
            <input
              id="otc-to-date"
              type="date"
              value={toDate}
              onChange={(e) => {
                setToDate(e.target.value);
                setDateValidationError(null);
              }}
              className="h-10 w-44 sm:w-48 bg-slate-50 dark:bg-[#0D0E12] border border-slate-200 dark:border-[#2B2C37] rounded-xl px-3 text-xs sm:text-sm text-slate-800 dark:text-slate-200 font-medium focus:border-[#635BFF] focus:outline-none"
            />
          </div>

          <div className="flex flex-col space-y-1.5 flex-1 min-w-[180px] max-w-xs">
            <label className="text-xs font-medium text-slate-700 dark:text-slate-300">Company Vehicle</label>
            <div className="relative">
              <select
                value={selectedVehicle}
                onChange={(e) => setSelectedVehicle(e.target.value)}
                className="w-full h-10 appearance-none px-3.5 pr-8 text-xs sm:text-sm bg-slate-50 dark:bg-[#0D0E12] border border-slate-200 dark:border-[#2B2C37] rounded-xl text-slate-800 dark:text-slate-200 focus:outline-none focus:border-[#635BFF]"
              >
                <option value="">All Company Vehicles</option>
                {vehicles.map((v) => (
                  <option key={v.vehicle_number} value={v.vehicle_number} className="bg-white dark:bg-[#121319]">
                    {v.vehicle_number}
                    {v.vehicle_type ? ` (${v.vehicle_type})` : ""}
                  </option>
                ))}
              </select>
              <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            </div>
          </div>

          <div className="flex flex-col space-y-1.5 min-w-[150px]">
            <label className="text-xs font-medium text-slate-700 dark:text-slate-300">Trip Status</label>
            <div className="relative">
              <select
                value={selectedStatus}
                onChange={(e) => setSelectedStatus(e.target.value)}
                className="w-full h-10 appearance-none px-3.5 pr-8 text-xs sm:text-sm bg-slate-50 dark:bg-[#0D0E12] border border-slate-200 dark:border-[#2B2C37] rounded-xl text-slate-800 dark:text-slate-200 focus:outline-none focus:border-[#635BFF]"
              >
                <option value="ALL">All Statuses</option>
                <option value="ISSUED">Issued</option>
                <option value="TRANSIT">In Transit</option>
                <option value="CLOSED">Closed</option>
                <option value="CANCELLED">Cancelled</option>
              </select>
              <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            </div>
          </div>

          <div className="flex items-center gap-2.5 ml-auto">
            <Button type="button" variant="outline" size="lg" onClick={handleResetFilters} disabled={isLoading || isSubmitting}>
              Reset
            </Button>
            <Button
              type="submit"
              variant="primary"
              size="lg"
              disabled={isSubmitting || isLoading}
              isLoading={isSubmitting}
              icon={isSubmitting ? undefined : <Filter className="w-4 h-4 text-white" />}
            >
              Apply Filters
            </Button>
          </div>
        </form>
      </div>

      {/* 5 KPI Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-3.5 print:grid-cols-5 print:gap-2">
        <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] p-3.5 flex flex-col justify-between shadow-sm">
          <div className="flex items-center justify-between gap-2">
            <div className="text-xs text-slate-500 dark:text-slate-400 font-medium">Total OTCs</div>
            <div className="w-8 h-8 rounded-lg bg-purple-50 dark:bg-[#241A3A] border border-purple-200 dark:border-[#3B2B5F] flex items-center justify-center text-[#7F56D9] dark:text-[#9D7CF7]">
              <FileText className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-2.5 text-lg font-bold text-slate-900 dark:text-white flex items-baseline">
            <span>{totals.count.toLocaleString("en-IN")}</span>
            <span className="text-xs font-normal text-slate-500 dark:text-slate-400 ml-1.5">OTCs</span>
          </div>
        </div>

        <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] p-3.5 flex flex-col justify-between shadow-sm">
          <div className="flex items-center justify-between gap-2">
            <div className="text-xs text-slate-500 dark:text-slate-400 font-medium">Freight Revenue</div>
            <div className="w-8 h-8 rounded-lg bg-emerald-50 dark:bg-[#0E2417] border border-emerald-200 dark:border-[#1B432B] flex items-center justify-center text-emerald-600 dark:text-emerald-400">
              <IndianRupee className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-2.5 text-lg font-bold text-emerald-600 dark:text-emerald-400 tabular-nums">
            {formatCurrency(totals.freightRevenue)}
          </div>
        </div>

        <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] p-3.5 flex flex-col justify-between shadow-sm">
          <div className="flex items-center justify-between gap-2">
            <div className="text-xs text-slate-500 dark:text-slate-400 font-medium">Trip Expenses</div>
            <div className="w-8 h-8 rounded-lg bg-slate-50 dark:bg-[#181D28] border border-slate-200 dark:border-[#273245] flex items-center justify-center text-slate-600 dark:text-slate-300">
              <Truck className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-2.5 text-lg font-bold text-slate-900 dark:text-white tabular-nums">
            {formatCurrency(totals.tripExpenses)}
          </div>
        </div>

        <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] p-3.5 flex flex-col justify-between shadow-sm">
          <div className="flex items-center justify-between gap-2">
            <div className="text-xs text-slate-500 dark:text-slate-400 font-medium">Advances Paid (ATD)</div>
            <div className="w-8 h-8 rounded-lg bg-slate-50 dark:bg-[#181D28] border border-slate-200 dark:border-[#273245] flex items-center justify-center text-slate-600 dark:text-slate-300">
              <Wallet className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-2.5 text-lg font-bold text-slate-900 dark:text-white tabular-nums">
            {formatCurrency(totals.advances)}
          </div>
        </div>

        <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] p-3.5 flex flex-col justify-between shadow-sm sm:col-span-2 lg:col-span-1">
          <div className="flex items-center justify-between gap-2">
            <div className="text-xs text-slate-500 dark:text-slate-400 font-medium">Market Benchmark</div>
            <div className="w-8 h-8 rounded-lg bg-amber-50 dark:bg-[#271E11] border border-amber-200 dark:border-[#453316] flex items-center justify-center text-amber-600 dark:text-amber-400">
              <Scale className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-2.5 text-lg font-bold text-amber-600 dark:text-amber-400 tabular-nums">
            {formatCurrency(totals.benchmark)}
          </div>
        </div>
      </div>

      {/* Table Card */}
      <div className="bg-white dark:bg-[#121319] rounded-xl border border-slate-200 dark:border-[#22232E] shadow-sm overflow-hidden">
        <div className="p-3.5 sm:p-4 border-b border-slate-200 dark:border-[#22232E] flex flex-wrap items-center justify-between gap-3 print:hidden">
          <div className="flex items-center gap-2.5">
            <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white tracking-tight">
              OTC Records
            </h2>
            <span className="px-2 py-0.5 text-xs text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-[#1C1D26] border border-slate-200 dark:border-[#2D2E3A] rounded-md font-medium">
              {totalEntries} records
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-2 ml-auto">
            <div className="relative flex items-center">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 pointer-events-none" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => {
                  setSearchTerm(e.target.value);
                  setCurrentPage(1);
                }}
                placeholder="Search OTC, LR, vehicle, driver, route..."
                className="h-9 w-56 sm:w-64 lg:w-72 pl-9 pr-7 text-xs bg-slate-50 dark:bg-[#0D0E12] border border-slate-200 dark:border-[#2B2C37] rounded-lg text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-1 focus:ring-[#635BFF]"
              />
              {searchTerm && (
                <button
                  type="button"
                  onClick={() => setSearchTerm("")}
                  className="absolute right-2 text-slate-400 hover:text-slate-600"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              )}
            </div>

            <div className="relative" ref={colMenuRef}>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setIsColMenuOpen(!isColMenuOpen)}
                icon={<SlidersHorizontal className="w-3.5 h-3.5" />}
              >
                <span>Columns</span>
                <ChevronDown className="w-3.5 h-3.5" />
              </Button>

              {isColMenuOpen && (
                <div className="absolute right-0 mt-1.5 w-64 bg-white dark:bg-[#181922] border border-slate-200 dark:border-[#2D2E3A] rounded-xl shadow-xl p-3 z-50 text-xs">
                  <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-200 dark:border-[#272835] font-semibold text-slate-900 dark:text-slate-200">
                    <span>Columns Visibility</span>
                    <div className="flex items-center gap-2 text-[11px]">
                      <button type="button" onClick={handleSelectAllColumns} className="text-[#635BFF] hover:underline">
                        All
                      </button>
                      <span className="text-slate-500">·</span>
                      <button type="button" onClick={handleResetColumns} className="text-slate-400 hover:underline">
                        Reset
                      </button>
                    </div>
                  </div>
                  <div className="max-h-60 overflow-y-auto space-y-1.5 pr-1">
                    {AVAILABLE_COLUMNS.map((col) => (
                      <label
                        key={col.key}
                        className="flex items-center gap-2 px-2 py-1 hover:bg-slate-100 dark:hover:bg-[#20222E] rounded-md cursor-pointer text-slate-700 dark:text-slate-300"
                      >
                        <input
                          type="checkbox"
                          checked={Boolean(visibleColumns[col.key])}
                          onChange={() => toggleColumn(col.key)}
                          className="rounded border-slate-300 dark:border-[#3D3E4E] w-3.5 h-3.5 cursor-pointer accent-[#635BFF]"
                        />
                        <span className="select-none">{col.label}</span>
                      </label>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <Button variant="outline" size="sm" onClick={handleExportExcel} icon={<Download className="w-3.5 h-3.5" />}>
              Export Excel
            </Button>
            <Button variant="outline" size="sm" onClick={() => window.print()} icon={<Printer className="w-3.5 h-3.5" />}>
              Print
            </Button>
          </div>
        </div>

        {canScrollHorizontally && (
          <div className="px-4 py-2 bg-slate-50 dark:bg-[#0F1015] border-b border-slate-200 dark:border-[#22232E] flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500 dark:text-slate-400 print:hidden">
            <div className="flex items-center gap-2">
              <span className="text-[11px] font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1.5">
                <SlidersHorizontal className="w-3.5 h-3.5 text-[#635BFF]" />
                <span>Columns Slider</span>
              </span>
            </div>
            <div className="flex items-center gap-2.5">
              <button
                type="button"
                onClick={() => handleScrollBy(-240)}
                disabled={scrollPosition <= 0}
                className="w-7 h-7 rounded-md bg-white dark:bg-[#171821] border border-slate-200 dark:border-[#2B2C37] disabled:opacity-30 flex items-center justify-center"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
              </button>
              <input
                type="range"
                min={0}
                max={maxScrollLeft}
                value={scrollPosition}
                onChange={(e) => handleSliderChange(Number(e.target.value))}
                className="w-36 sm:w-64 h-2 bg-slate-200 dark:bg-[#1A1B24] rounded-lg appearance-none cursor-pointer accent-[#635BFF]"
              />
              <button
                type="button"
                onClick={() => handleScrollBy(240)}
                disabled={scrollPosition >= maxScrollLeft - 2}
                className="w-7 h-7 rounded-md bg-white dark:bg-[#171821] border border-slate-200 dark:border-[#2B2C37] disabled:opacity-30 flex items-center justify-center"
              >
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
              <span className="text-[11px] font-mono w-10 text-right tabular-nums">
                {maxScrollLeft > 0 ? `${Math.round((scrollPosition / maxScrollLeft) * 100)}%` : "0%"}
              </span>
            </div>
          </div>
        )}

        <div ref={tableContainerRef} className="overflow-x-auto min-w-full">
          <table className="w-full text-xs text-left border-separate border-spacing-0">
            <thead className="bg-slate-100 dark:bg-[#101116] text-slate-600 dark:text-slate-400 select-none border-b border-slate-200 dark:border-[#22232E]">
              <tr>
                {AVAILABLE_COLUMNS.map((col) => {
                  if (!visibleColumns[col.key]) return null;
                  const isSorted = sortKey === col.key;
                  const isFirstSticky = col.key === "otc_number";
                  const isActions = col.key === "actions";
                  return (
                    <th
                      key={col.key}
                      onClick={() => !isActions && handleSort(col.key)}
                      style={{ minWidth: col.minWidth }}
                      className={cn(
                        "py-3 px-3.5 font-medium whitespace-nowrap border-b border-slate-200 dark:border-[#22232E]",
                        !isActions && "cursor-pointer hover:text-slate-900 dark:hover:text-white",
                        col.align === "right" ? "text-right" : col.align === "center" ? "text-center" : "text-left",
                        isFirstSticky && "sm:sticky sm:left-0 z-20 bg-slate-100 dark:bg-[#101116]",
                        isActions && "sm:sticky sm:right-0 z-20 bg-slate-100 dark:bg-[#101116] text-center print:hidden"
                      )}
                    >
                      <div className={cn("inline-flex items-center gap-1", col.align === "right" && "justify-end", isActions && "justify-center")}>
                        <span>{col.label}</span>
                        {!isActions &&
                          (isSorted ? (
                            sortOrder === "asc" ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />
                          ) : (
                            <ArrowUpDown className="w-3 h-3 text-slate-400 opacity-70" />
                          ))}
                      </div>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-[#1C1D26]">
              {isLoading ? (
                Array.from({ length: 5 }).map((_, idx) => (
                  <tr key={idx} className="animate-pulse bg-white dark:bg-[#121319]">
                    {AVAILABLE_COLUMNS.filter((c) => visibleColumns[c.key]).map((col) => (
                      <td key={col.key} className="py-3 px-3.5 border-b border-slate-200 dark:border-[#1C1D26]">
                        <div className="h-3.5 bg-slate-200 dark:bg-slate-800 rounded w-20" />
                      </td>
                    ))}
                  </tr>
                ))
              ) : paginatedData.length === 0 ? (
                <tr>
                  <td
                    colSpan={AVAILABLE_COLUMNS.filter((c) => visibleColumns[c.key]).length}
                    className="py-12 text-center text-slate-500 dark:text-slate-400 bg-white dark:bg-[#121319]"
                  >
                    <div className="flex flex-col items-center justify-center space-y-2">
                      <FileSpreadsheet className="w-9 h-9 text-slate-400 dark:text-slate-600" />
                      <div className="text-sm font-semibold text-slate-900 dark:text-white">No OTC records found</div>
                      <p className="text-xs text-slate-500 max-w-sm">
                        No Own Truck Challans found for the selected reporting period or filters.
                      </p>
                      <button type="button" onClick={handleResetFilters} className="text-xs font-medium text-[#635BFF] hover:underline">
                        Reset filters to view all entries
                      </button>
                    </div>
                  </td>
                </tr>
              ) : (
                paginatedData.map((row, idx) => (
                  <tr key={row.id || idx} className="hover:bg-slate-50/80 dark:hover:bg-[#161720]/80 transition-colors group">
                    {visibleColumns["otc_number"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap sm:sticky sm:left-0 z-10 bg-white dark:bg-[#121319] group-hover:bg-slate-50/90 dark:group-hover:bg-[#161720]">
                        <button
                          type="button"
                          onClick={() => handleOpenOtcView(row)}
                          className="font-mono font-medium text-[#7F56D9] dark:text-[#9370DB] hover:underline underline-offset-2 cursor-pointer"
                        >
                          {row.otc_number}
                        </button>
                      </td>
                    )}
                    {visibleColumns["otc_date"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap font-mono text-slate-700 dark:text-slate-300">
                        {formatDate(row.otc_date)}
                      </td>
                    )}
                    {visibleColumns["issuing_office_name"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap text-slate-700 dark:text-slate-300">
                        {formatOfficeName(row.issuing_office_name)}
                      </td>
                    )}
                    {visibleColumns["status"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap">
                        {(() => {
                          const s = (row.status || "ISSUED").toUpperCase();
                          const cls =
                            s === "CLOSED"
                              ? "bg-emerald-50 dark:bg-[#0E2417] text-emerald-700 dark:text-[#34D399] border-emerald-200 dark:border-[#1B432B]"
                              : s === "CANCELLED"
                              ? "bg-rose-50 dark:bg-[#2B1417] text-rose-700 dark:text-[#F87171] border-rose-200 dark:border-[#482025]"
                              : s === "TRANSIT"
                              ? "bg-blue-50 dark:bg-[#121D33] text-blue-700 dark:text-[#60A5FA] border-blue-200 dark:border-[#1E2E4E]"
                              : "bg-amber-50 dark:bg-[#271E11] text-amber-700 dark:text-[#F59E0B] border-amber-200 dark:border-[#453316]";
                          return (
                            <span className={cn("inline-flex items-center px-2.5 py-0.5 rounded-md text-[11px] font-medium border", cls)}>
                              {s === "TRANSIT" ? "In Transit" : s.charAt(0) + s.slice(1).toLowerCase()}
                            </span>
                          );
                        })()}
                      </td>
                    )}
                    {visibleColumns["vehicle_number"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap font-mono font-medium uppercase text-slate-800 dark:text-slate-200">
                        {row.vehicle_number || "-"}
                      </td>
                    )}
                    {visibleColumns["driver_name"] && (
                      <td className="py-3 px-3.5 text-slate-700 dark:text-slate-300 whitespace-nowrap max-w-[160px] truncate">
                        {row.driver_name || "Unassigned"}
                      </td>
                    )}
                    {visibleColumns["lr_number"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap font-mono text-[#7F56D9] dark:text-[#9370DB]">
                        {row.lr_number || "-"}
                      </td>
                    )}
                    {visibleColumns["from_location"] && (
                      <td className="py-3 px-3.5 text-slate-700 dark:text-slate-300 whitespace-nowrap">
                        {row.from_location || "-"}
                      </td>
                    )}
                    {visibleColumns["to_location"] && (
                      <td className="py-3 px-3.5 text-slate-700 dark:text-slate-300 whitespace-nowrap">
                        {row.to_location || "-"}
                      </td>
                    )}
                    {visibleColumns["total_km"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-slate-700 dark:text-slate-300">
                        {row.total_km !== null && row.total_km !== undefined ? `${row.total_km} km` : "-"}
                      </td>
                    )}
                    {visibleColumns["total_advances"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-slate-800 dark:text-slate-200">
                        {formatCurrency(row.total_advances)}
                      </td>
                    )}
                    {visibleColumns["total_trip_expenses"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono font-semibold text-slate-900 dark:text-white">
                        {formatCurrency(row.total_trip_expenses)}
                      </td>
                    )}
                    {visibleColumns["freight_revenue"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-emerald-600 dark:text-emerald-400">
                        {formatCurrency(row.freight_revenue)}
                      </td>
                    )}
                    {visibleColumns["market_hire_benchmark"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-amber-600 dark:text-amber-400">
                        {formatCurrency(row.market_hire_benchmark)}
                      </td>
                    )}
                    {visibleColumns["own_vs_market_variance"] && (
                      <td
                        className={cn(
                          "py-3 px-3.5 text-right tabular-nums font-mono font-medium",
                          Number(row.own_vs_market_variance) >= 0
                            ? "text-emerald-600 dark:text-emerald-400"
                            : "text-rose-600 dark:text-rose-400"
                        )}
                      >
                        {formatCurrency(row.own_vs_market_variance)}
                      </td>
                    )}
                    {visibleColumns["open_advance_balance"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-rose-600 dark:text-rose-400">
                        {formatCurrency(row.open_advance_balance)}
                      </td>
                    )}
                    {visibleColumns["driver_paid_expenses"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-slate-600 dark:text-slate-400">
                        {formatCurrency(row.driver_paid_expenses)}
                      </td>
                    )}
                    {visibleColumns["company_paid_expenses"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-slate-600 dark:text-slate-400">
                        {formatCurrency(row.company_paid_expenses)}
                      </td>
                    )}
                    {visibleColumns["vehicle_type"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap text-slate-600 dark:text-slate-400">
                        {row.vehicle_type || "-"}
                      </td>
                    )}
                    {visibleColumns["driver_phone"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap font-mono text-slate-600 dark:text-slate-400">
                        {row.driver_phone || "-"}
                      </td>
                    )}
                    {visibleColumns["job_number"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap font-mono text-slate-600 dark:text-slate-400">
                        {row.job_number || "-"}
                      </td>
                    )}
                    {visibleColumns["trip_number"] && (
                      <td className="py-3 px-3.5 whitespace-nowrap font-mono text-slate-600 dark:text-slate-400">
                        {row.trip_number || "-"}
                      </td>
                    )}
                    {visibleColumns["opening_odometer_km"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-slate-600 dark:text-slate-400">
                        {row.opening_odometer_km ?? "-"}
                      </td>
                    )}
                    {visibleColumns["closing_odometer_km"] && (
                      <td className="py-3 px-3.5 text-right tabular-nums font-mono text-slate-600 dark:text-slate-400">
                        {row.closing_odometer_km ?? "-"}
                      </td>
                    )}
                    {visibleColumns["is_billed"] && (
                      <td className="py-3 px-3.5 text-center text-slate-700 dark:text-slate-300">
                        {row.is_billed ? "Yes" : "No"}
                      </td>
                    )}
                    {visibleColumns["driver_settled"] && (
                      <td className="py-3 px-3.5 text-center text-slate-700 dark:text-slate-300">
                        {row.driver_settled ? "Yes" : "No"}
                      </td>
                    )}
                    {visibleColumns["remarks"] && (
                      <td className="py-3 px-3.5 text-slate-600 dark:text-slate-400 max-w-[200px] truncate" title={row.remarks || ""}>
                        {row.remarks || "-"}
                      </td>
                    )}
                    {visibleColumns["actions"] && (
                      <td className="py-3 px-3.5 text-center whitespace-nowrap sm:sticky sm:right-0 z-10 bg-white dark:bg-[#121319] group-hover:bg-slate-50/90 dark:group-hover:bg-[#161720] print:hidden">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleOpenOtcView(row)}
                          className="h-7 px-2.5 text-xs gap-1 hover:border-[#635BFF] hover:text-[#635BFF]"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>View</span>
                        </Button>
                      </td>
                    )}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Footer Pagination */}
        <div className="p-3.5 sm:p-4 border-t border-slate-200 dark:border-[#22232E] flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500 dark:text-slate-400 print:hidden">
          <div>
            Showing <span className="font-semibold text-slate-900 dark:text-white">{startIndexDisplay}–{endIndexDisplay}</span> of{" "}
            <span className="font-semibold text-slate-900 dark:text-white">{totalEntries}</span> OTCs
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <span>Rows per page</span>
              <select
                value={pageSize}
                onChange={(e) => {
                  setPageSize(Number(e.target.value));
                  setCurrentPage(1);
                }}
                className="h-8 px-2.5 bg-slate-50 dark:bg-[#0D0E12] border border-slate-200 dark:border-[#2B2C37] rounded-md text-xs text-slate-700 dark:text-slate-300"
              >
                <option value={10}>10</option>
                <option value={25}>25</option>
                <option value={50}>50</option>
                <option value={100}>100</option>
                <option value={250}>250</option>
                <option value={-1}>All</option>
              </select>
            </div>
            <div className="flex items-center gap-1">
              <button
                type="button"
                disabled={currentPageSafe <= 1 || isShowAll}
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                className="w-8 h-8 flex items-center justify-center rounded-md border border-slate-200 dark:border-[#2B2C37] disabled:opacity-40"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                type="button"
                disabled={currentPageSafe >= totalPages || isShowAll}
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                className="w-8 h-8 flex items-center justify-center rounded-md border border-slate-200 dark:border-[#2B2C37] disabled:opacity-40"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>

      <OwnTruckChallanViewModal
        isOpen={isViewModalOpen}
        challan={selectedOtcForView}
        onClose={() => setIsViewModalOpen(false)}
      />
    </div>
  );
}
