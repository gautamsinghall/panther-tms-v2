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
  ExternalLink,
  AlertCircle,
  FileText,
  Truck,
  Wallet,
  Scale,
  Filter,
  FileSpreadsheet,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { toast } from "@/lib/toast";
import { LRViewModal, LRViewRecord } from "@/components/modals/lr-view-modal";
import { Button } from "@/components/ui/button";
import {
  TableToolbar,
  StatusTabs,
  TableShell,
  IdentityCell,
  RouteCell,
  VehiclePlate,
  PartyCell,
  MoneyCell,
  StatusNextCell,
  SectionBar,
  PtColumnDef,
  StatusTabItem,
  resolveStatusTone,
} from "@/components/panther-table";
import {
  formatPtCount,
  formatPtDate,
  formatPtMoney,
  formatPtWeightMT,
  toTitleCase,
} from "@/lib/panther-format";
import { RowAction } from "@/types/table";

// ------------------------------------------------------------------------------
// Types & Column Definitions
// ------------------------------------------------------------------------------

export interface LRRegisterRow {
  id: number;
  lr_number: string;
  lr_date?: string | null;
  consigner_name?: string | null;
  consignee_name?: string | null;
  origin_city?: string | null;
  destination_city?: string | null;
  vehicle_number: string;
  package_count?: number;
  actual_weight_mt?: string | number;
  chargeable_weight_mt?: string | number;
  freight_rate?: string | number;
  freight_amount?: string | number;
  total_freight_amount: string | number;
  advance_amount: string | number;
  balance_amount: string | number;
  status: string;
  issuing_office_name?: string | null;
  booking_status?: string | null;
  client_name?: string | null;
  party_invoice_no?: string | null;
  site_from?: string | null;
  site_to?: string | null;
  eway_bill_number?: string | null;
  payment_type?: string | null;
  vehicle_type?: string | null;
  driver_name?: string | null;
  driver_phone?: string | null;
}

interface CustomerOption {
  id: number;
  name: string;
}

interface ColumnConfig {
  key: keyof LRRegisterRow;
  label: string;
  defaultVisible: boolean;
  align?: "left" | "right" | "center";
  minWidth?: string;
}

const AVAILABLE_COLUMNS: ColumnConfig[] = [
  { key: "lr_number", label: "GR / LR No.", defaultVisible: true, minWidth: "130px" },
  { key: "lr_date", label: "Date", defaultVisible: true, minWidth: "110px" },
  { key: "issuing_office_name", label: "Issuing Office", defaultVisible: true, minWidth: "120px" },
  { key: "booking_status", label: "Status", defaultVisible: true, minWidth: "100px" },
  { key: "client_name", label: "Customer", defaultVisible: true, minWidth: "200px" },
  { key: "vehicle_number", label: "Vehicle No.", defaultVisible: true, minWidth: "120px" },
  { key: "site_from", label: "Origin", defaultVisible: true, minWidth: "140px" },
  { key: "site_to", label: "Destination", defaultVisible: true, minWidth: "140px" },
  { key: "balance_amount", label: "Balance", defaultVisible: true, align: "right", minWidth: "100px" },
  // Preserved additional report columns (toggleable via Columns dropdown)
  { key: "consigner_name", label: "Consigner", defaultVisible: false, minWidth: "180px" },
  { key: "consignee_name", label: "Consignee", defaultVisible: false, minWidth: "180px" },
  { key: "party_invoice_no", label: "Party Invoice No.", defaultVisible: false, minWidth: "140px" },
  { key: "package_count", label: "Pkgs", defaultVisible: false, align: "right", minWidth: "80px" },
  { key: "actual_weight_mt", label: "Weight (MT)", defaultVisible: false, align: "right", minWidth: "110px" },
  { key: "total_freight_amount", label: "Freight Amount", defaultVisible: false, align: "right", minWidth: "120px" },
  { key: "advance_amount", label: "Advance", defaultVisible: false, align: "right", minWidth: "110px" },
  { key: "eway_bill_number", label: "E-Way Bill No", defaultVisible: false, minWidth: "130px" },
  { key: "payment_type", label: "Payment Type", defaultVisible: false, minWidth: "110px" },
];

