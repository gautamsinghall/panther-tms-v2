"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { toTitleCase } from "@/lib/panther-format";
import { PtTooltipText } from "./PtTooltipText";

export interface PartyCellProps {
  primary?: string | null;
  secondary?: string | null;
  primaryTag?: string;
  secondaryTag?: string;
  /** When true, skips title-case normalization on primary/secondary (e.g. emails or codes) */
  preserveCase?: boolean;
  className?: string;
}

/**
 * Two-line stacked entity cell with micro-tags (FROM/TO, DR/CR, IN/OUT).
 */
export function PartyCell({
  primary,
  secondary,
  primaryTag = "FROM",
  secondaryTag = "TO",
  preserveCase = false,
  className,
}: PartyCellProps) {
  const pText = preserveCase ? (primary || "—") : toTitleCase(primary);
  const sText = preserveCase ? (secondary || "—") : toTitleCase(secondary);

  return (
    <div className={cn("flex flex-col gap-1.5 min-w-0", className)}>
      <div className="flex items-center gap-2 min-w-0">
        {primaryTag && (
          <span className="w-[38px] shrink-0 text-center py-[2px] rounded-[5px] bg-[var(--pt-grey-bg)] text-[var(--pt-grey-text)] text-[9.5px] font-extrabold tracking-[0.08em] uppercase select-none">
            {primaryTag}
          </span>
        )}
        <PtTooltipText
          text={pText}
          className="text-[14.5px] font-bold text-[var(--pt-text)] leading-snug"
        />
      </div>

      {secondary !== undefined && (
        <div className="flex items-center gap-2 min-w-0">
          {secondaryTag && (
            <span className="w-[38px] shrink-0 text-center py-[2px] rounded-[5px] bg-[var(--pt-grey-bg)] text-[var(--pt-grey-text)] text-[9.5px] font-extrabold tracking-[0.08em] uppercase select-none">
              {secondaryTag}
            </span>
          )}
          <PtTooltipText
            text={sText}
            className="text-[13.5px] font-medium text-[var(--pt-muted)] leading-snug"
          />
        </div>
      )}
    </div>
  );
}

