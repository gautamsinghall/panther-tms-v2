"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect } from "react";
import { Plus, Sparkles, Trash2, Pencil } from "lucide-react";
import { DataTable } from "@/components/tables/data-table";
import { Form } from "@/components/forms/form";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { ColumnDef, RowAction } from "@/types/table";
import { FormSectionDef } from "@/types/form";
import { apiClient } from "@/lib/api-client";

interface ChargeHeadRecord {
  id: number;
  name: string;
  code: string;
  charge_type: string;
  default_rate: number;
  tax_category_id?: number;
  tax_category_name?: string;
  account_id?: number;
  account_name?: string;
  account_code?: string;
  is_active: boolean;
}

export default function ChargeHeadPage() {
  const [data, setData] = useState<ChargeHeadRecord[]>([]);
  const [taxCategories, setTaxCategories] = useState<{ label: string; value: string }[]>([]);
  const [pnlAccounts, setPnlAccounts] = useState<{ label: string; value: string }[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<ChargeHeadRecord | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Delete confirmation state
  const [deleteTarget, setDeleteTarget] = useState<ChargeHeadRecord | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const loadData = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const [charges, taxes, accounts, groups, primaryGroups] = await Promise.all([
        apiClient<ChargeHeadRecord[]>("/api/v1/misc/charge-heads"),
        apiClient<any[]>("/api/v1/misc/tax-categories"),
        apiClient<any[]>("/api/v1/misc/accounts").catch(() => []),
        apiClient<any[]>("/api/v1/misc/groups-in-primary").catch(() => []),
        apiClient<any[]>("/api/v1/misc/primary-groups").catch(() => []),
      ]);
      setData(charges);
      setTaxCategories([
        { label: "None / Exempt", value: "" },
        ...taxes.map((t) => ({ label: `${t.name} (${t.code})`, value: String(t.id) })),
      ]);
      const pgCodeById = new Map(primaryGroups.map((p: any) => [p.id, String(p.code || "").toUpperCase()]));
      const grpPgCode = new Map(groups.map((g: any) => [g.id, pgCodeById.get(g.primary_group_id) || ""]));
      const eligibleAccounts = accounts.filter((a: any) => {
        const nat = grpPgCode.get(a.group_id) || "";
        return nat === "INCOME" || nat === "EXPENSE";
      });
      setPnlAccounts([
        { label: "Auto by Invoice / Purchase Type", value: "" },
        ...eligibleAccounts.map((a: any) => ({
          label: `${a.name} (${a.code})`,
          value: String(a.id),
        })),
      ]);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to load charge heads.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSyncDefaults = async () => {
    setIsSyncing(true);
    try {
      await apiClient("/api/v1/misc/charge-heads/sync-defaults", { method: "POST" });
      toast.success("Default billing charge heads synced.");
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to sync default charge heads");
    } finally {
      setIsSyncing(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setIsDeleting(true);
    try {
      await apiClient(`/api/v1/misc/charge-heads/${deleteTarget.id}`, { method: "DELETE" });
      setDeleteTarget(null);
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to delete charge head");
    } finally {
      setIsDeleting(false);
    }
  };

  const columns: ColumnDef<ChargeHeadRecord>[] = [
    {
      key: "code",
      header: "Charge Code",
      sortable: true,
      cell: (row) => (
        <span className="font-mono text-xs font-semibold px-2 py-0.5 rounded bg-primary-light text-primary">
          {row.code}
        </span>
      ),
    },
    {
      key: "name",
      header: "Charge Head Name",
      sortable: true,
      cell: (row) => (
        <span className="font-semibold text-text-primary">
          {row.name}
        </span>
      ),
    },
    {
      key: "charge_type",
      header: "Type",
      align: "center",
      cell: (row) => (
        <Badge variant={row.charge_type === "ADDITION" ? "success" : "warning"}>
          {row.charge_type}
        </Badge>
      ),
    },
    {
      key: "tax_category",
      header: "Applicable Tax",
      cell: (row) => (
        <span className="text-xs text-text-secondary">
          {row.tax_category_name || "None"}
        </span>
      ),
    },
    {
      key: "account",
      header: "Mapped P&L Ledger",
      cell: (row) => (
        <span className="text-xs text-text-secondary">
          {row.account_name ? `${row.account_name} (${row.account_code})` : "Auto by Bill"}
        </span>
      ),
    },
    {
      key: "default_rate",
      header: "Default Rate (₹)",
      align: "right",
      cell: (row) => (
        <span className="font-mono text-xs tabular-nums text-text-primary">
          ₹{Number(row.default_rate).toFixed(2)}
        </span>
      ),
    },
    {
      key: "status",
      header: "Status",
      align: "center",
      cell: (row) => (
        <Badge variant={row.is_active ? "success" : "neutral"}>
          {row.is_active ? "Active" : "Inactive"}
        </Badge>
      ),
    },
  ];

  const actions: RowAction<ChargeHeadRecord>[] = [
    {
      label: "Edit",
      icon: <Pencil className="w-3.5 h-3.5" />,
      onClick: (row) => {
        setEditTarget(row);
        setIsDrawerOpen(true);
      },
    },
    {
      label: "Delete",
      icon: <Trash2 className="w-3.5 h-3.5" />,
      variant: "danger",
      onClick: (row) => setDeleteTarget(row),
    },
  ];

  const formSections: FormSectionDef[] = [
    {
      title: "Charge Head Details",
      description: "Define billable line items for freight, handling, and supplementary charges.",
      fields: [
        {
          name: "name",
          label: "Charge Head Name",
          type: "text",
          required: true,
          defaultValue: editTarget?.name || "",
          placeholder: "e.g. Loading Hamali, Detention Charges",
        },
        {
          name: "code",
          label: "Code",
          type: "text",
          required: true,
          defaultValue: editTarget?.code || "",
          placeholder: "e.g. HAMALI",
        },
        {
          name: "charge_type",
          label: "Charge Effect",
          type: "select",
          required: true,
          defaultValue: editTarget?.charge_type || "ADDITION",
          options: [
            { label: "ADDITION (Increases Invoice Amount)", value: "ADDITION" },
            { label: "DEDUCTION (Discount, Shortage Deduction)", value: "DEDUCTION" },
          ],
        },
        {
          name: "tax_category_id",
          label: "GST Tax Category",
          type: "select",
          defaultValue: editTarget?.tax_category_id ? String(editTarget.tax_category_id) : "",
          options: taxCategories,
        },
        {
          name: "account_id",
          label: "Mapped P&L Ledger (Income / Expense)",
          type: "select",
          defaultValue: editTarget?.account_id ? String(editTarget.account_id) : "",
          options: pnlAccounts,
        },
        {
          name: "default_rate",
          label: "Default Unit Rate (₹)",
          type: "number",
          defaultValue: editTarget ? String(editTarget.default_rate) : "",
          placeholder: "0.00",
        },
      ],
    },
  ];

  const handleSubmit = async (values: any) => {
    setIsSubmitting(true);
    setErrorMessage(null);
    try {
      const body = JSON.stringify({
        ...values,
        default_rate: parseFloat(values.default_rate || "0"),
        tax_category_id: values.tax_category_id ? parseInt(values.tax_category_id, 10) : null,
        account_id: values.account_id ? parseInt(values.account_id, 10) : null,
      });
      if (editTarget) {
        await apiClient(`/api/v1/misc/charge-heads/${editTarget.id}`, {
          method: "PUT",
          body,
        });
      } else {
        await apiClient("/api/v1/misc/charge-heads", {
          method: "POST",
          body,
        });
      }
      setIsDrawerOpen(false);
      setEditTarget(null);
      loadData();
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to save charge head.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Charge Heads"
        description="Standard billing charge heads used across transport and general invoices."
        breadcrumbs={[
          { label: "Masters", href: "/misc/primary-group" },
          { label: "Charge Heads" },
        ]}
        primaryAction={{
          label: "Add Charge Head",
          icon: <Plus className="w-4 h-4" />,
          onClick: () => {
            setEditTarget(null);
            setIsDrawerOpen(true);
          },
        }}
        secondaryActions={[
          {
            label: isSyncing ? "Syncing..." : "Sync Defaults",
            icon: <Sparkles className="w-4 h-4" />,
            variant: "outline",
            onClick: handleSyncDefaults,
            disabled: isSyncing,
          },
        ]}
      />

      {errorMessage && (
        <div className="p-4 rounded-xl bg-danger-light border border-danger/20 text-danger text-sm flex items-center justify-between">
          <span>{errorMessage}</span>
          <button onClick={() => setErrorMessage(null)} className="text-danger hover:opacity-80">×</button>
        </div>
      )}

      <DataTable
        data={data}
        columns={columns}
        actions={actions}
        isLoading={isLoading}
        initialPageSize={25}
        searchPlaceholder="Search charge heads..."
        searchColumn="name"
        emptyMessage="No charge heads configured"
        emptySubtext="Add a charge head for freight, handling, deductions, or supplementary billing."
        emptyAction={{ label: "Add Charge Head", onClick: () => setIsDrawerOpen(true) }}
      />

      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => {
          setIsDrawerOpen(false);
          setEditTarget(null);
        }}
        title={editTarget ? "Edit Charge Head" : "New Charge Head"}
        description="Define billable line items for freight, handling, and supplementary charges."
        size="md"
      >
        <Form
          key={editTarget ? `edit-${editTarget.id}` : "new-ch"}
          sections={formSections}
          onSubmit={handleSubmit}
          onCancel={() => {
            setIsDrawerOpen(false);
            setEditTarget(null);
          }}
          isSubmitting={isSubmitting}
          submitLabel={editTarget ? "Save Changes" : "Create Charge Head"}
        />
      </EntityDrawer>

      <ConfirmDialog
        isOpen={Boolean(deleteTarget)}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
        title={`Delete Charge Head "${deleteTarget?.name || ""}"`}
        description="Are you sure you want to delete this charge head? Any draft or future invoices referencing it will need updating."
        confirmText="Delete Charge Head"
        variant="danger"
        isLoading={isDeleting}
      />
    </div>
  );
}
