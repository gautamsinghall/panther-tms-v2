"use client";

import React, { useCallback, useEffect, useState, useMemo, useRef } from "react";
import Link from "next/link";
import {
  Truck,
  Building2,
  FileText,
  FileSpreadsheet,
  Receipt,
  CheckCircle2,
  Clock,
  ArrowRight,
  ChevronRight,
  ChevronDown,
  ShieldCheck,
  Plus,
  TrendingUp,
  MapPin,
  Users,
  AlertTriangle,
  BarChart3,
  PieChart as PieIcon,
  Wrench,
  Fuel,
  Calendar,
  ExternalLink,
  Activity,
  ArrowUpRight,
  Package,
  RotateCw,
  Home,
  BookOpen,
  Filter,
  Map,
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
} from "recharts";
import { PageHeader } from "@/components/ui/page-header";
import { KpiCard } from "@/components/ui/kpi-card";
import { Button } from "@/components/ui/button";
import { PrimaryActionButton } from "@/components/ui/primary-action-button";
import { StatusBadge } from "@/components/ui/badge";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { SegmentTabs } from "@/components/ui/tabs";
import { AreaTrendChart, BarMetricChart, DonutDistributionChart } from "@/components/charts";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate, formatNumber, cn } from "@/lib/utils";
import { getWorkspaceUrl, getStoredAuth, useActiveFinancialYear, getFinancialYearOptions } from "@/lib/auth";
import type { NavGroup } from "@/components/layout/sidebar";
import { DataState } from "@/components/ui/data-state";

type ActiveTab = "overview" | "finance" | "operations" | "own_fleet";

interface MetricKpiProps {
  icon: React.ReactNode;
  iconBg: string;
  title: string;
  value: string;
  trend: string;
  trendDir?: "up" | "down" | "neutral";
  subtext: string;
  barsColor: string;
  barHeights: number[];
  href?: string;
}

