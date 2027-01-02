"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChevronRight, Home } from "lucide-react";
import { Button } from "@/components/ui/button";
import { PrimaryActionButton } from "@/components/ui/primary-action-button";
import { cn } from "@/lib/utils";
import { getStoredAuth, useIsAllOfficesViewOnly, isMutatingActionNode } from "@/lib/auth";

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

export interface PageHeaderAction {
  label: string;
  icon?: React.ReactNode | React.ComponentType<{ className?: string }>;
  onClick?: () => void;
  href?: string;
  variant?: "primary" | "secondary" | "outline" | "ghost" | "danger" | "destructive";
  disabled?: boolean;
  allowInViewOnly?: boolean;
}

function renderActionIcon(icon?: React.ReactNode | React.ComponentType<{ className?: string }>) {
  if (!icon) return null;
  if (React.isValidElement(icon)) return icon;
  if (typeof icon === "function" || typeof icon === "object") {
    const IconComp = icon as React.ComponentType<{ className?: string }>;
    return <IconComp className="w-4 h-4" />;
  }
  return null;
}

function cleanActionLabel(label?: string): string {
  if (!label) return "";
  return label.replace(/^\+\s*/, "").trim();
}

const MODULE_TITLES: Record<string, { label: string; defaultHref: string }> = {
  transport: { label: "Transport", defaultHref: "/transport" },
  "transport-reports": { label: "Transport Reports", defaultHref: "/transport-reports/lr-register" },
  accounts: { label: "Accounts", defaultHref: "/accounts" },
  einvoicing: { label: "E-Invoicing", defaultHref: "/einvoicing/generate-irn" },
  misc: { label: "Misc (Masters)", defaultHref: "/misc/primary-group" },
  reports: { label: "Financial Reports", defaultHref: "/reports/daybook" },
  statements: { label: "Statements", defaultHref: "/statements/gst-output" },
  fleet: { label: "Fleet Management", defaultHref: "/fleet/trip-expense" },
  settings: { label: "Settings", defaultHref: "/settings/series-master" },
  general: { label: "General", defaultHref: "/general/billing-client" },
  company: { label: "Company Settings", defaultHref: "/company/details" },
  profile: { label: "Profile", defaultHref: "/profile/account" },
  tracking: { label: "Tracking", defaultHref: "/tracking/fastag" },
};

const SUBROUTE_TITLES: Record<string, string> = {
  "lr-booking": "Lorry Receipts (GR / LR)",
  jobs: "Trip Orders & Jobs",
  "hire-challan": "Hire Challans",
  "own-truck-challan": "Own Truck Challan (OTC)",
  "market-vehicles": "Market Vehicles",
  "company-vehicles": "Company Vehicles",
  drivers: "Manage Drivers",
  "vehicle-owners": "Vehicle Owners",
  "arrival-reports": "Arrival Reports",
  "pod-records": "POD Records",
  "loading-slip": "Loading Slip",
  "eway-bill": "E-Way Bills",
  tracking: "Sim Based Tracking",
  gps: "GPS Tracking",
  sim: "SIM Based Tracking",
  fastag: "FASTag Tracking",
  "transport-invoice": "Transport Invoices",
  "general-invoice": "General Invoices",
  "proforma-invoice": "Proforma Invoices",
  "normal-purchase": "Normal Purchase",
  "general-purchase": "General Purchase",
  "receipt-voucher": "Receipt Vouchers",
  "payment-voucher": "Payment Vouchers",
  "contra-voucher": "Contra Vouchers",
  "credit-debit-notes": "Credit / Debit Notes",
  "fastag-ledger": "Fastag Ledger",
  "lr-register": "LR Register",
  "invoice-register": "Invoice Register",
  "hc-register": "Hire Challan Register",
  "pending-hc": "Pending HC Report",
  "otc-register": "OTC Register",
  "pending-otc": "Pending OTC Report",
  unbilled: "Unbilled Reports",
  "arrival-register": "Arrival Register",
  "unused-series": "Unused Series",
  "generate-irn": "Generate IRN",
  "irn-list": "IRN Generated List",
  "cancel-irn": "Cancel IRN",
  taxpayer: "Taxpayer Verification",
  "primary-group": "Primary Groups",
  "group-in-primary": "Groups in Primary",
  subgroup: "Subgroups",
  "employee-management": "Employee Management",
  "employee-master": "Employee Master",
  "employee-imprest": "Employee Imprest",
  "charge-head": "Charge Heads",
  "tax-category": "Tax Categories",
  daybook: "Daybook",
  ledger: "Ledger",
  "trial-balance": "Trial Balance",
  "balance-sheet": "Balance Sheet",
  "profit-loss": "Profit & Loss",
  "sales-register": "Sales Register",
  "purchase-register": "Purchase Register",
  "bank-reconciliation": "Bank Reconciliation",
  "special-report": "Special Report",
  "gst-output": "GST Output",
  "gst-input": "GST Input",
  "os-debtor": "O/S Debtor",
  "os-creditor": "O/S Creditor",
  "tds-payable": "TDS Payable",
  "tds-return": "TDS Return",
  "opening-balance": "Opening Balance",
  "trip-expense": "Trip Expense",
  "trip-advance": "Trip Advance",
  "driver-settlement": "Driver Settlement",
  "fastag-expense": "FASTag Expense",
  "fastag-import": "Import FASTag Statement",
  "trip-expense-register": "Trip Expense Register",
  "truck-pnl": "Truck-Wise P&L",
  "driver-ledger": "Driver-Wise Ledger",
  "trip-profitability": "Trip Profitability & Benchmark",
  "vehicle-health": "Vehicle Health",
  documents: "Vehicle Documents",
  tyre: "Tyre Management",
  service: "Repair & Service",
  users: "Users",
  roles: "Roles & Permissions",
  "series-master": "Series Master",
  activity: "Activity Log",
  "billing-client": "Billing Clients",
  consignee: "Consignees",
  consigner: "Consignors",
  vendor: "Vendor Master",
  location: "Locations",
  industry: "Industries",
  "group-company": "Group Companies",
  unit: "Units",
  "packing-method": "Methods of Packing",
  "load-type": "Load Types",
  details: "Company Details",
  nature: "Company Nature",
  branches: "Branches & Offices",
  "api-center": "API Center",
  account: "Account Profile",
  email: "Email Settings",
  "change-password": "Change Password",
  "monthly-pnl": "Monthly P&L",
};

