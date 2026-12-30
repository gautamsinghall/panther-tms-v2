import React from "react";

export type SortDirection = "asc" | "desc" | null;

export interface ColumnDef<T> {
  key?: string;
  id?: string; // alias for key
  header?: string;
  label?: string; // alias for header
  sortable?: boolean;
  align?: "left" | "center" | "right";
  isNumeric?: boolean; // Uses tabular-nums formatting
  width?: string;
  minWidth?: string;
  maxWidth?: string;
  nowrap?: boolean;
  sticky?: "left" | "right";
  hideBelow?: "sm" | "md" | "lg" | "xl" | "2xl";
  defaultVisible?: boolean;
  cell?: (row: T, index: number) => React.ReactNode;
  render?: (row: T, index: number) => React.ReactNode; // alias for cell
}

export interface RowAction<T> {
  label: string | ((row: T) => string);
  icon?: React.ReactNode | ((row: T) => React.ReactNode);
  onClick: (row: T) => void;
  variant?: "default" | "danger";
  danger?: boolean; // alias for variant="danger"
  disabled?: (row: T) => boolean;
  hidden?: (row: T) => boolean;
  allowInViewOnly?: boolean;
}

export type TableDensity = "comfortable" | "compact";
