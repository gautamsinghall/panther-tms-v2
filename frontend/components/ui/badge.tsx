import React from "react";
import { cn } from "@/lib/utils";
import { PT_TONE_STYLES, resolveStatusTone, formatStatusLabel, PtTone } from "@/components/panther-table/status-tokens";

export type StatusVariant =
  | "active"
  | "delivered"
  | "paid"
  | "completed"
  | "approved"
  | "verified"
  | "reconciled"
  | "closed"
  | "pod_verified"
  | "pending"
  | "in_transit"
  | "in_progress"
  | "booked"
  | "loaded"
  | "draft"
  | "scheduled"
  | "sent"
  | "dispatched"
  | "arrived"
  | "due_soon"
  | "pod_received"
  | "maintenance"
  | "under_review"
  | "overdue"
  | "cancelled"
  | "rejected"
  | "failed"
  | "suspended"
  | "inactive"
  | "danger"
  | "success"
  | "warning"
  | "neutral"
  | "primary"
  | "secondary"
  | "void"
  | "info"
  | "processing"
  | "generating"
  | "outline"
  | "default";

interface StatusBadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  status: string;
  variant?: StatusVariant;
  customLabel?: string;
}

/**
 * Status Badge component per docs/design.md §1 & §5:
 * - Rounded 6px (less toy-like than full 999px pill)
 * - bg + text semantic pair
 * - Small colored dot (6px) + label text
 * - 12px Label-weight type (text-xs font-medium)
 * - Never color-only
 */
export function StatusBadge({ status, variant, customLabel, className, ...props }: StatusBadgeProps) {
  const tone: PtTone = resolveStatusTone(variant || status);
  const styles = PT_TONE_STYLES[tone];
  const label = customLabel || formatStatusLabel(status);
  const normalized = (variant || status || "").toLowerCase().replace(/[\s-]/g, "_");
  const isLive = ["in_transit", "in_progress", "dispatched", "en_route", "moving", "tracking", "processing", "generating"].includes(normalized);

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 h-[30px] px-3 rounded-full text-[13px] font-bold border select-none whitespace-nowrap",
        styles.bg,
        styles.border,
        styles.text,
        className
      )}
      {...props}
    >
      <span className="relative flex h-[7px] w-[7px] shrink-0 items-center justify-center">
        {isLive && (
          <span
            className={cn(
              "absolute inline-flex h-full w-full animate-ping rounded-full opacity-75",
              styles.dot
            )}
          />
        )}
        <span className={cn("relative inline-flex h-[7px] w-[7px] rounded-full", styles.dot)} />
      </span>
      {label}
    </span>
  );
}

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "primary" | "secondary" | "neutral" | "success" | "danger" | "warning" | "info" | "outline";
  dot?: boolean;
  children: React.ReactNode;
}

export function Badge({ variant = "neutral", dot = false, className, children, ...props }: BadgeProps) {
  const variantTone: Record<NonNullable<BadgeProps["variant"]>, PtTone> = {
    primary: "blue",
    secondary: "grey",
    neutral: "grey",
    success: "green",
    danger: "red",
    warning: "amber",
    info: "violet",
    outline: "grey",
  };
  const styles = PT_TONE_STYLES[variantTone[variant] || "grey"];

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[12.5px] font-bold border select-none",
        variant === "outline"
          ? "bg-[var(--pt-card)] border-[var(--pt-border)] text-[var(--pt-text-2)]"
          : `${styles.bg} ${styles.border} ${styles.text}`,
        className
      )}
      {...props}
    >
      {dot && <span className={cn("w-1.5 h-1.5 rounded-full shrink-0", styles.dot)} />}
      {children}
    </span>
  );
}
