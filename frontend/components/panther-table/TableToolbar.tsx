"use client";

import React from "react";
import { Download, Plus, Search, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatPtCount } from "@/lib/panther-format";
import { useIsAllOfficesViewOnly, isMutatingActionNode } from "@/lib/auth";

export interface ToolbarSecondaryAction {
  label: string;
  icon?: React.ReactNode;
  onClick: () => void;
  disabled?: boolean;
  allowInViewOnly?: boolean;
  title?: string;
}

export interface TableToolbarProps {
  moduleLabel: string;
  title: string;
  recordCount?: number | null;
  recordLabel?: string;
  branchScope?: string | null;
  periodLabel?: string | null;
  subtitleExtra?: React.ReactNode;
  searchValue?: string;
  onSearchChange?: (value: string) => void;
  searchPlaceholder?: string;
  onExport?: () => void;
  exportLabel?: string;
  exportDisabled?: boolean;
  secondaryActions?: ToolbarSecondaryAction[];
  primaryAction?: {
    label: string;
    icon?: React.ReactNode;
    onClick: () => void;
    disabled?: boolean;
    allowInViewOnly?: boolean;
  };
  extraControls?: React.ReactNode;
  className?: string;
}

/**
 * Standard Panther Table System v1 page header + toolbar:
 * - Eyebrow: PANTHER TMS · <MODULE> (12px/800/.22em blue with amber dot)
 * - Title: 40px/800/-0.02em
 * - Subtitle: 15px muted with bold record count · branch · period
 * - Right: 380px×50px search box, Export ghost button, primary blue-gradient button
 */
export function TableToolbar({
  moduleLabel,
  title,
  recordCount,
  recordLabel = "records",
  branchScope,
  periodLabel,
  subtitleExtra,
  searchValue = "",
  onSearchChange,
  searchPlaceholder = "Search records…",
  onExport,
  exportLabel = "Export",
  exportDisabled = false,
  secondaryActions = [],
  primaryAction,
  extraControls,
  className,
}: TableToolbarProps) {
  const isViewOnly = useIsAllOfficesViewOnly();
  const cleanPrimaryLabel = primaryAction?.label.replace(/^\+\s*/, "").trim();
  const primaryLocked =
    Boolean(primaryAction) &&
    isViewOnly &&
    !primaryAction?.allowInViewOnly &&
    isMutatingActionNode(cleanPrimaryLabel || primaryAction?.label);
  const primaryDisabled = Boolean(primaryAction?.disabled || primaryLocked);

  return (
    <header
      className={cn(
        "flex flex-col 2xl:flex-row 2xl:items-end justify-between gap-4 2xl:gap-5 print:hidden",
        className
      )}
    >
      {/* Left: Eyebrow + Display Title + Subtitle */}
      <div className="min-w-0 shrink-0 space-y-1.5">
        <div className="inline-flex items-center gap-2 text-[12px] font-extrabold tracking-[0.22em] uppercase text-[var(--pt-blue)] whitespace-nowrap">
          <span>PANTHER TMS</span>
          <span
            className="w-1.5 h-1.5 rounded-full bg-[var(--pt-amber)] shrink-0"
            aria-hidden="true"
          />
          <span>{moduleLabel}</span>
        </div>

        <h1 className="text-[28px] sm:text-[34px] xl:text-[38px] 2xl:text-[40px] font-extrabold tracking-[-0.02em] leading-[1.1] text-[var(--pt-text)]">
          {title}
        </h1>

        <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[15px] font-medium text-[var(--pt-muted)] pt-tabular">
          {recordCount !== undefined && recordCount !== null && (
            <span>
              <strong className="font-bold text-[var(--pt-text)]">
                {formatPtCount(recordCount)}
              </strong>{" "}
              {recordLabel}
            </span>
          )}
          {branchScope && (
            <>
              <span aria-hidden="true">·</span>
              <span>{branchScope}</span>
            </>
          )}
          {periodLabel && (
            <>
              <span aria-hidden="true">·</span>
              <span>{periodLabel}</span>
            </>
          )}
          {subtitleExtra}
        </div>
      </div>

      {/* Right: Search + Export + Secondary + Primary CTA */}
      <div className="flex flex-wrap items-center gap-3 shrink-0">
        {extraControls}

        {onSearchChange && (
          <div className="relative w-full sm:w-[290px] xl:w-[310px] 2xl:w-[380px]">
            <Search
              className="w-[18px] h-[18px] text-[var(--pt-faint)] absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none"
              aria-hidden="true"
            />
            <input
              type="text"
              value={searchValue}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder={searchPlaceholder}
              aria-label={searchPlaceholder}
              className="pt-focus-ring w-full h-[50px] pl-11 pr-10 rounded-[14px] border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[14px] font-medium text-[var(--pt-text)] placeholder:text-[var(--pt-faint)] shadow-2xs transition-colors focus:border-[var(--pt-blue)]"
            />
            {searchValue && (
              <button
                type="button"
                onClick={() => onSearchChange("")}
                aria-label="Clear search"
                className="pt-focus-ring absolute right-3 top-1/2 -translate-y-1/2 p-1 rounded-lg text-[var(--pt-faint)] hover:text-[var(--pt-text)] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
        )}

        {onExport && (
          <button
            type="button"
            onClick={onExport}
            disabled={exportDisabled}
            className="pt-focus-ring inline-flex items-center justify-center gap-2 h-[50px] px-4 rounded-[14px] border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[14px] font-bold text-[var(--pt-text)] hover:border-[var(--pt-blue)] disabled:opacity-45 disabled:cursor-not-allowed transition-colors cursor-pointer whitespace-nowrap"
          >
            <Download className="w-4 h-4 text-[var(--pt-muted)]" aria-hidden="true" />
            <span>{exportLabel}</span>
          </button>
        )}

        {secondaryActions.map((act, idx) => {
          const locked =
            isViewOnly && !act.allowInViewOnly && isMutatingActionNode(act.label);
          const disabled = Boolean(act.disabled || locked);
          return (
            <button
              key={idx}
              type="button"
              onClick={act.onClick}
              disabled={disabled}
              title={
                locked
                  ? "View-Only Mode: Select a specific issuing office to perform this action"
                  : act.title || act.label
              }
              className="pt-focus-ring inline-flex items-center justify-center gap-2 h-[50px] px-4 rounded-[14px] border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[14px] font-bold text-[var(--pt-text)] hover:border-[var(--pt-blue)] disabled:opacity-45 disabled:cursor-not-allowed transition-colors cursor-pointer whitespace-nowrap"
            >
              {act.icon}
              <span>{act.label}</span>
            </button>
          );
        })}

        {primaryAction && (
          <button
            type="button"
            onClick={primaryAction.onClick}
            disabled={primaryDisabled}
            title={
              primaryLocked
                ? "View-Only Mode: Select an issuing office to create records"
                : primaryAction.label
            }
            className={cn(
              "pt-focus-ring pt-primary-btn inline-flex items-center justify-center gap-2 h-[50px] px-5 rounded-[14px] text-[14.5px] font-bold text-white transition-all cursor-pointer whitespace-nowrap",
              primaryDisabled && "opacity-45 grayscale cursor-not-allowed pointer-events-none"
            )}
          >
            {primaryAction.icon ?? <Plus className="w-4 h-4 stroke-[2.5]" aria-hidden="true" />}
            <span>{primaryAction.label}</span>
          </button>
        )}
      </div>
    </header>
  );
}
