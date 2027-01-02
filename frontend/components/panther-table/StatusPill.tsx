"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { PT_TONE_STYLES, PtTone, formatStatusLabel, resolveStatusTone } from "./status-tokens";

export interface StatusPillProps {
  status?: string | null;
  label?: string;
  tone?: PtTone;
  className?: string;
}

/**
 * Status pill with semantic dot + text label (never colour-only).
 */
export function StatusPill({ status, label, tone, className }: StatusPillProps) {
  const resolvedTone = resolveStatusTone(status, tone);
  const styles = PT_TONE_STYLES[resolvedTone];
  const displayText = formatStatusLabel(status, label);

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 px-2.5 py-1 xl:px-3 xl:py-1.5 rounded-full border text-[12.5px] xl:text-[13px] font-bold leading-none whitespace-nowrap select-none",
        styles.bg,
        styles.border,
        styles.text,
        className
      )}
    >
      <span className={cn("w-[7px] h-[7px] rounded-full shrink-0", styles.dot)} aria-hidden="true" />
      <span>{displayText}</span>
    </span>
  );
}