// Helper: Format YYYY-MM-DD or DD-MM-YYYY to DD MMM YYYY (e.g. 06 Oct 2026)
function formatDateDisplay(dateStr?: string | null): string {
  return formatPtDate(dateStr);
}

// Helper: Format location string "City(State)" to "City, State"
function formatLocation(loc?: string | null): string {
  if (!loc) return "-";
  const str = String(loc).trim();
  const match = str.match(/^(.*?)\((.*?)\)$/);
  if (match) {
    return `${match[1].trim()}, ${match[2].trim()}`;
  }
  return str;
}

// Helper: Format office name (e.g. "HEAD OFFICE-DELHI" -> "Delhi")
function formatOfficeName(name?: string | null): string {
  if (!name) return "Delhi";
  const cleaned = name.replace(/^HEAD OFFICE[\s\-_:]*/i, "").trim();
  if (!cleaned) return name;
  return cleaned.charAt(0).toUpperCase() + cleaned.slice(1).toLowerCase();
}

// Compute Indian Financial Year: 01-04-YYYY to current date
function getDefaultFinancialYearDates() {
  const now = new Date();
  const currentYear = now.getFullYear();
  const currentMonth = now.getMonth();
  const fyStartYear = currentMonth >= 3 ? currentYear : currentYear - 1;

  const fromDate = `${fyStartYear}-04-01`;
  const toMonth = String(now.getMonth() + 1).padStart(2, "0");
  const toDay = String(now.getDate()).padStart(2, "0");
  const toDate = `${currentYear}-${toMonth}-${toDay}`;

  return { fromDate, toDate };
}

