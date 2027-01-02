"use client";

import React from "react";
import { cn } from "@/lib/utils";

export interface TableSkeletonProps {
  columns: number;
  rows?: number;
  showActions?: boolean;
  showCheckbox?: boolean;
}

/**
 * Shimmer skeleton rows rendered inside the exact same table grid.
 */
export function TableSkeleton({
  columns,
  rows = 6,
  showActions = true,
  showCheckbox = false,
}: TableSkeletonProps) {
  return (
    <>
      {Array.from({ length: rows }).map((_, rIdx) => (
        <tr key={`pt-skel-${rIdx}`} className="pt-tr border-b border-[var(--pt-row-border)]">
          {showCheckbox && (
            <td className="px-4 py-[18px] text-center">
              <div className="pt-skeleton w-4 h-4 rounded mx-auto" />
            </td>
          )}
          {Array.from({ length: columns }).map((__, cIdx) => (
            <td key={`pt-skel-c-${cIdx}`} className="px-[26px] py-[18px] align-middle">
              <div className="space-y-2">
                <div
                  className={cn(
                    "pt-skeleton h-4 rounded-md",
                    cIdx === 0 ? "w-28" : cIdx % 2 === 0 ? "w-36" : "w-24"
                  )}
                />
                <div className="pt-skeleton h-3 rounded-md w-20 opacity-75" />
              </div>
            </td>
          ))}
          {showActions && (
            <td className="px-4 py-[18px] text-right">
              <div className="pt-skeleton w-9 h-9 rounded-[10px] ml-auto" />
            </td>
          )}
        </tr>
      ))}
    </>
  );
}
