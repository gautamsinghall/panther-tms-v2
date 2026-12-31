"use client";
import { toast } from "@/lib/toast";

import React, { useEffect, useState } from "react";
import { Plus, RefreshCw, Wrench, Printer } from "lucide-react";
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
import { formatCurrency, formatDate, formatNumber } from "@/lib/utils";

interface ServiceRecord {
  id: number;
  job_card_number: string;
  vehicle_number: string;
  service_type: string;
  workshop_name: string;
  service_date: string;
  completion_date?: string;
  odometer_km: number;
  description_of_work?: string;
  parts_cost: number;
  labor_cost: number;
  total_cost: number;
  invoice_number?: string;
  status: string;
  remarks?: string;
}

export default function RepairServicePage() {
  const [data, setData] = useState<ServiceRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isAddOpen, setIsAddOpen] = useState(false);
  const [printingService, setPrintingService] = useState<ServiceRecord | null>(null);

  const [formData, setFormData] = useState({
    vehicle_number: "",
    service_type: "SCHEDULED_PM",
    workshop_name: "",
    service_date: new Date().toISOString().split("T")[0],
    odometer_km: "",
    description_of_work: "",
    parts_cost: "",
    labor_cost: "",
    invoice_number: "",
    status: "COMPLETED",
    remarks: "",
  });

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const res = await apiClient<ServiceRecord[]>("/api/v1/fleet/services");
      setData(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error("Failed to load service job cards:", e);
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
      const parts = parseFloat(formData.parts_cost) || 0;
      const labor = parseFloat(formData.labor_cost) || 0;
      await apiClient("/api/v1/fleet/services", {
        method: "POST",
        body: JSON.stringify({
          ...formData,
          parts_cost: parts,
          labor_cost: labor,
          total_cost: parts + labor,
          odometer_km: formData.odometer_km ? parseInt(formData.odometer_km) : 0,
        }),
      });
      setIsAddOpen(false);
      setFormData({
        vehicle_number: "",
        service_type: "SCHEDULED_PM",
        workshop_name: "",
        service_date: new Date().toISOString().split("T")[0],
        odometer_km: "",
        description_of_work: "",
        parts_cost: "",
        labor_cost: "",
        invoice_number: "",
        status: "COMPLETED",
        remarks: "",
      });
      fetchData();
    } catch (err: any) {
      toast.error(err.message || "Failed to create job card.");
    }
  };

  const columns: ColumnDef<ServiceRecord>[] = [
    {
      key: "job_card_number",
      header: "Job Card #",
      sortable: true,
      cell: (row) => <span className="font-mono font-semibold text-slate-900 dark:text-slate-100">{row.job_card_number}</span>,
    },
    {
      key: "vehicle_number",
      header: "Vehicle & Odometer",
      cell: (row) => (
        <div>
          <VehiclePlate vehicleNumber={row.vehicle_number} />
          <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{formatNumber(row.odometer_km)} KM</div>
        </div>
      ),
    },
    {
      key: "service_type",
      header: "Service Classification",
      cell: (row) => (
        <div>
          <div className="font-medium text-xs text-slate-900 dark:text-slate-100">{row.service_type.replace("_", " ")}</div>
          <div className="text-[11px] text-slate-500 dark:text-slate-400">{row.workshop_name}</div>
        </div>
      ),
    },
    {
      key: "service_date",
      header: "Service Date",
      cell: (row) => <span>{formatDate(row.service_date)}</span>,
    },
    {
      key: "total_cost",
      header: "Total Cost (₹)",
      align: "right",
      isNumeric: true,
      sortable: true,
      cell: (row) => (
        <div>
          <span className="font-mono font-semibold text-slate-900 dark:text-slate-100">{formatCurrency(row.total_cost)}</span>
          <div className="text-[11px] text-slate-500 dark:text-slate-400">
            Parts: {formatCurrency(row.parts_cost)} | Labor: {formatCurrency(row.labor_cost)}
          </div>
        </div>
      ),
    },
    {
      key: "status",
      header: "Status",
      cell: (row) => (
        <StatusBadge
          status={row.status.replace("_", " ")}
          variant={row.status === "COMPLETED" ? "completed" : row.status === "IN_PROGRESS" ? "in_progress" : "pending"}
        />
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Repair & Maintenance Workshop"
        description="Schedule preventative maintenance, track breakdown cards, and workshop invoices."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "Repair & Service" },
        ]}
        primaryAction={{
          label: "Open Job Card",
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
            label: "Print Job Card",
            icon: <Printer className="w-3.5 h-3.5" />,
            onClick: (row) => setPrintingService(row),
          },
        ] as RowAction<ServiceRecord>[]}
      />

      {/* Open Job Card Drawer */}
      <EntityDrawer
        isOpen={isAddOpen}
        onClose={() => setIsAddOpen(false)}
        title="Open Workshop Job Card"
        description="Schedule preventative maintenance, oil change, tyre service, or breakdown overhaul."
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
                <label className="text-xs font-semibold text-[#344054]">Service Classification</label>
                <SearchableSelect
                  size="sm"
                  value={formData.service_type}
                  onChange={(val) => setFormData({ ...formData, service_type: String(val) })}
                  options={[
                    { value: "SCHEDULED_PM", label: "SCHEDULED PM" },
                    { value: "BREAKDOWN_REPAIR", label: "BREAKDOWN REPAIR" },
                    { value: "OIL_CHANGE", label: "OIL CHANGE" },
                    { value: "BRAKE_OVERHAUL", label: "BRAKE OVERHAUL" },
                    { value: "TYRE_SERVICE", label: "TYRE SERVICE" },
                    { value: "BODY_ACCIDENT", label: "BODY / ACCIDENT" },
                  ]}
                  placeholder="Select classification..."
                  searchPlaceholder="Search service type..."
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-[#344054]">Workshop Hub *</label>
                <Input
                  required
                  placeholder="Enter workshop / service center name"
                  value={formData.workshop_name}
                  onChange={(e) => setFormData({ ...formData, workshop_name: e.target.value })}
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-[#344054]">Odometer at Service (KM)</label>
                <Input
                  type="number"
                  placeholder="Enter odometer reading (km)"
                  value={formData.odometer_km}
                  onChange={(e) => setFormData({ ...formData, odometer_km: e.target.value })}
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-[#344054]">Description of Work Carried Out</label>
              <Input
                placeholder="Engine oil drain, air filter, brake shoe skimming, etc."
                value={formData.description_of_work}
                onChange={(e) => setFormData({ ...formData, description_of_work: e.target.value })}
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-[#344054]">Parts Cost (₹)</label>
                <Input
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={formData.parts_cost}
                  onChange={(e) => setFormData({ ...formData, parts_cost: e.target.value })}
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-[#344054]">Labor Cost (₹)</label>
                <Input
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={formData.labor_cost}
                  onChange={(e) => setFormData({ ...formData, labor_cost: e.target.value })}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-[#344054]">Workshop Invoice #</label>
                <Input
                  placeholder="Enter invoice number"
                  value={formData.invoice_number}
                  onChange={(e) => setFormData({ ...formData, invoice_number: e.target.value })}
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-[#344054]">Job Card Status</label>
                <SearchableSelect
                  size="sm"
                  value={formData.status}
                  onChange={(val) => setFormData({ ...formData, status: String(val) })}
                  options={[
                    { value: "COMPLETED", label: "COMPLETED" },
                    { value: "IN_PROGRESS", label: "IN PROGRESS" },
                    { value: "SCHEDULED", label: "SCHEDULED" },
                  ]}
                  placeholder="Select status..."
                  searchPlaceholder="Search status..."
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#E4E7EC]">
              <Button variant="outline" type="button" onClick={() => setIsAddOpen(false)}>
                Cancel
              </Button>
              <Button type="submit">Save Job Card</Button>
            </div>
          </form>
        </div>
      </EntityDrawer>

      <FleetRecordPrintModal
        isOpen={Boolean(printingService)}
        payload={printingService ? { kind: "service", record: printingService } : null}
        onClose={() => setPrintingService(null)}
      />
    </div>
  );
}
