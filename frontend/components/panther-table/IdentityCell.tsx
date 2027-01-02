"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { toTitleCase } from "@/lib/panther-format";
import { PtTooltipText } from "./PtTooltipText";

export interface IdentityCellProps {
  idText: string;
  primaryName?: string | null;
  meta?: string | null;
  badge?: string | null;
  onIdClick?: (e: React.MouseEvent) => void;
  preserveNameCase?: boolean;
  className?: string;
}

/**
 * Identity cell:
 * - ID (15px, 800, --pt-blue, tabular, never ellipsised)
 * - Primary name (15px, 700, --pt-text, title-case, ellipsis + tooltip)
 * - Supporting date/meta (13px, 500, --pt-muted)
 */
export function IdentityCell({
  idText,
  primaryName,
  meta,
  badge,
  onIdClick,
  preserveNameCase = false,
  className,
}: IdentityCellProps) {
  const displayName = primaryName
    ? preserveNameCase
      ? primaryName
      : toTitleCase(primaryName)
    : null;

  return (
    <div className={cn("flex flex-col gap-0.5 min-w-0", className)}>
      <div className="flex items-center gap-2 flex-wrap">
        {onIdClick ? (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onIdClick(e);
            }}
            className="pt-focus-ring rounded text-left text-[15px] font-extrabold text-[var(--pt-blue)] hover:text-[var(--pt-blue-dark)] hover:underline pt-tabular whitespace-nowrap cursor-pointer"
          >
            {idText || "—"}
          </button>
        ) : (
          <span className="text-[15px] font-extrabold text-[var(--pt-blue)] pt-tabular whitespace-nowrap">
            {idText || "—"}
          </span>
        )}
        {badge && (
          <span className="px-2 py-0.5 rounded-full bg-[var(--pt-amber-bg)] border border-[var(--pt-amber-border)] text-[var(--pt-amber-text)] text-[10.5px] font-bold uppercase tracking-wider whitespace-nowrap">
            {badge}
          </span>
        )}
      </div>

      {displayName && displayName !== "—" && (
        <PtTooltipText
          text={displayName}
          className="text-[15px] font-bold text-[var(--pt-text)] leading-snug"
        />
      )}

      {meta && (
        <span className="text-[13px] font-medium text-[var(--pt-muted)] pt-tabular leading-snug break-words">
          {meta}
        </span>
      )}
    </div>
  );
}
