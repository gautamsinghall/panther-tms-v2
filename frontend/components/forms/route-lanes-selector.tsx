"use client";

import React, { useEffect, useMemo, useState } from "react";
import { ArrowRight, MapPin, Plus, Route, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { SearchableSelect, SearchableSelectOption } from "@/components/ui/searchable-select";
import { apiClient } from "@/lib/api-client";

export interface RouteLaneValue {
  from_location_id: number | "";
  from_location_name?: string;
  to_location_id: number | "";
  to_location_name?: string;
}

export interface RouteLanePayload {
  from_location_id: number;
  from_location_name?: string;
  to_location_id: number;
  to_location_name?: string;
}

interface LocationApiRow {
  id: number;
  city_name: string;
  state?: string | null;
  location_code?: string | null;
  pincode?: string | null;
}

function formatLocationLabel(loc: LocationApiRow): string {
  if (loc.city_name && loc.state) return `${loc.city_name}, ${loc.state}`;
  return loc.city_name || loc.state || loc.location_code || `Location #${loc.id}`;
}

function toSelectOption(loc: LocationApiRow): SearchableSelectOption {
  const label = formatLocationLabel(loc);
  const subLabel = [loc.location_code, loc.pincode].filter(Boolean).join(" • ") || undefined;
  return {
    value: loc.id,
    label,
    subLabel,
    keywords: [loc.city_name, loc.state || "", loc.location_code || "", loc.pincode || ""].filter(Boolean),
  };
}

export function sanitizeRouteLanes(raw: unknown): { lanes: RouteLanePayload[]; error?: string } {
  if (!Array.isArray(raw) || raw.length === 0) return { lanes: [] };
  const seen = new Set<string>();
  const lanes: RouteLanePayload[] = [];
  for (let i = 0; i < raw.length; i++) {
    const item = raw[i] as Partial<RouteLaneValue> | null;
    if (!item) continue;
    const hasFrom = item.from_location_id !== "" && item.from_location_id !== null && item.from_location_id !== undefined;
    const hasTo = item.to_location_id !== "" && item.to_location_id !== null && item.to_location_id !== undefined;
    if (!hasFrom && !hasTo) continue;
    if (!hasFrom || !hasTo) {
      return { lanes: [], error: `Route lane #${i + 1} requires both From and To locations.` };
    }
    const fromId = Number(item.from_location_id);
    const toId = Number(item.to_location_id);
    if (!Number.isFinite(fromId) || !Number.isFinite(toId)) {
      return { lanes: [], error: `Route lane #${i + 1} has an invalid location.` };
    }
    if (fromId === toId) {
      return { lanes: [], error: `Route lane #${i + 1}: From and To locations cannot be the same.` };
    }
    const key = `${fromId}->${toId}`;
    if (seen.has(key)) continue;
    seen.add(key);
    lanes.push({
      from_location_id: fromId,
      from_location_name: item.from_location_name || undefined,
      to_location_id: toId,
      to_location_name: item.to_location_name || undefined,
    });
  }
  return { lanes };
}

export function RouteLaneBadges({ lanes }: { lanes?: RouteLaneValue[] | null }) {
  const valid = (lanes || []).filter((l) => l.from_location_id && l.to_location_id);
  if (valid.length === 0) {
    return <span className="text-xs text-slate-400 dark:text-slate-500">—</span>;
  }
  const preview = valid.slice(0, 2);
  const extra = valid.length - preview.length;
  return (
    <div className="flex flex-wrap gap-1 max-w-[260px]">
      {preview.map((lane, idx) => (
        <span
          key={`${lane.from_location_id}-${lane.to_location_id}-${idx}`}
          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-medium bg-indigo-50 text-indigo-700 border border-indigo-200/80 dark:bg-indigo-950/50 dark:text-indigo-300 dark:border-indigo-800/70"
        >
          <span className="truncate max-w-[95px]">{lane.from_location_name || `#${lane.from_location_id}`}</span>
          <ArrowRight className="w-3 h-3 shrink-0 opacity-70" />
          <span className="truncate max-w-[95px]">{lane.to_location_name || `#${lane.to_location_id}`}</span>
        </span>
      ))}
      {extra > 0 && (
        <span className="inline-flex items-center px-1.5 py-0.5 rounded-md text-[10px] font-semibold bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          +{extra} more
        </span>
      )}
    </div>
  );
}

interface RouteLanesSelectorProps {
  value: RouteLaneValue[];
  onChange: (lanes: RouteLaneValue[]) => void;
  disabled?: boolean;
}

export function RouteLanesSelector({ value, onChange, disabled = false }: RouteLanesSelectorProps) {
  const lanes: RouteLaneValue[] = Array.isArray(value) ? value : [];
  const [locations, setLocations] = useState<LocationApiRow[]>([]);
  const [isLoadingLocations, setIsLoadingLocations] = useState(false);

  useEffect(() => {
    let active = true;
    async function loadAllLocations() {
      setIsLoadingLocations(true);
      try {
        const first = await apiClient<{ items: LocationApiRow[]; total: number; page_size: number }>(
          "/api/v1/general/locations?page=1&page_size=100&active=true"
        );
        let collected = Array.isArray(first?.items) ? [...first.items] : [];
        const total = Number(first?.total || collected.length);
        const pageSize = Number(first?.page_size || 100);
        if (total > collected.length && pageSize > 0) {
          const totalPages = Math.ceil(total / pageSize);
          const rest = await Promise.all(
            Array.from({ length: totalPages - 1 }, (_, i) =>
              apiClient<{ items: LocationApiRow[] }>(
                `/api/v1/general/locations?page=${i + 2}&page_size=${pageSize}&active=true`
              ).catch(() => ({ items: [] }))
            )
          );
          for (const pageRes of rest) {
            if (Array.isArray(pageRes?.items)) {
              collected = collected.concat(pageRes.items);
            }
          }
        }
        if (active) setLocations(collected);
      } catch {
        if (active) setLocations([]);
      } finally {
        if (active) setIsLoadingLocations(false);
      }
    }
    loadAllLocations();
    return () => {
      active = false;
    };
  }, []);

  const locationOptions = useMemo(() => locations.map(toSelectOption), [locations]);

  const optionLabelMap = useMemo(() => {
    const map = new Map<number, string>();
    locations.forEach((loc) => map.set(loc.id, formatLocationLabel(loc)));
    lanes.forEach((lane) => {
      if (lane.from_location_id && lane.from_location_name && !map.has(Number(lane.from_location_id))) {
        map.set(Number(lane.from_location_id), lane.from_location_name);
      }
      if (lane.to_location_id && lane.to_location_name && !map.has(Number(lane.to_location_id))) {
        map.set(Number(lane.to_location_id), lane.to_location_name);
      }
    });
    return map;
  }, [locations, lanes]);

  const mergedOptionsForLane = (lane: RouteLaneValue): SearchableSelectOption[] => {
    const opts = [...locationOptions];
    const existingIds = new Set(opts.map((o) => Number(o.value)));
    if (lane.from_location_id && !existingIds.has(Number(lane.from_location_id))) {
      existingIds.add(Number(lane.from_location_id));
      opts.push({
        value: Number(lane.from_location_id),
        label: lane.from_location_name || `Location #${lane.from_location_id}`,
      });
    }
    if (lane.to_location_id && !existingIds.has(Number(lane.to_location_id))) {
      opts.push({
        value: Number(lane.to_location_id),
        label: lane.to_location_name || `Location #${lane.to_location_id}`,
      });
    }
    return opts;
  };

  const handleSearchLocations = async (query: string): Promise<SearchableSelectOption[]> => {
    try {
      const res = await apiClient<LocationApiRow[]>(
        `/api/v1/general/locations/search?q=${encodeURIComponent(query)}`
      );
      if (Array.isArray(res) && res.length > 0) {
        setLocations((prev) => {
          const existing = new Set(prev.map((l) => l.id));
          const added = res.filter((l) => !existing.has(l.id));
          return added.length > 0 ? [...prev, ...added] : prev;
        });
      }
      return Array.isArray(res) ? res.map(toSelectOption) : [];
    } catch {
      return [];
    }
  };

  const addLane = () => {
    onChange([...lanes, { from_location_id: "", to_location_id: "" }]);
  };

  const removeLane = (idx: number) => {
    onChange(lanes.filter((_, i) => i !== idx));
  };

  const updateLaneField = (idx: number, side: "from" | "to", rawVal: any) => {
    const locId = rawVal === "" || rawVal === null || rawVal === undefined ? "" : Number(rawVal);
    const locName = locId !== "" ? optionLabelMap.get(Number(locId)) : undefined;
    const next = lanes.map((lane, i) => {
      if (i !== idx) return lane;
      if (side === "from") {
        return { ...lane, from_location_id: locId as number | "", from_location_name: locName };
      }
      return { ...lane, to_location_id: locId as number | "", to_location_name: locName };
    });
    onChange(next);
  };

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
          <Route className="w-3.5 h-3.5 text-indigo-500" />
          <span>
            {lanes.filter((l) => l.from_location_id && l.to_location_id).length} route{" "}
            {lanes.filter((l) => l.from_location_id && l.to_location_id).length === 1 ? "lane" : "lanes"} configured
          </span>
          {isLoadingLocations && <span className="text-[11px] text-slate-400">(Loading locations...)</span>}
        </div>
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={disabled}
          onClick={addLane}
          className="h-8 text-xs font-semibold gap-1.5"
        >
          <Plus className="w-3.5 h-3.5" />
          Add Route Lane
        </Button>
      </div>

      {lanes.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-200 dark:border-[#2B2E42] bg-slate-50/70 dark:bg-[#101015] p-4 text-center space-y-2">
          <MapPin className="w-5 h-5 text-slate-400 mx-auto" />
          <p className="text-xs text-slate-500 dark:text-slate-400">
            No route lanes added yet. Add one or more From → To location corridors this partner operates on.
          </p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {lanes.map((lane, idx) => {
            const opts = mergedOptionsForLane(lane);
            const sameSpot =
              lane.from_location_id !== "" &&
              lane.to_location_id !== "" &&
              Number(lane.from_location_id) === Number(lane.to_location_id);
            const isDuplicate =
              lane.from_location_id !== "" &&
              lane.to_location_id !== "" &&
              lanes.some(
                (other, oIdx) =>
                  oIdx < idx &&
                  Number(other.from_location_id) === Number(lane.from_location_id) &&
                  Number(other.to_location_id) === Number(lane.to_location_id)
              );

            return (
              <div
                key={idx}
                className="rounded-xl border border-slate-200/90 dark:border-[#262836] bg-slate-50/60 dark:bg-[#15161F] p-3 space-y-1.5"
              >
                <div className="grid grid-cols-1 md:grid-cols-[1fr_auto_1fr_auto] items-center gap-2.5">
                  <div>
                    <span className="block text-[10px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
                      From Location
                    </span>
                    <SearchableSelect
                      value={lane.from_location_id}
                      options={opts}
                      onSearch={handleSearchLocations}
                      placeholder="Select origin location..."
                      searchPlaceholder="Search city or state..."
                      disabled={disabled}
                      portal
                      size="sm"
                      onChange={(v) => updateLaneField(idx, "from", v)}
                    />
                  </div>

                  <div className="hidden md:flex items-center justify-center pt-4 text-slate-400">
                    <ArrowRight className="w-4 h-4" />
                  </div>

                  <div>
                    <span className="block text-[10px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
                      To Location
                    </span>
                    <SearchableSelect
                      value={lane.to_location_id}
                      options={opts}
                      onSearch={handleSearchLocations}
                      placeholder="Select destination location..."
                      searchPlaceholder="Search city or state..."
                      disabled={disabled}
                      portal
                      size="sm"
                      onChange={(v) => updateLaneField(idx, "to", v)}
                    />
                  </div>

                  <div className="flex justify-end md:pt-4">
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      disabled={disabled}
                      onClick={() => removeLane(idx)}
                      className="h-8 w-8 p-0 text-rose-500 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40"
                      title="Remove route lane"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </Button>
                  </div>
                </div>

                {sameSpot && (
                  <p className="text-[11px] font-medium text-rose-600 dark:text-rose-400">
                    Origin and destination cannot be the same location.
                  </p>
                )}
                {isDuplicate && (
                  <p className="text-[11px] font-medium text-amber-600 dark:text-amber-400">
                    Duplicate route lane (will be deduplicated on save).
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