export interface PageHeaderProps {
  title: React.ReactNode;
  description?: string;
  breadcrumbs?: BreadcrumbItem[];
  badge?: React.ReactNode;
  primaryAction?: PageHeaderAction;
  secondaryActions?: PageHeaderAction[];
  actions?: React.ReactNode;
  children?: React.ReactNode;
  className?: string;
}

/**
 * Standardized Enterprise Header Pattern:
 * Shared route-driven breadcrumbs + Page Title + Status Badge + Action CTAs
 */
export function PageHeader({
  title,
  description,
  badge,
  primaryAction,
  secondaryActions = [],
  actions,
  children,
  className,
}: PageHeaderProps) {
  const isViewOnly = useIsAllOfficesViewOnly();
  const pathname = usePathname() || "";
  const firstSeg = pathname.split("/").filter(Boolean)[0] || "";
  const modLabel = (MODULE_TITLES[firstSeg]?.label || "OPERATIONS").toUpperCase();

  return (
    <div className={cn("pt-table-root space-y-3 pb-3", className)}>
      {/* Main Title & Action Row */}
      <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-4">
        <div className="min-w-0 flex-1 space-y-1.5">
          <div className="inline-flex items-center gap-2 text-[12px] font-extrabold tracking-[0.22em] uppercase text-[var(--pt-blue)] whitespace-nowrap">
            <span>PANTHER TMS</span>
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--pt-amber)] shrink-0" aria-hidden="true" />
            <span>{modLabel}</span>
          </div>
          <div className="flex items-center gap-3 flex-wrap">
            <h1 className="text-[28px] sm:text-[34px] xl:text-[38px] 2xl:text-[40px] font-extrabold tracking-[-0.02em] leading-[1.1] text-[var(--pt-text)]">
              {title}
            </h1>
            {badge}
          </div>
          {description && (
            <p className="text-[14.5px] leading-relaxed text-[var(--pt-muted)] mt-1">
              {description}
            </p>
          )}
        </div>

        {/* Action Buttons */}
        {(primaryAction || secondaryActions.length > 0 || actions) && (
          <div className="flex items-center gap-2.5 flex-wrap shrink-0 print:hidden">
            {secondaryActions.map((action, idx) => {
              const secLocked =
                isViewOnly &&
                !action.allowInViewOnly &&
                (action.variant === "danger" || action.variant === "destructive" || isMutatingActionNode(action.label));
              const isSecDisabled = Boolean(action.disabled || secLocked);
              return (
                <Button
                  key={idx}
                  variant={action.variant || "secondary"}
                  size="md"
                  allowInViewOnly={action.allowInViewOnly}
                  disabled={isSecDisabled}
                  onClick={isSecDisabled ? undefined : action.onClick}
                  title={secLocked ? "View-Only Mode: Select a specific issuing office to make changes" : undefined}
                  className={cn(
                    "pt-focus-ring h-[46px] px-4 rounded-[var(--pt-radius-control)] border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] hover:text-[var(--pt-text)] text-[13.5px] font-bold shadow-xs",
                    secLocked && "opacity-45 grayscale cursor-not-allowed pointer-events-none"
                  )}
                >
                  {action.href && !isSecDisabled ? (
                    <Link href={action.href} className="inline-flex items-center gap-2">
                      {renderActionIcon(action.icon)}
                      <span>{cleanActionLabel(action.label)}</span>
                    </Link>
                  ) : (
                    <>
                      {renderActionIcon(action.icon)}
                      <span>{cleanActionLabel(action.label)}</span>
                    </>
                  )}
                </Button>
              );
            })}

            {primaryAction && (
              <PrimaryActionButton
                size="default"
                allowInViewOnly={primaryAction.allowInViewOnly}
                disabled={primaryAction.disabled}
                onClick={primaryAction.onClick as ((e: React.MouseEvent<HTMLButtonElement>) => void) | undefined}
                href={primaryAction.href}
                className="pt-primary-btn h-[46px] px-5 rounded-[var(--pt-radius-control)] text-[14px] font-bold"
                icon={
                  primaryAction.icon
                    ? () => <>{renderActionIcon(primaryAction.icon)}</>
                    : null
                }
              >
                {cleanActionLabel(primaryAction.label)}
              </PrimaryActionButton>
            )}

            {actions}
          </div>
        )}
      </div>

      {children && <div className="pt-2">{children}</div>}
    </div>
  );
}
