"use client";

import React, { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import {
  CreditCard,
  Plus,
  RefreshCw,
  Search,
  Eye,
  Edit,
  Truck,
  Layers,
  Wallet,
  CheckCircle2,
  X,
  Upload,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { KpiCard } from "@/components/ui/kpi-card";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { toast } from "@/lib/toast";

interface PrimaryGroupOption {
  id: number;
  name: string;
  code: string;
  nature: string;
}

interface GroupInPrimaryOption {
  id: number;
  primary_group_id: number;
  primary_group_name?: string;
  name: string;
  code: string;
}

interface SubgroupOption {
  id: number;
  group_id: number;
  group_name?: string;
  name: string;
  code: string;
}

interface CompanyVehicleOption {
  id: number;
  vehicle_number: string;
  vehicle_type?: string;
}

interface VehicleFastagLedgerItem {
  id: number;
  name: string;
  code: string;
  ledger_type: string;
  source_type: "DEFAULT" | "MANUAL";
  company_vehicle_id?: number | null;
  vehicle_number?: string | null;
  vehicle_type?: string | null;
  primary_group_id?: number | null;
  primary_group_code: string;
  primary_group_name: string;
  group_id?: number | null;
  group_code: string;
  group_name: string;
  subgroup_id?: number | null;
  subgroup_code: string;
  subgroup_name: string;
  opening_balance: string | number;
  opening_balance_type: "DR" | "CR";
  total_debit: string | number;
  total_credit: string | number;
  current_balance: string | number;
  balance_type: "DR" | "CR" | "NIL";
  is_active: boolean;
  transaction_count: number;
  last_transaction_date?: string | null;
}

interface LedgerStatementTx {
  id: number | string;
  entry_date: string;
  voucher_number: string;
  voucher_type: string;
  reference_number?: string;
  particulars: string;
  debit_amount: string | number;
  credit_amount: string | number;
  running_balance: string | number;
  balance_type: string;
}

interface LedgerStatementResponse {
  party: {
    id: number;
    name: string;
    code?: string;
    vehicle_number?: string;
    primary_group_name?: string;
    group_name?: string;
    subgroup_name?: string;
  };
  opening_balance: string | number;
  opening_balance_type: string;
  total_debit: string | number;
  total_credit: string | number;
  closing_balance: string | number;
  closing_balance_type: string;
  transactions: LedgerStatementTx[];
}

export default function FastagLedgerPage() {
  const router = useRouter();
  const [ledgers, setLedgers] = useState<VehicleFastagLedgerItem[]>([]);
  const [primaryGroups, setPrimaryGroups] = useState<PrimaryGroupOption[]>([]);
  const [groups, setGroups] = useState<GroupInPrimaryOption[]>([]);
  const [subgroups, setSubgroups] = useState<SubgroupOption[]>([]);
  const [companyVehicles, setCompanyVehicles] = useState<CompanyVehicleOption[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Filters
  const [searchQuery, setSearchQuery] = useState("");
  const [sourceFilter, setSourceFilter] = useState<"ALL" | "DEFAULT" | "MANUAL">("ALL");

  // Create / Edit Drawer state
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<VehicleFastagLedgerItem | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Minimum fields matching default FASTag ledger creation + Misc hierarchy
  const [formName, setFormName] = useState("");
  const [formCode, setFormCode] = useState("");
  const [formPrimaryGroupId, setFormPrimaryGroupId] = useState<string>("");
  const [formGroupId, setFormGroupId] = useState<string>("");
  const [formSubgroupId, setFormSubgroupId] = useState<string>("");
  const [formVehicleId, setFormVehicleId] = useState<string>("");
  const [formOpeningBalance, setFormOpeningBalance] = useState("0.00");
  const [formOpeningType, setFormOpeningType] = useState<"DR" | "CR">("DR");

  // Statement Drawer state
  const [statementTarget, setStatementTarget] = useState<VehicleFastagLedgerItem | null>(null);
  const [statementData, setStatementData] = useState<LedgerStatementResponse | null>(null);
  const [isLoadingStatement, setIsLoadingStatement] = useState(false);

  const loadData = async (silent = false) => {
    try {
      if (!silent) setIsLoading(true);
      else setIsRefreshing(true);

      const [ledgerRes, pgRes, grpRes, subRes, vehRes] = await Promise.all([
        apiClient<VehicleFastagLedgerItem[]>("/api/v1/accounts/fastag-ledgers"),
        apiClient<PrimaryGroupOption[]>("/api/v1/misc/primary-groups").catch(() => []),
        apiClient<GroupInPrimaryOption[]>("/api/v1/misc/groups-in-primary").catch(() => []),
        apiClient<SubgroupOption[]>("/api/v1/misc/subgroups").catch(() => []),
        apiClient<CompanyVehicleOption[]>("/api/v1/transport/company-vehicles").catch(() => []),
      ]);

      setLedgers(Array.isArray(ledgerRes) ? ledgerRes : []);
      setPrimaryGroups(Array.isArray(pgRes) ? pgRes : []);
      setGroups(Array.isArray(grpRes) ? grpRes : []);
      setSubgroups(Array.isArray(subRes) ? subRes : []);
      setCompanyVehicles(Array.isArray(vehRes) ? vehRes : []);
    } catch (err: any) {
      toast.error(err.message || "Failed to load FASTag ledgers.");
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const defaultHierarchyIds = useMemo(() => {
    const defPg =
      primaryGroups.find((p) => p.code === "ASSET") ||
      primaryGroups.find((p) => p.name.toLowerCase() === "assets") ||
      primaryGroups[0];
    const defGrp =
      groups.find((g) => g.code === "CA") ||
      groups.find((g) => g.name.toLowerCase().includes("current asset")) ||
      groups.find((g) => defPg && g.primary_group_id === defPg.id) ||
      groups[0];
    const resolvedPgId = defGrp ? String(defGrp.primary_group_id) : defPg ? String(defPg.id) : "";
    const defSub =
      subgroups.find((s) => s.code === "CA_FASTAG_WALLET") ||
      subgroups.find((s) => defGrp && s.group_id === defGrp.id && s.name.toLowerCase().includes("fastag")) ||
      subgroups.find((s) => defGrp && s.group_id === defGrp.id);
    return {
      primaryGroupId: resolvedPgId,
      groupId: defGrp ? String(defGrp.id) : "",
      subgroupId: defSub ? String(defSub.id) : "",
    };
  }, [primaryGroups, groups, subgroups]);

  const filteredGroups = useMemo(() => {
    if (!formPrimaryGroupId) return groups;
    return groups.filter((g) => String(g.primary_group_id) === String(formPrimaryGroupId));
  }, [groups, formPrimaryGroupId]);

  const filteredSubgroups = useMemo(() => {
    if (!formGroupId) return subgroups;
    return subgroups.filter((s) => String(s.group_id) === String(formGroupId));
  }, [subgroups, formGroupId]);

  const openCreateDrawer = () => {
    setEditingItem(null);
    setFormName("");
    setFormCode("");
    setFormPrimaryGroupId(defaultHierarchyIds.primaryGroupId);
    setFormGroupId(defaultHierarchyIds.groupId);
    setFormSubgroupId(defaultHierarchyIds.subgroupId);
    setFormVehicleId("");
    setFormOpeningBalance("0.00");
    setFormOpeningType("DR");
    setIsDrawerOpen(true);
  };

  const openEditDrawer = (item: VehicleFastagLedgerItem) => {
    setEditingItem(item);
    setFormName(item.name);
    setFormCode(item.code);
    setFormPrimaryGroupId(item.primary_group_id ? String(item.primary_group_id) : defaultHierarchyIds.primaryGroupId);
    setFormGroupId(item.group_id ? String(item.group_id) : defaultHierarchyIds.groupId);
    setFormSubgroupId(item.subgroup_id ? String(item.subgroup_id) : defaultHierarchyIds.subgroupId);
    setFormVehicleId(item.company_vehicle_id ? String(item.company_vehicle_id) : "");
    setFormOpeningBalance(String(item.opening_balance ?? "0.00"));
    setFormOpeningType((item.opening_balance_type as "DR" | "CR") || "DR");
    setIsDrawerOpen(true);
  };

  const handlePrimaryGroupChange = (newPgId: string) => {
    setFormPrimaryGroupId(newPgId);
    const matchingGroups = groups.filter((g) => String(g.primary_group_id) === newPgId);
    const preferredGrp =
      matchingGroups.find((g) => g.code === "CA") || matchingGroups[0];
    const nextGrpId = preferredGrp ? String(preferredGrp.id) : "";
    setFormGroupId(nextGrpId);
    const matchingSubs = subgroups.filter((s) => String(s.group_id) === nextGrpId);
    const preferredSub =
      matchingSubs.find((s) => s.code === "CA_FASTAG_WALLET") || matchingSubs[0];
    setFormSubgroupId(preferredSub ? String(preferredSub.id) : "");
  };

  const handleGroupChange = (newGrpId: string) => {
    setFormGroupId(newGrpId);
    const matchingSubs = subgroups.filter((s) => String(s.group_id) === newGrpId);
    const preferredSub =
      matchingSubs.find((s) => s.code === "CA_FASTAG_WALLET") || matchingSubs[0];
    setFormSubgroupId(preferredSub ? String(preferredSub.id) : "");
  };

  const handleSaveLedger = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanName = formName.trim();
    if (!cleanName) {
      toast.warning("Please enter the FASTag ledger name.");
      return;
    }

    setIsSubmitting(true);
    try {
      const payload = {
        name: cleanName,
        code: formCode.trim() || undefined,
        group_id: formGroupId ? Number(formGroupId) : undefined,
        subgroup_id: formSubgroupId ? Number(formSubgroupId) : undefined,
        company_vehicle_id: !editingItem && formVehicleId ? Number(formVehicleId) : undefined,
        opening_balance: parseFloat(formOpeningBalance) || 0,
        opening_balance_type: formOpeningType,
      };

      if (editingItem) {
        await apiClient(`/api/v1/accounts/fastag-ledgers/${editingItem.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success(`FASTag ledger '${cleanName}' updated successfully.`);
      } else {
        await apiClient("/api/v1/accounts/fastag-ledgers", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success(`FASTag ledger '${cleanName}' created successfully.`);
      }
      setIsDrawerOpen(false);
      await loadData(true);
    } catch (err: any) {
      toast.error(err.message || "Failed to save FASTag ledger.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleOpenStatement = async (item: VehicleFastagLedgerItem) => {
    setStatementTarget(item);
    setStatementData(null);
    setIsLoadingStatement(true);
    try {
      const res = await apiClient<LedgerStatementResponse>(`/api/v1/accounts/fastag-ledgers/${item.id}`);
      setStatementData(res);
    } catch (err: any) {
      toast.error(err.message || "Failed to load FASTag ledger statement.");
    } finally {
      setIsLoadingStatement(false);
    }
  };

  const filteredLedgers = useMemo(() => {
    return ledgers.filter((item) => {
      if (sourceFilter !== "ALL" && item.source_type !== sourceFilter) return false;
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const hit =
          item.name.toLowerCase().trim().startsWith((q).trim()) ||
          item.code.toLowerCase().trim().startsWith((q).trim()) ||
          (item.vehicle_number || "").toLowerCase().trim().startsWith((q).trim()) ||
          item.group_name.toLowerCase().trim().startsWith((q).trim()) ||
          item.subgroup_name.toLowerCase().trim().startsWith((q).trim());
        if (!hit) return false;
      }
      return true;
    });
  }, [ledgers, searchQuery, sourceFilter]);

  const stats = useMemo(() => {
    const defaultCount = ledgers.filter((l) => l.source_type === "DEFAULT").length;
    const manualCount = ledgers.filter((l) => l.source_type === "MANUAL").length;
    const netWallet = ledgers.reduce((sum, l) => {
      const bal = Number(l.current_balance || 0);
      return sum + (l.balance_type === "CR" ? -bal : bal);
    }, 0);
    return { total: ledgers.length, defaultCount, manualCount, netWallet };
  }, [ledgers]);

  const unlinkedVehicles = useMemo(() => {
    const linkedIds = new Set(ledgers.map((l) => l.company_vehicle_id).filter(Boolean));
    return companyVehicles.filter((v) => !linkedIds.has(v.id));
  }, [companyVehicles, ledgers]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Fastag Ledger"
        description="Vehicle FASTag toll wallet ledgers (auto-created for every Company Vehicle as 'Fastag {Vehicle No.}') and manual FASTag ledgers mapped to Indian Accounting Misc hierarchy."
        primaryAction={{
          label: "Add Manual Fastag Ledger",
          icon: <Plus className="w-4 h-4" />,
          onClick: openCreateDrawer,
        }}
        secondaryActions={[
          {
            label: "Import FASTag Statement",
            icon: <Upload className="w-4 h-4" />,
            onClick: () => router.push("/fleet/fastag-import"),
          },
          {
            label: isRefreshing ? "Syncing..." : "Sync Vehicle Ledgers",
            icon: <RefreshCw className={cn("w-4 h-4", isRefreshing && "animate-spin")} />,
            onClick: () => loadData(true),
          },
        ]}
      />

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="Total FASTag Ledgers"
          value={stats.total}
          subtext="Vehicle Fastag Ledger Type"
          icon={<CreditCard className="w-5 h-5 text-indigo-600" />}
        />
        <KpiCard
          title="Default Vehicle Ledgers"
          value={stats.defaultCount}
          subtext="Auto-created per Company Vehicle"
          icon={<Truck className="w-5 h-5 text-blue-600" />}
        />
        <KpiCard
          title="Manual FASTag Ledgers"
          value={stats.manualCount}
          subtext="Custom / Parent FASTag Wallets"
          icon={<Wallet className="w-5 h-5 text-emerald-600" />}
        />
        <KpiCard
          title="Net Wallet Balance"
          value={formatCurrency(Math.abs(stats.netWallet))}
          subtext={stats.netWallet >= 0 ? "Asset Balance (Dr)" : "Overdrawn (Cr)"}
          icon={<Layers className="w-5 h-5 text-amber-600" />}
        />
      </div>

      {/* Filters & Hierarchy Pill */}
      <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-3 shadow-2xs">
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative w-full sm:w-72">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search Fastag ledger, vehicle no., code..."
              className="w-full h-9 pl-9 pr-8 text-xs rounded-xl border border-slate-200 dark:border-[#303036] bg-slate-50 dark:bg-[#101013] text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="flex items-center rounded-xl bg-slate-100 dark:bg-[#101013] p-0.5 text-xs">
            {(
              [
                { id: "ALL", label: `All (${ledgers.length})` },
                { id: "DEFAULT", label: `Default Vehicle (${stats.defaultCount})` },
                { id: "MANUAL", label: `Manual (${stats.manualCount})` },
              ] as const
            ).map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setSourceFilter(tab.id)}
                className={cn(
                  "px-3 py-1.5 rounded-lg font-semibold transition-all whitespace-nowrap",
                  sourceFilter === tab.id
                    ? "bg-white dark:bg-[#1E1F26] text-indigo-600 dark:text-indigo-400 shadow-2xs"
                    : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                )}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        <div className="text-[11px] text-slate-600 dark:text-slate-300 bg-slate-50 dark:bg-[#101013] border border-slate-200/80 dark:border-[#303036] rounded-xl px-3 py-1.5 font-medium whitespace-nowrap">
          Default Misc Hierarchy: <span className="font-bold">Assets → Current Assets → Vehicle FASTag Wallets</span>
        </div>
      </div>

      {/* Table */}
      <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200/90 dark:border-[#303036] overflow-hidden shadow-2xs">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 dark:bg-[#101013] border-b border-slate-200/90 dark:border-[#303036] text-[11px] font-semibold uppercase tracking-wider text-slate-600 dark:text-slate-300">
                <th className="py-3 px-4">FASTag Ledger Name</th>
                <th className="py-3 px-4">Code &amp; Source</th>
                <th className="py-3 px-4">Indian Accounts Hierarchy (Misc)</th>
                <th className="py-3 px-4 text-right">Opening Bal</th>
                <th className="py-3 px-4 text-right">Recharges (Dr)</th>
                <th className="py-3 px-4 text-right">Tolls Used (Cr)</th>
                <th className="py-3 px-4 text-right">Current Balance</th>
                <th className="py-3 px-4 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-[#303036]/70">
              {isLoading ? (
                <tr>
                  <td colSpan={8} className="py-12 text-center text-slate-500">
                    Loading Vehicle FASTag ledgers...
                  </td>
                </tr>
              ) : filteredLedgers.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-12 text-center text-slate-500">
                    <CreditCard className="w-8 h-8 mx-auto text-slate-300 mb-2" />
                    <p className="font-semibold text-sm text-slate-800 dark:text-slate-200">
                      No FASTag Ledgers Found
                    </p>
                    <p className="text-xs mt-1">
                      Register a Company Vehicle or click &ldquo;Add Manual Fastag Ledger&rdquo; to create one.
                    </p>
                  </td>
                </tr>
              ) : (
                filteredLedgers.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/30 transition-colors">
                    <td className="py-3.5 px-4">
                      <div className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                        <span>{item.name}</span>
                        {!item.is_active && (
                          <Badge variant="danger" className="text-[10px]">Inactive</Badge>
                        )}
                      </div>
                      {item.vehicle_number && (
                        <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 flex items-center gap-1.5">
                          <Truck className="w-3 h-3 text-blue-500" />
                          <span className="font-mono">{item.vehicle_number}</span>
                          {item.vehicle_type && <span>• {item.vehicle_type}</span>}
                        </div>
                      )}
                    </td>
                    <td className="py-3.5 px-4">
                      <div className="font-mono text-xs text-slate-700 dark:text-slate-300">{item.code}</div>
                      <div className="mt-1">
                        <Badge
                          variant={item.source_type === "DEFAULT" ? "primary" : "success"}
                          className="text-[10px] px-1.5 py-0"
                        >
                          {item.source_type === "DEFAULT" ? "Default Vehicle" : "Manual"}
                        </Badge>
                      </div>
                    </td>
                    <td className="py-3.5 px-4">
                      <div className="font-semibold text-slate-800 dark:text-slate-200">
                        {item.subgroup_name}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400">
                        {item.primary_group_name} → {item.group_name}
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono text-slate-700 dark:text-slate-300">
                      {formatCurrency(item.opening_balance)}{" "}
                      <span className="text-[10px] text-slate-400">{item.opening_balance_type}</span>
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono font-medium text-emerald-700 dark:text-emerald-400">
                      {formatCurrency(item.total_debit)}
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono font-medium text-rose-700 dark:text-rose-400">
                      {formatCurrency(item.total_credit)}
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono font-bold text-slate-900 dark:text-white">
                      {formatCurrency(item.current_balance)}{" "}
                      <span className="text-[10px] font-semibold text-indigo-600 dark:text-indigo-400">
                        {item.balance_type}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-center whitespace-nowrap">
                      <div className="inline-flex items-center gap-1.5">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleOpenStatement(item)}
                          className="h-7 px-2.5 text-xs gap-1"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          Ledger
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => openEditDrawer(item)}
                          className="h-7 px-2.5 text-xs gap-1"
                        >
                          <Edit className="w-3.5 h-3.5" />
                          Edit
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add / Edit Manual FASTag Ledger Drawer */}
      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
        title={editingItem ? `Edit Fastag Ledger (${editingItem.name})` : "Add Manual Fastag Ledger"}
        description="Create or update a Vehicle FASTag Ledger with minimum default details mapped to Misc Primary Group, Group in Primary, and Subgroup in Group."
        width="lg"
      >
        <form onSubmit={handleSaveLedger} className="space-y-5">
          <div className="bg-white dark:bg-[#12131A] p-5 rounded-2xl border border-slate-200/90 dark:border-[#22232E] space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Fastag Ledger Name <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  required
                  value={formName}
                  onChange={(e) => setFormName(e.target.value)}
                  placeholder="e.g. Fastag MH12AB1234 or IDFC FASTag"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Ledger Code (Auto if blank)
                </label>
                <input
                  type="text"
                  value={formCode}
                  onChange={(e) => setFormCode(e.target.value.toUpperCase())}
                  placeholder="Auto-generated e.g. FTAG_0001"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600"
                />
              </div>
            </div>

            {!editingItem && unlinkedVehicles.length > 0 && (
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Link Company Vehicle (Optional)
                </label>
                <select
                  value={formVehicleId}
                  onChange={(e) => {
                    const vid = e.target.value;
                    setFormVehicleId(vid);
                    const v = unlinkedVehicles.find((item) => String(item.id) === vid);
                    if (v && !formName.trim()) {
                      setFormName(`Fastag ${v.vehicle_number}`);
                    }
                  }}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white"
                >
                  <option value="">Standalone Manual FASTag Ledger (No vehicle link)</option>
                  {unlinkedVehicles.map((v) => (
                    <option key={v.id} value={String(v.id)}>
                      {v.vehicle_number} {v.vehicle_type ? `(${v.vehicle_type})` : ""}
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>

          {/* Misc 3-Tier Indian Accounting Hierarchy */}
          <div className="bg-white dark:bg-[#12131A] p-5 rounded-2xl border border-slate-200/90 dark:border-[#22232E] space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-[#22232E] pb-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-200">
                Indian Accounting Hierarchy (From Misc Masters)
              </h4>
              <Badge variant="neutral" className="text-[10px]">
                Type: Vehicle Fastag Ledger
              </Badge>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 dark:text-slate-300 mb-1">
                  Primary Group
                </label>
                <select
                  value={formPrimaryGroupId}
                  onChange={(e) => handlePrimaryGroupChange(e.target.value)}
                  className="w-full h-10 px-3 text-xs rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white"
                >
                  {primaryGroups.map((pg) => (
                    <option key={pg.id} value={String(pg.id)}>
                      {pg.name} ({pg.nature})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-[11px] font-semibold text-slate-600 dark:text-slate-300 mb-1">
                  Group in Primary
                </label>
                <select
                  value={formGroupId}
                  onChange={(e) => handleGroupChange(e.target.value)}
                  className="w-full h-10 px-3 text-xs rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white"
                >
                  {filteredGroups.map((g) => (
                    <option key={g.id} value={String(g.id)}>
                      {g.name} ({g.code})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-[11px] font-semibold text-slate-600 dark:text-slate-300 mb-1">
                  Subgroup in Group
                </label>
                <select
                  value={formSubgroupId}
                  onChange={(e) => setFormSubgroupId(e.target.value)}
                  className="w-full h-10 px-3 text-xs rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white"
                >
                  <option value="">Default / First Subgroup</option>
                  {filteredSubgroups.map((sg) => (
                    <option key={sg.id} value={String(sg.id)}>
                      {sg.name} ({sg.code})
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Opening Balance */}
          <div className="bg-white dark:bg-[#12131A] p-5 rounded-2xl border border-slate-200/90 dark:border-[#22232E] grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Opening Balance (₹)
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                value={formOpeningBalance}
                onChange={(e) => setFormOpeningBalance(e.target.value)}
                className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Opening Balance Type
              </label>
              <select
                value={formOpeningType}
                onChange={(e) => setFormOpeningType(e.target.value as "DR" | "CR")}
                className="w-full h-10 px-3.5 text-xs sm:text-sm rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white"
              >
                <option value="DR">DR (Debit / Wallet Asset Balance)</option>
                <option value="CR">CR (Credit / Payable Balance)</option>
              </select>
            </div>
          </div>

          <div className="flex items-center justify-end gap-2.5 pt-4 border-t border-slate-200/90 dark:border-[#22232E]">
            <Button type="button" variant="outline" size="sm" onClick={() => setIsDrawerOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" variant="primary" size="sm" isLoading={isSubmitting}>
              {editingItem ? "Update Fastag Ledger" : "Create Fastag Ledger"}
            </Button>
          </div>
        </form>
      </EntityDrawer>

      {/* Ledger Statement Drawer */}
      <EntityDrawer
        isOpen={!!statementTarget}
        onClose={() => {
          setStatementTarget(null);
          setStatementData(null);
        }}
        title={`FASTag Ledger Statement: ${statementTarget?.name || ""}`}
        description={
          statementTarget
            ? `${statementTarget.primary_group_name} → ${statementTarget.group_name} → ${statementTarget.subgroup_name}`
            : ""
        }
        width="xl"
      >
        {isLoadingStatement ? (
          <div className="py-12 text-center text-xs text-slate-500">Loading ledger entries...</div>
        ) : statementData ? (
          <div className="space-y-5">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-white dark:bg-[#12131A] p-4 rounded-2xl border border-slate-200/90 dark:border-[#22232E] text-xs">
              <div>
                <span className="text-slate-500 block text-[11px]">Opening Balance</span>
                <strong className="font-mono text-slate-900 dark:text-white">
                  {formatCurrency(statementData.opening_balance)} {statementData.opening_balance_type}
                </strong>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Total Recharges (Dr)</span>
                <strong className="font-mono text-emerald-700 dark:text-emerald-400">
                  {formatCurrency(statementData.total_debit)}
                </strong>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Total Tolls (Cr)</span>
                <strong className="font-mono text-rose-700 dark:text-rose-400">
                  {formatCurrency(statementData.total_credit)}
                </strong>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Closing Balance</span>
                <strong className="font-mono text-indigo-700 dark:text-indigo-400">
                  {formatCurrency(statementData.closing_balance)} {statementData.closing_balance_type}
                </strong>
              </div>
            </div>

            <div className="bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-[#22232E] overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="bg-slate-50 dark:bg-[#17171B] border-b border-slate-200/90 dark:border-[#22232E] text-[11px] font-semibold uppercase text-slate-500">
                    <th className="py-2.5 px-3">Date</th>
                    <th className="py-2.5 px-3">Voucher</th>
                    <th className="py-2.5 px-3">Particulars</th>
                    <th className="py-2.5 px-3 text-right">Debit (₹)</th>
                    <th className="py-2.5 px-3 text-right">Credit (₹)</th>
                    <th className="py-2.5 px-3 text-right">Balance</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-[#22232E]">
                  {statementData.transactions.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="py-8 text-center text-slate-500">
                        <CheckCircle2 className="w-6 h-6 mx-auto text-slate-300 mb-1" />
                        No double-entry transactions posted to this FASTag ledger yet.
                      </td>
                    </tr>
                  ) : (
                    statementData.transactions.map((tx) => (
                      <tr key={tx.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/30">
                        <td className="py-2.5 px-3 whitespace-nowrap">{formatDate(tx.entry_date)}</td>
                        <td className="py-2.5 px-3 font-mono font-semibold whitespace-nowrap">{tx.voucher_number}</td>
                        <td className="py-2.5 px-3 text-slate-700 dark:text-slate-300">{tx.particulars}</td>
                        <td className="py-2.5 px-3 text-right font-mono text-emerald-700 dark:text-emerald-400">
                          {Number(tx.debit_amount) > 0 ? formatCurrency(tx.debit_amount) : "-"}
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono text-rose-700 dark:text-rose-400">
                          {Number(tx.credit_amount) > 0 ? formatCurrency(tx.credit_amount) : "-"}
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono font-bold whitespace-nowrap">
                          {formatCurrency(tx.running_balance)} {tx.balance_type}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        ) : null}
      </EntityDrawer>
    </div>
  );
}
