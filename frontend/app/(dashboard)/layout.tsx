"use client";

import React, { useEffect, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { getStoredAuth, getActiveOffice, OfficeSummary, useIsAllOfficesViewOnly } from "@/lib/auth";
import { Sidebar } from "@/components/layout/sidebar";
import { Header } from "@/components/layout/header";
import { WorkspaceTabBar } from "@/components/layout/workspace-tab-bar";
import { WorkspaceTabsProvider, useWorkspaceTabs } from "@/lib/workspace-tabs-context";
import { MasterTabsContainer } from "@/components/masters/master-forms";
import { cn } from "@/lib/utils";
import { FileEdit, ArrowRight, Eye } from "lucide-react";
import { PantherAIProvider, PantherAILauncher, PantherAIPanel } from "@/components/ai";

function WorkspaceCanvas({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isViewOnly = useIsAllOfficesViewOnly();
  const { activeTab, isFormOpen, formTabInfo, setActiveTab, closeFormTab, masterTabs } = useWorkspaceTabs();
  const [officeKey, setOfficeKey] = useState<string>(() => {
    const off = getActiveOffice();
    return off?.id !== undefined ? String(off.id) : "default";
  });

  const isFormTabActive = activeTab === "form" && isFormOpen;
  const isMasterTabActive = activeTab.startsWith("master-") && masterTabs.some((t) => t.id === activeTab);
  const isMainCanvasVisible = !isFormTabActive && !isMasterTabActive;

  // Reset scroll position and guarantee list canvas visibility on in-app section/page navigation
  useEffect(() => {
    setActiveTab("list");
    const mainCanvas = document.getElementById("workspace-main-canvas");
    if (mainCanvas) {
      mainCanvas.scrollTop = 0;
    }
    const formCanvas = document.getElementById("workspace-form-canvas");
    if (formCanvas) {
      formCanvas.scrollTop = 0;
    }
  }, [pathname, setActiveTab]);

  // Self-heal activeTab if it is pointing to a closed form or nonexistent master tab
  useEffect(() => {
    if (activeTab === "form" && !isFormOpen) {
      setActiveTab("list");
    } else if (activeTab.startsWith("master-") && !masterTabs.some((t) => t.id === activeTab)) {
      setActiveTab(isFormOpen ? "form" : "list");
    }
  }, [activeTab, isFormOpen, masterTabs, setActiveTab]);

  useEffect(() => {
    const handleOfficeChange = (e: Event) => {
      const customEvent = e as CustomEvent<OfficeSummary>;
      const off = customEvent.detail;
      const keyId = off?.id !== undefined ? String(off.id) : "all";
      setOfficeKey((prev) => {
        const prevId = prev.split("-")[0];
        if (prevId === keyId) {
          return prev;
        }
        if (isFormOpen) {
          closeFormTab(false);
        }
        return `${keyId}-${Date.now()}`;
      });
    };

    window.addEventListener("panther_office_changed", handleOfficeChange);
    return () => window.removeEventListener("panther_office_changed", handleOfficeChange);
  }, [isFormOpen, closeFormTab]);

  return (
    <div
      data-view-only={isViewOnly ? "true" : undefined}
      className="flex-1 relative overflow-hidden flex flex-col min-w-0 print:overflow-visible print:block"
    >
      {/* Main List Canvas (Guaranteed visible when not viewing an active form or master tab) */}
      <main
        key={officeKey}
        id="workspace-main-canvas"
        className={cn(
          "flex-1 overflow-y-auto overflow-x-hidden [scrollbar-gutter:stable] px-4 py-5 pb-28 sm:px-6 sm:py-6 sm:pb-32 lg:px-6 lg:py-6 lg:pb-32 xl:px-7 xl:py-7 2xl:px-12 2xl:py-10 2xl:pb-36 pt-canvas-bg relative transition-opacity duration-150 ease-out print:overflow-visible print:p-0 print:bg-white",
          isMainCanvasVisible ? "block opacity-100 animate-in fade-in-50 duration-150" : "hidden opacity-0 print:hidden"
        )}
      >
        <div className="max-w-[1840px] mx-auto space-y-5 sm:space-y-6">
          {/* All Issuing Offices — Global View-Only Mode Banner */}
          {isViewOnly && (
            <div
              role="status"
              className="bg-amber-50/90 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/60 rounded-2xl px-4 py-2.5 flex items-center gap-3 shadow-2xs"
            >
              <div className="w-7 h-7 rounded-lg bg-amber-100 dark:bg-amber-900/50 border border-amber-200 dark:border-amber-700/60 flex items-center justify-center text-amber-700 dark:text-amber-300 shrink-0">
                <Eye className="w-3.5 h-3.5" />
              </div>
              <p className="text-xs text-amber-900 dark:text-amber-200">
                <strong className="font-semibold">All Issuing Offices — View-Only Mode:</strong>{" "}
                Creating, editing, and deleting records are disabled. Select a specific issuing office from the top bar to make changes.
              </p>
            </div>
          )}

          {/* Draft Notification Banner when viewing list while keeping an active form open in background */}
          {isFormOpen && activeTab === "list" && (
            <div className="bg-gradient-to-r from-indigo-50 via-white to-indigo-50/70 dark:from-[#171928] dark:via-[#141622] dark:to-[#171928] border border-indigo-200/90 dark:border-[#2E3150] rounded-2xl p-3.5 sm:p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs mb-4 sm:mb-6 animate-in slide-in-from-top-2 duration-200">
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-8 h-8 rounded-xl bg-indigo-600/10 dark:bg-indigo-500/20 border border-indigo-600/20 dark:border-indigo-500/30 flex items-center justify-center text-indigo-600 dark:text-indigo-400 shrink-0">
                  <FileEdit className="w-4 h-4" />
                </div>
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-bold text-slate-900 dark:text-white">
                      Form Draft in Progress
                    </span>
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-indigo-100 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border border-indigo-200/50 dark:border-indigo-800/60">
                      Background Tab
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">
                    You are browsing records while keeping{" "}
                    <strong className="text-indigo-900 dark:text-indigo-300 font-semibold">&ldquo;{formTabInfo?.title || "New Entry"}&rdquo;</strong>{" "}
                    open in the {formTabInfo?.badge ? formTabInfo.badge.toLowerCase() : "background tab"}.
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0 self-end sm:self-auto">
                <button
                  type="button"
                  onClick={() => setActiveTab("form")}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 sm:px-3.5 sm:py-2 bg-gradient-to-b from-indigo-500 to-indigo-600 border border-indigo-700/40 text-white text-xs font-semibold rounded-xl shadow-2xs hover:from-indigo-400 hover:to-indigo-500 transition-all cursor-pointer"
                >
                  <span>Return to {formTabInfo?.badge ? formTabInfo.badge.replace(/Tab/i, "").trim() : "Form"}</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => closeFormTab(true)}
                  className="px-3 py-1.5 sm:py-2 bg-white dark:bg-[#1A1D2B] hover:bg-slate-50 dark:hover:bg-[#23273A] text-slate-700 dark:text-slate-300 hover:text-rose-600 dark:hover:text-rose-400 text-xs font-semibold rounded-xl border border-slate-300 dark:border-[#2D3145] shadow-2xs transition-all cursor-pointer"
                >
                  Discard Draft
                </button>
              </div>
            </div>
          )}

          {children}
        </div>
      </main>

      {/* Form Canvas Portal Target (Visible when activeTab is "form" and form is open) */}
      <div
        id="workspace-form-canvas"
        className={cn(
          "flex-1 overflow-y-auto overflow-x-hidden [scrollbar-gutter:stable] p-3 pb-24 sm:p-5 sm:pb-28 lg:p-6 lg:pb-32 xl:p-7 xl:pb-36 bg-[#F3F5FC] dark:bg-[#0B0B0D] relative transition-opacity duration-150 ease-out print:overflow-visible print:p-0 print:bg-white",
          isFormTabActive ? "block opacity-100 animate-in fade-in-50 duration-150" : "hidden opacity-0 print:hidden"
        )}
      />

      {/* Master Tabs Canvas (Rendered when activeTab matches any master tab) */}
      <MasterTabsContainer key={`masters-${officeKey}`} />
    </div>
  );
}

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const [isAuthenticated, setIsAuthenticated] = useState<boolean | null>(null);

  useEffect(() => {
    const auth = getStoredAuth();
    if (!auth || !auth.accessToken) {
      setIsAuthenticated(false);
      router.replace("/login");
    } else {
      setIsAuthenticated(true);
    }
  }, [router]);

  // While verifying authentication or if unauthenticated, do NOT render Sidebar, Header, or Dashboard content
  if (!isAuthenticated) {
    return (
      <div className="flex h-screen w-full items-center justify-center bg-[#F3F5FC] dark:bg-[#0B0B0D]">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
          <span className="text-xs font-medium text-slate-500 dark:text-slate-400 font-mono">
            Verifying workspace session...
          </span>
        </div>
      </div>
    );
  }

  return (
    <WorkspaceTabsProvider>
      <PantherAIProvider>
        <div className="flex h-screen h-[100dvh] max-h-screen w-full overflow-hidden bg-[#F3F5FC] dark:bg-[#0B0B0D] print:h-auto print:max-h-none print:overflow-visible print:block print:bg-white">
          {/* Sidebar Navigation - Desktop is preserved, Mobile drawer slides over */}
          <Sidebar />

          {/* Main Content Column */}
          <div className="flex-1 flex flex-col min-w-0 overflow-hidden relative print:overflow-visible print:block">
            {/* Top Header */}
            <Header />

            {/* In-App Workspace Tab Bar */}
            <WorkspaceTabBar />

            {/* Workspace Canvas (handles List Canvas and Form Canvas switching) */}
            <WorkspaceCanvas>{children}</WorkspaceCanvas>
          </div>

          {/* Panther AI Assistant Layer */}
          <PantherAILauncher />
          <PantherAIPanel />
        </div>
      </PantherAIProvider>
    </WorkspaceTabsProvider>
  );
}
