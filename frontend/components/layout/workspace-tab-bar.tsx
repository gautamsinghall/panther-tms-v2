"use client";

import React, { useEffect } from "react";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import {
  Table,
  PlusCircle,
  X,
  Truck,
  FileText,
  FileSpreadsheet,
  FileCheck2,
  Users,
  Car,
  Key,
  CalendarCheck,
  CheckSquare,
  FileSignature,
  QrCode,
  Navigation,
  Radio,
  Compass,
  Building2,
  MapPin,
  Factory,
  Scale,
  Package,
  Receipt,
  Calculator,
  Layers,
  BarChart3,
  ShieldCheck,
  UserCog,
  Sliders,
  History,
  Coins,
  Wallet,
  CreditCard,
  ShoppingBag,
  ShoppingCart,
  Zap,
  ListOrdered,
  LayoutDashboard,
  LucideIcon,
  BookOpen,
  Mail,
} from "lucide-react";
import { useWorkspaceTabs } from "@/lib/workspace-tabs-context";
import { cn } from "@/lib/utils";

interface RouteInfo {
  title: string;
  icon: LucideIcon;
}

const ROUTE_INFO_MAP: Record<string, RouteInfo> = {
  "/": { title: "Overview Dashboard", icon: LayoutDashboard },
  "/ledger": { title: "Ledger", icon: BookOpen },

  // General
  "/general/billing-client": { title: "Billing Client", icon: Building2 },
  "/general/consignee": { title: "Consignee", icon: Users },
  "/general/consigner": { title: "Consigner", icon: Building2 },
  "/general/location": { title: "Location", icon: MapPin },
  "/general/industry": { title: "Industry", icon: Factory },
  "/general/group-company": { title: "Group Company", icon: Building2 },
  "/general/unit": { title: "Unit", icon: Scale },
  "/general/packing-method": { title: "Method of Packing", icon: Package },
  "/general/load-type": { title: "Load Type", icon: Layers },

  // Transport
  "/transport/jobs": { title: "Job Creation", icon: FileText },
  "/transport/lr-booking": { title: "Lorry Receipts (GR / LR)", icon: FileText },
  "/transport/lr-booking/status": { title: "Shipment Status", icon: Truck },
  "/transport/lr-status": { title: "Shipment Status", icon: Truck },
  "/transport/hire-challan": { title: "Hire Challans", icon: FileSpreadsheet },
  "/transport/drivers": { title: "Manage Driver", icon: Users },
  "/transport/company-vehicles": { title: "Company Vehicle", icon: Truck },
  "/transport/market-vehicles": { title: "Market Vehicle", icon: Car },
  "/transport/vehicle-owners": { title: "Vehicle Owner", icon: Key },
  "/transport/arrival-reports": { title: "Arrival Report", icon: CalendarCheck },
  "/transport/pod-records": { title: "POD Records", icon: CheckSquare },
  "/transport/loading-slip": { title: "Loading Slip", icon: FileSignature },
  "/transport/eway-bill": { title: "Update E-Way", icon: QrCode },

  // Tracking
  "/tracking/fastag": { title: "FASTag Tracking", icon: Navigation },
  "/tracking/sim": { title: "Sim Based Tracking", icon: Radio },
  "/tracking/gps": { title: "GPS Tracking", icon: Compass },

  // Transport Reports
  "/transport-reports/lr-register": { title: "LR Booking Register", icon: FileSpreadsheet },
  "/transport-reports/invoice-register": { title: "Invoice Register", icon: Receipt },
  "/transport-reports/lr-client-wise": { title: "LR Client-Wise", icon: Users },
  "/transport-reports/hc-register": { title: "Hire Challan Register", icon: FileSpreadsheet },
  "/transport-reports/pending-hc": { title: "Pending HC Report", icon: FileSpreadsheet },
  "/transport-reports/otc-register": { title: "OTC Register", icon: FileSpreadsheet },
  "/transport-reports/pending-otc": { title: "Pending OTC Report", icon: FileSpreadsheet },
  "/transport-reports/unbilled": { title: "Unbilled Reports", icon: FileSpreadsheet },
  "/transport-reports/arrival-register": { title: "Arrival Report Register", icon: CalendarCheck },
  "/transport-reports/unused-series": { title: "Unused GR/LR Series", icon: Layers },

  // E-Invoicing
  "/einvoicing/generate-irn": { title: "Generate IRN", icon: Zap },
  "/einvoicing/irn-list": { title: "IRN Generated List", icon: ListOrdered },
  "/einvoicing/cancel-irn": { title: "Cancel IRN", icon: Layers },
  "/einvoicing/taxpayer": { title: "Taxpayer Details", icon: Building2 },

  // Accounts
  "/accounts/transport-invoice": { title: "Transport Invoice", icon: Receipt },
  "/accounts/general-invoice": { title: "General Invoice", icon: Receipt },
  "/accounts/proforma-invoice": { title: "Proforma Invoice", icon: Receipt },
  "/accounts/normal-purchase": { title: "Normal Purchase", icon: ShoppingBag },
  "/accounts/general-purchase": { title: "General Purchase", icon: ShoppingCart },
  "/accounts/receipt-voucher": { title: "Receipt Voucher", icon: Calculator },
  "/accounts/payment-voucher": { title: "Payment Voucher", icon: Calculator },
  "/accounts/contra-voucher": { title: "Contra Voucher", icon: Calculator },
  "/accounts/credit-debit-notes": { title: "Credit / Debit Note", icon: Coins },
  "/accounts/fastag-ledger": { title: "Fastag Ledger", icon: CreditCard },
  "/accounts/master-ledger": { title: "Master Ledger", icon: BookOpen },

  // Misc Masters
  "/misc/primary-group": { title: "Primary Group", icon: Layers },
  "/misc/group-in-primary": { title: "Group in Primary", icon: Layers },
  "/misc/subgroup": { title: "Subgroup in Group", icon: Layers },
  "/misc/charge-head": { title: "Charge Head", icon: Layers },
  "/misc/tax-category": { title: "Tax Category", icon: Layers },

  // Employee Management
  "/employee-management/employee-master": { title: "Employee Master", icon: Users },
  "/employee-management/employee-imprest": { title: "Employee Imprest", icon: Wallet },

  // Fleet Management
  "/fleet/trip-advance": { title: "Trip Advance", icon: Wallet },
  "/fleet/trip-expense": { title: "Trip Expense", icon: Receipt },
  "/fleet/fastag-expense": { title: "FASTag Expense", icon: CreditCard },
  "/fleet/fastag-import": { title: "Import FASTag Statement", icon: FileSpreadsheet },
  "/fleet/trip-expense-register": { title: "Trip Expense Register", icon: FileSpreadsheet },

  // Reports
  "/reports/account-dashboard": { title: "Account Dashboard", icon: BarChart3 },
  "/reports/daybook": { title: "Daybook", icon: BarChart3 },
  "/reports/ledger": { title: "Ledger", icon: BarChart3 },
  "/reports/trial-balance": { title: "Trial Balance", icon: BarChart3 },
  "/reports/balance-sheet": { title: "Balance Sheet", icon: BarChart3 },
  "/reports/profit-loss": { title: "Profit & Loss", icon: BarChart3 },
  "/reports/sales-register": { title: "Sales Register", icon: BarChart3 },
  "/reports/purchase-register": { title: "Purchase Register", icon: BarChart3 },
  "/reports/bank-reconciliation": { title: "Bank Reconciliation", icon: BarChart3 },
  "/reports/special-report": { title: "Special Report", icon: BarChart3 },

  // Statements
  "/statements/gst-output": { title: "GST Output", icon: FileSpreadsheet },
  "/statements/gst-input": { title: "GST Input", icon: FileSpreadsheet },
  "/statements/os-debtor": { title: "O/S Debtor", icon: Users },
  "/statements/os-creditor": { title: "O/S Creditor", icon: Users },
  "/statements/tds-payable": { title: "TDS Payable", icon: Calculator },
  "/statements/tds-return": { title: "TDS Return", icon: Calculator },
  "/statements/opening-balance": { title: "Opening Balance Details", icon: Calculator },

  // Company Settings
  "/company/details": { title: "Company Details", icon: Building2 },
  "/company/branches": { title: "Issuing Offices", icon: Building2 },
  "/company/users": { title: "User Management", icon: UserCog },
  "/company/roles": { title: "Roles & Permissions", icon: ShieldCheck },

  // API Center
  "/api-center/eway-bill": { title: "E-Way Bill API", icon: FileSpreadsheet },
  "/api-center/gst": { title: "GST API", icon: Building2 },
  "/api-center/pan": { title: "PAN API", icon: FileCheck2 },
  "/api-center/fastag": { title: "FASTag Tracking API", icon: Navigation },
  "/api-center/sim": { title: "SIM Tracking API", icon: Radio },
  "/api-center/gps": { title: "GPS Tracking API", icon: Compass },

  // Settings
  "/settings/users": { title: "User Management", icon: UserCog },
  "/settings/roles": { title: "Roles & Permissions", icon: ShieldCheck },
  "/settings/series-master": { title: "Series Master", icon: Layers },
  "/settings/admin": { title: "Admin Setting", icon: Sliders },
  "/settings/activity": { title: "User Activity Log", icon: History },
  "/settings/email-settings": { title: "Email Settings", icon: Mail },
  "/profile/email": { title: "Email Settings", icon: Mail },
};

