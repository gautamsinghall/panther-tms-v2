"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  Plus,
  Truck,
  Eye,
  Pencil,
  CheckCircle2,
  XCircle,
  Fuel,
  Banknote,
  Scale,
  Receipt,
  AlertTriangle,
  TrendingUp,
  Printer,
} from "lucide-react";
import { OwnTruckChallanViewModal } from "@/components/modals/own-truck-challan-view-modal";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { Button } from "@/components/ui/button";
import { RowAction } from "@/types/table";
import {
  TableToolbar,
  StatusTabs,
  TableShell,
  IdentityCell,
  RouteCell,
  VehiclePlate as PtVehiclePlate,
  MoneyCell,
  StatusNextCell,
  SectionBar,
  PtColumnDef,
  StatusTabItem,
  resolveStatusTone,
} from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";
import { apiClient } from "@/lib/api-client";
import { useActiveFinancialYear } from "@/lib/auth";
import { confirmModal, toast } from "@/lib/toast";

interface OTCRecord {
  id: number;
  otc_number: string;
  otc_date: string;
  financial_year?: string;
  lr_id?: number | null;
  lr_number?: string | null;
  job_id?: number | null;
  company_vehicle_id: number;
  vehicle_number: string;
  driver_id: number;
  driver_name?: string | null;
  driver_phone?: string | null;
  from_location: string;
  to_location: string;
  opening_odometer_km?: number | null;
  closing_odometer_km?: number | null;
  estimated_km?: number | null;
  market_hire_benchmark: number;
  benchmark_notes?: string | null;
  status: string;
  remarks?: string | null;
  total_advances_paid: number;
  total_trip_expenses: number;
  driver_paid_expenses: number;
  company_paid_expenses: number;
  driver_settlement_amount: number;
  driver_outstanding_balance: number;
  lr_freight_revenue: number;
  estimated_own_profit: number;
  benchmark_profit: number;
  own_vs_market_variance: number;
  is_lr_billed: boolean;
  has_settled_driver: boolean;
  closure_blockers: string[];
}

