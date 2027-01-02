"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { PT_TONE_STYLES, PtTone } from "./status-tokens";

export interface SectionBarProps {
  title: string;
  tone?: PtTone;
  countText?: string;
  hint?: string;
  colSpan?: number;
  asTableRow?: boolean;
  className?: string;
}

/**
 * Status section bar shown directly under the table header (or per status group).
 */
export function SectionBar({
  title,
  tone = "amber",
  countText,
  hint,
  colSpan,
  asTableRow = false,
  className,
}: SectionBarProps) {
  const styles = PT_TONE_STYLES[tone];

  const bar = (
    <div
      className={cn(
        "flex flex-wrap items-center justify-between gap-2 px-5 sm:px-[26px] py-3 border-b border-[var(--pt-row-border)]",
        styles.sectionBg,
        className
      )}
    >
      <div className="flex items-center gap-2.5 min-w-0">
        <span
          className={cn("w-2.5 h-2.5 rounded-full shrink-0", styles.dot)}
          style={{ boxShadow: "0 0 0 4px rgba(245, 158, 11, 0.16)" }}
          aria-hidden="true"
        />
        <span
          className={cn(
            "text-[13px] font-extrabold tracking-[0.1em] uppercase truncate",
            styles.text
          )}
        >
          {title}
        </span>
      </div>

      {(countText || hint) && (
        <div className="flex items-center gap-1.5 text-[13px] pt-tabular">
          {countText && (
            <span className={cn("font-bold", styles.text)}>{countText}</span>
          )}
          {countText && hint && (
            <span className="text-[var(--pt-muted)]">·</span>
          )}
          {hint && (
            <span className="font-medium text-[var(--pt-muted)]">{hint}</span>
          )}
        </div>
      )}
    </div>
  );

  if (asTableRow) {
    return (
      <tr>
        <td colSpan={colSpan || 1} className="p-0">
          {bar}
        </td>
      </tr>
    );
  }

  return bar;
}
