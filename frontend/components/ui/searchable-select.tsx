"use client";

import React, { useState, useRef, useEffect, useLayoutEffect, useId, useCallback } from "react";
import { createPortal } from "react-dom";
import { ChevronDown, Search, Check, X, Plus } from "lucide-react";
import { cn, matchesPrefix } from "@/lib/utils";

export interface SearchableSelectOption {
  label: string;
  value: string | number;
  subLabel?: string;
  keywords?: string[];
}

export interface SearchableSelectProps {
  id?: string;
  name?: string;
  value?: string | number | null;
  options?: SearchableSelectOption[];
  onSearch?: (query: string) => Promise<SearchableSelectOption[]>;
  placeholder?: string;
  searchPlaceholder?: string;
  disabled?: boolean;
  error?: boolean;
  required?: boolean;
  onChange: (value: any) => void;
  onBlur?: () => void;
  className?: string;
  buttonClassName?: string;
  size?: "sm" | "md";
  allowCustom?: boolean;
  onAddNew?: () => void;
  addNewLabel?: string;
  addNewTitle?: string;
  hideAddNewOption?: boolean;
  portal?: boolean;
}

/**
 * Enterprise SearchableSelect (Combobox):
 * - Guarantees dropdown ALWAYS opens downwards (top-full mt-1.5)
 * - Built-in search/text filtering so users can quickly locate items
 * - Auto-focuses search input when opened
 * - Keyboard (Escape) & click-outside dismiss handling
 * - Clean visual hierarchy with checkmark on active item
 * - Quick "+ Add New" action support directly beside input & inside dropdown
 */
