"use client";
import { toast, confirmModal, showDuplicateError } from "@/lib/toast";

import React, { useState, useEffect, useMemo, useCallback, useRef } from "react";
import { Plus, Trash2, Pencil, Building2, Phone, Mail, CheckCircle2 } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { FilterBar } from "@/components/ui/filter-bar";
import { DataTable } from "@/components/tables/data-table";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { Form } from "@/components/forms/form";
import { StatusBadge } from "@/components/ui/badge";
import { ColumnDef, RowAction } from "@/types/table";
import { FormSectionDef } from "@/types/form";
import { apiClient } from "@/lib/api-client";
import { COUNTRY_OPTIONS, DEFAULT_COUNTRY } from "@/lib/countries";
import { useWorkspaceTabs } from "@/lib/workspace-tabs-context";

export interface ConsignerRecord {
  id: number;
  name: string;
  code?: string;
  contact_person?: string;
  phone?: string;
  address?: string;
  email?: string;
  gstin?: string;
  pan?: string;
  location_id?: number | string;
  location_name?: string;
  location_display?: string;
  city?: string;
  state?: string;
  pincode?: string;
  country?: string;
  is_active: boolean;
  created_at?: string;
}

export interface ConsignerPageProps {
  embedded?: boolean;
  onCreated?: (record: any) => void;
  onCancel?: () => void;
}

