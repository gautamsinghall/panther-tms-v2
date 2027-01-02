"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ChevronDown, ChevronUp, ChevronsUpDown } from "lucide-react";
import { cn } from "@/lib/utils";
import { ColumnDef, RowAction, SortDirection, TableDensity } from "@/types/table";
import { TableSkeleton } from "./TableSkeleton";
import { EmptyState } from "./EmptyState";
import { TableFooter } from "./TableFooter";
import { RowActionsMenu } from "./RowActionsMenu";

export interface PtColumnDef<T> extends ColumnDef<T> {
  /** Optional mobile card slot role */
  mobileRole?: "identity" | "status" | "primary" | "route" | "meta" | "actions" | "detail";
}

export interface TableShellProps<T> {
  columns: PtColumnDef<T>[];
  data: T[];
  actions?: RowAction<T>[];
  getRowId?: (row: T, index: number) => string | number;
  onRowClick?: (row: T) => void;
  selectable?: boolean;
  selectedIds?: Set<string | number>;
  onSelectionChange?: (next: Set<string | number>) => void;
  isLoading?: boolean;
  isError?: boolean;
  errorMessage?: string | null;
  onRetry?: () => void;
  hasActiveFilters?: boolean;
  onResetFilters?: () => void;
  emptyTitle?: string;
  emptyDescription?: string;
  emptyAction?: { label: string; onClick: () => void };
  sectionBar?: React.ReactNode;
  /** Optional accounting subtotal & double-rule grand total rows rendered inside <tfoot> */
  accountingTotals?: React.ReactNode;
  /** Optional mobile card renderer override; default derives from column mobileRoles */
  renderMobileCard?: (row: T, index: number) => React.ReactNode;
  /** Pagination props (if external pagination is not used, TableShell paginates automatically) */
  pageSize?: number;
  initialPageSize?: number;
  pageSizeOptions?: number[];
  currentPage?: number;
  onPageChange?: (page: number) => void;
  onPageSizeChange?: (size: number) => void;
  totalItemsOverride?: number;
  pageTotalChip?: string | null;
  density?: TableDensity;
  showLegend?: boolean;
  legendRightText?: string;
  sortKey?: string | null;
  sortDirection?: SortDirection;
  onSortChange?: (key: string | null, dir: SortDirection) => void;
  tableLayoutFixed?: boolean;
  minTableWidth?: string;
  className?: string;
}

/**
 * Locked Panther Table System v1 Shell:
 * - Card: white (--pt-card), 22px radius, 1px border, shadow-card, overflow hidden
 * - Sticky 56px navy header + 3px blue->sky->amber gradient line
 * - No vertical grid lines; alternating --pt-row-alt; hover 4px blue left bar
 * - Opaque sticky first & actions columns that reserve space (never overlap)
 * - Focusable horizontal scroll with native scrollbar + right-edge fade
 * - Responsive <1024px stacked card transform keeping full hierarchy
 */