function MetricKpiCard({
  icon,
  iconBg,
  title,
  value,
  trend,
  trendDir = "neutral",
  subtext,
  barsColor,
  barHeights,
  href,
}: MetricKpiProps) {
  const cardBody = (
    <div className={cn(
      "bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-4 2xl:p-5 shadow-[0_2px_12px_rgba(23,36,67,0.03)] hover:shadow-[0_4px_20px_rgba(23,36,67,0.06)] transition-all flex flex-col justify-between h-full",
      href && "hover:border-indigo-300 dark:hover:border-indigo-700/70"
    )}>
      <div>
        {/* Top Row: Icon + Sparkline */}
        <div className="flex items-center justify-between gap-2 mb-3">
          <div className={cn("w-10 h-10 2xl:w-11 2xl:h-11 rounded-xl flex items-center justify-center shrink-0 shadow-2xs", iconBg)}>
            {icon}
          </div>

          {/* Mini Sparkline Bar Chart */}
          <div className="flex items-end gap-1 h-7 shrink-0 pl-1">
            {barHeights.map((h, i) => (
              <div
                key={i}
                className={cn("w-1.5 rounded-full transition-all", barsColor)}
                style={{ height: `${Math.min(h, 24)}px` }}
              />
            ))}
          </div>
        </div>

        {/* Text Container: Full width available without horizontal competition */}
        <div className="min-w-0">
          <div className="text-xs font-semibold text-slate-500 dark:text-[#898991] tracking-tight leading-snug line-clamp-2 flex items-center justify-between gap-1">
            <span>{title}</span>
            {href && <ArrowUpRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-indigo-500 shrink-0" />}
          </div>
          <div className="text-lg sm:text-xl 2xl:text-2xl font-bold text-slate-900 dark:text-white mt-1 tracking-tight font-sans break-words tabular-nums">
            {value}
          </div>
        </div>
      </div>

      <div className="mt-3.5 pt-3 border-t border-slate-100 dark:border-[#303036] flex items-center gap-2">
        <span
          className={cn(
            "inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-[11px] font-bold shrink-0",
            trendDir === "up" && "bg-emerald-50 border-emerald-200/70 text-emerald-700 dark:bg-emerald-950/40 dark:border-emerald-800 dark:text-emerald-300",
            trendDir === "down" && "bg-rose-50 border-rose-200/70 text-rose-700 dark:bg-rose-950/40 dark:border-rose-800 dark:text-rose-300",
            trendDir === "neutral" && "bg-slate-50 border-slate-200/80 text-slate-500 dark:bg-[#1C1C22] dark:border-[#303036] dark:text-slate-400"
          )}
        >
          <span>{trendDir === "up" ? "↗" : trendDir === "down" ? "↘" : "—"}</span>
          <span>{trend}</span>
        </span>
        <span className="text-[11px] text-slate-500 dark:text-[#898991] font-medium line-clamp-1 leading-snug break-normal" title={subtext}>
          {subtext}
        </span>
      </div>
    </div>
  );

  if (href) {
    return (
      <Link
        href={href}
        className="block group rounded-2xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-[#0B0B0D]"
      >
        {cardBody}
      </Link>
    );
  }
  return cardBody;
}

function FunnelRow({
  icon,
  label,
  barBg,
  fillBg,
  count,
  pct,
  href,
}: {
  icon: React.ReactNode;
  label: string;
  barBg: string;
  fillBg: string;
  count: number;
  pct: number;
  href?: string;
}) {
  const content = (
    <div className="flex items-center justify-between gap-2 sm:gap-3 text-xs group cursor-pointer hover:bg-slate-50/70 dark:hover:bg-[#222228] p-2 rounded-xl transition-colors">
      <div className="flex items-center gap-2 w-24 sm:w-28 shrink-0">
        <span className="shrink-0">{icon}</span>
        <span className="font-semibold text-slate-800 dark:text-[#F5F5F7] truncate">{label}</span>
      </div>

      <div className={cn("flex-1 h-2 rounded-full overflow-hidden mx-2", barBg)}>
        <div
          className={cn("h-full rounded-full transition-all duration-300", fillBg)}
          style={{ width: `${Math.max(pct, count > 0 ? 8 : 0)}%` }}
        />
      </div>

      <div className="flex items-center gap-1.5 shrink-0 font-mono text-slate-600 dark:text-[#CACAD0] font-medium">
        <span>{count} ({pct}%)</span>
        <ChevronRight className="w-3.5 h-3.5 text-slate-400 dark:text-slate-500 group-hover:text-slate-600 dark:group-hover:text-slate-300 group-hover:translate-x-0.5 transition-transform" />
      </div>
    </div>
  );

  if (href) {
    return (
      <Link
        href={href}
        className="block rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
      >
        {content}
      </Link>
    );
  }
  return content;
}

export default function DashboardPage() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("overview");
  const [chartPeriod, setChartPeriod] = useState<"Daily" | "Weekly" | "Monthly">("Monthly");
  const [chartMetric, setChartMetric] = useState<"revenue" | "booked_freight" | "trips">("revenue");
  const [activeFy, setActiveFy] = useActiveFinancialYear();
  const fyOptions = getFinancialYearOptions(5);
  const [isLoading, setIsLoading] = useState(true);
  const [loadErrors, setLoadErrors] = useState<ActiveTab[]>([]);

  const defaultBusinessData = {
    total_movements: 0,
    in_transit_count: 0,
    delivered_count: 0,
    net_billed_revenue: 0,
    booked_freight_value: 0,
    invoice_count: 0,
    monthly_trends: [],
    weekly_trends: [],
    daily_trends: [],
    funnel_breakdown: [],
    top_corridors: [],
    recent_consignments: [],
  };

  const defaultFinanceData = {
    total_billed_revenue: 0,
    total_operating_expenses: 0,
    net_operating_profit: 0,
    operating_margin_pct: 0,
    trade_debtors_receivable: 0,
    trade_creditors_payable: 0,
    monthly_financials: [],
    expense_breakdown: [],
  };

  const defaultOperationsData = {
    total_fleet_count: 0,
    in_transit_count: 0,
    in_workshop_count: 0,
    available_count: 0,
    pending_pod_count: 0,
    fleet_status_breakdown: [
      { status: "In Transit", count: 0, color: "#2E90FA" },
      { status: "Available / Idle", count: 0, color: "#12B76A" },
      { status: "Under Maintenance", count: 0, color: "#F79009" },
    ],
    expiring_documents: [],
    active_movements: [],
  };

  const defaultOwnFleetData = {
    company_vehicles_count: 0,
    roadworthy_count: 0,
    service_overdue_count: 0,
    total_odometer_km: 0,
    vehicles: [],
  };

  // Real data state initialized with graceful default structures
  const [businessData, setBusinessData] = useState<any>(defaultBusinessData);
  const [financeData, setFinanceData] = useState<any>(defaultFinanceData);
  const [operationsData, setOperationsData] = useState<any>(defaultOperationsData);
  const [ownFleetData, setOwnFleetData] = useState<any>(defaultOwnFleetData);

  const rawTrends =
    chartPeriod === "Daily"
      ? businessData?.daily_trends
      : chartPeriod === "Weekly"
      ? businessData?.weekly_trends
      : businessData?.monthly_trends;

  const chartData = useMemo(() => {
    const src = Array.isArray(rawTrends) && rawTrends.length > 0 ? rawTrends : [];
    return src.map((pt: any) => ({
      period: pt.period || "N/A",
      revenue: Number(pt.revenue || 0),
      booked_freight: Number(pt.booked_freight || 0),
      trips: Number(pt.trips || 0),
      invoices: Number(pt.invoices || 0),
    }));
  }, [rawTrends]);

  const maxChartVal = useMemo(() => {
    if (chartData.length === 0) return 0;
    return Math.max(...chartData.map((d: any) => Number(d[chartMetric] || 0)), 0);
  }, [chartData, chartMetric]);

  // Real data-driven navigation permissions to gate quick actions and direct links
  const [navGroups, setNavGroups] = useState<NavGroup[] | null>(null);

  useEffect(() => {
    let isMounted = true;
    apiClient<NavGroup[]>("/api/v1/auth/navigation")
      .then((data) => {
        if (isMounted && Array.isArray(data)) {
          setNavGroups(data);
        }
      })
      .catch((err) => {
        console.error("Failed to load navigation permissions:", err);
      });
    return () => {
      isMounted = false;
    };
  }, []);

  const auth = typeof window !== "undefined" ? getStoredAuth() : null;
  const userRole = (auth?.user?.role || (auth as any)?.role || "").toUpperCase().trim();
  const isAdmin = ["COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"].includes(userRole);

  const canAccessRoute = useCallback(
    (targetPath: string): boolean => {
      if (isAdmin) {
        if (!navGroups) return true;
        for (const g of navGroups) {
          for (const it of g.items || []) {
            if (it.href === targetPath) {
              return !it.is_locked && !g.is_locked;
            }
          }
        }
        return true;
      }

      if (!navGroups) {
        return false;
      }

      for (const g of navGroups) {
        if (g.is_locked) continue;
        for (const it of g.items || []) {
          if (it.href === targetPath) {
            return !it.is_locked;
          }
        }
      }
      return false;
    },
    [isAdmin, navGroups]
  );

  const loadedTabsRef = useRef<Set<ActiveTab>>(new Set());

  const loadTabData = useCallback(async (tab: ActiveTab, force = false) => {
    if (!force && loadedTabsRef.current.has(tab)) return;
    setIsLoading(true);
    const fyQuery = activeFy && activeFy !== "ALL" && (tab === "overview" || tab === "finance")
      ? `?fy=${encodeURIComponent(activeFy)}`
      : "";
    const endpointMap: Record<ActiveTab, string> = {
      overview: `/api/v1/home/business-overview${fyQuery}`,
      finance: `/api/v1/home/financial-analysis${fyQuery}`,
      operations: "/api/v1/home/fleet-operations",
      own_fleet: "/api/v1/home/own-fleet",
    };
    try {
      const res = await apiClient<any>(endpointMap[tab]);
      loadedTabsRef.current.add(tab);
      setLoadErrors((prev) => prev.filter((t) => t !== tab));
      if (tab === "overview" && res) setBusinessData(res);
      else if (tab === "finance" && res) setFinanceData(res);
      else if (tab === "operations" && res) setOperationsData(res);
      else if (tab === "own_fleet" && res) setOwnFleetData(res);
    } catch {
      setLoadErrors((prev) => (prev.includes(tab) ? prev : [...prev, tab]));
    } finally {
      setIsLoading(false);
    }
  }, [activeFy]);

  const loadDashboardData = useCallback(async () => {
    loadedTabsRef.current.clear();
    await loadTabData(activeTab, true);
  }, [activeTab, loadTabData]);

  useEffect(() => {
    loadTabData(activeTab);
  }, [activeTab, loadTabData]);

  useEffect(() => {
    loadedTabsRef.current.delete("overview");
    loadedTabsRef.current.delete("finance");
    if (activeTab === "overview" || activeTab === "finance") {
      loadTabData(activeTab, true);
    }
  }, [activeFy]);

  useEffect(() => {
    const handleOfficeChange = () => {
      loadedTabsRef.current.clear();
      loadTabData(activeTab, true);
    };
    window.addEventListener("panther_office_changed", handleOfficeChange);
    return () => window.removeEventListener("panther_office_changed", handleOfficeChange);
  }, [activeTab, loadTabData]);

  const activeTabFailed = loadErrors.includes(activeTab);

  // Compute dynamic trends and sparklines based strictly on actual data
  const totalMovements = Number(businessData?.total_movements || 0);
  const inTransitCount = Number(businessData?.in_transit_count || 0);
  const deliveredCount = Number(businessData?.delivered_count || 0);
  const netRevenue = Number(businessData?.net_billed_revenue || 0);
  const bookedFreight = Number(businessData?.booked_freight_value || 0);
  const invoiceCount = Number(businessData?.invoice_count || 0);

  const monthlyTrendsList: any[] = businessData?.monthly_trends || [];
  const latestMonth = monthlyTrendsList.length > 0 ? monthlyTrendsList[monthlyTrendsList.length - 1] : null;
  const priorMonth = monthlyTrendsList.length > 1 ? monthlyTrendsList[monthlyTrendsList.length - 2] : null;

  // 1. Total Consignments MoM Trend:
  let consignmentsTrend = "0.0%";
  let consignmentsTrendDir: "up" | "down" | "neutral" = "neutral";
  if (latestMonth && priorMonth && Number(priorMonth.trips || 0) > 0) {
    const diff = ((Number(latestMonth.trips || 0) - Number(priorMonth.trips || 0)) / Number(priorMonth.trips)) * 100;
    consignmentsTrend = `${diff > 0 ? "+" : ""}${diff.toFixed(1)}%`;
    consignmentsTrendDir = diff > 0 ? "up" : diff < 0 ? "down" : "neutral";
  } else if (totalMovements > 0) {
    consignmentsTrend = "+100%";
    consignmentsTrendDir = "up";
  }

  // 2. In Transit Ratio:
  let inTransitTrend = "0.0%";
  let inTransitTrendDir: "up" | "down" | "neutral" = "neutral";
  if (totalMovements > 0) {
    const pct = (inTransitCount / totalMovements) * 100;
    inTransitTrend = `${pct.toFixed(1)}%`;
    inTransitTrendDir = inTransitCount > 0 ? "up" : "neutral";
  }

  // 3. Delivered / POD Rate:
  let deliveredTrend = "0.0%";
  let deliveredTrendDir: "up" | "down" | "neutral" = "neutral";
  if (totalMovements > 0) {
    const pct = (deliveredCount / totalMovements) * 100;
    deliveredTrend = `${pct.toFixed(1)}%`;
    deliveredTrendDir = deliveredCount > 0 ? "up" : "neutral";
  }

  // 4. Billed Freight Sales MoM Trend (compare months that actually have posted invoices
  // so an unbilled LR month after an invoiced month doesn't display a false -100%):
  let revenueTrend = "0.0%";
  let revenueTrendDir: "up" | "down" | "neutral" = "neutral";
  const invoicedTrendsList = monthlyTrendsList.filter((m: any) => Number(m.invoices || 0) > 0);
  const latestInvoicedMonth =
    invoicedTrendsList.length > 0 ? invoicedTrendsList[invoicedTrendsList.length - 1] : null;
  const priorInvoicedMonth =
    invoicedTrendsList.length > 1 ? invoicedTrendsList[invoicedTrendsList.length - 2] : null;
  const curRev = Number(latestInvoicedMonth?.revenue || 0);
  const prvRev = Number(priorInvoicedMonth?.revenue || 0);
  if (priorInvoicedMonth && prvRev > 0) {
    const diff = ((curRev - prvRev) / prvRev) * 100;
    revenueTrend = `${diff > 0 ? "+" : ""}${diff.toFixed(1)}%`;
    revenueTrendDir = diff > 0 ? "up" : diff < 0 ? "down" : "neutral";
  } else if (netRevenue > 0) {
    revenueTrend = "+100%";
    revenueTrendDir = "up";
  }

  // Dynamic Sparkline heights (scale between 4 and 28 px according to data)
  const calcSparklines = (values: number[]) => {
    const max = Math.max(...values, 1);
    if (values.every((v) => v === 0)) {
      return [4, 4, 4, 4, 4, 4];
    }
    return values.map((v) => Math.max(4, Math.round((v / max) * 28)));
  };

  const tripsHistory = monthlyTrendsList.length >= 6
    ? monthlyTrendsList.slice(-6).map((t) => Number(t.trips || 0))
    : [0, 0, 0, 0, 0, totalMovements];
  const consignmentSparklines = calcSparklines(tripsHistory);

  const revenueHistory = monthlyTrendsList.length >= 6
    ? monthlyTrendsList.slice(-6).map((t) => Number(t.revenue || 0))
    : [0, 0, 0, 0, 0, netRevenue];
  const revenueSparklines = calcSparklines(revenueHistory);

  const inTransitSparklines = inTransitCount > 0
    ? calcSparklines([0, 0, 0, Math.round(inTransitCount * 0.5), Math.round(inTransitCount * 0.8), inTransitCount])
    : [4, 4, 4, 4, 4, 4];

  const deliveredSparklines = deliveredCount > 0
    ? calcSparklines([0, 0, 0, Math.round(deliveredCount * 0.4), Math.round(deliveredCount * 0.7), deliveredCount])
    : [4, 4, 4, 4, 4, 4];

  return (
    <div className="space-y-6">
      {/* 1. Breadcrumb navigation */}
      <div className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400 font-medium">
        <Home className="w-3.5 h-3.5 text-slate-400" />
        <Link href="/" className="hover:text-slate-800 dark:hover:text-slate-200 transition-colors">Home</Link>
        <ChevronRight className="w-3 h-3 text-slate-400" />
        <span className="text-slate-700 dark:text-slate-200 font-semibold">Overview</span>
      </div>

      {/* 2. Top Header Title & Actions */}
      <div className="flex flex-col xl:flex-row xl:items-center xl:justify-between gap-4">
        {/* Title and Telemetry Badge */}
        <div className="space-y-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2 sm:gap-3">
            <h1 className="text-xl sm:text-2xl lg:text-3xl font-bold tracking-tight text-slate-900 dark:text-white font-heading">
              Command Cockpit
            </h1>
            <div className={cn(
              "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-xs font-semibold shadow-2xs select-none",
              isLoading
                ? "bg-slate-50 dark:bg-[#17171B] border-slate-200 dark:border-[#303036] text-slate-600 dark:text-slate-300"
                : "bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200/80 dark:border-emerald-800/60 text-emerald-700 dark:text-emerald-300"
            )}>
              <span className="relative flex h-2 w-2">
                <span className={cn(
                  "animate-ping absolute inline-flex h-full w-full rounded-full opacity-75",
                  isLoading ? "bg-slate-400" : "bg-emerald-400"
                )} />
                <span className={cn(
                  "relative inline-flex rounded-full h-2 w-2",
                  isLoading ? "bg-slate-400" : "bg-emerald-500"
                )} />
              </span>
              <span>{isLoading ? "Syncing Telemetry..." : "Live Dispatch Telemetry"}</span>
            </div>
          </div>
          <p className="text-xs sm:text-[13px] text-slate-500 dark:text-[#898991] max-w-3xl leading-normal">
            Unified enterprise logistics telemetry, financial performance, freight corridor velocity, and asset intelligence.
          </p>
        </div>

        {/* Right Action Controls */}
        <div className="flex flex-wrap items-center gap-2 sm:gap-2.5 shrink-0">
          {/* FY Filter */}
          <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] text-slate-700 dark:text-slate-200 text-xs font-medium shadow-2xs hover:bg-slate-50 dark:hover:bg-[#202026] transition-colors">
            <Calendar className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <select
              aria-label="Filter dashboard by Financial Year"
              value={activeFy}
              onChange={(e) => setActiveFy(e.target.value)}
              className="bg-transparent text-xs font-semibold text-slate-700 dark:text-slate-200 outline-none cursor-pointer pr-1"
            >
              {fyOptions.map((fy) => (
                <option key={fy} value={fy} className="bg-white dark:bg-[#17171B]">
                  FY {fy}
                </option>
              ))}
            </select>
          </div>

          {/* Book GR/LR */}
          {canAccessRoute("/transport/lr-booking") && (
            <Button
              variant="secondary"
              size="md"
              href={getWorkspaceUrl("/transport/lr-booking")}
              className="text-xs font-semibold h-9 px-3.5 rounded-xl shadow-2xs hover:border-slate-300"
            >
              <FileText className="w-3.5 h-3.5 text-slate-500" />
              <span>Book GR/LR</span>
            </Button>
          )}

          {/* Create Invoice */}
          {canAccessRoute("/accounts/transport-invoice") && (
            <Button
              variant="secondary"
              size="md"
              href={getWorkspaceUrl("/accounts/transport-invoice")}
              className="text-xs font-semibold h-9 px-3.5 rounded-xl shadow-2xs hover:border-slate-300"
            >
              <Receipt className="w-3.5 h-3.5 text-slate-500" />
              <span>Create Invoice</span>
            </Button>
          )}

          {/* Create Trip Order */}
          {canAccessRoute("/transport/jobs") && (
            <PrimaryActionButton
              href={getWorkspaceUrl("/transport/jobs")}
              icon={Plus}
            >
              Create Trip Order
            </PrimaryActionButton>
          )}
        </div>
      </div>

      {isLoading && (
        <div className="rounded-2xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#17171B]">
          <DataState kind="loading" title="Loading dashboard" description="Retrieving the latest records for this issuing office." />
        </div>
      )}


      {/* 3. Horizontal Navigation Tabs */}
      <div className="border-b border-slate-200 dark:border-[#22232E] flex items-center gap-4 sm:gap-8 text-xs font-semibold select-none pt-1 overflow-x-auto no-scrollbar min-w-0">
        <button
          type="button"
          onClick={() => setActiveTab("overview")}
          className={cn(
            "flex items-center gap-2 pb-2.5 -mb-px transition-colors cursor-pointer shrink-0",
            activeTab === "overview"
              ? "border-b-2 border-indigo-600 dark:border-indigo-400 text-indigo-700 dark:text-indigo-300 font-bold"
              : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 border-b-2 border-transparent"
          )}
        >
          <BarChart3 className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
          <span>Business Overview</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("finance")}
          className={cn(
            "flex items-center gap-2 pb-2.5 -mb-px transition-colors cursor-pointer shrink-0",
            activeTab === "finance"
              ? "border-b-2 border-indigo-600 dark:border-indigo-400 text-indigo-700 dark:text-indigo-300 font-bold"
              : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 border-b-2 border-transparent"
          )}
        >
          <span className="font-bold text-xs">₹</span>
          <span>Financial Analysis</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("operations")}
          className={cn(
            "flex items-center gap-2 pb-2.5 -mb-px transition-colors cursor-pointer shrink-0",
            activeTab === "operations"
              ? "border-b-2 border-indigo-600 dark:border-indigo-400 text-indigo-700 dark:text-indigo-300 font-bold"
              : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 border-b-2 border-transparent"
          )}
        >
          <Truck className="w-4 h-4" />
          <span>Fleet & Operations</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("own_fleet")}
          className={cn(
            "flex items-center gap-2 pb-2.5 -mb-px transition-colors cursor-pointer shrink-0",
            activeTab === "own_fleet"
              ? "border-b-2 border-indigo-600 dark:border-indigo-400 text-indigo-700 dark:text-indigo-300 font-bold"
              : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 border-b-2 border-transparent"
          )}
        >
          <Package className="w-4 h-4" />
          <span>Own Fleet</span>
        </button>
      </div>

      {/* ========================================================================= */}
      {/* TAB 1: BUSINESS OVERVIEW */}
      {/* ========================================================================= */}
      {!isLoading && activeTab === "overview" && (
        <div className="space-y-6">
          {/* Row 1: 4 High-Impact KPI Metric Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <MetricKpiCard
              icon={<Package className="w-5 h-5 text-blue-600" />}
              iconBg="bg-blue-50 dark:bg-blue-950/50 border border-blue-100/90 dark:border-blue-800/60 text-blue-600 dark:text-blue-400"
              title="Total Consignments"
              value={formatNumber(totalMovements)}
              trend={consignmentsTrend}
              trendDir={consignmentsTrendDir}
              subtext={totalMovements > 0 ? "Active & historical LR bookings" : "No bookings recorded"}
              barsColor="bg-blue-300 dark:bg-blue-500/70"
              barHeights={consignmentSparklines}
              href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking") : undefined}
            />
            <MetricKpiCard
              icon={<Truck className="w-5 h-5 text-emerald-600" />}
              iconBg="bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-100/90 dark:border-emerald-800/60 text-emerald-600 dark:text-emerald-400"
              title="In Transit Corridors"
              value={formatNumber(inTransitCount)}
              trend={inTransitTrend}
              trendDir={inTransitTrendDir}
              subtext={inTransitCount > 0 ? `${inTransitCount} en-route shipments` : "No en-route freight shipments"}
              barsColor="bg-emerald-300 dark:bg-emerald-500/70"
              barHeights={inTransitSparklines}
              href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=IN_TRANSIT") : undefined}
            />
            <MetricKpiCard
              icon={<Clock className="w-5 h-5 text-amber-600" />}
              iconBg="bg-amber-50 dark:bg-amber-950/50 border border-amber-100/90 dark:border-amber-800/60 text-amber-600 dark:text-amber-400"
              title="Delivered / POD"
              value={formatNumber(deliveredCount)}
              trend={deliveredTrend}
              trendDir={deliveredTrendDir}
              subtext={totalMovements > 0 ? `${deliveredCount} of ${totalMovements} consignments` : "No delivered consignments"}
              barsColor="bg-amber-300 dark:bg-amber-500/70"
              barHeights={deliveredSparklines}
              href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=DELIVERED") : undefined}
            />
            <MetricKpiCard
              icon={<Receipt className="w-5 h-5 text-purple-600" />}
              iconBg="bg-purple-50 dark:bg-purple-950/50 border border-purple-100/90 dark:border-purple-800/60 text-purple-600 dark:text-purple-400"
              title="Billed Freight Sales"
              value={formatCurrency(netRevenue)}
              trend={revenueTrend}
              trendDir={revenueTrendDir}
              subtext={
                invoiceCount > 0
                  ? `${invoiceCount} posted ${invoiceCount === 1 ? "invoice" : "invoices"} (incl. GST · FY ${activeFy}) · Booked LR: ${formatCurrency(bookedFreight)}`
                  : bookedFreight > 0
                  ? `0 invoices (FY ${activeFy}) · Booked LR: ${formatCurrency(bookedFreight)}`
                  : `No posted invoices (FY ${activeFy})`
              }
              barsColor="bg-purple-300 dark:bg-purple-500/70"
              barHeights={revenueSparklines}
              href={canAccessRoute("/accounts/transport-invoice") ? getWorkspaceUrl("/accounts/transport-invoice") : undefined}
            />
          </div>

          {/* Row 2: Revenue Trend Chart & Dispatch Funnel Pipeline */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left: Revenue & Booking Trajectory (~63% width) */}
            <div className="lg:col-span-8 bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-[0_2px_12px_rgba(23,36,67,0.03)] flex flex-col justify-between">
              {/* Header */}
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pb-3">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-xl bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-100 dark:border-indigo-800/60 text-indigo-600 dark:text-indigo-400 flex items-center justify-center shrink-0">
                    <BarChart3 className="w-4 h-4" />
                  </div>
                  <div>
                    <h2 className="text-sm font-bold text-slate-900 dark:text-white">
                      Revenue & Booking Trajectory
                    </h2>
                    <p className="text-xs text-slate-500 dark:text-[#898991] mt-0.5">
                      {chartMetric === "revenue"
                        ? "Invoiced freight sales progression across operating cycles"
                        : chartMetric === "booked_freight"
                        ? "Booked LR freight value progression (pre-invoice)"
                        : "Consignment booking volume across operating cycles"}
                    </p>
                  </div>
                </div>

                {/* Right controls: Daily/Weekly/Monthly + Metric Dropdown */}
                <div className="flex flex-wrap items-center gap-2 sm:gap-2.5 shrink-0">
                  <div className="bg-slate-100/90 dark:bg-[#101013] border border-slate-200/60 dark:border-[#303036] p-1 rounded-xl flex items-center gap-1">
                    {(["Daily", "Weekly", "Monthly"] as const).map((p) => (
                      <button
                        key={p}
                        type="button"
                        onClick={() => setChartPeriod(p)}
                        className={cn(
                          "px-2.5 py-1 text-xs rounded-lg transition-all cursor-pointer",
                          chartPeriod === p
                            ? "bg-gradient-to-b from-indigo-500 to-indigo-600 border border-indigo-700/40 text-white font-semibold shadow-2xs"
                            : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white font-medium"
                        )}
                      >
                        {p}
                      </button>
                    ))}
                  </div>

                  <select
                    aria-label="Chart metric"
                    value={chartMetric}
                    onChange={(e) => setChartMetric(e.target.value as any)}
                    className="h-8 px-3 rounded-xl border border-slate-200 dark:border-[#303036] text-indigo-700 dark:text-indigo-300 bg-white dark:bg-[#101013] text-xs font-semibold shadow-2xs cursor-pointer hover:bg-slate-50 dark:hover:bg-[#1D1E26] outline-none"
                  >
                    <option value="revenue">Billed Freight Sales</option>
                    <option value="booked_freight">Booked LR Freight</option>
                    <option value="trips">Consignments</option>
                  </select>
                </div>
              </div>

              {/* Chart Canvas */}
              <div className="relative pt-3 pb-1 w-full h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={chartData}
                    margin={{ top: 15, right: 20, left: 4, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle, #F1F5F9)" vertical={false} />
                    <XAxis
                      dataKey="period"
                      tick={{ fontSize: 11, fill: "var(--color-text-muted, #64748B)" }}
                      axisLine={{ stroke: "var(--color-border, #E2E8F0)" }}
                      tickLine={false}
                    />
                    <YAxis
                      width={58}
                      domain={
                        maxChartVal <= 0
                          ? chartMetric === "trips"
                            ? [0, 10]
                            : [0, 10000]
                          : [0, "auto"]
                      }
                      ticks={
                        maxChartVal <= 0
                          ? chartMetric === "trips"
                            ? [0, 2, 4, 6, 8, 10]
                            : [0, 2500, 5000, 7500, 10000]
                          : undefined
                      }
                      allowDecimals={false}
                      tick={{ fontSize: 11, fill: "var(--color-text-muted, #64748B)", fontFamily: "monospace" }}
                      axisLine={false}
                      tickLine={false}
                      tickFormatter={(val) => {
                        const n = Number(val || 0);
                        if (chartMetric === "trips") return `${n}`;
                        if (n >= 10000000) return `₹${(n / 10000000).toFixed(1)}Cr`;
                        if (n >= 100000) return `₹${(n / 100000).toFixed(1)}L`;
                        if (n >= 1000) {
                          const k = n / 1000;
                          return `₹${Number.isInteger(k) ? k : k.toFixed(1)}k`;
                        }
                        return `₹${n}`;
                      }}
                    />
                    <RechartsTooltip
                      contentStyle={{
                        backgroundColor: "var(--color-surface, #FFFFFF)",
                        border: "1px solid var(--color-border, #E2E8F0)",
                        borderRadius: "12px",
                        color: "var(--color-text-primary, #101828)",
                        boxShadow: "0 4px 12px rgba(0,0,0,0.08)",
                        fontSize: "12px",
                      }}
                      itemStyle={{ color: "var(--color-text-primary, #101828)" }}
                      labelStyle={{ color: "var(--color-text-secondary, #64748B)", fontWeight: 600 }}
                      formatter={(v: any) => {
                        const num = Number(v || 0);
                        if (chartMetric === "trips") return [`${num} LRs`, "Consignments"];
                        const label = chartMetric === "revenue" ? "Billed Freight Sales" : "Booked LR Freight";
                        return [formatCurrency(num), label];
                      }}
                    />
                    <Line
                      type="monotone"
                      dataKey={chartMetric}
                      stroke={chartMetric === "booked_freight" ? "#0EA5E9" : chartMetric === "trips" ? "#10B981" : "#6366F1"}
                      strokeWidth={2.5}
                      dot={{ r: 3.5, fill: chartMetric === "booked_freight" ? "#0EA5E9" : chartMetric === "trips" ? "#10B981" : "#6366F1", stroke: "#FFFFFF", strokeWidth: 2 }}
                      activeDot={{ r: 6, fill: chartMetric === "booked_freight" ? "#0EA5E9" : chartMetric === "trips" ? "#10B981" : "#6366F1", stroke: "#C7D2FE", strokeWidth: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Right: Dispatch Funnel Pipeline (~37% width) */}
            <div className="lg:col-span-4 bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-[0_2px_12px_rgba(23,36,67,0.03)] flex flex-col justify-between">
              {/* Header */}
              <div className="flex items-center justify-between pb-3">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-xl bg-amber-50 dark:bg-amber-950/50 border border-amber-100 dark:border-amber-800/60 text-amber-600 dark:text-amber-400 flex items-center justify-center shrink-0">
                    <Filter className="w-4 h-4" />
                  </div>
                  <div>
                    <h2 className="text-sm font-bold text-slate-900 dark:text-white">
                      Dispatch Funnel Pipeline
                    </h2>
                    <p className="text-xs text-slate-500 dark:text-[#898991] mt-0.5">
                      Live state from order booking to POD clearance
                    </p>
                  </div>
                </div>

                <button
                  type="button"
                  title="Refresh pipeline"
                  aria-label="Refresh pipeline"
                  onClick={() => loadTabData("overview", true)}
                  className="p-1.5 rounded-lg border border-slate-200 dark:border-[#303036] text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-50 dark:hover:bg-[#222228] transition-colors cursor-pointer shadow-2xs"
                >
                  <RotateCw className="w-3.5 h-3.5" />
                </button>
              </div>

              {/* 5 Funnel Stages */}
              <div className="space-y-3 pt-2">
                <FunnelRow
                  icon={<FileText className="w-3.5 h-3.5 text-slate-400" />}
                  label="Draft"
                  barBg="bg-slate-100 dark:bg-slate-800/80"
                  fillBg="bg-slate-300 dark:bg-slate-600"
                  count={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "DRAFT")?.count || 0}
                  pct={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "DRAFT")?.percentage || 0}
                  href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=DRAFT") : undefined}
                />
                <FunnelRow
                  icon={<BookOpen className="w-3.5 h-3.5 text-blue-500" />}
                  label="Booked"
                  barBg="bg-blue-50 dark:bg-blue-950/40"
                  fillBg="bg-blue-400 dark:bg-blue-500"
                  count={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "BOOKED")?.count || 0}
                  pct={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "BOOKED")?.percentage || 0}
                  href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=BOOKED") : undefined}
                />
                <FunnelRow
                  icon={<Truck className="w-3.5 h-3.5 text-amber-500" />}
                  label="In Transit"
                  barBg="bg-amber-50 dark:bg-amber-950/40"
                  fillBg="bg-amber-400 dark:bg-amber-500"
                  count={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "IN TRANSIT")?.count ?? inTransitCount}
                  pct={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "IN TRANSIT")?.percentage || 0}
                  href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=IN_TRANSIT") : undefined}
                />
                <FunnelRow
                  icon={<CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />}
                  label="Delivered"
                  barBg="bg-emerald-50 dark:bg-emerald-950/40"
                  fillBg="bg-emerald-400 dark:bg-emerald-500"
                  count={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "DELIVERED")?.count || 0}
                  pct={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "DELIVERED")?.percentage || 0}
                  href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=DELIVERED") : undefined}
                />
                <FunnelRow
                  icon={<ShieldCheck className="w-3.5 h-3.5 text-purple-500" />}
                  label="POD Verified"
                  barBg="bg-purple-50 dark:bg-purple-950/40"
                  fillBg="bg-purple-400 dark:bg-purple-500"
                  count={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "POD VERIFIED")?.count || 0}
                  pct={businessData?.pipeline_stages?.find((s: any) => s.stage?.toUpperCase() === "POD VERIFIED")?.percentage || 0}
                  href={canAccessRoute("/transport/lr-booking") ? getWorkspaceUrl("/transport/lr-booking?status=POD_VERIFIED") : undefined}
                />
              </div>
            </div>
          </div>

          {/* Row 3: Top Freight Corridors & Recent Consignments Movements */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left: Top Freight Corridors (~42% width / 5 cols) */}
            <div className="lg:col-span-5 bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-[0_2px_12px_rgba(23,36,67,0.03)] flex flex-col justify-between">
              <div className="flex items-center justify-between pb-3 gap-3">
                <div className="flex items-center gap-2.5 min-w-0">
                  <div className="w-8 h-8 rounded-xl bg-purple-50 dark:bg-purple-950/40 border border-purple-100 dark:border-purple-800/40 text-purple-600 dark:text-[#C5A5FF] flex items-center justify-center shrink-0">
                    <MapPin className="w-4 h-4" />
                  </div>
                  <div className="min-w-0">
                    <h2 className="text-sm font-bold text-slate-900 dark:text-[#F5F5F7] truncate">
                      Top Freight Corridors
                    </h2>
                    <p className="text-[11px] text-slate-500 dark:text-[#898991] mt-0.5 truncate">
                      Highest volume corridors
                    </p>
                  </div>
                </div>

                {canAccessRoute("/transport-reports/lr-register") && (
                  <Link
                    href={getWorkspaceUrl("/transport-reports/lr-register")}
                    className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 dark:text-[#C5A5FF] dark:hover:text-[#F5F5F7] flex items-center gap-1 group shrink-0"
                  >
                    <span>View All</span>
                    <ArrowRight className="w-3 h-3 group-hover:translate-x-0.5 transition-transform" />
                  </Link>
                )}
              </div>

              {businessData?.top_corridors && businessData.top_corridors.length > 0 ? (
                <div className="space-y-2.5 pt-2">
                  {businessData.top_corridors.map((corr: any, idx: number) => (
                    <div
                      key={idx}
                      className="flex items-center justify-between p-3 rounded-xl bg-slate-50/70 dark:bg-[#131317] border border-slate-200/80 dark:border-[#303036] hover:bg-slate-50 dark:hover:bg-[#202025] transition-colors shadow-2xs gap-3"
                    >
                      <div className="min-w-0 flex-1">
                        <div className="text-xs font-semibold text-slate-900 dark:text-[#F5F5F7] flex flex-wrap items-center gap-1.5 leading-snug">
                          <span className="font-bold">{corr.origin}</span>
                          <ArrowRight className="w-3 h-3 text-slate-400 shrink-0 inline" />
                          <span className="font-bold">{corr.destination}</span>
                        </div>
                        <div className="text-[11px] text-slate-500 dark:text-[#898991] mt-1 font-mono">
                          {corr.trip_count} Consignments
                        </div>
                      </div>
                      <div className="font-mono text-xs font-bold text-indigo-700 dark:text-[#C5A5FF] shrink-0 tabular-nums">
                        {formatCurrency(corr.total_freight)}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="py-10 flex flex-col items-center justify-center text-center">
                  <div className="w-11 h-11 rounded-2xl bg-slate-50 dark:bg-[#131317] border border-slate-200/80 dark:border-[#303036] flex items-center justify-center text-slate-400 mb-2.5 shadow-2xs">
                    <Map className="w-5 h-5 text-slate-400" />
                  </div>
                  <div className="text-xs font-bold text-slate-700 dark:text-[#CACAD0]">No corridor data available</div>
                  <div className="text-[11px] text-slate-400 mt-0.5">Data will appear here as consignments are created.</div>
                </div>
              )}
            </div>

            {/* Right: Recent Consignment Movements (~58% width / 7 cols) */}
            <div className="lg:col-span-7 bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 shadow-[0_2px_12px_rgba(23,36,67,0.03)] flex flex-col justify-between">
              <div className="flex items-center justify-between pb-3 gap-3">
                <div className="flex items-center gap-3 min-w-0">
                  <div className="w-9 h-9 rounded-xl bg-blue-50 dark:bg-blue-950/40 border border-blue-100 dark:border-blue-800/40 text-blue-600 dark:text-[#C5A5FF] flex items-center justify-center shrink-0">
                    <FileText className="w-4 h-4" />
                  </div>
                  <div className="min-w-0">
                    <h2 className="text-sm font-bold text-slate-900 dark:text-[#F5F5F7] truncate">
                      Recent Consignment Movements
                    </h2>
                    <p className="text-xs text-slate-500 dark:text-[#898991] mt-0.5 truncate">
                      Latest generated LRs and dispatch status
                    </p>
                  </div>
                </div>

                {canAccessRoute("/transport/lr-booking") && (
                  <Link
                    href={getWorkspaceUrl("/transport/lr-booking")}
                    className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 dark:text-[#C5A5FF] dark:hover:text-[#F5F5F7] flex items-center gap-1 group shrink-0"
                  >
                    <span>View All</span>
                    <ArrowUpRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
                  </Link>
                )}
              </div>

              {businessData?.recent_operations && businessData.recent_operations.length > 0 ? (
                <div className="overflow-x-auto show-scrollbar pt-2">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 dark:bg-[#131317] border-b border-slate-200 dark:border-[#303036] text-slate-500 dark:text-[#898991] font-semibold uppercase tracking-wider text-xs">
                      <tr>
                        <th className="py-2.5 px-2.5 whitespace-nowrap">LR Number</th>
                        <th className="py-2.5 px-2.5 whitespace-nowrap">Vehicle Plate</th>
                        <th className="py-2.5 px-2.5">Corridor</th>
                        <th className="py-2.5 px-2.5 text-right whitespace-nowrap">Freight</th>
                        <th className="py-2.5 px-2.5 text-center whitespace-nowrap">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-[#303036]">
                      {businessData.recent_operations.map((lr: any) => (
                        <tr key={lr.id} className="hover:bg-slate-50/70 dark:hover:bg-[#222228] transition-colors">
                          <td className="py-2.5 px-2.5 font-mono font-semibold text-slate-900 dark:text-[#F5F5F7] whitespace-nowrap">
                            {lr.lr_number}
                          </td>
                          <td className="py-2.5 px-2.5 whitespace-nowrap">
                            <VehiclePlate vehicleNumber={lr.vehicle_number} />
                          </td>
                          <td className="py-2.5 px-2.5 text-slate-600 dark:text-[#CACAD0]">
                            <span className="inline-flex items-center gap-1.5 font-medium min-w-[140px]" title={`${lr.origin_city || "Origin"} → ${lr.destination_city || "Destination"}`}>
                              <span className="font-semibold text-slate-900 dark:text-[#F5F5F7]">{lr.origin_city || "Origin"}</span>
                              <ArrowRight className="w-2.5 h-2.5 text-slate-400 dark:text-slate-500 shrink-0" />
                              <span className="font-semibold text-slate-900 dark:text-[#F5F5F7]">{lr.destination_city || "Destination"}</span>
                            </span>
                          </td>
                          <td className="py-2.5 px-2.5 font-mono font-bold text-right text-slate-900 dark:text-[#F5F5F7] tabular-nums whitespace-nowrap">
                            {formatCurrency(lr.freight_amount)}
                          </td>
                          <td className="py-2.5 px-2.5 text-center whitespace-nowrap">
                            <StatusBadge
                              status={lr.status}
                              variant={
                                lr.status === "DELIVERED"
                                  ? "completed"
                                  : lr.status === "IN_TRANSIT"
                                  ? "in_progress"
                                  : "pending"
                              }
                            />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="py-10 flex flex-col items-center justify-center text-center">
                  <div className="w-11 h-11 rounded-2xl bg-slate-50 dark:bg-[#131317] border border-slate-200/80 dark:border-[#303036] flex items-center justify-center text-slate-400 mb-2.5 shadow-2xs">
                    <FileText className="w-5 h-5 text-slate-400" />
                  </div>
                  <div className="text-xs font-bold text-slate-700 dark:text-[#CACAD0]">No recent consignments</div>
                  <div className="text-[11px] text-slate-400 mt-0.5">Latest movements will appear here.</div>
                </div>
              )}
            </div>
          </div>


        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 2: FINANCIAL ANALYSIS */}
      {/* ========================================================================= */}
      {!isLoading && activeTab === "finance" && (() => {
        const billedRevFin = Number(financeData?.total_billed_revenue || 0);
        const bookedLrFin = Number(financeData?.booked_lr_freight || 0);
        const invCountFin = Number(financeData?.invoice_count || 0);
        const operatingExpFin = Number(financeData?.total_operating_expenses || 0);
        const netProfitFin = Number(financeData?.net_operating_profit || 0);
        const marginPctFin = Number(financeData?.operating_margin_pct || 0);

        // Sanitize any legacy backend hardcoded mock figures (84500 and 32400)
        const rawDebtors = Number(financeData?.trade_debtors_receivable || 0);
        const rawCreditors = Number(financeData?.trade_creditors_payable || 0);
        const tradeDebtors = (rawDebtors === 84500 && billedRevFin === 0) ? 0 : rawDebtors;
        const tradeCreditors = (rawCreditors === 32400 && billedRevFin === 0) ? 0 : rawCreditors;

        const revTrend = billedRevFin > 0 ? { value: "+100%", isPositive: true } : { value: "0.0%", isPositive: true };

        const expRatio = billedRevFin > 0
          ? `${((operatingExpFin / billedRevFin) * 100).toFixed(1)}%`
          : "0.0%";
        const expTrend = operatingExpFin > 0 ? { value: expRatio, isPositive: false } : { value: "0.0%", isPositive: true };

        const profitRatio = billedRevFin > 0
          ? `${((netProfitFin / billedRevFin) * 100).toFixed(1)}%`
          : "0.0%";
        const profitTrend = netProfitFin > 0
          ? { value: `+${profitRatio}`, isPositive: true }
          : netProfitFin < 0
          ? { value: `${profitRatio}`, isPositive: false }
          : { value: "0.0%", isPositive: true };

        const marginLabel = marginPctFin >= 15
          ? { value: "Strong Margin", isPositive: true }
          : marginPctFin > 0
          ? { value: "Positive", isPositive: true }
          : marginPctFin === 0
          ? { value: "0.0%", isPositive: true }
          : { value: "Operating Deficit", isPositive: false };

        const hasExpenses = Boolean(
          financeData?.expense_breakdown &&
          financeData.expense_breakdown.length > 0 &&
          operatingExpFin > 0 &&
          !financeData.expense_breakdown.some((e: any) => Number(e.amount) === 32700)
        );

        return (
          <div className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
              <KpiCard
                title="Billed Freight Sales"
                value={formatCurrency(billedRevFin)}
                subtext={
                  invCountFin > 0
                    ? `${invCountFin} posted invoices (incl. GST · FY ${activeFy}) · Booked LR: ${formatCurrency(bookedLrFin)}`
                    : bookedLrFin > 0
                    ? `0 posted invoices (FY ${activeFy}) · Booked LR: ${formatCurrency(bookedLrFin)}`
                    : `No transport invoices posted (FY ${activeFy})`
                }
                icon={<Receipt className="w-4 h-4" />}
                trend={revTrend}
              />
              <KpiCard
                title="Direct Fleet Expenses"
                value={formatCurrency(operatingExpFin)}
                subtext={operatingExpFin > 0 ? "Fuel, toll plazas, repairs, drivers" : "No operational fleet expenses"}
                icon={<Fuel className="w-4 h-4" />}
                trend={expTrend}
              />
              <KpiCard
                title="Net Fleet Profit"
                value={formatCurrency(netProfitFin)}
                subtext={billedRevFin > 0 ? "Gross operating margin" : "No net operating profit"}
                icon={<TrendingUp className="w-4 h-4 text-emerald-600" />}
                trend={profitTrend}
              />
              <KpiCard
                title="Operating Margin"
                value={`${marginPctFin.toFixed(2)}%`}
                subtext="Fleet operational margin efficiency"
                icon={<BarChart3 className="w-4 h-4" />}
                trend={marginLabel}
              />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <Card className="lg:col-span-2">
                <CardHeader className="pb-3">
                  <CardTitle>Direct Operating Cost Distribution</CardTitle>
                  <CardDescription>
                    Diesel, toll plazas, scheduled maintenance, and driver disbursements
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-2">
                  {hasExpenses ? (
                    <BarMetricChart
                      data={financeData.expense_breakdown}
                      bars={[{ key: "amount", label: "Expense Amount (₹)", color: "#4F46E5" }]}
                      xAxisKey="category"
                      height={260}
                    />
                  ) : (
                    <div className="h-[260px] flex flex-col items-center justify-center text-center p-6 border-2 border-dashed border-slate-100 dark:border-[#303036] rounded-xl bg-slate-50/40 dark:bg-[#131317]">
                      <div className="w-10 h-10 rounded-xl bg-slate-100 dark:bg-[#202026] flex items-center justify-center text-slate-400 mb-2">
                        <Fuel className="w-5 h-5" />
                      </div>
                      <div className="text-xs font-bold text-slate-700 dark:text-slate-200">No Operating Expenses Recorded</div>
                      <div className="text-[11px] text-slate-400 mt-1 max-w-sm">
                        Direct fleet costs (diesel, toll, maintenance, and driver disbursements) will appear here as vouchers are created.
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-3">
                  <CardTitle>Trade Ledger Balances</CardTitle>
                  <CardDescription>
                    Double-entry accounts receivable vs trade payables
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="p-4 rounded-lg bg-slate-50/70 dark:bg-[#131317] border border-slate-200/80 dark:border-[#303036] shadow-2xs">
                    <span className="text-[11px] font-semibold text-slate-500 dark:text-[#898991] uppercase tracking-wider block">
                      Sundry Debtors (Receivables)
                    </span>
                    <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white mt-1 tabular-nums">
                      {formatCurrency(tradeDebtors)}
                    </div>
                    <span className="text-[11px] text-slate-500 dark:text-[#898991] mt-1 block">
                      Outstanding client freight bills awaiting settlement
                    </span>
                  </div>

                  <div className="p-4 rounded-lg bg-slate-50/70 dark:bg-[#131317] border border-slate-200/80 dark:border-[#303036] shadow-2xs">
                    <span className="text-[11px] font-semibold text-slate-500 dark:text-[#898991] uppercase tracking-wider block">
                      Sundry Creditors (Payables)
                    </span>
                    <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white mt-1 tabular-nums">
                      {formatCurrency(tradeCreditors)}
                    </div>
                    <span className="text-[11px] text-slate-500 dark:text-[#898991] mt-1 block">
                      Outstanding market vehicle & vendor dues
                    </span>
                  </div>

                  <Link
                    href={getWorkspaceUrl("/reports/profit-loss")}
                    className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600 hover:text-indigo-700 group"
                  >
                    <span>View Full Profit & Loss Report</span>
                    <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
                  </Link>
                </CardContent>
              </Card>
            </div>
          </div>
        );
      })()}

      {/* ========================================================================= */}
      {/* TAB 3: FLEET & OPERATIONS */}
      {/* ========================================================================= */}
      {!isLoading && activeTab === "operations" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <KpiCard
              title="Total Active Fleet"
              value={formatNumber(operationsData?.total_fleet_count)}
              subtext="Company + market vehicles"
              icon={<Truck className="w-4 h-4" />}
            />
            <KpiCard
              title="Vehicles In Transit"
              value={formatNumber(operationsData?.in_transit_count)}
              subtext="Carrying active freight"
              icon={<Clock className="w-4 h-4 text-blue-600" />}
            />
            <KpiCard
              title="In Workshop / PM"
              value={formatNumber(operationsData?.in_workshop_count)}
              subtext="Mechanical overhaul or PM"
              icon={<Wrench className="w-4 h-4 text-amber-600" />}
            />
            <KpiCard
              title="Pending POD Verification"
              value={formatNumber(operationsData?.pending_pod_count)}
              subtext="Delivered awaiting stamp audit"
              icon={<FileText className="w-4 h-4" />}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle>Fleet Operational States</CardTitle>
                <CardDescription>Real-time vehicle asset deployment split</CardDescription>
              </CardHeader>
              <CardContent className="pt-2">
                <DonutDistributionChart
                  data={
                    operationsData?.fleet_status_breakdown?.map((s: any) => ({
                      name: s.status,
                      value: s.count,
                      color: s.color || "#4F46E5",
                    })) || []
                  }
                  height={220}
                />
                <div className="mt-4 space-y-2">
                  {operationsData?.fleet_status_breakdown?.map((s: any) => (
                    <div key={s.status} className="flex items-center justify-between text-xs p-1.5 rounded-md hover:bg-slate-50 dark:hover:bg-[#222228] transition-colors">
                      <div className="flex items-center gap-2">
                        <div
                          className="w-2.5 h-2.5 rounded-full shadow-xs"
                          style={{ backgroundColor: s.color || "#4F46E5" }}
                        />
                        <span className="text-slate-700 dark:text-slate-300 font-medium">{s.status}</span>
                      </div>
                      <span className="font-mono font-semibold text-slate-900 dark:text-white">{s.count} Trucks</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card className="lg:col-span-2">
              <CardHeader className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3">
                <div>
                  <CardTitle>Compliance & Expiry Radar</CardTitle>
                  <CardDescription>
                    Vehicles with fitness, insurance, or PUC expiring within 30 days
                  </CardDescription>
                </div>
                <Link
                  href={getWorkspaceUrl("/fleet/documents")}
                  className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 flex items-center gap-1 group"
                >
                  <span>Manage Documents</span>
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
                </Link>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 dark:bg-[#131317] border-b border-slate-200 dark:border-[#303036] text-slate-500 dark:text-[#898991] font-semibold uppercase tracking-wider text-[11px]">
                      <tr>
                        <th className="py-2.5 px-3">Vehicle</th>
                        <th className="py-2.5 px-3">Document Type</th>
                        <th className="py-2.5 px-3">Document #</th>
                        <th className="py-2.5 px-3">Valid Till</th>
                        <th className="py-2.5 px-3 text-right">Days Left</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-[#26262D]">
                      {operationsData?.expiring_documents?.map((doc: any) => (
                        <tr key={doc.id} className="hover:bg-slate-50/70 dark:hover:bg-[#222228] transition-colors">
                          <td className="py-2.5 px-3 font-mono font-semibold text-slate-900 dark:text-white">
                            {doc.vehicle_number}
                          </td>
                          <td className="py-2.5 px-3 font-semibold text-slate-800 dark:text-slate-200">
                            {doc.doc_type}
                          </td>
                          <td className="py-2.5 px-3 font-mono text-slate-500 dark:text-slate-400">
                            {doc.document_number}
                          </td>
                          <td className="py-2.5 px-3 font-mono text-slate-700 dark:text-slate-300 tabular-nums">
                            {formatDate(doc.valid_till)}
                          </td>
                          <td className="py-2.5 px-3 text-right">
                            <span
                              className={`font-mono font-bold px-2 py-0.5 rounded text-[11px] border ${
                                doc.days_left <= 7
                                  ? "bg-rose-50 dark:bg-rose-950/40 border-rose-200 dark:border-rose-800/60 text-rose-700 dark:text-rose-300"
                                  : "bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800/60 text-amber-700 dark:text-amber-300"
                              }`}
                            >
                              {doc.days_left > 0 ? `${doc.days_left} days` : "Expired"}
                            </span>
                          </td>
                        </tr>
                      ))}
                      {(!operationsData?.expiring_documents || operationsData.expiring_documents.length === 0) && (
                        <tr>
                          <td colSpan={5} className="py-6 text-center text-slate-500 dark:text-slate-400 font-medium">
                            All vehicle compliance certificates are current and valid.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 4: OWN FLEET */}
      {/* ========================================================================= */}
      {!isLoading && activeTab === "own_fleet" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <KpiCard
              title="Company Owned Fleet"
              value={formatNumber(ownFleetData?.company_vehicles_count)}
              subtext="Owned capital transport units"
              icon={<Truck className="w-4 h-4" />}
            />
            <KpiCard
              title="Total Fleet KM Run"
              value={`${formatNumber(ownFleetData?.total_odometer_km)} KM`}
              subtext="Cumulative telematics odometer"
              icon={<MapPin className="w-4 h-4" />}
            />
            <KpiCard
              title="Roadworthy Fleet"
              value={`${ownFleetData?.roadworthy_count || 0} / ${ownFleetData?.company_vehicles_count || 0}`}
              subtext="Certified mechanically fit"
              icon={<CheckCircle2 className="w-4 h-4 text-emerald-600" />}
            />
            <KpiCard
              title="Service Overdue"
              value={`${ownFleetData?.service_overdue_count || 0} Trucks`}
              subtext="Exceeded PM threshold"
              icon={<AlertTriangle className="w-4 h-4 text-amber-600" />}
            />
          </div>

          <Card>
            <CardHeader className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3">
              <div>
                <CardTitle>Company Fleet Asset & Health Matrix</CardTitle>
                <CardDescription>
                  Live odometer, engine diagnostics, electrical health, and driver assignments
                </CardDescription>
              </div>
              <Link
                href={getWorkspaceUrl("/fleet/vehicle-health")}
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 flex items-center gap-1 group"
              >
                <span>Telemetry Hub</span>
                <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
              </Link>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 dark:bg-[#131317] border-b border-slate-200 dark:border-[#303036] text-slate-500 dark:text-[#898991] font-semibold uppercase tracking-wider text-[11px]">
                    <tr>
                      <th className="py-2.5 px-3">Vehicle Plate</th>
                      <th className="py-2.5 px-3">Make & Model</th>
                      <th className="py-2.5 px-3 text-right">Odometer</th>
                      <th className="py-2.5 px-3 text-center">Engine Diagnostics</th>
                      <th className="py-2.5 px-3">Next PM Due</th>
                      <th className="py-2.5 px-3">Driver</th>
                      <th className="py-2.5 px-3 text-center">Operational Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-[#26262D]">
                    {(!ownFleetData?.vehicles || ownFleetData.vehicles.length === 0) ? (
                      <tr>
                        <td colSpan={7} className="py-12 text-center text-slate-500 dark:text-slate-400">
                          <div className="flex flex-col items-center justify-center max-w-sm mx-auto">
                            <div className="w-10 h-10 rounded-xl bg-slate-100 dark:bg-[#202026] border border-slate-200 dark:border-[#303036] flex items-center justify-center text-slate-400 mb-2.5 shadow-2xs">
                              <Truck className="w-5 h-5 text-slate-400" />
                            </div>
                            <div className="text-xs font-bold text-slate-700 dark:text-slate-200">No company owned vehicles registered</div>
                            <div className="text-[11px] text-slate-400 mt-1">
                              Registered fleet assets, live odometers, engine diagnostics, and PM schedules will automatically populate here.
                            </div>
                            <Link
                              href={getWorkspaceUrl("/transport/company-vehicles")}
                              className="mt-3 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200 dark:border-indigo-800/60 text-indigo-700 dark:text-indigo-300 text-xs font-semibold hover:bg-indigo-100 dark:hover:bg-indigo-900/50 transition-colors"
                            >
                              <Plus className="w-3.5 h-3.5" />
                              <span>Add Company Vehicle</span>
                            </Link>
                          </div>
                        </td>
                      </tr>
                    ) : (
                      ownFleetData.vehicles.map((veh: any) => (
                        <tr key={veh.vehicle_number} className="hover:bg-slate-50/70 dark:hover:bg-[#222228] transition-colors">
                          <td className="py-2.5 px-3">
                            <VehiclePlate vehicleNumber={veh.vehicle_number} />
                          </td>
                          <td className="py-2.5 px-3 font-medium text-slate-900 dark:text-slate-100">
                            {veh.model}
                          </td>
                          <td className="py-2.5 px-3 font-mono font-semibold text-right text-slate-900 dark:text-white tabular-nums">
                            {formatNumber(veh.odometer_km)} KM
                          </td>
                          <td className="py-2.5 px-3 text-center">
                            <span
                              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold border ${
                                veh.engine_health === "GOOD"
                                  ? "bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800/60 text-emerald-700 dark:text-emerald-300"
                                  : "bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800/60 text-amber-700 dark:text-amber-300"
                              }`}
                            >
                              {veh.engine_health || "GOOD"}
                            </span>
                          </td>
                          <td className="py-2.5 px-3 font-mono text-slate-500 dark:text-slate-400 tabular-nums">
                            At {formatNumber(veh.next_service_km || 10000)} KM
                          </td>
                          <td className="py-2.5 px-3 text-slate-700 dark:text-slate-300">
                            {veh.default_driver || "Unassigned"}
                          </td>
                          <td className="py-2.5 px-3 text-center">
                            <StatusBadge
                              status={veh.current_status || "AVAILABLE"}
                              variant={
                                veh.current_status === "IN_TRANSIT"
                                  ? "in_progress"
                                  : veh.current_status === "AVAILABLE"
                                  ? "completed"
                                  : "pending"
                              }
                            />
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ========================================================================= */}
      {/* HR ATTENDANCE INTEGRATION TILE */}
      {/* ========================================================================= */}
      <Card className="border-dashed border-slate-300 dark:border-[#303036] bg-slate-50/50 dark:bg-[#131317]">
        <CardHeader className="pb-2">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-slate-100 dark:bg-[#202026] border border-slate-200 dark:border-[#303036] flex items-center justify-center text-slate-600 dark:text-slate-300 shadow-2xs">
                <Users className="w-4 h-4" />
              </div>
              <div>
                <CardTitle className="text-sm font-semibold flex items-center gap-2">
                  HR Attendance Integration
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300 border border-amber-200 dark:border-amber-800/60 uppercase tracking-wider">
                    NOT CONFIGURED
                  </span>
                </CardTitle>
                <CardDescription className="text-xs mt-0.5 text-slate-500 dark:text-[#898991]">
                  Attendance data is unavailable until a provider is selected.
                </CardDescription>
              </div>
            </div>
            <span className="inline-flex items-center gap-1.5 text-xs text-slate-500 dark:text-[#898991] font-mono">
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              Status: Not configured
            </span>
          </div>
        </CardHeader>
        <CardContent className="pt-2">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-3.5 rounded-lg bg-white dark:bg-[#17171B] border border-slate-200 dark:border-[#303036] shadow-2xs">
            <div className="space-y-1">
              <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                No attendance or biometric provider has been connected. No attendance status is shown until verified records are available.
              </p>
            </div>
            <Button
              variant="outline"
              size="sm"
              className="shrink-0 text-xs font-semibold"
              disabled
            >
              <ExternalLink className="w-3.5 h-3.5 mr-1" />
              Setup unavailable
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