export default function ConsignerPage({ embedded = false, onCreated, onCancel }: ConsignerPageProps = {}) {
  const { openMasterTab } = useWorkspaceTabs();
  const formSetFieldValueRef = useRef<((name: string, value: any) => void) | null>(null);

  const [data, setData] = useState<ConsignerRecord[]>([]);
  const [locations, setLocations] = useState<Array<{ id: number; city_name: string; state?: string; pincode?: string }>>([]);
  const [isLoading, setIsLoading] = useState(!embedded);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Filters & Search
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  // Drawer / Form state
  const [isDrawerOpen, setIsDrawerOpen] = useState(embedded);
  const [editingRecord, setEditingRecord] = useState<ConsignerRecord | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const loadData = async () => {
    if (embedded) return;
    setIsLoading(true);
    setIsError(false);
    setErrorMessage(null);
    try {
      const res = await apiClient<ConsignerRecord[]>("/api/v1/general/consigners");
      setData(Array.isArray(res) ? res : []);
    } catch (err: any) {
      setIsError(true);
      setErrorMessage(err.message || "Failed to load consigner records.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    apiClient<Array<{ id: number; city_name: string; state?: string; pincode?: string }>>("/api/v1/general/locations")
      .then((res) => {
        if (Array.isArray(res)) setLocations(res);
      })
      .catch(() => {});

    if (typeof window !== "undefined" && window.location.search.includes("add=true")) {
      setIsDrawerOpen(true);
    }
    const handleOfficeChange = () => {
      loadData();
    };
    window.addEventListener("panther_office_changed", handleOfficeChange);
    return () => window.removeEventListener("panther_office_changed", handleOfficeChange);
  }, []);

  // Ensure locations array contains current editing record's location
  useEffect(() => {
    if (editingRecord?.location_id && !locations.some((l) => String(l.id) === String(editingRecord.location_id))) {
      setLocations((prev) => [
        ...prev,
        {
          id: Number(editingRecord.location_id),
          city_name: editingRecord.location_display || editingRecord.location_name || editingRecord.city || `Location #${editingRecord.location_id}`,
          state: editingRecord.state,
          pincode: editingRecord.pincode,
        },
      ]);
    }
  }, [editingRecord]);

  const locationOptions = useMemo(() => [
    { label: "Select Location Hub...", value: "" },
    ...locations
      .filter((l: any) => l.is_active !== false || String(l.id) === String(editingRecord?.location_id))
      .map((l: any) => ({
        label: [l.city_name, l.state, l.pincode].filter(Boolean).join(", ") || `Location #${l.id}`,
        value: String(l.id),
      })),
  ], [locations, editingRecord]);

  const searchLocationOptions = useCallback(async (query: string) => {
    const results = await apiClient<Array<{ id: number; city_name: string; state?: string; pincode?: string }>>(
      `/api/v1/general/locations/search?q=${encodeURIComponent(query)}`
    );
    if (Array.isArray(results) && results.length > 0) {
      setLocations((prev) => {
        const existingIds = new Set(prev.map((l) => String(l.id)));
        const newItems = results.filter((r) => !existingIds.has(String(r.id)));
        return newItems.length > 0 ? [...prev, ...newItems] : prev;
      });
    }
    return results.filter((loc) => loc.city_name).map((loc) => ({
      label: [loc.city_name, loc.state, loc.pincode].filter(Boolean).join(", "),
      value: String(loc.id),
      subLabel: loc.state,
      keywords: [loc.pincode || ""],
    }));
  }, []);

  const handleLocationCreated = (newLoc: { id: number | string; city_name?: string; label?: string; state?: string; pincode?: string }) => {
    const locId = Number(newLoc.id);
    const locObj = {
      id: locId,
      city_name: newLoc.city_name || newLoc.label || `Location #${locId}`,
      state: newLoc.state,
      pincode: newLoc.pincode,
    };
    setLocations((prev) => [locObj, ...prev.filter((l) => String(l.id) !== String(locId))]);
    formSetFieldValueRef.current?.("location_id", String(locId));
  };

  useEffect(() => {
    const handleLocationAdded = () => {
      try {
        const lastCreatedRaw = localStorage.getItem("panther_party_created");
        if (lastCreatedRaw) {
          const parsed = JSON.parse(lastCreatedRaw);
          if (parsed.type === "location" && parsed.id) {
            handleLocationCreated({ id: parsed.id, city_name: parsed.name });
          }
        }
      } catch {}
    };
    window.addEventListener("panther_location_created", handleLocationAdded);
    return () => window.removeEventListener("panther_location_created", handleLocationAdded);
  }, []);

  // Filtered dataset
  const filteredData = useMemo(() => {
    return data.filter((item) => {
      if (statusFilter === "ACTIVE" && !item.is_active) return false;
      if (statusFilter === "INACTIVE" && item.is_active) return false;
      if (searchTerm.trim()) {
        const term = searchTerm.toLowerCase();
        const match =
          item.name?.toLowerCase().trim().startsWith((term).trim()) ||
          item.contact_person?.toLowerCase().trim().startsWith((term).trim()) ||
          item.phone?.toLowerCase().trim().startsWith((term).trim()) ||
          item.address?.toLowerCase().trim().startsWith((term).trim()) ||
          item.email?.toLowerCase().trim().startsWith((term).trim()) ||
          item.gstin?.toLowerCase().trim().startsWith((term).trim()) ||
          item.pan?.toLowerCase().trim().startsWith((term).trim()) ||
          item.location_display?.toLowerCase().trim().startsWith((term).trim()) ||
          item.location_name?.toLowerCase().trim().startsWith((term).trim()) ||
          item.city?.toLowerCase().trim().startsWith((term).trim()) ||
          item.state?.toLowerCase().trim().startsWith((term).trim()) ||
          item.pincode?.toLowerCase().trim().startsWith((term).trim()) ||
          item.country?.toLowerCase().trim().startsWith((term).trim());
        if (!match) return false;
      }
      return true;
    });
  }, [data, statusFilter, searchTerm]);

  const columns: ColumnDef<ConsignerRecord>[] = [
    {
      key: "name",
      header: "Consigner Name",
      sortable: true,
      cell: (row) => (
        <div>
          <span className="font-semibold text-[#172033] block">
            {row.name}
          </span>
          {row.address && (
            <span className="text-[11px] text-[#667085] block truncate max-w-[240px]" title={row.address}>
              {row.address}
            </span>
          )}
          {row.code && !row.address && (
            <span className="font-mono text-[11px] text-[#667085]">
              Code: {row.code}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "contact_person",
      header: "Contact Person",
      sortable: true,
      cell: (row) => (
        <div>
          <span className="font-medium text-[#172033] block text-xs">
            {row.contact_person || "-"}
          </span>
          <div className="flex items-center gap-2 mt-0.5 text-[11px] text-[#667085]">
            {row.phone && (
              <span className="inline-flex items-center gap-0.5">
                <Phone className="w-2.5 h-2.5 text-[#98A2B3]" />
                {row.phone}
              </span>
            )}
            {row.email && (
              <span className="inline-flex items-center gap-0.5">
                <Mail className="w-2.5 h-2.5 text-[#98A2B3]" />
                {row.email}
              </span>
            )}
          </div>
        </div>
      ),
    },
    {
      key: "city",
      header: "Location",
      sortable: true,
      cell: (row) => {
        const display = row.location_display || [row.city, row.state].filter(Boolean).join(", ") || "-";
        return (
          <div>
            <span className="text-xs text-[#172033] font-medium block">
              {display}
            </span>
            {row.country && row.country !== "India" && (
              <span className="text-[11px] text-[#667085]">
                {row.country}
              </span>
            )}
          </div>
        );
      },
    },
    {
      key: "gstin",
      header: "GSTIN / PAN",
      sortable: true,
      cell: (row) => (
        <div className="space-y-0.5">
          <span className="font-mono text-xs uppercase bg-[#F2F4F7] text-[#172033] px-1.5 py-0.5 rounded border border-[#E4E7EC] inline-block">
            {row.gstin || "Unregistered"}
          </span>
          {row.pan && (
            <span className="font-mono text-[11px] text-[#667085] block">
              PAN: {row.pan}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "status",
      header: "Status",
      align: "center",
      cell: (row) => (
        <StatusBadge
          status={row.is_active ? "Active" : "Inactive"}
          variant={row.is_active ? "active" : "inactive"}
        />
      ),
    },
  ];

  const actions: RowAction<ConsignerRecord>[] = [
    {
      label: "Edit",
      icon: <Pencil className="w-3.5 h-3.5 text-slate-600" />,
      onClick: (row) => {
        setEditingRecord(row);
        setIsDrawerOpen(true);
      },
    },
    {
      label: "Deactivate",
      icon: <Trash2 className="w-3.5 h-3.5 text-[#F04438]" />,
      variant: "danger",
      hidden: (row) => !row.is_active,
      onClick: async (row) => {
        const ok = await confirmModal({
          title: "Deactivate Record",
          description: "Are you sure you want to deactivate this record?",
          confirmText: "Deactivate",
          variant: "danger",
        });
        if (!ok) return;
        // Immediate status change with NO page refresh
        setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, is_active: false } : item)));
        try {
          const res = await apiClient(`/api/v1/general/consigners/${row.id}`, {
            method: "PUT",
            body: JSON.stringify({ is_active: false }),
          });
          toast.success("Deactivated successfully.");
          if (res && typeof res === "object") {
            setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, ...res, is_active: false } : item)));
          }
        } catch (err: any) {
          // Revert optimistic update
          setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, is_active: true } : item)));
          toast.error(err.message || "Failed to deactivate record.");
        }
      },
    },
    {
      label: "Activate",
      icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />,
      variant: "default",
      hidden: (row) => !!row.is_active,
      onClick: async (row) => {
        const ok = await confirmModal({
          title: "Activate Record",
          description: "Are you sure you want to activate this record?",
          confirmText: "Activate",
          variant: "primary",
        });
        if (!ok) return;
        // Immediate status change with NO page refresh
        setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, is_active: true } : item)));
        try {
          const res = await apiClient(`/api/v1/general/consigners/${row.id}`, {
            method: "PUT",
            body: JSON.stringify({ is_active: true }),
          });
          toast.success("Activated successfully.");
          if (res && typeof res === "object") {
            setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, ...res, is_active: true } : item)));
          }
        } catch (err: any) {
          // Revert optimistic update
          setData((prev) => prev.map((item) => (String(item.id) === String(row.id) ? { ...item, is_active: false } : item)));
          toast.error(err.message || "Failed to activate record.");
        }
      },
    },
  ];

  const formSections: FormSectionDef[] = [
    {
      id: "general_info",
      title: "Consigner Information",
      description: "Primary shipper profile, location, and GST compliance details",
      columns: 2,
      fields: [
        {
          name: "gstin",
          label: "GSTIN",
          placeholder: "22AAACJ1234F1Z1",
          type: "gstin",
        },
        {
          name: "pan",
          label: "PAN",
          placeholder: "e.g. AACJ1234F",
          type: "pan",
        },
        {
          name: "name",
          label: "Consigner Name",
          placeholder: "e.g. Jindal Steel & Power Ltd",
          required: true,
          colSpan: 2,
        },
        {
          name: "contact_person",
          label: "Contact Person (optional)",
          placeholder: "e.g. Alok Sharma",
        },
        {
          name: "phone",
          label: "Phone Number",
          placeholder: "+91 9876543210",
        },
        {
          name: "address",
          label: "Address",
          placeholder: "e.g. Industrial Area, Phase II",
          type: "textarea",
          colSpan: 2,
        },
        {
          name: "email",
          label: "Email Address",
          type: "email",
          placeholder: "logistics@company.com",
          colSpan: 2,
        },
        {
          name: "location_id",
          label: "Location",
          type: "select",
          options: locationOptions,
          onSearch: searchLocationOptions,
          placeholder: "Select location hub",
          onAddNew: () => openMasterTab({ type: "location", title: "Add Location", onSuccess: handleLocationCreated }),
          addNewLabel: "+ New Location",
          addNewTitle: "Opens Location creation in a new TMS tab without losing form progress",
          colSpan: 2,
        },
        {
          name: "country",
          label: "Country",
          type: "country",
          defaultValue: DEFAULT_COUNTRY,
        },
      ],
    },
  ];

  const formInitialValues = useMemo(() => {
    if (!editingRecord) return { country: DEFAULT_COUNTRY };
    return {
      ...editingRecord,
      location_id: editingRecord.location_id ? String(editingRecord.location_id) : "",
    };
  }, [editingRecord]);

  const handleCreate = async (values: Record<string, any>) => {
    setIsSubmitting(true);
    try {
      const created = await apiClient<any>("/api/v1/general/consigners", {
        method: "POST",
        body: JSON.stringify({
          ...values,
          location_id: values.location_id ? parseInt(values.location_id, 10) : null,
          country: values.country || "India",
        }),
      });
      if (typeof window !== "undefined" && created) {
        localStorage.setItem("panther_party_created", JSON.stringify({ type: "consigner", id: created.id, name: created.name }));
        window.dispatchEvent(new Event("panther_consigner_created"));
      }
      toast.success("Consigner created successfully.");
      if (embedded && created) {
        onCreated?.({ ...created, label: created.name });
        return;
      }
      setIsDrawerOpen(false);
      setEditingRecord(null);
      loadData();
    } catch (err: any) {
      if (!showDuplicateError(err)) {
        toast.error(err.message || "Failed to create consigner record.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleUpdate = async (values: Record<string, any>) => {
    if (!editingRecord) return;
    setIsSubmitting(true);
    try {
      const updated = await apiClient<any>(`/api/v1/general/consigners/${editingRecord.id}`, {
        method: "PUT",
        body: JSON.stringify({
          ...values,
          location_id: values.location_id ? parseInt(values.location_id, 10) : null,
          country: values.country || "India",
        }),
      });
      toast.success("Consigner updated successfully.");
      setData((prev) => prev.map((item) => (item.id === editingRecord.id ? { ...item, ...values, ...updated } : item)));
      setIsDrawerOpen(false);
      setEditingRecord(null);
      loadData();
    } catch (err: any) {
      if (!showDuplicateError(err)) {
        toast.error(err.message || "Failed to update consigner record.");
      }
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
          {/* Standardized PageHeader per docs/design.md §10 */}
          <PageHeader
            title="Consigners"
            description="Manage corporate dispatching shippers, billing profiles, and GST compliance."
            breadcrumbs={[
              { label: "General", href: "/general/consigner" },
              { label: "Consigners" },
            ]}
            primaryAction={{
              label: "Add Consigner",
              icon: <Plus className="w-4 h-4" />,
              onClick: () => {
                setEditingRecord(null);
                setIsDrawerOpen(true);
              },
            }}
          />

          {/* Standardized DataTable with Unified Search & Filter Bar */}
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
              searchPlaceholder: "Search by name, city, contact, GSTIN, PAN...",
              filters: [
                {
                  id: "status",
                  label: "Filter Status",
                  value: statusFilter,
                  onChange: setStatusFilter,
                  options: [
                    { label: "All Statuses", value: "ALL" },
                    { label: "Active Only", value: "ACTIVE" },
                    { label: "Inactive Only", value: "INACTIVE" },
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
            emptyMessage="No consigners yet"
            emptySubtext="Add your first dispatching shipper party to begin creating jobs, bookings, and freight invoices."
            emptyAction={{
              label: "Add Consigner",
              onClick: () => {
                setEditingRecord(null);
                setIsDrawerOpen(true);
              },
            }}
          />
        </>
      )}

      {/* Slide-over EntityDrawer per docs/design.md §16 */}
      <EntityDrawer
        isOpen={isDrawerOpen}
        inline={embedded}
        embedded={embedded}
        onClose={handleClose}
        title={editingRecord ? "Edit Consigner" : "Create New Consigner"}
        description={editingRecord ? "Update consignor information and billing profile." : "Register a new dispatching party and commercial billing shipper."}
        width="xl"
      >
        <Form
          key={editingRecord ? `edit-${editingRecord.id}` : "new"}
          sections={formSections}
          initialValues={formInitialValues}
          setFieldValueRef={formSetFieldValueRef}
          onSubmit={editingRecord ? handleUpdate : handleCreate}
          onCancel={handleClose}
          submitLabel={editingRecord ? "Save Changes" : "Create Consigner"}
          isLoading={isSubmitting}
        />
      </EntityDrawer>
    </div>
  );
}
