"use client";

import React, { useState, useRef, useEffect, useLayoutEffect, useCallback } from "react";
import { createPortal } from "react-dom";
import { cn } from "@/lib/utils";

export interface DropdownItem {
  label: string;
  icon?: React.ReactNode;
  onClick: () => void;
  variant?: "default" | "danger";
  disabled?: boolean;
}

export interface DropdownMenuProps {
  trigger: React.ReactNode;
  items: DropdownItem[];
  align?: "left" | "right";
  className?: string;
}

export function DropdownMenu({ trigger, items, align = "right", className }: DropdownMenuProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const triggerRef = useRef<HTMLDivElement>(null);
  const popoverRef = useRef<HTMLDivElement>(null);
  const [menuStyle, setMenuStyle] = useState<React.CSSProperties>({
    position: "fixed",
    zIndex: 9999,
    visibility: "hidden",
    top: 0,
    left: 0,
  });

  useEffect(() => {
    setMounted(true);
  }, []);

  const computePosition = useCallback((): React.CSSProperties => {
    if (!triggerRef.current) {
      return { position: "fixed", zIndex: 9999, visibility: "hidden", top: 0, left: 0 };
    }
    const rect = triggerRef.current.getBoundingClientRect();
    const measuredHeight = popoverRef.current?.offsetHeight;
    const menuEstimatedHeight =
      measuredHeight && measuredHeight > 0 ? measuredHeight : Math.max(120, items.length * 36 + 16);
    const spaceBelow = window.innerHeight - rect.bottom;
    const spaceAbove = rect.top;

    // Flip upward when space below is tighter than the menu height and there is more room above
    const openUpward = spaceBelow < menuEstimatedHeight + 8 && spaceAbove > spaceBelow;

    const style: React.CSSProperties = {
      position: "fixed",
      zIndex: 9999,
      visibility: "visible",
    };

    if (openUpward) {
      style.bottom = `${Math.max(8, window.innerHeight - rect.top + 4)}px`;
    } else {
      style.top = `${Math.max(8, rect.bottom + 4)}px`;
    }

    if (align === "right") {
      const rightCoord = window.innerWidth - rect.right;
      style.right = `${Math.max(8, rightCoord)}px`;
    } else {
      style.left = `${Math.max(8, rect.left)}px`;
    }

    return style;
  }, [align, items.length]);

  const updatePosition = useCallback(() => {
    setMenuStyle(computePosition());
  }, [computePosition]);

  useLayoutEffect(() => {
    if (!isOpen) return;
    updatePosition();
  }, [isOpen, updatePosition]);

  useEffect(() => {
    if (!isOpen) return;

    function handleScroll(event: Event) {
      if (popoverRef.current && popoverRef.current.contains(event.target as Node)) {
        return;
      }
      setIsOpen(false);
    }

    function handleResize() {
      setIsOpen(false);
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
        const btn = triggerRef.current?.querySelector("button, [tabindex]") as HTMLElement | null;
        btn?.focus();
        return;
      }
      if (!popoverRef.current) return;
      const menuItems = Array.from(
        popoverRef.current.querySelectorAll<HTMLButtonElement>('[role="menuitem"]:not(:disabled)')
      );
      if (menuItems.length === 0) return;
      const currentIdx = menuItems.indexOf(document.activeElement as HTMLButtonElement);
      if (event.key === "ArrowDown") {
        event.preventDefault();
        const nextIdx = currentIdx < 0 ? 0 : (currentIdx + 1) % menuItems.length;
        menuItems[nextIdx]?.focus();
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        const prevIdx = currentIdx <= 0 ? menuItems.length - 1 : currentIdx - 1;
        menuItems[prevIdx]?.focus();
      } else if (event.key === "Home") {
        event.preventDefault();
        menuItems[0]?.focus();
      } else if (event.key === "End") {
        event.preventDefault();
        menuItems[menuItems.length - 1]?.focus();
      }
    }

    function handleClickOutside(event: MouseEvent) {
      const target = event.target as Node;
      if (
        (triggerRef.current && triggerRef.current.contains(target)) ||
        (popoverRef.current && popoverRef.current.contains(target))
      ) {
        return;
      }
      setIsOpen(false);
    }

    window.addEventListener("scroll", handleScroll, true);
    window.addEventListener("resize", handleResize);
    document.addEventListener("keydown", handleKeyDown);
    document.addEventListener("mousedown", handleClickOutside);

    return () => {
      window.removeEventListener("scroll", handleScroll, true);
      window.removeEventListener("resize", handleResize);
      document.removeEventListener("keydown", handleKeyDown);
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [isOpen]);

  return (
    <>
      <div
        ref={triggerRef}
        onMouseDown={(e) => {
          // Prevent browser auto-scrolling sticky/overflow ancestors when focusing the trigger button on click
          e.preventDefault();
        }}
        onClick={(e) => {
          e.stopPropagation();
          setIsOpen((prev) => {
            const next = !prev;
            if (next) {
              setMenuStyle(computePosition());
            }
            return next;
          });
        }}
        className="inline-block"
      >
        {trigger}
      </div>

      {isOpen &&
        mounted &&
        createPortal(
          <div
            ref={popoverRef}
            role="menu"
            style={menuStyle}
            onClick={(e) => e.stopPropagation()}
            className={cn(
              "min-w-[160px] max-w-[calc(100vw-1rem)] rounded-xl border border-slate-200/90 dark:border-[#303036] bg-white dark:bg-[#17171B] p-1.5 shadow-xl animate-in fade-in-0 zoom-in-95",
              className
            )}
          >
            {items.map((item, index) => (
              <button
                key={index}
                type="button"
                role="menuitem"
                disabled={item.disabled}
                onClick={(e) => {
                  e.stopPropagation();
                  if (!item.disabled) {
                    item.onClick();
                    setIsOpen(false);
                  }
                }}
                className={cn(
                  "flex w-full items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-[#222430] hover:text-slate-900 dark:hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer text-left",
                  item.variant === "danger" && "text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40 hover:text-rose-700 dark:hover:text-rose-300"
                )}
              >
                {item.icon && <span className="w-3.5 h-3.5 shrink-0">{item.icon}</span>}
                <span>{item.label}</span>
              </button>
            ))}
          </div>,
          document.body
        )}
    </>
  );
}
