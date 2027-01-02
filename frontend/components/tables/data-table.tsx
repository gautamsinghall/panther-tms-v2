"use client";

import React, { useState, useMemo, useRef, useCallback, useEffect } from "react";
import {
  ChevronDown,
  ChevronUp,
  ChevronsUpDown,
  Search,
  MoreVertical,
  ChevronLeft,
  ChevronRight,
  SlidersHorizontal,
  CheckSquare,
  Square,
  Download,
  X,
} from "lucide-react";
import { cn, matchesPrefix } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { FilterBar, FilterBarProps } from "@/components/ui/filter-bar";
import { Skeleton } from "@/components/ui/skeleton";
import { DropdownMenu } from "@/components/ui/dropdown-menu";
import { DataState, DataStateKind } from "@/components/ui/data-state";
import { useIsAllOfficesViewOnly, isMutatingActionNode } from "@/lib/auth";
import { ColumnDef, RowAction, SortDirection, TableDensity } from "@/types/table";

const HIDE_BELOW_CLASSES: Record<NonNullable<ColumnDef<any>["hideBelow"]>, string> = {
  sm: "hidden sm:table-cell",
  md: "hidden md:table-cell",
  lg: "hidden lg:table-cell",
  xl: "hidden xl:table-cell",
  "2xl": "hidden 2xl:table-cell",
};

export interface BulkActionDef<T> {
  key: string;
  label: string;
  icon?: React.ReactNode;
  variant?: "primary" | "secondary" | "danger";
  onClick?: (selectedRows: T[]) => void;
  allowInViewOnly?: boolean;
}

export interface DataTableProps<T> {
  columns: ColumnDef<T>[];
  data: T[];
  isLoading?: boolean;
  isError?: boolean;
  errorMessage?: string | null;
  onRetry?: () => void;
  searchable?: boolean;
  searchPlaceholder?: string;
  searchColumn?: keyof T | string;
  searchField?: keyof T | string;
  actions?: RowAction<T>[];
  actionLayout?: "dropdown" | "inline";
  pageSizeOptions?: number[];
  initialPageSize?: number;
  emptyMessage?: string;
  emptySubtext?: string;
  emptyAction?: {
    label: string;
    onClick: () => void;
  };
  emptyKind?: Extract<DataStateKind, "not-configured" | "not-selected" | "no-records">;
  emptyState?: React.ReactNode;
  hasActiveFilters?: boolean;
  onResetFilters?: () => void;
  tableClassName?: string;
  defaultDensity?: TableDensity;
  filterBar?: Omit<FilterBarProps, "className" | "inline">;
  toolbarLeft?: React.ReactNode;
  toolbarExtra?: React.ReactNode;
  tableFooter?: (visibleKeys: string[]) => React.ReactNode;
  selectable?: boolean;
  bulkActions?: BulkActionDef<T>[];
  getRowId?: (row: T, index: number) => string | number;
  enableColumnToggle?: boolean;
  enableColumnSlider?: boolean;
  tableId?: string;
}

/**
 * Enterprise DataTable:
 * - Sticky header with slate-50 background, uppercase tracking
 * - High-clarity hover states and selected row highlights
 * - Right-aligned numeric/currency columns with tabular font-mono
 * - Row actions kebab menu
 * - Contextual bulk-action toolbar
 * - Refined empty, loading skeleton, and error states
 * - High-precision pagination controls
 */