export default function LRRegisterPage() {
  const defaultDates = useMemo(() => getDefaultFinancialYearDates(), []);
  const [fromDate, setFromDate] = useState<string>(defaultDates.fromDate);
  const [toDate, setToDate] = useState<string>(defaultDates.toDate);
  const [appliedFromDate, setAppliedFromDate] = useState<string>(defaultDates.fromDate);
  const [appliedToDate, setAppliedToDate] = useState<string>(defaultDates.toDate);

  const [selectedCustomer, setSelectedCustomer] = useState<string>("");
  const [customers, setCustomers] = useState<CustomerOption[]>([]);

  const [data, setData] = useState<LRRegisterRow[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [dateValidationError, setDateValidationError] = useState<string | null>(null);

  // Search & Status filter
  const [searchTerm, setSearchTerm] = useState("");
  const [statusTab, setStatusTab] = useState<string>("ALL");
  const [sortKey, setSortKey] = useState<keyof LRRegisterRow>("lr_number");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("asc");

  // Pagination
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [pageSize, setPageSize] = useState<number>(25);

  // Column Visibility
  const [visibleColumns, setVisibleColumns] = useState<Record<string, boolean>>(() => {
    const initial: Record<string, boolean> = {};
    AVAILABLE_COLUMNS.forEach((col) => {
      initial[col.key] = col.defaultVisible;
    });
    return initial;
  });
  const [isColMenuOpen, setIsColMenuOpen] = useState(false);
  const colMenuRef = useRef<HTMLDivElement>(null);

  // Table Horizontal Scroll & Column Slider State
  const tableContainerRef = useRef<HTMLDivElement>(null);
  const rafScrollRef = useRef<number | null>(null);
  const [canScrollHorizontally, setCanScrollHorizontally] = useState(false);
  const [scrollPosition, setScrollPosition] = useState(0);
  const [maxScrollLeft, setMaxScrollLeft] = useState(0);

  // Full LR Consignment Note View Modal (Matching Reference UI)
  const [selectedLrForView, setSelectedLrForView] = useState<LRViewRecord | null>(null);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);

  const handleOpenLRView = async (row: LRRegisterRow) => {
    try {
      const full = await apiClient<any>(`/api/v1/transport/lrs/${row.id}`);
      setSelectedLrForView(full || (row as any));
    } catch {
      setSelectedLrForView(row as any);
    }
    setIsViewModalOpen(true);
  };

  // Close column menu when clicking outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (colMenuRef.current && !colMenuRef.current.contains(event.target as Node)) {
        setIsColMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // 1. Fetch Customers List for Dropdown
  useEffect(() => {
    const loadCustomers = async () => {
      try {
        const res = await apiClient<any[]>("/api/v1/general/billing-clients");
        if (Array.isArray(res)) {
          const list: CustomerOption[] = res.map((c) => ({
            id: c.id,
            name: c.name || c.company_name || `Client #${c.id}`,
          }));
          setCustomers(list);
        }
      } catch {
        // Fallback silently if restricted
      }
    };
    loadCustomers();
  }, []);

  // 2. Fetch LR Register Data from Backend
  const loadData = async (fDate = fromDate, tDate = toDate, custId = selectedCustomer) => {
    if (fDate && tDate && fDate > tDate) {
      setDateValidationError("From Date cannot be later than To Date.");
      setIsLoading(false);
      setIsSubmitting(false);
      return;
    }
    setDateValidationError(null);
    setIsLoading(true);
    setErrorMessage(null);

    try {
      const params = new URLSearchParams();
      if (fDate) params.append("from_date", fDate);
      if (tDate) params.append("to_date", tDate);
      if (custId) params.append("customer_id", custId);

      const qs = params.toString();
      const endpoint = `/api/v1/transport-reports/lr-register${qs ? `?${qs}` : ""}`;
      const res = await apiClient<LRRegisterRow[]>(endpoint);
      setData(Array.isArray(res) ? res : []);
      setAppliedFromDate(fDate);
      setAppliedToDate(tDate);
      setCurrentPage(1);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to load LR register from server.");
    } finally {
      setIsLoading(false);
      setIsSubmitting(false);
    }
  };

  // Initial load
  useEffect(() => {
    loadData(defaultDates.fromDate, defaultDates.toDate, "");
  }, []);

  // Handle Filter Submit Button
  const handleFilterSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    loadData(fromDate, toDate, selectedCustomer);
  };

  // Reset all filters to default financial year
  const handleResetFilters = () => {
    setFromDate(defaultDates.fromDate);
    setToDate(defaultDates.toDate);
    setSelectedCustomer("");
    setDateValidationError(null);
    setSearchTerm("");
    setCurrentPage(1);
    loadData(defaultDates.fromDate, defaultDates.toDate, "");
    toast.success("Filters reset to default reporting period");
  };

  // Toggle Column Visibility
  const toggleColumn = (key: string) => {
    setVisibleColumns((prev) => ({
      ...prev,
      [key]: !prev[key],
    }));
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

  // Handle Sort
  const handleSort = (key: keyof LRRegisterRow) => {
    if (sortKey === key) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc");
    } else {
      setSortKey(key);
      setSortOrder("asc");
    }
  };

  // Search filtering
  const filteredData = useMemo(() => {
    if (!searchTerm.trim()) return data;
    const term = searchTerm.toLowerCase().trim();

    return data.filter((row) => {
      return (
        String(row.lr_number || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.client_name || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.consigner_name || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.consignee_name || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.vehicle_number || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.party_invoice_no || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.site_from || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.site_to || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.issuing_office_name || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.booking_status || "").toLowerCase().trim().startsWith((term).trim()) ||
        String(row.eway_bill_number || "").toLowerCase().trim().startsWith((term).trim())
      );
    });
  }, [data, searchTerm]);

  // Sorting
  const sortedData = useMemo(() => {
    return [...filteredData].sort((a, b) => {
      const aVal = a[sortKey];
      const bVal = b[sortKey];

      if (aVal === bVal) return 0;
      if (aVal === null || aVal === undefined) return 1;
      if (bVal === null || bVal === undefined) return -1;

      let comparison = 0;
      if (typeof aVal === "number" && typeof bVal === "number") {
        comparison = aVal - bVal;
      } else {
        comparison = String(aVal).localeCompare(String(bVal), undefined, {
          numeric: true,
          sensitivity: "base",
        });
      }
      return sortOrder === "asc" ? comparison : -comparison;
    });
  }, [filteredData, sortKey, sortOrder]);

  // Totals calculated from actual filtered report data
  const totals = useMemo(() => {
    let weight = 0;
    let pkgs = 0;
    let freight = 0;
    let advance = 0;
    let balance = 0;

    filteredData.forEach((row) => {
      weight += Number(row.actual_weight_mt) || 0;
      pkgs += Number(row.package_count) || 0;
      freight += Number(row.total_freight_amount) || 0;
      advance += Number(row.advance_amount) || 0;
      balance += Number(row.balance_amount) || 0;
    });

    return {
      count: filteredData.length,
      weight,
      pkgs,
      freight,
      advance,
      balance,
    };
  }, [filteredData]);

  // Pagination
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

  // Horizontal Scroll calculation & sync for Column Slider
  const checkScrollable = useCallback(() => {
    const el = tableContainerRef.current;
    if (!el) return;
    const hasOverflow = el.scrollWidth > el.clientWidth + 4;
    setCanScrollHorizontally(hasOverflow);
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
        if (tableContainerRef.current) {
          setScrollPosition(tableContainerRef.current.scrollLeft);
        }
      });
    };

    el.addEventListener("scroll", handleScroll, { passive: true });
    window.addEventListener("resize", checkScrollable);

    let resizeObserver: ResizeObserver | null = null;
    if (typeof ResizeObserver !== "undefined") {
      resizeObserver = new ResizeObserver(() => {
        checkScrollable();
      });
      resizeObserver.observe(el);
    }

    return () => {
      el.removeEventListener("scroll", handleScroll);
      window.removeEventListener("resize", checkScrollable);
      if (resizeObserver) resizeObserver.disconnect();
      if (rafScrollRef.current) cancelAnimationFrame(rafScrollRef.current);
    };
  }, [checkScrollable, visibleColumns, paginatedData, data]);

  const handleScrollBy = (offset: number) => {
    if (tableContainerRef.current) {
      tableContainerRef.current.scrollBy({ left: offset, behavior: "smooth" });
    }
  };

  const handleSliderChange = (newVal: number) => {
    if (tableContainerRef.current) {
      tableContainerRef.current.scrollLeft = newVal;
    }
    if (rafScrollRef.current) cancelAnimationFrame(rafScrollRef.current);
    rafScrollRef.current = requestAnimationFrame(() => {
      setScrollPosition(newVal);
    });
  };

  // Export to Excel / CSV with UTF-8 BOM
  const handleExportExcel = () => {
    if (sortedData.length === 0) {
      toast.error("No records to export.");
      return;
    }

    const activeCols = AVAILABLE_COLUMNS.filter((col) => visibleColumns[col.key]);
    const headers = activeCols.map((c) => `"${c.label.replace(/"/g, '""')}"`).join(",");

    const rows = sortedData.map((row) => {
      return activeCols
        .map((c) => {
          let val = row[c.key];
          if (c.key === "lr_date") val = formatDateDisplay(val as string);
          if (c.key === "site_from" || c.key === "site_to") val = formatLocation(val as string);
          if (c.key === "issuing_office_name") val = formatOfficeName(val as string);
          if (val === null || val === undefined) val = "";
          return `"${String(val).replace(/"/g, '""')}"`;
        })
        .join(",");
    });

    const csvContent = "\uFEFF" + [headers, ...rows].join("\r\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `LR_Booking_Register_${appliedFromDate}_to_${appliedToDate}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    toast.success(`Exported ${sortedData.length} records to Excel/CSV`);
  };

  // Print Handler
  const handlePrint = () => {
    window.print();
  };

  const lrStatusTabs = useMemo(() => {
    const counts = { all: filteredData.length, booked: 0, inTransit: 0, delivered: 0, cancelled: 0 };
    for (const r of filteredData) {
      const s = String(r.booking_status || r.status || "").toUpperCase().replace(/\s+/g, "_");
      if (s === "IN_TRANSIT" || s === "DISPATCHED" || s === "LOADED") counts.inTransit++;
      else if (s === "DELIVERED" || s === "POD_RECEIVED" || s === "POD_VERIFIED" || s === "CLOSED") counts.delivered++;
      else if (s === "CANCELLED") counts.cancelled++;
      else counts.booked++;
    }
    const items: StatusTabItem[] = [
      { value: "ALL", label: "All LRs", count: counts.all, tone: "grey" },
      { value: "BOOKED", label: "Booked", count: counts.booked, tone: "amber" },
      { value: "IN_TRANSIT", label: "In Transit", count: counts.inTransit, tone: "violet" },
      { value: "DELIVERED", label: "Delivered", count: counts.delivered, tone: "green" },
    ];
    if (counts.cancelled > 0) {
      items.push({ value: "CANCELLED", label: "Cancelled", count: counts.cancelled, tone: "grey" });
    }
    return items;
  }, [filteredData]);

  const tabFilteredSortedData = useMemo(() => {
    if (statusTab === "ALL") return sortedData;
    return sortedData.filter((r) => {
      const s = String(r.booking_status || r.status || "").toUpperCase().replace(/\s+/g, "_");
      if (statusTab === "BOOKED") return s !== "IN_TRANSIT" && s !== "DISPATCHED" && s !== "LOADED" && s !== "DELIVERED" && s !== "POD_RECEIVED" && s !== "POD_VERIFIED" && s !== "CLOSED" && s !== "CANCELLED";
      if (statusTab === "IN_TRANSIT") return s === "IN_TRANSIT" || s === "DISPATCHED" || s === "LOADED";
      if (statusTab === "DELIVERED") return s === "DELIVERED" || s === "POD_RECEIVED" || s === "POD_VERIFIED" || s === "CLOSED";
      if (statusTab === "CANCELLED") return s === "CANCELLED";
      return true;
    });
  }, [sortedData, statusTab]);

  const lrColumns: PtColumnDef<LRRegisterRow>[] = [
    {
      key: "lr_number",
      header: "LR & Date",
      sortable: true,
      mobileRole: "identity",
      cell: (row) => (
        <IdentityCell
          idText={row.lr_number}
          primaryName={toTitleCase(row.client_name || row.consigner_name)}
          meta={`${formatDateDisplay(row.lr_date)} · ${toTitleCase(formatOfficeName(row.issuing_office_name))}`}
          onIdClick={() => handleOpenLRView(row)}
        />
      ),
    },
    {
      key: "site_from",
      header: "Route",
      sortable: true,
      mobileRole: "route",
      cell: (row) => (
        <RouteCell
          origin={toTitleCase(formatLocation(row.site_from || row.origin_city))}
          destination={toTitleCase(formatLocation(row.site_to || row.destination_city))}
        />
      ),
    },
    {
      key: "vehicle_number",
      header: "Vehicle & Load",
      sortable: true,
      mobileRole: "meta",
      cell: (row) => (
        <VehiclePlate
          vehicleNumber={row.vehicle_number}
          weightMt={row.actual_weight_mt}
          packages={row.package_count}
          metaText={row.party_invoice_no ? `Inv ${row.party_invoice_no}` : undefined}
        />
      ),
    },
    {
      key: "consigner_name",
      header: "Consignor → Consignee",
      mobileRole: "detail",
      cell: (row) => (
        <PartyCell
          primaryTag="FROM"
          primary={toTitleCase(row.consigner_name)}
          secondaryTag="TO"
          secondary={toTitleCase(row.consignee_name)}
        />
      ),
    },
    {
      key: "total_freight_amount",
      header: "Freight & Balance",
      align: "right",
      isNumeric: true,
      sortable: true,
      mobileRole: "primary",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.total_freight_amount || 0)}
          decimals={2}
          subLabel={`Adv ${formatPtMoney(row.advance_amount, 0)} · Bal ${formatPtMoney(row.balance_amount, 0)}`}
          subTone={Number(row.balance_amount) > 0 ? "amber" : "green"}
        />
      ),
    },
    {
      key: "booking_status",
      header: "Status & Next Step",
      mobileRole: "status",
      cell: (row) => (
        <StatusNextCell
          status={row.booking_status || row.status || "Booked"}
          nextLabel="View LR"
          nextVariant="view"
          allowInViewOnly
          onNext={() => handleOpenLRView(row)}
        />
      ),
    },
  ];

  const lrActions: RowAction<LRRegisterRow>[] = [
    {
      label: "View LR Note",
      icon: <FileText className="w-3.5 h-3.5 text-blue-600" />,
      onClick: (row) => handleOpenLRView(row),
      allowInViewOnly: true,
    },
  ];

  return (
    <div className="pt-table-root space-y-5 print:p-0 print:m-0">
      <TableToolbar
        moduleLabel="TRANSPORT REPORTS · LR REGISTER"
        title="LR Booking Register"
        recordCount={tabFilteredSortedData.length}
        recordLabel="bookings"
        branchScope={selectedCustomer ? toTitleCase(customers.find((c) => String(c.id) === selectedCustomer)?.name) : "All customers"}
        periodLabel={`${formatDateDisplay(appliedFromDate)} – ${formatDateDisplay(appliedToDate)}`}
        searchValue={searchTerm}
        onSearchChange={(val) => {
          setSearchTerm(val);
          setCurrentPage(1);
        }}
        searchPlaceholder="Search GR/LR, client, vehicle, route…"
        onExport={handleExportExcel}
        exportLabel="Export CSV"
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className={cn("w-4 h-4", isLoading && "animate-spin")} />,
            onClick: () => loadData(fromDate, toDate, selectedCustomer),
            disabled: isLoading,
            allowInViewOnly: true,
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            onClick: handlePrint,
            allowInViewOnly: true,
          },
        ]}
      />

      {/* Printable Title (Print only) */}
      <div className="hidden print:block mb-4 pb-2 border-b border-black">
        <h1 className="text-xl font-bold uppercase tracking-wide">LR BOOKING REGISTER</h1>
        <p className="text-xs text-gray-700 mt-1">
          Period: {formatDateDisplay(appliedFromDate)} – {formatDateDisplay(appliedToDate)} | Total Bookings: {tabFilteredSortedData.length}
        </p>
      </div>

      {dateValidationError && (
        <div className="p-3 bg-[var(--pt-red-bg)] border border-[var(--pt-red-border)] text-[var(--pt-red-text)] text-xs rounded-[var(--pt-radius-control)] font-semibold flex items-center gap-2 print:hidden">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{dateValidationError}</span>
        </div>
      )}

      {/* Date & Customer Filter Bar */}
      <div className="bg-[var(--pt-card)] rounded-[var(--pt-radius-card)] border border-[var(--pt-border)] p-4 shadow-sm print:hidden">
        <form onSubmit={handleFilterSubmit} className="flex flex-wrap items-end gap-3 sm:gap-4">
          <div className="flex flex-col space-y-1.5">
            <label htmlFor="lr-from-date" className="text-xs font-semibold text-[var(--pt-text-2)]">
              From Date
            </label>
            <input
              id="lr-from-date"
              type="date"
              value={fromDate}
              onChange={(e) => {
                setFromDate(e.target.value);
                setDateValidationError(null);
              }}
              className="h-10 w-44 bg-[var(--pt-row-alt)] border border-[var(--pt-border)] rounded-xl px-3 text-xs sm:text-sm text-[var(--pt-text)] font-medium focus:border-[var(--pt-blue)] focus:outline-none"
            />
          </div>

          <div className="flex flex-col space-y-1.5">
            <label htmlFor="lr-to-date" className="text-xs font-semibold text-[var(--pt-text-2)]">
              To Date
            </label>
            <input
              id="lr-to-date"
              type="date"
              value={toDate}
              onChange={(e) => {
                setToDate(e.target.value);
                setDateValidationError(null);
              }}
              className="h-10 w-44 bg-[var(--pt-row-alt)] border border-[var(--pt-border)] rounded-xl px-3 text-xs sm:text-sm text-[var(--pt-text)] font-medium focus:border-[var(--pt-blue)] focus:outline-none"
            />
          </div>

          <div className="flex flex-col space-y-1.5 flex-1 min-w-[200px] max-w-sm">
            <label className="text-xs font-semibold text-[var(--pt-text-2)]">Customer</label>
            <div className="relative">
              <select
                value={selectedCustomer}
                onChange={(e) => setSelectedCustomer(e.target.value)}
                className="w-full h-10 appearance-none px-3.5 pr-8 text-xs sm:text-sm bg-[var(--pt-row-alt)] border border-[var(--pt-border)] rounded-xl text-[var(--pt-text)] focus:outline-none focus:border-[var(--pt-blue)]"
              >
                <option value="">All Customers</option>
                {customers.map((c) => (
                  <option key={c.id} value={String(c.id)}>
                    {toTitleCase(c.name)}
                  </option>
                ))}
              </select>
              <ChevronDown className="w-4 h-4 text-[var(--pt-muted)] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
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

      <StatusTabs
        tabs={lrStatusTabs}
        activeValue={statusTab}
        onChange={(v) => {
          setStatusTab(v);
          setCurrentPage(1);
        }}
      />

      <TableShell
        columns={lrColumns}
        data={tabFilteredSortedData}
        actions={lrActions}
        getRowId={(r) => r.id}
        onRowClick={(r) => handleOpenLRView(r)}
        isLoading={isLoading}
        isError={Boolean(errorMessage)}
        errorMessage={errorMessage}
        onRetry={() => loadData(fromDate, toDate, selectedCustomer)}
        hasActiveFilters={Boolean(searchTerm.trim() || selectedCustomer || statusTab !== "ALL")}
        onResetFilters={() => {
          setStatusTab("ALL");
          handleResetFilters();
        }}
        emptyTitle="No LR booking records found"
        emptyDescription="No lorry receipts booked for the selected reporting period and customer filter."
        sectionBar={
          statusTab !== "ALL" ? (
            <SectionBar
              title={`${statusTab.replace(/_/g, " ")} — LR REGISTER`}
              tone={resolveStatusTone(statusTab)}
              countText={`${tabFilteredSortedData.length} LRs`}
              hint={`Period ${formatDateDisplay(appliedFromDate)} – ${formatDateDisplay(appliedToDate)}`}
            />
          ) : undefined
        }
        accountingTotals={
          tabFilteredSortedData.length > 0 ? (
            <tr className="pt-grandtotal-row pt-tabular">
              <td colSpan={4} className="px-4 sm:px-[26px] py-3.5 text-[13.5px] font-extrabold text-[var(--pt-text)] uppercase tracking-wider">
                Register Total ({totals.count} LRs · {formatPtWeightMT(totals.weight)} · {formatPtCount(totals.pkgs)} pkgs)
              </td>
              <td className="px-4 sm:px-[26px] py-3.5 text-right text-[14.5px] font-extrabold text-[var(--pt-blue)]">
                {formatPtMoney(totals.freight, 2)}
                <div className="text-[12px] font-semibold text-[var(--pt-amber-text)]">
                  Bal {formatPtMoney(totals.balance, 2)}
                </div>
              </td>
              <td colSpan={2} className="px-4 sm:px-[26px] py-3.5 text-right text-[12.5px] font-semibold text-[var(--pt-muted)]">
                Advance {formatPtMoney(totals.advance, 2)}
              </td>
            </tr>
          ) : undefined
        }
        pageTotalChip={`Total ${formatPtWeightMT(totals.weight)} · Freight ${formatPtMoney(totals.freight, 0)} · Bal ${formatPtMoney(totals.balance, 0)}`}
      />

      {/* ---------------------------------------------------------------------- */}
      {/* 5. Full LR Consignment Note View Modal                                 */}
      {/* ---------------------------------------------------------------------- */}
      <LRViewModal
        isOpen={isViewModalOpen}
        lr={selectedLrForView}
        onClose={() => setIsViewModalOpen(false)}
      />
    </div>
  );
}
