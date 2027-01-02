import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

const SHORT_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/**
 * Merge Tailwind class names safely with clsx
 */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

function parseNumericInput(val: number | string | null | undefined): number | null {
  if (val === null || val === undefined || val === "") return null;
  const num = typeof val === "number" ? val : parseFloat(String(val).replace(/,/g, ""));
  return isNaN(num) ? null : num;
}

/**
 * Parse YYYY-MM-DD / DD-MM-YYYY / ISO timestamps into a local Date without UTC day-shift bugs.
 */
function parseDateSafe(dateInput: string | Date | null | undefined): Date | null {
  if (!dateInput) return null;
  if (dateInput instanceof Date) {
    return isNaN(dateInput.getTime()) ? null : dateInput;
  }

  const trimmed = String(dateInput).trim();
  if (!trimmed) return null;

  // Date-only YYYY-MM-DD (avoid UTC midnight shift to previous local day)
  const ymdMatch = trimmed.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (ymdMatch) {
    const dt = new Date(Number(ymdMatch[1]), Number(ymdMatch[2]) - 1, Number(ymdMatch[3]));
    return isNaN(dt.getTime()) ? null : dt;
  }

  // Date-only DD-MM-YYYY or DD/MM/YYYY
  const dmyMatch = trimmed.match(/^(\d{2})[-/](\d{2})[-/](\d{4})$/);
  if (dmyMatch) {
    const dt = new Date(Number(dmyMatch[3]), Number(dmyMatch[2]) - 1, Number(dmyMatch[1]));
    return isNaN(dt.getTime()) ? null : dt;
  }

  const dt = new Date(trimmed);
  return isNaN(dt.getTime()) ? null : dt;
}

/**
 * Format currency to Indian Rupee standard with 2 decimal places (e.g. ₹1,25,000.00)
 */
export function formatCurrency(amount: number | string | null | undefined, decimals = 2): string {
  const num = parseNumericInput(amount);
  const safeNum = num ?? 0;

  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(safeNum);
}

/**
 * Format plain numbers using Indian numbering grouping (e.g. 1,25,000 or 12.500)
 */
export function formatNumber(value: number | string | null | undefined, decimals = 0): string {
  const num = parseNumericInput(value);
  const safeNum = num ?? 0;

  return new Intl.NumberFormat("en-IN", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(safeNum);
}

/**
 * Format weight to standard 3-decimal MT Indian format (e.g. 12.500)
 */
export function formatWeightMT(value: number | string | null | undefined): string {
  return formatNumber(value, 3);
}

/**
 * Format date to constant UI display standard: DD MMM YYYY (e.g. 01 Apr 2026)
 */
export function formatDate(dateInput: string | Date | null | undefined): string {
  if (!dateInput) return "-";
  const date = parseDateSafe(dateInput);
  if (!date) return String(dateInput);

  const day = String(date.getDate()).padStart(2, "0");
  const month = SHORT_MONTHS[date.getMonth()];
  const year = date.getFullYear();

  return `${day} ${month} ${year}`;
}

/**
 * Format date to constant numeric print standard: DD-MM-YYYY (e.g. 01-04-2026)
 */
export function formatDateDMY(dateInput: string | Date | null | undefined): string {
  if (!dateInput) return "-";
  const date = parseDateSafe(dateInput);
  if (!date) return String(dateInput);

  const day = String(date.getDate()).padStart(2, "0");
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const year = date.getFullYear();

  return `${day}-${month}-${year}`;
}

/**
 * Format date and time (24h): DD MMM YYYY, HH:MM (e.g. 20 Sep 2026, 17:45)
 */
export function formatDateTime(dateInput: string | Date | null | undefined): string {
  if (!dateInput) return "-";
  const date = parseDateSafe(dateInput);
  if (!date) return String(dateInput);

  const day = String(date.getDate()).padStart(2, "0");
  const month = SHORT_MONTHS[date.getMonth()];
  const year = date.getFullYear();
  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");

  return `${day} ${month} ${year}, ${hours}:${minutes}`;
}

/**
 * Format date and time in 12-hour format: DD MMM YYYY, hh:mm AM/PM (e.g. 19 Oct 2026, 11:55 AM)
 */
export function formatDateTime12h(dateInput: string | Date | null | undefined): string {
  if (!dateInput) return "-";
  const date = parseDateSafe(dateInput);
  if (!date) return String(dateInput);

  const day = String(date.getDate()).padStart(2, "0");
  const month = SHORT_MONTHS[date.getMonth()];
  const year = date.getFullYear();
  let hours = date.getHours();
  const ampm = hours >= 12 ? "PM" : "AM";
  hours = hours % 12;
  hours = hours ? hours : 12;
  const strHours = String(hours).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");

  return `${day} ${month} ${year}, ${strHours}:${minutes} ${ampm}`;
}

/**
 * Letter-by-letter prefix search: returns true if query is empty or any candidate starts with trimmed lowercase query.
 */
export function matchesPrefix(candidates: unknown | unknown[], query: string): boolean {
  const q = query.trim().toLowerCase();
  if (!q) return true;
  const list = Array.isArray(candidates) ? candidates : [candidates];
  return list.some((c) => {
    if (c === null || c === undefined) return false;
    return String(c).trim().toLowerCase().startsWith(q);
  });
}
