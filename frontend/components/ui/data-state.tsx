import React from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileQuestion,
  FileSearch,
  Loader2,
  Settings2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export type DataStateKind =
  | "loading"
  | "error"
  | "not-configured"
  | "not-selected"
  | "no-records"
  | "no-results"
  | "success";

interface DataStateProps {
  kind: DataStateKind;
  title?: string;
  description?: string;
  action?: { label: string; onClick: () => void };
  compact?: boolean;
  className?: string;
}

const defaults: Record<DataStateKind, { title: string; description: string }> = {
  loading: { title: "Loading records", description: "Please wait while the latest data is retrieved." },
  error: { title: "Unable to load records", description: "The data could not be loaded. Try again." },
  "not-configured": { title: "Setup required", description: "Configure the required master before using this view." },
  "not-selected": { title: "Select an item", description: "Choose an item to view its records." },
  "no-records": { title: "No records yet", description: "Records will appear here after they are created." },
  "no-results": { title: "No search results", description: "No records match the current search or filters." },
  success: { title: "Complete", description: "The requested operation is complete." },
};

export function DataState({ kind, title, description, action, compact = false, className }: DataStateProps) {
  const Icon =
    kind === "loading"
      ? Loader2
      : kind === "error"
      ? AlertCircle
      : kind === "not-configured"
      ? Settings2
      : kind === "not-selected"
      ? FileQuestion
      : kind === "success"
      ? CheckCircle2
      : FileSearch;

  const tone =
    kind === "error"
      ? "bg-rose-50 dark:bg-rose-950/40 border-rose-100 dark:border-rose-800/60 text-rose-600 dark:text-rose-400"
      : kind === "not-configured"
      ? "bg-amber-50 dark:bg-amber-950/40 border-amber-100 dark:border-amber-800/60 text-amber-700 dark:text-amber-300"
      : kind === "success"
      ? "bg-emerald-50 dark:bg-emerald-950/40 border-emerald-100 dark:border-emerald-800/60 text-emerald-700 dark:text-emerald-300"
      : "bg-slate-50 dark:bg-[#1B1C24] border-slate-200/80 dark:border-[#303036] text-slate-500 dark:text-slate-400";

  return (
    <div className={cn("mx-auto max-w-sm text-center", compact ? "space-y-2 py-4" : "space-y-3 py-8", className)}>
      <div className={cn("mx-auto flex h-12 w-12 items-center justify-center rounded-2xl border shadow-2xs", tone)}>
        <Icon className={cn("h-6 w-6", kind === "loading" && "animate-spin")} />
      </div>
      <h4 className="text-sm font-bold text-slate-900 dark:text-white">{title || defaults[kind].title}</h4>
      <p className="text-xs leading-normal text-slate-500 dark:text-slate-400">{description || defaults[kind].description}</p>
      {action && (
        <Button
          type="button"
          variant="primary"
          size="sm"
          onClick={action.onClick}
          className="rounded-xl"
        >
          {action.label.replace(/^\+\s*/, "").trim()}
        </Button>
      )}
    </div>
  );
}

