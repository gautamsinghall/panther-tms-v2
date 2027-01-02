"use client";
import { toast, confirmModal } from "@/lib/toast";

import React, { useState, useEffect, useMemo } from "react";
import { Plus, Trash2, Edit3, Truck, CheckCircle2, AlertCircle } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { FilterBar } from "@/components/ui/filter-bar";
import { DataTable } from "@/components/tables/data-table";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { StatusBadge } from "@/components/ui/badge";
import { KpiCard } from "@/components/ui/kpi-card";
import { Form } from "@/components/forms/form";
import { ColumnDef, RowAction } from "@/types/table";
import { FormSectionDef } from "@/types/form";
import { apiClient } from "@/lib/api-client";
import { formatNumber } from "@/lib/utils";

interface VehicleTypeRecord {
  id: number;
  name: string;
  code?: string;
  description?: string;
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface VehicleTypePageProps {
  embedded?: boolean;
  onCreated?: (record: any) => void;
  onCancel?: () => void;
}

export default function VehicleTypePage({ embedded = false, onCreated, onCancel }: VehicleTypePageProps = {}) {
  const [data, setData] = useState<VehicleTypeRecord[]>([]);
  const [isLoading, setIsLoading] = useState(!embedded);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  const [isDrawerOpen, setIsDrawerOpen] = useState(embedded);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [editingRecord, setEditingRecord] = useState<VehicleTypeRecord | null>(null);

  const loadData = async () => {
    if (embedded) return;
    setIsLoading(true);
    setIsError(false);
    setErrorMessage(null);
    try {
      const res = await apiClient<VehicleTypeRecord[]>("/api/v1/general/vehicle-types");
      setData(Array.isArray(res) ? res : []);
    } catch (err: any) {
      setIsError(true);
      setErrorMessage(err.message || "Failed to load vehicle types.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    if (typeof window !== "undefined" && window.location.search.includes("add=true")) {
      setEditingRecord(null);
      setIsDrawerOpen(true);
    }
  }, []);

  const stats = useMemo(() => {
    const total = data.length;
    const active = data.filter((d) => d.is_active).length;
    return { total, active, inactive: total - active };
  }, [data]);

  const filteredData = useMemo(() => {
    return data.filter((item) => {
      if (statusFilter === "ACTIVE" && !item.is_active) return false;
      if (statusFilter === "INACTIVE" && item.is_active) return false;
      if (searchTerm) {
        const term = searchTerm.toLowerCase();
        if (
          !item.name.toLowerCase().trim().startsWith((term).trim()) &&
          !(item.code || "").toLowerCase().trim().startsWith((term).trim()) &&
          !(item.description || "").toLowerCase().trim().startsWith((term).trim())
        ) {
          return false;
        }
      }
      return true;
    });
  }, [data, searchTerm, statusFilter]);

  const columns: ColumnDef<VehicleTypeRecord>[] = [
    {
      key: "name",
      header: "Vehicle Type",
      sortable: true,
      cell: (row) => (
        <span className="font-semibold text-slate-900 flex items-center gap-2">
          <Truck className="w-4 h-4 text-primary shrink-0" />
          {row.name}
        </span>
      ),
    },
    {
      key: "code",
      header: "Code",
      sortable: true,
      cell: (row) => (
        <span className="font-mono text-xs bg-slate-100 border border-slate-200 px-2 py-0.5 rounded text-slate-700 font-semibold">
          {row.code || "—"}
        </span>
      ),
    },
    {
      key: "description",
      header: "Description",
      cell: (row) => <span className="text-xs text-slate-500">{row.description || "—"}</span>,
    },
    {
      key: "status",
      header: "Status",
      align: "center",
      cell: (row) => <StatusBadge status={row.is_active ? "ACTIVE" : "INACTIVE"} />,
    },
  ];

  const toggleActive = async (row: VehicleTypeRecord, nextActive: boolean) => {
    const ok = await confirmModal({
      title: nextActive ? "Activate Record" : "Deactivate Record",
      description: nextActive
        ? "Are you sure you want to activate this vehicle type?"
        : "Are you sure you want to deactivate this vehicle type?",
      confirmText: nextActive ? "Activate" : "Deactivate",
      variant: nextActive ? "primary" : "danger",
    });
    if (!ok) return;
    setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, is_active: nextActive } : item)));
    try {
      const res = await apiClient(`/api/v1/general/vehicle-types/${row.id}`, {
        method: "PUT",
        body: JSON.stringify({ is_active: nextActive }),
      });
      toast.success(nextActive ? "Activated successfully." : "Deactivated successfully.");
      if (res && typeof res === "object") {
        setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, ...res, is_active: nextActive } : item)));
      }
      if (typeof window !== "undefined") {
        window.dispatchEvent(new Event("panther_vehicle_types_changed"));
      }
    } catch (err: any) {
      setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, is_active: !nextActive } : item)));
      toast.error(err.message || "Failed to update vehicle type.");
    }
  };

  const actions: RowAction<VehicleTypeRecord>[] = [
    {
      label: "Edit",
      icon: <Edit3 className="w-3.5 h-3.5 text-slate-600" />,
      onClick: (row) => {
        setEditingRecord(row);
        setIsDrawerOpen(true);
      },
    },
    {
      label: "Deactivate",
      icon: <Trash2 className="w-3.5 h-3.5 text-rose-600" />,
      variant: "danger",
      hidden: (row) => !row.is_active,
      onClick: (row) => toggleActive(row, false),
    },
    {
      label: "Activate",
      icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />,
      variant: "default",
      hidden: (row) => !!row.is_active,
      onClick: (row) => toggleActive(row, true),
    },
  ];

  const formSections: FormSectionDef[] = [
    {
      id: "vehicle_type_info",
      title: "Vehicle Type Specification",
      description: "Define truck body size and container dimensions for dispatch & packing",
      columns: 2,
      fields: [
        {
          name: "name",
          label: "Vehicle Type Name",
          placeholder: "e.g. 32 FT MXL, 20 FT, 22 FT",
          required: true,
          defaultValue: editingRecord?.name || "",
        },
        {
          name: "code",
          label: "Identifier Code",
          placeholder: "e.g. 32FT-MXL / 20FT",
          defaultValue: editingRecord?.code || "",
        },
        {
          name: "description",
          label: "Description / Notes",
          placeholder: "Capacity, dimensions, or body type details",
          type: "textarea",
          colSpan: 2,
          defaultValue: editingRecord?.description || "",
        },
      ],
    },
  ];

  const handleSubmit = async (values: Record<string, any>) => {
    setIsSubmitting(true);
    try {
      const saved = editingRecord
        ? await apiClient<VehicleTypeRecord>(`/api/v1/general/vehicle-types/${editingRecord.id}`, {
            method: "PUT",
            body: JSON.stringify(values),
          })
        : await apiClient<VehicleTypeRecord>("/api/v1/general/vehicle-types", {
            method: "POST",
            body: JSON.stringify(values),
          });
      setIsDrawerOpen(false);
      setEditingRecord(null);
      if (typeof window !== "undefined") {
        window.dispatchEvent(new Event("panther_vehicle_types_changed"));
        if (saved?.id) {
          localStorage.setItem(
            "panther_party_created",
            JSON.stringify({ type: "vehicle_type", id: saved.id, name: saved.name, timestamp: Date.now() })
          );
        }
      }
      if (embedded && saved) {
        onCreated?.({ ...saved, label: saved.name });
        return;
      }
      toast.success(editingRecord ? "Vehicle type updated." : "Vehicle type created.");
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to save vehicle type.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleClose = () => {
    if (embedded && onCancel) {
      onCancel();
    } else {
      setIsDrawerOpen(false);
      setEditingRecord(null);
    }
  };

  return (
    <div className="space-y-6">
      {!embedded && (
        <>
          <PageHeader
            title="Vehicle Types Master"
            description="Configure available truck and container types (32 FT MXL, 20 FT, 22 FT) for Packing & Dispatch."
            primaryAction={{
              label: "New Vehicle Type",
              icon: <Plus className="w-4 h-4" />,
              onClick: () => {
                setEditingRecord(null);
                setIsDrawerOpen(true);
              },
            }}
            breadcrumbs={[
              { label: "Dashboard", href: "/" },
              { label: "General", href: "/general/billing-client" },
              { label: "Vehicle Types" },
            ]}
          />

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <KpiCard
              title="Total Vehicle Types"
              value={formatNumber(stats.total)}
              subtext="Configured truck size options"
              icon={<Truck className="w-4 h-4 text-primary" />}
            />
            <KpiCard
              title="Active Types"
              value={formatNumber(stats.active)}
              subtext="Available in Job Creation dropdown"
              icon={<CheckCircle2 className="w-4 h-4 text-emerald-600" />}
            />
            <KpiCard
              title="Inactive Types"
              value={formatNumber(stats.inactive)}
              subtext="Archived types"
              icon={<AlertCircle className="w-4 h-4 text-slate-400" />}
            />
          </div>

          <DataTable
            columns={columns}
            data={filteredData}
            isLoading={isLoading}
            isError={isError}
            errorMessage={errorMessage}
            onRetry={loadData}
            actions={actions}
            searchable={false}
            filterBar={{
              searchValue: searchTerm,
              onSearchChange: setSearchTerm,
              searchPlaceholder: "Search vehicle type name, code, description...",
              filters: [
                {
                  id: "status",
                  label: "Filter Status",
                  value: statusFilter,
                  onChange: setStatusFilter,
                  options: [
                    { label: "All Statuses", value: "ALL" },
                    { label: "Active", value: "ACTIVE" },
                    { label: "Inactive", value: "INACTIVE" },
                  ],
                },
              ],
              onClear: () => {
                setSearchTerm("");
                setStatusFilter("ALL");
              },
              hasActiveFilters: Boolean(searchTerm.trim() || statusFilter !== "ALL"),
            }}
            hasActiveFilters={Boolean(searchTerm.trim() || statusFilter !== "ALL")}
            onResetFilters={() => {
              setSearchTerm("");
              setStatusFilter("ALL");
            }}
            emptyMessage="No Vehicle Types found"
            emptySubtext="Add vehicle types like 32 FT MXL, 20 FT, 22 FT to populate Job Creation dropdowns."
            emptyAction={{
              label: "New Vehicle Type",
              onClick: () => {
                setEditingRecord(null);
                setIsDrawerOpen(true);
              },
            }}
          />
        </>
      )}

      <EntityDrawer
        isOpen={isDrawerOpen}
        inline={embedded}
        embedded={embedded}
        onClose={handleClose}
        title={editingRecord ? `Edit Vehicle Type: ${editingRecord.name}` : "Create New Vehicle Type"}
        description="Configure truck / vehicle type for dispatch and packing requirements."
        width="md"
      >
        <Form
          sections={formSections}
          onSubmit={handleSubmit}
          onCancel={handleClose}
          submitLabel={editingRecord ? "Save Changes" : "Create Vehicle Type"}
          isLoading={isSubmitting}
        />
      </EntityDrawer>
    </div>
  );
}
