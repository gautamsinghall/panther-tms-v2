"use client";

import React from "react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useIsAllOfficesViewOnly, isMutatingActionNode } from "@/lib/auth";

export interface FormActionItem {
  label: string;
  variant?: string;
  type?: string;
  onClick?: () => void;
  isLoading?: boolean;
  disabled?: boolean;
  allowInViewOnly?: boolean;
}

export interface FormActionBarProps {
  onCancel?: () => void;
  cancelLabel?: string;
  submitLabel?: string;
  submitForm?: string;
  isSubmitting?: boolean;
  submitDisabled?: boolean;
  summary?: React.ReactNode;
  className?: string;
  actions?: FormActionItem[];
}

export function FormActionBar({
  onCancel,
  cancelLabel = "Cancel",
  submitLabel = "Save Changes",
  submitForm,
  isSubmitting = false,
  submitDisabled = false,
  summary,
  className,
  actions,
}: FormActionBarProps) {
  const isViewOnly = useIsAllOfficesViewOnly();
  if (actions && actions.length > 0) {
    return (
      <div
        className={cn(
          "flex w-full flex-col gap-4 sm:flex-row sm:items-center sm:justify-between",
          className
        )}
      >
        <div className="min-w-0 flex-1">{summary}</div>
        <div className="flex flex-wrap shrink-0 items-center justify-end gap-2.5 sm:gap-3">
          {actions.map((act, i) => {
            const viewOnlyLocked =
              isViewOnly &&
              !act.allowInViewOnly &&
              (act.type === "submit" || act.variant === "danger" || act.variant === "destructive" || isMutatingActionNode(act.label));
            return (
              <Button
                key={i}
                type={(act.type as "button" | "submit" | "reset") || "button"}
                variant={(act.variant as any) || "outline"}
                onClick={act.onClick}
                isLoading={act.isLoading}
                allowInViewOnly={act.allowInViewOnly}
                disabled={act.disabled || act.isLoading || viewOnlyLocked}
              >
                {act.label}
              </Button>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div
      className={cn(
        "flex w-full flex-col gap-4 sm:flex-row sm:items-center sm:justify-between",
        className
      )}
    >
      <div className="min-w-0 flex-1">{summary}</div>
      <div className="flex flex-wrap shrink-0 items-center justify-end gap-2.5 sm:gap-3">
        {onCancel && (
          <Button type="button" variant="outline" onClick={onCancel} disabled={isSubmitting}>
            {cancelLabel}
          </Button>
        )}
        <Button
          type="submit"
          form={submitForm}
          isLoading={isSubmitting}
          disabled={isSubmitting || submitDisabled}
        >
          {submitLabel}
        </Button>
      </div>
    </div>
  );
}
