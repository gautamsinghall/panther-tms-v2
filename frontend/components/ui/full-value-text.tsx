"use client";

import React, { useEffect, useId, useRef, useState } from "react";
import { cn } from "@/lib/utils";

export interface FullValueTextProps {
  text?: string | null;
  fallback?: string;
  maxLines?: 1 | 2;
  className?: string;
  popoverTitle?: string;
}

/**
 * Accessible text cell for dense tables:
 * - Avoids premature single-line clipping by supporting 1 or 2 clean lines.
 * - Detects real DOM overflow and exposes a keyboard- and touch-accessible
 *   popover trigger so full values are reachable without a mouse hover.
 */
export function FullValueText({
  text,
  fallback = "—",
  maxLines = 2,
  className,
  popoverTitle,
}: FullValueTextProps) {
  const display = (text ?? "").trim();
  const textRef = useRef<HTMLSpanElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const popoverId = useId();

  const [isOverflowing, setIsOverflowing] = useState(false);
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    const el = textRef.current;
    if (!el || !display) {
      setIsOverflowing(false);
      return;
    }

    const measure = () => {
      const clippedW = el.scrollWidth > el.clientWidth + 1;
      const clippedH = el.scrollHeight > el.clientHeight + 1;
      setIsOverflowing(clippedW || clippedH);
    };

    measure();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, [display, maxLines, isOverflowing]);

  useEffect(() => {
    if (!isOpen) return;
    const onPointerDown = (e: MouseEvent | TouchEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", onPointerDown);
    document.addEventListener("touchstart", onPointerDown, { passive: true });
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      document.removeEventListener("touchstart", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [isOpen]);

  if (!display) {
    return <span className={cn("text-slate-400 dark:text-slate-500", className)}>{fallback}</span>;
  }

  const clampClass = maxLines === 1 ? "truncate block" : "line-clamp-2 break-words";

  return (
    <div ref={containerRef} className="relative min-w-0 max-w-full">
      {isOverflowing ? (
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            setIsOpen((prev) => !prev);
          }}
          aria-expanded={isOpen}
          aria-controls={popoverId}
          aria-label={`${display} (activate to view full text)`}
          title={display}
          className={cn(
            "block text-left w-full rounded-sm transition-colors cursor-pointer",
            "underline decoration-dotted decoration-slate-300 dark:decoration-slate-600 underline-offset-2",
            "hover:text-indigo-700 dark:hover:text-indigo-300",
            "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1 dark:focus-visible:ring-offset-[#111219]"
          )}
        >
          <span ref={textRef} className={cn(clampClass, className)}>
            {display}
          </span>
        </button>
      ) : (
        <span ref={textRef} className={cn(clampClass, className)}>
          {display}
        </span>
      )}

      {isOverflowing && isOpen && (
        <div
          id={popoverId}
          role="dialog"
          aria-label={popoverTitle || "Full value"}
          onClick={(e) => e.stopPropagation()}
          className="absolute left-0 top-full mt-1.5 z-50 w-max max-w-[min(22rem,80vw)] rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#17171B] px-3 py-2 text-xs font-medium text-slate-900 dark:text-slate-100 shadow-xl break-words whitespace-normal leading-relaxed animate-in fade-in-0 zoom-in-95 duration-100"
        >
          {popoverTitle && (
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400 dark:text-slate-500 mb-0.5">
              {popoverTitle}
            </div>
          )}
          <div>{display}</div>
        </div>
      )}
    </div>
  );
}