export function TableShell<T extends Record<string, any>>({
  columns,
  data,
  actions = [],
  getRowId,
  onRowClick,
  selectable = false,
  selectedIds,
  onSelectionChange,
  isLoading = false,
  isError = false,
  errorMessage,
  onRetry,
  hasActiveFilters = false,
  onResetFilters,
  emptyTitle = "No records found",
  emptyDescription = "Records will appear here once created.",
  emptyAction,
  sectionBar,
  accountingTotals,
  renderMobileCard,
  pageSize: controlledPageSize,
  initialPageSize = 10,
  pageSizeOptions = [10, 25, 50, 100],
  currentPage: controlledPage,
  onPageChange,
  onPageSizeChange,
  totalItemsOverride,
  pageTotalChip,
  density = "comfortable",
  showLegend = true,
  legendRightText = "Panther Table System v1 · same design for every module",
  sortKey: controlledSortKey,
  sortDirection: controlledSortDir,
  onSortChange,
  tableLayoutFixed = false,
  minTableWidth,
  className,
}: TableShellProps<T>) {
  const [internalPage, setInternalPage] = useState(1);
  const [internalPageSize, setInternalPageSize] = useState(initialPageSize);
  const [internalSortKey, setInternalSortKey] = useState<string | null>(null);
  const [internalSortDir, setInternalSortDir] = useState<SortDirection>(null);

  const pageSize = controlledPageSize ?? internalPageSize;
  const currentPage = controlledPage ?? internalPage;
  const sortKey = controlledSortKey !== undefined ? controlledSortKey : internalSortKey;
  const sortDir = controlledSortDir !== undefined ? controlledSortDir : internalSortDir;

  const setPage = (p: number) => {
    if (onPageChange) onPageChange(p);
    else setInternalPage(p);
  };

  const setPageSize = (s: number) => {
    if (onPageSizeChange) onPageSizeChange(s);
    else setInternalPageSize(s);
    setPage(1);
  };

  const handleSort = (key: string) => {
    let nextKey: string | null = key;
    let nextDir: SortDirection = "asc";
    if (sortKey === key) {
      if (sortDir === "asc") nextDir = "desc";
      else if (sortDir === "desc") {
        nextKey = null;
        nextDir = null;
      }
    }
    if (onSortChange) {
      onSortChange(nextKey, nextDir);
    } else {
      setInternalSortKey(nextKey);
      setInternalSortDir(nextDir);
    }
  };

  const sortedData = useMemo(() => {
    if (onSortChange || !sortKey || !sortDir) return data;
    return [...data].sort((a, b) => {
      const av = a[sortKey];
      const bv = b[sortKey];
      if (av === bv) return 0;
      if (av === null || av === undefined) return 1;
      if (bv === null || bv === undefined) return -1;
      const cmp =
        typeof av === "number" && typeof bv === "number"
          ? av - bv
          : String(av).localeCompare(String(bv), undefined, { numeric: true, sensitivity: "base" });
      return sortDir === "asc" ? cmp : -cmp;
    });
  }, [data, sortKey, sortDir, onSortChange]);

  const totalItems = totalItemsOverride ?? sortedData.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
  const validPage = Math.min(Math.max(1, currentPage), totalPages);

  const pagedData = useMemo(() => {
    if (totalItemsOverride !== undefined) return sortedData;
    const start = (validPage - 1) * pageSize;
    return sortedData.slice(start, start + pageSize);
  }, [sortedData, validPage, pageSize, totalItemsOverride]);

  // Horizontal overflow detection for right-edge fade + sticky column space reservation
  const scrollRef = useRef<HTMLDivElement>(null);
  const [overflowRight, setOverflowRight] = useState(false);
  const [overflowLeft, setOverflowLeft] = useState(false);

  const updateScrollIndicators = useCallback(() => {
    const el = scrollRef.current;
    if (!el) return;
    setOverflowLeft(el.scrollLeft > 4);
    setOverflowRight(el.scrollLeft + el.clientWidth < el.scrollWidth - 4);
  }, []);

  useEffect(() => {
    updateScrollIndicators();
    const el = scrollRef.current;
    if (!el) return;
    const onScroll = () => updateScrollIndicators();
    el.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", updateScrollIndicators);
    let ro: ResizeObserver | null = null;
    if (typeof ResizeObserver !== "undefined") {
      ro = new ResizeObserver(updateScrollIndicators);
      ro.observe(el);
    }
    return () => {
      el.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", updateScrollIndicators);
      ro?.disconnect();
    };
  }, [updateScrollIndicators, pagedData.length, columns.length]);

  const resolveId = (row: T, idx: number): string | number =>
    getRowId ? getRowId(row, idx) : row.id ?? row._id ?? idx;

  const allSelected =
    selectable &&
    selectedIds &&
    pagedData.length > 0 &&
    pagedData.every((r, idx) => selectedIds.has(resolveId(r, idx)));

  const toggleAll = () => {
    if (!onSelectionChange || !selectedIds) return;
    const next = new Set(selectedIds);
    if (allSelected) {
      pagedData.forEach((r, idx) => next.delete(resolveId(r, idx)));
    } else {
      pagedData.forEach((r, idx) => next.add(resolveId(r, idx)));
    }
    onSelectionChange(next);
  };

  const toggleOne = (id: string | number) => {
    if (!onSelectionChange || !selectedIds) return;
    const next = new Set(selectedIds);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    onSelectionChange(next);
  };

  const hasActionsCol = actions.length > 0;
  const colCount = columns.length + (selectable ? 1 : 0) + (hasActionsCol ? 1 : 0);
  const cellPad = density === "compact" ? "py-[10px] px-2.5 xl:px-3 2xl:px-[24px]" : "py-[15px] px-2.5 xl:px-3 2xl:px-[26px]";

  const hasLeftSticky = columns.some((c) => c.sticky === "left");

  return (
    <div className={cn("pt-table-root space-y-3.5", className)}>
      {/* Main Card */}
      <div
        className="rounded-[22px] border border-[var(--pt-border)] bg-[var(--pt-card)] overflow-hidden"
        style={{ boxShadow: "var(--pt-shadow-card)" }}
      >
        {/* Desktop & Tablet Table View (>= 1024px) */}
        <div className="hidden lg:block relative">
          {/* Right-edge fade cue when horizontally scrollable */}
          {overflowRight && (
            <div
              aria-hidden="true"
              className="pointer-events-none absolute top-[59px] bottom-0 right-[54px] 2xl:right-[64px] w-5 z-25 bg-gradient-to-l from-black/[0.06] dark:from-black/30 to-transparent"
            />
          )}

          <div
            ref={scrollRef}
            tabIndex={0}
            aria-label="Data table scroll region"
            className="pt-focus-ring overflow-x-auto show-scrollbar focus:outline-none"
          >
            <table
              style={{ minWidth: minTableWidth }}
              className={cn(
                "w-full border-separate border-spacing-0 text-left",
                tableLayoutFixed && "table-fixed"
              )}
            >
              <thead className="sticky top-0 z-30">
                <tr className="pt-header-gradient h-[56px]">
                  {selectable && (
                    <th
                      className={cn(
                        "w-[46px] min-w-[46px] px-3 text-center pt-header-gradient",
                        hasLeftSticky && "pt-sticky-th-left left-0"
                      )}
                    >
                      <input
                        type="checkbox"
                        checked={Boolean(allSelected)}
                        onChange={toggleAll}
                        aria-label="Select all rows on page"
                        className="pt-focus-ring w-4 h-4 rounded border-[var(--pt-header-label)] accent-[var(--pt-blue)] cursor-pointer"
                      />
                    </th>
                  )}

                  {columns.map((col, idx) => {
                    const key = (col.key || col.id || `col-${idx}`) as string;
                    const label = col.header || col.label || "";
                    const isStickyLeft = col.sticky === "left";
                    const isSorted = sortKey === key;
                    const isRight = col.align === "right" || col.isNumeric;
                    const isCenter = col.align === "center";

                    return (
                      <th
                        key={key}
                        onClick={() => col.sortable && handleSort(key)}
                        style={{
                          width: col.width,
                          minWidth: col.minWidth,
                          maxWidth: col.maxWidth,
                          left: isStickyLeft ? (selectable ? "46px" : "0px") : undefined,
                        }}
                        className={cn(
                          "px-2.5 xl:px-3 2xl:px-[26px] text-[11px] 2xl:text-[11.5px] font-extrabold tracking-[0.11em] 2xl:tracking-[0.14em] uppercase text-[var(--pt-header-label)] whitespace-normal 2xl:whitespace-nowrap leading-tight select-none",
                          isRight && "text-right",
                          isCenter && "text-center",
                          col.sortable && "cursor-pointer hover:text-white transition-colors",
                          isStickyLeft && "pt-sticky-th-left",
                          isStickyLeft && overflowLeft && "shadow-[4px_0_12px_-4px_rgba(0,0,0,0.35)]"
                        )}
                      >
                        <div
                          className={cn(
                            "inline-flex items-center gap-1.5",
                            isRight && "justify-end w-full",
                            isCenter && "justify-center w-full"
                          )}
                        >
                          <span>{label}</span>
                          {col.sortable && (
                            <span className="opacity-70">
                              {isSorted && sortDir === "asc" ? (
                                <ChevronUp className="w-3.5 h-3.5 text-[var(--pt-sky)]" />
                              ) : isSorted && sortDir === "desc" ? (
                                <ChevronDown className="w-3.5 h-3.5 text-[var(--pt-sky)]" />
                              ) : (
                                <ChevronsUpDown className="w-3.5 h-3.5 opacity-50" />
                              )}
                            </span>
                          )}
                        </div>
                      </th>
                    );
                  })}

                  {hasActionsCol && (
                    <th
                      aria-label="Row actions"
                      className={cn(
                        "w-[54px] min-w-[54px] 2xl:w-[64px] 2xl:min-w-[64px] px-2.5 2xl:px-4 text-right pt-sticky-th-right print:hidden",
                        overflowRight && "shadow-[-6px_0_14px_-6px_rgba(0,0,0,0.45)]"
                      )}
                    />
                  )}
                </tr>

                {/* 3px gradient accent line under header */}
                <tr>
                  <td colSpan={colCount} className="p-0">
                    <div className="pt-header-accent-line w-full" />
                  </td>
                </tr>

                {/* Optional SectionBar inside header group */}
                {sectionBar && (
                  <tr>
                    <td colSpan={colCount} className="p-0">
                      {sectionBar}
                    </td>
                  </tr>
                )}
              </thead>

              <tbody>
                {isLoading && (
                  <TableSkeleton
                    columns={columns.length}
                    rows={6}
                    showActions={hasActionsCol}
                    showCheckbox={selectable}
                  />
                )}

                {!isLoading && isError && (
                  <tr>
                    <td colSpan={colCount} className="p-0">
                      <EmptyState
                        kind="error"
                        title="Unable to load records"
                        description={
                          errorMessage || "Something went wrong while fetching records. Please try again."
                        }
                        action={onRetry ? { label: "Retry", onClick: onRetry } : undefined}
                      />
                    </td>
                  </tr>
                )}

                {!isLoading && !isError && pagedData.length === 0 && (
                  <tr>
                    <td colSpan={colCount} className="p-0">
                      {hasActiveFilters ? (
                        <EmptyState
                          kind="filtered"
                          title="No matching records"
                          description="No records match your current search or tab filter."
                          action={
                            onResetFilters
                              ? { label: "Clear filters", onClick: onResetFilters }
                              : undefined
                          }
                        />
                      ) : (
                        <EmptyState
                          kind="empty"
                          title={emptyTitle}
                          description={emptyDescription}
                          action={emptyAction}
                        />
                      )}
                    </td>
                  </tr>
                )}

                {!isLoading &&
                  !isError &&
                  pagedData.map((row, rIdx) => {
                    const rowId = resolveId(row, rIdx);
                    const isSelected = Boolean(selectable && selectedIds?.has(rowId));

                    return (
                      <tr
                        key={rowId}
                        data-selected={isSelected ? "true" : undefined}
                        onClick={() => onRowClick?.(row)}
                        className={cn(
                          "pt-tr group",
                          onRowClick && "cursor-pointer"
                        )}
                      >
                        {selectable && (
                          <td
                            onClick={(e) => e.stopPropagation()}
                            className={cn(
                              "w-[46px] min-w-[46px] px-3 text-center align-middle border-b border-[var(--pt-row-border)]",
                              hasLeftSticky && "pt-sticky-left left-0"
                            )}
                          >
                            <input
                              type="checkbox"
                              checked={isSelected}
                              onChange={() => toggleOne(rowId)}
                              aria-label={`Select row ${rowId}`}
                              className="pt-focus-ring w-4 h-4 rounded border-[var(--pt-border)] accent-[var(--pt-blue)] cursor-pointer"
                            />
                          </td>
                        )}

                        {columns.map((col, cIdx) => {
                          const key = (col.key || col.id || `col-${cIdx}`) as string;
                          const isStickyLeft = col.sticky === "left";
                          const isRight = col.align === "right" || col.isNumeric;
                          const isCenter = col.align === "center";
                          const content = col.cell
                            ? col.cell(row, rIdx)
                            : col.render
                            ? col.render(row, rIdx)
                            : row[key] ?? "—";

                          return (
                            <td
                              key={key}
                              style={{
                                width: col.width,
                                minWidth: col.minWidth,
                                maxWidth: col.maxWidth,
                                left: isStickyLeft ? (selectable ? "46px" : "0px") : undefined,
                              }}
                              className={cn(
                                cellPad,
                                "align-middle border-b border-[var(--pt-row-border)] text-[14px] text-[var(--pt-text)]",
                                col.nowrap && "whitespace-nowrap",
                                isRight && "text-right pt-tabular",
                                isCenter && "text-center",
                                isStickyLeft && "pt-sticky-left",
                                isStickyLeft &&
                                  overflowLeft &&
                                  "shadow-[6px_0_12px_-6px_rgba(15,30,56,0.14)]"
                              )}
                            >
                              {content}
                            </td>
                          );
                        })}

                        {hasActionsCol && (
                          <td
                            onClick={(e) => e.stopPropagation()}
                            className={cn(
                              "w-[54px] min-w-[54px] 2xl:w-[64px] 2xl:min-w-[64px] px-2.5 2xl:px-4 py-[15px] align-middle text-right border-b border-[var(--pt-row-border)] pt-sticky-right print:hidden",
                              overflowRight &&
                                "shadow-[-6px_0_14px_-6px_rgba(15,30,56,0.14)]"
                            )}
                          >
                            <div className="inline-flex items-center justify-end">
                              <RowActionsMenu row={row} actions={actions} />
                            </div>
                          </td>
                        )}
                      </tr>
                    );
                  })}
              </tbody>

              {!isLoading && !isError && pagedData.length > 0 && accountingTotals && (
                <tfoot>{accountingTotals}</tfoot>
              )}
            </table>
          </div>
        </div>

        {/* Mobile & Small Tablet Stacked Card View (< 1024px) */}
        <div className="lg:hidden">
          {sectionBar}

          {isLoading && (
            <div className="p-4 space-y-3">
              {Array.from({ length: 4 }).map((_, i) => (
                <div
                  key={i}
                  className="rounded-2xl border border-[var(--pt-border)] p-4 space-y-3"
                >
                  <div className="flex justify-between">
                    <div className="pt-skeleton h-4 w-32 rounded" />
                    <div className="pt-skeleton h-6 w-20 rounded-full" />
                  </div>
                  <div className="pt-skeleton h-4 w-48 rounded" />
                  <div className="pt-skeleton h-9 w-full rounded-[11px]" />
                </div>
              ))}
            </div>
          )}

          {!isLoading && isError && (
            <EmptyState
              kind="error"
              title="Unable to load records"
              description={errorMessage || "Check your connection and retry."}
              action={onRetry ? { label: "Retry", onClick: onRetry } : undefined}
            />
          )}

          {!isLoading && !isError && pagedData.length === 0 && (
            <EmptyState
              kind={hasActiveFilters ? "filtered" : "empty"}
              title={hasActiveFilters ? "No matching records" : emptyTitle}
              description={
                hasActiveFilters
                  ? "No records match your current search or tab filter."
                  : emptyDescription
              }
              action={
                hasActiveFilters && onResetFilters
                  ? { label: "Clear filters", onClick: onResetFilters }
                  : emptyAction
              }
            />
          )}

          {!isLoading && !isError && pagedData.length > 0 && (
            <div className="divide-y divide-[var(--pt-row-border)]">
              {pagedData.map((row, rIdx) => {
                const rowId = resolveId(row, rIdx);
                if (renderMobileCard) {
                  return (
                    <div
                      key={rowId}
                      onClick={() => onRowClick?.(row)}
                      className={cn(
                        "p-4 transition-colors",
                        rIdx % 2 === 1 ? "bg-[var(--pt-row-alt)]" : "bg-[var(--pt-card)]",
                        onRowClick && "cursor-pointer"
                      )}
                    >
                      {renderMobileCard(row, rIdx)}
                    </div>
                  );
                }

                // Generic fallback stacked card keeping full column hierarchy
                return (
                  <div
                    key={rowId}
                    onClick={() => onRowClick?.(row)}
                    className={cn(
                      "p-4 space-y-3",
                      rIdx % 2 === 1 ? "bg-[var(--pt-row-alt)]" : "bg-[var(--pt-card)]",
                      onRowClick && "cursor-pointer"
                    )}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0 flex-1">
                        {columns[0]?.cell
                          ? columns[0].cell(row, rIdx)
                          : columns[0]?.render?.(row, rIdx)}
                      </div>
                      {hasActionsCol && (
                        <div onClick={(e) => e.stopPropagation()} className="shrink-0">
                          <RowActionsMenu row={row} actions={actions} />
                        </div>
                      )}
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                      {columns.slice(1).map((col, cIdx) => {
                        const key = (col.key || col.id || `m-${cIdx}`) as string;
                        return (
                          <div key={key} className="min-w-0">
                            <div className="text-[10.5px] font-extrabold uppercase tracking-[0.12em] text-[var(--pt-faint)] mb-1">
                              {col.header || col.label}
                            </div>
                            <div className="min-w-0">
                              {col.cell
                                ? col.cell(row, rIdx)
                                : col.render
                                ? col.render(row, rIdx)
                                : row[key] ?? "—"}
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

        {/* Footer + Pagination inside bottom of card */}
        {!isLoading && !isError && totalItems > 0 && (
          <TableFooter
            currentPage={validPage}
            pageSize={pageSize}
            totalItems={totalItems}
            onPageChange={setPage}
            pageSizeOptions={pageSizeOptions}
            onPageSizeChange={setPageSize}
            pageTotalText={pageTotalChip}
          />
        )}
      </div>

      {/* Bottom semantic colour legend */}
      {showLegend && (
        <div className="flex flex-wrap items-center justify-between gap-3 px-2 text-[13px] font-medium text-[var(--pt-muted)] print:hidden">
          <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5">
            <span className="inline-flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-[3px] bg-[var(--pt-amber)]" aria-hidden="true" />
              <span>Amber = action pending</span>
            </span>
            <span className="inline-flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-[3px] bg-[var(--pt-green)]" aria-hidden="true" />
              <span>Green = document ready</span>
            </span>
            <span className="inline-flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-[3px] bg-[var(--pt-blue)]" aria-hidden="true" />
              <span>Blue = click / next step</span>
            </span>
            <span className="inline-flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-[3px] bg-[var(--pt-red)]" aria-hidden="true" />
              <span>Red = overdue only</span>
            </span>
          </div>
          <span className="text-[var(--pt-faint)]">{legendRightText}</span>
        </div>
      )}
    </div>
  );
}
