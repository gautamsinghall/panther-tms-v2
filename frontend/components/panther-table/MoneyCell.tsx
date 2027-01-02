"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { formatPtMoney } from "@/lib/panther-format";
import { PtTone } from "./status-tokens";

export interface MoneyCellProps {
  amount?: number | string | null;
  decimals?: number;
  subLabel?: string | null;
  subTone?: PtTone;
  align?: "right" | "left";
  emphasizeNegative?: boolean;
  className?: string;
}

const SUB_TEXT_CLASS: Record<PtTone, string> = {
  amber: "text-[var(--pt-amber-text)]",
  green: "text-[var(--pt-green-text)]",
  blue: "text-[var(--pt-blue)]",
  violet: "text-[var(--pt-violet-text)]",
  red: "text-[var(--pt-red-text)]",
  grey: "text-[var(--pt-muted)]",
};

/**
 * Right-aligned tabular Indian money cell + optional state line below.
 * Negative values render in red with minus sign.
 */
export function MoneyCell({
  amount,
  decimals = 2,
  subLabel,
  subTone = "grey",
  align = "right",
  emphasizeNegative = true,
  className,
}: MoneyCellProps) {
  const num =
    amount !== null && amount !== undefined && amount !== ""
      ? typeof amount === "number"
        ? amount
        : parseFloat(String(amount).replace(/,/g, ""))
      : null;
  const isNeg = emphasizeNegative && num !== null && !isNaN(num) && num < 0;
  const formatted = formatPtMoney(amount, decimals);

  return (
    <div
      className={cn(
        "flex flex-col gap-0.5 whitespace-nowrap pt-tabular",
        align === "right" ? "items-end text-right" : "items-start text-left",
        className
      )}
    >
      <span
        className={cn(
          "text-[15px] font-extrabold leading-snug",
          isNeg ? "text-[var(--pt-red-text)]" : "text-[var(--pt-text)]"
        )}
      >
        {formatted}
      </span>
      {subLabel && (
        <span className={cn("text-[13px] font-semibold leading-tight", SUB_TEXT_CLASS[subTone])}>
          {subLabel}
        </span>
      )}
    </div>
  );
}
