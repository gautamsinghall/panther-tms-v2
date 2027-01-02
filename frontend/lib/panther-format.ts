import { formatDate, formatDateTime12h } from "@/lib/utils";

const UPPER_PRESERVE = new Set([
  "HO",
  "H.O",
  "H.O.",
  "LLP",
  "GST",
  "GSTIN",
  "PAN",
  "IRN",
  "RC",
  "DL",
  "SIM",
  "GPS",
  "LR",
  "GR",
  "HC",
  "OTC",
  "POD",
  "TDS",
  "SAC",
  "HSN",
  "EWB",
  "NEFT",
  "RTGS",
  "IMPS",
  "UPI",
  "IFSC",
  "USA",
  "UK",
  "UAE",
  "NCR",
  "MT",
  "KG",
  "DR",
  "CR",
]);

const MIXED_PRESERVE: Record<string, string> = {
  "pvt.": "Pvt.",
  "pvt": "Pvt.",
  "ltd.": "Ltd.",
  "ltd": "Ltd.",
  "co.": "Co.",
  "inc.": "Inc.",
  "m/s": "M/s",
  "llp": "LLP",
  "ho": "HO",
  "h.o": "H.O",
  "h.o.": "H.O.",
  "s.v": "S.V",
  "dr.": "Dr.",
  "mr.": "Mr.",
  "mrs.": "Mrs.",
  "shri": "Shri",
  "and": "and",
  "of": "of",
  "for": "for",
  "the": "the",
  "in": "in",
};

const LOWER_PARTICLES = new Set(["and", "of", "for", "the", "in", "at", "by", "to", "on"]);

function formatToken(token: string, index: number): string {
  if (!token) return token;
  // Preserve punctuation-only or dash tokens
  if (/^[^a-zA-Z0-9]+$/.test(token)) return token;

  // Handle parenthesized tokens like (INDIA) -> (India)
  if (token.startsWith("(") && token.endsWith(")") && token.length > 2) {
    return `(${formatToken(token.slice(1, -1), index)})`;
  }

  const lower = token.toLowerCase();
  const upper = token.toUpperCase();

  if (MIXED_PRESERVE[lower]) {
    if (index === 0 && LOWER_PARTICLES.has(lower)) {
      return lower.charAt(0).toUpperCase() + lower.slice(1);
    }
    return MIXED_PRESERVE[lower];
  }
  if (UPPER_PRESERVE.has(upper)) {
    return upper;
  }

  // Handle slash or dotted initials like M/S or S.V or A.B.C
  if (token.includes("/") && token.length <= 5) {
    const parts = token.split("/");
    if (parts.every((p) => p.length <= 2)) {
      return parts.map((p, idx) => (idx === 0 ? p.toUpperCase() : p.toLowerCase())).join("/");
    }
  }
  if (/^[a-zA-Z](\.[a-zA-Z])+\.?$/.test(token)) {
    return token.toUpperCase();
  }

  // Short 2-4 char acronym with no vowels if already uppercase in source (e.g. TPAC)
  if (token === upper && /^[A-Z]{2,4}$/.test(token) && !/[AEIOU]/.test(token)) {
    return token;
  }
  if (token === upper && token === "TPAC") {
    return "TPAC";
  }

  return lower.charAt(0).toUpperCase() + lower.slice(1);
}

/**
 * Display-only Title Case for company, party, and place names.
 * Never alters stored data. Preserves legal suffixes (Pvt. Ltd., LLP, HO) and acronyms.
 */
export function toTitleCase(input?: string | null): string {
  if (input === null || input === undefined) return "—";
  const trimmed = String(input).trim();
  if (!trimmed) return "—";

  // If the string already has intentional mixed case (both upper and lower), keep it tidy unless all caps
  const hasLower = /[a-z]/.test(trimmed);
  const hasUpper = /[A-Z]/.test(trimmed);
  if (hasLower && hasUpper) {
    return trimmed
      .replace(/\bPvt\s+Ltd\b\.?/gi, "Pvt. Ltd.")
      .replace(/\bPrivate\s+Limited\b/gi, "Private Limited")
      .replace(/\bLlp\b/g, "LLP");
  }

  return trimmed
    .split(/\s+/)
    .map((word, idx) => formatToken(word, idx))
    .join(" ");
}

/**
 * Standard date display: "18 Apr 2026" or "—" when missing.
 */
export function formatPtDate(dateInput?: string | Date | null): string {
  if (!dateInput) return "—";
  const out = formatDate(dateInput);
  return out === "-" ? "—" : out;
}

/**
 * Standard date + time display: "18 Apr 2026, 4:30 PM" or "—" when missing.
 */
export function formatPtDateTime(dateInput?: string | Date | null): string {
  if (!dateInput) return "—";
  const out = formatDateTime12h(dateInput);
  return out === "-" ? "—" : out;
}

/**
 * Weight display: 1 decimal MT ("6.0 MT") or "—" when null/undefined/NaN/<=0.
 */
export function formatPtWeightMT(value?: number | string | null): string {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "number" ? value : parseFloat(String(value).replace(/,/g, ""));
  if (isNaN(num) || num <= 0) return "—";
  return `${new Intl.NumberFormat("en-IN", { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(num)} MT`;
}

/**
 * Indian integer count formatting ("1,328") or "—" when missing.
 */
export function formatPtCount(value?: number | string | null): string {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "number" ? value : Number(String(value).replace(/,/g, ""));
  if (isNaN(num)) return "—";
  return new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(num);
}

/**
 * Indian Rupee formatting ("₹1,25,000.00" or "-₹1,25,000.00").
 */
export function formatPtMoney(value?: number | string | null, decimals = 2): string {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "number" ? value : parseFloat(String(value).replace(/,/g, ""));
  if (isNaN(num)) return "—";
  const abs = Math.abs(num);
  const formatted = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(abs);
  return num < 0 ? `-${formatted}` : formatted;
}

/**
 * Compute overdue/due-soon delta in whole calendar days relative to today.
 * Positive = overdue days; 0 or negative = days remaining.
 */
export function getDueDeltaDays(dueDate?: string | Date | null): number | null {
  if (!dueDate) return null;
  const dt = dueDate instanceof Date ? dueDate : new Date(String(dueDate));
  if (isNaN(dt.getTime())) return null;
  const now = new Date();
  const todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  const dueUtc = Date.UTC(dt.getFullYear(), dt.getMonth(), dt.getDate());
  return Math.round((todayUtc - dueUtc) / 86_400_000);
}
