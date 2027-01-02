"use client";

import React from "react";
import { Check, Clock } from "lucide-react";
import { cn } from "@/lib/utils";
import { PtTooltipText } from "./PtTooltipText";

export interface DocChipItem {
  label: string;
  state: "ready" | "pending" | "na" | "error";
  onClick?: () => void;
  title?: string;
}

export interface DocChipProps {
  label: string;
  state?: "ready" | "pending" | "na" | "error";
  onClick?: () => void;
  meta?: string;
  secondaryChips?: DocChipItem[];
  className?: string;
}

/**
 * Document linkage pill:
 * - green tint + check icon for created docs (✓ LR #PLPL70030)
 * - amber tint for pending docs (Invoice pending)
 * - grey dashed for not-applicable
 */
export function DocChip({
  label,
  state = "ready",
  onClick,
  meta,
  secondaryChips,
  className,
}: DocChipProps) {
  const renderChip = (item: DocChipItem, idx?: number) => {
    const toneClass =
      item.state === "ready"
        ? "bg-[var(--pt-green-bg)] border-[var(--pt-green-border)] text-[var(--pt-green-text)] border-solid"
        : item.state === "pending"
        ? "bg-[var(--pt-amber-bg)] border-[var(--pt-amber-border)] text-[var(--pt-amber-text)] border-solid"
        : item.state === "error"
        ? "bg-[var(--pt-red-bg)] border-[var(--pt-red-border)] text-[var(--pt-red-text)] border-solid"
        : "bg-[var(--pt-grey-bg)] border-[var(--pt-grey-border)] text-[var(--pt-grey-text)] border-dashed";

    const content = (
      <>
        {item.state === "ready" && <Check className="w-3.5 h-3.5 shrink-0 stroke-[2.5]" aria-hidden="true" />}
        {item.state === "pending" && <Clock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />}
        <span className="pt-tabular whitespace-nowrap">{item.label}</span>
      </>
    );

    if (item.onClick) {
      return (
        <button
          key={idx}
          type="button"
          title={item.title || item.label}
          onClick={(e) => {
            e.stopPropagation();
            item.onClick?.();
          }}
          className={cn(
            "pt-focus-ring inline-flex items-center gap-1.5 px-3 py-1 rounded-full border text-[13px] font-bold leading-tight max-w-full cursor-pointer transition-all hover:brightness-95",
            toneClass
          )}
        >
          {content}
        </button>
      );
    }

    return (
      <span
        key={idx}
        title={item.title || item.label}
        className={cn(
          "inline-flex items-center gap-1.5 px-3 py-1 rounded-full border text-[13px] font-semibold leading-tight max-w-full",
          toneClass
        )}
      >
        {content}
      </span>
    );
  };

  return (
    <div className={cn("flex flex-col items-start gap-1 min-w-0", className)}>
      <div className="flex flex-wrap items-center gap-1.5 max-w-full">
        {renderChip({ label, state, onClick })}
        {secondaryChips?.map((c, idx) => renderChip(c, idx))}
      </div>
      {meta && (
        <span className="text-[13px] font-medium text-[var(--pt-muted)] leading-tight pt-tabular">
          {meta}
        </span>
      )}
    </div>
  );
}
