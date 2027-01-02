"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { formatPtCount, formatPtWeightMT, toTitleCase } from "@/lib/panther-format";
import { PtTooltipText } from "./PtTooltipText";

export interface VehiclePlateProps {
  vehicleNumber?: string | null;
  weightMt?: number | string | null;
  packages?: number | string | null;
  metaText?: string | null;
  accentTone?: "blue" | "amber" | "grey";
  className?: string;
}

/**
 * Vehicle plate chip + load/driver meta below:
 * Plate chip: card bg, 1.5px border, 5px blue left edge, radius 8, 14.5px/800, tracking .06em, tabular.
 * Vehicle numbers never ellipsise.
 */
export function VehiclePlate({
  vehicleNumber,
  weightMt,
  packages,
  metaText,
  accentTone = "blue",
  className,
}: VehiclePlateProps) {
  const cleanPlate = (vehicleNumber || "").trim().toUpperCase();
  const formattedWeight = formatPtWeightMT(weightMt);
  const hasWeight = formattedWeight !== "—";
  const pkgNum = packages !== null && packages !== undefined && packages !== "" ? Number(packages) : 0;
  const hasPkgs = !isNaN(pkgNum) && pkgNum > 0;

  const leftBarClass =
    accentTone === "amber"
      ? "border-l-[var(--pt-amber)]"
      : accentTone === "grey"
      ? "border-l-[var(--pt-faint)]"
      : "border-l-[var(--pt-blue)]";

  return (
    <div className={cn("flex flex-col items-start gap-1.5 min-w-0", className)}>
      {cleanPlate ? (
        <span
          className={cn(
            "inline-flex items-center px-2.5 py-1 rounded-[8px] bg-[var(--pt-card)] border-[1.5px] border-[var(--pt-plate-border)] border-l-[5px] text-[14.5px] font-extrabold tracking-[0.06em] text-[var(--pt-text)] pt-tabular whitespace-nowrap select-all",
            leftBarClass
          )}
        >
          {cleanPlate}
        </span>
      ) : (
        <span className="text-[13.5px] font-medium text-[var(--pt-faint)]">—</span>
      )}

      {(hasWeight || hasPkgs) && (
        <div className="flex items-center gap-1 text-[13px] leading-tight pt-tabular whitespace-nowrap">
          {hasWeight && (
            <span className="font-bold text-[var(--pt-text)]">{formattedWeight}</span>
          )}
          {hasWeight && hasPkgs && (
            <span className="text-[var(--pt-faint)]">·</span>
          )}
          {hasPkgs && (
            <span className="font-medium text-[var(--pt-muted)]">{formatPtCount(pkgNum)} pkgs</span>
          )}
        </div>
      )}

      {!hasWeight && !hasPkgs && metaText && (
        <PtTooltipText
          text={toTitleCase(metaText)}
          className="text-[13px] font-medium text-[var(--pt-muted)]"
        />
      )}
    </div>
  );
}
