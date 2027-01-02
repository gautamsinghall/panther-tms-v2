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
}: FilterBarProps) {
  const activeCount =
    (searchValue.trim() ? 1 : 0) +
    filters.filter((f) => f.value && f.value !== "ALL" && f.value !== "").length;

  const showClear = hasActiveFilters ?? activeCount > 0;

  return (
    <div
      className={cn(
        "pt-table-root flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-[var(--pt-card)] p-3.5 rounded-[var(--pt-radius-card)] border border-[var(--pt-border)] shadow-sm print:hidden",
        className
      )}
    >
      {/* Search & Filter Group */}
      <div className="flex flex-wrap items-center gap-2.5 flex-1 min-w-0">
        {onSearchChange && (
          <div className="relative w-full sm:flex-1 sm:min-w-[260px] sm:max-w-lg">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--pt-faint)] pointer-events-none" />
            <input
              type="text"
              value={searchValue}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder={searchPlaceholder}
              aria-label={searchPlaceholder}
              className="pt-focus-ring w-full h-[44px] pl-10 pr-8 text-[13.5px] font-medium rounded-[var(--pt-radius-control)] border-[1.5px] border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-text)] placeholder:text-[var(--pt-faint)] focus:border-[var(--pt-blue)] transition-all"
            />
            {searchValue && (
              <button
                type="button"
                onClick={() => onSearchChange("")}
                className="pt-focus-ring absolute right-2.5 top-1/2 -translate-y-1/2 p-1 rounded-md text-[var(--pt-faint)] hover:text-[var(--pt-text)] transition-colors cursor-pointer"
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
            <div key={filter.id} className="relative min-w-[140px] flex-1 sm:flex-initial sm:w-auto">
              <SearchableSelect
                size="sm"
                value={filter.value}
                onChange={(val) => filter.onChange(String(val))}
                options={filter.options}
                placeholder={filter.label}
                searchPlaceholder={`Filter ${filter.label}...`}
                buttonClassName={cn(
                  "h-[44px] rounded-[var(--pt-radius-control)] border-[1.5px] pr-3 text-[13.5px]",
                  isActive
                    ? "border-[var(--pt-blue)] font-bold bg-[var(--pt-row-hover)] text-[var(--pt-blue)]"
                    : "border-[var(--pt-border)] bg-[var(--pt-card)] hover:border-[var(--pt-blue)] text-[var(--pt-text-2)]"
                )}
              />
            </div>
          );
        })}

        {/* Active Filter Clear Button */}
        {showClear && onClear && (
          <button
            type="button"
            onClick={onClear}
            className="pt-focus-ring inline-flex items-center gap-1.5 h-[44px] px-3.5 text-[13px] font-bold text-[var(--pt-text-2)] hover:text-[var(--pt-text)] bg-[var(--pt-row-alt)] hover:border-[var(--pt-blue)] border border-[var(--pt-border)] rounded-[var(--pt-radius-control)] transition-all cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset</span>
            {activeCount > 0 && (
              <span className="px-1.5 py-0.5 rounded-full bg-[var(--pt-amber)] text-[#0F1E38] text-[11px] font-extrabold pt-tabular">
                {activeCount}
              </span>
            )}
          </button>
        )}
      </div>

      {/* Right Extra Controls (View toggle, custom export, etc.) */}
      {extraControls && (
        <div className="flex items-center gap-2 shrink-0">{extraControls}</div>
      )}
    </div>
  );
}
