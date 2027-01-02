"use client";

import React, { useMemo } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatPtCount } from "@/lib/panther-format";

export interface TableFooterProps {
  currentPage: number;
  pageSize: number;
  totalItems: number;
  onPageChange: (page: number) => void;
  pageSizeOptions?: number[];
  onPageSizeChange?: (size: number) => void;
  pageTotalText?: string | null;
  className?: string;
}

/**
 * Table footer inside bottom of card:
 * Left: Showing 1–10 of 30 records + optional blue-tinted page-total chip
 * Right: page-size selector + 38px square pagination buttons (active = navy fill)
 */
export function TableFooter({
  currentPage,
  pageSize,
  totalItems,
  onPageChange,
  pageSizeOptions = [10, 25, 50, 100],
  onPageSizeChange,
  pageTotalText,
  className,
}: TableFooterProps) {
  const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
  const validPage = Math.min(Math.max(1, currentPage), totalPages);
  const startIdx = totalItems === 0 ? 0 : (validPage - 1) * pageSize + 1;
  const endIdx = Math.min(validPage * pageSize, totalItems);

  const buttons = useMemo(() => {
    const pages: (number | "...")[] = [];
    if (totalPages <= 7) {
      for (let i = 1; i <= totalPages; i++) pages.push(i);
    } else {
      pages.push(1);
      if (validPage > 3) pages.push("...");
      const s = Math.max(2, validPage - 1);
      const e = Math.min(totalPages - 1, validPage + 1);
      for (let i = s; i <= e; i++) pages.push(i);
      if (validPage < totalPages - 2) pages.push("...");
      pages.push(totalPages);
    }
    return pages;
  }, [validPage, totalPages]);

  if (totalItems === 0) return null;

  return (
    <div
      className={cn(
        "px-5 sm:px-[26px] py-4 border-t border-[var(--pt-row-border)] bg-[var(--pt-card)] flex flex-col sm:flex-row items-center justify-between gap-3 print:hidden",
        className
      )}
    >
      {/* Left: Showing count + Page total chip */}
      <div className="flex flex-wrap items-center justify-center sm:justify-start gap-3 text-[13.5px] font-medium text-[var(--pt-muted)] pt-tabular">
        <span>
          Showing{" "}
          <strong className="font-bold text-[var(--pt-text)]">
            {formatPtCount(startIdx)}–{formatPtCount(endIdx)}
          </strong>{" "}
          of{" "}
          <strong className="font-bold text-[var(--pt-text)]">
            {formatPtCount(totalItems)}
          </strong>{" "}
          records
        </span>

        {pageTotalText && (
          <span className="inline-flex items-center px-3 py-1 rounded-[10px] bg-[var(--pt-blue-bg)] border border-[var(--pt-blue-border)] text-[13px] font-bold text-[var(--pt-blue-text)] pt-tabular">
            {pageTotalText}
          </span>
        )}
      </div>

      {/* Right: Page size + 38px square pagination */}
      <div className="flex flex-wrap items-center justify-center sm:justify-end gap-2">
        {onPageSizeChange && (
          <div className="flex items-center gap-1.5 mr-2">
            <span className="text-[13px] font-medium text-[var(--pt-muted)]">Rows:</span>
            <select
              aria-label="Rows per page"
              value={pageSize}
              onChange={(e) => {
                onPageSizeChange(Number(e.target.value));
              }}
              className="pt-focus-ring h-[38px] px-2.5 rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[13px] font-bold text-[var(--pt-text)] pt-tabular cursor-pointer"
            >
              {pageSizeOptions.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>
        )}

        <button
          type="button"
          disabled={validPage <= 1}
          onClick={() => onPageChange(Math.max(1, validPage - 1))}
          aria-label="Previous page"
          className="pt-focus-ring w-[38px] h-[38px] rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-muted)] hover:text-[var(--pt-text)] hover:border-[var(--pt-blue)] disabled:opacity-40 disabled:pointer-events-none flex items-center justify-center cursor-pointer transition-colors"
        >
          <ChevronLeft className="w-4 h-4" />
        </button>

        {buttons.map((b, idx) =>
          b === "..." ? (
            <span
              key={`dots-${idx}`}
              className="w-7 text-center text-[13px] font-semibold text-[var(--pt-faint)]"
            >
              …
            </span>
          ) : (
            <button
              key={`pg-${b}`}
              type="button"
              onClick={() => onPageChange(b)}
              aria-label={`Page ${b}`}
              aria-current={b === validPage ? "page" : undefined}
              className={cn(
                "pt-focus-ring min-w-[38px] h-[38px] px-2 rounded-[11px] text-[13.5px] font-bold pt-tabular flex items-center justify-center cursor-pointer transition-colors",
                b === validPage
                  ? "bg-[var(--pt-tab-active-bg)] border border-[var(--pt-tab-active-bg)] text-white"
                  : "border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-text)]"
              )}
            >
              {b}
            </button>
          )
        )}

        <button
          type="button"
          disabled={validPage >= totalPages}
          onClick={() => onPageChange(Math.min(totalPages, validPage + 1))}
          aria-label="Next page"
          className="pt-focus-ring w-[38px] h-[38px] rounded-[11px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-muted)] hover:text-[var(--pt-text)] hover:border-[var(--pt-blue)] disabled:opacity-40 disabled:pointer-events-none flex items-center justify-center cursor-pointer transition-colors"
        >
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
