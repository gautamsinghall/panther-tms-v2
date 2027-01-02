"use client";

import React from "react";
import { MoreVertical } from "lucide-react";
import { DropdownMenu, DropdownItem } from "@/components/ui/dropdown-menu";
import { useIsAllOfficesViewOnly, isMutatingActionNode } from "@/lib/auth";
import { RowAction } from "@/types/table";

export interface RowActionsMenuProps<T> {
  row: T;
  actions: RowAction<T>[];
}

/**
 * Standard 36px rounded-square kebab menu button with keyboard-accessible menu.
 * Destructive items are rendered red and sorted last.
 */
export function RowActionsMenu<T>({ row, actions }: RowActionsMenuProps<T>) {
  const isViewOnly = useIsAllOfficesViewOnly();

  const visible = actions.filter((a) => (a.hidden ? !a.hidden(row) : true));
  if (visible.length === 0) return null;

  const normalItems: DropdownItem[] = [];
  const dangerItems: DropdownItem[] = [];

  visible.forEach((a) => {
    const label = typeof a.label === "function" ? a.label(row) : a.label;
    const icon = typeof a.icon === "function" ? (a.icon as any)(row) : a.icon;
    const isDanger = a.variant === "danger" || Boolean(a.danger);
    const viewOnlyLocked =
      isViewOnly &&
      !a.allowInViewOnly &&
      (isDanger || isMutatingActionNode(label));

    const item: DropdownItem = {
      label,
      icon,
      variant: isDanger ? "danger" : "default",
      disabled: (a.disabled ? a.disabled(row) : false) || viewOnlyLocked,
      onClick: () => a.onClick(row),
    };

    if (isDanger) dangerItems.push(item);
    else normalItems.push(item);
  });

  const sortedItems = [...normalItems, ...dangerItems];

  return (
    <DropdownMenu
      align="right"
      trigger={
        <button
          type="button"
          onClick={(e) => e.stopPropagation()}
          aria-label="Row actions"
          title="Actions"
          className="pt-focus-ring w-[36px] h-[36px] rounded-[10px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[var(--pt-muted)] hover:text-[var(--pt-text)] hover:border-[var(--pt-blue)] inline-flex items-center justify-center transition-colors cursor-pointer"
        >
          <MoreVertical className="w-4 h-4" />
        </button>
      }
      items={sortedItems}
    />
  );
}
