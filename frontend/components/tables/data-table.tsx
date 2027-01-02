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
import { Skeleton } from "@/components/ui/skeleton";
import { DropdownMenu } from "@/components/ui/dropdown-menu";
import { DataState, DataStateKind } from "@/components/ui/data-state";
import { TableSkeleton } from "@/components/panther-table/TableSkeleton";
import { EmptyState } from "@/components/panther-table/EmptyState";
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

  const cellPaddingClass = density === "comfortable" ? "py-[14px] px-2.5 xl:px-3 2xl:px-5" : "py-[10px] px-2 xl:px-2.5 2xl:px-4";
  const checkboxPaddingClass = density === "comfortable" ? "py-[15px] px-3" : "py-[10px] px-3";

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

  const totalRenderedCols = activeColumns.length + (selectable ? 1 : 0) + (actions.length > 0 ? 1 : 0);

  return (
    <div className="pt-table-root space-y-4">
      {/* Contextual Bulk Action Bar OR Standard Search & Density Bar */}
      {selectedIds.size > 0 ? (
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-[var(--pt-row-hover)] border border-[var(--pt-blue)]/30 px-4 py-2.5 rounded-[var(--pt-radius-card)] transition-all duration-150 animate-in fade-in shadow-sm">
          <div className="flex items-center gap-3">
            <span className="text-[13px] font-bold text-[var(--pt-blue)] pt-tabular">
              {selectedIds.size} {selectedIds.size === 1 ? "record" : "records"} selected
            </span>
            <button
              type="button"
              onClick={clearSelection}
              className="text-xs font-semibold text-[var(--pt-muted)] hover:text-[var(--pt-text)] underline transition-colors cursor-pointer"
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
        (searchable || toolbarExtra || enableColumnToggle) && (
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5 sm:gap-3 bg-[var(--pt-card)] p-3 rounded-[var(--pt-radius-card)] border border-[var(--pt-border)] shadow-sm print:hidden">
            {/* Search Input */}
            {searchable && (
              <div className="relative w-full sm:max-w-md flex-1">
                <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--pt-faint)] pointer-events-none" />
                <input
                  type="text"
                  value={searchTerm}
                  onChange={(e) => {
                    setSearchTerm(e.target.value);
                    setCurrentPage(1);
                  }}
                  placeholder={searchPlaceholder}
                  aria-label={searchPlaceholder}
                  className="pt-focus-ring w-full h-[44px] pl-10 pr-8 text-[13.5px] font-medium rounded-[var(--pt-radius-control)] border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text)] placeholder:text-[var(--pt-faint)] focus:border-[var(--pt-blue)] transition-all"
                />
                {searchTerm && (
                  <button
                    type="button"
                    onClick={() => setSearchTerm("")}
                    aria-label="Clear search"
                    className="pt-focus-ring absolute right-2.5 top-1/2 -translate-y-1/2 p-1 rounded-md text-[var(--pt-faint)] hover:text-[var(--pt-text)] transition-colors cursor-pointer"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            )}

            {/* Right Tools: Extra Controls + Columns Toggle + Density Toggle */}
            <div className="flex flex-wrap items-center gap-2 justify-between sm:justify-end shrink-0 w-full sm:w-auto sm:ml-auto">
              {toolbarExtra}

              {/* Columns Visibility Dropdown */}
              {enableColumnToggle && (
                <div className="relative" ref={colMenuRef}>
                  <button
                    type="button"
                    onClick={() => setIsColMenuOpen(!isColMenuOpen)}
                    aria-expanded={isColMenuOpen}
                    aria-haspopup="menu"
                    className="pt-focus-ring flex items-center gap-1.5 h-[40px] px-3.5 text-[13px] font-bold text-[var(--pt-text-2)] bg-[var(--pt-row-alt)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-text)] border border-[var(--pt-border)] rounded-[12px] transition-all cursor-pointer"
                  >
                    <SlidersHorizontal className="w-3.5 h-3.5 text-[var(--pt-blue)]" />
                    <span>Columns</span>
                    <ChevronDown className="w-3 h-3 text-[var(--pt-muted)]" />
                  </button>

                  {isColMenuOpen && (
                    <div className="absolute right-0 mt-1.5 w-64 max-w-[calc(100vw-2rem)] bg-[var(--pt-card)] border border-[var(--pt-border)] rounded-[16px] shadow-xl p-3 z-50 text-xs animate-in fade-in zoom-in-95 duration-100">
                      <div className="flex items-center justify-between pb-2 mb-2 border-b border-[var(--pt-border)] font-bold text-[var(--pt-text)]">
                        <span>Columns Visibility</span>
                        <div className="flex items-center gap-2 text-[11px]">
                          <button
                            type="button"
                            onClick={handleSelectAllColumns}
                            className="text-[var(--pt-blue)] hover:underline cursor-pointer"
                          >
                            All
                          </button>
                          <span className="text-[var(--pt-faint)]">·</span>
                          <button
                            type="button"
                            onClick={handleResetColumns}
                            className="text-[var(--pt-muted)] hover:underline cursor-pointer"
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
                              className="flex items-center gap-2 px-2 py-1 hover:bg-[var(--pt-row-hover)] rounded-md cursor-pointer text-[var(--pt-text-2)] transition-colors"
                            >
                              <input
                                type="checkbox"
                                checked={visibleColumns[colKey] !== false}
                                onChange={() => toggleColumn(colKey)}
                                className="rounded border-[var(--pt-border)] text-[var(--pt-blue)] focus:ring-[var(--pt-blue)] w-3.5 h-3.5 cursor-pointer accent-[#2563EB]"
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

              {/* Density Toggle */}
              <button
                type="button"
                onClick={() => setDensity(density === "comfortable" ? "compact" : "comfortable")}
                className="pt-focus-ring flex items-center gap-1.5 h-[40px] px-3.5 text-[13px] font-bold text-[var(--pt-text-2)] bg-[var(--pt-row-alt)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-text)] border border-[var(--pt-border)] rounded-[12px] transition-all cursor-pointer"
                title={`Current: ${density}. Click to switch.`}
                aria-label={`Table density: ${density}. Activate to switch.`}
              >
                <SlidersHorizontal className="w-3.5 h-3.5 text-[var(--pt-muted)]" />
                <span className="hidden sm:inline capitalize">{density}</span>
              </button>
            </div>
          </div>
        )
      )}

      {/* Main Table Card */}
      <div className="rounded-[var(--pt-radius-card)] border border-[var(--pt-border)] bg-[var(--pt-card)] shadow-[var(--pt-shadow-card)] overflow-hidden">
        {/* Horizontal Column Slider (Rendered only when table has rows and columns overflow) */}
        {enableColumnSlider && canScrollHorizontally && !isLoading && !isError && paginatedData.length > 0 && (
          <div className="hidden lg:flex px-5 py-2.5 bg-[var(--pt-row-alt)] border-b border-[var(--pt-border)] flex-wrap items-center justify-between gap-3 text-xs text-[var(--pt-muted)] print:hidden">
            <div className="flex items-center gap-2">
              <span className="text-[11px] font-extrabold text-[var(--pt-text)] flex items-center gap-1.5 uppercase tracking-wider">
                <SlidersHorizontal className="w-3.5 h-3.5 text-[var(--pt-blue)]" />
                <span>Columns Slider</span>
              </span>
              <span className="text-[11px] text-[var(--pt-muted)] hidden sm:inline">
                (Slide horizontally to view all columns)
              </span>
            </div>

            <div className="flex items-center gap-2.5">
              <button
                type="button"
                onClick={() => handleScrollBy(-240)}
                disabled={scrollPosition <= 0}
                aria-label="Slide Left"
                className="pt-focus-ring w-7 h-7 rounded-lg bg-[var(--pt-card)] hover:border-[var(--pt-blue)] border border-[var(--pt-border)] text-[var(--pt-text-2)] disabled:opacity-30 disabled:cursor-not-allowed flex items-center justify-center transition-colors cursor-pointer"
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
                  aria-label="Scroll table horizontally"
                  className="w-28 sm:w-56 md:w-64 h-2 bg-[var(--pt-border)] rounded-lg appearance-none cursor-pointer accent-[#2563EB] transition-all"
                />
              </div>

              <button
                type="button"
                onClick={() => handleScrollBy(240)}
                disabled={scrollPosition >= maxScrollLeft - 2}
                aria-label="Slide Right"
                className="pt-focus-ring w-7 h-7 rounded-lg bg-[var(--pt-card)] hover:border-[var(--pt-blue)] border border-[var(--pt-border)] text-[var(--pt-text-2)] disabled:opacity-30 disabled:cursor-not-allowed flex items-center justify-center transition-colors cursor-pointer"
              >
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}

        {/* Mobile Stacked Card View (<1024px) */}
        <div className="lg:hidden print:hidden">
          {isLoading && (
            <div className="p-4 space-y-3">
              {Array.from({ length: 4 }).map((_, i) => (
                <div
                  key={i}
                  className="p-4 rounded-2xl border border-[var(--pt-border)] bg-[var(--pt-row-alt)] space-y-2.5"
                >
                  <div className="pt-skeleton h-4 w-32" />
                  <div className="pt-skeleton h-4 w-48" />
                  <div className="pt-skeleton h-3 w-full" />
                </div>
              ))}
            </div>
          )}

          {!isLoading && isError && (
            <EmptyState
              kind="error"
              title="Unable to load records"
              description={errorMessage || "The records could not be loaded. Check your connection and try again."}
              action={onRetry ? { label: "Retry", onClick: onRetry } : undefined}
            />
          )}

          {!isLoading && !isError && paginatedData.length === 0 && (
            <EmptyState
              kind={searchTerm.trim() || hasActiveFilters ? "filtered" : "empty"}
              title={searchTerm.trim() || hasActiveFilters ? "No matching records" : emptyMessage}
              description={
                searchTerm.trim()
                  ? `No records match “${searchTerm.trim()}”.`
                  : hasActiveFilters
                  ? "No records match the current search or filters."
                  : emptySubtext || "Records will appear here once created."
              }
              action={
                searchTerm.trim() || hasActiveFilters
                  ? {
                      label: searchTerm.trim() && !hasActiveFilters ? "Clear search" : "Clear filters",
                      onClick: () => {
                        if (searchTerm.trim()) setSearchTerm("");
                        onResetFilters?.();
                      },
                    }
                  : emptyAction
              }
            />
          )}

          {!isLoading && !isError && paginatedData.length > 0 && (
            <div className="divide-y divide-[var(--pt-row-border)]">
              {paginatedData.map((row, rIndex) => {
                const rowId = resolveRowId(row, rIndex);
                const firstCol = activeColumns[0];
                const firstKey = firstCol
                  ? (firstCol._stableKey || firstCol.key || firstCol.id || "col-0") as string
                  : "col-0";
                return (
                  <div
                    key={rowId}
                    className={cn(
                      "p-4 space-y-3 transition-colors",
                      rIndex % 2 === 1 ? "bg-[var(--pt-row-alt)]" : "bg-[var(--pt-card)]"
                    )}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0 flex-1 text-[14.5px] font-bold text-[var(--pt-text)]">
                        {firstCol
                          ? firstCol.cell
                            ? firstCol.cell(row, rIndex)
                            : firstCol.render
                            ? firstCol.render(row, rIndex)
                            : (row[firstKey] ?? "—")
                          : "—"}
                      </div>
                      {actions.length > 0 && (
                        <div className="shrink-0">
                          <DropdownMenu
                            align="right"
                            trigger={
                              <button
                                type="button"
                                className="pt-focus-ring w-9 h-9 inline-flex items-center justify-center rounded-[10px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-muted)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-blue)] transition-colors cursor-pointer"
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
                        </div>
                      )}
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                      {activeColumns.slice(1).map((col, cIdx) => {
                        const key = (col._stableKey || col.key || col.id || `m-${cIdx}`) as string;
                        return (
                          <div key={key} className="min-w-0">
                            <div className="text-[10.5px] font-extrabold uppercase tracking-[0.12em] text-[var(--pt-faint)] mb-0.5">
                              {col.header || col.label}
                            </div>
                            <div className="text-[13.5px] font-medium text-[var(--pt-text)]">
                              {col.cell
                                ? col.cell(row, rIndex)
                                : col.render
                                ? col.render(row, rIndex)
                                : (row[key] ?? "—")}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Desktop Table View (>=1024px, or always on print) */}
        <div className="hidden lg:block print:block relative">
          <div
            ref={tableContainerRef}
            tabIndex={0}
            aria-label="Scrollable table region"
            style={{
              scrollPaddingLeft: hasLeftStickyCol ? (selectable ? "196px" : "152px") : undefined,
              scrollPaddingRight: hasStickyActions ? (actionLayout === "inline" ? "118px" : "92px") : undefined,
            }}
            className={cn(
              "pt-focus-ring overflow-x-auto [webkit-overflow-scrolling:touch] print:overflow-visible",
              !isLoading && !isError && paginatedData.length > 0 ? "show-scrollbar" : "no-scrollbar"
            )}
          >
            <table className={cn("w-full text-left border-separate border-spacing-0", tableClassName)}>
              {/* Sticky Navy Gradient Header */}
              <thead className="sticky top-0 z-30 pt-header-gradient">
                <tr>
                  {/* Select All Checkbox Column */}
                  {selectable && (
                    <th
                      className={cn(
                        "w-[44px] min-w-[44px] max-w-[44px] px-2 text-center print:hidden",
                        hasLeftStickyCol && "pt-sticky-th-left",
                        checkboxPaddingClass
                      )}
                    >
                      <input
                        type="checkbox"
                        checked={allCurrentPageSelected}
                        onChange={toggleSelectAll}
                        className="rounded border-white/30 bg-white/10 text-[var(--pt-blue)] focus:ring-[var(--pt-blue)] cursor-pointer accent-[#2563EB]"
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
                          minWidth: isActionsCol ? (col.minWidth || "64px") : (col.minWidth || col.width),
                          maxWidth: col.maxWidth,
                          left: isStickyLeft ? (selectable ? "44px" : "0px") : undefined,
                        }}
                        className={cn(
                          "h-[56px] text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)] select-none whitespace-normal 2xl:whitespace-nowrap leading-tight transition-colors",
                          cellPaddingClass,
                          responsiveHideClass,
                          col.align === "right" || col.isNumeric ? "text-right" : "",
                          col.align === "center" ? "text-center" : "",
                          col.sortable ? "cursor-pointer hover:text-white" : "",
                          isStickyLeft && "pt-sticky-th-left",
                          isStickyLeft && canScrollHorizontally && scrollPosition > 2 && "shadow-[4px_0_12px_-4px_rgba(0,0,0,0.45)]",
                          isActionsCol && "pt-sticky-th-right",
                          isActionsCol && canScrollHorizontally && "shadow-[-6px_0_14px_-6px_rgba(0,0,0,0.45)]"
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
                            <span className="shrink-0 w-3.5 inline-flex items-center justify-center">
                              {isSorted && sortDirection === "asc" && (
                                <ChevronUp className="w-3.5 h-3.5 text-[var(--pt-sky)]" />
                              )}
                              {isSorted && sortDirection === "desc" && (
                                <ChevronDown className="w-3.5 h-3.5 text-[var(--pt-sky)]" />
                              )}
                              {!isSorted && <ChevronsUpDown className="w-3.5 h-3.5 opacity-50" />}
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
                      aria-label="Actions"
                      className={cn(
                        "h-[56px] text-[11.5px] font-extrabold uppercase tracking-[0.14em] text-[var(--pt-header-label)] pt-sticky-th-right print:hidden",
                        canScrollHorizontally && "shadow-[-6px_0_14px_-6px_rgba(0,0,0,0.45)]",
                        cellPaddingClass,
                        actionLayout === "inline" ? "w-[112px] min-w-[112px] text-center" : "w-[64px] min-w-[64px] text-right"
                      )}
                    />
                  )}
                </tr>
                <tr>
                  <td colSpan={totalRenderedCols} className="p-0">
                    <div className="pt-header-accent-line w-full" />
                  </td>
                </tr>
              </thead>

              {/* Table Body */}
              <tbody>
                {/* 1. Loading Skeleton State */}
                {isLoading && (
                  <TableSkeleton
                    columns={activeColumns.length}
                    rows={5}
                    showActions={actions.length > 0}
                    showCheckbox={selectable}
                  />
                )}

                {/* 2. Error State */}
                {!isLoading && isError && (
                  <tr>
                    <td colSpan={totalRenderedCols} className="p-0">
                      <EmptyState
                        kind="error"
                        title="Unable to load records"
                        description={errorMessage || "The records could not be loaded. Check your connection and try again."}
                        action={onRetry ? { label: "Retry", onClick: onRetry } : undefined}
                      />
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
                      <td colSpan={totalRenderedCols} className="p-0">
                        {isFilteredNoMatch ? (
                          <EmptyState
                            kind="filtered"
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
                          <div className="py-10 px-6 flex justify-center">{emptyState}</div>
                        ) : (
                          <EmptyState
                            kind="empty"
                            title={emptyMessage}
                            description={emptySubtext || "Records will appear here after they are created."}
                            action={emptyAction}
                          />
                        )}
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
                          "pt-tr group transition-colors",
                          isSelected
                            ? "bg-[var(--pt-row-hover)]"
                            : rIndex % 2 === 1
                            ? "bg-[var(--pt-row-alt)]"
                            : "bg-[var(--pt-card)]"
                        )}
                      >
                        {/* Checkbox Column */}
                        {selectable && (
                          <td
                            className={cn(
                              "w-[44px] min-w-[44px] max-w-[44px] px-2 text-center border-b border-[var(--pt-row-border)] align-middle print:hidden",
                              hasLeftStickyCol && "pt-sticky-left",
                              checkboxPaddingClass
                            )}
                          >
                            <input
                              type="checkbox"
                              checked={isSelected}
                              onChange={() => toggleSelectRow(rowId)}
                              className="rounded border-[var(--pt-border)] text-[var(--pt-blue)] focus:ring-[var(--pt-blue)] cursor-pointer accent-[#2563EB]"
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
                                minWidth: isActionsCol ? (col.minWidth || "64px") : (col.minWidth || col.width),
                                maxWidth: col.maxWidth,
                                left: isStickyLeft ? (selectable ? "44px" : "0px") : undefined,
                              }}
                              className={cn(
                                "text-[13.5px] text-[var(--pt-text)] font-medium border-b border-[var(--pt-row-border)] align-middle",
                                cellPaddingClass,
                                responsiveHideClass,
                                col.nowrap && "whitespace-nowrap",
                                col.align === "right" || col.isNumeric ? "text-right pt-tabular" : "",
                                col.align === "center" ? "text-center" : "",
                                !isStickyLeft && !isActionsCol && "relative z-0",
                                isStickyLeft && "pt-sticky-left",
                                isStickyLeft && canScrollHorizontally && scrollPosition > 2 && "shadow-[4px_0_12px_-4px_rgba(15,30,56,0.14)]",
                                isActionsCol && "pt-sticky-right",
                                isActionsCol && canScrollHorizontally && "shadow-[-6px_0_14px_-6px_rgba(15,30,56,0.14)]"
                              )}
                            >
                              {col.cell ? col.cell(row, rIndex) : col.render ? col.render(row, rIndex) : (row[colKey] ?? "—")}
                            </td>
                          );
                        })}

                        {/* Row Actions: Kebab Menu or Inline Icons */}
                        {actions.length > 0 && (
                          <td
                            className={cn(
                              cellPaddingClass,
                              "border-b border-[var(--pt-row-border)] align-middle pt-sticky-right print:hidden",
                              canScrollHorizontally && "shadow-[-6px_0_14px_-6px_rgba(15,30,56,0.14)]",
                              actionLayout === "inline" ? "w-[112px] min-w-[112px] text-center" : "w-[64px] min-w-[64px] text-right"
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
                                          "pt-focus-ring w-8 h-8 rounded-[9px] border border-[var(--pt-border)] bg-[var(--pt-card)] transition-colors inline-flex items-center justify-center",
                                          isDisabled
                                            ? "opacity-35 grayscale cursor-not-allowed text-[var(--pt-faint)] pointer-events-none"
                                            : "cursor-pointer text-[var(--pt-muted)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-blue)]"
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
                                    className="pt-focus-ring w-9 h-9 inline-flex items-center justify-center rounded-[10px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-muted)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-blue)] transition-colors cursor-pointer"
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
          {canScrollHorizontally && scrollPosition < maxScrollLeft - 2 && !isLoading && !isError && paginatedData.length > 0 && (
            <div
              className="pointer-events-none absolute top-[59px] bottom-0 right-0 w-8 bg-gradient-to-l from-black/5 to-transparent"
              aria-hidden="true"
            />
          )}
        </div>

        {/* Locked Footer & Pagination */}
        {!isLoading && !isError && totalItems > 0 && (
          <div className="px-5 sm:px-[26px] py-4 border-t border-[var(--pt-row-border)] bg-[var(--pt-card)] flex flex-col sm:flex-row items-center justify-between gap-3 text-[13.5px] text-[var(--pt-muted)] print:hidden">
            {/* Range info */}
            <div className="text-center sm:text-left pt-tabular">
              Showing{" "}
              <span className="font-extrabold text-[var(--pt-text)]">
                {(validPage - 1) * pageSize + 1}–{Math.min(validPage * pageSize, totalItems)}
              </span>{" "}
              of{" "}
              <span className="font-extrabold text-[var(--pt-text)]">
                {totalItems}
              </span>{" "}
              records
            </div>

            {/* Page Buttons & Page Size */}
            <div className="flex items-center justify-between sm:justify-end gap-2.5 w-full sm:w-auto">
              {/* Page size selector */}
              <div className="flex items-center gap-1.5 shrink-0">
                <span className="hidden xs:inline text-[13px]">Rows:</span>
                <select
                  aria-label="Rows per page"
                  value={pageSize}
                  onChange={(e) => {
                    setPageSize(Number(e.target.value));
                    setCurrentPage(1);
                  }}
                  className="pt-focus-ring h-[38px] px-2.5 border border-[var(--pt-border)] rounded-[11px] bg-[var(--pt-card)] text-[13px] font-bold text-[var(--pt-text)] cursor-pointer pt-tabular"
                >
                  {pageSizeOptions.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>

              {/* Mobile Compact Page Indicator (< sm) */}
              <div className="sm:hidden text-[13px] pt-tabular text-[var(--pt-text-2)] font-bold px-2">
                {validPage} / {totalPages}
              </div>

              {/* Numbered Buttons (38px squares radius 11, active navy fill) */}
              <div className="hidden sm:flex items-center gap-1.5">
                <button
                  type="button"
                  disabled={validPage <= 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  className="pt-focus-ring w-[38px] h-[38px] inline-flex items-center justify-center rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
                  aria-label="Previous page"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>

                {paginationButtons.map((btn, idx) => {
                  if (btn === "...") {
                    return (
                      <span key={`dots-${idx}`} className="px-1.5 text-[var(--pt-faint)]">
                        …
                      </span>
                    );
                  }
                  const isCurrent = btn === validPage;
                  return (
                    <button
                      key={`page-${btn}`}
                      type="button"
                      onClick={() => setCurrentPage(Number(btn))}
                      aria-current={isCurrent ? "page" : undefined}
                      className={cn(
                        "pt-focus-ring w-[38px] h-[38px] inline-flex items-center justify-center rounded-[11px] text-[13.5px] font-bold transition-all cursor-pointer pt-tabular",
                        isCurrent
                          ? "bg-[var(--pt-tab-active-bg)] text-white shadow-sm"
                          : "border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)]"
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
                  className="pt-focus-ring w-[38px] h-[38px] inline-flex items-center justify-center rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
                  aria-label="Next page"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>

              {/* Mobile Prev / Next Buttons (< sm) */}
              <div className="flex sm:hidden items-center gap-1.5">
                <button
                  type="button"
                  disabled={validPage <= 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  className="pt-focus-ring w-[38px] h-[38px] inline-flex items-center justify-center rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] disabled:opacity-40 disabled:pointer-events-none cursor-pointer"
                  aria-label="Previous page"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  disabled={validPage >= totalPages}
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  className="pt-focus-ring w-[38px] h-[38px] inline-flex items-center justify-center rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] disabled:opacity-40 disabled:pointer-events-none cursor-pointer"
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
