"use client";
import { toast } from "@/lib/toast";
import { scrollToMissedField } from "@/lib/form-utils";

import React, { useState, useEffect, useMemo, useCallback, useRef } from "react";
import { createPortal } from "react-dom";
import {
  Plus,
  RotateCw,
  Trash2,
  Calendar,
  Building2,
  Truck,
  User,
  Check,
  AlertCircle,
  FileText,
  Clock,
  Lock,
  IndianRupee,
  X,
  Edit2,
  Printer,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { FilterBar } from "@/components/ui/filter-bar";
import { DataTable } from "@/components/tables/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { KpiCard } from "@/components/ui/kpi-card";
import { ColumnDef, RowAction } from "@/types/table";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { useWorkspaceTabs } from "@/lib/workspace-tabs-context";
import { HireChallanViewModal } from "@/components/modals/hire-challan-view-modal";
import { Button } from "@/components/ui/button";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { getActiveOffice, OfficeSummary } from "@/lib/auth";
import { useRouter } from "next/navigation";

interface HireChallanRecord {
  id: number;
  challan_number: string;
  challan_date: string;
  issuing_office_id?: number;
  issuing_office_name?: string;
  issuing_office_code?: string;
  hc_series_id?: number;
  lr_id?: number;
  vehicle_number: string;
  owner_id?: number;
  owner_name?: string;
  vendor_id?: number;
  vendor_name?: string;
  driver_id?: number;
  driver_name?: string;
  driver_phone?: string;
  from_location?: string;
  to_location?: string;
  hire_rate: string | number;
  advance_amount: string | number;
  balance_amount: string | number;
  tds_category?: string;
  tds_rate?: string | number;
  tds_amount: string | number;
  vendor_ref_no?: string;
  detention_charge?: string | number;
  mamul_charges?: string | number;
  net_payable_amount: string | number;
  loading_expenses?: ExpenseItem[];
  unloading_expenses?: ExpenseItem[];
  status: string;
  remarks?: string;
  lr_number?: string;
  created_at?: string;
}

interface ExpenseItem {
  id?: string;
  lr_id?: string | number;
  lr_no?: string;
  pkg_count?: string | number;
  gross_weight?: string | number;
  charge_head?: string;
  narration?: string;
  tds_applicable?: boolean;
  inr_amount?: string | number;
}

interface BranchOption {
  id: number;
  name: string;
  code: string;
  city?: string;
  is_head_office?: boolean;
}

interface LocationOption {
  id: number;
  city_name: string;
  state?: string;
  pincode?: string;
  is_active?: boolean;
}

interface VehicleOption {
  id: number;
  vehicle_number: string;
  vehicle_type?: string;
  owner_id?: number;
  owner_name?: string;
}

interface DriverOption {
  id: number;
  name: string;
  phone?: string;
  license_number?: string;
}

interface OwnerOption {
  id: number;
  name: string;
  phone?: string;
  pan?: string;
}

interface VendorOption {
  id: number;
  name: string;
  phone?: string;
  pan?: string;
  is_active?: boolean;
}

interface LROption {
  id: number;
  lr_number: string;
  lr_date?: string;
  vehicle_source?: string;
  vehicle_number?: string;
  vehicle_type?: string;
  driver_name?: string;
  driver_phone?: string;
  package_count?: number;
  actual_weight_mt?: number;
  chargeable_weight_mt?: number;
  origin_city?: string;
  origin_location_display?: string;
  destination_city?: string;
  destination_location_display?: string;
  loading_charges?: number;
  unloading_charges?: number;
}

interface ChargeHeadOption {
  id: number;
  name: string;
  code?: string;
  charge_type?: string;
}

interface SeriesRangeItem {
  id: number;
  document_type: string;
  series_name: string;
  prefix: string;
  suffix?: string;
  starting_number: number;
  end_number?: number;
  series_mode: string;
  is_default: boolean;
  total_count: number;
  used_count: number;
  available_count: number;
  display_label: string;
  available_options: { value: string; label: string; number: number }[];
}

const DEFAULT_CHARGE_HEADS = [
  "Loading Charges",
  "Lorry Freight / Carriage",
  "Freight Charges",
  "Hamali Charges",
  "Labour Charges",
  "Crane Charges",
  "Forklift Charges",
  "Cartage",
  "Warfage Charges",
  "Unloading Charges",
  "Toll & Octroi",
  "Other Operational Charges",
];

const ORIGIN_HUB_LABEL = "Origin Hub";
const DESTINATION_HUB_LABEL = "Destination Hub";

const TDS_CATEGORIES = [
  { label: "- Select TDS Category -", value: "", rate: 0 },
  { label: "194C - Individual / Sole Prop (1%)", value: "194C_INDIVIDUAL_1", rate: 1.0 },
  { label: "194C - Company / Corporate (2%)", value: "194C_COMPANY_2", rate: 2.0 },
  { label: "194C - Transporter PAN Decl. (0%)", value: "194C_TRANSPORTER_0", rate: 0.0 },
  { label: "No TDS (0%)", value: "NO_TDS", rate: 0.0 },
  { label: "Custom Rate", value: "CUSTOM", rate: 0.0 },
];

export default function HireChallansPage() {
  const router = useRouter();

  // Primary Data State
  const [data, setData] = useState<HireChallanRecord[]>([]);
  const [branches, setBranches] = useState<BranchOption[]>([]);
  const [locations, setLocations] = useState<LocationOption[]>([]);
  const [vehicles, setVehicles] = useState<VehicleOption[]>([]);
  const [drivers, setDrivers] = useState<DriverOption[]>([]);
  const [owners, setOwners] = useState<OwnerOption[]>([]);
  const [vendors, setVendors] = useState<VendorOption[]>([]);
  const [lrs, setLrs] = useState<LROption[]>([]);
  const [chargeHeads, setChargeHeads] = useState<ChargeHeadOption[]>([]);

  // Page State
  const [isInitialLoading, setIsInitialLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [selectedChallanDetail, setSelectedChallanDetail] = useState<HireChallanRecord | null>(null);
  const [mounted, setMounted] = useState(false);

  // Stable refs to prevent circular effect dependencies & infinite render loops
  const branchesRef = useRef<BranchOption[]>([]);
  const editingIdRef = useRef<number | null>(null);
  editingIdRef.current = editingId;

  useEffect(() => {
    branchesRef.current = branches;
  }, [branches]);

  const { openMasterTab } = useWorkspaceTabs();

  // Series Master Data State
  const [manualSeriesData, setManualSeriesData] = useState<{
    document_type: string;
    is_mandatory_manual: boolean;
    default_series_id: number | null;
    ranges: SeriesRangeItem[];
  } | null>(null);
  const [seriesInfo, setSeriesInfo] = useState<any>(null);

  // -------------------------------------------------------------
  // FORM FIELDS STATE (Exact fields from reference)
  // -------------------------------------------------------------
  const [activeOffice, setActiveOfficeState] = useState<OfficeSummary | null>(() => getActiveOffice());
  const [issuingOfficeId, setIssuingOfficeId] = useState<string>("");
  const [selectedSeriesId, setSelectedSeriesId] = useState<string>("");
  const [challanNumber, setChallanNumber] = useState<string>("");
  const [selectedLrId, setSelectedLrId] = useState<string>("");
  const [fromLocation, setFromLocation] = useState<string>("");
  const [toLocation, setToLocation] = useState<string>("");

  const [challanDate, setChallanDate] = useState<string>(
    new Date().toISOString().split("T")[0]
  );
  const [vehicleNumber, setVehicleNumber] = useState<string>("");
  const [companyVehicleNums, setCompanyVehicleNums] = useState<Set<string>>(new Set());
  const [driverId, setDriverId] = useState<string>("");
  const [driverName, setDriverName] = useState<string>("");
  const [driverPhone, setDriverPhone] = useState<string>("");
  const [ownerId, setOwnerId] = useState<string>("");
  const [vendorId, setVendorId] = useState<string>("");

  const [baseHireRate, setBaseHireRate] = useState<string>("");
  const [tdsCategory, setTdsCategory] = useState<string>("");
  const [tdsRate, setTdsRate] = useState<number>(0);
  const [tdsAmountInput, setTdsAmountInput] = useState<string>("");
  const [advancePaid, setAdvancePaid] = useState<string>("");
  const [vendorRefNo, setVendorRefNo] = useState<string>("");
  const [remarks, setRemarks] = useState<string>("");

  // Loading Expenses Rows
  const [loadingExpenses, setLoadingExpenses] = useState<ExpenseItem[]>([
    {
      id: "load-1",
      lr_id: "",
      lr_no: "",
      pkg_count: "",
      gross_weight: "",
      charge_head: "Loading Charges",
      narration: "",
      tds_applicable: false,
      inr_amount: "",
    },
  ]);

  // Unloading Expenses Rows
  const [unloadingExpenses, setUnloadingExpenses] = useState<ExpenseItem[]>([
    {
      id: "unload-1",
      lr_id: "",
      lr_no: "",
      pkg_count: "",
      gross_weight: "",
      charge_head: "Unloading Charges",
      narration: "",
      tds_applicable: false,
      inr_amount: "",
    },
  ]);

  // -------------------------------------------------------------
  // CORE FEATURE: Auto-fill HC Series and HC No by Issuing Office
  // -------------------------------------------------------------
  const autoFillSeriesAndHCNo = useCallback(
    async (officeId: string | number, branchList?: BranchOption[]) => {
      if (!officeId) {
        setSelectedSeriesId("");
        setChallanNumber("");
        setManualSeriesData(null);
        setSeriesInfo(null);
        return;
      }

      try {
        const [manualRangesRes, seriesCheckRes] = await Promise.all([
          apiClient<any>(
            `/api/v1/settings/series/manual-ranges/HIRE_CHALLAN?office_id=${officeId}`
          ).catch(() => null),
          apiClient<any>(
            `/api/v1/settings/series/check/HIRE_CHALLAN?office_id=${officeId}`
          ).catch(() => null),
        ]);

        setManualSeriesData(manualRangesRes);
        setSeriesInfo(seriesCheckRes);

        // Default From to branch city if From is empty
        const currentBranches = branchList || branchesRef.current;
        const branch = currentBranches.find((b) => String(b.id) === String(officeId));
        if (branch && branch.city) {
          setFromLocation((prev) => (prev ? prev : branch.city || ""));
        }

        // Auto-fill Series and HC No
        if (seriesCheckRes && seriesCheckRes.series_options && seriesCheckRes.series_options.length > 0) {
          const firstSeries = seriesCheckRes.series_options[0];
          setSelectedSeriesId(String(firstSeries.id));
          setChallanNumber(firstSeries.next_number_formatted || "");
        } else if (manualRangesRes && manualRangesRes.ranges && manualRangesRes.ranges.length > 0) {
          const defaultSeries =
            manualRangesRes.ranges.find(
              (r: SeriesRangeItem) => r.id === manualRangesRes.default_series_id
            ) || manualRangesRes.ranges[0];

          setSelectedSeriesId(String(defaultSeries.id));

          const nextLeaf =
            defaultSeries.available_options?.[0]?.value ||
            seriesCheckRes?.next_number_formatted ||
            "";
          setChallanNumber(nextLeaf);
        } else if (seriesCheckRes && seriesCheckRes.next_number_formatted) {
          setSelectedSeriesId("");
          setChallanNumber(seriesCheckRes.next_number_formatted);
        } else {
          setSelectedSeriesId("");
          setChallanNumber("");
        }
      } catch (err) {
        console.error("Error auto-filling series and HC No:", err);
      }
    },
    []
  );

  // Computed display string for the fixed issuing office
  const currentOfficeDisplay = useMemo(() => {
    if (issuingOfficeId) {
      const branch = branches.find((b) => String(b.id) === String(issuingOfficeId));
      if (branch) {
        return `${branch.name}${branch.code ? ` (${branch.code})` : ""}`;
      }
    }
    if (activeOffice && (!issuingOfficeId || String(activeOffice.id) === String(issuingOfficeId))) {
      return `${activeOffice.name}${activeOffice.code ? ` (${activeOffice.code})` : ""}`;
    }
    if (branches.length > 0) {
      const b = branches.find((br) => br.is_head_office) || branches[0];
      return `${b.name}${b.code ? ` (${b.code})` : ""}`;
    }
    return activeOffice?.name
      ? `${activeOffice.name}${activeOffice.code ? ` (${activeOffice.code})` : ""}`
      : "Active Issuing Office";
  }, [branches, issuingOfficeId, activeOffice]);

  // -------------------------------------------------------------
  // Data Fetching: Challans List (Independent from Drawer Master Data)
  // -------------------------------------------------------------
  const fetchChallans = useCallback(async (isBackground = false, targetOffice?: OfficeSummary | null) => {
    if (isBackground) {
      setIsRefreshing(true);
    } else {
      setIsInitialLoading(true);
    }
    setIsError(false);
    setErrorMessage(null);

    try {
      const activeOfficeData = targetOffice !== undefined ? targetOffice : getActiveOffice();
      const officeParam = activeOfficeData?.id ? `?office_id=${activeOfficeData.id}` : "";
      const res = await apiClient<HireChallanRecord[]>(`/api/v1/transport/hire-challans${officeParam}`);
      setData(Array.isArray(res) ? res : []);
      setIsError(false);
      setErrorMessage(null);
    } catch (err: any) {
      console.error("Failed to fetch hire challans:", err);
      setIsError(true);
      setErrorMessage(
        err?.message || "Failed to load hire challans. Please check your connection and try again."
      );
    } finally {
      setIsInitialLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  // -------------------------------------------------------------
  // Data Fetching: Drawer Master Data (Branches, Drivers, Vehicles, etc.)
  // -------------------------------------------------------------
  const mastersLoadedRef = useRef(false);

  const fetchMasterData = useCallback(async (targetOffice?: OfficeSummary | null, force = false) => {
    if (mastersLoadedRef.current && !force) return;
    mastersLoadedRef.current = true;
    try {
      const activeOfficeData = targetOffice !== undefined ? targetOffice : getActiveOffice();
      if (activeOfficeData) {
        setActiveOfficeState(activeOfficeData);
      }
      const lrQs = activeOfficeData?.id ? `?office_id=${activeOfficeData.id}&limit=200` : "?limit=200";

      const [
        branchesRes,
        locationsRes,
        marketVehiclesRes,
        companyVehiclesRes,
        driversRes,
        ownersRes,
        vendorsRes,
        lrsRes,
        chargeHeadsRes,
      ] = await Promise.all([
        apiClient<BranchOption[]>("/api/v1/profile/branches").catch(() => []),
        apiClient<{ items: LocationOption[] }>("/api/v1/general/locations?page_size=100").catch(() => ({ items: [] })),
        apiClient<any[]>("/api/v1/transport/market-vehicles").catch(() => []),
        apiClient<any[]>("/api/v1/transport/company-vehicles").catch(() => []),
        apiClient<DriverOption[]>("/api/v1/transport/drivers").catch(() => []),
        apiClient<OwnerOption[]>("/api/v1/transport/vehicle-owners").catch(() => []),
        apiClient<VendorOption[]>("/api/v1/general/vendors").catch(() => []),
        apiClient<LROption[]>(`/api/v1/transport/lrs${lrQs}`).catch(() => []),
        apiClient<ChargeHeadOption[]>("/api/v1/misc/charge-heads").catch(() => []),
      ]);

      const branchList = Array.isArray(branchesRes) ? branchesRes : [];
      branchesRef.current = branchList;
      setBranches(branchList);
      setLocations(locationsRes.items || []);

      // Combine vehicles
      const vMap = new Map<string, VehicleOption>();
      if (Array.isArray(marketVehiclesRes)) {
        marketVehiclesRes.forEach((mv: any) => {
          if (mv.vehicle_number) {
            vMap.set(mv.vehicle_number, {
              id: mv.id,
              vehicle_number: mv.vehicle_number,
              vehicle_type: mv.vehicle_type,
              owner_id: mv.owner_id,
              owner_name: mv.owner_name,
            });
          }
        });
      }
      const compNums = new Set<string>();
      if (Array.isArray(companyVehiclesRes)) {
        companyVehiclesRes.forEach((cv: any) => {
          const reg = cv.registration_number || cv.vehicle_number;
          if (reg) {
            compNums.add(String(reg).replace(/[\s-]/g, "").toUpperCase());
          }
          if (reg && !vMap.has(reg)) {
            vMap.set(reg, {
              id: cv.id,
              vehicle_number: reg,
              vehicle_type: cv.vehicle_type,
            });
          }
        });
      }
      setCompanyVehicleNums(compNums);
      setVehicles(Array.from(vMap.values()));
      setDrivers(Array.isArray(driversRes) ? driversRes : []);
      setOwners(Array.isArray(ownersRes) ? ownersRes : []);
      setVendors(Array.isArray(vendorsRes) ? vendorsRes : []);
      setLrs(Array.isArray(lrsRes) ? lrsRes : []);
      setChargeHeads(Array.isArray(chargeHeadsRes) ? chargeHeadsRes : []);

      // Initial active office selection
      let defaultOfficeId = "";
      if (activeOfficeData && activeOfficeData.id && activeOfficeData.id > 0) {
        defaultOfficeId = String(activeOfficeData.id);
      } else if (branchList.length > 0) {
        const ho = branchList.find((b) => b.is_head_office) || branchList[0];
        defaultOfficeId = String(ho.id);
      }

      if (defaultOfficeId) {
        setIssuingOfficeId((prev) => (prev ? prev : defaultOfficeId));
        autoFillSeriesAndHCNo(defaultOfficeId, branchList);
      }
    } catch (err: any) {
      console.error("Failed to load master data:", err);
    }
  }, [autoFillSeriesAndHCNo]);

  useEffect(() => {
    setMounted(true);
    fetchChallans(false);

    const handleOfficeChanged = (e: Event) => {
      const customEvent = e as CustomEvent<OfficeSummary>;
      const office = customEvent.detail || getActiveOffice();
      if (office) {
        setActiveOfficeState(office);
        mastersLoadedRef.current = false;
        if (!editingIdRef.current) {
          const newOfficeId =
            office.id && office.id > 0
              ? String(office.id)
              : String(branchesRef.current.find((b) => b.is_head_office)?.id || branchesRef.current[0]?.id || "");
          if (newOfficeId) {
            setIssuingOfficeId(newOfficeId);
            autoFillSeriesAndHCNo(newOfficeId, branchesRef.current);
          }
        }
        fetchChallans(true, office);
      }
    };

    window.addEventListener("panther_office_changed", handleOfficeChanged);
    return () => window.removeEventListener("panther_office_changed", handleOfficeChanged);
  }, [fetchChallans, autoFillSeriesAndHCNo]);

  const handleSeriesChange = (newSeriesId: string) => {
    setSelectedSeriesId(newSeriesId);
    if (!newSeriesId) return;

    const matchedOption = seriesInfo?.series_options?.find(
      (s: any) => String(s.id) === String(newSeriesId)
    );
    if (matchedOption && matchedOption.next_number_formatted) {
      setChallanNumber(matchedOption.next_number_formatted);
      return;
    }

    const matched = manualSeriesData?.ranges?.find(
      (r) => String(r.id) === String(newSeriesId)
    );
    if (matched && matched.available_options && matched.available_options.length > 0) {
      setChallanNumber(matched.available_options[0].value);
    }
  };

  const seriesOptions = useMemo(() => {
    if (seriesInfo?.series_options && seriesInfo.series_options.length > 0) {
      return seriesInfo.series_options.map((s: any) => ({
        label: s.display_label || `${s.series_name} (${s.next_number_formatted})`,
        value: String(s.id),
      }));
    }
    if (manualSeriesData?.ranges && manualSeriesData.ranges.length > 0) {
      return manualSeriesData.ranges.map((r) => ({
        label: `${r.series_name || "HC Series"} · ${r.prefix}[${r.starting_number}–${r.end_number || "..."}] (${r.available_count} available)`,
        value: String(r.id),
      }));
    }
    if (seriesInfo?.next_number_formatted) {
      return [{ label: `Auto Sequence (${seriesInfo.next_number_formatted})`, value: "" }];
    }
    return [{ label: "Default HC Series", value: "" }];
  }, [seriesInfo, manualSeriesData]);

  const activeSeriesRange = useMemo(() => {
    if (!manualSeriesData || !manualSeriesData.ranges) return null;
    return (
      manualSeriesData.ranges.find((r) => String(r.id) === selectedSeriesId) ||
      manualSeriesData.ranges.find((r) => r.id === manualSeriesData.default_series_id) ||
      manualSeriesData.ranges[0]
    );
  }, [manualSeriesData, selectedSeriesId]);

  const hcNoOptions = useMemo(() => {
    if (activeSeriesRange && activeSeriesRange.available_options?.length > 0) {
      return activeSeriesRange.available_options.map((opt) => ({
        label: opt.label,
        value: opt.value,
      }));
    }
    return [];
  }, [activeSeriesRange]);

  const isSeriesConfigured = Boolean(
    seriesInfo?.configured ||
    (manualSeriesData && manualSeriesData.ranges && manualSeriesData.ranges.length > 0)
  );

  const availableChargeHeads = useMemo(() => {
    const list = [...DEFAULT_CHARGE_HEADS];
    if (Array.isArray(chargeHeads)) {
      chargeHeads.forEach((ch) => {
        if (ch.name && !list.includes(ch.name)) {
          list.push(ch.name);
        }
      });
    }
    return list;
  }, [chargeHeads]);

  const resolveLocationCity = useCallback(
    (city?: string, display?: string) => {
      if (city && city.trim()) {
        const direct = locations.find(
          (l) => l.city_name.trim().toLowerCase() === city.trim().toLowerCase()
        );
        if (direct) return direct.city_name;
      }
      if (display && display.trim()) {
        const displayClean = display.trim().toLowerCase();
        const displayParts = displayClean.split(",").map((p) => p.trim());
        const matchPart = locations.find((l) =>
          displayParts.some((part) => part === l.city_name.trim().toLowerCase())
        );
        if (matchPart) return matchPart.city_name;

        const match = locations.find(
          (l) =>
            displayClean.includes(l.city_name.trim().toLowerCase()) ||
            l.city_name.trim().toLowerCase().includes(displayClean)
        );
        if (match) return match.city_name;
      }
      if (city && city.trim()) return city.trim();
      if (display && display.trim()) {
        const first = display.split(",")[0]?.trim();
        return first || display.trim();
      }
      return "";
    },
    [locations]
  );

  const locationOptions = useMemo(() => {
    const list = locations
      .filter((location) => location.is_active !== false)
      .map((location) => ({
        value: location.city_name,
        label: location.city_name,
        subLabel: [location.state, location.pincode].filter(Boolean).join(" · "),
      }));
    if (fromLocation && !list.some((o) => o.value.toLowerCase() === fromLocation.toLowerCase())) {
      list.unshift({ value: fromLocation, label: fromLocation, subLabel: "From LR" });
    }
    if (toLocation && !list.some((o) => o.value.toLowerCase() === toLocation.toLowerCase())) {
      list.unshift({ value: toLocation, label: toLocation, subLabel: "From LR" });
    }
    return list;
  }, [locations, fromLocation, toLocation]);

  const vehicleOptions = useMemo(
    () => {
      const options = vehicles.map((vehicle) => ({
        value: vehicle.vehicle_number,
        label: vehicle.vehicle_number,
        subLabel: vehicle.vehicle_type || "Vehicle",
      }));
      if (vehicleNumber && !options.some((option) => option.value.toLowerCase() === vehicleNumber.toLowerCase())) {
        options.unshift({ value: vehicleNumber, label: vehicleNumber, subLabel: "LR vehicle" });
      }
      return options;
    },
    [vehicles, vehicleNumber]
  );

  const driverOptions = useMemo(
    () => {
      const options = drivers
        .filter((driver: any) => driver.is_active !== false || String(driver.id) === driverId)
        .map((driver) => ({
          value: String(driver.id),
          label: driver.name,
          subLabel: driver.phone || "Driver",
        }));
      if (driverName && !options.some((o) => o.label.toLowerCase() === driverName.toLowerCase())) {
        const val = driverId || `lr-driver:${driverName}`;
        options.unshift({ value: val, label: driverName, subLabel: driverPhone || "LR driver" });
      }
      return options;
    },
    [drivers, driverId, driverName, driverPhone]
  );

  const lrOptions = useMemo(
    () => lrs.map((lr) => ({
      value: String(lr.id),
      label: lr.lr_number,
      subLabel: [lr.origin_location_display || lr.origin_city, lr.destination_location_display || lr.destination_city, lr.vehicle_number].filter(Boolean).join(" → "),
    })),
    [lrs]
  );

  const partyOptions = useMemo(
    () => [
      ...vendors.filter((vendor) => vendor.is_active !== false || String(vendor.id) === vendorId).map((vendor) => ({
        value: `vendor:${vendor.id}`,
        label: vendor.name,
        subLabel: "Vendor",
        keywords: [vendor.pan || "", vendor.phone || ""],
      })),
      ...owners.filter((owner: any) => owner.is_active !== false || String(owner.id) === ownerId).map((owner) => ({
        value: `owner:${owner.id}`,
        label: owner.name,
        subLabel: "Vehicle Owner",
        keywords: [owner.pan || "", owner.phone || ""],
      })),
    ],
    [vendors, owners, vendorId, ownerId]
  );

  const searchLocationOptions = useCallback(async (query: string) => {
    const results = await apiClient<LocationOption[]>(`/api/v1/general/locations/search?q=${encodeURIComponent(query)}`);
    return results.filter((location) => location.is_active !== false).map((location) => ({
      value: location.city_name,
      label: location.city_name,
      subLabel: [location.state, location.pincode].filter(Boolean).join(" · "),
    }));
  }, []);

  const handleDriverCreated = useCallback((newD: any) => {
    if (!newD) return;
    const id = newD.id !== undefined && newD.id !== null ? String(newD.id) : "";
    const name = (newD.name || newD.label || "").trim();
    const phone = (newD.phone || "").trim();
    if (!id && !name) return;

    const newDriver: DriverOption = {
      id: Number(id) || Date.now(),
      name,
      phone,
    };

    setDrivers((prev) => {
      const filtered = prev.filter((d) => String(d.id) !== id && d.name.toLowerCase() !== name.toLowerCase());
      return [newDriver, ...filtered];
    });

    setDriverId(id);
    setDriverName(name);
    if (phone) setDriverPhone(phone);
  }, []);

  useEffect(() => {
    const handleDriverEvent = (e?: Event) => {
      const customEvent = e as CustomEvent<any>;
      const detail = customEvent?.detail;
      if (detail && (detail.id || detail.name)) {
        handleDriverCreated(detail);
        return;
      }
      try {
        const raw = localStorage.getItem("panther_party_created");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && parsed.type === "driver" && (parsed.id || parsed.name)) {
            localStorage.removeItem("panther_party_created");
            handleDriverCreated(parsed);
          }
        }
      } catch {}
    };

    window.addEventListener("panther_driver_created", handleDriverEvent);
    window.addEventListener("focus", handleDriverEvent);
    return () => {
      window.removeEventListener("panther_driver_created", handleDriverEvent);
      window.removeEventListener("focus", handleDriverEvent);
    };
  }, [handleDriverCreated]);

  const handleVehicleSelect = (val: string) => {
    setVehicleNumber(val);
    if (!val) return;

    const clean = val.replace(/[\s-]/g, "").toLowerCase();
    const matchedVehicle = vehicles.find(
      (v) =>
        v.vehicle_number.toLowerCase() === val.toLowerCase() ||
        v.vehicle_number.replace(/[\s-]/g, "").toLowerCase() === clean
    );
    if (matchedVehicle) {
      if (matchedVehicle.owner_id) {
        setOwnerId(String(matchedVehicle.owner_id));
        setVendorId("");
      } else if (matchedVehicle.owner_name) {
        const matchedOwner = owners.find(
          (o) => o.name.toLowerCase() === matchedVehicle.owner_name?.toLowerCase()
        );
        if (matchedOwner) {
          setOwnerId(String(matchedOwner.id));
          setVendorId("");
        } else {
          const matchedVendor = vendors.find(
            (v) => v.name.toLowerCase() === matchedVehicle.owner_name?.toLowerCase()
          );
          if (matchedVendor) {
            setVendorId(String(matchedVendor.id));
            setOwnerId("");
          }
        }
      }
    }
  };

  const handleDriverSelect = (selectedId: string) => {
    if (selectedId.startsWith("lr-driver:")) {
      setDriverId(selectedId);
      setDriverName(selectedId.slice("lr-driver:".length));
      return;
    }
    setDriverId(selectedId);
    const matched = drivers.find((d) => String(d.id) === selectedId);
    if (matched) {
      setDriverName(matched.name);
      if (matched.phone) setDriverPhone(matched.phone);
    }
  };

  const handleLrSelect = (selectedId: string) => {
    setSelectedLrId(selectedId);
    const lr = lrs.find((item) => String(item.id) === selectedId);
    if (!lr) return;

    const resolvedOrigin = resolveLocationCity(lr.origin_city, lr.origin_location_display);
    const resolvedDest = resolveLocationCity(lr.destination_city, lr.destination_location_display);
    if (resolvedOrigin) setFromLocation(resolvedOrigin);
    if (resolvedDest) setToLocation(resolvedDest);

    if (lr.vehicle_number) {
      handleVehicleSelect(lr.vehicle_number);
    }

    const lrDriverName = (lr.driver_name || "").trim();
    const lrDriverPhone = (lr.driver_phone || "").trim();
    if (lrDriverName) {
      const matchingDriver = drivers.find(
        (driver) => driver.name.trim().toLowerCase() === lrDriverName.toLowerCase()
      );
      if (matchingDriver) {
        setDriverId(String(matchingDriver.id));
        setDriverName(matchingDriver.name);
        setDriverPhone(matchingDriver.phone || lrDriverPhone || "");
      } else {
        const customDriverId = `lr-driver:${lrDriverName}`;
        setDriverId(customDriverId);
        setDriverName(lrDriverName);
        setDriverPhone(lrDriverPhone);
      }
    }

    const pkgCount = lr.package_count !== undefined && lr.package_count !== null ? lr.package_count : "";
    const grossWeight = lr.chargeable_weight_mt ?? lr.actual_weight_mt ?? "";

    setLoadingExpenses((current) => {
      const firstRow = current[0] || {
        id: "load-1",
        charge_head: "Loading Charges",
        narration: "",
        tds_applicable: false,
        inr_amount: "0",
      };
      return [
        {
          ...firstRow,
          lr_id: lr.id,
          lr_no: lr.lr_number,
          pkg_count: pkgCount,
          gross_weight: grossWeight,
          inr_amount: firstRow.inr_amount !== undefined && firstRow.inr_amount !== "" ? firstRow.inr_amount : "0",
        },
        ...current.slice(1),
      ];
    });
  };

  const handlePartySelect = (value: string) => {
    const [partyType, id] = value.split(":");
    setOwnerId(partyType === "owner" ? id : "");
    setVendorId(partyType === "vendor" ? id : "");
  };

  const handleTdsCategoryChange = (val: string) => {
    setTdsCategory(val);
    const matched = TDS_CATEGORIES.find((t) => t.value === val);
    if (matched) {
      setTdsRate(matched.rate);
    }
  };

  // -------------------------------------------------------------
  // EXPENSE TABLE ROW HANDLERS
  // -------------------------------------------------------------
  const updateLoadingRow = (
    index: number,
    field: keyof ExpenseItem,
    value: any
  ) => {
    setLoadingExpenses((prev) => {
      const next = [...prev];
      const current = { ...next[index], [field]: value };

      if (field === "lr_id" || field === "lr_no") {
        const matched = lrs.find(
          (l) => String(l.id) === String(value) || l.lr_number === value
        );
        if (matched) {
          current.lr_id = matched.id;
          current.lr_no = matched.lr_number;
          if (matched.package_count !== undefined && matched.package_count !== null) {
            current.pkg_count = matched.package_count;
          }
          if (matched.chargeable_weight_mt || matched.actual_weight_mt) {
            current.gross_weight = matched.chargeable_weight_mt || matched.actual_weight_mt || "";
          }
          if (current.inr_amount === undefined || current.inr_amount === "") {
            current.inr_amount = "0";
          }
          if (!fromLocation) {
            const orig = resolveLocationCity(matched.origin_city, matched.origin_location_display);
            if (orig) setFromLocation(orig);
          }
          if (!toLocation) {
            const dest = resolveLocationCity(matched.destination_city, matched.destination_location_display);
            if (dest) setToLocation(dest);
          }
          if (!vehicleNumber && matched.vehicle_number) {
            handleVehicleSelect(matched.vehicle_number);
          }
          if (!driverName && matched.driver_name) {
            const dName = matched.driver_name.trim();
            const dPhone = (matched.driver_phone || "").trim();
            const matchD = drivers.find((d) => d.name.trim().toLowerCase() === dName.toLowerCase());
            if (matchD) {
              setDriverId(String(matchD.id));
              setDriverName(matchD.name);
              setDriverPhone(matchD.phone || dPhone || "");
            } else {
              setDriverId(`lr-driver:${dName}`);
              setDriverName(dName);
              setDriverPhone(dPhone);
            }
          }
        }
      }
      next[index] = current;
      return next;
    });
  };

  const addLoadingRow = () => {
    setLoadingExpenses((prev) => [
      ...prev,
      {
        id: `load-${Date.now()}`,
        lr_id: "",
        lr_no: "",
        pkg_count: "",
        gross_weight: "",
        charge_head: "Loading Charges",
        narration: "",
        tds_applicable: false,
        inr_amount: "0",
      },
    ]);
  };

  const removeLoadingRow = (index: number) => {
    if (loadingExpenses.length <= 1) {
      setLoadingExpenses([
        {
          id: `load-${Date.now()}`,
          lr_id: "",
          lr_no: "",
          pkg_count: "",
          gross_weight: "",
          charge_head: "Loading Charges",
          narration: "",
          tds_applicable: false,
          inr_amount: "0",
        },
      ]);
      return;
    }
    setLoadingExpenses((prev) => prev.filter((_, i) => i !== index));
  };

  const updateUnloadingRow = (
    index: number,
    field: keyof ExpenseItem,
    value: any
  ) => {
    setUnloadingExpenses((prev) => {
      const next = [...prev];
      const current = { ...next[index], [field]: value };

      if (field === "lr_id" || field === "lr_no") {
        const matched = lrs.find(
          (l) => String(l.id) === String(value) || l.lr_number === value
        );
        if (matched) {
          current.lr_id = matched.id;
          current.lr_no = matched.lr_number;
          if (matched.package_count !== undefined && matched.package_count !== null) {
            current.pkg_count = matched.package_count;
          }
          if (matched.chargeable_weight_mt || matched.actual_weight_mt) {
            current.gross_weight = matched.chargeable_weight_mt || matched.actual_weight_mt || "";
          }
          if (current.inr_amount === undefined || current.inr_amount === "") {
            current.inr_amount = "0";
          }
          if (!fromLocation) {
            const orig = resolveLocationCity(matched.origin_city, matched.origin_location_display);
            if (orig) setFromLocation(orig);
          }
          if (!toLocation) {
            const dest = resolveLocationCity(matched.destination_city, matched.destination_location_display);
            if (dest) setToLocation(dest);
          }
          if (!vehicleNumber && matched.vehicle_number) {
            handleVehicleSelect(matched.vehicle_number);
          }
          if (!driverName && matched.driver_name) {
            const dName = matched.driver_name.trim();
            const dPhone = (matched.driver_phone || "").trim();
            const matchD = drivers.find((d) => d.name.trim().toLowerCase() === dName.toLowerCase());
            if (matchD) {
              setDriverId(String(matchD.id));
              setDriverName(matchD.name);
              setDriverPhone(matchD.phone || dPhone || "");
            } else {
              setDriverId(`lr-driver:${dName}`);
              setDriverName(dName);
              setDriverPhone(dPhone);
            }
          }
        }
      }
      next[index] = current;
      return next;
    });
  };

  const addUnloadingRow = () => {
    setUnloadingExpenses((prev) => [
      ...prev,
      {
        id: `unload-${Date.now()}`,
        lr_id: "",
        lr_no: "",
        pkg_count: "",
        gross_weight: "",
        charge_head: "Unloading Charges",
        narration: "",
        tds_applicable: false,
        inr_amount: "0",
      },
    ]);
  };

  const removeUnloadingRow = (index: number) => {
    if (unloadingExpenses.length <= 1) {
      setUnloadingExpenses([
        {
          id: `unload-${Date.now()}`,
          lr_id: "",
          lr_no: "",
          pkg_count: "",
          gross_weight: "",
          charge_head: "Unloading Charges",
          narration: "",
          tds_applicable: false,
          inr_amount: "0",
        },
      ]);
      return;
    }
    setUnloadingExpenses((prev) => prev.filter((_, i) => i !== index));
  };

  // -------------------------------------------------------------
  // FINANCIAL TOTALS CALCULATION
  // -------------------------------------------------------------
  const totalLoadingAmount = useMemo(() => {
    return loadingExpenses.reduce(
      (sum, row) => sum + (parseFloat(String(row.inr_amount)) || 0),
      0
    );
  }, [loadingExpenses]);

  const totalUnloadingAmount = useMemo(() => {
    return unloadingExpenses.reduce(
      (sum, row) => sum + (parseFloat(String(row.inr_amount)) || 0),
      0
    );
  }, [unloadingExpenses]);

  const totalGrossExpenses = useMemo(() => {
    const base = parseFloat(baseHireRate) || 0;
    return base + totalLoadingAmount + totalUnloadingAmount;
  }, [baseHireRate, totalLoadingAmount, totalUnloadingAmount]);

  const calculatedTdsAmount = useMemo(() => {
    if (tdsAmountInput !== "") {
      return parseFloat(tdsAmountInput) || 0;
    }
    if (tdsRate > 0 && totalGrossExpenses > 0) {
      return Math.round((totalGrossExpenses * (tdsRate / 100)) * 100) / 100;
    }
    return 0;
  }, [tdsAmountInput, tdsRate, totalGrossExpenses]);

  const netPayable = useMemo(() => {
    return Math.max(0, totalGrossExpenses - calculatedTdsAmount);
  }, [totalGrossExpenses, calculatedTdsAmount]);

  const balanceAmount = useMemo(() => {
    const adv = parseFloat(advancePaid) || 0;
    return Math.max(0, netPayable - adv);
  }, [netPayable, advancePaid]);

  // Open Create Drawer
  const openCreateDrawer = () => {
    fetchMasterData();
    setEditingId(null);
    const activeOfficeData = getActiveOffice();
    if (activeOfficeData) {
      setActiveOfficeState(activeOfficeData);
    }

    let officeToUse = "";
    if (activeOfficeData && activeOfficeData.id && activeOfficeData.id > 0) {
      officeToUse = String(activeOfficeData.id);
    } else if (branches.length > 0) {
      const ho = branches.find((b) => b.is_head_office) || branches[0];
      officeToUse = String(ho.id);
    } else if (issuingOfficeId) {
      officeToUse = issuingOfficeId;
    }

    if (officeToUse) {
      setIssuingOfficeId(officeToUse);
      autoFillSeriesAndHCNo(officeToUse, branches);
    }
    setChallanDate(new Date().toISOString().split("T")[0]);
    setSelectedLrId("");
    setFromLocation("");
    setToLocation("");
    setVehicleNumber("");
    setDriverId("");
    setDriverName("");
    setDriverPhone("");
    setOwnerId("");
    setVendorId("");
    setTdsCategory("");
    setTdsRate(0);
    setTdsAmountInput("");
    setBaseHireRate("");
    setAdvancePaid("");
    setVendorRefNo("");
    setRemarks("");
    setLoadingExpenses([
      {
        id: "load-1",
        lr_id: "",
        lr_no: "",
        pkg_count: "",
        gross_weight: "",
        charge_head: "Loading Charges",
        narration: "",
        tds_applicable: false,
        inr_amount: "0",
      },
    ]);
    setUnloadingExpenses([
      {
        id: "unload-1",
        lr_id: "",
        lr_no: "",
        pkg_count: "",
        gross_weight: "",
        charge_head: "Unloading Charges",
        narration: "",
        tds_applicable: false,
        inr_amount: "0",
      },
    ]);
    setIsDrawerOpen(true);
  };

  // Open Edit Drawer
  const openEditDrawer = (row: HireChallanRecord) => {
    fetchMasterData();
    setEditingId(row.id);
    setIssuingOfficeId(row.issuing_office_id ? String(row.issuing_office_id) : "");
    setSelectedSeriesId(row.hc_series_id ? String(row.hc_series_id) : "");
    setChallanNumber(row.challan_number || "");
    setSelectedLrId(row.lr_id ? String(row.lr_id) : "");
    setFromLocation(row.from_location || "");
    setToLocation(row.to_location || "");
    setChallanDate(row.challan_date ? row.challan_date.split("T")[0] : new Date().toISOString().split("T")[0]);
    setVehicleNumber(row.vehicle_number || "");
    setDriverId(row.driver_id ? String(row.driver_id) : (row.driver_name ? `lr-driver:${row.driver_name}` : ""));
    setDriverName(row.driver_name || "");
    setDriverPhone(row.driver_phone || "");
    setOwnerId(row.owner_id ? String(row.owner_id) : "");
    setVendorId(row.vendor_id ? String(row.vendor_id) : "");
    setTdsCategory(row.tds_category || "");
    setTdsRate(row.tds_rate ? parseFloat(String(row.tds_rate)) : 0);
    setTdsAmountInput(row.tds_amount ? String(row.tds_amount) : "");
    setAdvancePaid(row.advance_amount ? String(row.advance_amount) : "");
    setVendorRefNo(row.vendor_ref_no || "");
    setRemarks(row.remarks || "");

    const loadSum = (row.loading_expenses || []).reduce(
      (s: number, r: any) => s + (parseFloat(String(r.inr_amount || r.amount)) || 0),
      0
    );
    const unloadSum = (row.unloading_expenses || []).reduce(
      (s: number, r: any) => s + (parseFloat(String(r.inr_amount || r.amount)) || 0),
      0
    );
    const grossRate = parseFloat(String(row.hire_rate)) || 0;
    if (grossRate > (loadSum + unloadSum)) {
      setBaseHireRate(String(grossRate - (loadSum + unloadSum)));
    } else {
      setBaseHireRate("");
    }

    if (row.loading_expenses && row.loading_expenses.length > 0) {
      setLoadingExpenses(row.loading_expenses);
    } else {
      setLoadingExpenses([
        {
          id: "load-1",
          lr_id: "",
          lr_no: "",
          pkg_count: "",
          gross_weight: "",
          charge_head: "Loading Charges",
          narration: "",
          tds_applicable: false,
          inr_amount: "",
        },
      ]);
    }

    if (row.unloading_expenses && row.unloading_expenses.length > 0) {
      setUnloadingExpenses(row.unloading_expenses);
    } else {
      setUnloadingExpenses([
        {
          id: "unload-1",
          lr_id: "",
          lr_no: "",
          pkg_count: "",
          gross_weight: "",
          charge_head: "Unloading Charges",
          narration: "",
          tds_applicable: false,
          inr_amount: "",
        },
      ]);
    }

    setIsDrawerOpen(true);
  };

  // -------------------------------------------------------------
  // SUBMIT HANDLER
  // -------------------------------------------------------------
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    let effectiveOfficeId = issuingOfficeId;
    if (!effectiveOfficeId) {
      const active = getActiveOffice();
      if (active && active.id && active.id > 0) {
        effectiveOfficeId = String(active.id);
        setIssuingOfficeId(effectiveOfficeId);
      } else if (branches.length > 0) {
        const ho = branches.find((b) => b.is_head_office) || branches[0];
        effectiveOfficeId = String(ho.id);
        setIssuingOfficeId(effectiveOfficeId);
      }
    }

    if (!editingId && (!isSeriesConfigured || !challanNumber.trim())) {
      toast.success("Hire Challan cannot be saved because no series is configured for this issuing office. Please setup or import the series in Settings > Series Master.");
      return;
    }

    if (!effectiveOfficeId) {
      toast.warning("No active issuing office / branch found. Please ensure an active office is configured.");
      return;
    }
    if (!challanNumber.trim()) {
      toast.error("Hire Challan number is missing. Please ensure a series is configured in Settings > Series Master.");
      return;
    }
    if (!fromLocation.trim()) {
      toast.warning("Please specify the 'From' location.");
      scrollToMissedField("fromLocation");
      return;
    }
    if (!toLocation.trim()) {
      toast.warning("Please specify the 'To' location.");
      scrollToMissedField("toLocation");
      return;
    }
    if (!vehicleNumber.trim()) {
      toast.warning("Please enter or select a Vehicle Number.");
      scrollToMissedField("vehicleNumber");
      return;
    }
    const normVeh = vehicleNumber.replace(/[\s-]/g, "").toUpperCase();
    const selLr = lrs.find((item) => String(item.id) === selectedLrId);
    if (companyVehicleNums.has(normVeh) || selLr?.vehicle_source === "COMPANY") {
      toast.error("This is a Company-Owned Vehicle. Hire Challan is only for Market Vehicles — use Own Truck Challan (OTC).");
      return;
    }
    if (!driverName) {
      toast.warning("Please select a Driver.");
      return;
    }
    if (!ownerId && !vendorId) {
      toast.warning("Please select a Vendor or Vehicle Owner.");
      return;
    }

    setIsSubmitting(true);
    try {
      const primaryLrId =
        loadingExpenses[0]?.lr_id || unloadingExpenses[0]?.lr_id || undefined;

      const parsedDriverId =
        driverId && !driverId.startsWith("lr-driver:") && !isNaN(parseInt(driverId, 10))
          ? parseInt(driverId, 10)
          : undefined;

      const payload = {
        challan_number: challanNumber.trim(),
        issuing_office_id: parseInt(effectiveOfficeId, 10),
        hc_series_id: selectedSeriesId ? parseInt(selectedSeriesId, 10) : undefined,
        challan_date: challanDate,
        lr_id: primaryLrId ? parseInt(String(primaryLrId), 10) : undefined,
        vehicle_number: vehicleNumber.trim().toUpperCase(),
        owner_id: ownerId ? parseInt(ownerId, 10) : (editingId ? null : undefined),
        vendor_id: vendorId ? parseInt(vendorId, 10) : (editingId ? null : undefined),
        driver_id: parsedDriverId,
        driver_name: driverName.trim() || undefined,
        driver_phone: driverPhone.trim() || undefined,
        from_location: fromLocation.trim(),
        to_location: toLocation.trim(),
        hire_rate: totalGrossExpenses,
        advance_amount: parseFloat(advancePaid) || 0,
        balance_amount: balanceAmount,
        tds_category: tdsCategory || undefined,
        tds_rate: tdsRate,
        tds_amount: calculatedTdsAmount,
        vendor_ref_no: vendorRefNo.trim() || undefined,
        detention_charge: 0,
        mamul_charges: 0,
        net_payable_amount: netPayable,
        loading_expenses: loadingExpenses.filter((r) => (parseFloat(String(r.inr_amount)) || 0) > 0 || r.lr_no),
        unloading_expenses: unloadingExpenses.filter((r) => (parseFloat(String(r.inr_amount)) || 0) > 0 || r.lr_no),
        remarks: remarks.trim() || undefined,
      };

      if (editingId) {
        await apiClient(`/api/v1/transport/hire-challans/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        toast.success(`Hire Challan ${challanNumber} updated successfully!`);
      } else {
        await apiClient("/api/v1/transport/hire-challans", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        toast.success(`Hire Challan ${challanNumber} issued successfully!`);
      }

      setIsDrawerOpen(false);
      setEditingId(null);

      // Reload records list smoothly in background
      await fetchChallans(true);
    } catch (err: any) {
      toast.error(err.message || "Failed to save hire challan.");
    } finally {
      setIsSubmitting(false);
    }
  };

  // KPI Calculations
  const stats = useMemo(() => {
    const total = data.length;
    const inTransit = data.filter((d) => d.status === "TRANSIT" || d.status === "IN_TRANSIT" || d.status === "ISSUED").length;
    const pendingSettlement = data.filter((d) => parseFloat(String(d.balance_amount)) > 0 && d.status !== "SETTLED" && d.status !== "CANCELLED").length;
    const totalHireValue = data.reduce((acc, d) => acc + (parseFloat(String(d.hire_rate)) || 0), 0);
    return { total, inTransit, pendingSettlement, totalHireValue };
  }, [data]);

  // Filtered Records for Table
  const filteredData = useMemo(() => {
    return data.filter((item) => {
      if (statusFilter !== "ALL" && item.status !== statusFilter) return false;
      if (searchTerm) {
        const term = searchTerm.toLowerCase();
        const matchesNo = item.challan_number.toLowerCase().includes(term);
        const matchesVeh = (item.vehicle_number || "").toLowerCase().includes(term);
        const matchesDriver = (item.driver_name || "").toLowerCase().includes(term);
        const matchesOwner = (item.vendor_name || item.owner_name || "").toLowerCase().includes(term);
        const matchesOffice = (item.issuing_office_name || "").toLowerCase().includes(term);
        if (!matchesNo && !matchesVeh && !matchesDriver && !matchesOwner && !matchesOffice) {
          return false;
        }
      }
      return true;
    });
  }, [data, statusFilter, searchTerm]);

  // Table Columns
  const columns: ColumnDef<HireChallanRecord>[] = [
    {
      key: "challan_number",
      header: "Challan Number",
      sortable: true,
      minWidth: "140px",
      defaultVisible: true,
      cell: (row) => (
        <button
          type="button"
          onClick={() => setSelectedChallanDetail(row)}
          className="font-mono font-bold text-slate-900 dark:text-white hover:text-indigo-600 transition-colors text-xs text-left cursor-pointer"
          title="Click to view & print challan"
        >
          {row.challan_number}
        </button>
      ),
    },
    {
      key: "challan_date",
      header: "Challan Date",
      sortable: true,
      minWidth: "115px",
      defaultVisible: true,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300 whitespace-nowrap">
          {formatDate(row.challan_date)}
        </span>
      ),
    },
    {
      key: "issuing_office_code",
      header: "Issuing Office",
      sortable: true,
      minWidth: "120px",
      defaultVisible: true,
      cell: (row) => (
        row.issuing_office_code || row.issuing_office_name ? (
          <span className="px-1.5 py-0.5 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 rounded text-[10px] font-semibold border border-slate-200 dark:border-slate-700">
            {row.issuing_office_code || row.issuing_office_name}
          </span>
        ) : "—"
      ),
    },
    {
      key: "status",
      header: "Status",
      align: "center",
      minWidth: "120px",
      defaultVisible: true,
      cell: (row) => <StatusBadge status={row.status} />,
    },
    {
      key: "vehicle_number",
      header: "Vehicle Number",
      sortable: true,
      minWidth: "130px",
      defaultVisible: true,
      cell: (row) => (
        <span className="font-mono font-bold uppercase text-slate-900 dark:text-white text-xs">
          {row.vehicle_number}
        </span>
      ),
    },
    {
      key: "vendor_name",
      header: "Vendor / Owner",
      sortable: true,
      minWidth: "160px",
      defaultVisible: true,
      cell: (row) => {
        const displayName = row.vendor_name || row.owner_name || "Direct Driver";
        return (
          <span className="text-xs text-slate-800 dark:text-slate-200 font-medium block truncate max-w-[180px]" title={displayName}>
            {displayName}
          </span>
        );
      },
    },
    {
      key: "driver_name",
      header: "Driver Name",
      minWidth: "130px",
      defaultVisible: true,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300">
          {row.driver_name || "—"}
        </span>
      ),
    },
    {
      key: "driver_phone",
      header: "Driver Phone",
      minWidth: "120px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-600 dark:text-slate-400">
          {row.driver_phone || "—"}
        </span>
      ),
    },
    {
      key: "from_location",
      header: ORIGIN_HUB_LABEL,
      sortable: true,
      minWidth: "130px",
      defaultVisible: true,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300">
          {row.from_location || "—"}
        </span>
      ),
    },
    {
      key: "to_location",
      header: DESTINATION_HUB_LABEL,
      sortable: true,
      minWidth: "130px",
      defaultVisible: true,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300">
          {row.to_location || "—"}
        </span>
      ),
    },
    {
      key: "hire_rate",
      header: "Agreed Rate",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "120px",
      defaultVisible: true,
      cell: (row) => (
        <span className="text-xs font-semibold text-slate-900 dark:text-slate-100 font-mono">
          {formatCurrency(row.hire_rate)}
        </span>
      ),
    },
    {
      key: "advance_amount",
      header: "Advance Paid",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "115px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300 font-mono">
          {formatCurrency(row.advance_amount)}
        </span>
      ),
    },
    {
      key: "balance_amount",
      header: "Balance Due",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "115px",
      defaultVisible: true,
      cell: (row) => (
        <span
          className={cn(
            "font-mono font-bold text-xs",
            parseFloat(String(row.balance_amount)) > 0
              ? "text-rose-600 dark:text-rose-400"
              : "text-emerald-600 dark:text-emerald-400"
          )}
        >
          {formatCurrency(row.balance_amount)}
        </span>
      ),
    },
    {
      key: "net_payable_amount",
      header: "Net Payable",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "120px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-700 dark:text-slate-300">
          {formatCurrency(row.net_payable_amount)}
        </span>
      ),
    },
    {
      key: "tds_amount",
      header: "TDS Amount",
      isNumeric: true,
      align: "right",
      minWidth: "110px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-600 dark:text-slate-400">
          {formatCurrency(row.tds_amount)}
        </span>
      ),
    },
    {
      key: "vendor_ref_no",
      header: "Vendor Ref No.",
      minWidth: "130px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-600 dark:text-slate-400">
          {row.vendor_ref_no || "—"}
        </span>
      ),
    },
    {
      key: "lr_number",
      header: "Linked LR",
      minWidth: "130px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-700 dark:text-slate-300">
          {row.lr_number || "—"}
        </span>
      ),
    },
  ];

  const actions: RowAction<HireChallanRecord>[] = [
    {
      label: "Print Preview",
      icon: <Printer className="w-3.5 h-3.5" />,
      onClick: (row) => setSelectedChallanDetail(row),
    },
    {
      label: "Edit Challan",
      icon: <Edit2 className="w-3.5 h-3.5" />,
      onClick: (row) => openEditDrawer(row),
    },
  ];

  return (
    <div className="space-y-6">
      {/* 1. Standard TMS PageHeader */}
      <PageHeader
        title="Hire Challans"
        description="Issue hire challans for market vehicles, track advances, and lorry balances."
        breadcrumbs={[
          { label: "Transport", href: "/transport/jobs" },
          { label: "Hire Challans" },
        ]}
        primaryAction={{
          label: "Issue Hire Challan",
          icon: <Plus className="w-3.5 h-3.5" />,
          onClick: openCreateDrawer,
        }}
      />

      {/* 2. Standard TMS KPI Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Total Hire Challans"
          value={isInitialLoading && data.length === 0 ? "..." : stats.total.toLocaleString()}
          subtext="Issued lorry contracts"
          icon={<FileText className="w-4 h-4 text-indigo-600" />}
        />
        <KpiCard
          title="Active In Transit"
          value={isInitialLoading && data.length === 0 ? "..." : stats.inTransit.toLocaleString()}
          subtext="Line-haul market trucks"
          icon={<Truck className="w-4 h-4 text-blue-600" />}
        />
        <KpiCard
          title="Pending Balances"
          value={isInitialLoading && data.length === 0 ? "..." : stats.pendingSettlement.toLocaleString()}
          subtext="Lorry balances awaiting payout"
          icon={<Clock className="w-4 h-4 text-amber-600" />}
        />
        <KpiCard
          title="Total Lorry Hire"
          value={isInitialLoading && data.length === 0 ? "..." : formatCurrency(stats.totalHireValue)}
          subtext="Cumulative agreed hire & expenses"
          icon={<IndianRupee className="w-4 h-4 text-emerald-600" />}
        />
      </div>

      {/* 3. Filter Bar & Data Table */}
      <FilterBar
        searchValue={searchTerm}
        onSearchChange={setSearchTerm}
        searchPlaceholder="Search challan number, vehicle, driver, vendor..."
        filters={[
          {
            id: "status",
            label: "Filter Status",
            value: statusFilter,
            onChange: setStatusFilter,
            options: [
              { label: "All Statuses", value: "ALL" },
              { label: "Draft", value: "DRAFT" },
              { label: "Issued", value: "ISSUED" },
              { label: "In Transit", value: "TRANSIT" },
              { label: "Settled", value: "SETTLED" },
              { label: "Cancelled", value: "CANCELLED" },
            ],
          },
        ]}
        onClear={() => {
          setSearchTerm("");
          setStatusFilter("ALL");
        }}
      />

      <DataTable
        tableId="hire_challans_table"
        columns={columns}
        data={filteredData}
        actions={actions}
        searchable={false}
        isLoading={isInitialLoading && data.length === 0}
        isError={isError && data.length === 0}
        errorMessage={errorMessage}
        onRetry={() => fetchChallans(false)}
        toolbarExtra={
          <Button
            variant="secondary"
            size="sm"
            onClick={() => fetchChallans(true)}
            disabled={isRefreshing || isInitialLoading}
            className="gap-1.5 text-xs text-slate-600 rounded-xl"
            title="Refresh list"
          >
            <RotateCw className={cn("w-3.5 h-3.5", isRefreshing && "animate-spin text-indigo-600")} />
            <span>{isRefreshing ? "Refreshing..." : "Refresh"}</span>
          </Button>
        }
        emptyMessage={
          searchTerm || statusFilter !== "ALL"
            ? "No Matching Hire Challans"
            : "No Hire Challans Found"
        }
        emptySubtext={
          searchTerm || statusFilter !== "ALL"
            ? "Try adjusting your search terms or filters to find what you're looking for."
            : "Issue a hire challan for market fleet vehicles to record contracts and advance settlements."
        }
        emptyAction={
          searchTerm || statusFilter !== "ALL"
            ? {
                label: "Clear Filters",
                onClick: () => {
                  setSearchTerm("");
                  setStatusFilter("ALL");
                },
              }
            : {
                label: "Issue Hire Challan",
                onClick: openCreateDrawer,
              }
        }
      />

      {/* 4. Standard TMS EntityDrawer (Opens as clean in-app workspace tab, exactly like LR Booking & Invoicing) */}
      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={() => {
          setIsDrawerOpen(false);
          setEditingId(null);
        }}
        title={editingId ? `Edit Hire Challan: ${challanNumber}` : "Issue Hire Challan"}
        description={
          editingId
            ? "Update commercial terms, transit route, and expense breakdown for this vehicle contract."
            : "Issue a market truck hire challan with automated branch numbering and loading/unloading expenses."
        }
        width="full"
      >
        {/* Office & Series Context Banner */}
        <div className="mb-4 p-3.5 rounded-xl bg-gradient-to-r from-indigo-50/90 to-purple-50/70 dark:from-[#171928] dark:to-[#1B1728] border border-indigo-200/80 dark:border-[#2E3150] text-indigo-950 dark:text-indigo-200 text-xs shadow-2xs space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1">
                <Lock className="w-3.5 h-3.5 text-slate-500" />
                Selected Branch:
              </span>
              <span className="font-bold text-indigo-800 dark:text-indigo-300 bg-white dark:bg-[#10121D] px-2 py-0.5 rounded border border-indigo-200 dark:border-[#383C66]">
                {currentOfficeDisplay}
              </span>
            </div>
            {activeSeriesRange && (
              <div className="font-mono text-slate-600 dark:text-slate-400 text-[11px]">
                Active Booklet: <span className="font-bold text-slate-900 dark:text-white">{activeSeriesRange.prefix}[{activeSeriesRange.starting_number} – {activeSeriesRange.end_number || "..."}]</span>
              </div>
            )}
          </div>
          {activeSeriesRange && (
            <div className="flex items-center justify-between text-[11px] pt-1 border-t border-indigo-100 dark:border-[#272A42] text-slate-600 dark:text-slate-400">
              <span>{activeSeriesRange.used_count}{" "}vouchers recorded</span>
              <span className="font-bold text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-900/60">
                {activeSeriesRange.available_count}{" "}leaves available
              </span>
            </div>
          )}
        </div>

        {!editingId && !isSeriesConfigured && (
          <div className="mb-4 p-4 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-300 dark:border-amber-900/60 text-amber-900 dark:text-amber-200 text-xs shadow-2xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-start gap-2.5">
              <AlertCircle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
              <div>
                <h4 className="font-bold text-amber-900 dark:text-amber-100">Series Not Configured for this Office</h4>
                <p className="text-amber-700 dark:text-amber-300 mt-0.5">
                  No Hire Challan series is configured for <span className="font-semibold">{currentOfficeDisplay}</span>. You cannot issue a hire challan until a series is configured or imported in Settings.
                </p>
              </div>
            </div>
            <Button
              type="button"
              size="sm"
              variant="outline"
              className="bg-white dark:bg-[#1A1823] border-amber-300 dark:border-amber-800/80 text-amber-900 dark:text-amber-300 hover:bg-amber-100 dark:hover:bg-amber-900/50 shrink-0 font-semibold"
              onClick={() => router.push("/settings/series-master")}
            >
              Setup Series in Master
            </Button>
          </div>
        )}

        {/* Structured Form Container */}
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Section 1: Numbering & Branch Scoping */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-4">
            <div className="border-b border-slate-100 pb-2.5">
              <h3 className="text-sm font-bold text-slate-900">
                1. Branch &amp; Sequence Allocation
              </h3>
              <p className="text-xs text-slate-500">
                Issuing office is automatically linked to your current active office. Sequence and booklet numbering are allocated accordingly.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {/* Issuing Office */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700 flex items-center justify-between">
                  <span>
                    Issuing Office <span className="text-rose-500">*</span>
                  </span>
                  <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">
                    <Lock className="w-2.5 h-2.5 text-slate-500" /> Current Office
                  </span>
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <Building2 className="w-4 h-4 text-slate-400" />
                  </div>
                  <input
                    type="text"
                    readOnly
                    tabIndex={-1}
                    value={currentOfficeDisplay}
                    aria-label="Issuing Office"
                    className="w-full h-10 pl-9 pr-9 text-xs sm:text-sm font-semibold rounded-xl border border-slate-200 bg-slate-100/90 text-slate-800 cursor-not-allowed select-none focus:outline-none shadow-2xs"
                  />
                  <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                    <Lock className="w-4 h-4 text-slate-400" />
                  </div>
                </div>
                <span className="text-[11px] text-slate-400 block">
                  Autofetched from current active issuing office and locked.
                </span>
              </div>

              {/* HC Series */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700 flex items-center justify-between">
                  <span>
                    HC Series <span className="text-rose-500">*</span>
                  </span>
                  {seriesOptions.length <= 1 && (
                    <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">
                      <Lock className="w-2.5 h-2.5 text-slate-500" /> Frozen
                    </span>
                  )}
                </label>
                <select
                  value={selectedSeriesId}
                  disabled={Boolean(editingId) || seriesOptions.length <= 1}
                  onChange={(e) => handleSeriesChange(e.target.value)}
                  className={cn(
                    "w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs cursor-pointer",
                    (Boolean(editingId) || seriesOptions.length <= 1) && "bg-slate-100/90 text-slate-600 cursor-not-allowed select-none"
                  )}
                >
                  {seriesOptions.map((opt: any) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
                <span className="text-[11px] text-slate-400 block">
                  {seriesOptions.length <= 1
                    ? "Single series configured for this office (Frozen / Read-only)."
                    : "Select series to allocate sequence."}
                </span>
              </div>

              {/* HC No */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700 flex items-center justify-between">
                  <span>
                    HC No <span className="text-rose-500">*</span>
                  </span>
                  <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">
                    <Lock className="w-2.5 h-2.5 text-slate-500" /> Auto / Locked
                  </span>
                </label>
                <div className="relative">
                  <input
                    type="text"
                    readOnly
                    disabled
                    value={challanNumber || ""}
                    placeholder={isSeriesConfigured ? "" : "Not configured (Setup in Series Master)"}
                    className="w-full h-10 pl-3.5 pr-9 text-xs sm:text-sm font-mono font-bold rounded-xl border border-slate-200 bg-slate-100/90 text-slate-800 cursor-not-allowed select-none focus:outline-none shadow-2xs"
                  />
                  <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                    <Lock className="w-4 h-4 text-slate-400" />
                  </div>
                </div>
                <span className="text-[11px] text-slate-400 block">
                  {challanNumber
                    ? `Allocated sequence number: ${challanNumber}`
                    : "No series configured for this office. Must be set up in Settings."}
                </span>
              </div>

              {/* Challan Date */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  Challan Date <span className="text-rose-500">*</span>
                </label>
                <input
                  type="date"
                  required
                  value={challanDate}
                  onChange={(e) => setChallanDate(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
                />
              </div>

              {/* Select LR */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  Select Lorry Receipt (LR)
                </label>
                <SearchableSelect
                  value={selectedLrId}
                  onChange={(value) => handleLrSelect(String(value))}
                  options={lrOptions}
                  placeholder="Select LR to auto-fill route and vehicle details"
                  searchPlaceholder="Search LR number, route, or vehicle..."
                />
              </div>

              {/* Vendor Ref. No. */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  Vendor Ref. No.
                </label>
                <input
                  type="text"
                  value={vendorRefNo}
                  onChange={(e) => setVendorRefNo(e.target.value)}
                  placeholder="Enter vendor reference number"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
                />
              </div>
            </div>
          </div>

          {/* Section 2: Commercial Parties & Transit Corridor */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-4">
            <div className="border-b border-slate-100 pb-2.5">
              <h3 className="text-sm font-bold text-slate-900">
                2. Commercial Parties &amp; Transit Corridor
              </h3>
              <p className="text-xs text-slate-500">
                Specify origin, destination, vehicle, driver, and vendor owner details.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {/* Origin Hub */}
              <div id="form-group-fromLocation" data-field-name="fromLocation" className="space-y-1.5 scroll-mt-28 transition-all duration-200">
                <label className="block text-xs font-semibold text-slate-700">
                  {ORIGIN_HUB_LABEL} <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  id="fromLocation"
                  name="fromLocation"
                  required
                  value={fromLocation}
                  onChange={(value) => setFromLocation(String(value))}
                  options={locationOptions}
                  onSearch={searchLocationOptions}
                  placeholder={`Select ${ORIGIN_HUB_LABEL.toLowerCase()}`}
                  searchPlaceholder={`Search ${ORIGIN_HUB_LABEL.toLowerCase()}...`}
                />
              </div>

              {/* Destination Hub */}
              <div id="form-group-toLocation" data-field-name="toLocation" className="space-y-1.5 scroll-mt-28 transition-all duration-200">
                <label className="block text-xs font-semibold text-slate-700">
                  {DESTINATION_HUB_LABEL} <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  id="toLocation"
                  name="toLocation"
                  required
                  value={toLocation}
                  onChange={(value) => setToLocation(String(value))}
                  options={locationOptions}
                  onSearch={searchLocationOptions}
                  placeholder={`Select ${DESTINATION_HUB_LABEL.toLowerCase()}`}
                  searchPlaceholder={`Search ${DESTINATION_HUB_LABEL.toLowerCase()}...`}
                />
              </div>

              {/* Vehicle No */}
              <div id="form-group-vehicleNumber" data-field-name="vehicleNumber" className="space-y-1.5 scroll-mt-28 transition-all duration-200">
                <label className="block text-xs font-semibold text-slate-700">
                  Vehicle No <span className="text-rose-500">*</span>
                </label>
                <SearchableSelect
                  id="vehicleNumber"
                  name="vehicleNumber"
                  required
                  value={vehicleNumber}
                  onChange={(value) => handleVehicleSelect(String(value))}
                  options={vehicleOptions}
                  placeholder="Select vehicle number"
                  searchPlaceholder="Search vehicle number..."
                />
                {(() => {
                  const normV = vehicleNumber.replace(/[\s-]/g, "").toUpperCase();
                  const selLrObj = lrs.find((item) => String(item.id) === selectedLrId);
                  if ((vehicleNumber && companyVehicleNums.has(normV)) || selLrObj?.vehicle_source === "COMPANY") {
                    return (
                      <div className="mt-1.5 rounded-lg border border-amber-300 bg-amber-50 px-3 py-2 text-xs text-amber-800 flex items-center justify-between gap-2">
                        <span>
                          Own Company Vehicle detected. Market Hire Challan cannot be used — use <strong>Own Truck Challan (OTC)</strong> instead.
                        </span>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() => router.push(`/transport/own-truck-challan${selectedLrId ? `?lr_id=${selectedLrId}` : ""}`)}
                          className="h-7 text-[11px] border-amber-400 bg-white hover:bg-amber-100 text-amber-900 shrink-0"
                        >
                          Open OTC
                        </Button>
                      </div>
                    );
                  }
                  return null;
                })()}
              </div>

              {/* Driver Name with standardized pale purple '+' */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  Driver Name <span className="text-rose-500">*</span>
                </label>
                <div className="flex items-center gap-2">
                  <SearchableSelect
                    value={driverId}
                    onChange={(value) => handleDriverSelect(String(value))}
                    options={driverOptions}
                    placeholder="Select driver"
                    searchPlaceholder="Search driver name or phone..."
                    required
                  />

                  <button
                    type="button"
                    onClick={() =>
                      openMasterTab({
                        type: "driver",
                        title: "Add Driver",
                        onSuccess: handleDriverCreated,
                      })
                    }
                    title="Add Driver in new TMS tab"
                    aria-label="Add Driver"
                    className="w-10 h-10 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200/80 rounded-xl flex items-center justify-center shrink-0 shadow-2xs transition-colors cursor-pointer"
                  >
                    <Plus className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {/* Vendor / Owner */}
              <div className="space-y-1.5 md:col-span-2">
                <label className="block text-xs font-semibold text-slate-700">
                  Vendor / Vehicle Owner <span className="text-rose-500">*</span>
                </label>
                <div className="flex items-center gap-2">
                  <SearchableSelect
                    value={vendorId ? `vendor:${vendorId}` : ownerId ? `owner:${ownerId}` : ""}
                    onChange={(value) => handlePartySelect(String(value))}
                    options={partyOptions}
                    required
                    placeholder="Select vendor or vehicle owner"
                    searchPlaceholder="Search vendor, owner, PAN, or phone..."
                  />
                  <button
                    type="button"
                    onClick={() =>
                      openMasterTab({
                        type: "vehicle_owner",
                        title: "Add Vehicle Owner",
                        onSuccess: (newO) => {
                          setOwners((prev) => [
                            {
                              id: Number(newO.id),
                              name: newO.owner_name || newO.name || newO.label,
                              pan: newO.pan_number || newO.pan,
                            },
                            ...prev,
                          ]);
                          setOwnerId(String(newO.id));
                          setVendorId("");
                        },
                      })
                    }
                    title="Add Vehicle Owner in new TMS tab"
                    aria-label="Add Vehicle Owner"
                    className="w-10 h-10 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200/80 rounded-xl flex items-center justify-center shrink-0 shadow-2xs transition-colors cursor-pointer"
                  >
                    <Plus className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Section 3: Loading Expenses Table */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-3">
            <div className="flex items-center justify-between border-b border-slate-100 pb-2.5">
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  3. Loading Expenses
                </h3>
                <p className="text-xs text-slate-500">
                  Select linked GR/LR consignment to auto-fill package count and gross weight.
                </p>
              </div>
              <span className="text-xs font-mono font-semibold text-indigo-700 bg-indigo-50 px-2.5 py-1 rounded-lg border border-indigo-200">
                Subtotal: {formatCurrency(totalLoadingAmount)}
              </span>
            </div>

            <div className="overflow-x-auto border border-slate-200 rounded-xl">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50/80 text-slate-600 font-semibold border-b border-slate-200">
                    <th className="py-2.5 px-3 min-w-[160px]">GR/LR No</th>
                    <th className="py-2.5 px-3 min-w-[120px]">Package Count</th>
                    <th className="py-2.5 px-3 min-w-[130px]">Gross Weight (MT)</th>
                    <th className="py-2.5 px-3 min-w-[160px]">Charge Head</th>
                    <th className="py-2.5 px-3 min-w-[180px]">Narration</th>
                    <th className="py-2.5 px-3 w-16 text-center">TDS</th>
                    <th className="py-2.5 px-3 w-32 text-right">INR Amount</th>
                    <th className="py-2.5 px-2 w-10 text-center"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 bg-white">
                  {loadingExpenses.map((row, idx) => (
                    <tr key={row.id || idx} className="hover:bg-slate-50/50">
                      {/* GR/LR No */}
                      <td className="py-2 px-2.5">
                        <select
                          value={row.lr_no || ""}
                          onChange={(e) => updateLoadingRow(idx, "lr_no", e.target.value)}
                          className="w-full h-8 px-2 text-xs rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        >
                          <option value="">- Select GR/LR -</option>
                          {row.lr_no && !lrs.some((l) => l.lr_number === row.lr_no) && (
                            <option value={row.lr_no}>{row.lr_no}</option>
                          )}
                          {lrs.map((lr) => (
                            <option key={lr.id} value={lr.lr_number}>
                              {lr.lr_number} ({lr.package_count || 0} pkgs)
                            </option>
                          ))}
                        </select>
                      </td>

                      {/* Pkg Ct. */}
                      <td className="py-2 px-2.5">
                        <input
                          type="number"
                          value={row.pkg_count || ""}
                          onChange={(e) => updateLoadingRow(idx, "pkg_count", e.target.value)}
                          placeholder="0"
                          className="w-full h-8 px-2 text-xs font-mono rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* Gross Wt */}
                      <td className="py-2 px-2.5">
                        <input
                          type="text"
                          value={row.gross_weight || ""}
                          onChange={(e) => updateLoadingRow(idx, "gross_weight", e.target.value)}
                          placeholder="0.00"
                          className="w-full h-8 px-2 text-xs font-mono rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* Charge Head */}
                      <td className="py-2 px-2.5">
                        <select
                          value={row.charge_head || "Loading Charges"}
                          onChange={(e) => updateLoadingRow(idx, "charge_head", e.target.value)}
                          className="w-full h-8 px-2 text-xs rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        >
                          {availableChargeHeads.map((head) => (
                            <option key={head} value={head}>
                              {head}
                            </option>
                          ))}
                        </select>
                      </td>

                      {/* Narration */}
                      <td className="py-2 px-2.5">
                        <input
                          type="text"
                          value={row.narration || ""}
                          onChange={(e) => updateLoadingRow(idx, "narration", e.target.value)}
                          placeholder="Remarks / notes"
                          className="w-full h-8 px-2 text-xs rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* TDS Checkbox */}
                      <td className="py-2 px-2.5 text-center">
                        <input
                          type="checkbox"
                          checked={Boolean(row.tds_applicable)}
                          onChange={(e) => updateLoadingRow(idx, "tds_applicable", e.target.checked)}
                          className="w-4 h-4 text-indigo-600 border-slate-300 rounded focus:ring-indigo-500"
                        />
                      </td>

                      {/* INR Amount */}
                      <td className="py-2 px-2.5 text-right">
                        <input
                          type="number"
                          step="any"
                          value={row.inr_amount !== undefined && row.inr_amount !== null ? row.inr_amount : ""}
                          onChange={(e) => updateLoadingRow(idx, "inr_amount", e.target.value)}
                          placeholder="0.00"
                          className="w-full h-8 px-2 text-xs font-mono font-semibold text-right rounded-lg border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* Delete Row */}
                      <td className="py-2 px-1.5 text-center">
                        <button
                          type="button"
                          onClick={() => removeLoadingRow(idx)}
                          className="text-slate-400 hover:text-rose-600 transition-colors p-1"
                          title="Remove line"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={addLoadingRow}
              className="text-xs text-indigo-700 border-indigo-200 hover:bg-indigo-50 flex items-center gap-1.5"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Loading Expense Line</span>
            </Button>
          </div>

          {/* Section 4: Unloading Expenses Table */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-3">
            <div className="flex items-center justify-between border-b border-slate-100 pb-2.5">
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  4. Unloading Expenses
                </h3>
                <p className="text-xs text-slate-500">
                  Unloading, hamali, and destination terminal delivery expenses.
                </p>
              </div>
              <span className="text-xs font-mono font-semibold text-indigo-700 bg-indigo-50 px-2.5 py-1 rounded-lg border border-indigo-200">
                Subtotal: {formatCurrency(totalUnloadingAmount)}
              </span>
            </div>

            <div className="overflow-x-auto border border-slate-200 rounded-xl">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50/80 text-slate-600 font-semibold border-b border-slate-200">
                    <th className="py-2.5 px-3 min-w-[160px]">GR/LR No</th>
                    <th className="py-2.5 px-3 min-w-[120px]">Package Count</th>
                    <th className="py-2.5 px-3 min-w-[130px]">Gross Weight (MT)</th>
                    <th className="py-2.5 px-3 min-w-[160px]">Charge Head</th>
                    <th className="py-2.5 px-3 min-w-[180px]">Narration</th>
                    <th className="py-2.5 px-3 w-16 text-center">TDS</th>
                    <th className="py-2.5 px-3 w-32 text-right">INR Amount</th>
                    <th className="py-2.5 px-2 w-10 text-center"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 bg-white">
                  {unloadingExpenses.map((row, idx) => (
                    <tr key={row.id || idx} className="hover:bg-slate-50/50">
                      {/* GR/LR No */}
                      <td className="py-2 px-2.5">
                        <select
                          value={row.lr_no || ""}
                          onChange={(e) => updateUnloadingRow(idx, "lr_no", e.target.value)}
                          className="w-full h-8 px-2 text-xs rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        >
                          <option value="">- Select GR/LR -</option>
                          {row.lr_no && !lrs.some((l) => l.lr_number === row.lr_no) && (
                            <option value={row.lr_no}>{row.lr_no}</option>
                          )}
                          {lrs.map((lr) => (
                            <option key={lr.id} value={lr.lr_number}>
                              {lr.lr_number} ({lr.package_count || 0} pkgs)
                            </option>
                          ))}
                        </select>
                      </td>

                      {/* Pkg Ct. */}
                      <td className="py-2 px-2.5">
                        <input
                          type="number"
                          value={row.pkg_count || ""}
                          onChange={(e) => updateUnloadingRow(idx, "pkg_count", e.target.value)}
                          placeholder="0"
                          className="w-full h-8 px-2 text-xs font-mono rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* Gross Wt */}
                      <td className="py-2 px-2.5">
                        <input
                          type="text"
                          value={row.gross_weight || ""}
                          onChange={(e) => updateUnloadingRow(idx, "gross_weight", e.target.value)}
                          placeholder="0.00"
                          className="w-full h-8 px-2 text-xs font-mono rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* Charge Head */}
                      <td className="py-2 px-2.5">
                        <select
                          value={row.charge_head || "Unloading Charges"}
                          onChange={(e) => updateUnloadingRow(idx, "charge_head", e.target.value)}
                          className="w-full h-8 px-2 text-xs rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        >
                          {availableChargeHeads.map((head) => (
                            <option key={head} value={head}>
                              {head}
                            </option>
                          ))}
                        </select>
                      </td>

                      {/* Narration */}
                      <td className="py-2 px-2.5">
                        <input
                          type="text"
                          value={row.narration || ""}
                          onChange={(e) => updateUnloadingRow(idx, "narration", e.target.value)}
                          placeholder="Remarks / notes"
                          className="w-full h-8 px-2 text-xs rounded-lg border border-slate-200 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* TDS Checkbox */}
                      <td className="py-2 px-2.5 text-center">
                        <input
                          type="checkbox"
                          checked={Boolean(row.tds_applicable)}
                          onChange={(e) => updateUnloadingRow(idx, "tds_applicable", e.target.checked)}
                          className="w-4 h-4 text-indigo-600 border-slate-300 rounded focus:ring-indigo-500"
                        />
                      </td>

                      {/* INR Amount */}
                      <td className="py-2 px-2.5 text-right">
                        <input
                          type="number"
                          step="any"
                          value={row.inr_amount !== undefined && row.inr_amount !== null ? row.inr_amount : ""}
                          onChange={(e) => updateUnloadingRow(idx, "inr_amount", e.target.value)}
                          placeholder="0.00"
                          className="w-full h-8 px-2 text-xs font-mono font-semibold text-right rounded-lg border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                        />
                      </td>

                      {/* Delete Row */}
                      <td className="py-2 px-1.5 text-center">
                        <button
                          type="button"
                          onClick={() => removeUnloadingRow(idx)}
                          className="text-slate-400 hover:text-rose-600 transition-colors p-1"
                          title="Remove line"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={addUnloadingRow}
              className="text-xs text-indigo-700 border-indigo-200 hover:bg-indigo-50 flex items-center gap-1.5"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Unloading Expense Line</span>
            </Button>
          </div>

          {/* Section 5: Commercial Terms, TDS & Advance Payment */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-4">
            <div className="border-b border-slate-100 pb-2.5">
              <h3 className="text-sm font-bold text-slate-900">
                5. Commercial Terms &amp; Balance Calculation
              </h3>
              <p className="text-xs text-slate-500">
                TDS deduction, advance payment, and final balance calculation.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {/* Base Freight */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  Base Freight (₹)
                </label>
                <input
                  type="number"
                  step="any"
                  value={baseHireRate}
                  onChange={(e) => setBaseHireRate(e.target.value)}
                  placeholder="0.00"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
                />
                <span className="text-[11px] text-slate-400 block">
                  Fixed lorry freight (optional).
                </span>
              </div>

              {/* TDS Category */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  TDS Category
                </label>
                <select
                  value={tdsCategory}
                  onChange={(e) => handleTdsCategoryChange(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs cursor-pointer"
                >
                  {TDS_CATEGORIES.map((c) => (
                    <option key={c.value} value={c.value}>
                      {c.label}
                    </option>
                  ))}
                </select>
                <span className="text-[11px] text-slate-400 block">
                  Applicable TDS tax section and standard rate.
                </span>
              </div>

              {/* TDS Amount */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  TDS Amount (₹)
                </label>
                <input
                  type="number"
                  step="any"
                  value={calculatedTdsAmount > 0 ? calculatedTdsAmount : ""}
                  onChange={(e) => setTdsAmountInput(e.target.value)}
                  placeholder="0.00"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-semibold rounded-xl border border-slate-200 bg-slate-100 text-slate-700 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
                />
                <span className="text-[11px] text-slate-400 block">
                  Auto-calculated from rate ({tdsRate}%).
                </span>
              </div>

              {/* Advance Paid */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700">
                  Advance Paid (₹)
                </label>
                <input
                  type="number"
                  step="any"
                  value={advancePaid}
                  onChange={(e) => setAdvancePaid(e.target.value)}
                  placeholder="0.00"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono rounded-xl border border-slate-200 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs"
                />
                <span className="text-[11px] text-slate-400 block">
                  Amount paid immediately to driver/owner.
                </span>
              </div>

              {/* Remarks */}
              <div className="space-y-1.5 col-span-full">
                <label className="block text-xs font-semibold text-slate-700">
                  Remarks / Operational Notes
                </label>
                <textarea
                  rows={3}
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  placeholder="Enter dispatch notes, transit handling instructions, or operational remarks..."
                  className="w-full px-3.5 py-2.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 bg-white text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 transition-all shadow-2xs resize-y"
                />
              </div>
            </div>

            {/* LIVE FINANCIAL BREAKDOWN BAR */}
            <div className="p-4 bg-slate-50 border border-slate-200 rounded-xl grid grid-cols-2 sm:grid-cols-4 md:grid-cols-6 gap-3 text-xs mt-3">
              <div>
                <span className="text-[10px] text-slate-500 uppercase block font-semibold">
                  Gross Lorry Hire
                </span>
                <span className="font-bold text-slate-900 text-sm">
                  {formatCurrency(totalGrossExpenses)}
                </span>
              </div>
              <div>
                <span className="text-[10px] text-slate-500 uppercase block font-semibold">
                  TDS Rate &amp; Amt
                </span>
                <span className="font-semibold text-slate-700">
                  {tdsRate}% · {formatCurrency(calculatedTdsAmount)}
                </span>
              </div>
              <div>
                <span className="text-[10px] text-slate-500 uppercase block font-semibold">
                  Net Payable
                </span>
                <span className="font-bold text-slate-900 text-sm">
                  {formatCurrency(netPayable)}
                </span>
              </div>
              <div>
                <span className="text-[10px] text-slate-500 uppercase block font-semibold">
                  Advance Paid
                </span>
                <span className="font-semibold text-slate-700">
                  {formatCurrency(advancePaid || 0)}
                </span>
              </div>
              <div className="col-span-2 bg-white px-3 py-1.5 rounded-lg border border-slate-200 flex items-center justify-between">
                <div>
                  <span className="text-[10px] text-rose-500 uppercase block font-bold">
                    Balance Due
                  </span>
                  <span className="font-bold text-rose-600 text-base font-mono">
                    {formatCurrency(balanceAmount)}
                  </span>
                </div>
                <div className="text-[11px] text-slate-400 text-right">
                  Status: <span className="font-semibold text-amber-600">Pending</span>
                </div>
              </div>
            </div>
          </div>

          {/* Form Actions Footer Card - Positioned cleanly at the end of the form */}
          <div className="bg-white border border-slate-200/90 rounded-2xl p-4 sm:p-5 flex items-center justify-between shadow-2xs mt-8">
            <div className="flex items-center gap-2 text-xs text-slate-500 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="hidden sm:inline">{editingId ? "Editing Hire Challan" : "Active Hire Challan Draft"}</span>
            </div>
            <div className="flex items-center gap-3">
              <Button
                type="button"
                variant="outline"
                size="md"
                onClick={() => {
                  setIsDrawerOpen(false);
                  setEditingId(null);
                }}
                disabled={isSubmitting}
                className="rounded-xl h-10 px-5 text-xs font-semibold cursor-pointer"
              >
                Cancel
              </Button>
              <Button
                type="submit"
                variant="primary"
                size="md"
                isLoading={isSubmitting}
                disabled={isSubmitting || (!editingId && (!isSeriesConfigured || !challanNumber.trim()))}
                className="rounded-xl h-10 px-6 text-xs font-semibold shadow-xs cursor-pointer"
              >
                {editingId ? "Save Changes" : "Issue Hire Challan"}
              </Button>
            </div>
          </div>
        </form>
      </EntityDrawer>

      {/* 5. CHALLAN DETAIL & PRINT VOUCHER MODAL */}
      <HireChallanViewModal
        isOpen={selectedChallanDetail !== null}
        challan={selectedChallanDetail}
        onClose={() => setSelectedChallanDetail(null)}
      />
    </div>
  );
}
