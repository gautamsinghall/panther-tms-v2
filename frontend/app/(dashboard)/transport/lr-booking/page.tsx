"use client";
import { toast, confirmModal } from "@/lib/toast";
import { normalizeIndianState } from "@/lib/states";

import React, { useState, useEffect, useMemo, useRef, useCallback } from "react";
import { createPortal } from "react-dom";
import {
  Plus,
  ArrowRight,
  Truck,
  Package,
  Warehouse,
  CheckCircle2,
  Send,
  Navigation,
  FileText,
  IndianRupee,
  Clock,
  Printer,
  Edit,
  MapPin,
  Building2,
  Lock,
  Layers,
  Sparkles,
  AlertCircle,
  Smartphone,
  FileSpreadsheet,
  ScanSearch,
  Check,
  RefreshCw,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { FilterBar } from "@/components/ui/filter-bar";
import { DataTable } from "@/components/tables/data-table";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { Form } from "@/components/forms/form";
import { StatusBadge } from "@/components/ui/badge";
import { FullValueText } from "@/components/ui/full-value-text";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { KpiCard } from "@/components/ui/kpi-card";
import { ColumnDef, RowAction } from "@/types/table";
import { FormSectionDef } from "@/types/form";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate, formatNumber, cn } from "@/lib/utils";
import { useRouter, useSearchParams } from "next/navigation";
import { Button } from "@/components/ui/button";
import { getActiveOffice, OfficeSummary, getStoredAuth, getStoredNavigation } from "@/lib/auth";
import { canAccessRoute } from "@/lib/permissions";
import { useWorkspaceTabs } from "@/lib/workspace-tabs-context";
import { LRViewModal, LRViewRecord } from "@/components/modals/lr-view-modal";
import { LRExcelImportModal } from "@/components/modals/lr-excel-import-modal";
import { JobOrderViewModal } from "@/components/modals/job-order-view-modal";
import { HireChallanViewModal } from "@/components/modals/hire-challan-view-modal";
import { TransportInvoicePrintModal } from "@/components/modals/transport-invoice-print-modal";
import { LRStatusDrawer } from "@/components/modals/lr-status-drawer";
import {
  LRInvoiceItemsTable,
  LRInvoiceItem,
  createEmptyInvoiceItem,
} from "@/components/forms/lr-invoice-items-table";
import { LinkedJobSummaryCard, LinkedJobData } from "@/components/cards/linked-job-summary-card";

interface LRRecord {
  id: number;
  lr_number: string;
  lr_date: string;
  lr_type?: string;
  space_sqft?: string | number | null;
  issuing_office_id?: number;
  issuing_office_name?: string;
  issuing_office_code?: string;
  job_id?: number;
  job_number?: string;
  booking_status?: string;
  dispatch_date?: string;
  appointment_date?: string;
  billing_customer_id?: number;
  billing_customer_name?: string;
  consigner_id: number;
  consigner_name?: string;
  consigner_address?: string;
  consignee_id: number;
  consignee_name?: string;
  consignee_address?: string;
  origin_location_id?: number;
  origin_city?: string;
  origin_location_display?: string;
  destination_location_id?: number;
  destination_city?: string;
  destination_location_display?: string;
  via?: string;
  vehicle_source: string;
  vehicle_number: string;
  vehicle_type?: string;
  company_vehicle_id?: number;
  market_vehicle_id?: number;
  driver_id?: number;
  driver_name?: string;
  driver_phone?: string;
  challan_id?: number;
  challan_number?: string;
  own_truck_challan_id?: number;
  otc_number?: string;
  financial_year?: string;
  eway_bill_number?: string;
  eway_bill_date?: string;
  eway_bill_expiry?: string;
  invoice_no?: string;
  invoice_date?: string;
  invoice_value?: string | number;
  cha_job_number?: string;
  package_count: number;
  packing_method_id?: number;
  packing_method_name?: string;
  actual_weight_mt: string | number;
  chargeable_weight_mt: string | number;
  bill_of_entry?: string;
  container_no?: string;
  seal_no?: string;
  load_type_id?: number;
  load_type?: string;
  load_type_name?: string;
  payment_type?: string;
  show_amounts_in_print?: boolean;
  eta?: string;
  shipment_status?: string;
  shipment_status_history?: any[];
  particulars?: string;
  remarks?: string;
  freight_rate?: string | number;
  freight_amount?: string | number;
  loading_charges?: string | number;
  unloading_charges?: string | number;
  other_charges?: string | number;
  total_freight_amount: string | number;
  advance_amount: string | number;
  balance_amount: string | number;
  status: string;
  lr_series_id?: number;
  challan_id?: number;
  challan_number?: string;
  is_billed?: boolean;
  invoice_id?: number;
  is_invoiced?: boolean;
  invoice_number?: string;
  invoice_items?: LRInvoiceItem[];
}

