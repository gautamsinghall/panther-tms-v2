"use client";

import React from "react";
import { cn } from "@/lib/utils";
import { toTitleCase } from "@/lib/panther-format";
import { PtTooltipText } from "./PtTooltipText";

export interface RouteCellProps {
  origin?: string | null;
  destination?: string | null;
  badgeText?: string;
  className?: string;
}

/**
 * Origin (filled blue dot + halo) -> dotted vertical connector -> Destination (amber ring dot).
 */
export function RouteCell({ origin, destination, badgeText, className }: RouteCellProps) {
  const originLabel = toTitleCase(origin);
  const destLabel = toTitleCase(destination);
  const hasDest = destination && destLabel !== "—";

  return (
    <div className={cn("flex items-stretch gap-2.5 min-w-0", className)}>
      {/* Vertical route dots + dotted connector */}
      <div className="flex flex-col items-center py-[5px] shrink-0" aria-hidden="true">
        <span
          className="w-2 h-2 rounded-full bg-[var(--pt-blue)] shrink-0"
          style={{ boxShadow: "0 0 0 3.5px rgba(37, 99, 235, 0.18)" }}
        />
        <span className="w-0 flex-1 my-[2px] border-l-[2px] border-dotted border-[var(--pt-plate-border)] min-h-[12px]" />
        <span className="w-2 h-2 rounded-full border-[2.5px] border-[var(--pt-amber)] bg-[var(--pt-card)] shrink-0" />
      </div>

      {/* Origin / Destination names */}
      <div className="flex flex-col justify-between gap-1 min-w-0 flex-1">
        <div className="flex items-center gap-1.5 min-w-0">
          <PtTooltipText
            text={originLabel}
            className="text-[15px] font-bold text-[var(--pt-text)] leading-snug"
          />
          {badgeText && (
            <span className="px-1.5 py-0.5 rounded bg-[var(--pt-grey-bg)] text-[var(--pt-grey-text)] text-[10px] font-bold uppercase tracking-wider shrink-0">
              {badgeText}
            </span>
          )}
        </div>
        <PtTooltipText
          text={hasDest ? destLabel : "—"}
          className="text-[13.5px] font-medium text-[var(--pt-muted)] leading-snug"
        />
      </div>
    </div>
  );
}

