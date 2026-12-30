"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect, useMemo } from "react";
import { Plus, BookOpen, Trash2, Sparkles } from "lucide-react";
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

interface AccountRecord {
  id: number;
  name: string;
  code: string;
  group_id: number;
  group_name?: string;
  subgroup_id?: number;
  subgroup_name?: string;
  opening_balance: number;
  opening_balance_type: string;
  ledger_type?: string;
  is_active: boolean;
}

interface GroupItem {
  id: number;
  primary_group_id: number;
  primary_group_name?: string;
  name: string;
  code: string;
}

interface PrimaryGroupItem {
  id: number;
  name: string;
  code: string;
}

interface SubgroupItem {
  id: number;
  group_id: number;
  name: string;
  code: string;
}

export default function LedgerAccountsPage() {
  const [data, setData] = useState<AccountRecord[]>([]);
  const [primaryGroups, setPrimaryGroups] = useState<PrimaryGroupItem[]>([]);
  const [groups, setGroups] = useState<GroupItem[]>([]);
  const [subgroups, setSubgroups] = useState<SubgroupItem[]>([]);
  const [natureFilter, setNatureFilter] = useState<string>("ALL");
  const [isLoading, setIsLoading] = useState(true);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSeeding, setIsSeeding] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<AccountRecord | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const loadData = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const [accs, pgs, grps, subs] = await Promise.all([
        apiClient<AccountRecord[]>("/api/v1/misc/accounts"),
        apiClient<PrimaryGroupItem[]>("/api/v1/misc/primary-groups"),
        apiClient<GroupItem[]>("/api/v1/misc/groups-in-primary"),
        apiClient<SubgroupItem[]>("/api/v1/misc/subgroups"),
      ]);
      setData(accs);
      setPrimaryGroups(pgs);
      setGroups(grps);
      setSubgroups(subs);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to load ledger accounts.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const onOfficeChanged = () => loadData();
    window.addEventListener("panther_office_changed", onOfficeChanged);
    return () => window.removeEventListener("panther_office_changed", onOfficeChanged);
  }, []);

  const handleSeedDefaults = async () => {
    setIsSeeding(true);
    try {
      const res: any = await apiClient("/api/v1/misc/seed-default-groups", { method: "POST" });
      toast.success(
        `Standard Indian AS / Tally Chart of Accounts synced! (${res.accounts_seeded || 0} ledgers added)`
      );
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to sync standard ledgers");
    } finally {
      setIsSeeding(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setIsDeleting(true);
    try {
      await apiClient(`/api/v1/misc/accounts/${deleteTarget.id}`, { method: "DELETE" });
      setDeleteTarget(null);
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to delete ledger account");
    } finally {
      setIsDeleting(false);
    }
  };

  const groupToPrimaryCode = useMemo(() => {
    const pgCodeById = new Map(primaryGroups.map((p) => [p.id, p.code.toUpperCase()]));
    const map = new Map<number, string>();
    for (const g of groups) {
      map.set(g.id, pgCodeById.get(g.primary_group_id) || "OTHER");
    }
    return map;
  }, [primaryGroups, groups]);

  const filteredData = useMemo(() => {
    if (natureFilter === "ALL") return data;
    return data.filter((row) => groupToPrimaryCode.get(row.group_id) === natureFilter);
  }, [data, natureFilter, groupToPrimaryCode]);

  const columns: ColumnDef<AccountRecord>[] = [
    {
      key: "code",
      header: "Ledger Code",
      sortable: true,
      cell: (row) => (
        <span className="font-mono text-xs font-semibold px-2 py-0.5 rounded bg-primary-light text-primary">
          {row.code}
        </span>
      ),
    },
    {
      key: "name",
      header: "Ledger Head Name",
      sortable: true,
      cell: (row) => <span className="font-semibold text-text-primary">{row.name}</span>,
    },
    {
      key: "nature",
      header: "Accounting Nature",
      cell: (row) => {
        const nat = groupToPrimaryCode.get(row.group_id) || "OTHER";
        const variant =
          nat === "INCOME"
            ? "success"
            : nat === "EXPENSE"
            ? "warning"
            : nat === "ASSET" || nat === "LIABILITY" || nat === "EQUITY"
            ? "info"
            : "neutral";
        return <Badge variant={variant}>{nat}</Badge>;
      },
    },
    {
      key: "group",
      header: "Group / Subgroup",
      cell: (row) => (
        <div className="text-xs">
          <div className="font-medium text-text-primary">{row.group_name || "—"}</div>
          {row.subgroup_name && <div className="text-[11px] text-text-secondary">{row.subgroup_name}</div>}
        </div>
      ),
    },
    {
      key: "opening_balance",
      header: "Opening Balance",
      align: "right",
      cell: (row) => (
        <span className="font-mono text-xs tabular-nums text-text-primary">
          ₹{Number(row.opening_balance || 0).toFixed(2)} {row.opening_balance_type}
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

  const actions: RowAction<AccountRecord>[] = [
    {
      label: "Delete",
      icon: <Trash2 className="w-3.5 h-3.5" />,
      variant: "danger",
      onClick: (row) => setDeleteTarget(row),
    },
  ];

  const formSections: FormSectionDef[] = [
    {
      title: "Ledger Account Details",
      description: "Create a Chart of Accounts ledger under an Indian AS / Tally accounting group.",
      fields: [
        {
          name: "name",
          label: "Ledger Head Name",
          type: "text",
          required: true,
          placeholder: "e.g. Diesel Expense - Pune Branch, Office Rent",
        },
        {
          name: "code",
          label: "Ledger Code",
          type: "text",
          required: true,
          placeholder: "e.g. ACC_OFFICE_RENT",
        },
        {
          name: "group_id",
          label: "Account Group",
          type: "select",
          required: true,
          options: groups.map((g) => ({ label: `${g.name} (${g.code})`, value: String(g.id) })),
        },
        {
          name: "subgroup_id",
          label: "Subgroup (Optional)",
          type: "select",
          options: [
            { label: "None", value: "" },
            ...subgroups.map((s) => ({ label: `${s.name} (${s.code})`, value: String(s.id) })),
          ],
        },
        {
          name: "opening_balance",
          label: "Opening Balance (₹)",
          type: "number",
          defaultValue: "0",
        },
        {
          name: "opening_balance_type",
          label: "Balance Type",
          type: "select",
          required: true,
          defaultValue: "DR",
          options: [
            { label: "DR (Asset / Expense)", value: "DR" },
            { label: "CR (Liability / Income / Capital)", value: "CR" },
          ],
        },
      ],
    },
  ];

  const handleSubmit = async (values: any) => {
    setIsSubmitting(true);
    setErrorMessage(null);
    try {
      await apiClient("/api/v1/misc/accounts", {
        method: "POST",
        body: JSON.stringify({
          name: values.name,
          code: values.code,
          group_id: parseInt(values.group_id, 10),
          subgroup_id: values.subgroup_id ? parseInt(values.subgroup_id, 10) : null,
          opening_balance: parseFloat(values.opening_balance || "0"),
          opening_balance_type: values.opening_balance_type || "DR",
        }),
      });
      setIsDrawerOpen(false);
      await loadData();
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to save ledger account.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Ledger Heads (Chart of Accounts)"
        description="Complete Indian Accounting Standard & Tally Prime ledger heads for Balance Sheet, P&L, and Statutory accounts."
        breadcrumbs={[
          { label: "Masters", href: "/misc/primary-group" },
          { label: "Ledger / Account" },
        ]}
        primaryAction={{
          label: "Add Ledger Account",
          icon: <Plus className="w-4 h-4" />,
          onClick: () => setIsDrawerOpen(true),
        }}
        secondaryActions={[
          {
            label: isSeeding ? "Syncing..." : "Sync Default Ledgers",
            icon: <Sparkles className="w-4 h-4" />,
            variant: "outline",
            onClick: handleSeedDefaults,
            disabled: isSeeding,
          },
        ]}
      />

      <div className="flex flex-wrap gap-2">
        {["ALL", "ASSET", "LIABILITY", "EQUITY", "INCOME", "EXPENSE"].map((nat) => (
          <Button
            key={nat}
            variant={natureFilter === nat ? "primary" : "outline"}
            size="sm"
            onClick={() => setNatureFilter(nat)}
          >
            {nat === "ALL" ? `All (${data.length})` : nat}
          </Button>
        ))}
      </div>

      {errorMessage && (
        <div className="p-4 rounded-xl bg-danger-light border border-danger/20 text-danger text-sm flex items-center justify-between">
          <span>{errorMessage}</span>
          <button onClick={() => setErrorMessage(null)} className="text-danger hover:opacity-80">×</button>
        </div>
      )}

      <DataTable
        data={filteredData}
        columns={columns}
        actions={actions}
        isLoading={isLoading}
        initialPageSize={25}
        searchPlaceholder="Search ledger heads by name..."
        searchColumn="name"
        emptyMessage="No ledger accounts found"
        emptySubtext="Click 'Sync Default Ledgers' to load standard Indian AS & Tally ledgers."
      />

      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
        title="New Ledger Account"
        description="Add a ledger head under your Chart of Accounts."
        size="md"
      >
        <Form
          sections={formSections}
          onSubmit={handleSubmit}
          onCancel={() => setIsDrawerOpen(false)}
          isSubmitting={isSubmitting}
          submitLabel="Create Ledger"
        />
      </EntityDrawer>

      <ConfirmDialog
        isOpen={Boolean(deleteTarget)}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
        title={`Delete Ledger "${deleteTarget?.name || ""}"`}
        description="Deleting a ledger that already has posted vouchers will fail or affect reports. Are you sure?"
        confirmText="Delete Ledger"
        variant="danger"
        isLoading={isDeleting}
      />
    </div>
  );
}
