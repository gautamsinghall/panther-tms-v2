"use client";

import React, { useState, useEffect } from "react";
import { Clock, RefreshCw } from "lucide-react";
import { DataTable } from "@/components/tables/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import { ColumnDef } from "@/types/table";
import { apiClient } from "@/lib/api-client";
import { IdentityCell, PartyCell, MoneyCell, VehiclePlate as PtVehiclePlate } from "@/components/panther-table";
import { formatPtDate, toTitleCase } from "@/lib/panther-format";

interface PendingHCRow {
  id: number;
  challan_number: string;
  challan_date: string;
  vehicle_number: string;
  owner_name?: string;
  vendor_name?: string;
  driver_name?: string;
  hire_rate: string | number;
  advance_amount: string | number;
  balance_due: string | number;
  status: string;
}

export default function PendingHCPage() {
  const [data, setData] = useState<PendingHCRow[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadData = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const res = await apiClient<PendingHCRow[]>("/api/v1/transport-reports/pending-hc");
      setData(res);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to load pending hire challans.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const columns: ColumnDef<PendingHCRow>[] = [
    {
      key: "challan_number",
      header: "Hire Challan & Date",
      sortable: true,
      cell: (row) => (
        <IdentityCell
          idText={row.challan_number}
          meta={formatPtDate(row.challan_date)}
        />
      ),
    },
    {
      key: "vehicle_number",
      header: "Vehicle & Driver",
      sortable: true,
      cell: (row) => (
        <PtVehiclePlate
          vehicleNumber={row.vehicle_number}
          metaText={toTitleCase(row.driver_name || "Unassigned")}
          accentTone="amber"
        />
      ),
    },
    {
      key: "owner_name",
      header: "Transporter / Owner",
      cell: (row) => (
        <PartyCell
          primaryTag="PTY"
          primary={toTitleCase(row.vendor_name || row.owner_name || "Direct Driver")}
          secondaryTag={row.driver_name ? "DRV" : undefined}
          secondary={row.driver_name ? toTitleCase(row.driver_name) : undefined}
        />
      ),
    },
    {
      key: "hire_rate",
      header: "Hire & Advance",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.hire_rate || 0)}
          subLabel={`Adv ${row.advance_amount ? `₹${Number(row.advance_amount).toLocaleString("en-IN")}` : "₹0"}`}
          subTone="grey"
          decimals={2}
        />
      ),
    },
    {
      key: "balance_due",
      header: "Balance Due ₹",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.balance_due || 0)}
          subLabel={Number(row.balance_due || 0) > 0 ? "Pending due" : "Settled"}
          subTone={Number(row.balance_due || 0) > 0 ? "red" : "green"}
          decimals={2}
        />
      ),
    },
    {
      key: "status",
      header: "Transit Status",
      cell: (row) => <StatusBadge status={row.status} />,
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Dashboard", href: "/" },
          { label: "Transport Reports", href: "/transport-reports" },
          { label: "Pending Hire Challans" },
        ]}
        title="Pending Hire Challan Report"
        description="Hired market vehicles with unsettled challans and outstanding balances."
        primaryAction={{
          label: "Refresh Report",
          icon: RefreshCw,
          onClick: loadData,
        }}
      />

      {errorMessage && (
        <div className="p-3 bg-[#FEF3F2] border border-[#FECDCA] text-[#B42318] text-xs rounded-lg font-medium">
          {errorMessage}
        </div>
      )}

      <DataTable
        columns={columns}
        data={data}
        isLoading={isLoading}
        searchPlaceholder="Filter by challan number, vehicle, or owner..."
      />
    </div>
  );
}
