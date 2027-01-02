import React from "react";
import { Search, X, SlidersHorizontal, RotateCcw } from "lucide-react";
import { cn } from "@/lib/utils";
import { SearchableSelect } from "@/components/ui/searchable-select";

export interface FilterOption {
  label: string;
  value: string;
}

export interface FilterItem {
  id: string;
  label: string;
  value: string;
  options: FilterOption[];
  onChange: (value: string) => void;
}

export interface FilterBarProps {
  searchValue?: string;
  onSearchChange?: (val: string) => void;
  searchPlaceholder?: string;
  filters?: FilterItem[];
  onClear?: () => void;
  hasActiveFilters?: boolean;
  extraControls?: React.ReactNode;
  className?: string;
  /** Render controls directly inside a parent toolbar without a separate outer card. */
  inline?: boolean;
}

/**
 * Standardized Enterprise FilterBar:
 * [ Search records... ] [ Filter Selectors ] [ Reset Filters ]
 */
export function FilterBar({
  searchValue = "",
  onSearchChange,
  searchPlaceholder = "Search records...",
  filters = [],
  onClear,
  hasActiveFilters,
  extraControls,
  className,
  inline = false,
}: FilterBarProps) {
  const activeCount =
    (searchValue.trim() ? 1 : 0) +
    filters.filter((f) => f.value && f.value !== "ALL" && f.value !== "").length;

  const showClear = hasActiveFilters ?? activeCount > 0;

  const controlsContent = (
    <>
      {/* Search & Filter Group */}
      <div className="flex flex-wrap items-center gap-2 flex-1 min-w-0">
        {onSearchChange && (
          <div className="relative w-full sm:flex-1 sm:min-w-[220px] sm:max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none" />
            <input
              type="text"
              value={searchValue}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder={searchPlaceholder}
              aria-label={searchPlaceholder}
              className="w-full h-9 pl-9 pr-8 text-xs font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
            />
            {searchValue && (
              <button
                type="button"
                onClick={() => onSearchChange("")}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 p-0.5 rounded-md text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 transition-colors cursor-pointer"
                title="Clear search"
                aria-label="Clear search"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        )}

        {/* Dynamic Select Filters */}
        {filters.map((filter) => {
          const isActive = filter.value && filter.value !== "ALL" && filter.value !== "";
          return (
            <div key={filter.id} className="relative min-w-[130px] flex-1 sm:flex-initial sm:w-auto">
              <SearchableSelect
                size="sm"
                value={filter.value}
                onChange={(val) => filter.onChange(String(val))}
                options={filter.options}
                placeholder={filter.label}
                searchPlaceholder={`Filter ${filter.label}...`}
                buttonClassName={cn(
                  "h-9 rounded-xl pr-2.5",
                  isActive
                    ? "border-indigo-300 dark:border-[#2E3150] font-semibold bg-indigo-50/80 dark:bg-[#171928] text-indigo-700 dark:text-indigo-300"
                    : "border-slate-200 dark:border-[#2A2B3D] hover:border-slate-300 dark:hover:border-[#383A52] text-slate-600 dark:text-slate-300"
                )}
              />
            </div>
          );
        })}

        {/* Extra inline controls (e.g. date range pickers) */}
        {extraControls && (
          <div className="flex flex-wrap items-center gap-2 shrink-0">{extraControls}</div>
        )}

        {/* Active Filter Clear Button */}
        {showClear && onClear && (
          <button
            type="button"
            onClick={onClear}
            className="inline-flex items-center gap-1.5 h-9 px-3 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white bg-slate-50 dark:bg-[#171824] hover:bg-slate-100 dark:hover:bg-[#1F2133] border border-slate-200 dark:border-[#2A2B3D] rounded-xl transition-all shadow-2xs cursor-pointer"
          >
            <RotateCcw className="w-3 h-3" />
            <span>Reset</span>
            {activeCount > 0 && (
              <span className="w-4 h-4 rounded-full bg-slate-200 dark:bg-[#25283D] text-slate-700 dark:text-slate-200 flex items-center justify-center text-[10px] font-bold font-mono">
                {activeCount}
              </span>
            )}
          </button>
        )}
      </div>
    </>
  );

  if (inline) {
    return (
      <div className={cn("flex flex-wrap items-center gap-2 flex-1 min-w-0", className)}>
        {controlsContent}
      </div>
    );
  }

  return (
    <div
      className={cn(
        "flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-white dark:bg-[#17171B] p-3 rounded-2xl border border-slate-200/90 dark:border-[#303036] shadow-2xs print:hidden",
        className
      )}
    >
      {controlsContent}
    </div>
  );
}