function formatRouteTitle(pathname: string): RouteInfo {
  const normalized = pathname
    ? pathname.replace(/^\/[a-z0-9]{10}/, "").replace(/^\/demo123456/, "").replace(/^\/demo/, "") || "/"
    : "/";
  if (ROUTE_INFO_MAP[normalized]) {
    return ROUTE_INFO_MAP[normalized];
  }
  const clean = normalized.replace(/^\//, "").split("/").pop() || "Records";
  const formatted = clean
    .split("-")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
  return { title: formatted, icon: Table };
}

export function WorkspaceTabBar() {
  const pathname = usePathname();
  const {
    activeTab,
    setActiveTab,
    formTabInfo,
    closeFormTab,
    isFormOpen,
    masterTabs,
    closeMasterTab,
  } = useWorkspaceTabs();

  const normalized = pathname
    ? pathname.replace(/^\/[a-z0-9]{10}/, "").replace(/^\/demo123456/, "").replace(/^\/demo/, "") || "/"
    : "/";

  const routeInfo = formatRouteTitle(pathname);
  const ListIcon = routeInfo.icon;

  const hasAnyMasterTab = masterTabs && masterTabs.length > 0;
  const isMasterTabActive = activeTab.startsWith("master-");

  // Global Escape key listener for master tabs
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isMasterTabActive) {
        closeMasterTab(activeTab);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [activeTab, isMasterTabActive, closeMasterTab]);

  if (normalized === "/" && !isFormOpen && !hasAnyMasterTab) {
    return null;
  }

  return (
    <div className="h-10 sm:h-11 border-b border-slate-200/90 dark:border-[#22232E] bg-[#F1F5F9]/90 dark:bg-[#12131A] px-2.5 sm:px-4 pt-1 sm:pt-1.5 flex items-center justify-between select-none shrink-0 min-w-0 print:hidden">
      {/* Tab Items List */}
      <div className="flex items-center gap-1.5 min-w-0 overflow-x-auto overflow-y-hidden no-scrollbar">
        {/* Tab 1: Module Records / List Tab */}
        <button
          type="button"
          onClick={() => setActiveTab("list")}
          className={cn(
            "group relative flex items-center gap-2 px-3.5 py-1.5 text-xs font-semibold rounded-t-lg transition-all duration-150 border-t border-l border-r cursor-pointer shrink-0",
            activeTab === "list"
              ? "bg-[#F8FAFC] dark:bg-[#1A1D2B] text-slate-900 dark:text-white border-slate-200/90 dark:border-[#2E3150] shadow-2xs -mb-px z-10 font-bold"
              : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200/50 dark:hover:bg-[#1E2130] border-transparent"
          )}
          title={`View ${routeInfo.title} records`}
        >
          {activeTab === "list" && (
            <motion.span
              layoutId="activeWorkspaceTabIndicator"
              className="absolute bottom-0 left-0 right-0 h-[2px] bg-indigo-600 dark:bg-indigo-400 z-20"
              transition={{ type: "spring", stiffness: 500, damping: 35 }}
            />
          )}
          <ListIcon className={cn("w-3.5 h-3.5 shrink-0", activeTab === "list" ? "text-indigo-600 dark:text-indigo-400" : "text-slate-400 group-hover:text-slate-600")} />
          <span className="truncate max-w-[120px] sm:max-w-[200px]">{routeInfo.title}</span>

          {/* Indicator dot if form draft is active in background */}
          {(isFormOpen || hasAnyMasterTab) && activeTab === "list" && (
            <span
              className="flex h-2 w-2 relative ml-0.5"
              title="Work in progress is open in background tabs"
            >
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-indigo-600" />
            </span>
          )}
        </button>

        {/* Tab 2: Full Screen Creation / Form Tab (displayed when user opens New / Add) */}
        {isFormOpen && (
          <div
            onClick={() => setActiveTab("form")}
            className={cn(
              "group relative flex items-center gap-2 pl-3.5 pr-2 py-1.5 text-xs font-semibold rounded-t-lg transition-all duration-150 border-t border-l border-r cursor-pointer shrink-0 animate-in fade-in slide-in-from-left-2 duration-150",
              activeTab === "form"
                ? "bg-[#F8FAFC] dark:bg-[#1A1D2B] text-indigo-700 dark:text-indigo-400 border-slate-200/90 dark:border-[#2E3150] shadow-2xs -mb-px z-10 font-bold"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200/50 dark:hover:bg-[#1E2130] border-transparent"
            )}
            title={formTabInfo?.title || "New Entry Form"}
          >
            {activeTab === "form" && (
              <motion.span
                layoutId="activeWorkspaceTabIndicator"
                className="absolute bottom-0 left-0 right-0 h-[2px] bg-indigo-600 dark:bg-indigo-400 z-20"
                transition={{ type: "spring", stiffness: 500, damping: 35 }}
              />
            )}
            {formTabInfo?.icon ? (
              React.isValidElement(formTabInfo.icon) ? (
                formTabInfo.icon
              ) : (
                React.createElement(formTabInfo.icon, {
                  className: "w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400 shrink-0",
                })
              )
            ) : (
              <PlusCircle className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400 shrink-0" />
            )}
            <span className="max-w-[120px] sm:max-w-[220px] truncate">
              {formTabInfo?.title || "New Entry Form"}
            </span>

            <span className="hidden sm:inline-block text-[10px] font-mono px-1.5 py-0.2 rounded bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-400 border border-indigo-200/70 dark:border-indigo-800/60 uppercase tracking-wider font-bold shrink-0">
              {formTabInfo?.badge || "Form Tab"}
            </span>

            {/* Close Form Tab Button */}
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                closeFormTab();
              }}
              title="Close tab (Esc)"
              className="p-1 rounded-md text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/30 transition-colors ml-0.5 cursor-pointer shrink-0"
              aria-label="Close tab"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        )}

        {/* Tab 3+: In-App Master Creation Tabs (opened from '+' dropdown icons) */}
        {masterTabs.map((tab) => {
          const isCurrentMaster = activeTab === tab.id;
          return (
            <div
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "group relative flex items-center gap-2 pl-3.5 pr-2 py-1.5 text-xs font-semibold rounded-t-lg transition-all duration-150 border-t border-l border-r cursor-pointer shrink-0 animate-in fade-in slide-in-from-left-2 duration-150",
                isCurrentMaster
                  ? "bg-[#F8FAFC] dark:bg-[#1A1D2B] text-indigo-700 dark:text-indigo-400 border-slate-200/90 dark:border-[#2E3150] shadow-2xs -mb-px z-10 font-bold"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200/50 dark:hover:bg-[#1E2130] border-transparent"
              )}
              title={tab.title}
            >
              {isCurrentMaster && (
                <motion.span
                  layoutId="activeWorkspaceTabIndicator"
                  className="absolute bottom-0 left-0 right-0 h-[2px] bg-indigo-600 dark:bg-indigo-400 z-20"
                  transition={{ type: "spring", stiffness: 500, damping: 35 }}
                />
              )}
              <PlusCircle className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400 shrink-0" />
              <span className="max-w-[120px] sm:max-w-[200px] truncate">
                {tab.title}
              </span>

              <span className="hidden sm:inline-block text-[10px] font-mono px-1.5 py-0.2 rounded bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-400 border border-indigo-200/70 dark:border-indigo-800/60 uppercase tracking-wider font-bold shrink-0">
                Master Tab
              </span>

              {/* Close Tab (X) Button */}
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  closeMasterTab(tab.id);
                }}
                title="Close tab (Esc)"
                className="p-1 rounded-md text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/30 transition-colors ml-0.5 cursor-pointer shrink-0"
                aria-label={`Close ${tab.title}`}
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          );
        })}
      </div>

      {/* Right: Quick Context Actions / Status */}
      <div className="flex items-center gap-2.5 shrink-0 pl-2">
        {(activeTab === "form" || isMasterTabActive) && (
          <span className="text-[11px] font-medium text-slate-500 hidden sm:flex items-center gap-1.5">
            <kbd className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-200/80 text-slate-600 border border-slate-300 font-semibold shadow-2xs">
              Esc
            </kbd>
            <span>to close</span>
          </span>
        )}

        {activeTab === "list" && (isFormOpen || hasAnyMasterTab) && (
          <button
            type="button"
            onClick={() => {
              if (hasAnyMasterTab) {
                setActiveTab(masterTabs[masterTabs.length - 1].id);
              } else {
                setActiveTab("form");
              }
            }}
            className="text-[11px] font-semibold text-indigo-700 hover:text-indigo-800 bg-indigo-50 hover:bg-indigo-100/90 px-2.5 py-1 rounded-lg border border-indigo-200/70 flex items-center gap-1 transition-colors cursor-pointer shadow-2xs"
          >
            <span>Resume Form Tab →</span>
          </button>
        )}
      </div>
    </div>
  );
}
