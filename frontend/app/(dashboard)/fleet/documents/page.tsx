"use client";
import { toast } from "@/lib/toast";

import React, { useEffect, useState } from "react";
import { Plus, RefreshCw, AlertTriangle, ShieldCheck, Printer } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef, RowAction } from "@/types/table";
import { FleetRecordPrintModal } from "@/components/modals/fleet-record-print-modal";
import { StatusBadge } from "@/components/ui/badge";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { apiClient } from "@/lib/api-client";
import { formatDate } from "@/lib/utils";

interface FleetDoc {
  id: number;
  vehicle_number: string;
  vehicle_type: string;
  doc_type: string;
  document_number: string;
  issuing_authority?: string;
  valid_from?: string;
  valid_till: string;
  days_to_expire: number;
  status: string;
  remarks?: string;
}

export default function FleetDocumentsPage() {
  const [data, setData] = useState<FleetDoc[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isAddOpen, setIsAddOpen] = useState(false);
  const [printingDoc, setPrintingDoc] = useState<FleetDoc | null>(null);

  const [formData, setFormData] = useState({
    vehicle_number: "",
    vehicle_type: "COMPANY",
    doc_type: "FITNESS_CERT",
    document_number: "",
    issuing_authority: "",
    valid_from: new Date().toISOString().split("T")[0],
    valid_till: "",
    remarks: "",
  });

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const res = await apiClient<FleetDoc[]>("/api/v1/fleet/documents");
      setData(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error("Failed to load vehicle documents:", e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiClient("/api/v1/fleet/documents", {
        method: "POST",
        body: JSON.stringify(formData),
      });
      setIsAddOpen(false);
      setFormData({
        vehicle_number: "",
        vehicle_type: "COMPANY",
        doc_type: "FITNESS_CERT",
        document_number: "",
        issuing_authority: "",
        valid_from: new Date().toISOString().split("T")[0],
        valid_till: "",
        remarks: "",
      });
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to upload document record.");
    }
  };

  const columns: ColumnDef<FleetDoc>[] = [
    {
      key: "vehicle_number",
      header: "Vehicle Plate",
      sortable: true,
      cell: (row) => <VehiclePlate vehicleNumber={row.vehicle_number} />,
    },
    {
      key: "doc_type",
      header: "Document Classification",
      sortable: true,
      cell: (row) => (
        <span className="font-semibold text-xs text-slate-900 dark:text-slate-100">
          {row.doc_type.replace("_", " ")}
        </span>
      ),
    },
    {
      key: "document_number",
      header: "Certificate / Policy #",
      cell: (row) => (
        <div>
          <span className="font-mono text-xs font-semibold text-slate-900 dark:text-slate-100">{row.document_number}</span>
          <div className="text-[11px] text-slate-500 dark:text-slate-400">{row.issuing_authority || "—"}</div>
        </div>
      ),
    },
    {
      key: "valid_till",
      header: "Validity",
      sortable: true,
      cell: (row) => (
        <div className="text-xs font-mono">
          <div>{formatDate(row.valid_till)}</div>
          <div className={row.days_to_expire <= 15 ? "text-amber-600 dark:text-amber-400 font-bold" : "text-slate-500 dark:text-slate-400"}>
            {row.days_to_expire > 0 ? `${row.days_to_expire} days left` : "Expired"}
          </div>
        </div>
      ),
    },
    {
      key: "status",
      header: "Compliance Status",
      cell: (row) => {
        const isExpiring = row.days_to_expire <= 30 && row.days_to_expire > 0;
        const isExpired = row.days_to_expire <= 0;
        return (
          <StatusBadge
            status={isExpired ? "EXPIRED" : isExpiring ? "EXPIRING SOON" : "VALID"}
            variant={isExpired ? "danger" : isExpiring ? "pending" : "completed"}
          />
        );
      },
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Vehicle Documents & Compliance"
        description="Track vehicle fitness, permits, insurance, PUC, and RTO taxes with expiry alerts."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "Documents" },
        ]}
        primaryAction={{
          label: "Upload Document",
          icon: <Plus className="w-4 h-4" />,
          onClick: () => setIsAddOpen(true),
        }}
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: fetchData,
          },
        ]}
      />

      <DataTable
        columns={columns}
        data={data}
        isLoading={isLoading}
        actions={[
          {
            label: "Print Certificate",
            icon: <Printer className="w-3.5 h-3.5" />,
            onClick: (row) => setPrintingDoc(row),
          },
        ] as RowAction<FleetDoc>[]}
      />

      {/* Upload Document Drawer */}
      <EntityDrawer
        isOpen={isAddOpen}
        onClose={() => setIsAddOpen(false)}
        title="Upload Vehicle Compliance Certificate"
        description="Attach RTO registration, fitness, comprehensive insurance, national permit, or pollution certificate."
      >
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 sm:p-6 lg:p-7 shadow-2xs">
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-[#344054]">Vehicle Number *</label>
                <Input
                  required
                  placeholder="Enter vehicle number"
                  value={formData.vehicle_number}
                  onChange={(e) => setFormData({ ...formData, vehicle_number: e.target.value })}
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-[#344054]">Vehicle Source</label>
                <SearchableSelect
                  size="sm"
                  value={formData.vehicle_type}
                  onChange={(val) => setFormData({ ...formData, vehicle_type: String(val) })}
                  options={[
                    { value: "COMPANY", label: "COMPANY" },
                    { value: "MARKET", label: "MARKET" },
                  ]}
                  placeholder="Select vehicle source..."
                  searchPlaceholder="Search source..."
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-[#344054]">Document Type *</label>
              <SearchableSelect
                size="sm"
                value={formData.doc_type}
                onChange={(val) => setFormData({ ...formData, doc_type: String(val) })}
                options={[
                  { value: "FITNESS_CERT", label: "FITNESS CERTIFICATE" },
                  { value: "INSURANCE", label: "COMPREHENSIVE INSURANCE" },
                  { value: "NATIONAL_PERMIT", label: "NATIONAL PERMIT" },
                  { value: "PUC", label: "POLLUTION UNDER CONTROL (PUC)" },
                  { value: "ROAD_TAX", label: "RTO ROAD TAX" },
                  { value: "REGISTRATION_RC", label: "RC BOOK" },
                ]}
                placeholder="Select document type..."
                searchPlaceholder="Search document..."
                required
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-[#344054]">Policy / Certificate Number *</label>
              <Input
                required
                placeholder="Enter certificate / policy number"
                value={formData.document_number}
                onChange={(e) => setFormData({ ...formData, document_number: e.target.value })}
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-[#344054]">Issuing Authority</label>
              <Input
                placeholder="Enter issuing authority / insurer name"
                value={formData.issuing_authority}
                onChange={(e) => setFormData({ ...formData, issuing_authority: e.target.value })}
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-[#344054]">Valid From</label>
                <Input
                  type="date"
                  value={formData.valid_from}
                  onChange={(e) => setFormData({ ...formData, valid_from: e.target.value })}
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-[#344054]">Valid Till *</label>
                <Input
                  required
                  type="date"
                  value={formData.valid_till}
                  onChange={(e) => setFormData({ ...formData, valid_till: e.target.value })}
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-[#344054]">Remarks</label>
              <Input
                placeholder="Coverage, endorsement, or renewal notes"
                value={formData.remarks}
                onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
              />
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#E4E7EC]">
              <Button variant="outline" type="button" onClick={() => setIsAddOpen(false)}>
                Cancel
              </Button>
              <Button type="submit">Save Document</Button>
            </div>
          </form>
        </div>
      </EntityDrawer>

      <FleetRecordPrintModal
        isOpen={Boolean(printingDoc)}
        payload={printingDoc ? { kind: "document", record: printingDoc } : null}
        onClose={() => setPrintingDoc(null)}
      />
    </div>
  );
}
