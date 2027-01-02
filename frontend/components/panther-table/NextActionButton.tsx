"use client";

import React from "react";
import { ArrowRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { useIsAllOfficesViewOnly, isMutatingActionNode } from "@/lib/auth";

export interface NextActionButtonProps {
  label: string;
  onClick: (e: React.MouseEvent<HTMLButtonElement>) => void;
  disabled?: boolean;
  disabledReason?: string;
  allowInViewOnly?: boolean;
  showArrow?: boolean;
  icon?: React.ReactNode;
  variant?: "action" | "view";
  fullWidth?: boolean;
  className?: string;
}

/**
 * Visible workflow next-step CTA inside Status & Next Step column.
 * 38px tall, 11px radius, blue outline at rest; fills solid blue on row hover.
 */
export function NextActionButton({
  label,
  onClick,
  disabled = false,
  disabledReason,
  allowInViewOnly = false,
  showArrow = true,
  icon,
  variant = "action",
  fullWidth = false,
  className,
}: NextActionButtonProps) {
  const isViewOnly = useIsAllOfficesViewOnly();
  const lockedByViewOnly = isViewOnly && !allowInViewOnly && isMutatingActionNode(label);
  const isDisabled = disabled || lockedByViewOnly;
  const effectiveReason = lockedByViewOnly
    ? "Select an issuing office to perform this action"
    : disabledReason;

  return (
    <button
      type="button"
      disabled={isDisabled}
      title={isDisabled ? effectiveReason : label}
      aria-label={label}
      onClick={(e) => {
        e.stopPropagation();
        if (!isDisabled) onClick(e);
      }}
      className={cn(
        "pt-next-action-btn pt-focus-ring inline-flex items-center justify-center gap-1.5 h-[36px] xl:h-[38px] px-2.5 xl:px-3.5 rounded-[11px] text-[13px] xl:text-[13.5px] font-bold whitespace-nowrap transition-all duration-150 select-none cursor-pointer",
        variant === "view"
          ? "border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-blue)]"
          : "border-[1.5px] border-[var(--pt-blue)] bg-[var(--pt-card)] text-[var(--pt-blue)]",
        isDisabled && "opacity-45 grayscale cursor-not-allowed pointer-events-none",
        fullWidth && "w-full",
        className
      )}
    >
      {icon && <span className="shrink-0">{icon}</span>}
      <span>{label}</span>
      {showArrow && <ArrowRight className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />}
    </button>
  );
}
