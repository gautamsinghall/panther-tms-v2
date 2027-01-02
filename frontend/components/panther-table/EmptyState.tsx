"use client";

import React from "react";
import { AlertCircle, Inbox, Plus, RotateCcw, SearchX } from "lucide-react";
import { cn } from "@/lib/utils";

export interface EmptyStateProps {
  kind?: "empty" | "filtered" | "error";
  title: string;
  description: string;
  icon?: React.ReactNode;
  action?: {
    label: string;
    onClick: () => void;
    icon?: React.ReactNode;
  };
  secondaryAction?: {
    label: string;
    onClick: () => void;
  };
  className?: string;
}

/**
 * Friendly empty / filtered / error banner inside the table card.
 */
export function EmptyState({
  kind = "empty",
  title,
  description,
  icon,
  action,
  secondaryAction,
  className,
}: EmptyStateProps) {
  const isError = kind === "error";
  const isFiltered = kind === "filtered";

  if (isError) {
    return (
      <div
        role="alert"
        className={cn(
          "m-6 rounded-[16px] border border-[var(--pt-red-border)] bg-[var(--pt-red-bg)] p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 text-left",
          className
        )}
      >
        <div className="flex items-start gap-3.5">
          <div className="w-10 h-10 rounded-xl bg-[var(--pt-card)] border border-[var(--pt-red-border)] flex items-center justify-center text-[var(--pt-red)] shrink-0">
            <AlertCircle className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-[15px] font-bold text-[var(--pt-red-text)]">{title}</h3>
            <p className="text-[13.5px] font-medium text-[var(--pt-text-2)] mt-0.5">{description}</p>
          </div>
        </div>
        {action && (
          <button
            type="button"
            onClick={action.onClick}
            className="pt-focus-ring inline-flex items-center justify-center gap-2 h-[40px] px-4 rounded-[11px] border border-[var(--pt-red-border)] bg-[var(--pt-card)] text-[13.5px] font-bold text-[var(--pt-red-text)] hover:brightness-95 cursor-pointer shrink-0"
          >
            <RotateCcw className="w-4 h-4" />
            <span>{action.label}</span>
          </button>
        )}
      </div>
    );
  }

  return (
    <div className={cn("py-14 px-6 flex flex-col items-center justify-center text-center", className)}>
      <div className="w-14 h-14 rounded-2xl bg-[var(--pt-grey-bg)] border border-[var(--pt-border)] flex items-center justify-center text-[var(--pt-muted)] mb-4">
        {icon ?? (isFiltered ? <SearchX className="w-6 h-6" /> : <Inbox className="w-6 h-6" />)}
      </div>
      <h3 className="text-[16px] font-bold text-[var(--pt-text)]">{title}</h3>
      <p className="text-[14px] font-medium text-[var(--pt-muted)] mt-1 max-w-md">{description}</p>
      {(action || secondaryAction) && (
        <div className="flex flex-wrap items-center justify-center gap-2.5 mt-5">
          {action && (
            <button
              type="button"
              onClick={action.onClick}
              className="pt-focus-ring pt-primary-btn inline-flex items-center gap-2 h-[42px] px-5 rounded-[12px] text-[14px] font-bold text-white cursor-pointer"
            >
              {action.icon ?? (!isFiltered ? <Plus className="w-4 h-4" /> : <RotateCcw className="w-4 h-4" />)}
              <span>{action.label}</span>
            </button>
          )}
          {secondaryAction && (
            <button
              type="button"
              onClick={secondaryAction.onClick}
              className="pt-focus-ring inline-flex items-center gap-2 h-[42px] px-4 rounded-[12px] border border-[var(--pt-border)] bg-[var(--pt-card)] text-[14px] font-bold text-[var(--pt-text-2)] hover:border-[var(--pt-blue)] cursor-pointer"
            >
              <span>{secondaryAction.label}</span>
            </button>
          )}
        </div>
      )}
    </div>
  );
}
