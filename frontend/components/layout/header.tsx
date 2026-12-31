"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  LogOut,
  ShieldCheck,
  User,
  Building2,
  Search,
  ChevronDown,
  Sun,
  Moon,
  Menu,
  Calendar,
  ScanSearch,
} from "lucide-react";
import { usePantherAI } from "@/components/ai";
import { DropdownMenu } from "@/components/ui/dropdown-menu";
import { CommandPalette } from "@/components/layout/command-palette";
import { NotificationsPopover } from "@/components/layout/notifications-popover";
import { OfficeSwitcher } from "@/components/layout/office-switcher";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { useTheme } from "@/lib/theme-context";
import { getStoredAuth, clearStoredAuth, useActiveFinancialYear, getFinancialYearOptions } from "@/lib/auth";
import { useWorkspaceTabs } from "@/lib/workspace-tabs-context";

export function Header() {
  const router = useRouter();
  const { isDark, toggleTheme } = useTheme();
  const { toggleAI } = usePantherAI();
  const { toggleMobileNav } = useWorkspaceTabs();
  const [activeFy, setActiveFy] = useActiveFinancialYear();
  const fyOptions = getFinancialYearOptions(5);
  const [isCommandPaletteOpen, setIsCommandPaletteOpen] = useState(false);
  const [authData, setAuthData] = useState<{
    userName: string;
    userEmail: string;
    role: string;
    designation?: string;
    tenantId: string;
    companyCode: string;
    companyName: string;
  } | null>(null);
  const [dateInfo, setDateInfo] = useState<{
    dayOfWeek: string;
    formattedDate: string;
    financialYear: string;
    fullTitle: string;
  } | null>(null);

  // Global Ctrl+K / Cmd+K keyboard shortcut listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setIsCommandPaletteOpen((prev) => !prev);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  useEffect(() => {
    const auth = getStoredAuth();
    if (auth && auth.user) {
      setAuthData({
        userName: auth.user.full_name || "Workspace User",
        userEmail: auth.user.email || "",
        role: auth.user.role || "EMPLOYEE",
        designation: auth.user.designation,
        tenantId: auth.tenantId || "",
        companyCode: auth.companyCode || "",
        companyName: auth.tenantName || auth.companyCode || "Workspace",
      });
    } else {
      setAuthData(null);
    }
  }, []);

  useEffect(() => {
    const now = new Date();
    const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const fullMonths = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
    const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    const fullDays = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
    const month = now.getMonth();
    const year = now.getFullYear();
    const day = now.getDate();
    const startYear = month >= 3 ? year : year - 1;
    const endYear = startYear + 1;

    setDateInfo({
      dayOfWeek: days[now.getDay()],
      formattedDate: `${day} ${months[month]} ${year}`,
      financialYear: `FY ${startYear}-${String(endYear).slice(-2)}`,
      fullTitle: `${fullDays[now.getDay()]}, ${day} ${fullMonths[month]} ${year} • Financial Year: ${startYear}-${endYear} (1 Apr ${startYear} – 31 Mar ${endYear})`,
    });
  }, []);

  const handleLogout = () => {
    clearStoredAuth();
    router.push("/login");
  };

  const displayRole =
    authData?.designation ||
    (authData?.role === "COMPANY_ADMIN"
      ? "Company Admin"
      : authData?.role === "EMPLOYEE"
      ? "Employee"
      : authData?.role || "User");

  return (
    <header className="h-14 sm:h-16 border-b border-slate-200/80 dark:border-[#22232E] bg-white/95 dark:bg-[#101013]/95 backdrop-blur-md px-2.5 sm:px-4 xl:px-5 flex items-center justify-between gap-1.5 sm:gap-2 z-20 shrink-0 select-none print:hidden">
      {/* Zone 1: Left - Mobile Menu Trigger + Organization + Branch Switcher */}
      <div className="flex items-center gap-1 sm:gap-2 min-w-0 shrink">
        {/* Mobile Sidebar Hamburger Trigger (Hidden on Desktop >= 1024px) */}
        <button
          type="button"
          onClick={toggleMobileNav}
          aria-label="Toggle navigation menu"
          className="lg:hidden p-1.5 sm:p-2 -ml-0.5 text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/10 rounded-xl transition-colors cursor-pointer shrink-0"
        >
          <Menu className="w-5 h-5" />
        </button>

        {authData && (
          <div className="flex items-center gap-1 sm:gap-2 px-1.5 sm:px-2.5 py-1 sm:py-1.5 rounded-lg bg-slate-50 dark:bg-[#17171B] border border-slate-200/80 dark:border-[#303036] hover:border-slate-300 hover:bg-slate-100/60 transition-all duration-150 shadow-2xs cursor-pointer group min-w-0 shrink">
            <Building2 className="w-3.5 h-3.5 text-slate-500 group-hover:text-indigo-600 transition-colors shrink-0 hidden xs:block sm:block" />
            <span className="text-xs font-semibold text-slate-800 dark:text-[#F5F5F7] group-hover:text-slate-900 transition-colors truncate hidden 2xl:inline max-w-[150px]">
              {authData.companyName}
            </span>
            {authData.companyCode ? (
              <span className="text-[10px] sm:text-xs font-mono font-bold text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-950/60 px-1.5 py-0.5 rounded border border-indigo-200/70 dark:border-indigo-800/60 group-hover:border-indigo-300 uppercase tracking-wider truncate max-w-[72px] sm:max-w-[110px]">
                {authData.companyCode}
              </span>
            ) : null}
          </div>
        )}

        <div className="h-4 w-[1px] bg-slate-200 dark:bg-white/10 hidden sm:block shrink-0" />

        <div className="min-w-0 shrink">
          <OfficeSwitcher />
        </div>

        {/* Current Date & Interactive Financial Year Switcher */}
        {dateInfo && (
          <>
            <div className="h-4 w-[1px] bg-slate-200 dark:bg-white/10 hidden md:block shrink-0" />
            <div
              className="hidden md:flex items-center gap-1.5 px-2 py-1 sm:py-1.5 rounded-lg bg-slate-50 dark:bg-[#17171B] border border-slate-200/80 dark:border-[#303036] hover:border-slate-300 dark:hover:border-slate-600 transition-all duration-150 shadow-2xs shrink-0 select-none group"
              title={dateInfo.fullTitle}
            >
              <div className="hidden xl:flex items-center gap-1.5 text-xs font-medium text-slate-700 dark:text-slate-200 whitespace-nowrap">
                <Calendar className="w-3.5 h-3.5 text-slate-400 dark:text-slate-500 group-hover:text-indigo-600 transition-colors shrink-0" />
                <span className="hidden 2xl:inline">{dateInfo.dayOfWeek}, </span>
                <span>{dateInfo.formattedDate}</span>
              </div>
              <div className="h-3.5 w-[1px] bg-slate-200 dark:bg-white/10 hidden xl:block shrink-0" />
              <div className="flex items-center gap-1 shrink-0">
                <select
                  aria-label="Select Financial Year"
                  value={activeFy}
                  onChange={(e) => setActiveFy(e.target.value)}
                  className="text-[10px] sm:text-xs font-mono font-bold text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 px-1.5 py-0.5 rounded border border-emerald-200/70 dark:border-emerald-800/60 tracking-tight shrink-0 cursor-pointer outline-none"
                >
                  {fyOptions.map((fy) => (
                    <option key={fy} value={fy}>
                      FY {fy}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Zone 2: Center - Global Search Command Palette (Shrinks dynamically, never overlaps) */}
      <div className="hidden md:flex flex-1 min-w-[120px] max-w-[360px] mx-1 xl:mx-2 items-center">
        <button
          type="button"
          onClick={() => setIsCommandPaletteOpen(true)}
          className="w-full flex items-center gap-2 px-2.5 xl:px-3 h-9 rounded-xl border border-slate-200/90 dark:border-[#303036] bg-slate-50/70 dark:bg-[#17171B] hover:bg-white dark:hover:bg-[#1E1E24] hover:border-slate-300 hover:shadow-xs text-xs text-slate-400 transition-all text-left cursor-pointer group select-none ring-0 outline-none focus:outline-none focus:ring-0 focus-visible:outline-none min-w-0"
          style={{ outline: "none" }}
          title="Search records (Ctrl + K)"
        >
          <Search className="w-3.5 h-3.5 text-slate-400 group-hover:text-indigo-600 transition-colors shrink-0" />
          <span className="flex-1 text-xs text-slate-400 group-hover:text-slate-600 transition-colors truncate">
            Search commands, LRs, invoices...
          </span>
          <kbd className="hidden xl:inline-flex px-1.5 py-0.5 text-[10px] font-mono bg-white dark:bg-[#101013] border border-slate-200/90 dark:border-[#303036] rounded text-slate-400 group-hover:text-slate-600 shadow-2xs transition-colors shrink-0">
            Ctrl K
          </kbd>
        </button>
      </div>

      {/* Zone 3: Right - Search trigger for mobile, AI, Controls, Profile */}
      <div className="flex items-center gap-1 sm:gap-2 shrink-0">
        {/* Mobile Search Icon Trigger */}
        <button
          type="button"
          onClick={() => setIsCommandPaletteOpen(true)}
          className="md:hidden w-8 h-8 sm:w-9 sm:h-9 flex items-center justify-center text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/10 rounded-xl transition-colors cursor-pointer shrink-0"
          title="Search records"
          aria-label="Search records"
        >
          <Search className="w-4 h-4" />
        </button>

        {/* Action Controls: Consignment 360, Notifications, Theme Switch & Parth AI */}
        <div className="flex items-center gap-1 sm:gap-1.5">
          <Link
            href="/transport/consignment-360"
            aria-label="Consignment 360° Traceability"
            title="Consignment 360° Traceability (Search any LR / Job)"
            className="hidden sm:flex items-center gap-1.5 px-2 py-1.5 rounded-xl text-xs font-semibold text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-950/50 hover:bg-indigo-100 dark:hover:bg-indigo-900/60 border border-indigo-200/80 dark:border-indigo-800/60 transition-colors cursor-pointer select-none shrink-0"
          >
            <ScanSearch className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400 shrink-0" />
            <span className="hidden 2xl:inline">360° Trace</span>
          </Link>
          <button
            type="button"
            onClick={toggleAI}
            aria-label="Open Parth AI (Ctrl+/)"
            title="Open Parth AI Copilot (Ctrl+/)"
            className="hidden sm:flex items-center gap-1.5 px-2 py-1.5 rounded-xl text-xs font-semibold text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950/50 hover:bg-blue-100 dark:hover:bg-blue-900/60 border border-blue-200/80 dark:border-blue-800/60 transition-colors cursor-pointer select-none shrink-0"
          >
            <div className="w-4 h-4 rounded-full overflow-hidden bg-[#0B2A5B] shrink-0 flex items-center justify-center">
              <img src="/panther-ai-icon.png" alt="Parth AI" className="w-full h-full object-cover" />
            </div>
            <span className="hidden xl:inline">Parth AI</span>
          </button>
          <NotificationsPopover />
          <div className="hidden sm:block shrink-0">
            <ThemeToggle />
          </div>
        </div>

        <div className="h-5 w-[1px] bg-slate-200 dark:bg-white/10 hidden sm:block shrink-0" />

        {/* User Profile Menu */}
        <DropdownMenu
          align="right"
          trigger={
            <button
              type="button"
              aria-label={`User account: ${authData?.userName || "User"}, role: ${displayRole}`}
              className="flex items-center gap-2 p-1 rounded-lg hover:bg-slate-100 dark:hover:bg-white/10 transition-colors cursor-pointer select-none shrink-0"
            >
              <div
                aria-hidden="true"
                className="w-7 h-7 rounded-lg bg-indigo-600 text-white flex items-center justify-center font-bold text-xs shadow-xs shrink-0 select-none group-hover:bg-indigo-700 transition-colors"
              >
                {authData?.userName ? authData.userName[0].toUpperCase() : "U"}
              </div>
              <div className="text-left hidden xl:block max-w-[130px]">
                <p className="text-xs font-semibold text-slate-900 dark:text-[#F5F5F7] leading-tight truncate">
                  {authData?.userName || "User"}
                </p>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-tight flex items-center gap-1 font-mono mt-0.5 truncate">
                  <ShieldCheck className="w-3.5 h-3.5 text-emerald-600 shrink-0 inline-block align-middle" aria-hidden="true" />
                  <span className="truncate">{displayRole}</span>
                </p>
              </div>
              <ChevronDown className="w-3.5 h-3.5 text-slate-400 hidden xl:block shrink-0" aria-hidden="true" />
            </button>
          }
          items={[
            {
              label: "User Profile",
              icon: <User className="w-4 h-4" />,
              onClick: () => router.push("/profile/account"),
            },
            {
              label: "Company Settings",
              icon: <Building2 className="w-4 h-4" />,
              onClick: () => router.push("/company/details"),
            },
            {
              label: isDark ? "Switch to Light Mode" : "Switch to Dark Mode",
              icon: isDark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-500" />,
              onClick: toggleTheme,
            },
            {
              label: "Sign Out",
              icon: <LogOut className="w-4 h-4" />,
              onClick: handleLogout,
              variant: "danger",
            },
          ]}
        />
      </div>

      {/* Global Command Palette Modal */}
      <CommandPalette
        isOpen={isCommandPaletteOpen}
        onClose={() => setIsCommandPaletteOpen(false)}
      />
    </header>
  );
}
