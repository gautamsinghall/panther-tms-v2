"use client";

import React, { useMemo } from "react";
import { Layers, Lock } from "lucide-react";
import { cn } from "@/lib/utils";

export function resolveSelectedSeries(seriesInfo: any, selectedSeriesId: string) {
  const opts = seriesInfo?.series_options;
  if (Array.isArray(opts) && opts.length > 0) {
    if (selectedSeriesId) {
      const found = opts.find((s: any) => String(s.id) === String(selectedSeriesId));
      if (found) return found;
    }
    return opts.find((s: any) => s.is_default) || opts[0];
  }
  return seriesInfo || null;
}

export function computeSeriesPreviewNumber(seriesOpt: any, voucherDate?: string): string {
  if (!seriesOpt) return "";
  if (seriesOpt.include_month && seriesOpt.next_number != null && seriesOpt.prefix != null) {
    let monthTag = String(new Date().getMonth() + 1).padStart(2, "0");
    if (voucherDate && /^\d{4}-\d{2}-\d{2}/.test(voucherDate)) {
      monthTag = voucherDate.slice(5, 7);
    }
    const pad = Math.max(1, Math.min(12, Number(seriesOpt.number_length || 4)));
    return `${seriesOpt.prefix}${monthTag}${String(seriesOpt.next_number).padStart(pad, "0")}${seriesOpt.suffix || ""}`;
  }
  return seriesOpt.next_number_formatted || "";
}

export function parseSeriesIdPayload(selectedSeriesId: string, seriesInfo: any): number | undefined {
  if (selectedSeriesId && /^\d+$/.test(selectedSeriesId)) {
    return parseInt(selectedSeriesId, 10);
  }
  const firstOpt = seriesInfo?.series_options?.[0];
  if (firstOpt?.id) return Number(firstOpt.id);
  if (seriesInfo?.id) return Number(seriesInfo.id);
  return undefined;
}

interface VoucherSeriesFieldsProps {
  seriesInfo: any;
  selectedSeriesId: string;
  onSelectSeriesId: (seriesId: string) => void;
  voucherDate?: string;
  editingVoucherNumber?: string | null;
  manualNumber?: string;
  onManualNumberChange?: (val: string) => void;
  numberLabel?: string;
}

export function VoucherSeriesFields({
  seriesInfo,
  selectedSeriesId,
  onSelectSeriesId,
  voucherDate,
  editingVoucherNumber,
  manualNumber = "",
  onManualNumberChange,
  numberLabel = "Voucher Number",
}: VoucherSeriesFieldsProps) {
  const seriesOptions = useMemo(() => {
    const opts = seriesInfo?.series_options;
    if (Array.isArray(opts) && opts.length > 0) {
      return opts.map((s: any) => ({
        value: String(s.id),
        label: s.display_label || `${s.series_name || s.prefix} (${computeSeriesPreviewNumber(s, voucherDate)})`,
      }));
    }
    if (seriesInfo?.configured && seriesInfo?.id) {
      return [
        {
          value: String(seriesInfo.id),
          label: `Default Series (${computeSeriesPreviewNumber(seriesInfo, voucherDate)})`,
        },
      ];
    }
    return [{ value: "", label: "Default System Sequence" }];
  }, [seriesInfo, voucherDate]);

  const activeSeries = useMemo(
    () => resolveSelectedSeries(seriesInfo, selectedSeriesId),
    [seriesInfo, selectedSeriesId]
  );

  const previewNumber = useMemo(
    () => computeSeriesPreviewNumber(activeSeries, voucherDate),
    [activeSeries, voucherDate]
  );

  const isManualMode = !editingVoucherNumber && activeSeries?.series_mode === "MANUAL";

  return (
    <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-5 sm:p-6 space-y-3 shadow-2xs">
      <h4 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white flex items-center gap-1.5">
        <Layers className="w-3.5 h-3.5 text-indigo-600" />
        Document Series & Sequencing
      </h4>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Select Series Sequence
          </label>
          {editingVoucherNumber ? (
            <input
              type="text"
              readOnly
              disabled
              value="Existing Series (Preserved on Edit)"
              className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-slate-100 dark:bg-[#101013] text-slate-500 dark:text-slate-400 cursor-not-allowed select-none"
            />
          ) : (
            <select
              value={selectedSeriesId || (seriesOptions[0]?.value ?? "")}
              disabled={seriesOptions.length <= 1}
              onChange={(e) => onSelectSeriesId(e.target.value)}
              className={cn(
                "w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-[#F5F5F7] focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs",
                seriesOptions.length <= 1
                  ? "bg-slate-100 dark:bg-[#101013] text-slate-500 dark:text-slate-400 cursor-not-allowed select-none"
                  : "cursor-pointer"
              )}
            >
              {seriesOptions.map((opt: any) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          )}
        </div>

        <div>
          <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1 flex items-center justify-between">
            <span>{numberLabel}</span>
            <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-[#101013] px-1.5 py-0.5 rounded border border-slate-200 dark:border-[#303036]">
              <Lock className="w-2.5 h-2.5 text-slate-500 dark:text-slate-400" />
              {editingVoucherNumber ? "Locked" : isManualMode ? "Manual / Auto-Next" : "Auto-Allocated"}
            </span>
          </label>
          {isManualMode && onManualNumberChange ? (
            <input
              type="text"
              value={manualNumber}
              onChange={(e) => onManualNumberChange(e.target.value)}
              placeholder={previewNumber || "Auto-picks next or enter manual #"}
              className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-bold rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-[#F5F5F7] placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs"
            />
          ) : (
            <input
              type="text"
              readOnly
              disabled
              value={editingVoucherNumber || previewNumber || ""}
              placeholder={previewNumber || "Auto-allocated sequence"}
              className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-bold rounded-xl border border-slate-200 dark:border-[#303036] bg-slate-100 dark:bg-[#101013] text-slate-700 dark:text-slate-300 cursor-not-allowed select-none focus:outline-none shadow-2xs"
            />
          )}
        </div>
      </div>
    </div>
  );
}
