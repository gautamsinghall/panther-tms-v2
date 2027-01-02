"use client";

import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { cn } from "@/lib/utils";

export interface PtTooltipTextProps {
  text?: string | null;
  fallback?: string;
  className?: string;
  as?: "span" | "div";
}

/**
 * Single-line ellipsis text that attaches an accessible app tooltip when truncated.
 * Uses a portal so table overflow-hidden containers never clip the tooltip.
 */
export function PtTooltipText({
  text,
  fallback = "—",
  className,
  as = "span",
}: PtTooltipTextProps) {
  const display = (text ?? "").trim();
  const textRef = useRef<HTMLElement>(null);
  const [isOverflowing, setIsOverflowing] = useState(false);
  const [isOpen, setIsOpen] = useState(false);
  const [pos, setPos] = useState<{ top: number; left: number } | null>(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    const el = textRef.current;
    if (!el || !display) {
      setIsOverflowing(false);
      return;
    }
    const measure = () => {
      setIsOverflowing(el.scrollWidth > el.clientWidth + 1);
    };
    measure();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, [display]);

  const openTip = () => {
    if (!isOverflowing || !textRef.current) return;
    const rect = textRef.current.getBoundingClientRect();
    setPos({
      top: Math.max(8, rect.top - 8),
      left: Math.min(window.innerWidth - 260, Math.max(12, rect.left)),
    });
    setIsOpen(true);
  };

  if (!display) {
    return <span className={cn("text-[var(--pt-faint)]", className)}>{fallback}</span>;
  }

  const Tag = as;

  return (
    <>
      <Tag
        ref={textRef as any}
        tabIndex={isOverflowing ? 0 : undefined}
        onMouseEnter={openTip}
        onMouseLeave={() => setIsOpen(false)}
        onFocus={openTip}
        onBlur={() => setIsOpen(false)}
        aria-label={isOverflowing ? display : undefined}
        className={cn(
          "block truncate min-w-0 max-w-full",
          isOverflowing && "pt-focus-ring rounded-sm cursor-help",
          className
        )}
      >
        {display}
      </Tag>

      {mounted && isOpen && isOverflowing && pos &&
        createPortal(
          <div
            role="tooltip"
            style={{
              position: "fixed",
              top: `${pos.top}px`,
              left: `${pos.left}px`,
              transform: "translateY(-100%)",
              zIndex: 9999,
            }}
            className="pointer-events-none max-w-[340px] rounded-xl px-3 py-2 text-[13px] font-medium leading-snug bg-[var(--pt-navy-1)] text-white border border-[var(--pt-border)] shadow-xl break-words"
          >
            {display}
          </div>,
          document.body
        )}
    </>
  );
}
