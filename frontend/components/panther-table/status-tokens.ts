export type PtTone = "amber" | "green" | "blue" | "violet" | "red" | "grey";

export interface PtToneStyles {
  bg: string;
  border: string;
  text: string;
  dot: string;
  sectionBg: string;
}

export const PT_TONE_STYLES: Record<PtTone, PtToneStyles> = {
  amber: {
    bg: "bg-[var(--pt-amber-bg)]",
    border: "border-[var(--pt-amber-border)]",
    text: "text-[var(--pt-amber-text)]",
    dot: "bg-[var(--pt-amber)]",
    sectionBg: "[background:var(--pt-section-amber)]",
  },
  green: {
    bg: "bg-[var(--pt-green-bg)]",
    border: "border-[var(--pt-green-border)]",
    text: "text-[var(--pt-green-text)]",
    dot: "bg-[var(--pt-green)]",
    sectionBg: "[background:var(--pt-section-green)]",
  },
  blue: {
    bg: "bg-[var(--pt-blue-bg)]",
    border: "border-[var(--pt-blue-border)]",
    text: "text-[var(--pt-blue-text)]",
    dot: "bg-[var(--pt-blue)]",
    sectionBg: "[background:var(--pt-section-blue)]",
  },
  violet: {
    bg: "bg-[var(--pt-violet-bg)]",
    border: "border-[var(--pt-violet-border)]",
    text: "text-[var(--pt-violet-text)]",
    dot: "bg-[var(--pt-violet)]",
    sectionBg: "[background:var(--pt-section-violet)]",
  },
  red: {
    bg: "bg-[var(--pt-red-bg)]",
    border: "border-[var(--pt-red-border)]",
    text: "text-[var(--pt-red-text)]",
    dot: "bg-[var(--pt-red)]",
    sectionBg: "[background:var(--pt-section-red)]",
  },
  grey: {
    bg: "bg-[var(--pt-grey-bg)]",
    border: "border-[var(--pt-grey-border)]",
    text: "text-[var(--pt-grey-text)]",
    dot: "bg-[var(--pt-faint)]",
    sectionBg: "[background:var(--pt-section-grey)]",
  },
};

const AMBER_STATUSES = new Set([
  "open",
  "booked",
  "pending",
  "unpaid",
  "partially_paid",
  "due_soon",
  "pod_pending",
  "maintenance",
  "uncleared",
  "loaded",
  "under_review",
  "reserved",
  "waiting",
  "sent",
]);

const GREEN_STATUSES = new Set([
  "delivered",
  "paid",
  "settled",
  "cleared",
  "completed",
  "approved",
  "verified",
  "reconciled",
  "pod_received",
  "pod_verified",
  "active",
  "available",
  "generated",
  "ready",
  "valid",
  "posted",
]);

const VIOLET_STATUSES = new Set([
  "dispatched",
  "in_transit",
  "transit",
  "in_progress",
  "on_trip",
  "arrived",
  "moving",
  "en_route",
  "tracking",
  "processing",
]);

const RED_STATUSES = new Set([
  "overdue",
  "failed",
  "error",
  "rejected",
  "expired",
  "bounced",
  "dishonoured",
]);

const BLUE_STATUSES = new Set([
  "issued",
  "confirmed",
  "scheduled",
  "info",
]);

/**
 * Maps any backend status string into the locked 6-tone semantic palette:
 * - amber: action pending / waiting
 * - green: ready / done / paid / valid
 * - violet: in-transit / in-progress
 * - red: overdue / failed / error ONLY
 * - blue: clickable / issued / scheduled
 * - grey: neutral / closed / cancelled / draft / inactive
 */
export function resolveStatusTone(status?: string | null, explicitTone?: PtTone): PtTone {
  if (explicitTone) return explicitTone;
  const norm = (status || "").toLowerCase().trim().replace(/[\s-]+/g, "_");
  if (!norm) return "grey";
  if (RED_STATUSES.has(norm)) return "red";
  if (AMBER_STATUSES.has(norm)) return "amber";
  if (VIOLET_STATUSES.has(norm)) return "violet";
  if (GREEN_STATUSES.has(norm)) return "green";
  if (BLUE_STATUSES.has(norm)) return "blue";
  return "grey";
}

const DISPLAY_LABEL_OVERRIDES: Record<string, string> = {
  in_transit: "In Transit",
  pod_pending: "POD Pending",
  pod_received: "POD Received",
  pod_verified: "POD Verified",
  partially_paid: "Partial Paid",
  due_soon: "Due Soon",
  on_trip: "On Trip",
  under_review: "Under Review",
};

export function formatStatusLabel(status?: string | null, customLabel?: string): string {
  if (customLabel) return customLabel;
  if (!status) return "—";
  const norm = status.toLowerCase().trim().replace(/[\s-]+/g, "_");
  if (DISPLAY_LABEL_OVERRIDES[norm]) return DISPLAY_LABEL_OVERRIDES[norm];
  return norm
    .split("_")
    .filter(Boolean)
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}