export function DataTable<T extends Record<string, any>>({
  columns,
  data,
  isLoading = false,
  isError = false,
  errorMessage,
  onRetry,
  searchable = true,
  searchPlaceholder = "Search records...",
  searchColumn,
  searchField,
  actions = [],
  actionLayout = "dropdown",
  pageSizeOptions = [10, 25, 50, 100],
  initialPageSize = 10,
  emptyMessage = "No records yet",
  emptySubtext,
  emptyAction,
  emptyKind = "no-records",
  emptyState,
  hasActiveFilters = false,
  onResetFilters,
  tableClassName,
  defaultDensity = "comfortable",
  filterBar,
  toolbarLeft,
  toolbarExtra,
  tableFooter,
  selectable = true,
  bulkActions = [],
  getRowId,
  enableColumnToggle = true,
  enableColumnSlider = true,
  tableId,
}: DataTableProps<T>) {
  const isViewOnly = useIsAllOfficesViewOnly();
  const activeSearchCol = searchColumn || searchField;
  const [searchTerm, setSearchTerm] = useState("");
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDirection, setSortDirection] = useState<SortDirection>(null);
  const [pageSize, setPageSize] = useState<number>(initialPageSize);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [density, setDensity] = useState<TableDensity>(defaultDensity);
  const [selectedIds, setSelectedIds] = useState<Set<string | number>>(new Set());

  // 1. Column Visibility State
  const [visibleColumns, setVisibleColumns] = useState<Record<string, boolean>>(() => {
    const initial: Record<string, boolean> = {};
    columns.forEach((c, idx) => {
      const k = (c.key || c.id || `col-${idx}`) as string;
      initial[k] = c.defaultVisible !== false;
    });
    if (typeof window !== "undefined" && tableId) {
      try {
        const saved = localStorage.getItem(`dt_cols_${tableId}`);
        if (saved) {
          const parsed = JSON.parse(saved);
          return { ...initial, ...parsed };
        }
      } catch {}
    }
    return initial;
  });

  useEffect(() => {
    setVisibleColumns((prev) => {
      const next = { ...prev };
      let changed = false;
      columns.forEach((c, idx) => {
        const k = (c.key || c.id || `col-${idx}`) as string;
        if (next[k] === undefined) {
          next[k] = c.defaultVisible !== false;
          changed = true;
        }
      });
      return changed ? next : prev;
    });
  }, [columns]);

  const [isColMenuOpen, setIsColMenuOpen] = useState(false);
  const colMenuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (colMenuRef.current && !colMenuRef.current.contains(event.target as Node)) {
        setIsColMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const toggleColumn = (key: string) => {
    setVisibleColumns((prev) => {
      const next = { ...prev, [key]: !prev[key] };
      if (typeof window !== "undefined" && tableId) {
        try {
          localStorage.setItem(`dt_cols_${tableId}`, JSON.stringify(next));
        } catch {}
      }
      return next;
    });
  };

  const handleSelectAllColumns = () => {
    const all: Record<string, boolean> = {};
    columns.forEach((c, idx) => {
      const k = (c.key || c.id || `col-${idx}`) as string;
      all[k] = true;
    });
    setVisibleColumns(all);
    if (typeof window !== "undefined" && tableId) {
      try {
        localStorage.setItem(`dt_cols_${tableId}`, JSON.stringify(all));
      } catch {}
    }
  };

  const handleResetColumns = () => {
    const reset: Record<string, boolean> = {};
    columns.forEach((c, idx) => {
      const k = (c.key || c.id || `col-${idx}`) as string;
      reset[k] = c.defaultVisible !== false;
    });
    setVisibleColumns(reset);
    if (typeof window !== "undefined" && tableId) {
      try {
        localStorage.removeItem(`dt_cols_${tableId}`);
      } catch {}
    }
  };

  const activeColumns = useMemo(() => {
    const colsWithKey = columns.map((col, idx) => ({
      ...col,
      _stableKey: (col.key || col.id || `col-${idx}`) as string,
    }));
    if (!enableColumnToggle) return colsWithKey;
    return colsWithKey.filter((col) => visibleColumns[col._stableKey] !== false);
  }, [columns, visibleColumns, enableColumnToggle]);

  const hasLeftStickyCol = useMemo(
    () => activeColumns.some((c) => c.sticky === "left"),
    [activeColumns]
  );
  const hasStickyActions = actions.length > 0;


  const resolveRowId = (row: T, index: number): string | number => {
    if (getRowId) return getRowId(row, index);
    return row.id ?? row._id ?? index;
  };

  const handleSort = (columnKey: string) => {
    if (sortKey === columnKey) {
      if (sortDirection === "asc") setSortDirection("desc");
      else if (sortDirection === "desc") {
        setSortKey(null);
        setSortDirection(null);
      }
    } else {
      setSortKey(columnKey);
      setSortDirection("asc");
    }
  };

  const filteredData = useMemo(() => {
    if (!searchTerm.trim()) return data;
    const term = searchTerm.toLowerCase().trim();

    return data.filter((row) => {
      if (activeSearchCol && row[activeSearchCol] !== undefined) {
        return matchesPrefix(row[activeSearchCol], term);
      }
      if (activeColumns.some((col) => col.key && row[col.key] !== undefined && matchesPrefix(row[col.key], term))) {
        return true;
      }
      return Object.entries(row).some(([k, val]) => {
        if (k === "id" || k === "_id" || typeof val === "boolean" || val === null || val === undefined) return false;
        const s = String(val);
        if (/^\d{4}-\d{2}-\d{2}T/.test(s)) return false;
        return matchesPrefix(s, term);
      });
    });
  }, [data, searchTerm, activeSearchCol, activeColumns]);

  const sortedData = useMemo(() => {
    if (!sortKey || !sortDirection) return filteredData;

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

      return sortDirection === "asc" ? comparison : -comparison;
    });
  }, [filteredData, sortKey, sortDirection]);

  const totalItems = sortedData.length;
  const totalPages = Math.ceil(totalItems / pageSize) || 1;
  const validPage = Math.min(Math.max(1, currentPage), totalPages);

  const paginatedData = useMemo(() => {
    const start = (validPage - 1) * pageSize;
    return sortedData.slice(start, start + pageSize);
  }, [sortedData, validPage, pageSize]);

  // 2. Table Horizontal Scroll & Column Slider State
  const tableContainerRef = useRef<HTMLDivElement>(null);
  const rafScrollRef = useRef<number | null>(null);
  const [canScrollHorizontally, setCanScrollHorizontally] = useState(false);
  const [scrollPosition, setScrollPosition] = useState(0);
  const [maxScrollLeft, setMaxScrollLeft] = useState(0);
  const [tableViewportWidth, setTableViewportWidth] = useState(0);

  const checkScrollable = useCallback(() => {
    const el = tableContainerRef.current;
    if (!el) return;
    const hasOverflow = el.scrollWidth > el.clientWidth + 4;
    setCanScrollHorizontally(hasOverflow);
    setMaxScrollLeft(Math.max(0, el.scrollWidth - el.clientWidth));
    setScrollPosition(el.scrollLeft);
    setTableViewportWidth(el.clientWidth);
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
  }, [checkScrollable, enableColumnSlider, activeColumns, paginatedData]);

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

  const allCurrentPageSelected = useMemo(() => {
    if (paginatedData.length === 0) return false;
    return paginatedData.every((row, idx) => selectedIds.has(resolveRowId(row, idx)));
  }, [paginatedData, selectedIds]);

  const toggleSelectAll = () => {
    const next = new Set(selectedIds);
    if (allCurrentPageSelected) {
      paginatedData.forEach((row, idx) => next.delete(resolveRowId(row, idx)));
    } else {
      paginatedData.forEach((row, idx) => next.add(resolveRowId(row, idx)));
    }
    setSelectedIds(next);
  };

  const toggleSelectRow = (id: string | number) => {
    const next = new Set(selectedIds);
    if (next.has(id)) {
      next.delete(id);
    } else {
      next.add(id);
    }
    setSelectedIds(next);
  };

  const clearSelection = () => {
    setSelectedIds(new Set());
  };

  const selectedRowsList = useMemo(() => {
    if (selectedIds.size === 0) return [];
    return data.filter((row, idx) => selectedIds.has(resolveRowId(row, idx)));
  }, [data, selectedIds]);

  const handleExportSelected = () => {
    if (selectedRowsList.length === 0) return;
    const headers = activeColumns.map((c) => c.header || c.label || c.key || c.id || "").join(",");
    const rows = selectedRowsList.map((row) =>
      activeColumns.map((c) => `"${String(row[c.key || c.id || ""] ?? "").replace(/"/g, '""')}"`).join(",")
    );
    const csvContent = [headers, ...rows].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `panther_export_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const cellPaddingClass = density === "comfortable" ? "py-2.5 px-3" : "py-1.5 px-2";
  const checkboxPaddingClass = density === "comfortable" ? "py-2.5 px-3" : "py-1.5 px-2";

  const paginationButtons = useMemo(() => {
    const pages: (number | string)[] = [];
    if (totalPages <= 7) {
      for (let i = 1; i <= totalPages; i++) pages.push(i);
    } else {
      pages.push(1);
      if (validPage > 3) pages.push("...");
      const start = Math.max(2, validPage - 1);
      const end = Math.min(totalPages - 1, validPage + 1);
      for (let i = start; i <= end; i++) pages.push(i);
      if (validPage < totalPages - 2) pages.push("...");
      pages.push(totalPages);
    }
    return pages;
  }, [validPage, totalPages]);

  const showInternalSearch = searchable && !filterBar?.onSearchChange && !toolbarLeft;
  const hasPrimaryToolbarContent = showInternalSearch || Boolean(filterBar) || Boolean(toolbarLeft) || Boolean(toolbarExtra);
  const showColumnSliderBar = enableColumnSlider && canScrollHorizontally && !isLoading && !isError && paginatedData.length > 0;
  const showInlineTableUtilityStrip = !hasPrimaryToolbarContent && selectedIds.size === 0;

  const renderViewControls = () => (
    <div className="flex items-center gap-2 shrink-0">
      {toolbarExtra}

      {enableColumnToggle && (
        <div className="relative" ref={colMenuRef}>
          <button
            type="button"
            onClick={() => setIsColMenuOpen(!isColMenuOpen)}
            aria-expanded={isColMenuOpen}
            aria-haspopup="menu"
            className="flex items-center gap-1.5 h-9 px-3 text-xs font-semibold text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-[#181922] hover:bg-slate-100 dark:hover:bg-[#20222E] border border-slate-200 dark:border-[#2B2C37] rounded-xl transition-all shadow-2xs cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
          >
            <SlidersHorizontal className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
            <span>Columns</span>
            <ChevronDown className="w-3 h-3 text-slate-400" />
          </button>

          {isColMenuOpen && (
            <div className="absolute right-0 mt-1.5 w-64 max-w-[calc(100vw-2rem)] bg-white dark:bg-[#181922] border border-slate-200 dark:border-[#2D2E3A] rounded-xl shadow-xl p-3 z-50 text-xs animate-in fade-in zoom-in-95 duration-100">
              <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-100 dark:border-[#272835] font-semibold text-slate-900 dark:text-slate-200">
                <span>Columns Visibility</span>
                <div className="flex items-center gap-2 text-[11px]">
                  <button
                    type="button"
                    onClick={handleSelectAllColumns}
                    className="text-indigo-600 dark:text-indigo-400 hover:underline cursor-pointer"
                  >
                    All
                  </button>
                  <span className="text-slate-400">·</span>
                  <button
                    type="button"
                    onClick={handleResetColumns}
                    className="text-slate-400 hover:underline cursor-pointer"
                  >
                    Reset
                  </button>
                </div>
              </div>
              <div className="max-h-64 overflow-y-auto space-y-1.5 pr-1 custom-scrollbar">
                {columns.map((col, idx) => {
                  const colKey = (col.key || col.id || `col-${idx}`) as string;
                  const colLabel = col.header || col.label || colKey;
                  return (
                    <label
                      key={colKey}
                      className="flex items-center gap-2 px-2 py-1 hover:bg-slate-50 dark:hover:bg-[#20222E] rounded-md cursor-pointer text-slate-700 dark:text-slate-300 transition-colors"
                    >
                      <input
                        type="checkbox"
                        checked={visibleColumns[colKey] !== false}
                        onChange={() => toggleColumn(colKey)}
                        className="rounded border-slate-300 dark:border-[#3D3E4E] text-indigo-600 focus:ring-indigo-500 w-3.5 h-3.5 cursor-pointer accent-indigo-600"
                      />
                      <span className="select-none truncate">{colLabel}</span>
                    </label>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}

      <button
        type="button"
        onClick={() => setDensity(density === "comfortable" ? "compact" : "comfortable")}
        className="flex items-center gap-1.5 h-9 px-3 text-xs font-semibold text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-[#181922] hover:bg-slate-100 dark:hover:bg-[#20222E] border border-slate-200 dark:border-[#2B2C37] rounded-xl transition-all shadow-2xs cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
        title={`Current: ${density}. Click to switch.`}
        aria-label={`Table density: ${density}. Activate to switch.`}
      >
        <SlidersHorizontal className="w-3.5 h-3.5 text-slate-400" />
        <span className="hidden sm:inline capitalize">{density}</span>
      </button>
    </div>
  );

  return (
    <div className="space-y-3">
      {/* Contextual Bulk Action Bar OR Unified Filter + Table Utility Bar */}
      {selectedIds.size > 0 ? (
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-indigo-50 border border-indigo-200 px-4 py-2.5 rounded-2xl transition-all duration-150 animate-in fade-in shadow-2xs">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-indigo-700">
              {selectedIds.size} {selectedIds.size === 1 ? "record" : "records"} selected
            </span>
            <button
              type="button"
              onClick={clearSelection}
              className="text-xs text-slate-500 hover:text-slate-800 underline transition-colors cursor-pointer"
            >
              Cancel selection
            </button>
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            {bulkActions.map((action) => {
              const bulkLocked =
                isViewOnly &&
                !action.allowInViewOnly &&
                (action.variant === "danger" || isMutatingActionNode(action.label));
              return (
                <Button
                  key={action.key}
                  variant={action.variant || "secondary"}
                  size="sm"
                  allowInViewOnly={action.allowInViewOnly}
                  disabled={bulkLocked}
                  onClick={() => !bulkLocked && action.onClick && action.onClick(selectedRowsList)}
                  className={cn("h-8 text-xs font-semibold rounded-xl", bulkLocked && "opacity-45 grayscale cursor-not-allowed")}
                >
                  {action.icon}
                  <span>{action.label}</span>
                </Button>
              );
            })}

            <Button
              variant="secondary"
              size="sm"
              onClick={handleExportSelected}
              className="gap-1.5 h-8 text-xs font-semibold rounded-xl"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export Selected</span>
            </Button>
          </div>
        </div>
      ) : (
        hasPrimaryToolbarContent && (
          <div className="flex flex-col lg:flex-row items-stretch lg:items-center justify-between gap-2.5 bg-white dark:bg-[#17171B] p-2.5 sm:p-3 rounded-2xl border border-slate-200/90 dark:border-[#303036] shadow-2xs print:hidden">
            {/* Left: Integrated FilterBar, Custom ToolbarLeft, or Built-in Search */}
            <div className="flex flex-wrap items-center gap-2 flex-1 min-w-0">
              {filterBar && <FilterBar {...filterBar} inline />}
              {toolbarLeft}
              {showInternalSearch && (
                <div className="relative w-full sm:max-w-md flex-1">
                  <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none" />
                  <input
                    type="text"
                    value={searchTerm}
                    onChange={(e) => {
                      setSearchTerm(e.target.value);
                      setCurrentPage(1);
                    }}
                    placeholder={searchPlaceholder}
                    className="w-full h-9 pl-9 pr-8 text-xs font-medium rounded-xl border border-slate-200 dark:border-[#333546] bg-white dark:bg-[#111219] text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
                  />
                  {searchTerm && (
                    <button
                      type="button"
                      onClick={() => setSearchTerm("")}
                      className="absolute right-2.5 top-1/2 -translate-y-1/2 p-0.5 rounded-md text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 transition-colors"
                    >
                      <X className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>
              )}
            </div>

            {/* Right: Extra Controls + Columns Toggle + Density Toggle */}
            {renderViewControls()}
          </div>
        )
      )}

      {/* Main Table Container */}
      <div className="rounded-2xl border border-slate-200/90 dark:border-[#2D303E] bg-white dark:bg-[#111219] shadow-2xs">
        {/* Top Utility / Horizontal Slider Strip inside Table Container */}
        {(showColumnSliderBar || showInlineTableUtilityStrip) && (
          <div className="px-3 sm:px-4 py-2 bg-slate-50/90 dark:bg-[#0F1015] border-b border-slate-200/80 dark:border-[#22232E] rounded-t-2xl flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500 dark:text-slate-400 print:hidden">
            {showColumnSliderBar ? (
              <>
                <div className="flex items-center gap-2">
                  <span className="text-[11px] font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1.5 uppercase tracking-wider">
                    <SlidersHorizontal className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
                    <span>Columns Slider</span>
                  </span>
                  <span className="text-[10px] text-slate-400 dark:text-slate-500 hidden sm:inline">
                    (Slide horizontally to view all columns)
                  </span>
                </div>

                <div className="flex items-center gap-2.5 flex-wrap justify-end ml-auto">
                  <button
                    type="button"
                    onClick={() => handleScrollBy(-240)}
                    disabled={scrollPosition <= 0}
                    aria-label="Slide Left"
                    className="w-7 h-7 rounded-lg bg-white dark:bg-[#171821] hover:bg-slate-100 dark:hover:bg-[#20222E] border border-slate-200 dark:border-[#2B2C37] text-slate-700 dark:text-slate-300 disabled:opacity-30 disabled:cursor-not-allowed flex items-center justify-center transition-colors cursor-pointer shadow-2xs"
                  >
                    <ChevronLeft className="w-3.5 h-3.5" />
                  </button>

                  <div className="relative flex items-center">
                    <input
                      type="range"
                      min={0}
                      max={maxScrollLeft}
                      value={scrollPosition}
                      onChange={(e) => handleSliderChange(Number(e.target.value))}
                      className="w-28 sm:w-56 md:w-64 h-2 bg-slate-200 dark:bg-[#1A1B24] border border-slate-300 dark:border-[#2B2C37] rounded-lg appearance-none cursor-pointer accent-indigo-600 transition-all"
                    />
                  </div>

                  <button
                    type="button"
                    onClick={() => handleScrollBy(240)}
                    disabled={scrollPosition >= maxScrollLeft - 2}
                    aria-label="Slide Right"
                    className="w-7 h-7 rounded-lg bg-white dark:bg-[#171821] hover:bg-slate-100 dark:hover:bg-[#20222E] border border-slate-200 dark:border-[#2B2C37] text-slate-700 dark:text-slate-300 disabled:opacity-30 disabled:cursor-not-allowed flex items-center justify-center transition-colors cursor-pointer shadow-2xs"
                  >
                    <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                  {showInlineTableUtilityStrip && renderViewControls()}
                </div>
              </>
            ) : (
              <div className="flex items-center justify-end w-full">
                {renderViewControls()}
              </div>
            )}
          </div>
        )}

        <div
          ref={tableContainerRef}
          style={{
            scrollPaddingLeft: hasLeftStickyCol ? (selectable ? "196px" : "152px") : undefined,
            scrollPaddingRight: hasStickyActions ? (actionLayout === "inline" ? "118px" : "92px") : undefined,
          }}
          className={cn(
            "overflow-x-auto [webkit-overflow-scrolling:touch] print:overflow-visible",
            !(showColumnSliderBar || showInlineTableUtilityStrip) && "rounded-t-2xl",
            !(!isLoading && !isError && totalItems > 0) && "rounded-b-2xl",
            !isLoading && !isError && paginatedData.length > 0 ? "show-scrollbar" : "no-scrollbar"
          )}
        >
          <table className={cn("w-full text-left border-separate border-spacing-0", tableClassName)}>
            {/* Sticky Header */}
            <thead className="sticky top-0 z-30 bg-gradient-to-b from-indigo-500 to-indigo-600 border-b border-indigo-700/40 text-white">
              <tr>
                {/* Select All Checkbox Column */}
                {selectable && (
                  <th
                    className={cn(
                      "w-[44px] min-w-[44px] max-w-[44px] px-2 text-center border-b border-r border-indigo-400/35 border-b-indigo-700/40 panther-sticky-th print:hidden",
                      hasLeftStickyCol && "sticky left-0 z-40 panther-sticky-left",
                      checkboxPaddingClass
                    )}
                  >
                    <input
                      type="checkbox"
                      checked={allCurrentPageSelected}
                      onChange={toggleSelectAll}
                      className="rounded border-white/70 bg-white text-indigo-600 focus:ring-white cursor-pointer"
                      aria-label="Select all current page"
                    />
                  </th>
                )}

                {activeColumns.map((col, cIdx) => {
                  const colKey = col._stableKey || (col.key || col.id || `col-${cIdx}`) as string;
                  const isSorted = sortKey === colKey;
                  const isActionsCol =
                    col.sticky === "right" ||
                    col.key === "actions" ||
                    col.key === "action" ||
                    (typeof col.header === "string" && col.header.toLowerCase() === "actions") ||
                    (typeof (col as any).label === "string" && (col as any).label.toLowerCase() === "actions");
                  const isStickyLeft = col.sticky === "left";
                  const headerText = col.header || col.label || "";
                  const responsiveHideClass = col.hideBelow ? HIDE_BELOW_CLASSES[col.hideBelow] : "";
                  return (
                    <th
                      key={colKey}
                      title={typeof headerText === "string" ? headerText : undefined}
                      style={{
                        width: col.width,
                        minWidth: isActionsCol ? (col.minWidth || "76px") : (col.minWidth || col.width),
                        maxWidth: col.maxWidth,
                        left: isStickyLeft ? (selectable ? "44px" : "0px") : undefined,
                      }}
                      className={cn(
                        "text-[11px] sm:text-xs font-semibold uppercase tracking-wider text-white select-none whitespace-normal leading-tight border-b border-indigo-700/40 panther-sticky-th",
                        cIdx < activeColumns.length - 1 && !isActionsCol && "border-r border-indigo-400/35",
                        cellPaddingClass,
                        responsiveHideClass,
                        col.align === "right" || col.isNumeric ? "text-right" : "",
                        col.align === "center" ? "text-center" : "",
                        col.sortable ? "cursor-pointer hover:text-indigo-100" : "",
                        isStickyLeft && "sticky z-40 panther-sticky-left border-r border-indigo-400/35",
                        isStickyLeft && canScrollHorizontally && scrollPosition > 2 && "shadow-[6px_0_12px_-6px_rgba(15,23,42,0.16)] dark:shadow-[6px_0_14px_-6px_rgba(0,0,0,0.65)]",
                        isActionsCol && "sticky right-0 z-40 panther-sticky-right border-l border-indigo-400/35",
                        isActionsCol && canScrollHorizontally && "shadow-[-6px_0_12px_-6px_rgba(15,23,42,0.14)] dark:shadow-[-8px_0_14px_-6px_rgba(0,0,0,0.65)]"
                      )}
                      onClick={() => col.sortable && handleSort(colKey)}
                    >
                      <div
                        className={cn(
                          "inline-flex items-center gap-1 max-w-full",
                          col.align === "right" || col.isNumeric ? "justify-end w-full" : "",
                          col.align === "center" ? "justify-center w-full" : ""
                        )}
                      >
                        <span className="line-clamp-2">{headerText}</span>
                        {col.sortable && (
                          <span className="text-white/80 shrink-0 w-3.5 inline-flex items-center justify-center">
                            {isSorted && sortDirection === "asc" && (
                              <ChevronUp className="w-3.5 h-3.5 text-white" />
                            )}
                            {isSorted && sortDirection === "desc" && (
                              <ChevronDown className="w-3.5 h-3.5 text-white" />
                            )}
                            {!isSorted && <ChevronsUpDown className="w-3.5 h-3.5 opacity-75" />}
                          </span>
                        )}
                      </div>
                    </th>
                  );
                })}

                {/* Actions Column */}
                {actions.length > 0 && (
                  <th
                    title="Actions"
                    className={cn(
                      "text-[11px] sm:text-xs font-semibold uppercase tracking-wider text-white border-b border-indigo-700/40 panther-sticky-th sticky right-0 z-40 panther-sticky-right border-l border-indigo-400/35 print:hidden",
                      canScrollHorizontally && "shadow-[-6px_0_12px_-6px_rgba(15,23,42,0.14)] dark:shadow-[-8px_0_14px_-6px_rgba(0,0,0,0.65)]",
                      cellPaddingClass,
                      actionLayout === "inline" ? "w-[112px] min-w-[112px] text-center" : "w-[88px] min-w-[88px] max-w-[88px] text-right"
                    )}
                  >
                    Actions
                  </th>
                )}
              </tr>
            </thead>

            {/* Table Body */}
            <tbody className="divide-y divide-slate-100 dark:divide-[#22232E]">
              {/* 1. Loading Skeleton State */}
              {isLoading &&
                Array.from({ length: 5 }).map((_, idx) => (
                  <tr key={`skel-${idx}`} className="bg-white dark:bg-[#17171B]">
                    {selectable && (
                      <td
                        className={cn(
                          "w-[44px] min-w-[44px] max-w-[44px] px-2 text-center border-b border-slate-100 dark:border-[#22232E] border-r border-slate-200/80 dark:border-[#303036] align-middle",
                          hasLeftStickyCol && "sticky left-0 z-20 panther-sticky-left",
                          checkboxPaddingClass
                        )}
                      >
                        <Skeleton className="w-4 h-4 rounded mx-auto" />
                      </td>
                    )}
                    {activeColumns.map((c, idx) => {
                      const isActionsCol =
                        c.sticky === "right" ||
                        c.key === "actions" ||
                        c.key === "action" ||
                        (typeof c.header === "string" && c.header.toLowerCase() === "actions") ||
                        (typeof (c as any).label === "string" && (c as any).label.toLowerCase() === "actions");
                      const isStickyLeft = c.sticky === "left";
                      const responsiveHideClass = c.hideBelow ? HIDE_BELOW_CLASSES[c.hideBelow] : "";
                      return (
                        <td
                          key={c._stableKey || (c.key || c.id || `col-${idx}`) as string}
                          style={{ left: isStickyLeft ? (selectable ? "44px" : "0px") : undefined }}
                          className={cn(
                            cellPaddingClass,
                            responsiveHideClass,
                            "border-b border-slate-100 dark:border-[#22232E] align-middle",
                            idx < activeColumns.length - 1 && !isActionsCol && "border-r border-slate-200/80 dark:border-[#303036]",
                            isStickyLeft && "sticky z-20 panther-sticky-left border-r border-slate-200/80 dark:border-[#303036]",
                            isActionsCol && "sticky right-0 z-20 panther-sticky-right border-l border-slate-200/80 dark:border-[#303036]"
                          )}
                        >
                          <Skeleton className="h-4 w-3/4 rounded" />
                        </td>
                      );
                    })}
                    {actions.length > 0 && (
                      <td
                        className={cn(
                          cellPaddingClass,
                          "border-b border-slate-100 dark:border-[#22232E] align-middle sticky right-0 z-20 panther-sticky-right border-l border-slate-200/80 dark:border-[#303036]",
                          actionLayout === "inline" ? "w-[112px] min-w-[112px] text-center" : "w-[88px] min-w-[88px] max-w-[88px] text-right"
                        )}
                      >
                        <Skeleton className={cn("h-4 rounded", actionLayout === "inline" ? "w-16 mx-auto" : "w-6 ml-auto")} />
                      </td>
                    )}
                  </tr>
                ))}

              {/* 2. Error State */}
              {!isLoading && isError && (
                <tr>
                  <td
                    colSpan={activeColumns.length + (selectable ? 1 : 0) + (actions.length > 0 ? 1 : 0)}
                    className="py-14 text-center"
                  >
                    <div
                      className="sticky left-0 flex justify-center"
                      style={{ width: tableViewportWidth ? `${tableViewportWidth}px` : "100%" }}
                    >
                      <DataState
                        kind="error"
                        description={errorMessage || "The records could not be loaded. Check your connection and try again."}
                        action={onRetry ? { label: "Retry", onClick: onRetry } : undefined}
                      />
                    </div>
                  </td>
                </tr>
              )}

              {/* 3. Empty State */}
              {!isLoading && !isError && paginatedData.length === 0 && (() => {
                const isFilteredNoMatch = Boolean(searchTerm.trim() || hasActiveFilters);
                const handleClearAllFilters = () => {
                  if (searchTerm.trim()) setSearchTerm("");
                  onResetFilters?.();
                };
                return (
                  <tr>
                    <td
                      colSpan={activeColumns.length + (selectable ? 1 : 0) + (actions.length > 0 ? 1 : 0)}
                      className="py-16 text-center"
                    >
                      <div
                        className="sticky left-0 flex justify-center"
                        style={{ width: tableViewportWidth ? `${tableViewportWidth}px` : "100%" }}
                      >
                        {isFilteredNoMatch ? (
                          <DataState
                            kind="no-results"
                            title="No matching records found"
                            description={
                              searchTerm.trim()
                                ? `No records match “${searchTerm.trim()}”. Clear the search or reset active filters.`
                                : "No records match the current search or filters. Clear filters to view all records."
                            }
                            action={
                              searchTerm.trim() || onResetFilters
                                ? { label: searchTerm.trim() && !hasActiveFilters ? "Clear search" : "Clear filters", onClick: handleClearAllFilters }
                                : undefined
                            }
                          />
                        ) : emptyState ? (
                          emptyState
                        ) : (
                          <DataState
                            kind={emptyKind}
                            title={emptyMessage}
                            description={emptySubtext || "Records will appear here after they are created."}
                            action={emptyAction}
                          />
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })()}

              {/* 4. Normal Data Rows */}
              {!isLoading &&
                !isError &&
                paginatedData.map((row, rIndex) => {
                  const rowId = resolveRowId(row, rIndex);
                  const isSelected = selectedIds.has(rowId);

                  return (
                    <tr
                      key={rowId}
                      data-selected={isSelected ? "true" : undefined}
                      className={cn(
                        "group transition-colors",
                        isSelected
                          ? "bg-indigo-50/70 dark:bg-indigo-950/30 hover:bg-indigo-100/70 dark:hover:bg-indigo-950/45"
                          : "hover:bg-slate-50/80 dark:hover:bg-[#1B1D27]"
                      )}
                    >
                      {/* Checkbox Column */}
                      {selectable && (
                        <td
                          className={cn(
                            "w-[44px] min-w-[44px] max-w-[44px] px-2 text-center border-b border-slate-100 dark:border-[#22232E] border-r border-slate-200/80 dark:border-[#303036] align-middle print:hidden",
                            hasLeftStickyCol && "sticky left-0 z-20 panther-sticky-left",
                            checkboxPaddingClass
                          )}
                        >
                          <input
                            type="checkbox"
                            checked={isSelected}
                            onChange={() => toggleSelectRow(rowId)}
                            className="rounded border-slate-300 dark:border-[#3D3E4E] text-indigo-600 focus:ring-indigo-500 cursor-pointer"
                            aria-label={`Select row ${rowId}`}
                          />
                        </td>
                      )}

                      {/* Data Columns */}
                      {activeColumns.map((col, cIdx) => {
                        const colKey = col._stableKey || (col.key || col.id || `col-${cIdx}`) as string;
                        const isActionsCol =
                          col.sticky === "right" ||
                          col.key === "actions" ||
                          col.key === "action" ||
                          (typeof col.header === "string" && col.header.toLowerCase() === "actions") ||
                          (typeof (col as any).label === "string" && (col as any).label.toLowerCase() === "actions");
                        const isStickyLeft = col.sticky === "left";
                        const responsiveHideClass = col.hideBelow ? HIDE_BELOW_CLASSES[col.hideBelow] : "";
                        return (
                          <td
                            key={colKey}
                            style={{
                              width: col.width,
                              minWidth: isActionsCol ? (col.minWidth || "76px") : (col.minWidth || col.width),
                              maxWidth: col.maxWidth,
                              left: isStickyLeft ? (selectable ? "44px" : "0px") : undefined,
                            }}
                            className={cn(
                              "text-xs sm:text-[13px] text-black dark:text-[#F5F5F7] font-medium border-b border-slate-100 dark:border-[#22232E] align-middle",
                              cellPaddingClass,
                              responsiveHideClass,
                              col.nowrap && "whitespace-nowrap",
                              col.align === "right" || col.isNumeric ? "text-right tabular-nums" : "",
                              col.align === "center" ? "text-center" : "",
                              !isStickyLeft && !isActionsCol && "relative z-0",
                              cIdx < activeColumns.length - 1 && !isActionsCol && "border-r border-slate-200/80 dark:border-[#303036]",
                              isStickyLeft && "sticky z-20 panther-sticky-left border-r border-slate-200/80 dark:border-[#303036]",
                              isStickyLeft && canScrollHorizontally && scrollPosition > 2 && "shadow-[6px_0_12px_-6px_rgba(15,23,42,0.14)] dark:shadow-[6px_0_14px_-6px_rgba(0,0,0,0.6)]",
                              isActionsCol && "sticky right-0 z-20 panther-sticky-right border-l border-slate-200/80 dark:border-[#303036]",
                              isActionsCol && canScrollHorizontally && "shadow-[-6px_0_12px_-6px_rgba(15,23,42,0.12)] dark:shadow-[-8px_0_14px_-6px_rgba(0,0,0,0.6)]"
                            )}
                          >
                            {col.cell ? col.cell(row, rIndex) : col.render ? col.render(row, rIndex) : (row[colKey] ?? "-")}
                          </td>
                        );
                      })}

                      {/* Row Actions: Kebab Menu or Inline Icons */}
                      {actions.length > 0 && (
                        <td
                          className={cn(
                            cellPaddingClass,
                            "border-b border-slate-100 dark:border-[#22232E] align-middle sticky right-0 z-20 panther-sticky-right border-l border-slate-200/80 dark:border-[#303036] print:hidden",
                            canScrollHorizontally && "shadow-[-6px_0_12px_-6px_rgba(15,23,42,0.12)] dark:shadow-[-8px_0_14px_-6px_rgba(0,0,0,0.6)]",
                            actionLayout === "inline" ? "w-[112px] min-w-[112px] text-center" : "w-[88px] min-w-[88px] max-w-[88px] text-right"
                          )}
                        >
                          {actionLayout === "inline" ? (
                            <div className="inline-flex items-center justify-center gap-1">
                              {actions
                                .filter((a) => (a.hidden ? !a.hidden(row) : true))
                                .map((a, aIdx) => {
                                  const actionLabel = typeof a.label === "function" ? a.label(row) : a.label;
                                  const actionIcon = typeof a.icon === "function" ? (a.icon as any)(row) : a.icon;
                                  const viewOnlyLocked =
                                    isViewOnly &&
                                    !a.allowInViewOnly &&
                                    (a.variant === "danger" || Boolean((a as any).danger) || isMutatingActionNode(actionLabel));
                                  const isDisabled = (a.disabled ? a.disabled(row) : false) || viewOnlyLocked;
                                  return (
                                    <button
                                      key={aIdx}
                                      type="button"
                                      disabled={isDisabled}
                                      onMouseDown={(e) => e.preventDefault()}
                                      onClick={(e) => {
                                        e.stopPropagation();
                                        if (!isDisabled) a.onClick(row);
                                      }}
                                      title={viewOnlyLocked ? "View-Only Mode: Select an issuing office to edit or delete" : actionLabel}
                                      aria-label={actionLabel}
                                      className={cn(
                                        "p-1.5 rounded-lg transition-colors inline-flex items-center justify-center",
                                        isDisabled
                                          ? "opacity-35 grayscale cursor-not-allowed text-slate-400 pointer-events-none"
                                          : "cursor-pointer text-slate-600 hover:text-slate-900 hover:bg-slate-100"
                                      )}
                                    >
                                      {actionIcon}
                                    </button>
                                  );
                                })}
                            </div>
                          ) : (
                            <DropdownMenu
                              align="right"
                              trigger={
                                <button
                                  type="button"
                                  className="p-1 rounded-lg text-black hover:text-black hover:bg-slate-100 dark:text-slate-400 dark:hover:text-slate-200 dark:hover:bg-[#202028] transition-colors cursor-pointer"
                                  title="Actions"
                                  aria-label="Row actions"
                                >
                                  <MoreVertical className="w-4 h-4" />
                                </button>
                              }
                              items={actions
                                .filter((a) => (a.hidden ? !a.hidden(row) : true))
                                .map((a) => {
                                  const actionLabel = typeof a.label === "function" ? a.label(row) : a.label;
                                  const actionIcon = typeof a.icon === "function" ? (a.icon as any)(row) : a.icon;
                                  const viewOnlyLocked =
                                    isViewOnly &&
                                    !a.allowInViewOnly &&
                                    (a.variant === "danger" || Boolean((a as any).danger) || isMutatingActionNode(actionLabel));
                                  return {
                                    label: actionLabel,
                                    icon: actionIcon,
                                    disabled: (a.disabled ? a.disabled(row) : false) || viewOnlyLocked,
                                    variant: a.variant === "danger" || (a as any).danger ? "danger" : "default",
                                    onClick: () => a.onClick(row),
                                  };
                                })}
                            />
                          )}
                        </td>
                      )}
                    </tr>
                  );
                })}
            </tbody>
            {!isLoading && !isError && tableFooter?.(activeColumns.map(col => col._stableKey))}
          </table>
        </div>

        {/* Numbered Pagination */}
        {!isLoading && !isError && totalItems > 0 && (
          <div className="px-3.5 sm:px-4 py-3 border-t border-slate-100 dark:border-[#26262D] bg-white dark:bg-[#17171B] rounded-b-2xl flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-black dark:text-[#898991] print:hidden">
            {/* Range info */}
            <div className="text-center sm:text-left">
              Showing{" "}
              <span className="font-semibold text-slate-900 dark:text-white tabular-nums">
                {(validPage - 1) * pageSize + 1}
              </span>{" "}
              to{" "}
              <span className="font-semibold text-slate-900 dark:text-white tabular-nums">
                {Math.min(validPage * pageSize, totalItems)}
              </span>{" "}
              of{" "}
              <span className="font-semibold text-slate-900 dark:text-white tabular-nums">
                {totalItems}
              </span>{" "}
              records
            </div>

            {/* Page Buttons & Page Size */}
            <div className="flex items-center justify-between sm:justify-end gap-2 sm:gap-3 w-full sm:w-auto">
              {/* Page size selector */}
              <div className="flex items-center gap-1.5 shrink-0">
                <span className="hidden xs:inline">Rows:</span>
                <select
                  aria-label="Rows per page"
                  value={pageSize}
                  onChange={(e) => {
                    setPageSize(Number(e.target.value));
                    setCurrentPage(1);
                  }}
                  className="h-8 px-2 border border-slate-200 dark:border-[#303036] rounded-lg bg-white dark:bg-[#101013] text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-indigo-500 shadow-2xs cursor-pointer"
                >
                  {pageSizeOptions.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>

              {/* Mobile Compact Page Indicator (< sm) */}
              <div className="sm:hidden text-xs tabular-nums text-slate-600 dark:text-slate-400 font-semibold px-2">
                {validPage} / {totalPages}
              </div>

              {/* Numbered Buttons (Hidden on mobile < sm, visible on desktop >= sm) */}
              <div className="hidden sm:flex items-center gap-1">
                <button
                  type="button"
                  disabled={validPage <= 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  className="p-1 rounded-lg border border-slate-200 dark:border-[#303036] text-slate-500 hover:text-slate-800 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
                  aria-label="Previous page"
                >
                  <ChevronLeft className="w-3.5 h-3.5" />
                </button>

                {paginationButtons.map((btn, idx) => {
                  if (btn === "...") {
                    return (
                      <span key={`dots-${idx}`} className="px-1.5 text-slate-400">
                        ...
                      </span>
                    );
                  }
                  const isCurrent = btn === validPage;
                  return (
                    <button
                      key={`page-${btn}`}
                      type="button"
                      onClick={() => setCurrentPage(Number(btn))}
                      className={cn(
                        "min-w-[28px] h-7 px-2 rounded-lg text-xs font-semibold transition-all cursor-pointer tabular-nums",
                        isCurrent
                          ? "bg-gradient-to-b from-indigo-500 to-indigo-600 text-white shadow-xs border border-indigo-700/30 font-semibold"
                          : "border border-slate-200 dark:border-[#303036] text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-[#202026] hover:text-slate-900"
                      )}
                    >
                      {btn}
                    </button>
                  );
                })}

                <button
                  type="button"
                  disabled={validPage >= totalPages}
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  className="p-1 rounded-lg border border-slate-200 dark:border-[#303036] text-slate-500 hover:text-slate-800 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
                  aria-label="Next page"
                >
                  <ChevronRight className="w-3.5 h-3.5" />
                </button>
              </div>

              {/* Mobile Prev / Next Buttons (< sm) */}
              <div className="flex sm:hidden items-center gap-1">
                <button
                  type="button"
                  disabled={validPage <= 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  className="p-1.5 rounded-lg border border-slate-200 dark:border-[#303036] text-slate-500 hover:text-slate-800 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
                  aria-label="Previous page"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  disabled={validPage >= totalPages}
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  className="p-1.5 rounded-lg border border-slate-200 dark:border-[#303036] text-slate-500 hover:text-slate-800 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
                  aria-label="Next page"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
