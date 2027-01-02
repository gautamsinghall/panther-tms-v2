"use client";
import { toast, confirmModal } from "@/lib/toast";

import React, { useState, useEffect, useMemo } from "react";
import { useSearchParams } from "next/navigation";
import { Plus, Trash2, Phone, Pencil, FileText, CheckCircle2 } from "lucide-react";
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
import { formatDate } from "@/lib/utils";
import { formatPtDate, getDueDeltaDays, toTitleCase } from "@/lib/panther-format";
import { PtTooltipText } from "@/components/panther-table";

interface DriverRecord {
  id: number;
  name: string;
  phone: string;
  dl_status?: string;
  vehicle_classes?: string;
  valid_from?: string;
  valid_upto?: string;
  aadhar_no?: string;
  pan_no?: string;
  license_doc?: string;
  aadhar_doc?: string;
  pan_doc?: string;
  license_number?: string;
  license_expiry?: string;
  dob?: string;
  is_verified?: boolean;
  emergency_contact?: string;
  blood_group?: string;
  is_active: boolean;
  created_at?: string;
}

export interface DriversPageProps {
  embedded?: boolean;
  onCreated?: (record: any) => void;
  onCancel?: () => void;
}

export default function DriversPage({ embedded = false, onCreated, onCancel }: DriversPageProps = {}) {
  const [data, setData] = useState<DriverRecord[]>([]);
  const [isLoading, setIsLoading] = useState(!embedded);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Filters & Search
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  // Drawer / Form state
  const [isDrawerOpen, setIsDrawerOpen] = useState(embedded);
  const [editingRecord, setEditingRecord] = useState<DriverRecord | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [prefillDriver, setPrefillDriver] = useState<{ name: string; phone: string } | null>(null);

  const searchParams = useSearchParams();
  useEffect(() => {
    if (!embedded && searchParams.get("action") === "add") {
      const name = searchParams.get("name") || "";
      const phone = searchParams.get("phone") || "";
      setEditingRecord(null);
      if (name || phone) {
        setPrefillDriver({ name, phone });
      }
      setIsDrawerOpen(true);
    }
  }, [searchParams, embedded]);

  // Confirmation dialog state
  const [deactivatingRecord, setDeactivatingRecord] = useState<DriverRecord | null>(null);
  const [isDeactivating, setIsDeactivating] = useState(false);

  const loadData = async () => {
    setIsLoading(true);
    setIsError(false);
    setErrorMessage(null);
    try {
      const res = await apiClient<DriverRecord[]>("/api/v1/transport/drivers");
      setData(Array.isArray(res) ? res : []);
    } catch (err: any) {
      setIsError(true);
      setErrorMessage(err.message || "Failed to load drivers.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const filteredData = useMemo(() => {
    return data.filter((item) => {
      if (statusFilter === "ACTIVE" && !item.is_active) return false;
      if (statusFilter === "INACTIVE" && item.is_active) return false;
      if (searchTerm.trim()) {
        const query = searchTerm.toLowerCase();
        const matchesName = item.name?.toLowerCase().trim().startsWith((query).trim());
        const matchesPhone = item.phone?.toLowerCase().trim().startsWith((query).trim());
        const matchesClasses = item.vehicle_classes?.toLowerCase().trim().startsWith((query).trim());
        const matchesStatus = item.dl_status?.toLowerCase().trim().startsWith((query).trim());
        const matchesAadhar = item.aadhar_no?.toLowerCase().trim().startsWith((query).trim());
        const matchesPan = item.pan_no?.toLowerCase().trim().startsWith((query).trim());
        if (!matchesName && !matchesPhone && !matchesClasses && !matchesStatus && !matchesAadhar && !matchesPan) {
          return false;
        }
      }
      return true;
    });
  }, [data, statusFilter, searchTerm]);

  const columns: ColumnDef<DriverRecord>[] = [
    {
      key: "name",
      header: "Driver Name",
      sortable: true,
      cell: (row) => (
        <div className="space-y-0.5 min-w-0">
          <PtTooltipText
            text={toTitleCase(row.name)}
            className="text-[15px] font-bold text-[var(--pt-text)] block"
          />
          {row.license_number && (
            <span className="text-[12.5px] font-bold text-[var(--pt-blue)] pt-tabular">
              {row.license_number}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "phone",
      header: "Driver Mobile",
      sortable: true,
      cell: (row) => (
        <span className="text-[13.5px] font-semibold text-[var(--pt-text)] pt-tabular inline-flex items-center gap-1.5 whitespace-nowrap">
          <Phone className="w-3.5 h-3.5 text-[var(--pt-faint)] shrink-0" />
          {row.phone}
        </span>
      ),
    },
    {
      key: "dl_status",
      header: "Licence & Expiry",
      cell: (row) => {
        const upto = row.valid_upto || row.license_expiry;
        const delta = getDueDeltaDays(upto);
        const expClass =
          delta === null
            ? "bg-[var(--pt-grey-bg)] border-[var(--pt-grey-border)] text-[var(--pt-grey-text)]"
            : delta > 0
            ? "bg-[var(--pt-red-bg)] border-[var(--pt-red-border)] text-[var(--pt-red-text)]"
            : delta >= -30
            ? "bg-[var(--pt-amber-bg)] border-[var(--pt-amber-border)] text-[var(--pt-amber-text)]"
            : "bg-[var(--pt-green-bg)] border-[var(--pt-green-border)] text-[var(--pt-green-text)]";
        return (
          <div className="space-y-1">
            <div className="flex items-center gap-1.5 flex-wrap">
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full border text-[12px] font-bold pt-tabular bg-[var(--pt-grey-bg)] border-[var(--pt-grey-border)] text-[var(--pt-grey-text)]">
                {row.dl_status || "Standard"}
              </span>
              {upto && (
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full border text-[12px] font-bold pt-tabular ${expClass}`}>
                  {delta !== null && delta > 0 ? "Expired · " : "Exp "}
                  {formatPtDate(upto)}
                </span>
              )}
              {row.is_verified && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11.5px] font-bold bg-[var(--pt-green-bg)] border border-[var(--pt-green-border)] text-[var(--pt-green-text)]">
                  <CheckCircle2 className="w-3 h-3" /> Verified
                </span>
              )}
            </div>
            {row.vehicle_classes && (
              <PtTooltipText
                text={row.vehicle_classes}
                className="text-[12.5px] text-[var(--pt-muted)] block max-w-[220px]"
              />
            )}
          </div>
        );
      },
    },
    {
      key: "kyc",
      header: "Documents & KYC",
      cell: (row) => {
        const hasAadhar = Boolean(row.aadhar_no || row.aadhar_doc);
        const hasPan = Boolean(row.pan_no || row.pan_doc);
        const hasLicenseDoc = Boolean(row.license_doc);

        return (
          <div className="text-xs text-slate-600 space-y-1">
            <div className="flex items-center gap-1.5 flex-wrap">
              {row.aadhar_no && (
                <span className="font-mono text-[11px] bg-slate-50 border border-slate-200 px-1.5 py-0.5 rounded text-slate-700">
                  UID: {row.aadhar_no}
                </span>
              )}
              {row.pan_no && (
                <span className="font-mono text-[11px] bg-slate-50 border border-slate-200 px-1.5 py-0.5 rounded text-slate-700 uppercase">
                  PAN: {row.pan_no}
                </span>
              )}
            </div>
            <div className="flex items-center gap-2 text-[11px] text-slate-500">
              {hasLicenseDoc && (
                <span className="inline-flex items-center gap-0.5 text-emerald-700 font-medium">
                  <CheckCircle2 className="w-3 h-3 text-emerald-600" /> DL Doc
                </span>
              )}
              {hasAadhar && row.aadhar_doc && (
                <span className="inline-flex items-center gap-0.5 text-emerald-700 font-medium">
                  <CheckCircle2 className="w-3 h-3 text-emerald-600" /> Aadhar Doc
                </span>
              )}
              {hasPan && row.pan_doc && (
                <span className="inline-flex items-center gap-0.5 text-emerald-700 font-medium">
                  <CheckCircle2 className="w-3 h-3 text-emerald-600" /> PAN Doc
                </span>
              )}
              {!hasAadhar && !hasPan && !hasLicenseDoc && (
                <span className="text-slate-400 text-xs">No KYC uploaded</span>
              )}
            </div>
          </div>
        );
      },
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

  const actions: RowAction<DriverRecord>[] = [
    {
      label: "Edit",
      icon: <Pencil className="w-3.5 h-3.5" />,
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
          const res = await apiClient(`/api/v1/transport/drivers/${row.id}`, {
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
          toast.error(err.message || "Failed to deactivate driver.");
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
          const res = await apiClient(`/api/v1/transport/drivers/${row.id}`, {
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
          toast.error(err.message || "Failed to activate driver.");
        }
      },
    },
  ];

  // Modified Form Sections per final field structure
  const formSections: FormSectionDef[] = [
    {
      id: "driver_details",
      title: "Driver Details",
      description: "Fleet driver identity, mobile contact, and licensing validity",
      columns: 2,
      fields: [
        {
          name: "name",
          label: "Driver Full Name",
          placeholder: "e.g. Rajesh Kumar Yadav",
          required: true,
        },
        {
          name: "phone",
          label: "Driver Mobile",
          placeholder: "+91 98765 43210",
          required: true,
        },
        {
          name: "license_number",
          label: "Driving License Number",
          placeholder: "e.g. MH12 20180012345",
          type: "dl",
          required: true,
        },
        {
          name: "dob",
          label: "Date of Birth (DOB)",
          type: "date",
          required: false,
          helperText: "Required for live DL / Sarathi verification (DD-MM-YYYY or YYYY-MM-DD)",
        },
        {
          name: "dl_status",
          label: "Driving License Status",
          type: "select",
          options: [
            { label: "UNVERIFIED - Verification Pending", value: "UNVERIFIED" },
            { label: "ACTIVE - Valid License", value: "ACTIVE" },
            { label: "SUSPENDED - Temporarily Suspended", value: "SUSPENDED" },
            { label: "EXPIRED - Renewal Due", value: "EXPIRED" },
          ],
          defaultValue: "UNVERIFIED",
        },
        {
          name: "vehicle_classes",
          label: "Vehicle Classes (Coverage)",
          placeholder: "e.g. LMV, HMV, TRANS",
        },
        {
          name: "valid_from",
          label: "Valid From",
          type: "date",
        },
        {
          name: "valid_upto",
          label: "Valid Until",
          type: "date",
        },
      ],
    },
    {
      id: "documents_kyc",
      title: "Documents & KYC",
      description: "Official identity verification numbers and document uploads",
      columns: 2,
      fields: [
        {
          name: "pan_no",
          label: "PAN Number",
          placeholder: "e.g. ABCDE1234F",
          type: "pan",
        },
        {
          name: "aadhar_no",
          label: "Aadhaar Number",
          placeholder: "e.g. 1234 5678 9012",
        },
        {
          name: "license_doc",
          label: "Upload Driving License",
          type: "file",
          accept: ".pdf,.jpg,.jpeg,.png",
          placeholder: "Select license copy...",
          helperText: "Accepted: PDF, JPG, PNG (Max 5MB)",
        },
        {
          name: "aadhar_doc",
          label: "Upload Aadhaar Card",
          type: "file",
          accept: ".pdf,.jpg,.jpeg,.png",
          placeholder: "Select Aadhaar copy...",
          helperText: "Accepted: PDF, JPG, PNG (Max 5MB)",
        },
        {
          name: "pan_doc",
          label: "Upload PAN Card",
          type: "file",
          accept: ".pdf,.jpg,.jpeg,.png",
          placeholder: "Select PAN card copy...",
          helperText: "Accepted: PDF, JPG, PNG (Max 5MB)",
          colSpan: 2,
        },
      ],
    },
  ];

  const initialFormValues = useMemo(() => {
    if (!editingRecord) {
      return {
        name: prefillDriver?.name || "",
        phone: prefillDriver?.phone || "",
        license_number: "",
        dob: "",
        is_verified: false,
        dl_status: "UNVERIFIED",
        vehicle_classes: "",
        valid_from: "",
        valid_upto: "",
        aadhar_no: "",
        pan_no: "",
        license_doc: "",
        aadhar_doc: "",
        pan_doc: "",
      };
    }
    return {
      name: editingRecord.name || "",
      phone: editingRecord.phone || "",
      license_number: editingRecord.license_number || "",
      dob: editingRecord.dob ? editingRecord.dob.split("T")[0] : "",
      is_verified: editingRecord.is_verified ?? false,
      dl_status: editingRecord.dl_status || "",
      vehicle_classes: editingRecord.vehicle_classes || "",
      valid_from: editingRecord.valid_from ? editingRecord.valid_from.split("T")[0] : "",
      valid_upto: (editingRecord.valid_upto || editingRecord.license_expiry)
        ? (editingRecord.valid_upto || editingRecord.license_expiry)!.split("T")[0]
        : "",
      aadhar_no: editingRecord.aadhar_no || "",
      pan_no: editingRecord.pan_no || "",
      license_doc: editingRecord.license_doc || "",
      aadhar_doc: editingRecord.aadhar_doc || "",
      pan_doc: editingRecord.pan_doc || "",
    };
  }, [editingRecord]);

  const handleSave = async (values: Record<string, any>) => {
    setIsSubmitting(true);
    try {
      if (editingRecord) {
        await apiClient(`/api/v1/transport/drivers/${editingRecord.id}`, {
          method: "PUT",
          body: JSON.stringify(values),
        });
      } else {
        const created = await apiClient<any>("/api/v1/transport/drivers", {
          method: "POST",
          body: JSON.stringify(values),
        });
        if (typeof window !== "undefined" && created) {
          localStorage.setItem("panther_party_created", JSON.stringify({ type: "driver", id: created.id, name: created.name, phone: created.phone }));
          window.dispatchEvent(new CustomEvent("panther_driver_created", { detail: { id: created.id, name: created.name, phone: created.phone } }));
        }
        if (embedded && created) {
          onCreated?.({ ...created, label: created.name });
          return;
        }
      }
      setIsDrawerOpen(false);
      setEditingRecord(null);
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to save driver record.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleConfirmDeactivate = async () => {
    if (!deactivatingRecord) return;
    setIsDeactivating(true);
    const targetId = deactivatingRecord.id;
    setData((prev) => prev.map((item) => (String(item.id) === String(targetId) ? { ...item, is_active: false } : item)));
    try {
      const res = await apiClient(`/api/v1/transport/drivers/${targetId}`, {
        method: "PUT",
        body: JSON.stringify({ is_active: false }),
      });
      if (res && typeof res === "object") {
        setData((prev) => prev.map((item) => (String(item.id) === String(targetId) ? { ...item, ...res, is_active: false } : item)));
      }
      toast.success("Deactivated successfully.");
      setDeactivatingRecord(null);
    } catch (err: any) {
      setData((prev) => prev.map((item) => (String(item.id) === String(targetId) ? { ...item, is_active: true } : item)));
      toast.error(err.message || "Failed to deactivate driver.");
    } finally {
      setIsDeactivating(false);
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
            title="Fleet Drivers"
            description="Manage heavy vehicle drivers, licensing compliance, and emergency contacts."
            primaryAction={{
              label: "Add Driver",
              icon: <Plus className="w-4 h-4" />,
              onClick: () => {
                setEditingRecord(null);
                setIsDrawerOpen(true);
              },
            }}
          />

          <FilterBar
            searchValue={searchTerm}
            onSearchChange={setSearchTerm}
            searchPlaceholder="Search driver name, phone, DL status, coverage..."
            filters={[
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
            ]}
            onClear={() => {
              setSearchTerm("");
              setStatusFilter("ALL");
            }}
          />

          <DataTable
            columns={columns}
            data={filteredData}
            isLoading={isLoading}
            isError={isError}
            errorMessage={errorMessage}
            onRetry={loadData}
            actions={actions}
            searchable={false}
            hasActiveFilters={Boolean(searchTerm.trim() || statusFilter !== "ALL")}
            onResetFilters={() => {
              setSearchTerm("");
              setStatusFilter("ALL");
            }}
            emptyMessage="No drivers registered"
            emptySubtext="Add professional drivers to assign them to active transport movements."
            emptyAction={{
              label: "Add Driver",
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
        title={editingRecord ? `Edit Fleet Driver: ${editingRecord.name}` : "Register Fleet Driver"}
        description={
          editingRecord
            ? "Update driver information, mobile contact, licensing coverage, and KYC documents."
            : "Enter driver credentials, mobile number, and commercial license validity."
        }
        width="xl"
      >
        <Form
          key={editingRecord ? `edit-${editingRecord.id}` : "create"}
          sections={formSections}
          initialValues={initialFormValues}
          onSubmit={handleSave}
          onCancel={handleClose}
          submitLabel={editingRecord ? "Save Driver Changes" : "Register Driver"}
          isLoading={isSubmitting}
        />
      </EntityDrawer>

      <ConfirmDialog
        isOpen={!!deactivatingRecord}
        onClose={() => setDeactivatingRecord(null)}
        onConfirm={handleConfirmDeactivate}
        title="Deactivate Driver"
        entityName={deactivatingRecord?.name}
        consequence="Deactivating this driver will remove them from available dispatch assignments on upcoming trips."
        confirmLabel="Deactivate Driver"
        isLoading={isDeactivating}
      />
    </div>
  );
}