export default function OwnTruckChallanPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [activeFy] = useActiveFinancialYear();

  const [challans, setChallans] = useState<OTCRecord[]>([]);
  const [lrs, setLrs] = useState<any[]>([]);
  const [companyVehicles, setCompanyVehicles] = useState<any[]>([]);
  const [drivers, setDrivers] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingOtc, setEditingOtc] = useState<OTCRecord | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [viewingOtc, setViewingOtc] = useState<OTCRecord | null>(null);
  const [printingOtc, setPrintingOtc] = useState<OTCRecord | null>(null);
  const [closingTarget, setClosingTarget] = useState<OTCRecord | null>(null);
  const [closingOdo, setClosingOdo] = useState("");
  const [closureRemarks, setClosureRemarks] = useState("");
  const [allowUnbilledClose, setAllowUnbilledClose] = useState(false);

  // Form fields
  const [otcDate, setOtcDate] = useState(() => new Date().toISOString().split("T")[0]);
  const [lrId, setLrId] = useState("");
  const [companyVehicleId, setCompanyVehicleId] = useState("");
  const [driverId, setDriverId] = useState("");
  const [fromLocation, setFromLocation] = useState("");
  const [toLocation, setToLocation] = useState("");
  const [openingOdoKm, setOpeningOdoKm] = useState("");
  const [estimatedKm, setEstimatedKm] = useState("");
  const [marketHireBenchmark, setMarketHireBenchmark] = useState("");
  const [benchmarkNotes, setBenchmarkNotes] = useState("");
  const [remarks, setRemarks] = useState("");

  const [mastersLoaded, setMastersLoaded] = useState(false);

  const loadData = useCallback(async () => {
    setIsLoading(true);
    try {
      const qs = new URLSearchParams();
      if (activeFy) qs.set("financial_year", activeFy);

      const otcRes = await apiClient<OTCRecord[]>(`/api/v1/transport/own-truck-challans?${qs.toString()}`);
      setChallans(Array.isArray(otcRes) ? otcRes : []);
    } catch (err: any) {
      toast.error(err.message || "Failed to load Own Truck Challans.");
    } finally {
      setIsLoading(false);
    }
  }, [activeFy]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Lazy-load LR/vehicle/driver dropdown masters only when drawer opens or ?lr_id= deep-link is active
  useEffect(() => {
    const needsMasters = isFormOpen || Boolean(searchParams.get("lr_id"));
    if (!needsMasters || mastersLoaded) return;
    setMastersLoaded(true);
    Promise.all([
      apiClient<any[]>("/api/v1/transport/lrs?limit=200").catch(() => []),
      apiClient<any[]>("/api/v1/transport/company-vehicles").catch(() => []),
      apiClient<any[]>("/api/v1/transport/drivers").catch(() => []),
    ]).then(([lrRes, cvRes, drvRes]) => {
      setLrs(Array.isArray(lrRes) ? lrRes : []);
      setCompanyVehicles(Array.isArray(cvRes) ? cvRes : []);
      setDrivers(Array.isArray(drvRes) ? drvRes : []);
    });
  }, [isFormOpen, searchParams, mastersLoaded]);

  const applyLrSelection = useCallback(
    (selectedLrId: string, lrList = lrs, cvList = companyVehicles, drvList = drivers) => {
      setLrId(selectedLrId);
      if (!selectedLrId) return;
      const lr = lrList.find((x) => String(x.id) === String(selectedLrId));
      if (!lr) return;

      if (lr.origin_city) setFromLocation(lr.origin_city);
      if (lr.destination_city) setToLocation(lr.destination_city);

      if (lr.company_vehicle_id) {
        setCompanyVehicleId(String(lr.company_vehicle_id));
      } else if (lr.vehicle_number) {
        const cvMatch = cvList.find(
          (v) => (v.vehicle_number || "").toUpperCase() === String(lr.vehicle_number).toUpperCase()
        );
        if (cvMatch) {
          setCompanyVehicleId(String(cvMatch.id));
          if (cvMatch.default_driver_id && !lr.driver_id) {
            setDriverId(String(cvMatch.default_driver_id));
          }
        }
      }

      if (lr.driver_id) {
        setDriverId(String(lr.driver_id));
      } else if (lr.driver_name) {
        const drvMatch = drvList.find(
          (d) => (d.name || "").trim().toLowerCase() === String(lr.driver_name).trim().toLowerCase()
        );
        if (drvMatch) setDriverId(String(drvMatch.id));
      }
    },
    [lrs, companyVehicles, drivers]
  );

  // Auto-open if ?lr_id= is provided from LR Booking
  useEffect(() => {
    const prefillLrId = searchParams.get("lr_id");
    if (!prefillLrId || lrs.length === 0) return;
    const existingOtc = challans.find((c) => String(c.lr_id) === prefillLrId && c.status !== "CANCELLED");
    if (existingOtc) {
      setViewingOtc(existingOtc);
      return;
    }
    resetForm();
    applyLrSelection(prefillLrId, lrs, companyVehicles, drivers);
    setIsFormOpen(true);
  }, [searchParams, lrs, companyVehicles, drivers, challans, applyLrSelection]);

  const resetForm = () => {
    setEditingOtc(null);
    setOtcDate(new Date().toISOString().split("T")[0]);
    setLrId("");
    setCompanyVehicleId("");
    setDriverId("");
    setFromLocation("");
    setToLocation("");
    setOpeningOdoKm("");
    setEstimatedKm("");
    setMarketHireBenchmark("");
    setBenchmarkNotes("");
    setRemarks("");
  };

  const openEdit = (row: OTCRecord) => {
    setEditingOtc(row);
    setOtcDate(row.otc_date || new Date().toISOString().split("T")[0]);
    setLrId(row.lr_id ? String(row.lr_id) : "");
    setCompanyVehicleId(String(row.company_vehicle_id));
    setDriverId(String(row.driver_id));
    setFromLocation(row.from_location || "");
    setToLocation(row.to_location || "");
    setOpeningOdoKm(row.opening_odometer_km != null ? String(row.opening_odometer_km) : "");
    setEstimatedKm(row.estimated_km != null ? String(row.estimated_km) : "");
    setMarketHireBenchmark(row.market_hire_benchmark ? String(row.market_hire_benchmark) : "");
    setBenchmarkNotes(row.benchmark_notes || "");
    setRemarks(row.remarks || "");
    setIsFormOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!companyVehicleId || !driverId || !fromLocation.trim() || !toLocation.trim()) {
      toast.warning("Company vehicle, assigned driver, origin, and destination are required.");
      return;
    }
    setIsSubmitting(true);
    try {
      const selectedCv = companyVehicles.find((cv) => String(cv.id) === String(companyVehicleId));
      const payload = {
        otc_date: otcDate,
        lr_id: lrId ? parseInt(lrId, 10) : null,
        company_vehicle_id: parseInt(companyVehicleId, 10),
        vehicle_number: selectedCv?.vehicle_number || editingOtc?.vehicle_number || "",
        driver_id: parseInt(driverId, 10),
        from_location: fromLocation.trim(),
        to_location: toLocation.trim(),
        opening_odometer_km: openingOdoKm ? parseInt(openingOdoKm, 10) : null,
        market_hire_benchmark: parseFloat(marketHireBenchmark || "0") || 0,
        benchmark_notes: benchmarkNotes.trim() || null,
        remarks: remarks.trim() || null,
      };
      if (editingOtc) {
        await apiClient.put(`/api/v1/transport/own-truck-challans/${editingOtc.id}`, payload);
        toast.success(`OTC ${editingOtc.otc_number} updated.`);
      } else {
        const created = await apiClient.post<OTCRecord>("/api/v1/transport/own-truck-challans", payload);
        toast.success(`Own Truck Challan ${created.otc_number} created (Benchmark saved for comparison only).`);
      }
      setIsFormOpen(false);
      resetForm();
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to save Own Truck Challan.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleConfirmClose = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!closingTarget) return;
    setIsSubmitting(true);
    try {
      const res = await apiClient.post<OTCRecord>(
        `/api/v1/transport/own-truck-challans/${closingTarget.id}/close`,
        {
          closing_odometer_km: closingOdo ? parseFloat(closingOdo) : null,
          closure_remarks: closureRemarks.trim() || null,
          allow_unbilled: allowUnbilledClose,
        }
      );
      toast.success(`OTC ${res.otc_number} & linked LR closed successfully.`);
      setClosingTarget(null);
      setClosingOdo("");
      setClosureRemarks("");
      setAllowUnbilledClose(false);
      if (viewingOtc?.id === res.id) setViewingOtc(res);
      await loadData();
    } catch (err: any) {
      toast.error(err.message || "Closure validation failed.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const otcTabCounts = useMemo(() => {
    const map: Record<string, number> = { ALL: challans.length };
    for (const c of challans) {
      const st = String(c.status || "").toUpperCase();
      map[st] = (map[st] || 0) + 1;
    }
    return map;
  }, [challans]);

  const filtered = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return challans.filter((c) => {
      if (statusFilter !== "ALL" && String(c.status || "").toUpperCase() !== statusFilter) {
        return false;
      }
      if (!q) return true;
      return (
        c.otc_number.toLowerCase().includes(q) ||
        (c.lr_number || "").toLowerCase().includes(q) ||
        c.vehicle_number.toLowerCase().includes(q) ||
        (c.driver_name || "").toLowerCase().includes(q) ||
        c.from_location.toLowerCase().includes(q) ||
        c.to_location.toLowerCase().includes(q)
      );
    });
  }, [challans, searchQuery, statusFilter]);

  const filteredTotals = useMemo(() => {
    return filtered.reduce(
      (acc, r) => ({
        expenses: acc.expenses + (Number(r.total_trip_expenses) || 0),
        advances: acc.advances + (Number(r.total_advances_paid) || 0),
        variance: acc.variance + (Number(r.own_vs_market_variance) || 0),
      }),
      { expenses: 0, advances: 0, variance: 0 }
    );
  }, [filtered]);

  const otcTabs: StatusTabItem[] = [
    { value: "ALL", label: "All OTC Trips", count: otcTabCounts.ALL || 0, tone: "grey" },
    { value: "CREATED", label: "Created", count: otcTabCounts.CREATED || 0, tone: "amber" },
    { value: "IN_TRANSIT", label: "In Transit", count: otcTabCounts.IN_TRANSIT || 0, tone: "violet" },
    { value: "POD_RECEIVED", label: "Arrived / POD", count: otcTabCounts.POD_RECEIVED || 0, tone: "blue" },
    { value: "SETTLED", label: "Settled", count: otcTabCounts.SETTLED || 0, tone: "green" },
    { value: "CLOSED", label: "Closed", count: otcTabCounts.CLOSED || 0, tone: "grey" },
  ];

  const companyLrOptions = useMemo(() => {
    return lrs
      .filter((lr) => lr.vehicle_source === "COMPANY" || lr.company_vehicle_id)
      .map((lr) => ({
        value: String(lr.id),
        label: `${lr.lr_number} — ${lr.vehicle_number || "No Truck"} (${lr.origin_city || "?"} → ${lr.destination_city || "?"})`,
      }));
  }, [lrs]);

  const handleOtcNextStep = (row: OTCRecord) => {
    const st = String(row.status || "").toUpperCase();
    if (st === "CREATED") {
      router.push(`/fleet/trip-advance?otc_id=${row.id}`);
      return;
    }
    if (st === "IN_TRANSIT") {
      router.push(`/fleet/trip-expense?otc_id=${row.id}`);
      return;
    }
    if (st === "POD_RECEIVED") {
      router.push(`/fleet/driver-settlement?otc_id=${row.id}&driver_id=${row.driver_id}`);
      return;
    }
    if (st === "SETTLED") {
      setClosingTarget(row);
      setClosingOdo(row.closing_odometer_km != null ? String(row.closing_odometer_km) : "");
      return;
    }
    setViewingOtc(row);
  };

  const getOtcNextLabel = (status: string) => {
    const st = String(status || "").toUpperCase();
    if (st === "CREATED") return "Pay Advance";
    if (st === "IN_TRANSIT") return "Add Expense";
    if (st === "POD_RECEIVED") return "Settle Driver";
    if (st === "SETTLED") return "Close Trip";
    return "View";
  };

  const columns: PtColumnDef<OTCRecord>[] = [
    {
      key: "otc_number",
      header: "OTC & LR Ref",
      sortable: true,
      mobileRole: "identity",
      cell: (row) => (
        <IdentityCell
          idText={row.otc_number}
          primaryName={row.lr_number ? `LR #${row.lr_number}` : "Unlinked LR"}
          preserveNameCase
          meta={formatPtDate(row.otc_date)}
          onIdClick={() => setViewingOtc(row)}
        />
      ),
    },
    {
      key: "from_location",
      header: "Route",
      sortable: true,
      mobileRole: "route",
      cell: (row) => (
        <RouteCell
          origin={toTitleCase(row.from_location)}
          destination={toTitleCase(row.to_location)}
        />
      ),
    },
    {
      key: "vehicle_number",
      header: "Own Truck & Driver",
      sortable: true,
      mobileRole: "meta",
      cell: (row) => (
        <PtVehiclePlate
          vehicleNumber={row.vehicle_number}
          metaText={`${toTitleCase(row.driver_name || `Driver #${row.driver_id}`)}${row.driver_phone ? ` · ${row.driver_phone}` : ""}`}
        />
      ),
    },
    {
      key: "total_trip_expenses",
      header: "Advance & Cost",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.total_trip_expenses || 0)}
          decimals={2}
          subLabel={`ATD ${formatPtMoney(row.total_advances_paid, 0)} · Bal ${formatPtMoney(row.driver_outstanding_balance, 0)}`}
          subTone={Number(row.driver_outstanding_balance) > 0 ? "amber" : "green"}
        />
      ),
    },
    {
      key: "own_vs_market_variance",
      header: "Benchmark & Gain",
      align: "right",
      isNumeric: true,
      mobileRole: "detail",
      cell: (row) => (
        <MoneyCell
          amount={Number(row.own_vs_market_variance || 0)}
          decimals={2}
          subLabel={`Mkt ${formatPtMoney(row.market_hire_benchmark, 0)} · Rev ${formatPtMoney(row.lr_freight_revenue, 0)}`}
          subTone={Number(row.own_vs_market_variance) >= 0 ? "green" : "red"}
        />
      ),
    },
    {
      key: "status",
      header: "Status & Next Step",
      mobileRole: "status",
      cell: (row) => (
        <StatusNextCell
          status={row.status}
          nextLabel={getOtcNextLabel(row.status)}
          onNext={() => handleOtcNextStep(row)}
        />
      ),
    },
  ];

  const actions: RowAction<OTCRecord>[] = [
    {
      label: "Print / View OTC",
      icon: <Printer className="w-3.5 h-3.5 text-slate-600" />,
      onClick: (row) => setPrintingOtc(row),
    },
    {
      label: "Trip Lifecycle & Blockers",
      icon: <Eye className="w-3.5 h-3.5 text-indigo-600" />,
      onClick: (row) => setViewingOtc(row),
    },
    {
      label: "Edit OTC",
      icon: <Pencil className="w-3.5 h-3.5 text-blue-600" />,
      disabled: (row) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: (row) => openEdit(row),
    },
    {
      label: "Pay Advance (ATD)",
      icon: <Banknote className="w-3.5 h-3.5 text-amber-600" />,
      disabled: (row) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: (row) => router.push(`/fleet/trip-advance?otc_id=${row.id}`),
    },
    {
      label: "Add Trip Expense",
      icon: <Fuel className="w-3.5 h-3.5 text-emerald-600" />,
      disabled: (row) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: (row) => router.push(`/fleet/trip-expense?otc_id=${row.id}`),
    },
    {
      label: "Driver Settlement",
      icon: <Scale className="w-3.5 h-3.5 text-indigo-700" />,
      disabled: (row) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: (row) => router.push(`/fleet/driver-settlement?otc_id=${row.id}&driver_id=${row.driver_id}`),
    },
    {
      label: "Close Trip & LR",
      icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" />,
      disabled: (row) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: (row) => {
        setClosingTarget(row);
        setClosingOdo(row.closing_odometer_km != null ? String(row.closing_odometer_km) : "");
      },
    },
    {
      label: "Cancel OTC",
      icon: <XCircle className="w-3.5 h-3.5 text-rose-600" />,
      variant: "danger",
      disabled: (row) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: async (row) => {
        const ok = await confirmModal({
          title: `Cancel ${row.otc_number}?`,
          description: "Cancelling releases the LR from this OTC. Ensure no active advances/expenses remain.",
          confirmText: "Cancel OTC",
          variant: "danger",
        });
        if (!ok) return;
        try {
          await apiClient.post(`/api/v1/transport/own-truck-challans/${row.id}/cancel`);
          toast.success(`OTC ${row.otc_number} cancelled.`);
          await loadData();
        } catch (err: any) {
          toast.error(err.message || "Failed to cancel OTC.");
        }
      },
    },
  ];

  const sectionBarNode =
    statusFilter !== "ALL" ? (
      <SectionBar
        title={`${statusFilter.replace(/_/g, " ")} — OWN TRUCK CHALLANS`}
        tone={resolveStatusTone(statusFilter)}
        countText={`${filtered.length} trips`}
        hint={`Expenses ${formatPtMoney(filteredTotals.expenses, 0)} · Variance ${formatPtMoney(filteredTotals.variance, 0)}`}
      />
    ) : undefined;

  return (
    <div className="pt-table-root space-y-5">
      <TableToolbar
        moduleLabel="FLEET OPERATIONS · OWN TRUCKS"
        title="Own Truck Challan"
        recordCount={filtered.length}
        recordLabel="trips"
        branchScope="Company fleet"
        periodLabel={`FY ${activeFy}`}
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        searchPlaceholder="Search OTC, LR, truck, driver, route…"
        primaryAction={{
          label: "New Own Truck Challan",
          onClick: () => {
            resetForm();
            setIsFormOpen(true);
          },
        }}
      />

      <StatusTabs
        tabs={otcTabs}
        activeValue={statusFilter}
        onChange={setStatusFilter}
        onRefresh={loadData}
        isRefreshing={isLoading}
      />

      <TableShell
        columns={columns}
        data={filtered}
        actions={actions}
        getRowId={(r) => r.id}
        onRowClick={(r) => setViewingOtc(r)}
        isLoading={isLoading}
        hasActiveFilters={Boolean(searchQuery.trim() || statusFilter !== "ALL")}
        onResetFilters={() => {
          setSearchQuery("");
          setStatusFilter("ALL");
        }}
        emptyTitle="No own truck challans found"
        emptyDescription="Create an Own Truck Challan to dispatch a company vehicle and track trip expenses vs market benchmark."
        emptyAction={{
          label: "+ New Own Truck Challan",
          onClick: () => {
            resetForm();
            setIsFormOpen(true);
          },
        }}
        sectionBar={sectionBarNode}
        pageTotalChip={`Expenses ${formatPtMoney(filteredTotals.expenses, 0)} · Own vs Market ${filteredTotals.variance >= 0 ? "+" : ""}${formatPtMoney(filteredTotals.variance, 0)}`}
      />

      {/* Create / Edit OTC Drawer */}
      <EntityDrawer
        isOpen={isFormOpen}
        onClose={() => {
          setIsFormOpen(false);
          resetForm();
        }}
        title={editingOtc ? `Edit ${editingOtc.otc_number}` : "Create Own Truck Challan (OTC)"}
        subtitle="Links Company Truck, Driver & LR. Saved Market Hire Benchmark creates NO vendor payable or ledger entry."
        width="xl"
      >
        <form onSubmit={handleSubmit} className="space-y-4 p-1">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Linked LR / GR (Company Vehicle)</label>
              <SearchableSelect
                value={lrId}
                onChange={(val) => applyLrSelection(String(val))}
                options={companyLrOptions}
                placeholder="Select company vehicle LR (optional or pre-linked)..."
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">OTC Date *</label>
              <input
                type="date"
                required
                value={otcDate}
                onChange={(e) => setOtcDate(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Company Truck *</label>
              <SearchableSelect
                value={companyVehicleId}
                onChange={(val) => {
                  setCompanyVehicleId(String(val));
                  const cv = companyVehicles.find((v) => String(v.id) === String(val));
                  if (cv?.default_driver_id && !driverId) setDriverId(String(cv.default_driver_id));
                }}
                options={companyVehicles.map((cv) => ({
                  value: String(cv.id),
                  label: `${cv.vehicle_number} (${cv.vehicle_type || "Own Truck"})`,
                }))}
                placeholder="Select company truck..."
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Assigned Driver *</label>
              <SearchableSelect
                value={driverId}
                onChange={(val) => setDriverId(String(val))}
                options={drivers.map((d) => ({
                  value: String(d.id),
                  label: `${d.name}${d.phone ? ` (${d.phone})` : ""}`,
                }))}
                placeholder="Select driver..."
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Opening Odometer (KM)</label>
              <input
                type="number"
                min="0"
                step="0.1"
                value={openingOdoKm}
                onChange={(e) => setOpeningOdoKm(e.target.value)}
                placeholder="e.g. 124500"
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Origin Hub *</label>
              <input
                type="text"
                required
                value={fromLocation}
                onChange={(e) => setFromLocation(e.target.value)}
                placeholder="Origin city"
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Destination Hub *</label>
              <input
                type="text"
                required
                value={toLocation}
                onChange={(e) => setToLocation(e.target.value)}
                placeholder="Destination city"
                className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
              />
            </div>
          </div>

          <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3.5 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-amber-900">Market Hire Rate Benchmark (Comparison Only)</span>
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-amber-100 text-amber-800 border border-amber-300">
                Zero Accounting / Zero Payable
              </span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Estimated Market Hire Rate (₹)</label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={marketHireBenchmark}
                  onChange={(e) => setMarketHireBenchmark(e.target.value)}
                  placeholder="e.g. 42000"
                  className="w-full h-9 px-3 rounded-lg border border-amber-300 bg-white text-xs"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Estimated Distance (KM)</label>
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={estimatedKm}
                  onChange={(e) => setEstimatedKm(e.target.value)}
                  placeholder="e.g. 1150"
                  className="w-full h-9 px-3 rounded-lg border border-slate-200 bg-white text-xs"
                />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-xs font-semibold text-slate-700 mb-1">Benchmark Source / Notes</label>
                <input
                  type="text"
                  value={benchmarkNotes}
                  onChange={(e) => setBenchmarkNotes(e.target.value)}
                  placeholder="e.g. Market quote for 32FT MXL Delhi-Mumbai"
                  className="w-full h-9 px-3 rounded-lg border border-slate-200 bg-white text-xs"
                />
              </div>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Trip Remarks</label>
            <textarea
              rows={2}
              value={remarks}
              onChange={(e) => setRemarks(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs"
              placeholder="Optional instructions for driver & dispatch..."
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="outline" onClick={() => setIsFormOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Saving..." : editingOtc ? "Update OTC" : "Create Own Truck Challan"}
            </Button>
          </div>
        </form>
      </EntityDrawer>

      {/* OTC Workflow Telemetry & Closure Drawer */}
      <EntityDrawer
        isOpen={Boolean(viewingOtc)}
        onClose={() => setViewingOtc(null)}
        title={viewingOtc ? `${viewingOtc.otc_number} — Own Truck Trip Telemetry` : ""}
        subtitle={viewingOtc ? `${viewingOtc.vehicle_number} · Driver: ${viewingOtc.driver_name || ""} · FY ${viewingOtc.financial_year || activeFy}` : ""}
        width="xl"
      >
        {viewingOtc && (
          <div className="space-y-4 p-1">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="rounded-xl border border-slate-200 p-3 bg-slate-50">
                <div className="text-[11px] text-slate-500">Customer Revenue</div>
                <div className="text-sm font-bold text-slate-900">₹{Number(viewingOtc.lr_freight_revenue).toLocaleString("en-IN")}</div>
              </div>
              <div className="rounded-xl border border-slate-200 p-3 bg-slate-50">
                <div className="text-[11px] text-slate-500">Actual Trip Cost</div>
                <div className="text-sm font-bold text-rose-700">₹{Number(viewingOtc.total_trip_expenses).toLocaleString("en-IN")}</div>
              </div>
              <div className="rounded-xl border border-amber-200 p-3 bg-amber-50/70">
                <div className="text-[11px] text-amber-700">Market Benchmark</div>
                <div className="text-sm font-bold text-amber-900">₹{Number(viewingOtc.market_hire_benchmark).toLocaleString("en-IN")}</div>
              </div>
              <div className="rounded-xl border border-emerald-200 p-3 bg-emerald-50/70">
                <div className="text-[11px] text-emerald-700">Own vs Market Gain</div>
                <div className="text-sm font-bold text-emerald-900">
                  {Number(viewingOtc.own_vs_market_variance) >= 0 ? "+" : ""}
                  ₹{Number(viewingOtc.own_vs_market_variance).toLocaleString("en-IN")}
                </div>
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 p-3.5 text-xs grid grid-cols-2 gap-3 bg-white">
              <div>ATD Advances Paid: <strong>₹{Number(viewingOtc.total_advances_paid).toLocaleString("en-IN")}</strong></div>
              <div>Driver-Paid Expenses: <strong>₹{Number(viewingOtc.driver_paid_expenses).toLocaleString("en-IN")}</strong></div>
              <div>Company-Paid (Diesel/FASTag): <strong>₹{Number(viewingOtc.company_paid_expenses).toLocaleString("en-IN")}</strong></div>
              <div>Driver Open Balance: <strong className="text-indigo-700">₹{Number(viewingOtc.driver_outstanding_balance).toLocaleString("en-IN")}</strong></div>
            </div>

            {viewingOtc.closure_blockers.length > 0 && viewingOtc.status !== "CLOSED" && (
              <div className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-xs text-amber-900 space-y-1">
                <div className="font-bold flex items-center gap-1.5">
                  <AlertTriangle className="w-4 h-4 text-amber-600" />
                  Closure Validations Pending
                </div>
                <ul className="list-disc pl-5 space-y-0.5">
                  {viewingOtc.closure_blockers.map((b, i) => (
                    <li key={i}>{b}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="flex flex-wrap gap-2 pt-2">
              <Button size="sm" variant="outline" onClick={() => setPrintingOtc(viewingOtc)} className="gap-1.5">
                <Printer className="w-3.5 h-3.5" />
                Print OTC
              </Button>
            {viewingOtc.status !== "CLOSED" && viewingOtc.status !== "CANCELLED" && (
              <>
                <Button size="sm" variant="outline" onClick={() => router.push(`/fleet/trip-advance?otc_id=${viewingOtc.id}`)}>
                  Pay Driver Advance (ATD)
                </Button>
                <Button size="sm" variant="outline" onClick={() => router.push(`/fleet/trip-expense?otc_id=${viewingOtc.id}`)}>
                  Record Trip Expense
                </Button>
                {viewingOtc.lr_id && !viewingOtc.is_lr_billed && (
                  <Button size="sm" variant="outline" onClick={() => router.push(`/accounts/transport-invoice?lr_id=${viewingOtc.lr_id}`)}>
                    Customer Billing
                  </Button>
                )}
                <Button size="sm" variant="outline" onClick={() => router.push(`/fleet/driver-settlement?otc_id=${viewingOtc.id}&driver_id=${viewingOtc.driver_id}`)}>
                  Driver Settlement
                </Button>
                <Button
                  size="sm"
                  onClick={() => {
                    setClosingTarget(viewingOtc);
                    setClosingOdo(viewingOtc.closing_odometer_km != null ? String(viewingOtc.closing_odometer_km) : "");
                  }}
                >
                  Close Trip & LR
                </Button>
              </>
            )}
            </div>
          </div>
        )}
      </EntityDrawer>

      {/* Close OTC Confirmation Drawer */}
      <EntityDrawer
        isOpen={Boolean(closingTarget)}
        onClose={() => setClosingTarget(null)}
        title={`Close Trip & LR — ${closingTarget?.otc_number || ""}`}
        subtitle="Validates that all driver advances are settled, driver balance is cleared, and customer billing is completed."
      >
        <form onSubmit={handleConfirmClose} className="space-y-4 p-1">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Closing Odometer (KM)</label>
            <input
              type="number"
              min="0"
              step="0.1"
              value={closingOdo}
              onChange={(e) => setClosingOdo(e.target.value)}
              placeholder="Final odometer reading"
              className="w-full h-10 px-3 rounded-xl border border-slate-200 text-xs"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Closure Remarks</label>
            <textarea
              rows={2}
              value={closureRemarks}
              onChange={(e) => setClosureRemarks(e.target.value)}
              placeholder="POD & settlement verified"
              className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs"
            />
          </div>
          <label className="flex items-center gap-2 text-xs text-slate-600">
            <input
              type="checkbox"
              checked={allowUnbilledClose}
              onChange={(e) => setAllowUnbilledClose(e.target.checked)}
            />
            Allow closure before customer invoice (requires admin/override if unbilled)
          </label>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="outline" onClick={() => setClosingTarget(null)}>Cancel</Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Closing..." : "Confirm Close Trip"}
            </Button>
          </div>
        </form>
      </EntityDrawer>

      <OwnTruckChallanViewModal
        isOpen={Boolean(printingOtc)}
        challan={printingOtc}
        onClose={() => setPrintingOtc(null)}
        onEdit={(row) => {
          setPrintingOtc(null);
          openEdit(row as OTCRecord);
        }}
      />
    </div>
  );
}
