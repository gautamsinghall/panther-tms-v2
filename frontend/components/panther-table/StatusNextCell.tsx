"use client";

import React from "react";
import { StatusPill } from "./StatusPill";
import { NextActionButton } from "./NextActionButton";
import { PtTone } from "./status-tokens";

export interface StatusNextCellProps {
  status?: string | null;
  statusLabel?: string;
  tone?: PtTone;
  nextLabel: string;
  onNext: (e: React.MouseEvent<HTMLButtonElement>) => void;
  nextVariant?: "action" | "view";
  nextDisabled?: boolean;
  nextDisabledReason?: string;
  allowInViewOnly?: boolean;
}

/**
 * Combined StatusPill + NextActionButton cell:
 * - Side-by-side at 2xl (>=1536px) matching the reference screenshot
 * - Cleanly stacked at 1280-1440px so Status + Next Step + Actions all fit at rest without horizontal clipping
 */
export function StatusNextCell({
  status,
  statusLabel,
  tone,
  nextLabel,
  onNext,
  nextVariant = "action",
  nextDisabled = false,
  nextDisabledReason,
  allowInViewOnly = false,
}: StatusNextCellProps) {
  return (
    <div className="flex flex-col 2xl:flex-row items-start 2xl:items-center gap-1.5 2xl:gap-2.5 flex-nowrap">
      <StatusPill status={status} label={statusLabel} tone={tone} />
      <NextActionButton
        label={nextLabel}
        variant={nextVariant}
        showArrow={nextVariant === "action"}
        disabled={nextDisabled}
        disabledReason={nextDisabledReason}
        allowInViewOnly={allowInViewOnly || nextVariant === "view"}
        onClick={onNext}
      />
    </div>
  );
}
