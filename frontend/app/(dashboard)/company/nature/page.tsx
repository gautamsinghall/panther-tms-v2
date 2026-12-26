"use client";

import React, { useEffect, useState } from "react";
import { Truck, Package, Warehouse, Lock, CheckCircle2, AlertCircle, Loader2, Save } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { CompanyNavTabs } from "@/components/company/company-nav-tabs";
import { apiClient } from "@/lib/api-client";
import { toast } from "@/lib/toast";
import { cn } from "@/lib/utils";

interface CompanyNatureResponse {
  nature_transport?: boolean;
  nature_packing?: boolean;
  nature_warehouse?: boolean;
}

export default function CompanyNaturePage() {
  const [naturePacking, setNaturePacking] = useState(false);
  const [natureWarehouse, setNatureWarehouse] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const load = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const res = await apiClient<CompanyNatureResponse>("/api/v1/profile/company");
        if (!active || !res) return;
        setNaturePacking(Boolean(res.nature_packing));
        setNatureWarehouse(Boolean(res.nature_warehouse));
      } catch (err: any) {
        if (!active) return;
        setError(err?.message || "Failed to load company nature settings.");
      } finally {
        if (active) setIsLoading(false);
      }
    };
    load();
    return () => {
      active = false;
    };
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setError(null);
    try {
      const updated = await apiClient<CompanyNatureResponse>("/api/v1/profile/company", {
        method: "PUT",
        body: JSON.stringify({
          nature_transport: true,
          nature_packing: naturePacking,
          nature_warehouse: natureWarehouse,
        }),
      });
      setNaturePacking(Boolean(updated?.nature_packing ?? naturePacking));
      setNatureWarehouse(Boolean(updated?.nature_warehouse ?? natureWarehouse));
      toast.success("Company Nature updated successfully.");
    } catch (err: any) {
      const msg = err?.message || "Failed to save company nature settings.";
      setError(msg);
      toast.error(msg);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <PageHeader
        title="Company Nature"
        description="Configure the operational business divisions active for this company."
        breadcrumbs={[
          { label: "Dashboard", href: "/" },
          { label: "Company Settings", href: "/company/details" },
          { label: "Company Nature" },
        ]}
      />

      <CompanyNavTabs />

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-900/60 text-rose-700 dark:text-rose-300 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSave}>
        <Card className="p-6 space-y-5 border-slate-200 dark:border-[#22232E] bg-white dark:bg-[#12131A]">
          <div>
            <h3 className="text-sm font-bold text-slate-900 dark:text-white">
              Select Company Nature
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Transport is always enabled as the core business line. Packing and Warehouse can be enabled or disabled as needed.
            </p>
          </div>

          {isLoading ? (
            <div className="py-10 flex items-center justify-center gap-2 text-xs text-slate-500">
              <Loader2 className="w-4 h-4 animate-spin text-indigo-600" />
              <span>Loading company nature configuration...</span>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Transport — Permanently Selected & Disabled */}
              <label
                aria-disabled="true"
                className="relative flex flex-col justify-between gap-3 p-4 rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-slate-100/90 dark:bg-[#181922] opacity-80 cursor-not-allowed select-none"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <div className="w-9 h-9 rounded-lg bg-slate-200 dark:bg-[#232534] text-slate-600 dark:text-slate-300 flex items-center justify-center shrink-0">
                      <Truck className="w-4 h-4" />
                    </div>
                    <div>
                      <div className="text-sm font-bold text-slate-700 dark:text-slate-200">
                        Transport
                      </div>
                      <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-500 dark:text-slate-400">
                        <Lock className="w-2.5 h-2.5" /> Default &amp; Locked
                      </span>
                    </div>
                  </div>
                  <input
                    type="checkbox"
                    checked={true}
                    disabled
                    readOnly
                    aria-label="Transport (permanently selected)"
                    className="h-4 w-4 rounded border-slate-300 text-slate-500 cursor-not-allowed mt-0.5"
                  />
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  Core freight, LR/GR booking, dispatch, and fleet operations. Always enabled.
                </p>
              </label>

              {/* Packing — Selectable / Deselectable */}
              <label
                className={cn(
                  "relative flex flex-col justify-between gap-3 p-4 rounded-xl border transition-all cursor-pointer select-none",
                  naturePacking
                    ? "border-indigo-500 bg-indigo-50/50 dark:bg-indigo-950/20 dark:border-indigo-500/70 shadow-2xs"
                    : "border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] hover:border-slate-300 dark:hover:border-slate-600"
                )}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <div
                      className={cn(
                        "w-9 h-9 rounded-lg flex items-center justify-center shrink-0",
                        naturePacking
                          ? "bg-indigo-600 text-white"
                          : "bg-slate-100 dark:bg-[#1B1D29] text-slate-600 dark:text-slate-300"
                      )}
                    >
                      <Package className="w-4 h-4" />
                    </div>
                    <div>
                      <div className="text-sm font-bold text-slate-900 dark:text-white">
                        Packing
                      </div>
                      <span className="text-[10px] font-medium text-slate-500 dark:text-slate-400">
                        {naturePacking ? "Selected" : "Optional"}
                      </span>
                    </div>
                  </div>
                  <input
                    type="checkbox"
                    checked={naturePacking}
                    onChange={(e) => setNaturePacking(e.target.checked)}
                    aria-label="Packing"
                    className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 cursor-pointer mt-0.5"
                  />
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  Consignment packing jobs, palletization, and packing material handling.
                </p>
              </label>

              {/* Warehouse — Selectable / Deselectable */}
              <label
                className={cn(
                  "relative flex flex-col justify-between gap-3 p-4 rounded-xl border transition-all cursor-pointer select-none",
                  natureWarehouse
                    ? "border-indigo-500 bg-indigo-50/50 dark:bg-indigo-950/20 dark:border-indigo-500/70 shadow-2xs"
                    : "border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] hover:border-slate-300 dark:hover:border-slate-600"
                )}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <div
                      className={cn(
                        "w-9 h-9 rounded-lg flex items-center justify-center shrink-0",
                        natureWarehouse
                          ? "bg-indigo-600 text-white"
                          : "bg-slate-100 dark:bg-[#1B1D29] text-slate-600 dark:text-slate-300"
                      )}
                    >
                      <Warehouse className="w-4 h-4" />
                    </div>
                    <div>
                      <div className="text-sm font-bold text-slate-900 dark:text-white">
                        Warehouse
                      </div>
                      <span className="text-[10px] font-medium text-slate-500 dark:text-slate-400">
                        {natureWarehouse ? "Selected" : "Optional"}
                      </span>
                    </div>
                  </div>
                  <input
                    type="checkbox"
                    checked={natureWarehouse}
                    onChange={(e) => setNatureWarehouse(e.target.checked)}
                    aria-label="Warehouse"
                    className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 cursor-pointer mt-0.5"
                  />
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  Storage, inventory custody, inbound/outbound dock, and yard operations.
                </p>
              </label>
            </div>
          )}

          <div className="pt-3 border-t border-slate-100 dark:border-[#22232E] flex items-center justify-between gap-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
              <span>
                Active:{" "}
                <strong className="text-slate-700 dark:text-slate-200">
                  {["Transport", naturePacking && "Packing", natureWarehouse && "Warehouse"].filter(Boolean).join(", ")}
                </strong>
              </span>
            </div>

            <Button type="submit" disabled={isLoading || isSaving} className="gap-1.5">
              {isSaving ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Saving...</span>
                </>
              ) : (
                <>
                  <Save className="w-4 h-4" />
                  <span>Save Company Nature</span>
                </>
              )}
            </Button>
          </div>
        </Card>
      </form>
    </div>
  );
}
