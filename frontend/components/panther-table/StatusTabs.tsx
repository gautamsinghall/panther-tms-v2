"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { PT_TONE_STYLES, PtTone } from "./status-tokens";
import { formatPtCount } from "@/lib/panther-format";

export interface StatusTabItem {
  value: string;
  label: string;
  count?: number | null;
  tone?: PtTone;
  hideZeroBadge?: boolean;
}

export interface StatusTabsProps {
  tabs: StatusTabItem[];
  activeValue: string;
  onChange: (value: string) => void;
  liveText?: string | null;
  onRefresh?: () => void;
  isRefreshing?: boolean;
  rightSlot?: React.ReactNode;
  className?: string;
}

/**
 * Pill status tabs above the table (42px tall).
 * Active tab = navy fill + white text + amber badge with navy text.
 * Right side shows live indicator ONLY if liveText or onRefresh is wired.
 */
export function StatusTabs({
  tabs,
  activeValue,
  onChange,
  liveText,
  onRefresh,
  isRefreshing = false,
  rightSlot,
  className,
}: StatusTabsProps) {
  return (
    <div
      className={cn(
        "flex flex-wrap items-center justify-between gap-3 print:hidden",
        className
      )}
    >
      <div
        role="tablist"
        aria-label="Filter records by status"
        className="flex flex-wrap items-center gap-2.5"
      >
        {tabs.map((tab) => {
          const isActive = tab.value === activeValue;
          const tone = tab.tone || "grey";
          const toneStyles = PT_TONE_STYLES[tone];
          const hasCount =
            tab.count !== undefined &&
            tab.count !== null &&
            (!tab.hideZeroBadge || tab.count > 0);

          return (
            <button
              key={tab.value}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => onChange(tab.value)}
              className={cn(
                "pt-focus-ring inline-flex items-center gap-2 h-[42px] px-4 rounded-full border text-[13.5px] font-bold transition-all cursor-pointer select-none whitespace-nowrap",
                isActive
                  ? "bg-[var(--pt-tab-active-bg)] border-[var(--pt-tab-active-bg)] text-white shadow-sm"
                  : "bg-[var(--pt-card)] border-[var(--pt-border)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-text)]"
              )}
            >
              {!isActive && (
                <span
                  className={cn("w-[7px] h-[7px] rounded-full shrink-0", toneStyles.dot)}
                  aria-hidden="true"
                />
              )}
              <span>{tab.label}</span>
              {hasCount && (
                <span
                  className={cn(
                    "inline-flex items-center justify-center min-w-[24px] h-[22px] px-2 rounded-full text-[12px] font-extrabold pt-tabular",
                    isActive
                      ? "bg-[var(--pt-amber)] text-[var(--pt-navy-1)]"
                      : "bg-[var(--pt-grey-bg)] text-[var(--pt-text-2)]"
                  )}
                >
                  {formatPtCount(tab.count)}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {(liveText || onRefresh || rightSlot) && (
        <div className="flex items-center gap-3 ml-auto">
          {rightSlot}
          {(liveText || onRefresh) && (
            <button
              type="button"
              onClick={onRefresh}
              disabled={!onRefresh || isRefreshing}
              className={cn(
                "pt-focus-ring inline-flex items-center gap-2 text-[13px] font-medium text-[var(--pt-muted)] whitespace-nowrap rounded-full px-2 py-1",
                onRefresh && "hover:text-[var(--pt-text)] cursor-pointer"
              )}
              title={onRefresh ? "Click to refresh" : undefined}
            >
              <span
                className={cn(
                  "w-2 h-2 rounded-full bg-[var(--pt-green)] shrink-0",
                  isRefreshing && "animate-ping"
                )}
                aria-hidden="true"
              />
              <span>{liveText || "Live · Updated just now"}</span>
            </button>
          )}
        </div>
      )}
    </div>
  );
}