interface SelectOption {
  id: number;
  name?: string;
  vehicle_number?: string;
  vehicle_type?: string;
  title?: string;
  city_name?: string;
  job_number?: string;
  code?: string;
  address?: string;
  city?: string;
  state?: string;
  pincode?: string;
  is_active?: boolean;
  capacity_mt?: number | string;
  phone?: string;
  license_number?: string;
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

const STANDARD_VEHICLE_TYPES = [
  "Tata Prima 4028.S (14 Wheeler)",
  "BharatBenz 3528C (12 Wheeler)",
  "Eicher Pro 6028 (10 Wheeler)",
  "10 Wheeler (21 FT Open Body)",
  "32 FT Multi-Axle (MXL Close Body)",
  "32 FT Single-Axle (SXL Close Body)",
  "24 FT Container Body",
  "20 FT Close Body Container",
  "20 FT Open Body Trailer",
  "14 FT Canter / LCV",
  "Trailer 40 FT High Bed",
  "Trailer 50 FT Low Bed",
  "Tata Ace / Pickup",
];

export default function LRBookingPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [data, setData] = useState<LRRecord[]>([]);
  const [consigners, setConsigners] = useState<SelectOption[]>([]);
  const [consignees, setConsignees] = useState<SelectOption[]>([]);
  const [locations, setLocations] = useState<SelectOption[]>([]);
  const [jobs, setJobs] = useState<LinkedJobData[]>([]);
  const [billingCustomers, setBillingCustomers] = useState<SelectOption[]>([]);
  const [packingMethods, setPackingMethods] = useState<SelectOption[]>([]);
  const [loadTypes, setLoadTypes] = useState<SelectOption[]>([]);
  const [marketVehicles, setMarketVehicles] = useState<SelectOption[]>([]);
  const [companyVehicles, setCompanyVehicles] = useState<SelectOption[]>([]);
  const [drivers, setDrivers] = useState<SelectOption[]>([]);
  const [selectedVehicleNumber, setSelectedVehicleNumber] = useState<string>("");
  const currentFormValuesRef = useRef<Record<string, any>>({});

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
    return results.filter((location) => location.city_name).map((location) => ({
      label: [location.city_name, location.state, location.pincode].filter(Boolean).join(", "),
      value: String(location.id),
      subLabel: location.state,
      keywords: [location.pincode || ""],
    }));
  }, []);

  const searchTransitLocationOptions = useCallback(async (query: string) => {
    const results = await apiClient<Array<{ id: number; city_name: string; state?: string; pincode?: string }>>(
      `/api/v1/general/locations/search?q=${encodeURIComponent(query)}`
    );
    return Array.from(new Map(results.filter((location) => location.city_name).map((location) => [
      `${location.city_name}|${location.state}|${location.pincode}`,
      { label: [location.city_name, location.state, location.pincode].filter(Boolean).join(", "), value: location.city_name },
    ])).values());
  }, []);
  const [activeOffice, setActiveOfficeState] = useState<OfficeSummary | null>(null);

  const [isLoading, setIsLoading] = useState(true);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Filters & Search
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  useEffect(() => {
    const requestedRecord = searchParams.get("search");
    if (requestedRecord) setSearchTerm(requestedRecord);
    const requestedStatus = searchParams.get("status");
    if (requestedStatus) setStatusFilter(requestedStatus.toUpperCase());
  }, [searchParams]);

  // Drawer / Form state
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [editingLrId, setEditingLrId] = useState<number | null>(null);
  const [editingLrRecord, setEditingLrRecord] = useState<LRRecord | null>(null);
  const editingLrIdRef = useRef<number | null>(null);
  editingLrIdRef.current = editingLrId;
  const [formInitialValues, setFormInitialValues] = useState<Record<string, any>>({});
  const formSetFieldValueRef = useRef<((name: string, value: any) => void) | null>(null);

  // Shipment Status Update Workspace Tab state
  const [statusLrRecord, setStatusLrRecord] = useState<LRRecord | null>(null);
  const [isStatusDrawerOpen, setIsStatusDrawerOpen] = useState(false);
  const handledStatusIdsRef = useRef<Set<string>>(new Set());

  const handleOpenStatusDrawer = (row: LRRecord) => {
    setIsDrawerOpen(false);
    setEditingLrRecord(null);
    setEditingLrId(null);
    setStatusLrRecord(row);
    setIsStatusDrawerOpen(true);
  };

  const handleCloseStatusDrawer = () => {
    if (typeof window !== "undefined") {
      const url = new URL(window.location.href);
      if (url.searchParams.has("status_id") || url.searchParams.has("status_lr")) {
        url.searchParams.delete("status_id");
        url.searchParams.delete("status_lr");
        window.history.replaceState({}, "", url.pathname + (url.search ? url.search : ""));
      }
    }
    setIsStatusDrawerOpen(false);
    setStatusLrRecord(null);
  };

  // Track dynamic form selections to update dependent fields (LR Series -> LR No., Consignor -> Address, Consignee -> Address)
  const [selectedSeriesId, setSelectedSeriesId] = useState<string>("");
  const [selectedConsignerId, setSelectedConsignerId] = useState<string>("");
  const [selectedConsigneeId, setSelectedConsigneeId] = useState<string>("");
  const [selectedJob, setSelectedJob] = useState<LinkedJobData | null>(null);
  const [lrMode, setLrMode] = useState<"TRANSPORT" | "PACKING" | "WAREHOUSE">("TRANSPORT");
  const [companyNature, setCompanyNature] = useState<{
    nature_transport: boolean;
    nature_packing: boolean;
    nature_warehouse: boolean;
  }>({
    nature_transport: true,
    nature_packing: false,
    nature_warehouse: false,
  });
  const [drawerError, setDrawerError] = useState<string | null>(null);
  const [isVehicleTypePromptOpen, setIsVehicleTypePromptOpen] = useState(false);
  const [isBookingModePromptOpen, setIsBookingModePromptOpen] = useState(false);
  const [bookingModeStep, setBookingModeStep] = useState<"choose" | "ewb">("choose");
  const [ewbLookupInput, setEwbLookupInput] = useState("");
  const [isFetchingEwb, setIsFetchingEwb] = useState(false);
  const [ewbFetchError, setEwbFetchError] = useState<string | null>(null);
  const [ewbPrefillInfo, setEwbPrefillInfo] = useState<{ ewbNumber: string; isExpired?: boolean; expiryDate?: string } | null>(null);
  const [isImportModalOpen, setIsImportModalOpen] = useState(false);
  const { openMasterTab } = useWorkspaceTabs();

  const checkOverload = useCallback((vehNum: string, actWt: string | number | undefined, chgWt: string | number | undefined) => {
    if (!vehNum) return;
    const allVehs = [...companyVehicles, ...marketVehicles];
    const match = allVehs.find((v) => (v.vehicle_number || "").toUpperCase() === String(vehNum).toUpperCase());
    const cap = parseFloat(String(match?.capacity_mt || 0));
    if (cap > 0) {
      const a = parseFloat(String(actWt || 0));
      const c = parseFloat(String(chgWt || 0));
      const maxW = Math.max(a, c);
      if (maxW > cap) {
        toast.warning(
          `⚠️ Vehicle Overload Warning: Load weight (${maxW} MT) exceeds vehicle payload capacity (${cap} MT) for ${match?.vehicle_number}.`
        );
      }
    }
  }, [companyVehicles, marketVehicles]);

  // View & Print LR state
  const [selectedLrForView, setSelectedLrForView] = useState<LRRecord | null>(null);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);

  // Print preview modal states for linked documents (Job, Challan, Invoice)
  const [viewingJob, setViewingJob] = useState<any | null>(null);
  const [viewingChallan, setViewingChallan] = useState<any | null>(null);
  const [viewingInvoice, setViewingInvoice] = useState<any | null>(null);

  const handleOpenJobPrint = async (jobId?: number, jobNumber?: string) => {
    if (!jobId && !jobNumber) return;
    try {
      if (jobId) {
        const fullJob = await apiClient<any>(`/api/v1/transport/jobs/${jobId}`);
        setViewingJob(fullJob);
      } else if (jobNumber) {
        const results = await apiClient<any[]>(`/api/v1/transport/jobs?search=${encodeURIComponent(jobNumber)}`);
        if (results && results.length > 0) {
          setViewingJob(results[0]);
        } else {
          toast.error(`Could not find Job #${jobNumber}`);
        }
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to load Job print preview");
    }
  };

  const handleOpenChallanPrint = async (challanId?: number, challanNumber?: string) => {
    if (!challanId && !challanNumber) return;
    try {
      if (challanId) {
        const fullChallan = await apiClient<any>(`/api/v1/transport/hire-challans/${challanId}`);
        setViewingChallan(fullChallan);
      } else {
        toast.error("Hire Challan ID not available for print preview");
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to load Hire Challan print preview");
    }
  };

  const handleOpenInvoicePrint = async (invoiceId?: number, invoiceNumber?: string, lrId?: number) => {
    if (!invoiceId && !invoiceNumber && !lrId) return;
    try {
      if (invoiceId) {
        const fullInvoice = await apiClient<any>(`/api/v1/accounts/vouchers/${invoiceId}`);
        setViewingInvoice(fullInvoice);
      } else if (invoiceNumber) {
        const results = await apiClient<any>(`/api/v1/accounts/vouchers?search=${encodeURIComponent(invoiceNumber)}`);
        const items = Array.isArray(results) ? results : (results?.items || []);
        if (items.length > 0) {
          setViewingInvoice(items[0]);
        } else {
          toast.error(`Could not find Freight Invoice #${invoiceNumber}`);
        }
      } else if (lrId) {
        const results = await apiClient<any>(`/api/v1/accounts/vouchers?lr_id=${lrId}`);
        const items = Array.isArray(results) ? results : (results?.items || []);
        if (items.length > 0) {
          setViewingInvoice(items[0]);
        } else {
          toast.error("Invoice voucher not found for this LR");
        }
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to load Freight Invoice print preview");
    }
  };

  // Series Master State
  const [isSeriesLoading, setIsSeriesLoading] = useState(true);
  const [seriesInfo, setSeriesInfo] = useState<any>(null);

  const [manualSeriesData, setManualSeriesData] = useState<{
    document_type: string;
    is_mandatory_manual: boolean;
    default_series_id: number | null;
    ranges: SeriesRangeItem[];
  } | null>(null);

  const isPermitted = useMemo(() => {
    if (typeof window === "undefined") return true;
    const auth = getStoredAuth();
    if (!auth || !auth.user) return true;
    const role = (auth.user.role || "").toUpperCase();
    if (["COMPANY_ADMIN", "ADMIN", "SUPER_ADMIN", "OWNER"].includes(role)) return true;
    const nav = getStoredNavigation();
    if (!nav || !Array.isArray(nav)) return false;
    return nav.some((g: any) =>
      g.items?.some((it: any) => it.href === "/transport/lr-booking" || (g.id === "transport" && it.feature === "lr_booking"))
    );
  }, []);

  const formMastersLoadedRef = useRef(false);
  const isDrawerOpenRef = useRef(false);
  isDrawerOpenRef.current = isDrawerOpen;

  const refreshLrSeries = useCallback(async (targetOffice?: OfficeSummary | null, syncOpenCreateForm = false) => {
    if (!isPermitted) return;
    setIsSeriesLoading(true);
    try {
      const office = targetOffice !== undefined ? targetOffice : getActiveOffice();
      const officeParam = office?.id ? `?office_id=${office.id}` : "";
      const [seriesRes, manualRangesRes] = await Promise.all([
        apiClient<any>(`/api/v1/settings/series/check/LR${officeParam}`, { skipCache: true }).catch(() => null),
        apiClient<any>(`/api/v1/settings/series/manual-ranges/LR${officeParam}`, { skipCache: true }).catch(() => null),
      ]);
      setSeriesInfo(seriesRes);
      setManualSeriesData(manualRangesRes);

      if (syncOpenCreateForm && !editingLrIdRef.current) {
        const autoSeries = seriesRes?.series_options?.[0];
        const defaultSeries = manualRangesRes?.ranges?.find((r: any) => r.is_default) || manualRangesRes?.ranges?.[0];
        const newSeriesId = autoSeries ? String(autoSeries.id) : (defaultSeries ? String(defaultSeries.id) : "default");
        const newLrNo = autoSeries?.next_number_formatted || (seriesRes?.configured ? seriesRes?.next_number_formatted : "") || (defaultSeries?.available_options?.[0]?.value || "");

        setSelectedSeriesId(newSeriesId);
        currentFormValuesRef.current = {
          ...currentFormValuesRef.current,
          lr_series_id: newSeriesId,
          lr_number: newLrNo,
        };
        setFormInitialValues((prev) => ({
          ...prev,
          lr_series_id: newSeriesId,
          lr_number: newLrNo,
        }));
        if (formSetFieldValueRef.current) {
          formSetFieldValueRef.current("lr_series_id", newSeriesId);
          formSetFieldValueRef.current("lr_number", newLrNo);
        }
      }
    } finally {
      setIsSeriesLoading(false);
    }
  }, [isPermitted]);

  const loadFormMasters = useCallback(async (targetOffice?: OfficeSummary | null, force = false) => {
    if (!isPermitted) {
      setIsSeriesLoading(false);
      return;
    }
    if (formMastersLoadedRef.current && !force) return;
    formMastersLoadedRef.current = true;
    setIsSeriesLoading(true);
    try {
      const office = targetOffice !== undefined ? targetOffice : getActiveOffice();
      const officeParam = office?.id ? `?office_id=${office.id}` : "";
      const jobsQs = office?.id ? `?office_id=${office.id}&job_type=TRANSPORT&limit=200` : "?job_type=TRANSPORT&limit=200";

      const [
        consignersRes,
        consigneesRes,
        locationsRes,
        jobsRes,
        billingCustRes,
        packingMethRes,
        loadTypesRes,
        marketVehiclesRes,
        companyVehiclesRes,
        driversRes,
        seriesRes,
        manualRangesRes,
        companyRes,
      ] = await Promise.all([
        apiClient<SelectOption[]>("/api/v1/general/consigners").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/consignees").catch(() => []),
        apiClient<{ items: SelectOption[] }>("/api/v1/general/locations?page_size=100").catch(() => ({ items: [] })),
        apiClient<LinkedJobData[]>(`/api/v1/transport/jobs${jobsQs}`).catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/billing-clients").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/packing-methods").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/load-types").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/transport/market-vehicles").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/transport/company-vehicles").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/transport/drivers").catch(() => []),
        apiClient<any>(`/api/v1/settings/series/check/LR${officeParam}`, { skipCache: true }).catch(() => null),
        apiClient<any>(`/api/v1/settings/series/manual-ranges/LR${officeParam}`, { skipCache: true }).catch(() => null),
        apiClient<any>("/api/v1/profile/company", { skipCache: true }).catch(() => null),
      ]);

      setConsigners(Array.isArray(consignersRes) ? consignersRes : []);
      setConsignees(Array.isArray(consigneesRes) ? consigneesRes : []);
      setLocations(locationsRes.items || []);
      setJobs(Array.isArray(jobsRes) ? jobsRes : []);
      setBillingCustomers(Array.isArray(billingCustRes) ? billingCustRes : []);
      setPackingMethods(Array.isArray(packingMethRes) ? packingMethRes : []);
      setLoadTypes(Array.isArray(loadTypesRes) ? loadTypesRes : []);
      setMarketVehicles(Array.isArray(marketVehiclesRes) ? marketVehiclesRes : []);
      setCompanyVehicles(Array.isArray(companyVehiclesRes) ? companyVehiclesRes : []);
      setDrivers(Array.isArray(driversRes) ? driversRes : []);
      setSeriesInfo(seriesRes);
      setManualSeriesData(manualRangesRes);
      if (companyRes) {
        setCompanyNature({
          nature_transport: true,
          nature_packing: Boolean(companyRes.nature_packing),
          nature_warehouse: Boolean(companyRes.nature_warehouse),
        });
      }

      if (!editingLrIdRef.current) {
        const autoSeries = seriesRes?.series_options?.[0];
        const defaultSeries = manualRangesRes?.ranges?.find((r: any) => r.is_default) || manualRangesRes?.ranges?.[0];
        const newSeriesId = autoSeries ? String(autoSeries.id) : (defaultSeries ? String(defaultSeries.id) : "default");
        const newLrNo = autoSeries?.next_number_formatted || (seriesRes?.configured ? seriesRes?.next_number_formatted : "") || (defaultSeries?.available_options?.[0]?.value || "");
        const officeNameStr = office ? `${office.name} (${office.code || "HO"})` : "Head Office (HO)";

        setSelectedSeriesId(newSeriesId);
        setFormInitialValues((prev) => ({
          ...prev,
          issuing_office_display: officeNameStr,
          issuing_office_id: office?.id,
          lr_series_id: newSeriesId,
          lr_number: newLrNo,
        }));

        if (formSetFieldValueRef.current) {
          formSetFieldValueRef.current("issuing_office_display", officeNameStr);
          formSetFieldValueRef.current("issuing_office_id", office?.id);
          formSetFieldValueRef.current("lr_series_id", newSeriesId);
          formSetFieldValueRef.current("lr_number", newLrNo);
        }
      }
    } finally {
      setIsSeriesLoading(false);
    }
  }, [isPermitted]);

  const loadData = useCallback(async (targetOffice?: OfficeSummary | null) => {
    if (!isPermitted) {
      setIsLoading(false);
      setIsSeriesLoading(false);
      return;
    }
    setIsLoading(true);
    setIsError(false);
    setErrorMessage(null);
    try {
      const office = targetOffice !== undefined ? targetOffice : getActiveOffice();
      setActiveOfficeState(office);
      const officeParam = office?.id ? `?office_id=${office.id}` : "";
      const lrsRes = await apiClient<LRRecord[]>(`/api/v1/transport/lrs${officeParam}`);
      setData(Array.isArray(lrsRes) ? lrsRes : []);
    } catch (err: any) {
      setIsError(true);
      setErrorMessage(err.message || "Failed to load LRs.");
    } finally {
      setIsLoading(false);
    }
  }, [isPermitted]);

  // Silent refresh when user returns from creating party in a new tab
  const refreshDropdownsSilently = useCallback(async () => {
    try {
      const [consignersRes, consigneesRes, billingCustRes, loadTypesRes] = await Promise.all([
        apiClient<SelectOption[]>("/api/v1/general/consigners").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/consignees").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/billing-clients").catch(() => []),
        apiClient<SelectOption[]>("/api/v1/general/load-types").catch(() => []),
      ]);

      if (Array.isArray(consignersRes)) setConsigners(consignersRes);
      if (Array.isArray(consigneesRes)) setConsignees(consigneesRes);
      if (Array.isArray(billingCustRes)) setBillingCustomers(billingCustRes);
      if (Array.isArray(loadTypesRes)) setLoadTypes(loadTypesRes);

      // Auto-select party created in another tab if present
      if (typeof window !== "undefined") {
        const lastCreatedRaw = localStorage.getItem("panther_party_created");
        if (lastCreatedRaw) {
          try {
            const parsed = JSON.parse(lastCreatedRaw);
            if (parsed.type === "billing_client" && formSetFieldValueRef.current) {
              formSetFieldValueRef.current("billing_customer_id", String(parsed.id));
            } else if (parsed.type === "consigner" && formSetFieldValueRef.current) {
              formSetFieldValueRef.current("consigner_id", String(parsed.id));
              setSelectedConsignerId(String(parsed.id));
            } else if (parsed.type === "consignee" && formSetFieldValueRef.current) {
              formSetFieldValueRef.current("consignee_id", String(parsed.id));
              setSelectedConsigneeId(String(parsed.id));
            } else if (parsed.type === "load_type" && formSetFieldValueRef.current) {
              formSetFieldValueRef.current("load_type_id", String(parsed.id));
            }
            localStorage.removeItem("panther_party_created");
          } catch {}
        }
      }
    } catch {}
  }, []);

  useEffect(() => {
    loadData();
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      if (sp.get("job_id") || sp.get("id") || sp.get("edit")) {
        loadFormMasters();
      }
    }

    const handleOfficeChange = (e: Event) => {
      const customEvent = e as CustomEvent<OfficeSummary>;
      const newOffice = customEvent.detail || getActiveOffice();
      formMastersLoadedRef.current = false;
      loadData(newOffice);
      if (isDrawerOpenRef.current) {
        loadFormMasters(newOffice, true);
      }
    };

    const handleFocus = () => {
      if (isDrawerOpenRef.current) {
        refreshDropdownsSilently();
      }
    };

    const handleCloseDrawerEvent = () => {
      handleCloseDrawer();
    };

    window.addEventListener("panther_office_changed", handleOfficeChange);
    window.addEventListener("focus", handleFocus);
    window.addEventListener("panther_consigner_created", refreshDropdownsSilently);
    window.addEventListener("panther_consignee_created", refreshDropdownsSilently);
    window.addEventListener("panther_billing_client_created", refreshDropdownsSilently);
    window.addEventListener("panther_load_types_changed", refreshDropdownsSilently);
    window.addEventListener("panther_close_active_drawer", handleCloseDrawerEvent);

    return () => {
      window.removeEventListener("panther_office_changed", handleOfficeChange);
      window.removeEventListener("focus", handleFocus);
      window.removeEventListener("panther_consigner_created", refreshDropdownsSilently);
      window.removeEventListener("panther_consignee_created", refreshDropdownsSilently);
      window.removeEventListener("panther_billing_client_created", refreshDropdownsSilently);
      window.removeEventListener("panther_load_types_changed", refreshDropdownsSilently);
      window.removeEventListener("panther_close_active_drawer", handleCloseDrawerEvent);
    };
  }, [loadData, loadFormMasters, refreshDropdownsSilently]);

  useEffect(() => {
    if (isDrawerOpen || isImportModalOpen) {
      loadFormMasters();
    }
  }, [isDrawerOpen, isImportModalOpen, loadFormMasters]);

  const stats = useMemo(() => {
    const total = data.length;
    const inTransit = data.filter((d) => d.status === "IN_TRANSIT").length;
    const pendingPOD = data.filter((d) => d.status === "ARRIVED" || d.status === "DELIVERED").length;
    const totalFreight = data.reduce((acc, d) => acc + (parseFloat(String(d.total_freight_amount)) || 0), 0);
    return { total, inTransit, pendingPOD, totalFreight };
  }, [data]);

  const filteredData = useMemo(() => {
    return data.filter((item) => {
      if (statusFilter !== "ALL" && item.status !== statusFilter) return false;
      if (searchTerm) {
        const term = searchTerm.toLowerCase().trim();
        const matchesNo = item.lr_number.toLowerCase().trim().startsWith((term).trim());
        const matchesTruck = (item.vehicle_number || "").toLowerCase().trim().startsWith((term).trim());
        const matchesCustomer = (item.billing_customer_name || "").toLowerCase().trim().startsWith((term).trim());
        const matchesConsigner = (item.consigner_name || "").toLowerCase().trim().startsWith((term).trim());
        const matchesConsignee = (item.consignee_name || "").toLowerCase().trim().startsWith((term).trim());
        const matchesOrigin = (item.origin_city || "").toLowerCase().trim().startsWith((term).trim());
        const matchesDest = (item.destination_city || "").toLowerCase().trim().startsWith((term).trim());
        const matchesJob = (item.job_number || "").toLowerCase().trim().startsWith((term).trim());
        const matchesEwb = (item.eway_bill_number || "").toLowerCase().trim().startsWith((term).trim());
        if (
          !matchesNo &&
          !matchesTruck &&
          !matchesCustomer &&
          !matchesConsigner &&
          !matchesConsignee &&
          !matchesOrigin &&
          !matchesDest &&
          !matchesJob &&
          !matchesEwb
        ) {
          return false;
        }
      }
      return true;
    });
  }, [data, statusFilter, searchTerm]);

  // Derived options for dropdowns
  const jobOptions = useMemo(() => [
    { label: "Direct Booking (No Job)", value: "" },
    ...jobs
      .filter((j: any) => {
        // If editing an existing LR that already has this job linked, keep it visible in options
        if (editingLrRecord?.job_id && String(j.id) === String(editingLrRecord.job_id)) {
          return true;
        }
        // Exclude jobs that are already used in an LR
        if (j.lr_id || j.lr_number || (j.linked_lrs && j.linked_lrs.length > 0)) {
          return false;
        }
        // Exclude jobs in closed/cancelled/booked/dispatched statuses
        if (
          j.status === "CLOSED" ||
          j.status === "CANCELLED" ||
          j.status === "BOOKED" ||
          j.status === "DISPATCHED" ||
          j.status === "DELIVERED"
        ) {
          return false;
        }
        return true;
      })
      .map((j: any) => {
        const routeText = [j.origin_city, j.destination_city].filter(Boolean).join(" → ");
        const displayLabel = routeText
          ? `${j.job_number} · ${routeText} (ID: ${j.id})`
          : `${j.job_number} (ID: ${j.id})`;
        return {
          label: displayLabel,
          value: String(j.id),
        };
      }),
  ], [jobs, editingLrRecord]);

  const bookingStatusOptions = useMemo(() => [
    { label: "Booked", value: "Booked" },
    { label: "Canceled", value: "Canceled" },
    { label: "Reserved", value: "Reserved" },
  ], []);

  const paymentTypeOptions = useMemo(() => [
    { label: "To Be Billed", value: "To Be Billed" },
    { label: "To Pay", value: "To Pay" },
    { label: "Paid", value: "Paid" },
    { label: "FOC", value: "FOC" },
  ], []);

  const seriesRangeOptions = useMemo(() => {
    if (seriesInfo?.series_options && seriesInfo.series_options.length > 0) {
      return seriesInfo.series_options.map((s: any) => ({
        value: String(s.id),
        label: s.display_label || `${s.series_name} (${s.next_number_formatted})`,
      }));
    }
    if (manualSeriesData?.ranges && manualSeriesData.ranges.length > 0) {
      return manualSeriesData.ranges.map((r) => ({
        value: String(r.id),
        label: `${r.series_name || "LR Series"} · ${r.prefix || ""}${r.starting_number} to ${r.prefix || ""}${r.end_number || "..."}${r.suffix || ""} (${r.available_count} available)`,
      }));
    }
    return [{
      label: isSeriesLoading
        ? "Checking LR series..."
        : seriesInfo?.configured
        ? `Automatic Series (${seriesInfo.next_number_formatted})`
        : "Default LR Sequence",
      value: "default",
    }];
  }, [seriesInfo, manualSeriesData, isSeriesLoading]);

  // Selected series object
  const activeSeriesObj = useMemo(() => {
    if (!manualSeriesData || !manualSeriesData.ranges || manualSeriesData.ranges.length === 0) {
      return null;
    }
    if (selectedSeriesId) {
      const match = manualSeriesData.ranges.find((r) => String(r.id) === selectedSeriesId);
      if (match) return match;
    }
    const def = manualSeriesData.ranges.find((r) => r.id === manualSeriesData.default_series_id);
    return def || manualSeriesData.ranges[0];
  }, [manualSeriesData, selectedSeriesId]);

  // Dynamic LR numbers belonging to selected series (e.g. LR-001, LR-002 ... LR-100)
  const lrNumberOptions = useMemo(() => {
    if (!activeSeriesObj) {
      const fallback = editingLrRecord?.lr_number || (isSeriesLoading ? "Loading..." : seriesInfo?.configured ? seriesInfo?.next_number_formatted : "") || "";
      return [{ label: fallback || (isSeriesLoading ? "Checking series..." : "No Active Series"), value: fallback }];
    }

    const start = activeSeriesObj.starting_number || 1;
    const end = activeSeriesObj.end_number || start + 99;
    const prefix = activeSeriesObj.prefix || "";
    const suffix = activeSeriesObj.suffix || "";
    const padLength = Math.max(3, String(end).length);

    const generated: { label: string; value: string }[] = [];
    const limit = Math.min(end, start + 300); // safety cap up to 300 leaf options in select

    for (let num = start; num <= limit; num++) {
      const val = `${prefix}${String(num).padStart(padLength, "0")}${suffix}`;
      generated.push({ label: val, value: val });
    }

    // Ensure the current LR number is present when editing
    if (editingLrRecord?.lr_number) {
      if (!generated.some((g) => g.value === editingLrRecord.lr_number)) {
        generated.unshift({
          label: `${editingLrRecord.lr_number} (Current)`,
          value: editingLrRecord.lr_number,
        });
      }
    }

    return generated;
  }, [activeSeriesObj, editingLrRecord, seriesInfo]);

  const billingCustomerOptions = useMemo(() => [
    { label: "Select Billing Customer...", value: "" },
    ...billingCustomers
      .filter((c: any) => c.is_active !== false || String(c.id) === String(editingLrRecord?.billing_customer_id))
      .map((c: any) => ({
        label: c.name || `Client #${c.id}`,
        value: String(c.id),
        subLabel: c.city ? `City: ${c.city}` : undefined,
      })),
  ], [billingCustomers, editingLrRecord]);

  const locationOptions = useMemo(() => [
    { label: "Select Location Hub...", value: "" },
    ...locations
      .filter((l: any) => l.is_active !== false || String(l.id) === String(editingLrRecord?.origin_location_id) || String(l.id) === String(editingLrRecord?.destination_location_id))
      .map((l: any) => ({
        label: [l.city_name, l.state, l.pincode].filter(Boolean).join(", ") || `Location #${l.id}`,
        value: String(l.id),
      })),
  ], [locations, editingLrRecord]);

  const transitLocationOptions = useMemo(() => [
    { label: "Select Transit Location...", value: "" },
    ...locations
      .filter((location) => location.is_active !== false)
      .map((location) => ({
        label: [location.city_name, location.state, location.pincode].filter(Boolean).join(", ") || `Location #${location.id}`,
        value: location.city_name || "",
      })),
  ], [locations]);

  const marketVehicleOptions = useMemo(() => [
    { label: "Select Market Vehicle...", value: "" },
    ...(editingLrRecord?.vehicle_number &&
    !marketVehicles.some((vehicle) => vehicle.vehicle_number === editingLrRecord.vehicle_number)
      ? [{ label: `${editingLrRecord.vehicle_number} (Current)`, value: editingLrRecord.vehicle_number }]
      : []),
    ...marketVehicles.map((vehicle) => ({
      label: vehicle.vehicle_number || `Vehicle #${vehicle.id}`,
      value: vehicle.vehicle_number || "",
      subLabel: vehicle.vehicle_type
        ? `Market • ${vehicle.vehicle_type}${vehicle.capacity_mt ? ` (${vehicle.capacity_mt} MT)` : ""}`
        : `Market Vehicle${vehicle.capacity_mt ? ` (${vehicle.capacity_mt} MT)` : ""}`,
    })),
  ], [marketVehicles, editingLrRecord]);

  const companyVehicleOptions = useMemo(() => companyVehicles.map((vehicle) => ({
    label: vehicle.vehicle_number || `Vehicle #${vehicle.id}`,
    value: vehicle.vehicle_number || "",
    subLabel: vehicle.vehicle_type
      ? `Company • ${vehicle.vehicle_type}${vehicle.capacity_mt ? ` (${vehicle.capacity_mt} MT)` : ""}`
      : `Company Vehicle${vehicle.capacity_mt ? ` (${vehicle.capacity_mt} MT)` : ""}`,
  })), [companyVehicles]);

  const truckOptions = useMemo(() => [
    { label: "Select Truck...", value: "" },
    ...marketVehicles.map((vehicle) => ({
      label: vehicle.vehicle_number || `Vehicle #${vehicle.id}`,
      value: vehicle.vehicle_number || "",
      subLabel: vehicle.vehicle_type
        ? `Market • ${vehicle.vehicle_type}${vehicle.capacity_mt ? ` (${vehicle.capacity_mt} MT)` : ""}`
        : `Market Vehicle${vehicle.capacity_mt ? ` (${vehicle.capacity_mt} MT)` : ""}`,
    })),
    ...companyVehicleOptions,
  ], [marketVehicles, companyVehicleOptions]);

  const driverOptions = useMemo(() => [
    { label: "Select Driver...", value: "" },
    ...drivers.map((d: any) => ({
      label: d.license_number
        ? `${d.name} · DL: ${d.license_number} (${d.phone})`
        : `${d.name} (${d.phone})`,
      value: String(d.id),
      subLabel: d.license_number ? `DL No: ${d.license_number}` : "No DL on file",
    })),
  ], [drivers]);

  const consignerOptions = useMemo(() => [
    { label: "Select Consignor (Sender)...", value: "" },
    ...consigners
      .filter((c: any) => c.is_active !== false || String(c.id) === String(editingLrRecord?.consigner_id))
      .map((c: any) => ({
        label: c.name || `Consignor #${c.id}`,
        value: String(c.id),
        subLabel: (c as any).location_display || (c as any).location_name || [c.city, c.state].filter(Boolean).join(", "),
      })),
  ], [consigners, editingLrRecord]);

  const consigneeOptions = useMemo(() => [
    { label: "Select Consignee (Receiver)...", value: "" },
    ...consignees
      .filter((c: any) => c.is_active !== false || String(c.id) === String(editingLrRecord?.consignee_id))
      .map((c: any) => ({
        label: c.name || `Consignee #${c.id}`,
        value: String(c.id),
        subLabel: (c as any).location_display || (c as any).location_name || [c.city, c.state].filter(Boolean).join(", "),
      })),
  ], [consignees, editingLrRecord]);

  const packingMethodOptions = useMemo(() => [
    { label: "Select Packing Method...", value: "" },
    ...packingMethods.map((p) => ({
      label: p.name || `Method #${p.id}`,
      value: String(p.id),
    })),
  ], [packingMethods]);

  const loadTypeOptions = useMemo(() => [
    { label: "Select Load Type...", value: "" },
    ...loadTypes.map((lt) => ({
      label: lt.name || `Load Type #${lt.id}`,
      value: String(lt.id),
    })),
  ], [loadTypes]);

  const vehicleTypeOptions = useMemo(() => [
    { label: "Select Vehicle Type...", value: "" },
    ...STANDARD_VEHICLE_TYPES.map((vt) => ({ label: vt, value: vt })),
  ], []);

  // Selected addresses for Consignor & Consignee preview
  const selectedConsignerAddress = useMemo(() => {
    if (!selectedConsignerId) return "";
    const party: any = consigners.find((c) => String(c.id) === String(selectedConsignerId));
    if (!party) return "";
    return [party.address, party.location_display || party.location_name || [party.city, party.state, party.pincode].filter(Boolean).join(", ")].filter(Boolean).join(", ");
  }, [selectedConsignerId, consigners]);

  const selectedConsigneeAddress = useMemo(() => {
    if (!selectedConsigneeId) return "";
    const party: any = consignees.find((c) => String(c.id) === String(selectedConsigneeId));
    if (!party) return "";
    return [party.address, party.location_display || party.location_name || [party.city, party.state, party.pincode].filter(Boolean).join(", ")].filter(Boolean).join(", ");
  }, [selectedConsigneeId, consignees]);

  // Office display string
  const activeOfficeDisplay = useMemo(() => {
    if (editingLrRecord?.issuing_office_name) {
      return `${editingLrRecord.issuing_office_name} (${editingLrRecord.issuing_office_code || "OFFICE"})`;
    }
    if (activeOffice) {
      return `${activeOffice.name} (${activeOffice.code || "HO"})`;
    }
    return "Head Office (HO)";
  }, [editingLrRecord, activeOffice]);

  // Open edit drawer and populate all 36 fields
  const openEditDrawer = async (row: LRRecord) => {
    setIsStatusDrawerOpen(false);
    setStatusLrRecord(null);
    setDrawerError(null);
    setIsSubmitting(false);
    setEditingLrId(row.id);
    setEditingLrRecord(row);

    // Try fetching fresh full detail from API
    let freshData = row;
    try {
      const fullRes = await apiClient<LRRecord>(`/api/v1/transport/lrs/${row.id}`);
      if (fullRes && fullRes.id) {
        freshData = fullRes;
        setEditingLrRecord(fullRes);
      }
    } catch {}

    // Ensure locations array contains the LR's origin and destination
    setLocations((prev) => {
      const updated = [...prev];
      if (freshData.origin_location_id && !updated.some((l) => String(l.id) === String(freshData.origin_location_id))) {
        updated.push({
          id: freshData.origin_location_id,
          city_name: freshData.origin_city || `Location #${freshData.origin_location_id}`,
        });
      }
      if (freshData.destination_location_id && !updated.some((l) => String(l.id) === String(freshData.destination_location_id))) {
        updated.push({
          id: freshData.destination_location_id,
          city_name: freshData.destination_city || `Location #${freshData.destination_location_id}`,
        });
      }
      return updated;
    });

    const matchedJob = freshData.job_id ? jobs.find((j: any) => String(j.id) === String(freshData.job_id)) : null;
    setSelectedJob(matchedJob || null);

    const rawType = String(freshData.lr_type || "TRANSPORT").toUpperCase();
    const resolvedType: "TRANSPORT" | "PACKING" | "WAREHOUSE" =
      rawType === "PACKING" || rawType === "WAREHOUSE" ? rawType : "TRANSPORT";
    setLrMode(resolvedType);
    void apiClient<any>("/api/v1/profile/company", { skipCache: true })
      .then((c) => {
        if (c) {
          setCompanyNature({
            nature_transport: true,
            nature_packing: Boolean(c.nature_packing),
            nature_warehouse: Boolean(c.nature_warehouse),
          });
        }
      })
      .catch(() => {});

    const seriesId = freshData.lr_series_id ? String(freshData.lr_series_id) : "default";
    setSelectedSeriesId(seriesId);
    setSelectedConsignerId(String(freshData.consigner_id || ""));
    setSelectedConsigneeId(String(freshData.consignee_id || ""));

    const initialItems: LRInvoiceItem[] =
      freshData.invoice_items && freshData.invoice_items.length > 0
        ? freshData.invoice_items.map((it: any, idx: number) => ({
            id: it.id || `init-${freshData.id || Date.now()}-${idx}`,
            eway_bill_number: it.eway_bill_number || "",
            eway_bill_date: it.eway_bill_date || "",
            eway_bill_expiry: it.eway_bill_expiry || "",
            invoice_no: it.invoice_no || "",
            invoice_date: it.invoice_date || "",
            invoice_value: it.invoice_value ?? "",
            cha_job_number: it.cha_job_number || "",
            particulars: it.particulars || "",
            remarks: it.remarks || "",
          }))
        : [
            {
              id: `init-${freshData.id || Date.now()}`,
              invoice_no: freshData.invoice_no || "",
              invoice_date: freshData.invoice_date || freshData.lr_date || new Date().toISOString().split("T")[0],
              invoice_value: freshData.invoice_value ? String(freshData.invoice_value) : "",
              eway_bill_number: freshData.eway_bill_number || "",
              eway_bill_date: freshData.eway_bill_date || freshData.lr_date || new Date().toISOString().split("T")[0],
              eway_bill_expiry: freshData.eway_bill_expiry || "",
              cha_job_number: freshData.cha_job_number || "",
              particulars: freshData.particulars || "",
              remarks: "",
            },
          ];

    const initialVals: Record<string, any> = {
      lr_type: resolvedType,
      job_id: freshData.job_id ? String(freshData.job_id) : "",
      booking_status: freshData.booking_status || "Booked",
      issuing_office_display: freshData.issuing_office_name
        ? `${freshData.issuing_office_name} (${freshData.issuing_office_code || "OFFICE"})`
        : activeOfficeDisplay,
      issuing_office_id: freshData.issuing_office_id || activeOffice?.id,
      lr_series_id: seriesId,
      lr_number: freshData.lr_number || "",
      dispatch_date: freshData.dispatch_date || freshData.lr_date || new Date().toISOString().split("T")[0],
      appointment_date: freshData.appointment_date || "",
      billing_customer_id: freshData.billing_customer_id ? String(freshData.billing_customer_id) : "",
      origin_location_id: freshData.origin_location_id ? String(freshData.origin_location_id) : "",
      destination_location_id: freshData.destination_location_id ? String(freshData.destination_location_id) : "",
      via: freshData.via || "",
      consigner_id: String(freshData.consigner_id || ""),
      consignee_id: String(freshData.consignee_id || ""),
      freight_amount: freshData.freight_amount ? String(freshData.freight_amount) : "",
      advance_amount: freshData.advance_amount ? String(freshData.advance_amount) : "",
      loading_charges: freshData.loading_charges ? String(freshData.loading_charges) : "",
      unloading_charges: freshData.unloading_charges ? String(freshData.unloading_charges) : "",
      other_charges: freshData.other_charges ? String(freshData.other_charges) : "",
      vehicle_number: freshData.vehicle_number || "",
      vehicle_type: freshData.vehicle_type || "",
      package_count: freshData.package_count || 0,
      space_sqft: freshData.space_sqft !== undefined && freshData.space_sqft !== null ? String(freshData.space_sqft) : "",
      packing_method_id: freshData.packing_method_id ? String(freshData.packing_method_id) : "",
      actual_weight_mt: freshData.actual_weight_mt ? String(freshData.actual_weight_mt) : "0.000",
      chargeable_weight_mt: freshData.chargeable_weight_mt ? String(freshData.chargeable_weight_mt) : "0.000",
      bill_of_entry: freshData.bill_of_entry || "",
      container_no: freshData.container_no || "",
      seal_no: freshData.seal_no || "",
      load_type_id: freshData.load_type_id ? String(freshData.load_type_id) : "",
      payment_type: freshData.payment_type || "To Be Billed",
      show_amounts_in_print: Boolean(freshData.show_amounts_in_print),
      eta: freshData.eta || "",
      driver_id: (() => {
        if ((freshData as any).driver_id) return String((freshData as any).driver_id);
        if (freshData.driver_name) {
          const dMatch = drivers.find(
            (d: any) => String(d.name || "").trim().toLowerCase() === String(freshData.driver_name).trim().toLowerCase()
          );
          if (dMatch) return String(dMatch.id);
        }
        return "";
      })(),
      driver_name: freshData.driver_name || "",
      driver_phone: freshData.driver_phone || "",
      driver_license: (() => {
        if ((freshData as any).driver_license) return (freshData as any).driver_license;
        if (freshData.driver_name) {
          const dMatch = drivers.find(
            (d: any) => String(d.name || "").trim().toLowerCase() === String(freshData.driver_name).trim().toLowerCase()
          );
          if (dMatch?.license_number) return dMatch.license_number;
        }
        return "";
      })(),
      invoice_items: initialItems,
      particulars: freshData.particulars || "",
      remarks: freshData.remarks || "",
    };

    setSelectedVehicleNumber(freshData.vehicle_number || "");
    currentFormValuesRef.current = initialVals;
    setFormInitialValues(initialVals);

    setIsDrawerOpen(true);
  };

  const openCreateDrawer = useCallback((initialJobId?: string | number, ewbPrefill?: any) => {
    setIsStatusDrawerOpen(false);
    setStatusLrRecord(null);
    setDrawerError(null);
    setEditingLrId(null);
    setEditingLrRecord(null);
    setLrMode("TRANSPORT");
    void apiClient<any>("/api/v1/profile/company", { skipCache: true })
      .then((c) => {
        if (c) {
          setCompanyNature({
            nature_transport: true,
            nature_packing: Boolean(c.nature_packing),
            nature_warehouse: Boolean(c.nature_warehouse),
          });
        }
      })
      .catch(() => {});
    if (!ewbPrefill) {
      setEwbPrefillInfo(null);
    }

    const autoSeries = seriesInfo?.series_options?.[0];
    const defaultSeries = manualSeriesData?.ranges?.find((r) => r.is_default) || manualSeriesData?.ranges?.[0];
    const initialSeriesId = autoSeries ? String(autoSeries.id) : (defaultSeries ? String(defaultSeries.id) : "default");
    setSelectedSeriesId(initialSeriesId);

    const matchedJob = initialJobId ? jobs.find((j: any) => String(j.id) === String(initialJobId)) : null;
    setSelectedJob(matchedJob || null);

    if (matchedJob) {
      if (matchedJob.origin_location_id && (matchedJob.origin_city || matchedJob.origin_location_name)) {
        setLocations((prev) => {
          if (prev.some((l) => String(l.id) === String(matchedJob.origin_location_id))) return prev;
          return [...prev, { id: matchedJob.origin_location_id, city_name: matchedJob.origin_city || matchedJob.origin_location_name }];
        });
      }
      if (matchedJob.destination_location_id && (matchedJob.destination_city || matchedJob.destination_location_name)) {
        setLocations((prev) => {
          if (prev.some((l) => String(l.id) === String(matchedJob.destination_location_id))) return prev;
          return [...prev, { id: matchedJob.destination_location_id, city_name: matchedJob.destination_city || matchedJob.destination_location_name }];
        });
      }
      if (matchedJob.billing_client_id && (matchedJob.billing_client_name || matchedJob.billing_party)) {
        setBillingCustomers((prev) => {
          if (prev.some((b) => String(b.id) === String(matchedJob.billing_client_id))) return prev;
          return [...prev, { id: matchedJob.billing_client_id, name: matchedJob.billing_client_name || matchedJob.billing_party }];
        });
      }
      if (matchedJob.consigner_id && matchedJob.consigner_name) {
        setConsigners((prev) => {
          if (prev.some((c) => String(c.id) === String(matchedJob.consigner_id))) return prev;
          return [...prev, { id: matchedJob.consigner_id, name: matchedJob.consigner_name, code: matchedJob.consigner_code }];
        });
      }
      if (matchedJob.consignee_id && matchedJob.consignee_name) {
        setConsignees((prev) => {
          if (prev.some((c) => String(c.id) === String(matchedJob.consignee_id))) return prev;
          return [...prev, { id: matchedJob.consignee_id, name: matchedJob.consignee_name, code: matchedJob.consignee_code }];
        });
      }
    }

    let initialLoadTypeId = "";
    if (matchedJob?.cargo_description && loadTypes && loadTypes.length > 0) {
      const cargoDescLower = matchedJob.cargo_description.toLowerCase();
      const matchedLt = loadTypes.find((lt) => {
        if (!lt.name) return false;
        const ltNameLower = lt.name.toLowerCase();
        return cargoDescLower.includes(ltNameLower) || ltNameLower.includes(cargoDescLower);
      });
      if (matchedLt) {
        initialLoadTypeId = String(matchedLt.id);
      }
    }

    const initialConsignerId = ewbPrefill?.matchedConsignerId || (matchedJob?.consigner_id ? String(matchedJob.consigner_id) : "");
    const initialConsigneeId = ewbPrefill?.matchedConsigneeId || (matchedJob?.consignee_id ? String(matchedJob.consignee_id) : "");
    setSelectedConsignerId(initialConsignerId);
    setSelectedConsigneeId(initialConsigneeId);

    const initialLrNo = autoSeries?.next_number_formatted || (seriesInfo?.configured ? seriesInfo?.next_number_formatted : "") || (defaultSeries?.available_options?.[0]?.value || "");

    const initialInvoiceItem = createEmptyInvoiceItem();
    if (ewbPrefill) {
      initialInvoiceItem.eway_bill_number = ewbPrefill.eway_bill_number || "";
      initialInvoiceItem.eway_bill_date = ewbPrefill.eway_bill_date || "";
      initialInvoiceItem.eway_bill_expiry = ewbPrefill.eway_bill_expiry || "";
      initialInvoiceItem.invoice_no = ewbPrefill.invoice_no || "";
      initialInvoiceItem.invoice_date = ewbPrefill.invoice_date || "";
      initialInvoiceItem.invoice_value = ewbPrefill.invoice_value ? String(ewbPrefill.invoice_value) : "";
      initialInvoiceItem.particulars = ewbPrefill.particulars || "";
      initialInvoiceItem.remarks = ewbPrefill.remarks || "";
    } else if (matchedJob?.cargo_description) {
      initialInvoiceItem.particulars = matchedJob.cargo_description;
    }

    const currentOffice = getActiveOffice();
    if (currentOffice) setActiveOfficeState(currentOffice);
    const officeNameStr = currentOffice ? `${currentOffice.name} (${currentOffice.code || "HO"})` : activeOfficeDisplay;

    const initialVals: Record<string, any> = {
      job_id: matchedJob ? String(matchedJob.id) : "",
      booking_status: "Booked",
      issuing_office_display: officeNameStr,
      issuing_office_id: currentOffice?.id,
      lr_series_id: initialSeriesId,
      lr_number: initialLrNo,
      dispatch_date: matchedJob?.expected_dispatch_date || matchedJob?.job_date || new Date().toISOString().split("T")[0],
      appointment_date: "",
      billing_customer_id: matchedJob?.billing_client_id ? String(matchedJob.billing_client_id) : "",
      origin_location_id: ewbPrefill?.matchedOriginLocationId || (matchedJob?.origin_location_id ? String(matchedJob.origin_location_id) : ""),
      destination_location_id: ewbPrefill?.matchedDestinationLocationId || (matchedJob?.destination_location_id ? String(matchedJob.destination_location_id) : ""),
      via: "",
      consigner_id: initialConsignerId,
      consignee_id: initialConsigneeId,
      freight_amount: "",
      advance_amount: "",
      loading_charges: "",
      unloading_charges: "",
      other_charges: "",
      vehicle_source: ewbPrefill?.matchedVehicleSource || "MARKET",
      company_vehicle_id: ewbPrefill?.matchedCompanyVehicleId || "",
      market_vehicle_id: ewbPrefill?.matchedMarketVehicleId || "",
      vehicle_number: ewbPrefill?.matchedVehicleNumber || "",
      vehicle_type: ewbPrefill?.matchedVehicleType || "",
      eway_bill_number: ewbPrefill?.eway_bill_number || "",
      eway_bill_date: ewbPrefill?.eway_bill_date || "",
      eway_bill_expiry: ewbPrefill?.eway_bill_expiry || "",
      invoice_no: ewbPrefill?.invoice_no || "",
      invoice_date: ewbPrefill?.invoice_date || "",
      invoice_value: ewbPrefill?.invoice_value ? String(ewbPrefill.invoice_value) : "",
      cha_job_number: "",
      package_count: ewbPrefill?.mappedPackageCount ?? (matchedJob?.estimated_packages ?? 0),
      space_sqft: "",
      packing_method_id: "",
      actual_weight_mt: ewbPrefill?.mappedWeightMt ?? (matchedJob?.estimated_weight_mt ? String(matchedJob.estimated_weight_mt) : "0.000"),
      chargeable_weight_mt: ewbPrefill?.mappedWeightMt ?? (matchedJob?.estimated_weight_mt ? String(matchedJob.estimated_weight_mt) : "0.000"),
      bill_of_entry: "",
      container_no: "",
      seal_no: "",
      load_type_id: initialLoadTypeId,
      payment_type: "To Be Billed",
      show_amounts_in_print: false,
      eta: "",
      driver_id: "",
      driver_name: "",
      driver_phone: "",
      driver_license: "",
      invoice_items: [initialInvoiceItem],
      particulars: ewbPrefill?.particulars || matchedJob?.cargo_description || "",
      remarks: ewbPrefill?.remarks || matchedJob?.special_instructions || "",
    };

    setSelectedVehicleNumber(ewbPrefill?.matchedVehicleNumber || "");
    currentFormValuesRef.current = initialVals;
    setFormInitialValues(initialVals);

    setIsDrawerOpen(true);
    void refreshLrSeries(currentOffice, true);
  }, [manualSeriesData, seriesInfo, jobs, activeOfficeDisplay, activeOffice, loadTypes, refreshLrSeries]);

  const openBookingModePrompt = useCallback(() => {
    setBookingModeStep("choose");
    setEwbLookupInput("");
    setEwbFetchError(null);
    setIsBookingModePromptOpen(true);
  }, []);

  const handleFetchEwbAndOpenLr = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const cleanEwb = ewbLookupInput.replace(/[^0-9]/g, "");
    if (!cleanEwb || cleanEwb.length !== 12) {
      setEwbFetchError("Please enter a valid 12-digit E-Way Bill Number.");
      return;
    }

    setIsFetchingEwb(true);
    setEwbFetchError(null);
    try {
      const ewbRes = await apiClient<any>(
        `/api/v1/transport/eway-bill/fetch?ewb_number=${encodeURIComponent(cleanEwb)}`
      );
      if (!ewbRes || ewbRes.success === false) {
        throw new Error(ewbRes?.message || "Failed to retrieve details for this E-Way Bill Number.");
      }

      const raw = ewbRes.raw || {};
      const normName = (s?: string) => (s || "").trim().toLowerCase();
      const normGstin = (s?: string) => (s || "").trim().toUpperCase();
      const normReg = (s?: string) => (s || "").replace(/[^a-zA-Z0-9]/g, "").toUpperCase();
      const resolveGstState = (stateCodeVal: any, fallbackState?: string) => {
        if (stateCodeVal !== undefined && stateCodeVal !== null && String(stateCodeVal).trim() !== "") {
          const padded = String(stateCodeVal).trim().padStart(2, "0");
          const mapped = normalizeIndianState(padded);
          if (mapped) return mapped;
        }
        return normalizeIndianState(fallbackState) || fallbackState || "Delhi";
      };

      // Close input modal before running DB matches and sequential user approvals
      setIsBookingModePromptOpen(false);

      // Fetch fresh master snapshots so DB matching never relies on stale cache
      const [freshConsigners, freshConsignees, freshCompVehs, freshMktVehs] = await Promise.all([
        apiClient<any[]>("/api/v1/general/consigners", { skipCache: true }).catch(() => consigners),
        apiClient<any[]>("/api/v1/general/consignees", { skipCache: true }).catch(() => consignees),
        apiClient<any[]>("/api/v1/transport/company-vehicles", { skipCache: true }).catch(() => companyVehicles),
        apiClient<any[]>("/api/v1/transport/market-vehicles", { skipCache: true }).catch(() => marketVehicles),
      ]);
      if (Array.isArray(freshConsigners)) setConsigners(freshConsigners);
      if (Array.isArray(freshConsignees)) setConsignees(freshConsignees);
      if (Array.isArray(freshCompVehs)) setCompanyVehicles(freshCompVehs);
      if (Array.isArray(freshMktVehs)) setMarketVehicles(freshMktVehs);

      const askApproval = async (opts: { title: string; description: string; confirmText: string }) => {
        const res = await confirmModal({
          title: opts.title,
          description: opts.description,
          confirmText: opts.confirmText,
          cancelText: "No",
          variant: "warning",
        });
        await new Promise((r) => setTimeout(r, 30));
        return res;
      };

      // 1. Route Matching via PIN codes (never auto-create without approval)
      const fromPin = String(ewbRes.from_pincode || "").trim();
      const toPin = String(ewbRes.to_pincode || "").trim();
      const fromPlace = String(ewbRes.from_place || "").trim();
      const toPlace = String(ewbRes.to_place || "").trim();
      const origSearchTerm = fromPin || fromPlace;
      const destSearchTerm = toPin || toPlace;

      const pickPinMatchedLocation = (hits: any[], pin: string, place: string) => {
        if (!Array.isArray(hits) || hits.length === 0) return null;
        if (pin) {
          const pinHits = hits.filter((h) => String(h.pincode || "").trim() === pin);
          if (pinHits.length === 0) return null;
          if (place) {
            const exactCity = pinHits.find((h) => normName(h.city_name) === normName(place));
            if (exactCity) return exactCity;
          }
          return pinHits[0];
        }
        return hits.find((h) => normName(h.city_name) === normName(place)) || hits[0];
      };

      const [origHits, destHits] = await Promise.all([
        origSearchTerm.length >= 2
          ? apiClient<any[]>(`/api/v1/general/locations/search?q=${encodeURIComponent(origSearchTerm)}`, { skipCache: true }).catch(() => [])
          : Promise.resolve([]),
        destSearchTerm.length >= 2
          ? apiClient<any[]>(`/api/v1/general/locations/search?q=${encodeURIComponent(destSearchTerm)}`, { skipCache: true }).catch(() => [])
          : Promise.resolve([]),
      ]);

      let matchedOrig = pickPinMatchedLocation(origHits, fromPin, fromPlace);
      if (!matchedOrig && (fromPin || fromPlace)) {
        const origLabel = [fromPlace, fromPin ? `PIN ${fromPin}` : ""].filter(Boolean).join(", ");
        const approved = await askApproval({
          title: "Origin Location Not Found",
          description: `Origin location (${origLabel}) was not found in the database. Would you like to add this Location?`,
          confirmText: "Yes, Add Location",
        });
        if (approved) {
          try {
            matchedOrig = await apiClient<any>("/api/v1/general/locations", {
              method: "POST",
              body: JSON.stringify({
                city_name: fromPlace || `PIN ${fromPin}`,
                state: resolveGstState(raw.fromStateCode ?? raw.actFromStateCode),
                pincode: fromPin || undefined,
                country: "India",
                is_pickup_point: true,
                is_drop_point: true,
              }),
            });
          } catch (createErr: any) {
            toast.error(createErr?.message || "Failed to add Origin Location.");
          }
        }
      }

      let matchedDest = pickPinMatchedLocation(destHits, toPin, toPlace);
      if (
        !matchedDest &&
        matchedOrig &&
        toPin &&
        String(matchedOrig.pincode || "").trim() === toPin
      ) {
        matchedDest = matchedOrig;
      } else if (!matchedDest && (toPin || toPlace)) {
        const destLabel = [toPlace, toPin ? `PIN ${toPin}` : ""].filter(Boolean).join(", ");
        const approved = await askApproval({
          title: "Destination Location Not Found",
          description: `Destination location (${destLabel}) was not found in the database. Would you like to add this Location?`,
          confirmText: "Yes, Add Location",
        });
        if (approved) {
          try {
            matchedDest = await apiClient<any>("/api/v1/general/locations", {
              method: "POST",
              body: JSON.stringify({
                city_name: toPlace || `PIN ${toPin}`,
                state: resolveGstState(raw.toStateCode ?? raw.actToStateCode),
                pincode: toPin || undefined,
                country: "India",
                is_pickup_point: true,
                is_drop_point: true,
              }),
            });
          } catch (createErr: any) {
            toast.error(createErr?.message || "Failed to add Destination Location.");
          }
        }
      }

      if (matchedOrig || matchedDest) {
        setLocations((prev) => {
          const next = [...prev];
          for (const loc of [matchedOrig, matchedDest]) {
            if (loc && !next.some((l) => String(l.id) === String(loc.id))) {
              next.push(loc);
            }
          }
          return next;
        });
      }

      // 2. Consignor Matching (by GSTIN or Name) + Approval if Missing
      const fromGstin = normGstin(raw.fromGstin);
      const fromTrade = String(ewbRes.from_trade_name || raw.fromTrdName || "").trim();
      let matchedConsigner = (freshConsigners || []).find(
        (c: any) =>
          (fromGstin && normGstin(c.gstin) === fromGstin) ||
          (fromTrade && normName(c.name) === normName(fromTrade))
      );
      if (!matchedConsigner && (fromTrade || fromGstin)) {
        const displayParty = fromTrade ? `${fromTrade}${fromGstin ? ` (${fromGstin})` : ""}` : fromGstin;
        const approved = await askApproval({
          title: "Consignor Not Found",
          description: `Consignor details (${displayParty}) not found in the database. Would you like to add this Consignor?`,
          confirmText: "Yes, Add Consignor",
        });
        if (approved) {
          try {
            const addr = [raw.fromAddr1, raw.fromAddr2].filter(Boolean).join(", ");
            const stateVal = resolveGstState(raw.fromStateCode ?? raw.actFromStateCode, matchedOrig?.state);
            const createdConsigner = await apiClient<any>("/api/v1/general/consigners", {
              method: "POST",
              body: JSON.stringify({
                name: fromTrade.length >= 2 ? fromTrade : fromGstin,
                gstin: fromGstin || undefined,
                pan: fromGstin.length >= 12 ? fromGstin.slice(2, 12) : undefined,
                address: addr || undefined,
                location_id: matchedOrig?.id || undefined,
                city: fromPlace || matchedOrig?.city_name || undefined,
                state: stateVal,
                pincode: fromPin || matchedOrig?.pincode || undefined,
                country: "India",
                is_active: true,
              }),
            });
            if (createdConsigner?.id) {
              matchedConsigner = createdConsigner;
              setConsigners((prev) => [createdConsigner, ...prev.filter((c) => c.id !== createdConsigner.id)]);
            }
          } catch (createErr: any) {
            toast.error(createErr?.message || "Failed to add Consignor.");
          }
        }
      }

      // 3. Consignee Matching (by GSTIN or Name) + Approval if Missing
      const toGstin = normGstin(raw.toGstin);
      const toTrade = String(ewbRes.to_trade_name || raw.toTrdName || "").trim();
      let matchedConsignee = (freshConsignees || []).find(
        (c: any) =>
          (toGstin && normGstin(c.gstin) === toGstin) ||
          (toTrade && normName(c.name) === normName(toTrade))
      );
      if (!matchedConsignee && (toTrade || toGstin)) {
        const displayParty = toTrade ? `${toTrade}${toGstin ? ` (${toGstin})` : ""}` : toGstin;
        const approved = await askApproval({
          title: "Consignee Not Found",
          description: `Consignee details (${displayParty}) not found in the database. Would you like to add this Consignee?`,
          confirmText: "Yes, Add Consignee",
        });
        if (approved) {
          try {
            const addr = [raw.toAddr1, raw.toAddr2].filter(Boolean).join(", ");
            const stateVal = resolveGstState(raw.toStateCode ?? raw.actToStateCode, matchedDest?.state);
            const createdConsignee = await apiClient<any>("/api/v1/general/consignees", {
              method: "POST",
              body: JSON.stringify({
                name: toTrade.length >= 2 ? toTrade : toGstin,
                gstin: toGstin || undefined,
                pan: toGstin.length >= 12 ? toGstin.slice(2, 12) : undefined,
                address: addr || undefined,
                location_id: matchedDest?.id || undefined,
                city: toPlace || matchedDest?.city_name || undefined,
                state: stateVal,
                pincode: toPin || matchedDest?.pincode || undefined,
                country: "India",
                is_active: true,
              }),
            });
            if (createdConsignee?.id) {
              matchedConsignee = createdConsignee;
              setConsignees((prev) => [createdConsignee, ...prev.filter((c) => c.id !== createdConsignee.id)]);
            }
          } catch (createErr: any) {
            toast.error(createErr?.message || "Failed to add Consignee.");
          }
        }
      }

      // 4. Vehicle Matching (Company Vehicle -> Market Vehicle -> Approval to add under Market Vehicle)
      // Note: Driver and Billing Client are intentionally NEVER auto-matched or auto-filled.
      const rawVeh = normReg(ewbRes.vehicle_number);
      let matchedVehicleSource = "MARKET";
      let matchedCompanyVehicleId = "";
      let matchedMarketVehicleId = "";
      let matchedVehicleNumber = "";
      let matchedVehicleType = "";
      if (rawVeh) {
        const compVeh: any = (freshCompVehs || []).find((v: any) => normReg(v.vehicle_number) === rawVeh);
        if (compVeh) {
          matchedVehicleSource = "COMPANY";
          matchedCompanyVehicleId = String(compVeh.id);
          matchedVehicleNumber = compVeh.vehicle_number || rawVeh;
          matchedVehicleType = compVeh.vehicle_type || "";
        } else {
          const mktVeh: any = (freshMktVehs || []).find((v: any) => normReg(v.vehicle_number) === rawVeh);
          if (mktVeh) {
            matchedVehicleSource = "MARKET";
            matchedMarketVehicleId = String(mktVeh.id);
            matchedVehicleNumber = mktVeh.vehicle_number || rawVeh;
            matchedVehicleType = mktVeh.vehicle_type || "";
          } else {
            const approved = await askApproval({
              title: "Vehicle Not Found",
              description: `Vehicle ${rawVeh} details not found in the database. Would you like to add it under Market Vehicle?`,
              confirmText: "Yes, Add Market Vehicle",
            });
            if (approved) {
              try {
                const createdVeh = await apiClient<any>("/api/v1/transport/market-vehicles", {
                  method: "POST",
                  body: JSON.stringify({
                    vehicle_number: rawVeh,
                    vehicle_type: "Commercial Truck",
                    ownership_type: "Market Vehicle",
                    capacity_mt: 0,
                    is_active: true,
                  }),
                });
                if (createdVeh?.id) {
                  matchedVehicleSource = "MARKET";
                  matchedMarketVehicleId = String(createdVeh.id);
                  matchedVehicleNumber = createdVeh.vehicle_number || rawVeh;
                  matchedVehicleType = createdVeh.vehicle_type || "";
                  setMarketVehicles((prev) => [createdVeh, ...prev.filter((v) => v.id !== createdVeh.id)]);
                }
              } catch (createErr: any) {
                toast.error(createErr?.message || "Failed to add Market Vehicle.");
              }
            }
          }
        }
      }

      // Quantity / Weight mapping based on GST UQC unit
      const firstItem = Array.isArray(raw.itemList) && raw.itemList.length > 0 ? raw.itemList[0] : {};
      const qtyUnit = String(firstItem?.qtyUnit || "").toUpperCase().trim();
      const rawQty = ewbRes.actual_weight !== null && ewbRes.actual_weight !== undefined ? Number(ewbRes.actual_weight) : NaN;
      let mappedWeightMt: string | undefined;
      let mappedPackageCount: number | undefined;
      if (!isNaN(rawQty) && rawQty > 0) {
        if (qtyUnit === "KGS" || qtyUnit === "KG") {
          mappedWeightMt = (rawQty / 1000).toFixed(3);
        } else if (["MTS", "MT", "TON", "TONS", "TONNES", ""].includes(qtyUnit)) {
          mappedWeightMt = rawQty.toFixed(3);
        } else {
          mappedPackageCount = Math.round(rawQty);
        }
      }

      setEwbPrefillInfo({
        ewbNumber: ewbRes.eway_bill_number || cleanEwb,
        isExpired: Boolean(ewbRes.is_expired),
        expiryDate: ewbRes.eway_bill_expiry || undefined,
      });
      openCreateDrawer(undefined, {
        ...ewbRes,
        matchedConsignerId: matchedConsigner ? String(matchedConsigner.id) : "",
        matchedConsigneeId: matchedConsignee ? String(matchedConsignee.id) : "",
        matchedOriginLocationId: matchedOrig ? String(matchedOrig.id) : "",
        matchedDestinationLocationId: matchedDest ? String(matchedDest.id) : "",
        matchedVehicleSource,
        matchedCompanyVehicleId,
        matchedMarketVehicleId,
        matchedVehicleNumber,
        matchedVehicleType,
        mappedWeightMt,
        mappedPackageCount,
      });

      if (ewbRes.is_expired) {
        toast.warning(`E-Way Bill #${cleanEwb} expired on ${ewbRes.eway_bill_expiry}. Details prefilled for review.`);
      } else {
        toast.success(`Fetched details for E-Way Bill #${cleanEwb}. Review and complete any missing fields.`);
      }
    } catch (err: any) {
      setEwbFetchError(err?.message || "Unable to fetch E-Way Bill details. Verify the number or try Manual booking.");
    } finally {
      setIsFetchingEwb(false);
    }
  };

  const handledJobIdsRef = useRef<Set<string>>(new Set());
  const handledEditIdsRef = useRef<Set<string>>(new Set());

  const handleCloseDrawer = useCallback(() => {
    setIsDrawerOpen(false);
    setEditingLrId(null);
    setEditingLrRecord(null);
    setDrawerError(null);
    setEwbPrefillInfo(null);
    if (typeof window !== "undefined") {
      const url = new URL(window.location.href);
      if (url.searchParams.has("job_id") || url.searchParams.has("id") || url.searchParams.has("edit")) {
        url.searchParams.delete("job_id");
        url.searchParams.delete("id");
        url.searchParams.delete("edit");
        window.history.replaceState({}, "", url.pathname + (url.search ? url.search : ""));
      }
    }
  }, []);

  // Auto-open create drawer if URL contains ?job_id=...
  useEffect(() => {
    if (typeof window !== "undefined" && jobs.length > 0 && !isDrawerOpen && !editingLrId) {
      const sp = new URLSearchParams(window.location.search);
      const qJobId = sp.get("job_id");
      if (qJobId && !handledJobIdsRef.current.has(qJobId)) {
        handledJobIdsRef.current.add(qJobId);
        openCreateDrawer(qJobId);
      }
    }
  }, [jobs, isDrawerOpen, editingLrId, openCreateDrawer]);

  // Auto-open edit drawer if URL contains ?id=... or ?edit=...
  useEffect(() => {
    if (typeof window !== "undefined" && !isDrawerOpen && !editingLrId) {
      const sp = new URLSearchParams(window.location.search);
      const qEditId = sp.get("id") || sp.get("edit");
      if (qEditId && !handledEditIdsRef.current.has(qEditId)) {
        handledEditIdsRef.current.add(qEditId);
        apiClient<LRRecord>(`/api/v1/transport/lrs/${qEditId}`)
          .then((record) => {
            if (record && record.id) {
              openEditDrawer(record);
            }
          })
          .catch(() => {});
      }
    }
  }, [isDrawerOpen, editingLrId, openEditDrawer]);

  // Auto-open shipment status drawer if URL contains ?status_id=... or ?status_lr=...
  useEffect(() => {
    if (typeof window !== "undefined" && !isStatusDrawerOpen) {
      const sp = new URLSearchParams(window.location.search);
      const qStatusId = sp.get("status_id") || sp.get("status_lr");
      if (qStatusId && !handledStatusIdsRef.current.has(qStatusId)) {
        handledStatusIdsRef.current.add(qStatusId);
        apiClient<LRRecord>(`/api/v1/transport/lrs/${qStatusId}`)
          .then((record) => {
            if (record && record.id) {
              handleOpenStatusDrawer(record);
            }
          })
          .catch(() => {});
      }
    }
  }, [isStatusDrawerOpen]);

  const handleSubmit = async (values: Record<string, any>) => {
    if (isSubmitting) return;
    if (!editingLrId && !seriesInfo?.configured && (!manualSeriesData || !manualSeriesData.ranges || manualSeriesData.ranges.length === 0)) {
      setDrawerError("No active LR series configured for this issuing office. Please setup or import the default series template in Settings > Series Master before creating an LR.");
      return;
    }
    setIsSubmitting(true);
    setDrawerError(null);
    try {
      const effectiveLrType = (lrMode || values.lr_type || "TRANSPORT").toUpperCase();
      const isTransportType = effectiveLrType === "TRANSPORT";
      const isWarehouseType = effectiveLrType === "WAREHOUSE";
      const selectedLoadType = loadTypes.find((lt) => String(lt.id) === String(values.load_type_id));

      const isCompanyVehicle = isTransportType && companyVehicles.some(
        (v) => (v.vehicle_number || "").trim().toUpperCase() === String(values.vehicle_number || "").trim().toUpperCase()
      );
      const vehicleSource = isCompanyVehicle ? "COMPANY" : (isTransportType ? (editingLrRecord?.vehicle_source || "MARKET") : "MARKET");

      // Validate load weight against vehicle payload capacity (Transport LR only)
      if (isTransportType) {
        const actualWeightVal = parseFloat(String(values.actual_weight_mt || 0));
        const chargedWeightVal = parseFloat(String(values.chargeable_weight_mt || 0));
        const maxWeightVal = Math.max(actualWeightVal, chargedWeightVal);
        const assignedVeh = [...companyVehicles, ...marketVehicles].find(
          (v) => (v.vehicle_number || "").trim().toUpperCase() === String(values.vehicle_number || "").trim().toUpperCase()
        );
        const vehCap = parseFloat(String(assignedVeh?.capacity_mt || 0));
        if (vehCap > 0 && maxWeightVal > vehCap) {
          toast.warning(
            `⚠️ Vehicle Overload Warning: Consignment weight (${maxWeightVal} MT) exceeds vehicle payload capacity (${vehCap} MT) for ${assignedVeh?.vehicle_number}.`
          );
        }
      }

      // Exclude completely empty rows while keeping rows with Invoice No, EWB, Value, CHA Ref, or Line Remarks
      const rawItems: LRInvoiceItem[] = values.invoice_items || [];
      const validItems = rawItems.filter(
        (it) =>
          (it.invoice_no && String(it.invoice_no).trim().length > 0) ||
          (it.eway_bill_number && String(it.eway_bill_number).trim().length > 0) ||
          (parseFloat(String(it.invoice_value || 0)) > 0) ||
          (it.cha_job_number && String(it.cha_job_number).trim().length > 0) ||
          (it.remarks && String(it.remarks).trim().length > 0)
      );
      const itemsToSave = validItems.map((it) => ({
        id: it.id || undefined,
        invoice_no: it.invoice_no && String(it.invoice_no).trim() ? String(it.invoice_no).trim() : null,
        invoice_date: it.invoice_date && String(it.invoice_date).trim() ? String(it.invoice_date).trim() : null,
        invoice_value: it.invoice_value && !isNaN(parseFloat(String(it.invoice_value))) ? parseFloat(String(it.invoice_value)) : 0,
        eway_bill_number: it.eway_bill_number && String(it.eway_bill_number).trim() ? String(it.eway_bill_number).trim() : null,
        eway_bill_date: it.eway_bill_date && String(it.eway_bill_date).trim() ? String(it.eway_bill_date).trim() : null,
        eway_bill_expiry: it.eway_bill_expiry && String(it.eway_bill_expiry).trim() ? String(it.eway_bill_expiry).trim() : null,
        cha_job_number: it.cha_job_number && String(it.cha_job_number).trim() ? String(it.cha_job_number).trim() : null,
        particulars: it.particulars && String(it.particulars).trim() ? String(it.particulars).trim() : null,
        remarks: it.remarks && String(it.remarks).trim() ? String(it.remarks).trim() : null,
      }));

      const invNos = itemsToSave.map((i) => String(i.invoice_no || "").trim()).filter(Boolean);
      const ewbNos = itemsToSave.map((i) => String(i.eway_bill_number || "").trim()).filter(Boolean);
      const firstItem = itemsToSave[0] || {};
      const totalInvVal = itemsToSave.reduce((sum, i) => sum + (parseFloat(String(i.invoice_value || 0)) || 0), 0);
      const combinedParts = itemsToSave.map((i) => String(i.particulars || "").trim()).filter(Boolean).join("; ");

      const freightAmt = parseFloat(values.freight_amount) || 0;
      const advAmt = parseFloat(values.advance_amount) || 0;
      const loadAmt = parseFloat(values.loading_charges) || 0;
      const unloadAmt = parseFloat(values.unloading_charges) || 0;
      const otherAmt = parseFloat(values.other_charges) || 0;
      const totFreight = freightAmt + loadAmt + unloadAmt + otherAmt;
      const balAmt = totFreight - advAmt;

      const payload = {
        ...values,
        lr_type: effectiveLrType,
        freight_rate: freightAmt,
        freight_amount: freightAmt,
        advance_amount: advAmt,
        loading_charges: loadAmt,
        unloading_charges: unloadAmt,
        other_charges: otherAmt,
        total_freight_amount: totFreight,
        balance_amount: balAmt,
        lr_number: values.lr_number ? String(values.lr_number).trim() : undefined,
        job_id: values.job_id ? parseInt(values.job_id, 10) : null,
        booking_status: values.booking_status || "Booked",
        issuing_office_id: activeOffice?.id || (editingLrRecord ? editingLrRecord.issuing_office_id : undefined),
        lr_series_id: values.lr_series_id && values.lr_series_id !== "default" ? parseInt(values.lr_series_id, 10) : null,
        dispatch_date: values.dispatch_date || new Date().toISOString().split("T")[0],
        lr_date: values.dispatch_date || new Date().toISOString().split("T")[0],
        appointment_date: values.appointment_date && String(values.appointment_date).trim() ? String(values.appointment_date).trim() : null,
        billing_customer_id: values.billing_customer_id ? parseInt(values.billing_customer_id, 10) : null,
        origin_location_id: values.origin_location_id ? parseInt(values.origin_location_id, 10) : null,
        destination_location_id: values.destination_location_id ? parseInt(values.destination_location_id, 10) : null,
        via: values.via ? String(values.via).trim() : null,
        consigner_id: values.consigner_id ? parseInt(values.consigner_id, 10) : null,
        consignee_id: values.consignee_id ? parseInt(values.consignee_id, 10) : null,
        vehicle_source: vehicleSource,
        vehicle_number: isTransportType && values.vehicle_number ? String(values.vehicle_number).trim().toUpperCase() : null,
        vehicle_type: isTransportType && values.vehicle_type ? String(values.vehicle_type).trim() : null,
        company_vehicle_id: isTransportType && isCompanyVehicle
          ? companyVehicles.find((cv: any) => (cv.vehicle_number || "").toUpperCase() === String(values.vehicle_number || "").trim().toUpperCase())?.id || null
          : null,
        market_vehicle_id: isTransportType && !isCompanyVehicle
          ? marketVehicles.find((mv: any) => (mv.vehicle_number || "").toUpperCase() === String(values.vehicle_number || "").trim().toUpperCase())?.id || null
          : null,
        driver_id: isTransportType && values.driver_id ? parseInt(String(values.driver_id), 10) : null,
        driver_name: isTransportType
          ? (values.driver_name
              ? String(values.driver_name).trim()
              : (values.driver_id
                  ? drivers.find((d: any) => String(d.id) === String(values.driver_id))?.name || null
                  : null))
          : null,
        driver_phone: isTransportType && values.driver_phone ? String(values.driver_phone).trim() : null,
        invoice_items: itemsToSave,
        eway_bill_number: ewbNos.length > 0 ? ewbNos.join(", ") : (values.eway_bill_number && String(values.eway_bill_number).trim() ? String(values.eway_bill_number).trim() : null),
        eway_bill_date: firstItem.eway_bill_date || (values.eway_bill_date && String(values.eway_bill_date).trim() ? String(values.eway_bill_date).trim() : null),
        eway_bill_expiry: firstItem.eway_bill_expiry || (values.eway_bill_expiry && String(values.eway_bill_expiry).trim() ? String(values.eway_bill_expiry).trim() : null),
        invoice_no: invNos.length > 0 ? invNos.join(", ") : (values.invoice_no && String(values.invoice_no).trim() ? String(values.invoice_no).trim() : null),
        invoice_date: firstItem.invoice_date || (values.invoice_date && String(values.invoice_date).trim() ? String(values.invoice_date).trim() : null),
        invoice_value: totalInvVal > 0 ? totalInvVal : (parseFloat(values.invoice_value) || 0),
        cha_job_number: firstItem.cha_job_number || (values.cha_job_number && String(values.cha_job_number).trim() ? String(values.cha_job_number).trim() : null),
        package_count: isWarehouseType ? 0 : (parseInt(values.package_count, 10) || 0),
        space_sqft: isWarehouseType && values.space_sqft !== undefined && values.space_sqft !== null && String(values.space_sqft).trim() !== ""
          ? parseFloat(String(values.space_sqft))
          : null,
        packing_method_id: values.packing_method_id ? parseInt(values.packing_method_id, 10) : null,
        actual_weight_mt: parseFloat(values.actual_weight_mt) || 0,
        chargeable_weight_mt: parseFloat(values.chargeable_weight_mt) || 0,
        bill_of_entry: values.bill_of_entry ? String(values.bill_of_entry).trim() : null,
        container_no: values.container_no ? String(values.container_no).trim() : null,
        seal_no: values.seal_no ? String(values.seal_no).trim() : null,
        load_type_id: values.load_type_id ? parseInt(values.load_type_id, 10) : null,
        load_type: selectedLoadType?.name || null,
        payment_type: values.payment_type || "To Be Billed",
        show_amounts_in_print: values.show_amounts_in_print === true || values.show_amounts_in_print === "show",
        eta: values.eta || null,
        particulars: combinedParts || (values.particulars ? String(values.particulars).trim() : null),
        remarks: values.remarks ? String(values.remarks).trim() : null,
      };

      const wasEditing = Boolean(editingLrId);
      let savedRecord: LRRecord;
      if (wasEditing) {
        // Edit existing LR record (PUT) - does NOT create duplicate records
        savedRecord = await apiClient<LRRecord>(`/api/v1/transport/lrs/${editingLrId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        // Create new LR record (POST)
        savedRecord = await apiClient<LRRecord>("/api/v1/transport/lrs", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }

      // Clear URL query parameter to avoid auto-reopening or duplicate submissions
      if (typeof window !== "undefined") {
        const url = new URL(window.location.href);
        if (url.searchParams.has("job_id") || url.searchParams.has("id") || url.searchParams.has("edit")) {
          url.searchParams.delete("job_id");
        url.searchParams.delete("id");
        url.searchParams.delete("edit");
          window.history.replaceState({}, "", url.pathname + (url.search ? url.search : ""));
        }
      }

      setIsDrawerOpen(false);
      setEditingLrId(null);
      setEditingLrRecord(null);
      setDrawerError(null);
      await Promise.all([loadData(), !wasEditing ? refreshLrSeries() : Promise.resolve()]);
      if (typeof window !== "undefined") {
        window.dispatchEvent(new Event("panther_jobs_updated"));
      }

      toast.success(wasEditing ? "Lorry Receipt updated successfully. Opening print preview." : "Lorry Receipt created successfully.");
      if (savedRecord) {
        setSelectedLrForView(savedRecord);
        setIsViewModalOpen(true);
      }
    } catch (err: any) {
      const message = err.message || "Failed to save Lorry Receipt. Please review the form and correct the required fields.";
      setDrawerError(message);
      toast.error(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  // 36-field structured form sections matching exact user request
  const formSections: FormSectionDef[] = useMemo(() => [
    {
      id: "sec_booking_header",
      title: "Booking & Voucher Authorization",
      description: "Job order linkage, booking status, issuing branch context, and series voucher number",
      columns: 2,
      customContent: selectedJob ? (
        <LinkedJobSummaryCard
          job={selectedJob}
          onUnlink={() => {
            setSelectedJob(null);
            formSetFieldValueRef.current?.("job_id", "");
            currentFormValuesRef.current.job_id = "";
            setFormInitialValues((prev) => ({ ...prev, job_id: "" }));
          }}
        />
      ) : null,
      fields: [
        {
          name: "job_id",
          label: "Select Job No.",
          type: "select",
          options: jobOptions,
          placeholder: "Choose linked job or Direct Booking",
          onAddNew: () => router.push("/transport/jobs"),
          addNewLabel: "+ Create New Job",
          addNewTitle: "Opens Trip Order creation in a new tab without losing current LR form progress",
          onChange: (newJobId) => {
            if (newJobId) {
              const matchedJob = jobs.find((j: any) => String(j.id) === String(newJobId)) as any;
              if (matchedJob) {
                setSelectedJob(matchedJob);

                // Ensure dropdown option lists include the matched job's entities so labels resolve
                if (matchedJob.origin_location_id && (matchedJob.origin_city || matchedJob.origin_location_name)) {
                  setLocations((prev) => {
                    if (prev.some((l) => String(l.id) === String(matchedJob.origin_location_id))) return prev;
                    return [...prev, { id: matchedJob.origin_location_id, city_name: matchedJob.origin_city || matchedJob.origin_location_name }];
                  });
                }
                if (matchedJob.destination_location_id && (matchedJob.destination_city || matchedJob.destination_location_name)) {
                  setLocations((prev) => {
                    if (prev.some((l) => String(l.id) === String(matchedJob.destination_location_id))) return prev;
                    return [...prev, { id: matchedJob.destination_location_id, city_name: matchedJob.destination_city || matchedJob.destination_location_name }];
                  });
                }
                if (matchedJob.billing_client_id && (matchedJob.billing_client_name || matchedJob.billing_party)) {
                  setBillingCustomers((prev) => {
                    if (prev.some((b) => String(b.id) === String(matchedJob.billing_client_id))) return prev;
                    return [...prev, { id: matchedJob.billing_client_id, name: matchedJob.billing_client_name || matchedJob.billing_party }];
                  });
                }
                if (matchedJob.consigner_id && matchedJob.consigner_name) {
                  setConsigners((prev) => {
                    if (prev.some((c) => String(c.id) === String(matchedJob.consigner_id))) return prev;
                    return [...prev, { id: matchedJob.consigner_id, name: matchedJob.consigner_name, code: matchedJob.consigner_code }];
                  });
                }
                if (matchedJob.consignee_id && matchedJob.consignee_name) {
                  setConsignees((prev) => {
                    if (prev.some((c) => String(c.id) === String(matchedJob.consignee_id))) return prev;
                    return [...prev, { id: matchedJob.consignee_id, name: matchedJob.consignee_name, code: matchedJob.consignee_code }];
                  });
                }

                const updates: Record<string, any> = {
                  job_id: String(newJobId),
                };
                if (matchedJob.consigner_id) {
                  updates.consigner_id = String(matchedJob.consigner_id);
                  formSetFieldValueRef.current?.("consigner_id", String(matchedJob.consigner_id));
                  setSelectedConsignerId(String(matchedJob.consigner_id));
                }
                if (matchedJob.consignee_id) {
                  updates.consignee_id = String(matchedJob.consignee_id);
                  formSetFieldValueRef.current?.("consignee_id", String(matchedJob.consignee_id));
                  setSelectedConsigneeId(String(matchedJob.consignee_id));
                }
                if (matchedJob.origin_location_id) {
                  updates.origin_location_id = String(matchedJob.origin_location_id);
                  formSetFieldValueRef.current?.("origin_location_id", String(matchedJob.origin_location_id));
                }
                if (matchedJob.destination_location_id) {
                  updates.destination_location_id = String(matchedJob.destination_location_id);
                  formSetFieldValueRef.current?.("destination_location_id", String(matchedJob.destination_location_id));
                }
                if (matchedJob.billing_client_id) {
                  updates.billing_customer_id = String(matchedJob.billing_client_id);
                  formSetFieldValueRef.current?.("billing_customer_id", String(matchedJob.billing_client_id));
                }
                if (matchedJob.estimated_packages !== undefined && matchedJob.estimated_packages !== null) {
                  updates.package_count = matchedJob.estimated_packages;
                  formSetFieldValueRef.current?.("package_count", matchedJob.estimated_packages);
                }
                if (matchedJob.estimated_weight_mt !== undefined && matchedJob.estimated_weight_mt !== null) {
                  const wt = String(matchedJob.estimated_weight_mt);
                  updates.actual_weight_mt = wt;
                  updates.chargeable_weight_mt = wt;
                  formSetFieldValueRef.current?.("actual_weight_mt", wt);
                  formSetFieldValueRef.current?.("chargeable_weight_mt", wt);
                }
                const dispatchDate = matchedJob.expected_dispatch_date || matchedJob.job_date;
                if (dispatchDate) {
                  updates.dispatch_date = dispatchDate;
                  formSetFieldValueRef.current?.("dispatch_date", dispatchDate);
                }
                if (matchedJob.cargo_description) {
                  updates.particulars = matchedJob.cargo_description;
                  formSetFieldValueRef.current?.("particulars", matchedJob.cargo_description);

                  const curItems = currentFormValuesRef.current?.invoice_items || [createEmptyInvoiceItem()];
                  const updatedItems = curItems.map((it: any, idx: number) => {
                    if (idx === 0 && (!it.particulars || it.particulars.trim() === "")) {
                      return { ...it, particulars: matchedJob.cargo_description };
                    }
                    return it;
                  });
                  updates.invoice_items = updatedItems;
                  formSetFieldValueRef.current?.("invoice_items", updatedItems);

                  if (loadTypes && loadTypes.length > 0) {
                    const cargoDescLower = matchedJob.cargo_description.toLowerCase();
                    const matchedLt = loadTypes.find((lt) => {
                      if (!lt.name) return false;
                      const ltNameLower = lt.name.toLowerCase();
                      return cargoDescLower.includes(ltNameLower) || ltNameLower.includes(cargoDescLower);
                    });
                    if (matchedLt) {
                      updates.load_type_id = String(matchedLt.id);
                      updates.load_type = matchedLt.name;
                      formSetFieldValueRef.current?.("load_type_id", String(matchedLt.id));
                    }
                  }
                }
                if (matchedJob.special_instructions) {
                  updates.remarks = matchedJob.special_instructions;
                  formSetFieldValueRef.current?.("remarks", matchedJob.special_instructions);
                }

                currentFormValuesRef.current = { ...currentFormValuesRef.current, ...updates };
                setFormInitialValues((prev) => ({ ...prev, ...updates }));

                const curVeh = currentFormValuesRef.current?.vehicle_number || selectedVehicleNumber;
                if (curVeh) {
                  checkOverload(
                    curVeh,
                    updates.actual_weight_mt || currentFormValuesRef.current?.actual_weight_mt,
                    updates.chargeable_weight_mt || currentFormValuesRef.current?.chargeable_weight_mt
                  );
                }
              }
            } else {
              setSelectedJob(null);
              const updates = { job_id: "" };
              currentFormValuesRef.current = { ...currentFormValuesRef.current, ...updates };
              setFormInitialValues((prev) => ({ ...prev, ...updates }));
            }
          },
        },
        {
          name: "booking_status",
          label: "Booking Status",
          type: "select",
          required: true,
          options: bookingStatusOptions,
          defaultValue: "Booked",
        },
        {
          name: "issuing_office_display",
          label: "Issuing Office",
          type: "text",
          disabled: true,
          disabledReason: "Autofetched from current active issuing office and fixed / read-only.",
          helperText: "🔒 Locked to current authorized operational branch context.",
        },
        {
          name: "lr_series_id",
          label: "Select Series",
          type: "select",
          disabled: Boolean(editingLrId) || seriesRangeOptions.length <= 1,
          disabledReason: editingLrId
            ? "Cannot modify series of an existing LR"
            : seriesRangeOptions.length <= 1
            ? "Only one series configured for this branch"
            : undefined,
          defaultValue: selectedSeriesId || (seriesRangeOptions[0]?.value ?? "default"),
          options: seriesRangeOptions,
          onChange: (newSeriesId) => {
            setSelectedSeriesId(newSeriesId);
            const matchedOption = seriesInfo?.series_options?.find((s: any) => String(s.id) === String(newSeriesId));
            const matchedManual = manualSeriesData?.ranges?.find((r) => String(r.id) === String(newSeriesId));
            const nextVal = matchedOption?.next_number_formatted || matchedManual?.available_options?.[0]?.value || seriesInfo?.next_number_formatted || "";
            if (nextVal) {
              formSetFieldValueRef.current?.("lr_number", nextVal);
            }
          },
          onAddNew: canAccessRoute("/settings/series-master") ? () => router.push("/settings/series-master") : undefined,
          addNewLabel: canAccessRoute("/settings/series-master") ? "+ Manage LR Series" : undefined,
          addNewTitle: canAccessRoute("/settings/series-master") ? "Configure Series Batches in Settings" : undefined,
        },
        {
          name: "lr_number",
          label: "LR Number (Locked)",
          type: "text",
          disabled: true,
          disabledReason: "Automatically assigned from the selected Series upon saving.",
          required: false,
          placeholder: isSeriesLoading
            ? "Checking series..."
            : (seriesInfo?.configured ? seriesInfo?.next_number_formatted : "") || "Auto-allocated",
          helperText: isSeriesLoading
            ? "Checking active series configuration..."
            : seriesInfo?.configured
            ? `Preview: ${seriesInfo.next_number_formatted}. Unique sequence number is generated automatically from the active series.`
            : "No active series configured for this branch. Configure in Settings → Series Master.",
        },
        {
          name: "dispatch_date",
          label: "Dispatch Date",
          type: "date",
          required: (values) => values.booking_status !== "Reserved",
          defaultValue: new Date().toISOString().split("T")[0],
          helperText: "Single consistent dispatch date across LR print, table list, and transport registers.",
        },
        {
          name: "appointment_date",
          label: "Appointment Date",
          type: "date",
          placeholder: "Appointment date for scheduling",
        },
      ],
    },
    {
      id: "sec_parties_route",
      title: "Commercial Parties & Transit Route",
      description: "Billing customer, origin/destination hubs, transit corridors, and party address validation",
      columns: 2,
      fields: [
        {
          name: "billing_customer_id",
          label: "Billing Customer",
          type: "select",
          required: true,
          options: billingCustomerOptions,
          onAddNew: () => openMasterTab({ type: "billing_client", title: "Add Billing Client", onSuccess: handleBillingClientCreated }),
          addNewLabel: "+ New Customer",
          addNewTitle: "Opens Billing Customer creation in a new TMS tab without losing form progress",
          helperText: "Click '+' to create customer in a new tab; automatically selected upon return.",
        },
        {
          name: "origin_location_id",
          label: "Origin Hub",
          type: "select",
          required: (values) => values.booking_status !== "Reserved",
          options: locationOptions,
          onSearch: searchLocationOptions,
          placeholder: "Select origin city / dispatch hub",
          onAddNew: () => openMasterTab({ type: "location", title: "Add Location", onSuccess: (rec) => handleLocationCreated(rec, "origin_location_id") }),
          addNewLabel: "+ New Location",
          addNewTitle: "Opens Location creation in a new TMS tab without losing form progress",
        },
        {
          name: "destination_location_id",
          label: "Destination Hub",
          type: "select",
          required: (values) => values.booking_status !== "Reserved",
          options: locationOptions,
          onSearch: searchLocationOptions,
          placeholder: "Select delivery city / destination hub",
          onAddNew: () => openMasterTab({ type: "location", title: "Add Location", onSuccess: (rec) => handleLocationCreated(rec, "destination_location_id") }),
          addNewLabel: "+ New Location",
          addNewTitle: "Opens Location creation in a new TMS tab without losing form progress",
        },
        {
          name: "via",
          label: "Via",
          type: "select",
          options: transitLocationOptions,
          onSearch: searchTransitLocationOptions,
          placeholder: "Select transit location",
          onAddNew: () => openMasterTab({ type: "location", title: "Add Location", onSuccess: handleViaLocationCreated }),
          addNewLabel: "+ New Location",
          addNewTitle: "Opens Location creation in a new TMS tab without losing form progress",
          helperText: "Select a transit location or add a new hub.",
        },
        {
          name: "consigner_id",
          label: "Consignor",
          type: "select",
          required: (values) => values.booking_status !== "Reserved",
          options: consignerOptions,
          onChange: (val) => setSelectedConsignerId(String(val)),
          onAddNew: () => openMasterTab({ type: "consigner", title: "Add Consignor", onSuccess: handleConsignerCreated }),
          addNewLabel: "+ New Consignor",
          addNewTitle: "Opens Consignor creation in a new TMS tab without losing form progress",
          helperText: selectedConsignerAddress
            ? `📍 Address: ${selectedConsignerAddress}`
            : "Select Consignor to view registered address below.",
        },
        {
          name: "consignee_id",
          label: "Consignee",
          type: "select",
          required: (values) => values.booking_status !== "Reserved",
          options: consigneeOptions,
          onChange: (val) => setSelectedConsigneeId(String(val)),
          onAddNew: () => openMasterTab({ type: "consignee", title: "Add Consignee", onSuccess: handleConsigneeCreated }),
          addNewLabel: "+ New Consignee",
          addNewTitle: "Opens Consignee creation in a new TMS tab without losing form progress",
          helperText: selectedConsigneeAddress
            ? `📍 Address: ${selectedConsigneeAddress}`
            : "Select Consignee to view registered address below.",
        },
      ],
    },
    ...(lrMode === "TRANSPORT" ? [{
      id: "sec_vehicle_driver",
      title: "Vehicle Fleet & Driver Assignment",
      description: "Truck registration, vehicle configuration, operating driver credentials, and ETA",
      columns: 2 as const,
      fields: [
        {
          name: "vehicle_number",
          label: "Truck No.",
          type: "select" as const,
          required: (values: Record<string, any>) => values.booking_status !== "Reserved",
          options: truckOptions,
          placeholder: "Select company or market truck",
          onAddNew: () => setIsVehicleTypePromptOpen(true),
          addNewLabel: "+ Add Truck",
          addNewTitle: "Choose whether to add a company truck or market truck",
          onChange: (newVehNum: any) => {
            setSelectedVehicleNumber(String(newVehNum || ""));
            const allVehs = [...companyVehicles, ...marketVehicles];
            const match = allVehs.find((v) => (v.vehicle_number || "").toUpperCase() === String(newVehNum || "").toUpperCase());
            if (match?.vehicle_type) {
              formSetFieldValueRef.current?.("vehicle_type", match.vehicle_type);
            }
            if (match && (match as any).default_driver_id) {
              const drvId = String((match as any).default_driver_id);
              formSetFieldValueRef.current?.("driver_id", drvId);
              const drvMatch = drivers.find((d: any) => String(d.id) === drvId);
              if (drvMatch) {
                formSetFieldValueRef.current?.("driver_name", drvMatch.name || "");
                formSetFieldValueRef.current?.("driver_phone", drvMatch.phone || "");
                formSetFieldValueRef.current?.("driver_license", drvMatch.license_number || "");
              }
            }
            checkOverload(String(newVehNum || ""), currentFormValuesRef.current?.actual_weight_mt, currentFormValuesRef.current?.chargeable_weight_mt);
          },
          helperText: selectedJob
            ? "⚠️ Truck assignment required — Job order indents do not specify a vehicle registration."
            : "Select the registration number of the assigned vehicle.",
        },
        {
          name: "vehicle_type",
          label: "Vehicle Type / Class",
          type: "select" as const,
          options: vehicleTypeOptions,
          placeholder: "Select vehicle chassis / body type",
        },
        {
          name: "driver_id",
          label: "Assigned Driver (Driver Master)",
          type: "select" as const,
          options: driverOptions,
          placeholder: "Select driver...",
          helperText: "Select driver from Driver Master to auto-fill mobile number and licence details.",
          onChange: (driverId: any) => {
            if (driverId) {
              const match = drivers.find((d: any) => String(d.id) === String(driverId));
              if (match) {
                formSetFieldValueRef.current?.("driver_name", match.name || "");
                formSetFieldValueRef.current?.("driver_phone", match.phone || "");
                formSetFieldValueRef.current?.("driver_license", match.license_number || "");
              }
            } else {
              formSetFieldValueRef.current?.("driver_name", "");
              formSetFieldValueRef.current?.("driver_phone", "");
              formSetFieldValueRef.current?.("driver_license", "");
            }
          },
        },
        {
          name: "driver_phone",
          label: "Driver Mobile No.",
          type: "text" as const,
          placeholder: "e.g. 9876543210",
          helperText: "Valid 10-digit mobile number.",
        },
        {
          name: "driver_license",
          label: "Driver Licence No. (DL)",
          type: "text" as const,
          placeholder: "e.g. MH14 20110001234",
          helperText: "Driving licence number for statutory transit compliance.",
        },
        {
          name: "eta",
          label: "ETA (Estimated Time of Arrival)",
          type: "date" as const,
          placeholder: "Estimated delivery date",
        },
      ],
    }] : []),
    {
      id: "sec_cargo_pack",
      title: "Cargo Packaging & Weight Specifications",
      description: "Load category, package count, packing method, container notes, and scale weights",
      columns: 2,
      fields: [
        {
          name: "particulars",
          label: "Cargo Description / Commodities",
          type: "text",
          placeholder: "e.g. Industrial Machinery, Steel Coils, FMCG Goods",
          helperText: "Carried on LR consignment note; auto-populated from linked Job or Invoice Particulars.",
        },
        {
          name: "load_type_id",
          label: "Load Type",
          type: "select",
          options: loadTypeOptions,
          onAddNew: () => openMasterTab({ type: "load_type", title: "Add Load Type", onSuccess: handleLoadTypeCreated }),
          addNewLabel: "+ New Load Type",
          addNewTitle: "Opens Load Type creation in a new TMS tab without losing form progress",
          helperText: "Managed under General > Load Type master; automatically populates here.",
        },
        ...(lrMode === "WAREHOUSE"
          ? [{
              name: "space_sqft",
              label: "Space (sq.ft)",
              type: "number" as const,
              placeholder: "e.g. 1200",
            }]
          : [{
              name: "package_count",
              label: "No. of Packages",
              type: "number" as const,
              placeholder: "e.g. 50",
              required: (values: Record<string, any>) => values.booking_status !== "Reserved",
            }]),
        {
          name: "packing_method_id",
          label: "Method of Packing",
          type: "select",
          options: packingMethodOptions,
          placeholder: "e.g. Wooden Pallet, Gunny Bag, Corrugated Box",
          onAddNew: () => openMasterTab({ type: "packing_method", title: "Add Packing Method", onSuccess: handlePackingMethodCreated }),
          addNewLabel: "+ New Packing Method",
          addNewTitle: "Opens Packing Method creation in a new TMS tab without losing form progress",
          helperText: "Managed under General > Packing Method; automatically selected here.",
        },
        {
          name: "actual_weight_mt",
          label: "Actual Weight (MT)",
          type: "number",
          placeholder: "e.g. 15.500",
          helperText: "Actual weighbridge weight in Metric Tonnes.",
          onChange: (val) => {
            const vNum = currentFormValuesRef.current?.vehicle_number || selectedVehicleNumber;
            if (vNum) checkOverload(vNum, val, currentFormValuesRef.current?.chargeable_weight_mt);
          },
        },
        {
          name: "chargeable_weight_mt",
          label: "Charged Weight (MT)",
          type: "number",
          placeholder: "e.g. 16.000",
          helperText: "Billed / chargeable weight in Metric Tonnes.",
          onChange: (val) => {
            const vNum = currentFormValuesRef.current?.vehicle_number || selectedVehicleNumber;
            if (vNum) checkOverload(vNum, currentFormValuesRef.current?.actual_weight_mt, val);
          },
        },
        {
          name: "bill_of_entry",
          label: "Bill of Entry",
          type: "text",
          placeholder: "Import/Export Bill of Entry reference",
        },
        {
          name: "container_no",
          label: "Container No.",
          type: "text",
          placeholder: "e.g. MSKU-123456-7",
        },
        {
          name: "seal_no",
          label: "Seal No.",
          type: "text",
          placeholder: "Enter seal number",
        },
      ],
    },
    {
      id: "sec_commercial_freight",
      title: "Commercial Freight & Billing Terms",
      description: "Basic freight charges, handling add-ons, driver/transporter advances, and payment type",
      columns: 2,
      fields: [
        {
          name: "freight_amount",
          label: "Basic Freight Amount (₹)",
          type: "number",
          placeholder: "e.g. 15000.00",
          helperText: "Agreed base freight charges for the consignment.",
        },
        {
          name: "advance_amount",
          label: "Advance Amount (₹)",
          type: "number",
          placeholder: "e.g. 5000.00",
          helperText: "Advance paid at booking.",
        },
        {
          name: "loading_charges",
          label: "Loading / Handling Charges (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "unloading_charges",
          label: "Unloading Charges (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "other_charges",
          label: "Other / Statistical Charges (₹)",
          type: "number",
          placeholder: "0.00",
        },
        {
          name: "payment_type",
          label: "Payment Type",
          type: "select",
          required: (values) => values.booking_status !== "Reserved",
          options: paymentTypeOptions,
          defaultValue: "To Be Billed",
        },
        {
          name: "show_amounts_in_print",
          label: "Amounts in Print",
          type: "custom",
          customRender: ({ value, onChange }) => (
            <div className="flex items-center gap-5 pt-1">
              {[
                { label: "Hide (show payment status)", value: false },
                { label: "Show amounts", value: true },
              ].map((option) => (
                <label key={option.label} className="inline-flex items-center gap-2 text-sm text-slate-700 dark:text-slate-300 cursor-pointer">
                  <input
                    type="radio"
                    name="show_amounts_in_print"
                    checked={Boolean(value) === option.value}
                    onChange={() => onChange(option.value)}
                    className="h-4 w-4 accent-indigo-600"
                  />
                  {option.label}
                </label>
              ))}
            </div>
          ),
        },
      ],
    },
    {
      id: "sec_compliance_invoicing_table",
      title: "Invoicing, E-Way Bills & Consignment Particulars",
      description: "Record multiple commercial invoices, E-Way bill compliance lifecycles, and cargo descriptions under this single Lorry Receipt.",
      columns: 1,
      fields: [
        {
          name: "invoice_items",
          label: "",
          hideLabel: true,
          type: "custom",
          colSpan: 4,
          defaultValue: [createEmptyInvoiceItem()],
          customRender: ({ value, onChange, values, setFieldValue }) => (
            <LRInvoiceItemsTable
              items={value || []}
              onChange={onChange}
              onEwbFetched={(ewbData) => {
                if (ewbData?.vehicle_number && (!values?.vehicle_number || String(values.vehicle_number).trim() === "")) {
                  setFieldValue("vehicle_number", ewbData.vehicle_number);
                }
                if (ewbData?.remarks && (!values?.remarks || String(values.remarks).trim() === "")) {
                  setFieldValue("remarks", ewbData.remarks);
                }
              }}
            />
          ),
        },
        {
          name: "remarks",
          label: "Overall Consignment Remarks / Instructions",
          type: "textarea",
          placeholder: "General delivery instructions, unloading requirements, transit notes for driver & consignee...",
          colSpan: 4,
        },
      ],
    },
  ], [
    jobOptions,
    bookingStatusOptions,
    activeOfficeDisplay,
    seriesRangeOptions,
    lrNumberOptions,
    paymentTypeOptions,
    billingCustomerOptions,
    locationOptions,
    transitLocationOptions,
    marketVehicleOptions,
    companyVehicleOptions,
    truckOptions,
    driverOptions,
    consignerOptions,
    consigneeOptions,
    selectedConsignerAddress,
    selectedConsigneeAddress,
    vehicleTypeOptions,
    loadTypeOptions,
    packingMethodOptions,
    jobs,
    manualSeriesData,
    selectedJob,
    checkOverload,
    selectedVehicleNumber,
    lrMode,
  ]);

  const columns: ColumnDef<LRRecord>[] = [
    {
      key: "lr_number",
      header: "LR / GR Number",
      sortable: true,
      sticky: "left",
      nowrap: true,
      minWidth: "145px",
      defaultVisible: true,
      cell: (row) => (
        <div className="whitespace-nowrap">
          <div className="flex items-center gap-1.5 whitespace-nowrap">
            <button
              type="button"
              onClick={() => {
                setSelectedLrForView(row);
                setIsViewModalOpen(true);
              }}
              className="font-mono font-bold text-slate-900 dark:text-white hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors text-xs text-left cursor-pointer whitespace-nowrap"
              title={`LR ${row.lr_number} — Click to view and print Lorry Receipt`}
            >
              {row.lr_number}
            </button>
            {row.lr_type && row.lr_type !== "TRANSPORT" && (
              <span
                className={cn(
                  "text-[9px] font-bold uppercase px-1.5 py-0.5 rounded border whitespace-nowrap",
                  row.lr_type === "WAREHOUSE"
                    ? "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800"
                    : "bg-purple-50 text-purple-700 border-purple-200 dark:bg-purple-950/40 dark:text-purple-300 dark:border-purple-800"
                )}
              >
                {row.lr_type}
              </span>
            )}
          </div>
          <div className="2xl:hidden text-[11px] font-mono text-slate-500 dark:text-slate-400 mt-0.5 whitespace-nowrap">
            {formatDate(row.dispatch_date || row.lr_date)}
          </div>
        </div>
      ),
    },
    {
      key: "lr_date",
      header: "Dispatch Date",
      sortable: true,
      nowrap: true,
      minWidth: "105px",
      hideBelow: "2xl",
      defaultVisible: true,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300 whitespace-nowrap">
          {formatDate(row.dispatch_date || row.lr_date)}
        </span>
      ),
    },
    {
      key: "vehicle_number",
      header: "Truck Number",
      sortable: true,
      nowrap: true,
      minWidth: "110px",
      hideBelow: "2xl",
      defaultVisible: true,
      cell: (row) => (
        <VehiclePlate vehicleNumber={row.vehicle_number} source={row.vehicle_source as any} />
      ),
    },
    {
      key: "billing_customer_name",
      header: "Billing Customer",
      sortable: true,
      minWidth: "145px",
      maxWidth: "175px",
      defaultVisible: true,
      cell: (row) => (
        <div className="min-w-[125px] max-w-[165px]">
          <FullValueText
            text={row.billing_customer_name}
            maxLines={2}
            popoverTitle="Billing Customer"
            className="text-xs font-medium text-slate-800 dark:text-slate-200 leading-snug"
          />
        </div>
      ),
    },
    {
      key: "origin_city",
      header: "Origin",
      sortable: true,
      minWidth: "100px",
      maxWidth: "130px",
      hideBelow: "2xl",
      defaultVisible: true,
      cell: (row) => (
        <div className="min-w-[85px] max-w-[120px]">
          <FullValueText
            text={row.origin_location_display || row.origin_city}
            maxLines={2}
            popoverTitle="Origin Hub"
            className="text-xs font-medium text-slate-900 dark:text-slate-100 leading-snug"
          />
        </div>
      ),
    },
    {
      key: "destination_city",
      header: "Destination",
      sortable: true,
      minWidth: "105px",
      maxWidth: "135px",
      defaultVisible: true,
      cell: (row) => (
        <div className="min-w-[88px] max-w-[125px]">
          <FullValueText
            text={row.destination_location_display || row.destination_city}
            maxLines={2}
            popoverTitle="Destination Hub"
            className="text-xs font-medium text-slate-900 dark:text-slate-100 leading-snug"
          />
        </div>
      ),
    },
    {
      key: "shipment_status",
      header: "Shipment Status",
      sortable: true,
      minWidth: "120px",
      maxWidth: "160px",
      defaultVisible: true,
      cell: (row) => {
        const sStatus = row.shipment_status || "Pending";
        const badgeColor =
          sStatus === "Delivered"
            ? "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800"
            : sStatus === "In Transit"
            ? "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/40 dark:text-blue-300 dark:border-blue-800"
            : "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800";
        return (
          <div className="flex items-center gap-1.5 flex-wrap">
            <span className={cn("inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border whitespace-nowrap", badgeColor)}>
              {sStatus}
            </span>
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                handleOpenStatusDrawer(row);
              }}
              className="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-medium rounded-md bg-indigo-50 hover:bg-indigo-100 dark:bg-indigo-950/40 dark:hover:bg-indigo-900/50 text-indigo-700 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800 transition-colors cursor-pointer whitespace-nowrap"
              title={`Update Shipment Status for LR #${row.lr_number}`}
            >
              <RefreshCw className="w-3 h-3" />
              <span>Update</span>
            </button>
          </div>
        );
      },
    },
    {
      key: "fastag_tracking",
      header: "FASTag Tracking",
      align: "center",
      minWidth: "130px",
      defaultVisible: false,
      cell: (row) => {
        if (!row.vehicle_number) {
          return <span className="text-xs text-slate-400 italic">No vehicle</span>;
        }
        return (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              router.push(`/tracking/fastag?vehicle=${encodeURIComponent(row.vehicle_number)}`);
            }}
            className="inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold rounded-lg bg-indigo-50 hover:bg-indigo-100 dark:bg-indigo-950/40 dark:hover:bg-indigo-900/50 text-indigo-700 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800 transition-colors shadow-2xs group cursor-pointer whitespace-nowrap"
            title={`Track FASTag toll movements for ${row.vehicle_number}`}
          >
            <Navigation className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400 group-hover:scale-110 transition-transform" />
            <span>Track FASTag</span>
          </button>
        );
      },
    },
    {
      key: "linkage",
      header: "Linked Documents",
      minWidth: "195px",
      maxWidth: "220px",
      defaultVisible: true,
      cell: (row) => {
        const hasJob = Boolean(row.job_number || row.job_id);
        const hasChallan = Boolean(row.challan_number || row.challan_id);
        const hasInvoice = Boolean(row.invoice_number || row.invoice_id);
        const jobLabel = `Job #${row.job_number || row.job_id}`;

        return (
          <div className="flex flex-col gap-1 items-start min-w-[175px] max-w-[205px]">
            {/* Primary Document: Job Order + 360 trace icon */}
            <div className="flex items-center gap-1.5 w-full min-w-0">
              {hasJob ? (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleOpenJobPrint(row.job_id, row.job_number);
                  }}
                  className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 hover:bg-emerald-100 dark:hover:bg-emerald-900/40 transition-colors cursor-pointer min-w-0 max-w-[170px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500"
                  title={row.job_number ? `${jobLabel} — Click to open Job Order print preview` : "Click to open Job Order print preview"}
                >
                  <Check className="w-3 h-3 text-emerald-600 dark:text-emerald-400 shrink-0" />
                  <span className="font-mono truncate">{jobLabel}</span>
                </button>
              ) : (
                <span
                  className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[11px] text-slate-400 dark:text-slate-500 bg-slate-50 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800 whitespace-nowrap"
                  title="Direct booking without prior job order"
                >
                  <span>Direct LR</span>
                </span>
              )}

              {/* 360 Traceability Shortcut */}
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  router.push(`/transport/consignment-360?q=${encodeURIComponent(row.lr_number)}`);
                }}
                className="p-1 text-slate-400 hover:text-emerald-600 hover:bg-emerald-50 dark:hover:bg-emerald-950/50 rounded transition-colors ml-auto cursor-pointer shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500"
                title={`Open 360° Traceability Lifecycle for ${row.lr_number}`}
                aria-label={`Open 360 traceability for ${row.lr_number}`}
              >
                <ScanSearch className="w-3.5 h-3.5" />
              </button>
            </div>

            {/* Downstream Chain: Challan & Invoice */}
            <div className="flex items-center gap-1 w-full flex-wrap min-w-0">
              {hasChallan && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleOpenChallanPrint(row.challan_id, row.challan_number);
                  }}
                  className="inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px] font-semibold bg-blue-50 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800 hover:bg-blue-100 transition-colors cursor-pointer max-w-[185px]"
                  title={row.challan_number ? `Hire Challan #${row.challan_number} — Click to open print preview` : "Click to open Hire Challan print preview"}
                >
                  <Check className="w-2.5 h-2.5 text-blue-600 dark:text-blue-400 shrink-0" />
                  <span className="truncate">{row.challan_number ? `HC #${row.challan_number}` : "Challan"}</span>
                </button>
              )}

              {hasInvoice && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleOpenInvoicePrint(row.invoice_id, row.invoice_number, row.id);
                  }}
                  className="inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px] font-semibold bg-purple-50 dark:bg-purple-950/50 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800 hover:bg-purple-100 transition-colors cursor-pointer max-w-[185px]"
                  title={row.invoice_number ? `Freight Invoice #${row.invoice_number} — Click to open print preview` : "Click to open Freight Invoice print preview"}
                >
                  <Check className="w-2.5 h-2.5 text-purple-600 dark:text-purple-400 shrink-0" />
                  <span className="truncate">{row.invoice_number ? `Inv #${row.invoice_number}` : "Invoiced"}</span>
                </button>
              )}

              {!hasChallan && !hasInvoice && (
                <span className="text-[10px] text-slate-400 dark:text-slate-500 whitespace-nowrap">
                  {row.status === "DELIVERED" ? "Completed" : "Awaiting Challan/Inv"}
                </span>
              )}
            </div>
          </div>
        );
      },
    },
    {
      key: "booking_status",
      header: "Booking Status",
      align: "center",
      minWidth: "120px",
      defaultVisible: false,
      cell: (row) => {
        const bStatus = row.booking_status || (row.status === "CANCELLED" ? "Canceled" : "Booked");
        const badgeColor =
          bStatus === "Canceled"
            ? "bg-rose-50 text-rose-700 border-rose-200"
            : bStatus === "Reserved"
            ? "bg-purple-50 text-purple-700 border-purple-200"
            : "bg-emerald-50 text-emerald-700 border-emerald-200";
        return (
          <span className={`inline-block px-2 py-0.5 rounded-full text-xs font-semibold border ${badgeColor}`}>
            {bStatus}
          </span>
        );
      },
    },
    {
      key: "status",
      header: "Lifecycle Status",
      align: "center",
      minWidth: "130px",
      defaultVisible: false,
      cell: (row) => <StatusBadge status={row.status} />,
    },
    {
      key: "consigner_name",
      header: "Consignor (From)",
      sortable: true,
      minWidth: "185px",
      defaultVisible: false,
      cell: (row) => (
        <div className="text-xs min-w-[165px] max-w-[230px]">
          <FullValueText
            text={row.consigner_name}
            maxLines={2}
            popoverTitle="Consignor"
            className="font-semibold text-slate-900 dark:text-slate-100"
          />
          {row.consigner_address && (
            <FullValueText
              text={row.consigner_address}
              maxLines={1}
              popoverTitle="Consignor Address"
              className="text-[11px] text-slate-400 mt-0.5"
            />
          )}
        </div>
      ),
    },
    {
      key: "consignee_name",
      header: "Consignee (To)",
      sortable: true,
      minWidth: "185px",
      defaultVisible: false,
      cell: (row) => (
        <div className="text-xs min-w-[165px] max-w-[230px]">
          <FullValueText
            text={row.consignee_name}
            maxLines={2}
            popoverTitle="Consignee"
            className="font-semibold text-slate-900 dark:text-slate-100"
          />
          {row.consignee_address && (
            <FullValueText
              text={row.consignee_address}
              maxLines={1}
              popoverTitle="Consignee Address"
              className="text-[11px] text-slate-400 mt-0.5"
            />
          )}
        </div>
      ),
    },
    {
      key: "vehicle_source",
      header: "Vehicle Source",
      minWidth: "115px",
      defaultVisible: false,
      cell: (row) => (
        <span className={cn(
          "px-2 py-0.5 rounded text-[11px] font-semibold uppercase tracking-wider border",
          row.vehicle_source === "MARKET"
            ? "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800"
            : "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/40 dark:text-blue-300 dark:border-blue-800"
        )}>
          {row.vehicle_source === "COMPANY" ? "OWN TRUCK (OTC)" : row.vehicle_source === "MARKET" ? "MARKET (HC)" : (row.vehicle_source || "FLEET")}
        </span>
      ),
    },
    {
      key: "driver_name",
      header: "Driver Name",
      minWidth: "130px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs text-slate-800 dark:text-slate-200">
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
      key: "issuing_office_name",
      header: "Issuing Office",
      sortable: true,
      minWidth: "120px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300">
          {row.issuing_office_name || "—"}
        </span>
      ),
    },
    {
      key: "chargeable_weight_mt",
      header: "Weight (MT)",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "115px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-semibold text-slate-900 dark:text-slate-100 font-mono">
          {row.chargeable_weight_mt ? `${parseFloat(String(row.chargeable_weight_mt))} MT` : "0 MT"}
        </span>
      ),
    },
    {
      key: "actual_weight_mt",
      header: "Actual Wt (MT)",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "115px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300 font-mono">
          {row.actual_weight_mt ? `${parseFloat(String(row.actual_weight_mt))} MT` : "—"}
        </span>
      ),
    },
    {
      key: "package_count",
      header: "Packages",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "95px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs text-slate-800 dark:text-slate-200 font-mono">
          {row.package_count || 0}
        </span>
      ),
    },
    {
      key: "load_type",
      header: "Load Type",
      minWidth: "105px",
      defaultVisible: false,
      cell: (row) => (
        row.load_type_name || row.load_type ? (
          <span className="px-1.5 py-0.5 rounded text-[10px] bg-indigo-50 text-indigo-700 border border-indigo-200 font-medium">
            {row.load_type_name || row.load_type}
          </span>
        ) : "—"
      ),
    },
    {
      key: "particulars",
      header: "Cargo / Goods",
      minWidth: "155px",
      defaultVisible: false,
      cell: (row) => (
        <div className="min-w-[135px] max-w-[200px]">
          <FullValueText
            text={row.particulars}
            maxLines={2}
            popoverTitle="Cargo / Goods"
            className="text-xs text-slate-700 dark:text-slate-300"
          />
        </div>
      ),
    },
    {
      key: "total_freight_amount",
      header: "Freight Amount",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "125px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-semibold text-slate-900 dark:text-slate-100 font-mono">
          {formatCurrency(row.total_freight_amount)}
        </span>
      ),
    },
    {
      key: "advance_amount",
      header: "Advance",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "110px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs text-slate-700 dark:text-slate-300 font-mono">
          {formatCurrency(row.advance_amount)}
        </span>
      ),
    },
    {
      key: "balance_amount",
      header: "Balance",
      sortable: true,
      isNumeric: true,
      align: "right",
      minWidth: "115px",
      defaultVisible: false,
      cell: (row) => (
        <span className={cn(
          "font-mono font-bold text-xs",
          parseFloat(String(row.balance_amount)) > 0
            ? "text-rose-600 dark:text-rose-400"
            : "text-emerald-600 dark:text-emerald-400"
        )}>
          {formatCurrency(row.balance_amount)}
        </span>
      ),
    },
    {
      key: "eway_bill_number",
      header: "E-Way Bill No.",
      minWidth: "130px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-700 dark:text-slate-300">
          {row.eway_bill_number || "—"}
        </span>
      ),
    },
    {
      key: "job_number",
      header: "Job Number",
      minWidth: "120px",
      defaultVisible: false,
      cell: (row) => (
        <span className="text-xs font-mono text-slate-700 dark:text-slate-300">
          {row.job_number || "—"}
        </span>
      ),
    },
  ];

  const actions: RowAction<LRRecord>[] = [
    {
      label: "View 360° Traceability",
      icon: <ScanSearch className="w-3.5 h-3.5 text-emerald-600" />,
      onClick: (row) => {
        router.push(`/transport/consignment-360?q=${encodeURIComponent(row.lr_number)}`);
      },
    },
    {
      label: "View & Print LR",
      icon: <Printer className="w-3.5 h-3.5" />,
      onClick: (row) => {
        setSelectedLrForView(row);
        setIsViewModalOpen(true);
      },
    },
    {
      label: "Edit LR",
      icon: <Edit className="w-3.5 h-3.5 text-primary" />,
      onClick: (row) => {
        openEditDrawer(row);
      },
    },
    {
      label: "Dispatch / In Transit",
      disabled: (row) => row.status !== "BOOKED" && row.status !== "LOADED",
      onClick: async (row) => {
        try {
          await apiClient(`/api/v1/transport/lrs/${row.id}/transition`, {
            method: "POST",
            body: JSON.stringify({ target_status: "IN_TRANSIT" }),
          });
          loadData();
        } catch (err: any) {
          toast.error(err.message || "Failed to dispatch LR.");
        }
      },
    },
    {
      label: "Start SIM Tracking",
      icon: <Smartphone className="w-3.5 h-3.5 text-indigo-600" />,
      disabled: (row) => Boolean(row.lr_type && row.lr_type !== "TRANSPORT"),
      onClick: async (row) => {
        if (!row.vehicle_number || !row.driver_phone) {
          toast.info(`LR #${row.lr_number} requires vehicle number and driver mobile phone to start SIM tracking.`);
          return;
        }
        try {
          await apiClient("/api/v1/transport/tracking/sim/start", {
            method: "POST",
            body: JSON.stringify({
              lr_id: row.id,
              lr_number: row.lr_number,
              vehicle_number: row.vehicle_number,
              driver_phone: row.driver_phone,
              driver_name: row.driver_name,
            }),
          });
          router.push("/tracking/sim");
        } catch (err: any) {
          toast.error(err.message || "Failed to start SIM tracking.");
        }
      },
    },
    {
      label: "Record Arrival",
      disabled: (row) => row.status !== "IN_TRANSIT",
      onClick: (row) => {
        router.push(`/transport/arrival-reports?lr_id=${row.id}`);
      },
    },
    {
      label: "Upload / Verify POD",
      disabled: (row) => row.status !== "ARRIVED" && row.status !== "DELIVERED" && row.status !== "POD_RECEIVED",
      onClick: (row) => {
        router.push(`/transport/pod-records?lr_id=${row.id}`);
      },
    },
    {
      label: (row: LRRecord) => {
        const isBilled = Boolean(row.is_billed || row.is_invoiced || row.invoice_id || row.invoice_number);
        if (isBilled) {
          return row.invoice_number ? `Bill Generated (${row.invoice_number})` : "Bill Generated";
        }
        return "Generate Invoice";
      },
      icon: (row: LRRecord) => {
        const isBilled = Boolean(row.is_billed || row.is_invoiced || row.invoice_id || row.invoice_number);
        return isBilled ? <CheckCircle2 className="w-3.5 h-3.5 text-slate-400" /> : <FileText className="w-3.5 h-3.5" />;
      },
      disabled: (row: LRRecord) => Boolean(row.is_billed || row.is_invoiced || row.invoice_id || row.invoice_number),
      onClick: (row: LRRecord) => {
        const isBilled = Boolean(row.is_billed || row.is_invoiced || row.invoice_id || row.invoice_number);
        if (isBilled) return;
        router.push(`/accounts/transport-invoice?lr_id=${row.id}`);
      },
    },
    {
      label: (row: LRRecord) =>
        row.vehicle_source === "COMPANY"
          ? (row.own_truck_challan_id ? `View OTC (${row.otc_number || "Linked"})` : "Create OTC (Own Truck)")
          : (row.challan_id ? `View Hire Challan (${row.challan_number || "Linked"})` : "Create Hire Challan"),
      icon: <Truck className="w-3.5 h-3.5 text-indigo-600" />,
      disabled: (row: LRRecord) => Boolean(row.lr_type && row.lr_type !== "TRANSPORT"),
      onClick: (row: LRRecord) => {
        if (row.vehicle_source === "COMPANY") {
          router.push(`/transport/own-truck-challan?lr_id=${row.id}`);
        } else if (row.challan_id) {
          handleOpenChallanPrint(row.challan_id, row.challan_number);
        } else {
          router.push(`/transport/hire-challan?lr_id=${row.id}`);
        }
      },
    },
    {
      label: "Close Trip / LR",
      icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />,
      disabled: (row: LRRecord) => row.status === "CLOSED" || row.status === "CANCELLED",
      onClick: async (row: LRRecord) => {
        try {
          await apiClient(`/api/v1/transport/lrs/${row.id}/close`, {
            method: "POST",
            body: JSON.stringify({ allow_unbilled: false }),
          });
          toast.success(`LR #${row.lr_number} closed successfully.`);
          loadData();
        } catch (err: any) {
          toast.error(err.message || "Cannot close LR yet — verify challan, billing, and driver/vendor settlement.");
        }
      },
    },
    {
      label: "Update Shipment Status",
      icon: <Truck className="w-3.5 h-3.5" />,
      onClick: (row) => {
        handleOpenStatusDrawer(row);
      },
    },
  ];

  const handleBillingClientCreated = (newClient: { id: number | string; label?: string; name?: string }) => {
    setBillingCustomers((prev) => [{ id: Number(newClient.id), name: newClient.name || newClient.label }, ...prev]);
    currentFormValuesRef.current.billing_customer_id = String(newClient.id);
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, billing_customer_id: String(newClient.id) }));
    formSetFieldValueRef.current?.("billing_customer_id", String(newClient.id));
  };

  const handleConsignerCreated = (newConsigner: { id: number | string; name?: string; label?: string }) => {
    setConsigners((prev) => [{ id: Number(newConsigner.id), name: newConsigner.name || newConsigner.label }, ...prev]);
    currentFormValuesRef.current.consigner_id = String(newConsigner.id);
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, consigner_id: String(newConsigner.id) }));
    formSetFieldValueRef.current?.("consigner_id", String(newConsigner.id));
    setSelectedConsignerId(String(newConsigner.id));
  };

  const handleConsigneeCreated = (newConsignee: { id: number | string; name?: string; label?: string }) => {
    setConsignees((prev) => [{ id: Number(newConsignee.id), name: newConsignee.name || newConsignee.label }, ...prev]);
    currentFormValuesRef.current.consignee_id = String(newConsignee.id);
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, consignee_id: String(newConsignee.id) }));
    formSetFieldValueRef.current?.("consignee_id", String(newConsignee.id));
    setSelectedConsigneeId(String(newConsignee.id));
  };

  const handleLocationCreated = (newLoc: { id: number | string; city_name?: string; label?: string }, field: "origin_location_id" | "destination_location_id") => {
    setLocations((prev) => [{ id: Number(newLoc.id), city_name: newLoc.city_name || newLoc.label }, ...prev]);
    currentFormValuesRef.current[field] = String(newLoc.id);
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, [field]: String(newLoc.id) }));
    formSetFieldValueRef.current?.(field, String(newLoc.id));
  };

  const handleViaLocationCreated = (newLoc: { id: number | string; city_name?: string; label?: string }) => {
    const cityName = newLoc.city_name || newLoc.label || String(newLoc.id);
    setLocations((prev) => [{ id: Number(newLoc.id), city_name: cityName }, ...prev]);
    currentFormValuesRef.current.via = cityName;
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, via: cityName }));
    formSetFieldValueRef.current?.("via", cityName);
  };

  const handleMarketVehicleCreated = (newVehicle: { id: number | string; vehicle_number?: string; label?: string; vehicle_type?: string; capacity_mt?: number }) => {
    const vehicleNumber = newVehicle.vehicle_number || newVehicle.label || String(newVehicle.id);
    const capacity = newVehicle.capacity_mt !== undefined ? Number(newVehicle.capacity_mt) : 0;
    setMarketVehicles((prev) => [
      { id: Number(newVehicle.id), vehicle_number: vehicleNumber, name: vehicleNumber, title: newVehicle.vehicle_type, capacity_mt: capacity },
      ...prev,
    ]);
    setSelectedVehicleNumber(vehicleNumber);
    currentFormValuesRef.current.vehicle_number = vehicleNumber;
    formSetFieldValueRef.current?.("vehicle_number", vehicleNumber);
    if (newVehicle.vehicle_type) {
      currentFormValuesRef.current.vehicle_type = newVehicle.vehicle_type;
      formSetFieldValueRef.current?.("vehicle_type", newVehicle.vehicle_type);
    }
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, vehicle_number: vehicleNumber }));

    // Check payload capacity against current weights and warn
    checkOverload(vehicleNumber, currentFormValuesRef.current?.actual_weight_mt, currentFormValuesRef.current?.chargeable_weight_mt);
  };

  const handleCompanyVehicleCreated = (newVehicle: { id: number | string; vehicle_number?: string; label?: string; vehicle_type?: string; capacity_mt?: number }) => {
    const vehicleNumber = newVehicle.vehicle_number || newVehicle.label || String(newVehicle.id);
    const capacity = newVehicle.capacity_mt !== undefined ? Number(newVehicle.capacity_mt) : 0;
    setCompanyVehicles((prev) => [
      { id: Number(newVehicle.id), vehicle_number: vehicleNumber, name: vehicleNumber, title: newVehicle.vehicle_type, capacity_mt: capacity },
      ...prev,
    ]);
    setSelectedVehicleNumber(vehicleNumber);
    currentFormValuesRef.current.vehicle_number = vehicleNumber;
    formSetFieldValueRef.current?.("vehicle_number", vehicleNumber);
    if (newVehicle.vehicle_type) {
      currentFormValuesRef.current.vehicle_type = newVehicle.vehicle_type;
      formSetFieldValueRef.current?.("vehicle_type", newVehicle.vehicle_type);
    }
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, vehicle_number: vehicleNumber }));

    // Check payload capacity against current weights and warn
    checkOverload(vehicleNumber, currentFormValuesRef.current?.actual_weight_mt, currentFormValuesRef.current?.chargeable_weight_mt);
  };

  const openVehicleMaster = (type: "market" | "company") => {
    setIsVehicleTypePromptOpen(false);
    if (type === "market") {
      openMasterTab({ type: "market_vehicle", title: "Add Market Truck", onSuccess: handleMarketVehicleCreated });
      return;
    }
    openMasterTab({ type: "company_vehicle", title: "Add Company Truck", onSuccess: handleCompanyVehicleCreated });
  };

  const handleLoadTypeCreated = (newLt: { id: number | string; name?: string; label?: string }) => {
    const id = String(newLt.id);
    const val = newLt.name || newLt.label || `Load Type #${id}`;
    setLoadTypes((prev) => [{ id: Number(newLt.id), name: val }, ...prev]);
    currentFormValuesRef.current.load_type_id = id;
    currentFormValuesRef.current.load_type = val;
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, load_type_id: id, load_type: val }));
    formSetFieldValueRef.current?.("load_type_id", id);
    formSetFieldValueRef.current?.("load_type", val);
  };

  const handlePackingMethodCreated = (newMethod: { id: number | string; name?: string; label?: string }) => {
    const id = String(newMethod.id);
    const val = newMethod.name || newMethod.label || `Packing Method #${id}`;
    setPackingMethods((prev) => [{ id: Number(newMethod.id), name: val }, ...prev]);
    currentFormValuesRef.current.packing_method_id = id;
    currentFormValuesRef.current.packing_method_name = val;
    setFormInitialValues((prev) => ({ ...prev, ...currentFormValuesRef.current, packing_method_id: id, packing_method_name: val }));
    formSetFieldValueRef.current?.("packing_method_id", id);
  };

  if (!isPermitted) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] p-6 text-center">
        <div className="w-12 h-12 rounded-full bg-rose-100 dark:bg-rose-950/50 flex items-center justify-center mb-4 text-rose-600 dark:text-rose-400">
          <Lock className="w-6 h-6" />
        </div>
        <h2 className="text-lg font-bold text-slate-900 dark:text-white mb-2">Access Denied</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400 max-w-md mb-6">
          You don&apos;t have access to LR Booking. Please contact your Company Admin if you need access.
        </p>
        <Button onClick={() => router.push("/")} variant="outline">
          Return to Dashboard
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {isBookingModePromptOpen && typeof document !== "undefined" && createPortal(
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="new-lr-booking-mode-title"
          onKeyDown={(e) => {
            if (e.key === "Escape") setIsBookingModePromptOpen(false);
          }}
          className="fixed inset-0 z-[9999] flex items-center justify-center bg-slate-950/60 backdrop-blur-xs p-4 animate-in fade-in-0 duration-150"
        >
          <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl dark:bg-[#12131A] border border-slate-200 dark:border-[#22232E] animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between gap-3 mb-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-100 dark:border-indigo-800/60 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
                  {bookingModeStep === "ewb" ? <Sparkles className="w-5 h-5" /> : <FileText className="w-5 h-5" />}
                </div>
                <div>
                  <h2 id="new-lr-booking-mode-title" className="text-base font-bold text-slate-900 dark:text-white">
                    {bookingModeStep === "choose" ? "New LR Booking" : "Fetch from E-Way Bill"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {bookingModeStep === "choose"
                      ? "Choose how you would like to create this Lorry Receipt"
                      : "Enter the 12-digit GST E-Way Bill Number to auto-populate LR fields"}
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setIsBookingModePromptOpen(false)}
                className="text-xs text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white px-2.5 py-1 rounded-lg cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
              >
                Close
              </button>
            </div>

            {bookingModeStep === "choose" ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                <button
                  type="button"
                  onClick={() => {
                    setEwbFetchError(null);
                    setBookingModeStep("ewb");
                  }}
                  className="panther-choice-card flex flex-col items-start gap-2 p-4 rounded-xl border-2 border-indigo-500/25 dark:border-indigo-500/35 bg-indigo-50/70 dark:bg-indigo-950/40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-[#12131A] text-indigo-950 dark:text-indigo-100 transition-all cursor-pointer text-left group"
                >
                  <div className="flex items-center justify-between w-full">
                    <span className="font-bold text-sm text-indigo-950 dark:text-indigo-100">E-Way Bill</span>
                    <Sparkles className="w-4 h-4 text-indigo-600 dark:text-indigo-300 shrink-0" />
                  </div>
                  <span className="text-xs text-indigo-900/80 dark:text-indigo-200/90 leading-relaxed">
                    Enter E-Way Bill Number to automatically fetch invoice, cargo, route, and vehicle details.
                  </span>
                </button>

                <button
                  type="button"
                  onClick={() => {
                    setIsBookingModePromptOpen(false);
                    openCreateDrawer();
                  }}
                  className="panther-choice-card flex flex-col items-start gap-2 p-4 rounded-xl border-2 border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#1A1D2B] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-[#12131A] text-slate-900 dark:text-slate-100 transition-all cursor-pointer text-left group"
                >
                  <div className="flex items-center justify-between w-full">
                    <span className="font-bold text-sm text-slate-900 dark:text-slate-100">Manual</span>
                    <Edit className="w-4 h-4 text-slate-600 dark:text-slate-300 shrink-0" />
                  </div>
                  <span className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                    Open the standard LR Booking form and enter all consignment details manually.
                  </span>
                </button>
              </div>
            ) : (
              <form onSubmit={handleFetchEwbAndOpenLr} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-800 dark:text-slate-200 mb-1.5">
                    E-Way Bill Number (12 Digits) <span className="text-rose-600">*</span>
                  </label>
                  <input
                    type="text"
                    autoFocus
                    maxLength={16}
                    value={ewbLookupInput}
                    onChange={(e) => {
                      setEwbLookupInput(e.target.value);
                      if (ewbFetchError) setEwbFetchError(null);
                    }}
                    placeholder="e.g. 241001928374"
                    className="w-full h-10 px-3 text-sm font-mono font-semibold rounded-xl border border-slate-300 dark:border-[#2E3142] bg-white dark:bg-[#1A1B24] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-600"
                  />
                </div>

                {ewbFetchError && (
                  <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-800 dark:text-rose-200 text-xs flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                    <span>{ewbFetchError}</span>
                  </div>
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => {
                      setEwbFetchError(null);
                      setBookingModeStep("choose");
                    }}
                    disabled={isFetchingEwb}
                  >
                    Back
                  </Button>
                  <div className="flex items-center gap-2">
                    <Button
                      type="button"
                      variant="ghost"
                      onClick={() => {
                        setIsBookingModePromptOpen(false);
                        openCreateDrawer();
                      }}
                      disabled={isFetchingEwb}
                    >
                      Switch to Manual
                    </Button>
                    <Button type="submit" variant="primary" isLoading={isFetchingEwb} className="gap-1.5">
                      <Sparkles className="w-3.5 h-3.5" />
                      {isFetchingEwb ? "Fetching..." : "Fetch & Populate LR"}
                    </Button>
                  </div>
                </div>
              </form>
            )}
          </div>
        </div>,
        document.body
      )}
      {isVehicleTypePromptOpen && typeof document !== "undefined" && createPortal(
        <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-slate-950/60 backdrop-blur-xs p-4 animate-in fade-in-0 duration-150">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl dark:bg-[#12131A] border border-slate-200 dark:border-[#22232E] animate-in zoom-in-95 duration-150">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-100 dark:border-indigo-800/60 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
                <Truck className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-base font-bold text-slate-900 dark:text-white">Add Truck</h2>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Select the truck category to register
                </p>
              </div>
            </div>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              Is this truck a <strong>Company Truck</strong> (own fleet) or a <strong>Market Truck</strong> (hired / broker)?
            </p>
            <div className="mt-5 grid grid-cols-1 sm:grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => openVehicleMaster("company")}
                className="flex flex-col items-center justify-center gap-1.5 p-4 rounded-xl border-2 border-indigo-500/20 bg-indigo-50/70 dark:bg-indigo-950/50 hover:bg-indigo-600 hover:text-white hover:border-indigo-600 text-indigo-700 dark:text-indigo-300 transition-all cursor-pointer font-medium group"
              >
                <span className="font-semibold text-sm">Company Truck</span>
                <span className="text-[11px] opacity-75">Own / Leased fleet</span>
              </button>
              <button
                type="button"
                onClick={() => openVehicleMaster("market")}
                className="flex flex-col items-center justify-center gap-1.5 p-4 rounded-xl border-2 border-slate-200 dark:border-[#2B2E42] bg-slate-50/70 dark:bg-[#1A1D2B] hover:!bg-indigo-600 hover:!text-white hover:!border-indigo-600 dark:hover:!bg-indigo-600 dark:hover:!text-white dark:hover:!border-indigo-600 text-slate-700 dark:text-slate-300 transition-all cursor-pointer font-medium group"
              >
                <span className="font-semibold text-sm">Market Truck</span>
                <span className="text-[11px] opacity-75">Hired / Broker vehicle</span>
              </button>
            </div>
            <Button
              type="button"
              variant="ghost"
              className="mt-4 w-full text-slate-500 hover:text-slate-700 dark:hover:text-slate-300"
              onClick={() => setIsVehicleTypePromptOpen(false)}
            >
              Cancel
            </Button>
          </div>
        </div>,
        document.body
      )}
      <PageHeader
        title="Lorry Receipts (GR / LR)"
        description="Track freight movements, dispatch states, arrivals, and POD verification."
        primaryAction={{
          label: "New LR Booking",
          icon: <Plus className="w-4 h-4" />,
          onClick: openBookingModePrompt,
        }}
        secondaryActions={[
          {
            label: "Import from Excel",
            icon: <FileSpreadsheet className="w-4 h-4 text-emerald-600" />,
            onClick: () => setIsImportModalOpen(true),
            variant: "outline",
          },
        ]}
      />

      {!isSeriesLoading && seriesInfo && !seriesInfo.configured && (!manualSeriesData || !manualSeriesData.ranges || manualSeriesData.ranges.length === 0) && (
        <div className="p-4 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/60 text-amber-900 dark:text-amber-200 rounded-xl text-xs flex items-center justify-between gap-3 shadow-2xs">
          <div className="flex items-center gap-2">
            <span className="font-bold">⚠️ Manual Series Required:</span>
            <span>
              {canAccessRoute("/settings/series-master")
                ? "Manual series must be configured in Series Master before LRs can be booked."
                : "Manual series must be configured by your Company Admin before LRs can be booked."}
            </span>
          </div>
          {canAccessRoute("/settings/series-master") && (
            <Button
              type="button"
              size="sm"
              variant="outline"
              onClick={() => router.push("/settings/series-master")}
              className="text-xs bg-white dark:bg-[#1A1823] text-amber-800 dark:text-amber-300 border-amber-300 dark:border-amber-800/80 hover:bg-amber-100 dark:hover:bg-amber-900/50 shrink-0"
            >
              Configure LR Series
            </Button>
          )}
        </div>
      )}

      {/* Operational KPI Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Total Consignments"
          value={formatNumber(stats.total)}
          subtext="Official GR/LR receipts"
          icon={<FileText className="w-4 h-4" />}
        />
        <KpiCard
          title="In Transit Corridors"
          value={formatNumber(stats.inTransit)}
          subtext="Active line-haul dispatch"
          icon={<Truck className="w-4 h-4 text-blue-600" />}
        />
        <KpiCard
          title="Awaiting POD Clearance"
          value={formatNumber(stats.pendingPOD)}
          subtext="Arrived / Delivered consignments"
          icon={<Clock className="w-4 h-4 text-amber-600" />}
        />
        <KpiCard
          title="Total Billed Freight"
          value={formatCurrency(stats.totalFreight)}
          subtext="Cumulative LR booking value"
          icon={<IndianRupee className="w-4 h-4 text-emerald-600" />}
        />
      </div>

      <DataTable
        tableId="lr_booking_table_v2"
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
          searchPlaceholder: "Search LR #, truck, customer, route...",
          filters: [
            {
              id: "status",
              label: "Filter Status",
              value: statusFilter,
              onChange: setStatusFilter,
              options: [
                { label: "All Statuses", value: "ALL" },
                { label: "Booked", value: "BOOKED" },
                { label: "In Transit", value: "IN_TRANSIT" },
                { label: "Arrived", value: "ARRIVED" },
                { label: "Delivered", value: "DELIVERED" },
                { label: "POD Verified", value: "POD_VERIFIED" },
                { label: "Cancelled", value: "CANCELLED" },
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
        emptyMessage="No Lorry Receipts found"
        emptySubtext="Create an LR booking from a confirmed transport trip or book directly to generate consignment notes."
        emptyAction={{
          label: "New LR Booking",
          onClick: openBookingModePrompt,
        }}
      />

      <EntityDrawer
        isOpen={isDrawerOpen}
        onClose={handleCloseDrawer}
        title={editingLrRecord ? `Edit Lorry Receipt: ${editingLrRecord.lr_number}` : "Create Lorry Receipt (GR / LR)"}
        description={
          editingLrRecord
            ? "Update commercial consignment fields, transit routes, and compliance data without creating duplicate records."
            : "Record commercial consignment, assigned truck, freight terms, and dispatch parties for transport authorization."
        }
        width="xl"
      >
        {/* Office & Series Context Banner */}
        <div className="mb-4 p-3.5 rounded-xl bg-gradient-to-r from-indigo-50/90 to-purple-50/70 dark:from-[#171928] dark:to-[#1B1728] border border-indigo-200/80 dark:border-[#2E3150] text-indigo-950 dark:text-indigo-200 text-xs shadow-2xs space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1">
                <Lock className="w-3 h-3 text-slate-500" />
                Issuing Office:
              </span>
              <span className="font-bold text-indigo-800 dark:text-indigo-300 bg-white dark:bg-[#10121D] px-2 py-0.5 rounded border border-indigo-200 dark:border-[#383C66]">
                {activeOfficeDisplay}
              </span>
            </div>
            {activeSeriesObj ? (
              <div className="font-mono text-slate-600 dark:text-slate-400 text-[11px]">
                Series Batch: <span className="font-bold text-slate-900 dark:text-white">{activeSeriesObj.starting_number} – {activeSeriesObj.end_number || "..."}</span>
              </div>
            ) : seriesInfo?.configured ? (
              <div className="font-mono text-slate-600 dark:text-slate-400 text-[11px] flex items-center gap-1.5">
                Next LR No: <span className="font-bold text-indigo-900 dark:text-indigo-200 bg-white dark:bg-[#10121D] px-2 py-0.5 rounded border border-indigo-200 dark:border-[#383C66]">{seriesInfo.next_number_formatted}</span>
              </div>
            ) : null}
          </div>
          {activeSeriesObj && (
            <div className="flex items-center justify-between text-[11px] pt-1 border-t border-indigo-100 dark:border-[#272A42] text-slate-600 dark:text-slate-400">
              <span>{activeSeriesObj.used_count}{" "}vouchers recorded</span>
              <span className="font-bold text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-900/60">
                {activeSeriesObj.available_count}{" "}leaves available
              </span>
            </div>
          )}
        </div>

        {/* LR Type Selector (gated by Company Settings -> Company Nature) */}
        <div className="mb-4 flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => {
              setLrMode("TRANSPORT");
              formSetFieldValueRef.current?.("lr_type", "TRANSPORT");
            }}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-1.5 border ${
              lrMode === "TRANSPORT"
                ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                : "bg-white dark:bg-[#17171B] text-slate-600 dark:text-slate-300 border-slate-200 dark:border-[#2E2E36] hover:bg-slate-50 dark:hover:bg-[#1F1F26]"
            }`}
          >
            <Truck className="w-3.5 h-3.5" />
            Transport
          </button>
          {(companyNature.nature_packing || lrMode === "PACKING") && (
            <button
              type="button"
              onClick={() => {
                setLrMode("PACKING");
                formSetFieldValueRef.current?.("lr_type", "PACKING");
              }}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-1.5 border ${
                lrMode === "PACKING"
                  ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                  : "bg-white dark:bg-[#17171B] text-slate-600 dark:text-slate-300 border-slate-200 dark:border-[#2E2E36] hover:bg-slate-50 dark:hover:bg-[#1F1F26]"
              }`}
            >
              <Package className="w-3.5 h-3.5" />
              Packing
            </button>
          )}
          {(companyNature.nature_warehouse || lrMode === "WAREHOUSE") && (
            <button
              type="button"
              onClick={() => {
                setLrMode("WAREHOUSE");
                formSetFieldValueRef.current?.("lr_type", "WAREHOUSE");
              }}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-1.5 border ${
                lrMode === "WAREHOUSE"
                  ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                  : "bg-white dark:bg-[#17171B] text-slate-600 dark:text-slate-300 border-slate-200 dark:border-[#2E2E36] hover:bg-slate-50 dark:hover:bg-[#1F1F26]"
              }`}
            >
              <Warehouse className="w-3.5 h-3.5" />
              Warehouse
            </button>
          )}
        </div>

        {/* Unconfigured Series Warning Alert */}
        {!editingLrRecord && !seriesInfo?.configured && (!manualSeriesData || !manualSeriesData.ranges || manualSeriesData.ranges.length === 0) && (
          <div className="mb-4 p-4 rounded-xl bg-rose-50 dark:bg-[#201418] border border-rose-200 dark:border-[#4E232B] text-rose-900 dark:text-rose-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs">
            <div className="flex items-start gap-2.5">
              <AlertCircle className="w-5 h-5 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
              <div>
                <h4 className="text-sm font-bold text-rose-950 dark:text-rose-100">LR Series Not Configured</h4>
                <p className="text-xs text-rose-700 dark:text-rose-300 mt-0.5">
                  No active series configured for Lorry Receipt in this issuing office ({activeOfficeDisplay}). LR numbers cannot be generated and this entry cannot be saved until{" "}
                  {canAccessRoute("/settings/series-master")
                    ? "you setup or import the default series template in Settings."
                    : "your Company Admin sets up the series in Series Master."}
                </p>
              </div>
            </div>
            {canAccessRoute("/settings/series-master") && (
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={() => router.push("/settings/series-master")}
                className="bg-white dark:bg-[#161218] text-rose-700 dark:text-rose-300 border-rose-300 dark:border-[#5C2731] hover:bg-rose-50 dark:hover:bg-[#26161D] text-xs shrink-0 font-semibold"
              >
                Setup Series in Settings
              </Button>
            )}
          </div>
        )}

        {/* E-Way Bill Prefill Notice Banner */}
        {!editingLrRecord && ewbPrefillInfo && (
          <div
            className={`mb-4 p-3.5 rounded-xl border text-xs flex items-start justify-between gap-3 ${
              ewbPrefillInfo.isExpired
                ? "bg-amber-50 dark:bg-amber-950/30 border-amber-300 dark:border-amber-800 text-amber-950 dark:text-amber-200"
                : "bg-emerald-50 dark:bg-emerald-950/30 border-emerald-200 dark:border-emerald-800 text-emerald-950 dark:text-emerald-200"
            }`}
          >
            <div className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5 text-emerald-600" />
              <div>
                <p className="font-bold">
                  Details populated from E-Way Bill #{ewbPrefillInfo.ewbNumber}
                  {ewbPrefillInfo.isExpired && ewbPrefillInfo.expiryDate ? ` (Expired on ${ewbPrefillInfo.expiryDate})` : ""}
                </p>
                <p className="mt-0.5 opacity-85">
                  Review or edit fetched details below and complete any remaining fields manually before saving.
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setEwbPrefillInfo(null)}
              className="text-xs font-semibold opacity-70 hover:opacity-100 cursor-pointer shrink-0"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* In-drawer Error Alert */}
        {drawerError && (
          <div
            role="alert"
            className="mb-4 p-4 rounded-xl bg-rose-50 dark:bg-[#201418] border border-rose-300 dark:border-[#4E232B] text-rose-900 dark:text-rose-200 flex items-start justify-between gap-3 shadow-2xs animate-in fade-in slide-in-from-top-2 duration-200"
          >
            <div className="flex items-start gap-2.5">
              <AlertCircle className="w-5 h-5 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
              <div>
                <h4 className="text-xs font-bold text-rose-950 dark:text-rose-100">Unable to Save Lorry Receipt</h4>
                <p className="text-xs text-rose-800 dark:text-rose-300 mt-0.5">{drawerError}</p>
                <p className="text-[11px] text-rose-600 dark:text-rose-400 mt-1">
                  All entered details have been preserved. Please resolve the highlighted issue and submit again.
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setDrawerError(null)}
              className="text-rose-500 hover:text-rose-800 dark:hover:text-rose-300 text-xs font-semibold px-2 py-1 rounded cursor-pointer"
            >
              Dismiss
            </button>
          </div>
        )}

        <Form
          key={
            editingLrId
              ? `edit-${editingLrId}`
              : `create-${activeOffice?.id ?? "all"}-${ewbPrefillInfo?.ewbNumber || "manual"}`
          }
          sections={formSections}
          initialValues={formInitialValues}
          setFieldValueRef={formSetFieldValueRef}
          onChange={(vals) => {
            currentFormValuesRef.current = vals;
          }}
          onSubmit={handleSubmit}
          onValidationError={(errors) => {
            toast.error(`Please complete: ${errors[0]?.label || "the highlighted required fields"}.`);
          }}
          onCancel={handleCloseDrawer}
          submitLabel={editingLrRecord ? "Save Changes" : "Create Lorry Receipt"}
          isLoading={isSubmitting}
          submitDisabled={!editingLrRecord && !seriesInfo?.configured && (!manualSeriesData || !manualSeriesData.ranges || manualSeriesData.ranges.length === 0)}
        />
      </EntityDrawer>

      {/* LR Shipment Status Workspace Tab */}
      <LRStatusDrawer
        isOpen={isStatusDrawerOpen}
        onClose={handleCloseStatusDrawer}
        lrId={statusLrRecord?.id}
        initialLr={statusLrRecord}
        onStatusUpdated={(updatedLr) => {
          setData((prev) =>
            prev.map((item) =>
              item.id === updatedLr.id
                ? {
                    ...item,
                    shipment_status: updatedLr.shipment_status,
                    eta: updatedLr.eta,
                    shipment_status_history: updatedLr.shipment_status_history,
                  }
                : item
            )
          );
          setStatusLrRecord((prev) => (prev && prev.id === updatedLr.id ? { ...prev, ...updatedLr } : prev));
        }}
      />

      {/* LR View & Print Modal */}
      <LRViewModal
        isOpen={isViewModalOpen}
        lr={selectedLrForView as any}
        onClose={() => {
          setIsViewModalOpen(false);
          setSelectedLrForView(null);
        }}
        onEdit={(lr) => {
          setIsViewModalOpen(false);
          setSelectedLrForView(null);
          openEditDrawer(lr as any);
        }}
      />

      {/* Mass LR Excel Import Modal */}
      <LRExcelImportModal
        isOpen={isImportModalOpen}
        onClose={() => setIsImportModalOpen(false)}
        onSuccess={() => {
          loadData();
        }}
        activeOffice={activeOffice}
      />

      {/* View Linked Job Print Preview Modal */}
      {viewingJob && (
        <JobOrderViewModal
          isOpen={!!viewingJob}
          job={viewingJob}
          onClose={() => setViewingJob(null)}
        />
      )}

      {/* View Linked Hire Challan Print Preview Modal */}
      {viewingChallan && (
        <HireChallanViewModal
          isOpen={!!viewingChallan}
          challan={viewingChallan}
          onClose={() => setViewingChallan(null)}
        />
      )}

      {/* View Linked Transport Invoice Print Preview Modal */}
      {viewingInvoice && (
        <TransportInvoicePrintModal
          isOpen={!!viewingInvoice}
          invoice={viewingInvoice}
          onClose={() => setViewingInvoice(null)}
        />
      )}
    </div>
  );
}
