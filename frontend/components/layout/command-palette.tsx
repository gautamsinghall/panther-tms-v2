"use client";

import React, { useState, useEffect, useRef } from "react";
import { createPortal } from "react-dom";
import { useRouter } from "next/navigation";
import {
  Search,
  X,
  Truck,
  FileText,
  Receipt,
  Users,
  Building2,
  MapPin,
  Clock,
  ArrowRight,
  Shield,
  FileSpreadsheet,
  Settings,
  CreditCard,
  CheckCircle2,
  Percent,
  Layers,
  Loader2,
  BookOpen,
  ScanSearch,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { apiClient } from "@/lib/api-client";
import { getWorkspaceUrl } from "@/lib/auth";
import { canAccessRoute } from "@/lib/permissions";
import { ALL_NAVIGATION_MODULES } from "@/components/layout/sidebar";

interface CommandItem {
  id: string;
  title: string;
  description: string;
  category: string;
  href: string;
  icon: React.ReactNode;
  keywords?: string[];
}

const COMMAND_ITEMS: CommandItem[] = [
  // Transport Operations
  {
    id: "consignment-360",
    title: "Consignment 360° Traceability",
    description: "Search any LR or Job: full lifecycle, challan, tracking, invoices, and P&L",
    category: "Transport",
    href: "/transport/consignment-360",
    icon: <ScanSearch className="w-4 h-4 text-emerald-500" />,
    keywords: ["360", "consignment 360", "lr search", "job search", "trace", "lifecycle", "p&l", "linked", "search"],
  },
  {
    id: "lr-booking",
    title: "Book Lorry Receipt (LR / GR)",
    description: "Issue new consignment note, assign vehicle and driver",
    category: "Transport",
    href: "/transport/lr-booking",
    icon: <Truck className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["lr", "gr", "bilty", "consignment", "booking", "vehicle"],
  },
  {
    id: "jobs",
    title: "Job Orders & Dispatch",
    description: "Create cargo movement orders and customer dispatch plans",
    category: "Transport",
    href: "/transport/jobs",
    icon: <FileText className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["job", "order", "dispatch", "trip"],
  },
  {
    id: "hire-challan",
    title: "Hire Challans (Lorry Hire)",
    description: "Contract market trucks, calculate hire rates and advances",
    category: "Transport",
    href: "/transport/hire-challan",
    icon: <Truck className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["hc", "hire", "challan", "lorry", "market"],
  },
  {
    id: "loading-slip",
    title: "Loading Slip",
    description: "Issue loading slips, assign company or market trucks, and calculate freight totals",
    category: "Transport",
    href: "/transport/loading-slip",
    icon: <FileText className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["loading slip", "slip", "ls", "truck", "freight", "coordinator"],
  },
  {
    id: "eway-bill",
    title: "E-Way Bills Management",
    description: "Update Part-B vehicle numbers and monitor validity",
    category: "Transport",
    href: "/transport/eway-bill",
    icon: <FileText className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["eway", "bill", "part-b", "compliance"],
  },
  {
    id: "fastag-tracking",
    title: "FASTag Toll Checkpoint Tracking",
    description: "Real-time NETC toll plaza pings, road-following routes, and highway journey progress",
    category: "Tracking",
    href: "/tracking/fastag",
    icon: <Truck className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["fastag", "toll", "tracking", "netc", "route", "plaza", "highway"],
  },
  {
    id: "tracking",
    title: "Sim Based Tracking",
    description: "SIM cell-tower triangulation, driver consent, and fleet telemetry",
    category: "Tracking",
    href: "/tracking/sim",
    icon: <Clock className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["sim", "tracking", "cell tower", "gps", "telemetry", "location"],
  },
  {
    id: "company-vehicles",
    title: "Company Fleet Master",
    description: "Owned trucks, registration plates, RC, and fitness",
    category: "Transport",
    href: "/transport/company-vehicles",
    icon: <Truck className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["fleet", "company", "vehicle", "truck"],
  },
  {
    id: "drivers",
    title: "Driver Management",
    description: "Commercial driver profiles, licenses, and KYC",
    category: "Transport",
    href: "/transport/drivers",
    icon: <Users className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["driver", "license", "phone", "kyc"],
  },

  // Accounts & Billing
  {
    id: "transport-invoice",
    title: "Transport Invoices",
    description: "Generate customer GST freight billings from delivered LRs",
    category: "Accounts",
    href: "/accounts/transport-invoice",
    icon: <Receipt className="w-4 h-4 text-[#027A48]" />,
    keywords: ["invoice", "freight", "billing", "gst", "ti"],
  },
  {
    id: "receipt-voucher",
    title: "Receipt Vouchers",
    description: "Record payments collected from client consigners",
    category: "Accounts",
    href: "/accounts/receipt-voucher",
    icon: <Receipt className="w-4 h-4 text-[#027A48]" />,
    keywords: ["receipt", "collection", "payment", "bank", "cash"],
  },
  {
    id: "payment-voucher",
    title: "Payment Vouchers (ATH / BTH)",
    description: "Disburse driver advances and lorry owner balances",
    category: "Accounts",
    href: "/accounts/payment-voucher",
    icon: <CreditCard className="w-4 h-4 text-[#027A48]" />,
    keywords: ["payment", "ath", "bth", "advance", "diesel", "settlement"],
  },
  {
    id: "contra-voucher",
    title: "Contra Transfer Vouchers",
    description: "Internal bank-to-bank and cash-to-bank transfers",
    category: "Accounts",
    href: "/accounts/contra-voucher",
    icon: <CreditCard className="w-4 h-4 text-[#027A48]" />,
    keywords: ["contra", "transfer", "bank", "cash"],
  },
  {
    id: "normal-purchase",
    title: "Normal Purchase",
    description: "Fleet operating expenses, tyres, spares, fuel, and truck hire bills",
    category: "Accounts",
    href: "/accounts/normal-purchase",
    icon: <Receipt className="w-4 h-4 text-[#027A48]" />,
    keywords: ["normal purchase", "purchase", "fleet", "diesel", "spares", "tyres", "truck hire"],
  },
  {
    id: "general-purchase",
    title: "General Purchase",
    description: "Administrative overheads, office supplies, rent, software, and utilities",
    category: "Accounts",
    href: "/accounts/general-purchase",
    icon: <Receipt className="w-4 h-4 text-[#027A48]" />,
    keywords: ["general purchase", "office", "admin", "rent", "software", "utilities"],
  },
  {
    id: "fastag-import",
    title: "Import FASTag Statement",
    description: "Upload ICICI / Bank FASTag statements with double-entry ledger & reimbursement automation",
    category: "Transport",
    href: "/fleet/fastag-import",
    icon: <CreditCard className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["fastag import", "toll statement", "icici fastag", "reimbursement", "wallet"],
  },
  {
    id: "fastag-ledger",
    title: "Fastag Ledger",
    description: "Vehicle FASTag toll wallets and manual FASTag ledgers",
    category: "Accounts",
    href: "/accounts/fastag-ledger",
    icon: <CreditCard className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["fastag ledger", "vehicle fastag", "toll wallet", "fastag"],
  },
  {
    id: "master-ledger",
    title: "Master Ledger",
    description: "Automated ledgers for Billing Clients, Vendors, and Drivers",
    category: "Accounts",
    href: "/accounts/master-ledger",
    icon: <BookOpen className="w-4 h-4 text-[#4F46E5]" />,
    keywords: ["master ledger", "ledger", "client ledger", "vendor ledger", "driver ledger", "statement", "receivable", "payable"],
  },

  // General & Masters
  {
    id: "consigner",
    title: "Consigners (Shipper Clients)",
    description: "Commercial clients, contracted rates, and billing GSTIN",
    category: "Masters",
    href: "/general/consigner",
    icon: <Building2 className="w-4 h-4 text-[#B54708]" />,
    keywords: ["consigner", "client", "customer", "shipper"],
  },
  {
    id: "consignee",
    title: "Consignees (Receivers)",
    description: "Delivery destinations and receiver entity directory",
    category: "Masters",
    href: "/general/consignee",
    icon: <Building2 className="w-4 h-4 text-[#B54708]" />,
    keywords: ["consignee", "receiver", "destination"],
  },
  {
    id: "location",
    title: "Locations & Hubs",
    description: "Geographic corridors, hubs, and terminal facilities",
    category: "Masters",
    href: "/general/location",
    icon: <MapPin className="w-4 h-4 text-[#B54708]" />,
    keywords: ["location", "city", "hub", "origin", "destination", "state"],
  },
  {
    id: "load-type",
    title: "Load Types Master",
    description: "Carriage load types: FTL, LTL, Part Load, Parcel, ODC, Containerized",
    category: "Masters",
    href: "/general/load-type",
    icon: <Layers className="w-4 h-4 text-[#B54708]" />,
    keywords: ["load", "load type", "ftl", "ltl", "part load", "odc", "carriage"],
  },
  {
    id: "tax-category",
    title: "GST Tax Categories",
    description: "Indian GST slabs and Reverse Charge Mechanism (GTA RCM)",
    category: "Masters",
    href: "/misc/tax-category",
    icon: <Percent className="w-4 h-4 text-[#B54708]" />,
    keywords: ["tax", "gst", "rcm", "slab", "rate"],
  },

  // Reports
  {
    id: "account-dashboard",
    title: "Account Dashboard",
    description: "Sales, purchases, cash flow and financial position",
    category: "Reports",
    href: "/reports/account-dashboard",
    icon: <FileSpreadsheet className="w-4 h-4 text-[#175CD3]" />,
    keywords: ["account", "dashboard", "sales", "cash flow", "ratios"],
  },
  {
    id: "trial-balance",
    title: "Trial Balance Report",
    description: "Ledger debit and credit mathematical integrity verification",
    category: "Reports",
    href: "/reports/trial-balance",
    icon: <FileSpreadsheet className="w-4 h-4 text-[#175CD3]" />,
    keywords: ["trial", "balance", "debit", "credit", "ledger"],
  },
  {
    id: "daybook",
    title: "Daily Daybook Ledger",
    description: "Chronological transaction postings across all vouchers",
    category: "Reports",
    href: "/reports/daybook",
    icon: <FileSpreadsheet className="w-4 h-4 text-[#175CD3]" />,
    keywords: ["daybook", "daily", "journal", "entries"],
  },
  {
    id: "ledger",
    title: "General Account Ledger",
    description: "Detailed statement of account with running balances",
    category: "Reports",
    href: "/reports/ledger",
    icon: <FileSpreadsheet className="w-4 h-4 text-[#175CD3]" />,
    keywords: ["ledger", "statement", "account", "balance"],
  },

  // Company Settings & Team
  {
    id: "users",
    title: "User Management",
    description: "Employee logins, operator access, and account credentials",
    category: "Company Settings",
    href: "/company/users",
    icon: <Users className="w-4 h-4 text-[#667085]" />,
    keywords: ["user", "employee", "login", "password", "staff"],
  },
  {
    id: "roles",
    title: "Roles & Permissions Matrix",
    description: "Granular access rights across operations and accounts",
    category: "Company Settings",
    href: "/company/roles",
    icon: <Shield className="w-4 h-4 text-[#667085]" />,
    keywords: ["role", "permission", "security", "rbac", "access"],
  },
  {
    id: "activity",
    title: "Audit Trail & Activity Log",
    description: "Immutable chronological security log of system actions",
    category: "Settings",
    href: "/settings/activity",
    icon: <Clock className="w-4 h-4 text-[#667085]" />,
    keywords: ["audit", "log", "activity", "security", "history"],
  },
];

const COMMAND_META_BY_HREF = new Map(COMMAND_ITEMS.map((item) => [item.href, item]));

// Always use the sidebar's exact module names & group titles as single source of truth
const ALL_COMMAND_ITEMS: CommandItem[] = ALL_NAVIGATION_MODULES.flatMap((group) =>
  group.items.map((item) => {
    const meta = COMMAND_META_BY_HREF.get(item.href);
    return {
      id: `navigation-${group.id}-${item.feature || item.title}`,
      title: item.title,
      description: meta?.description || `${group.title} module`,
      category: group.title,
      href: item.href,
      icon: meta?.icon || <FileText className="w-4 h-4 text-[#4F46E5]" />,
      keywords: Array.from(
        new Set([group.title, item.feature, item.title, ...(meta?.keywords || [])].filter(Boolean) as string[])
      ),
    };
  })
);

export interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
}