export function SearchableSelect({
  id,
  name,
  value,
  options = [],
  onSearch,
  placeholder = "Select an option...",
  searchPlaceholder = "Type to filter...",
  disabled = false,
  error = false,
  required = false,
  onChange,
  onBlur,
  className,
  buttonClassName,
  size = "md",
  allowCustom = false,
  onAddNew,
  addNewLabel,
  addNewTitle,
  hideAddNewOption = false,
  portal = false,
}: SearchableSelectProps) {
  const generatedId = useId();
  const controlId = id || `searchable-select-${generatedId}`;
  const listboxId = `${controlId}-listbox`;
  const [isOpen, setIsOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [remoteOptions, setRemoteOptions] = useState<SearchableSelectOption[] | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [lastSelectedOption, setLastSelectedOption] = useState<SearchableSelectOption | null>(null);
  const [menuStyle, setMenuStyle] = useState<React.CSSProperties>({});
  const containerRef = useRef<HTMLDivElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);

  const computeMenuStyle = useCallback((): React.CSSProperties => {
    if (!portal || !containerRef.current || typeof window === "undefined") return {};
    const rect = containerRef.current.getBoundingClientRect();
    const spaceBelow = window.innerHeight - rect.bottom;
    const openUp = spaceBelow < 250 && rect.top > spaceBelow;
    const width = Math.max(rect.width, 240);
    const left = Math.min(rect.left, Math.max(8, window.innerWidth - width - 8));

    if (openUp) {
      return {
        position: "fixed",
        left,
        bottom: window.innerHeight - rect.top + 6,
        width,
        zIndex: 9999,
      };
    }
    return {
      position: "fixed",
      left,
      top: rect.bottom + 6,
      width,
      zIndex: 9999,
    };
  }, [portal]);

  const updateMenuPosition = useCallback(() => {
    if (!portal) return;
    setMenuStyle(computeMenuStyle());
  }, [portal, computeMenuStyle]);

  // Find currently selected option (exact match or case-insensitive fallback)
  const availableOptions = remoteOptions ?? options;
  const findSelected = (val: string | number | null | undefined) => {
    if (val === undefined || val === null || val === "") {
      return (
        availableOptions.find((opt) => String(opt.value) === "") ||
        options.find((opt) => String(opt.value) === "")
      );
    }
    const valStr = String(val);
    const valLower = valStr.toLowerCase().trim();
    const pool = [availableOptions, options, lastSelectedOption ? [lastSelectedOption] : []];
    for (const list of pool) {
      const exact = list.find((opt) => String(opt.value) === valStr);
      if (exact) return exact;
    }
    for (const list of pool) {
      const ci = list.find((opt) => String(opt.value).toLowerCase() === valLower);
      if (ci) return ci;
    }
    if (allowCustom && valStr.trim() !== "") {
      return { label: valStr, value: valStr, subLabel: "Custom Entry" };
    }
    return undefined;
  };
  const selectedOption = findSelected(value);

  // Letter-by-letter prefix filter across label, subLabel, and keywords (direct label prefix sorted first)
  const filteredOptions = (() => {
    const query = searchQuery.trim().toLowerCase();
    if (!query) return availableOptions;
    return availableOptions
      .filter((opt) =>
        matchesPrefix([opt.label, opt.subLabel, ...(opt.keywords || [])], query)
      )
      .sort((a, b) => {
        const aDirect = matchesPrefix(a.label, query) ? 0 : 1;
        const bDirect = matchesPrefix(b.label, query) ? 0 : 1;
        return aDirect - bDirect;
      });
  })();
  const visibleOptions = filteredOptions.length > 100 ? filteredOptions.slice(0, 100) : filteredOptions;

  useEffect(() => {
    const query = searchQuery.trim();
    if (!onSearch || !isOpen || query.length < 1) {
      setRemoteOptions(null);
      setIsSearching(false);
      return;
    }

    let active = true;
    const timeout = window.setTimeout(() => {
      setIsSearching(true);
      onSearch(query)
        .then((results) => { if (active) setRemoteOptions(results); })
        .catch(() => { if (active) setRemoteOptions([]); })
        .finally(() => { if (active) setIsSearching(false); });
    }, 300);
    return () => {
      active = false;
      window.clearTimeout(timeout);
    };
  }, [isOpen, onSearch, searchQuery]);

  // Close when clicking outside (including portaled menu)
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      const target = e.target as Node;
      const inContainer = containerRef.current && containerRef.current.contains(target);
      const inMenu = menuRef.current && menuRef.current.contains(target);
      if (!inContainer && !inMenu) {
        if (isOpen) {
          setIsOpen(false);
          setSearchQuery("");
          onBlur?.();
        }
      }
    };

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isOpen) {
        setIsOpen(false);
        setSearchQuery("");
        onBlur?.();
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen, onBlur]);

  // Update portal coordinates synchronously on open, and track scroll/resize
  useLayoutEffect(() => {
    if (!isOpen || !portal) return;
    updateMenuPosition();
    window.addEventListener("scroll", updateMenuPosition, true);
    window.addEventListener("resize", updateMenuPosition);
    return () => {
      window.removeEventListener("scroll", updateMenuPosition, true);
      window.removeEventListener("resize", updateMenuPosition);
    };
  }, [isOpen, portal, updateMenuPosition]);

  // Auto-focus search input when opening
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => {
        searchInputRef.current?.focus();
      }, 50);
    }
  }, [isOpen]);

  const handleToggle = () => {
    if (disabled) return;
    if (!isOpen) {
      if (portal) {
        setMenuStyle(computeMenuStyle());
      }
      setIsOpen(true);
      setSearchQuery("");
    } else {
      setIsOpen(false);
      setSearchQuery("");
      onBlur?.();
    }
  };

  const handleSelect = (val: string | number) => {
    const selected = filteredOptions.find((option) => String(option.value) === String(val));
    if (selected) setLastSelectedOption(selected);
    onChange(val);
    setIsOpen(false);
    setSearchQuery("");
  };

  const dropdownMenu = isOpen ? (
    <div
      ref={menuRef}
      style={portal ? menuStyle : undefined}
      className={cn(
        portal
          ? "bg-white dark:bg-[#12131A] border border-slate-200 dark:border-[#22232E] rounded-xl shadow-2xl ring-1 ring-black/10 overflow-hidden flex flex-col"
          : "absolute top-full left-0 right-0 mt-1.5 z-[70] bg-white dark:bg-[#12131A] border border-slate-200 dark:border-[#22232E] rounded-xl shadow-xl ring-1 ring-black/5 overflow-hidden animate-in fade-in-0 zoom-in-95 duration-100 flex flex-col"
      )}
    >
      {/* Integrated Search Box */}
      <div className="p-2 border-b border-slate-100 dark:border-[#22232E] bg-slate-50/70 dark:bg-[#181926] sticky top-0 z-10">
        <div className="relative flex items-center">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 pointer-events-none" />
          <input
            ref={searchInputRef}
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                if (filteredOptions.length > 0) {
                  handleSelect(filteredOptions[0].value);
                }
              }
            }}
            placeholder={searchPlaceholder}
            className="w-full pl-8 pr-7 py-1.5 text-xs font-medium rounded-lg border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all"
            onClick={(e) => e.stopPropagation()}
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => setSearchQuery("")}
              className="absolute right-2 p-0.5 rounded text-slate-400 hover:text-slate-600 transition-colors"
            >
              <X className="w-3 h-3" />
            </button>
          )}
        </div>
      </div>

      {/* Options List */}
      <div id={listboxId} role="listbox" className="max-h-60 overflow-y-auto p-1.5 space-y-0.5 divide-y-0">
        {/* Empty/Placeholder option to clear */}
        {!required && (
          <button
            type="button"
            role="option"
            aria-selected={!value || value === ""}
            onClick={() => handleSelect("")}
            className={cn(
              "w-full text-left px-2.5 py-2 rounded-lg text-xs font-normal text-slate-400 hover:bg-slate-100 dark:hover:bg-[#1C1E2D] hover:text-slate-700 dark:hover:text-slate-200 transition-colors flex items-center justify-between cursor-pointer",
              (!value || value === "") && "bg-slate-50 dark:bg-[#171824] text-slate-600 dark:text-slate-300 font-medium"
            )}
          >
            <span>{placeholder}</span>
            {(!value || value === "") && <Check className="w-3.5 h-3.5 text-slate-400" />}
          </button>
        )}

        {allowCustom && searchQuery.trim().length > 0 && !filteredOptions.some((o) => String(o.value).toLowerCase() === searchQuery.trim().toLowerCase()) && (
          <button
            type="button"
            onClick={() => handleSelect(searchQuery.trim().toUpperCase())}
            className="w-full text-left px-2.5 py-2 rounded-lg text-xs font-semibold text-indigo-700 dark:text-indigo-300 bg-indigo-50/80 dark:bg-indigo-950/50 hover:bg-indigo-100 dark:hover:bg-indigo-900/60 transition-colors flex items-center justify-between cursor-pointer border border-indigo-200 dark:border-indigo-800/60 mb-1"
          >
            <div className="flex items-center gap-1.5 truncate">
              <span className="font-normal text-slate-500 dark:text-slate-400">Use:</span>
              <span className="font-mono font-bold">{searchQuery.trim().toUpperCase()}</span>
            </div>
            <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-indigo-100 dark:bg-indigo-900/80 text-indigo-800 dark:text-indigo-200 shrink-0">Select</span>
          </button>
        )}

        {isSearching ? (
          <div className="px-3 py-3 text-center">
            <p className="text-xs text-slate-500 font-medium">Searching locations...</p>
          </div>
        ) : visibleOptions.length > 0 ? (
          <>
            {visibleOptions.map((opt) => {
              const isSelected = String(opt.value) === String(value);
              return (
                <button
                  key={String(opt.value)}
                  type="button"
                  role="option"
                  aria-selected={isSelected}
                  onClick={() => handleSelect(opt.value)}
                  className={cn(
                    "w-full text-left px-2.5 py-2 rounded-lg text-xs font-medium transition-colors flex items-center justify-between cursor-pointer group/opt",
                    isSelected
                      ? "bg-indigo-50 dark:bg-indigo-950/80 text-indigo-700 dark:text-indigo-300 font-semibold"
                      : "text-slate-800 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-[#1C1E2D] hover:text-slate-900 dark:hover:text-white"
                  )}
                >
                  <div className="flex items-center justify-between w-full min-w-0 mr-2">
                    <span className="truncate">{opt.label}</span>
                    {opt.subLabel && (
                      <span
                        className={cn(
                          "text-[10px] shrink-0 ml-2 font-mono px-1.5 py-0.5 rounded",
                          isSelected
                            ? "bg-indigo-100/70 dark:bg-indigo-900/60 text-indigo-700 dark:text-indigo-300 font-semibold"
                            : "text-slate-400 dark:text-slate-500 group-hover/opt:text-slate-600 dark:group-hover/opt:text-slate-300 bg-slate-50 dark:bg-[#171824] border border-slate-100 dark:border-[#25283D]"
                        )}
                      >
                        {opt.subLabel}
                      </span>
                    )}
                  </div>
                  {isSelected && (
                    <Check className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
                  )}
                </button>
              );
            })}
            {filteredOptions.length > visibleOptions.length && (
              <div className="px-2.5 py-1.5 text-[10px] text-slate-400 text-center border-t border-slate-100 dark:border-[#22232E] mt-1">
                Showing {visibleOptions.length} of {filteredOptions.length} — type to filter
              </div>
            )}
          </>
        ) : (
          <div className="px-3 py-3 text-center">
            <p className="text-xs text-slate-500 font-medium">
              {onSearch && searchQuery.trim().length < 2 ? "Type at least 2 characters to search all locations" : "No matching options found"}
            </p>
          </div>
        )}
      </div>
    </div>
  ) : null;

  return (
    <div ref={containerRef} className={cn("relative w-full min-w-0", className)}>
      {/* Hidden input for standard form submission if needed */}
      {name && <input type="hidden" name={name} value={value ?? ""} />}

      <div className="flex items-center gap-1.5 w-full min-w-0">
        {/* Trigger Button */}
        <button
          id={controlId}
          type="button"
          role="combobox"
          aria-haspopup="listbox"
          aria-expanded={isOpen}
          aria-controls={listboxId}
          aria-required={required}
          aria-invalid={error}
          disabled={disabled}
          onClick={handleToggle}
          className={cn(
            "flex-1 min-w-0 text-left font-medium border bg-white dark:bg-[#0E0F15] flex items-center justify-between gap-2 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs cursor-pointer select-none",
            size === "sm" ? "h-9 px-3 text-xs rounded-lg" : "h-10 px-3.5 text-xs sm:text-sm rounded-xl",
            disabled
              ? "bg-slate-50 dark:bg-[#151620] text-slate-400 dark:text-slate-500 cursor-not-allowed border-slate-200 dark:border-[#22232E]"
              : "border-slate-200 dark:border-[#2B2E42] hover:border-slate-300 dark:hover:border-[#383A52] text-slate-900 dark:text-white",
            error && "border-rose-400 focus:ring-rose-500/20 focus:border-rose-500",
            isOpen && "border-indigo-600 ring-2 ring-indigo-500/20",
            buttonClassName
          )}
        >
          <span
            className={cn(
              "truncate",
              !selectedOption || selectedOption.value === ""
                ? "text-slate-400 font-normal"
                : "text-slate-900 dark:text-white font-medium"
            )}
          >
            {selectedOption ? selectedOption.label : placeholder}
          </span>
          <ChevronDown
            className={cn(
              "w-4 h-4 text-slate-400 shrink-0 transition-transform duration-200",
              isOpen && "rotate-180 text-indigo-600"
            )}
          />
        </button>

        {onAddNew && (
          <button
            type="button"
            disabled={disabled}
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              onAddNew();
            }}
            title={addNewTitle || addNewLabel || "Create new"}
            className={cn(
              "shrink-0 flex items-center justify-center border border-indigo-200 dark:border-indigo-800 bg-indigo-50/80 dark:bg-indigo-950/50 text-indigo-600 dark:text-indigo-400 hover:bg-indigo-600 hover:text-white hover:border-indigo-600 transition-all shadow-2xs cursor-pointer group focus:outline-none focus:ring-2 focus:ring-indigo-500/20",
              size === "sm" ? "h-9 w-9 rounded-lg" : "h-10 w-10 rounded-xl",
              disabled && "opacity-50 cursor-not-allowed pointer-events-none"
            )}
          >
            <Plus className="w-4 h-4 transition-transform group-hover:rotate-90 duration-200" />
          </button>
        )}
      </div>

      {portal && typeof document !== "undefined" ? (dropdownMenu ? createPortal(dropdownMenu, document.body) : null) : dropdownMenu}
    </div>
  );
}
