"use client";

import React from "react";
import { Truck } from "lucide-react";
import { cn } from "@/lib/utils";

export interface VehiclePlateProps extends React.HTMLAttributes<HTMLSpanElement> {
  vehicleNumber: string;
  source?: "COMPANY" | "MARKET" | string;
  showIcon?: boolean;
}

/**
 * Standard Indian Transport Vehicle Plate Tag per Design System v2:
 * - Monospace, bold, uppercase registration number
 * - High-contrast #101828 typography
 * - Clean #F8F9FA plate background with 1px #D0D5DD border and subtle shadow
 * - Subtle carrier icon in brand indigo (company fleet) or slate (market fleet)
 */
export function VehiclePlate({
  vehicleNumber,
  source = "COMPANY",
  showIcon = true,
  className,
  ...props
}: VehiclePlateProps) {
  if (!vehicleNumber) return <span className="text-slate-400 text-xs font-mono">—</span>;

  const normalizedSource = (source || "").toUpperCase();
  const isCompany = normalizedSource === "COMPANY";
  const isMarket = normalizedSource === "MARKET";

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-[8px] bg-[var(--pt-card)] border-[1.5px] border-[var(--pt-plate-border)] border-l-[5px] text-[13.5px] font-extrabold text-[var(--pt-text)] uppercase tracking-[0.06em] pt-tabular whitespace-nowrap select-all",
        isMarket ? "border-l-[var(--pt-amber)]" : "border-l-[var(--pt-blue)]",
        className
      )}
      {...props}
    >
      {showIcon && (
        <Truck
          className={cn(
            "w-3.5 h-3.5 shrink-0",
            isMarket ? "text-[var(--pt-amber-text)]" : "text-[var(--pt-blue)]"
          )}
        />
      )}
      <span>{vehicleNumber}</span>
    </span>
  );
}