export type SearchStatus = "idle" | "debouncing" | "loading" | "success" | "error";

export function CommandPalette({ isOpen, onClose }: CommandPaletteProps) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [mounted, setMounted] = useState(false);
  const [recordItems, setRecordItems] = useState<CommandItem[]>([]);
  const [searchStatus, setSearchStatus] = useState<SearchStatus>("idle");
  const [navVersion, setNavVersion] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const requestSeqRef = useRef<number>(0);

  useEffect(() => {
    setMounted(true);
    const syncNav = () => setNavVersion((v) => v + 1);
    window.addEventListener("panther_navigation_updated", syncNav);
    window.addEventListener("panther_auth_changed", syncNav);
    window.addEventListener("storage", syncNav);
    return () => {
      window.removeEventListener("panther_navigation_updated", syncNav);
      window.removeEventListener("panther_auth_changed", syncNav);
      window.removeEventListener("storage", syncNav);
    };
  }, []);

  const permittedItems = React.useMemo(
    () => ALL_COMMAND_ITEMS.filter((item) => canAccessRoute(item.href)),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [isOpen, navVersion]
  );

  const canSearchLrs = React.useMemo(
    () => canAccessRoute("/transport/lr-booking") || canAccessRoute("/transport/consignment-360"),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [isOpen, navVersion]
  );

  useEffect(() => {
    if (isOpen) {
      setQuery("");
      setSelectedIndex(0);
      setRecordItems([]);
      setSearchStatus("idle");
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [isOpen]);

  useEffect(() => {
    const trimmed = query.trim();
    if (!isOpen || trimmed.length < 2 || !canSearchLrs) {
      setRecordItems([]);
      setSearchStatus("idle");
      return;
    }

    // Set status to debouncing immediately so empty state doesn't flash
    setSearchStatus("debouncing");

    const controller = new AbortController();
    const currentSeq = ++requestSeqRef.current;

    const timer = window.setTimeout(async () => {
      // Check if sequence is still active before network call
      if (currentSeq !== requestSeqRef.current) return;
      setSearchStatus("loading");

      try {
        const results = await apiClient<any[]>(
          `/api/v1/transport/lrs-search?q=${encodeURIComponent(trimmed)}&limit=8`,
          { signal: controller.signal }
        );

        // Stale response guard
        if (currentSeq !== requestSeqRef.current) return;

        setRecordItems(
          results.map((lr) => ({
            id: `lr-record-${lr.id}`,
            title: lr.lr_number,
            description: [
              lr.consigner_name && lr.consignee_name
                ? `${lr.consigner_name} to ${lr.consignee_name}`
                : lr.consigner_name || lr.consignee_name,
              lr.vehicle_number,
              String(lr.status || "").replace(/_/g, " "),
            ]
              .filter(Boolean)
              .join(" • "),
            category: "LR Record" as const,
            href: `/transport/consignment-360?q=${encodeURIComponent(lr.lr_number)}`,
            icon: <ScanSearch className="w-4 h-4 text-emerald-600" />,
            keywords: [lr.lr_number, lr.vehicle_number, lr.consigner_name, lr.consignee_name].filter(Boolean),
          }))
        );
        setSearchStatus("success");
      } catch (error: any) {
        if (error?.name !== "AbortError") {
          if (currentSeq === requestSeqRef.current) {
            setRecordItems([]);
            setSearchStatus("error");
          }
        }
      }
    }, 250);

    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [isOpen, query, canSearchLrs]);

  const trimmedQuery = query.trim().toLowerCase();
  const scoreMatch = (item: CommandItem, q: string): number => {
    const t = item.title.toLowerCase();
    if (t === q) return 0;
    if (t.startsWith(q)) return 1;
    if (t.includes(q)) return 2;
    if (item.keywords?.some((k) => k.toLowerCase().includes(q))) return 3;
    if (item.category.toLowerCase().includes(q)) return 4;
    return 5;
  };

  // Filter permitted items matching query across title, description, category, and keywords
  const filteredItems = permittedItems.filter((item) => {
    if (!trimmedQuery) return true;
    return (
      item.title.toLowerCase().includes(trimmedQuery) ||
      item.description.toLowerCase().includes(trimmedQuery) ||
      item.category.toLowerCase().includes(trimmedQuery) ||
      (item.keywords && item.keywords.some((k) => k.toLowerCase().includes(trimmedQuery)))
    );
  }).sort((a, b) => (trimmedQuery ? scoreMatch(a, trimmedQuery) - scoreMatch(b, trimmedQuery) : 0));

  const allResults = query.trim().length >= 2 ? [...recordItems, ...filteredItems] : filteredItems;

  const handleSelect = (item: CommandItem) => {
    if (!canAccessRoute(item.href)) return;
    onClose();
    router.push(getWorkspaceUrl(item.href));
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((prev) => (prev + 1) % (allResults.length || 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((prev) => (prev - 1 + allResults.length) % (allResults.length || 1));
    } else if (e.key === "Enter" && allResults[selectedIndex]) {
      e.preventDefault();
      handleSelect(allResults[selectedIndex]);
    } else if (e.key === "Escape") {
      e.preventDefault();
      onClose();
    }
  };

  if (!isOpen || !mounted) return null;

  return createPortal(
    <div className="fixed inset-0 z-[99999] overflow-y-auto">
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-[#101828]/50 backdrop-blur-xs transition-opacity animate-in fade-in duration-150"
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Spotlight Dialog */}
      <div className="flex min-h-full items-start justify-center p-4 pt-8 sm:pt-14 [@media(min-height:760px)]:pt-24 text-center">
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="command-palette-title"
          className="relative w-full max-w-2xl transform overflow-hidden rounded-2xl bg-white dark:bg-[#12131A] text-left shadow-2xl border border-slate-200 dark:border-[#28293D] transition-all animate-in zoom-in-95 duration-150 flex flex-col max-h-[min(560px,84dvh)] z-10"
          onKeyDown={handleKeyDown}
        >
          {/* Top Search Input Bar */}
          <div className="flex items-center gap-3 px-4 py-3.5 border-b border-slate-200 dark:border-[#22232E] bg-white dark:bg-[#12131A]">
            <style dangerouslySetInnerHTML={{ __html: `
              #command-palette-search-input,
              #command-palette-search-input:focus,
              #command-palette-search-input:focus-visible,
              #command-palette-search-input:active {
                outline: none !important;
                outline-width: 0px !important;
                outline-style: none !important;
                outline-color: transparent !important;
                border: none !important;
                border-width: 0px !important;
                border-style: none !important;
                box-shadow: none !important;
                -webkit-box-shadow: none !important;
                -webkit-appearance: none !important;
                appearance: none !important;
              }
            `}} />
            <Search className="w-5 h-5 text-slate-400 dark:text-slate-500 shrink-0" />
            <input
              id="command-palette-search-input"
              aria-label="Search modules and records"
              ref={inputRef}
              type="text"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setSelectedIndex(0);
              }}
              placeholder="Search LR records or modules…"
              className="flex-1 bg-transparent text-sm text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 border-none outline-none ring-0 shadow-none focus:border-none focus:outline-none focus:ring-0 focus:shadow-none"
              style={{
                outline: "none",
                boxShadow: "none",
                border: "none",
                WebkitAppearance: "none",
              }}
            />
            {query ? (
              <button
                type="button"
                onClick={() => setQuery("")}
                className="p-1 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 rounded"
                aria-label="Clear search"
              >
                <X className="w-4 h-4" />
              </button>
            ) : (
              <kbd className="px-1.5 py-0.5 text-[10px] font-mono bg-slate-100 dark:bg-[#1A1A24] border border-slate-200 dark:border-[#303036] rounded text-slate-500 dark:text-slate-400">
                ESC
              </kbd>
            )}
          </div>

          {/* Results List */}
          <div className="flex-1 overflow-y-auto p-2 space-y-1 divide-y-0">
            <span id="command-palette-title" className="sr-only">Global search</span>
            {(searchStatus === "debouncing" || searchStatus === "loading") && allResults.length > 0 && (
              <div className="flex items-center gap-2 px-3 py-2 text-xs text-slate-500 dark:text-slate-400 bg-slate-50 dark:bg-white/5 rounded-lg mb-1" role="status">
                <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" />
                <span>Searching LR records for “{query}”…</span>
              </div>
            )}
            {(searchStatus === "debouncing" || searchStatus === "loading") && allResults.length === 0 ? (
              <div className="py-12 text-center text-xs text-slate-500 dark:text-slate-400 flex flex-col items-center justify-center gap-2" role="status">
                <Loader2 className="w-5 h-5 animate-spin text-indigo-600" />
                <span>Searching records and modules for “{query}”…</span>
              </div>
            ) : allResults.length === 0 ? (
              <div className="py-12 text-center text-xs text-slate-500 dark:text-slate-400">
                <Search className="w-8 h-8 text-slate-300 dark:text-slate-600 mx-auto mb-2" />
                {searchStatus === "error"
                  ? "Record search could not be loaded. Module results are still available."
                  : `No modules or LR records match “${query}”.`}
              </div>
            ) : (
              allResults.map((item, index) => {
                const isSelected = index === selectedIndex;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleSelect(item)}
                    onMouseEnter={() => setSelectedIndex(index)}
                    className={cn(
                      "w-full flex items-center justify-between p-3 rounded-xl text-left transition-colors cursor-pointer group border",
                      isSelected
                        ? "bg-indigo-50/90 dark:bg-indigo-950/70 border-indigo-200/80 dark:border-indigo-800/80 shadow-2xs"
                        : "bg-transparent border-transparent hover:bg-slate-50 dark:hover:bg-white/5"
                    )}
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <div
                        className={cn(
                          "p-2 rounded-lg border shrink-0 transition-colors",
                          isSelected
                            ? "bg-white dark:bg-indigo-900/60 border-indigo-200 dark:border-indigo-700 shadow-2xs"
                            : "bg-slate-50 dark:bg-[#181924] border-slate-200/80 dark:border-[#28293D]"
                        )}
                      >
                        {item.icon}
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <span
                            className={cn(
                              "text-xs font-semibold truncate",
                              isSelected
                                ? "text-indigo-950 dark:text-white"
                                : "text-slate-800 dark:text-slate-200"
                            )}
                          >
                            {item.title}
                          </span>
                          <span
                            className={cn(
                              "text-[10px] px-1.5 py-0.5 rounded font-medium shrink-0",
                              isSelected
                                ? "bg-indigo-100 dark:bg-indigo-900/60 text-indigo-700 dark:text-indigo-300 border border-indigo-200/60 dark:border-indigo-700/60"
                                : "bg-slate-100 dark:bg-white/10 text-slate-600 dark:text-slate-400 border border-slate-200/60 dark:border-white/10"
                            )}
                          >
                            {item.category}
                          </span>
                        </div>
                        <p
                          className={cn(
                            "text-[11px] mt-0.5 line-clamp-1 truncate",
                            isSelected
                              ? "text-indigo-700/90 dark:text-indigo-200/80"
                              : "text-slate-500 dark:text-slate-400"
                          )}
                        >
                          {item.description}
                        </p>
                      </div>
                    </div>

                    <ArrowRight
                      className={cn(
                        "w-4 h-4 shrink-0 transition-transform ml-2",
                        isSelected
                          ? "text-indigo-600 dark:text-indigo-400 translate-x-1"
                          : "text-slate-300 dark:text-slate-600 opacity-0 group-hover:opacity-100"
                      )}
                    />
                  </button>
                );
              })
            )}
          </div>

          {/* Footer Shortcuts */}
          <div className="px-4 py-2.5 border-t border-slate-200 dark:border-[#22232E] bg-slate-50 dark:bg-[#101014] flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
            <div className="flex items-center gap-3">
              <span className="flex items-center gap-1">
                <kbd className="px-1.5 py-0.5 bg-white dark:bg-[#1A1A24] border border-slate-200 dark:border-[#303036] rounded text-xs font-mono text-slate-700 dark:text-slate-300">↑</kbd>
                <kbd className="px-1.5 py-0.5 bg-white dark:bg-[#1A1A24] border border-slate-200 dark:border-[#303036] rounded text-xs font-mono text-slate-700 dark:text-slate-300">↓</kbd>
                <span>navigate</span>
              </span>
              <span className="flex items-center gap-1">
                <kbd className="px-2 py-0.5 bg-white dark:bg-[#1A1A24] border border-slate-200 dark:border-[#303036] rounded text-xs font-mono text-slate-700 dark:text-slate-300">↵</kbd>
                <span>open</span>
              </span>
            </div>
            <span className="text-xs text-slate-400 dark:text-slate-500">PantherTMS Quick Navigation</span>
          </div>
        </div>
      </div>
    </div>,
    document.body
  );
}
