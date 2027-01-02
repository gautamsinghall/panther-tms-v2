"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect, useMemo, useRef, Suspense } from "react";
import {
  Plus,
  X,
  FileText,
  Ban,
  CheckCircle,
  AlertCircle,
  ArrowUpRight,
  ShieldCheck,
  Eye,
  IndianRupee,
  Lock,
  Printer,
  CreditCard,
  Building2,
  Calendar,
  Truck,
  Check,
  FileSpreadsheet,
  Info,
  Pencil,
} from "lucide-react";
import {
  TableShell,
  TableToolbar,
  StatusTabs,
  StatusNextCell,
  DocChip,
  IdentityCell,
  MoneyCell,
  SectionBar,
  PtColumnDef,
  resolveStatusTone,
} from "@/components/panther-table";
import {
  toTitleCase,
  formatPtDate,
  formatPtMoney,
  formatPtCount,
  getDueDeltaDays,
} from "@/lib/panther-format";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { Button } from "@/components/ui/button";
import { Badge, StatusBadge } from "@/components/ui/badge";
import { FullValueText } from "@/components/ui/full-value-text";
import { SearchableSelect } from "@/components/ui/searchable-select";
import { ColumnDef, RowAction, SortDirection } from "@/types/table";
import { TransportInvoicePrintModal } from "@/components/modals/transport-invoice-print-modal";
import { apiClient } from "@/lib/api-client";
import { canAccessRoute } from "@/lib/permissions";
import { formatCurrency, formatDate, cn } from "@/lib/utils";
import { useRouter, useSearchParams } from "next/navigation";
import { getActiveOffice } from "@/lib/auth";

// Number to Words Converter for Indian Rupees
function numberToWords(num: number): string {
  const a = [
    "",
    "One ",
    "Two ",
    "Three ",
    "Four ",
    "Five ",
    "Six ",
    "Seven ",
    "Eight ",
    "Nine ",
    "Ten ",
    "Eleven ",
    "Twelve ",
    "Thirteen ",
    "Fourteen ",
    "Fifteen ",
    "Sixteen ",
    "Seventeen ",
    "Eighteen ",
    "Nineteen ",
  ];
  const b = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"];

  const n = Math.floor(Math.abs(num));
  if (n === 0) return "Zero Rupees Only";

  const inWords = (n: number): string => {
    let str = "";
    if (n >= 10000000) {
      str += inWords(Math.floor(n / 10000000)) + "Crore ";
      n %= 10000000;
    }
    if (n >= 100000) {
      str += inWords(Math.floor(n / 100000)) + "Lakh ";
      n %= 100000;
    }
    if (n >= 1000) {
      str += inWords(Math.floor(n / 1000)) + "Thousand ";
      n %= 1000;
    }
    if (n >= 100) {
      str += inWords(Math.floor(n / 100)) + "Hundred ";
      n %= 100;
    }
    if (n > 0) {
      if (n < 20) str += a[n];
      else {
        str += b[Math.floor(n / 10)] + " ";
        if (n % 10) str += a[n % 10];
      }
    }
    return str;
  };

  return `Rupees ${inWords(n).trim()} Only`;
}

interface LedgerEntry {
  id: number;
  account_id: number;
  account_name?: string;
  debit_amount: string | number;
  credit_amount: string | number;
  narration?: string;
  is_reversal: boolean;
}

interface BillAllocationItem {
  id: number;
  voucher_id: number;
  invoice_id: number;
  allocated_amount: string | number;
  tds_amount: string | number;
  discount_amount: string | number;
  total_settled: string | number;
  adjustment_type: string;
  notes?: string;
  created_at: string;
  voucher?: {
    voucher_number?: string;
    voucher_date?: string;
  };
}

interface VoucherItem {
  id?: number;
  description: string;
  quantity?: number;
  rate?: number;
  tax_category_id?: number;
  tax_amount?: number;
  total_amount?: number;
  hsn_sac?: string;
}

interface VoucherRecord {
  id: number;
  voucher_number: string;
  voucher_type: string;
  voucher_date: string;
  party_name?: string;
  party_gstin?: string;
  party_type?: string;
  lr_id?: number;
  lr_number?: string;
  hire_challan_id?: number;
  total_amount: string | number;
  tax_amount: string | number;
  net_amount: string | number;
  narration?: string;
  is_void: boolean;
  void_reason?: string;
  irn?: string;
  irn_status?: string;
  ledger_entries: LedgerEntry[];
  created_at: string;

  // Tally Prime Bill-Wise & Indian GST Fields
  due_date?: string;
  credit_period_days?: number;
  paid_amount?: string | number;
  balance_amount?: string | number;
  payment_status?: string; // UNPAID, PARTIALLY_PAID, PAID, VOID
  gst_treatment?: string; // FCM, RCM, EXEMPT
  place_of_supply?: string;
  cost_center?: string;
  tax_breakup?: {
    taxable_amount?: number;
    cgst_rate?: number;
    cgst_amount?: number;
    sgst_rate?: number;
    sgst_amount?: number;
    igst_rate?: number;
    igst_amount?: number;
    total_tax?: number;
    is_rcm?: boolean;
    is_intra_state?: boolean;
    supplier_state?: string;
    place_of_supply?: string;
    tax_category_id?: number;
    basic_freight?: number;
    loading_charges?: number;
    unloading_charges?: number;
    detention_charges?: number;
    toll_charges?: number;
    other_charges?: number;
    discount_amount?: number;
    print_narration?: string;
  };
  bill_allocations?: BillAllocationItem[];
  items?: VoucherItem[];
  lr?: any;
  billing_client?: any;
  issuing_office?: any;
}

interface LRRecord {
  id: number;
  lr_number: string;
  lr_date: string;
  status: string;
  chargeable_weight_mt?: number;
  package_count?: number;
  vehicle_number?: string;
  freight_amount?: number;
  loading_charges?: number;
  unloading_charges?: number;
  other_charges?: number;
  total_freight_amount?: number;
  consigner_name?: string;
  consignee_name?: string;
  billing_customer_name?: string;
  billing_customer_id?: number;
  is_billed?: boolean;
  destination_city?: string;
  origin_state?: string;
  issuing_office_id?: number;
}

interface BranchRecord {
  id: number;
  state?: string;
  is_head_office?: boolean;
}

interface TaxCategoryRecord {
  id: number;
  name: string;
  igst_rate: string | number;
  cgst_rate?: string | number;
  sgst_rate?: string | number;
  is_rcm?: boolean;
}

interface BillingClientRecord {
  id: number;
  name: string;
  gstin?: string | null;
  is_active?: boolean;
}

interface ChargeHeadRecord {
  id: number;
  code: string;
  name: string;
  charge_type?: string;
  account_id?: number | null;
  account_name?: string | null;
  account_code?: string | null;
}

function TransportInvoiceContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const handledLrParamRef = useRef<string | null>(null);
  const [data, setData] = useState<VoucherRecord[]>([]);
  const [lrs, setLrs] = useState<LRRecord[]>([]);
  const [billingClients, setBillingClients] = useState<BillingClientRecord[]>([]);
  const [chargeHeads, setChargeHeads] = useState<ChargeHeadRecord[]>([]);
  const [branches, setBranches] = useState<BranchRecord[]>([]);
  const [taxCategories, setTaxCategories] = useState<TaxCategoryRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isError, setIsError] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Filters & Pagination
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDirection, setSortDirection] = useState<SortDirection>(null);

  // Create / Edit Invoice Drawer state
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [editingVoucher, setEditingVoucher] = useState<VoucherRecord | null>(null);
  const [selectedBillingClientId, setSelectedBillingClientId] = useState<string>("");
  const [selectedLrId, setSelectedLrId] = useState<string>("");
  const [selectedTaxCatId, setSelectedTaxCatId] = useState<string>("");
  const [invoiceNumber, setInvoiceNumber] = useState<string>("");
  const [narration, setNarration] = useState<string>("");
  const [printNarration, setPrintNarration] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Itemized Transport Charges & GST settings
  const [basicFreight, setBasicFreight] = useState<string>("0.00");
  const [loadingCharges, setLoadingCharges] = useState<string>("0.00");
  const [unloadingCharges, setUnloadingCharges] = useState<string>("0.00");
  const [detentionCharges, setDetentionCharges] = useState<string>("0.00");
  const [tollCharges, setTollCharges] = useState<string>("0.00");
  const [otherCharges, setOtherCharges] = useState<string>("0.00");
  const [discountAmount, setDiscountAmount] = useState<string>("0.00");
  const [placeOfSupply, setPlaceOfSupply] = useState<string>("");
  const [gstTreatment, setGstTreatment] = useState<string>("FCM");
  const [creditPeriodDays, setCreditPeriodDays] = useState<number>(30);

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

  // Series Master state
  const [seriesInfo, setSeriesInfo] = useState<any>(null);
  const [manualSeriesData, setManualSeriesData] = useState<{
    document_type: string;
    is_mandatory_manual: boolean;
    default_series_id: number | null;
    ranges: SeriesRangeItem[];
  } | null>(null);
  const [selectedRangeId, setSelectedRangeId] = useState<string>("");

  // Void Dialog state
  const [isVoidOpen, setIsVoidOpen] = useState(false);
  const [voidVoucherId, setVoidVoucherId] = useState<number | null>(null);
  const [voidReason, setVoidReason] = useState<string>("");
  const [isVoiding, setIsVoiding] = useState(false);

  // View Ledger Drawer state
  const [selectedVoucher, setSelectedVoucher] = useState<VoucherRecord | null>(null);

  // Record Payment Drawer state
  const [paymentInvoice, setPaymentInvoice] = useState<VoucherRecord | null>(null);
  const [paymentAmount, setPaymentAmount] = useState<string>("");
  const [paymentTds, setPaymentTds] = useState<string>("0.00");
  const [paymentDiscount, setPaymentDiscount] = useState<string>("0.00");
  const [paymentMode, setPaymentMode] = useState<"BANK" | "CASH">("BANK");
  const [paymentRef, setPaymentRef] = useState<string>("");
  const [paymentDate, setPaymentDate] = useState<string>(new Date().toISOString().split("T")[0]);
  const [paymentNarration, setPaymentNarration] = useState<string>("");
  const [isSubmittingPayment, setIsSubmittingPayment] = useState(false);

  // Print Tax Invoice state
  const [printInvoice, setPrintInvoice] = useState<VoucherRecord | null>(null);
  const [isSyncingSchema, setIsSyncingSchema] = useState(false);

  const handleSyncSchema = async () => {
    setIsSyncingSchema(true);
    try {
      await apiClient("/api/v1/accounts/sync-tally-schema", { method: "POST" });
      toast.success("Database schema synchronized successfully.");
      await loadData();
    } catch (err: any) {
      toast.error("Schema synchronization failed: " + (err.message || "Unknown error"));
    } finally {
      setIsSyncingSchema(false);
    }
  };

  const invoiceLookupsLoadedRef = useRef(false);

  const loadInvoiceLookups = async () => {
    if (invoiceLookupsLoadedRef.current) return;
    invoiceLookupsLoadedRef.current = true;
    const activeOffice = getActiveOffice();
    const officeParam = activeOffice?.id ? `?office_id=${activeOffice.id}` : "";
    const [lrsRes, clientsRes, chargeHeadsRes, taxesRes, branchesRes, seriesRes, manualRangesRes] = await Promise.all([
      apiClient<LRRecord[]>("/api/v1/transport/lrs?limit=500").catch(() => []),
      apiClient<BillingClientRecord[]>("/api/v1/general/billing-clients").catch(() => []),
      apiClient<ChargeHeadRecord[]>("/api/v1/misc/charge-heads").catch(() => []),
      apiClient<TaxCategoryRecord[]>("/api/v1/misc/tax-categories").catch(() => []),
      apiClient<BranchRecord[]>("/api/v1/profile/branches").catch(() => []),
      apiClient<any>(`/api/v1/settings/series/check/TRANSPORT_INVOICE${officeParam}`, { skipCache: true }).catch(() => null),
      apiClient<any>(`/api/v1/settings/series/manual-ranges/TRANSPORT_INVOICE${officeParam}`).catch(() => null),
    ]);
    setLrs(Array.isArray(lrsRes) ? lrsRes : []);
    setBillingClients(Array.isArray(clientsRes) ? clientsRes : []);
    setChargeHeads(Array.isArray(chargeHeadsRes) ? chargeHeadsRes : []);
    setTaxCategories(Array.isArray(taxesRes) ? taxesRes : []);
    setBranches(Array.isArray(branchesRes) ? branchesRes : []);
    setSeriesInfo(seriesRes);
    setManualSeriesData(manualRangesRes);
    if (taxesRes.length > 0 && !selectedTaxCatId) {
      const g12 = taxesRes.find((t) => t.name.includes("12") || t.igst_rate === 12) || taxesRes[0];
      setSelectedTaxCatId(g12.id.toString());
    }
  };

  const loadData = async (isRetry = false) => {
    setIsLoading(true);
    setIsError(false);
    setErrorMessage(null);
    try {
      const vouchersRes = await apiClient<VoucherRecord[]>(
        "/api/v1/accounts/vouchers?voucher_type=TRANSPORT_INVOICE"
      );
      setData(Array.isArray(vouchersRes) ? vouchersRes : []);
    } catch (err: any) {
      const msg = err.message || "";
      const isSchemaErr =
        msg.toLowerCase().includes("column") ||
        msg.toLowerCase().includes("does not exist") ||
        msg.toLowerCase().includes("programmingerror") ||
        msg.toLowerCase().includes("schema") ||
        msg.toLowerCase().includes("logger") ||
        msg.toLowerCase().includes("name '") ||
        msg.toLowerCase().includes("500");
      if (isSchemaErr && !isRetry) {
        try {
          await apiClient("/api/v1/accounts/sync-tally-schema", { method: "POST" });
          return await loadData(true);
        } catch {
          // Fall through to error display
        }
      }
      setIsError(true);
      const cleanMsg =
        isSchemaErr || msg.includes("SELECT") || msg.includes("accounts_vouchers")
          ? "Database schema update required. Please click 'Sync Schema & Retry' below to ensure accounting tables are up to date."
          : msg || "Failed to load transport invoices.";
      setErrorMessage(cleanMsg);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    if (searchParams.get("lr_id")) {
      loadInvoiceLookups();
    }
  }, []);

  useEffect(() => {
    if (isCreateOpen) {
      loadInvoiceLookups();
    }
  }, [isCreateOpen]);

  const selectedLr = useMemo(
    () => lrs.find((lr) => String(lr.id) === selectedLrId),
    [lrs, selectedLrId]
  );

  const billingClientOptions = useMemo(() => {
    const unbilledCountByClient = new Map<string, number>();
    const clientMap = new Map<string, { id: string; name: string; gstin?: string | null }>();
    for (const c of billingClients) {
      if (c && c.id != null) {
        clientMap.set(String(c.id), { id: String(c.id), name: c.name, gstin: c.gstin });
      }
    }
    for (const lr of lrs) {
      if (lr.billing_customer_id != null) {
        const cid = String(lr.billing_customer_id);
        if (!lr.is_billed) {
          unbilledCountByClient.set(cid, (unbilledCountByClient.get(cid) || 0) + 1);
        }
        if (!clientMap.has(cid)) {
          clientMap.set(cid, {
            id: cid,
            name: lr.billing_customer_name || lr.consigner_name || `Client #${cid}`,
          });
        }
      }
    }
    return Array.from(clientMap.values())
      .sort((a, b) => {
        const diff = (unbilledCountByClient.get(b.id) || 0) - (unbilledCountByClient.get(a.id) || 0);
        return diff !== 0 ? diff : a.name.localeCompare(b.name);
      })
      .map((c) => {
        const cnt = unbilledCountByClient.get(c.id) || 0;
        return {
          value: c.id,
          label: `${c.name}${c.gstin ? ` (${c.gstin})` : ""}`,
          subLabel: `${cnt} unbilled LR${cnt === 1 ? "" : "s"}`,
        };
      });
  }, [billingClients, lrs]);

  const filteredLrOptions = useMemo(() => {
    if (!selectedBillingClientId && !editingVoucher) return [];
    return lrs
      .filter((lr) => {
        const belongsToClient = selectedBillingClientId
          ? String(lr.billing_customer_id ?? "") === selectedBillingClientId
          : true;
        const canShow = !lr.is_billed || (editingVoucher && String(lr.id) === selectedLrId);
        return belongsToClient && canShow;
      })
      .map((lr) => ({
        value: String(lr.id),
        label: `${lr.lr_number} (${formatDate(lr.lr_date)}) — Truck: ${lr.vehicle_number || "N/A"}${
          lr.is_billed ? " (Previously Billed)" : ""
        }`,
      }));
  }, [lrs, selectedBillingClientId, editingVoucher, selectedLrId]);

  const supplierState = useMemo(() => {
    const activeOffice = getActiveOffice();
    if (activeOffice?.state) return activeOffice.state;
    const targetOfficeId = activeOffice?.id || selectedLr?.issuing_office_id;
    const matched =
      branches.find((b) => b.id === targetOfficeId) ||
      branches.find((b) => b.is_head_office) ||
      branches[0];
    return matched?.state || "Maharashtra";
  }, [branches, selectedLr]);

  // Real-time fetch of LR Origin Hub state whenever an LR is selected in Create/Edit drawer
  useEffect(() => {
    if (!isCreateOpen || !selectedLrId) return;
    let cancelled = false;
    apiClient<LRRecord>(`/api/v1/transport/lrs/${selectedLrId}`)
      .then((lrData) => {
        if (cancelled || !lrData || !lrData.id) return;
        setLrs((prev) => {
          if (prev.some((item) => String(item.id) === String(lrData.id))) {
            return prev.map((item) =>
              String(item.id) === String(lrData.id) ? { ...item, ...lrData } : item
            );
          }
          return [lrData, ...prev];
        });
        if (lrData.origin_state) {
          setPlaceOfSupply(lrData.origin_state.trim());
        }
        if (lrData.billing_customer_id) {
          setSelectedBillingClientId((prev) => prev || String(lrData.billing_customer_id));
        }
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [isCreateOpen, selectedLrId]);

  // When an LR is selected in the creation drawer, populate transport charges & Origin Hub state
  useEffect(() => {
    if (selectedLr) {
      if (selectedLr.origin_state) {
        setPlaceOfSupply(selectedLr.origin_state.trim());
      }
      if (editingVoucher && String(editingVoucher.lr_id) === String(selectedLr.id)) {
        return;
      }
      setBasicFreight(String(selectedLr.freight_amount ?? selectedLr.total_freight_amount ?? 0));
      setLoadingCharges(String(selectedLr.loading_charges ?? 0));
      setUnloadingCharges(String(selectedLr.unloading_charges ?? 0));
      setOtherCharges(String(selectedLr.other_charges ?? 0));
      setDetentionCharges("0.00");
      setTollCharges("0.00");
      setDiscountAmount("0.00");
    }
  }, [selectedLr, editingVoucher]);

  const invoiceStats = useMemo(() => {
    const isOverdue = (v: VoucherRecord) => {
      if (v.is_void || v.payment_status === "PAID") return false;
      const d = getDueDeltaDays(v.due_date);
      return d !== null && d > 0;
    };
    return {
      total: data.length,
      unpaid: data.filter((v) => !v.is_void && (v.payment_status || "UNPAID") === "UNPAID").length,
      partial: data.filter((v) => !v.is_void && v.payment_status === "PARTIALLY_PAID").length,
      overdue: data.filter(isOverdue).length,
      paid: data.filter((v) => !v.is_void && v.payment_status === "PAID").length,
      irn: data.filter((v) => !v.is_void && v.irn_status === "GENERATED").length,
      voided: data.filter((v) => v.is_void).length,
    };
  }, [data]);

  const filteredData = useMemo(() => {
    return data.filter((v) => {
      if (searchTerm.trim()) {
        const q = searchTerm.toLowerCase().trim();
        const vNum = (v.voucher_number || "").toLowerCase();
        const pName = (v.party_name || "").toLowerCase();
        const clientName = (v.billing_client?.name || (v as any).billing_client_name || "").toLowerCase();
        const lrNum = (v.lr_number || "").toLowerCase();
        const gstin = (v.party_gstin || "").toLowerCase();
        const irnVal = (v.irn || "").toLowerCase();
        if (
          !vNum.includes(q) &&
          !pName.includes(q) &&
          !clientName.includes(q) &&
          !lrNum.includes(q) &&
          !gstin.includes(q) &&
          !irnVal.includes(q)
        ) {
          return false;
        }
      }
      if (statusFilter === "UNPAID") return !v.is_void && (v.payment_status || "UNPAID") === "UNPAID";
      if (statusFilter === "PARTIALLY_PAID") return !v.is_void && v.payment_status === "PARTIALLY_PAID";
      if (statusFilter === "OVERDUE") {
        if (v.is_void || v.payment_status === "PAID") return false;
        const d = getDueDeltaDays(v.due_date);
        return d !== null && d > 0;
      }
      if (statusFilter === "PAID") return !v.is_void && v.payment_status === "PAID";
      if (statusFilter === "IRN_GENERATED") return !v.is_void && v.irn_status === "GENERATED";
      if (statusFilter === "VOID") return Boolean(v.is_void);
      return true;
    });
  }, [data, searchTerm, statusFilter]);

  const sortedData = useMemo(() => {
    if (!sortKey || !sortDirection) return filteredData;
    return [...filteredData].sort((a, b) => {
      const av = (a as any)[sortKey];
      const bv = (b as any)[sortKey];
      if (av === bv) return 0;
      if (av === null || av === undefined) return 1;
      if (bv === null || bv === undefined) return -1;
      const cmp =
        typeof av === "number" && typeof bv === "number"
          ? av - bv
          : String(av).localeCompare(String(bv), undefined, { numeric: true, sensitivity: "base" });
      return sortDirection === "asc" ? cmp : -cmp;
    });
  }, [filteredData, sortKey, sortDirection]);

  const visiblePageRows = useMemo(() => {
    const totalPages = Math.max(1, Math.ceil(sortedData.length / pageSize));
    const valid = Math.min(Math.max(1, currentPage), totalPages);
    const start = (valid - 1) * pageSize;
    return sortedData.slice(start, start + pageSize);
  }, [sortedData, currentPage, pageSize]);

  const pageTotalChip = useMemo(() => {
    if (visiblePageRows.length === 0) return null;
    const totalAmt = visiblePageRows.reduce((s, r) => s + (parseFloat(String(r.net_amount || 0)) || 0), 0);
    const totalDue = visiblePageRows.reduce(
      (s, r) => s + (r.is_void ? 0 : parseFloat(String(r.balance_amount ?? r.net_amount ?? 0)) || 0),
      0
    );
    return `Page total ${formatPtMoney(totalAmt)} · Due ${formatPtMoney(totalDue)}`;
  }, [visiblePageRows]);

  const handleExportInvoicesCsv = () => {
    if (sortedData.length === 0) return;
    const headers = ["Invoice No", "Date", "Due Date", "Client", "LR No", "Total Amount", "Paid", "Due", "IRN Status", "Payment Status"];
    const rows = sortedData.map((r) => [
      r.voucher_number,
      r.voucher_date,
      r.due_date || "",
      r.billing_client?.name || (r as any).billing_client_name || r.party_name || "",
      r.lr_number || "",
      r.net_amount,
      r.paid_amount ?? 0,
      r.balance_amount ?? r.net_amount,
      r.irn_status || "PENDING",
      r.is_void ? "VOID" : (r.payment_status || "UNPAID"),
    ]);
    const csv = [headers, ...rows]
      .map((line) => line.map((c) => `"${String(c ?? "").replace(/"/g, '""')}"`).join(","))
      .join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `panther_transport_invoices_${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const seriesOptions = useMemo(() => {
    if (seriesInfo?.series_options && seriesInfo.series_options.length > 0) {
      return seriesInfo.series_options.map((s: any) => ({
        value: String(s.id),
        label: s.display_label || `${s.series_name} (${s.next_number_formatted})`,
      }));
    }
    if (manualSeriesData?.ranges && manualSeriesData.ranges.length > 0) {
      return manualSeriesData.ranges.map((r) => ({
        value: String(r.id),
        label: `${r.display_label}${r.is_default ? " ★ (Active)" : ""}`,
      }));
    }
    if (seriesInfo?.configured) {
      return [
        {
          value: "default",
          label: `Default Series (${seriesInfo.next_number_formatted})`,
        },
      ];
    }
    return [{ value: "default", label: "Default Transport Invoice Sequence" }];
  }, [seriesInfo, manualSeriesData]);

  const activeSeries = useMemo(() => {
    if (seriesInfo?.series_options && seriesInfo.series_options.length > 0) {
      if (selectedRangeId && selectedRangeId !== "default") {
        const found = seriesInfo.series_options.find((s: any) => String(s.id) === String(selectedRangeId));
        if (found) return found;
      }
      return seriesInfo.series_options[0];
    }
    return seriesInfo;
  }, [seriesInfo, selectedRangeId]);

  const activeNextNumber = activeSeries?.next_number_formatted || seriesInfo?.next_number_formatted || "";

  // Bifurcated Tariff Charge Head Preview (Original Ledger -> Charge Head Name)
  const chargeHeadBifurcation = useMemo(() => {
    const chByCode = new Map<string, ChargeHeadRecord>();
    for (const ch of chargeHeads) {
      const codeU = (ch.code || "").trim().toUpperCase();
      if (codeU && !chByCode.has(codeU)) {
        chByCode.set(codeU, ch);
      }
    }
    const resolveHead = (codes: string[], fallbackName: string, fallbackLedger: string) => {
      for (const code of codes) {
        const match = chByCode.get(code);
        if (match) {
          return {
            chargeHeadName: match.name || fallbackName,
            ledgerName: match.account_name || fallbackLedger,
          };
        }
      }
      return { chargeHeadName: fallbackName, ledgerName: fallbackLedger };
    };

    const definitions = [
      {
        key: "basicFreight",
        amount: parseFloat(basicFreight) || 0,
        codes: ["FREIGHT", "FREIGHT_CHARGES", "LORRY_FREIGHT"],
        fallbackName: "Basic Freight",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: false,
      },
      {
        key: "loadingCharges",
        amount: parseFloat(loadingCharges) || 0,
        codes: ["HAMALI_LOADING", "LOADING", "HAMALI"],
        fallbackName: "Hamali / Loading Charges",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: false,
      },
      {
        key: "unloadingCharges",
        amount: parseFloat(unloadingCharges) || 0,
        codes: ["UNLOADING"],
        fallbackName: "Unloading Charges",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: false,
      },
      {
        key: "detentionCharges",
        amount: parseFloat(detentionCharges) || 0,
        codes: ["DETENTION"],
        fallbackName: "Detention / Halting Charges",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: false,
      },
      {
        key: "tollCharges",
        amount: parseFloat(tollCharges) || 0,
        codes: ["TOLL", "TOLL_OCTROI"],
        fallbackName: "Toll Charges",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: false,
      },
      {
        key: "otherCharges",
        amount: parseFloat(otherCharges) || 0,
        codes: ["OTHER_CHARGES", "OTHER_OPERATIONAL"],
        fallbackName: "Other Surcharges",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: false,
      },
      {
        key: "discountAmount",
        amount: parseFloat(discountAmount) || 0,
        codes: ["DISCOUNT"],
        fallbackName: "Discount",
        fallbackLedger: "Freight Revenue Account",
        isDeduction: true,
      },
    ];

    return definitions
      .filter((d) => d.amount > 0)
      .map((d) => {
        const meta = resolveHead(d.codes, d.fallbackName, d.fallbackLedger);
        return {
          key: d.key,
          amount: d.amount,
          ledgerName: meta.ledgerName,
          chargeHeadName: meta.chargeHeadName,
          isDeduction: d.isDeduction,
        };
      });
  }, [
    chargeHeads,
    basicFreight,
    loadingCharges,
    unloadingCharges,
    detentionCharges,
    tollCharges,
    otherCharges,
    discountAmount,
  ]);

  // Live calculation of preview in Create Drawer
  const previewCalculation = useMemo(() => {
    const bf = parseFloat(basicFreight) || 0;
    const lc = parseFloat(loadingCharges) || 0;
    const uc = parseFloat(unloadingCharges) || 0;
    const dc = parseFloat(detentionCharges) || 0;
    const tc = parseFloat(tollCharges) || 0;
    const oc = parseFloat(otherCharges) || 0;
    const disc = parseFloat(discountAmount) || 0;

    const taxable = Math.max(0, bf + lc + uc + dc + tc + oc - disc);
    const selectedTax = taxCategories.find((t) => String(t.id) === String(selectedTaxCatId));
    const rate = selectedTax ? parseFloat(String(selectedTax.igst_rate)) : 12;

    const isRcm = gstTreatment === "RCM";
    const isExempt = gstTreatment === "EXEMPT";
    const cleanState = (s: string) => s.toLowerCase().replace(/[^a-z]/g, "");
    const sClean = cleanState(supplierState);
    const rClean = cleanState(placeOfSupply);
    const isIntra = Boolean(sClean && rClean && sClean === rClean);

    let cgstRate = 0;
    let sgstRate = 0;
    let igstRate = 0;
    let cgstAmt = 0;
    let sgstAmt = 0;
    let igstAmt = 0;
    let taxAmt = 0;
    let netReceivable = taxable;

    if (isRcm || isExempt) {
      taxAmt = 0;
      netReceivable = taxable;
    } else if (isIntra) {
      cgstRate = rate / 2;
      sgstRate = rate / 2;
      cgstAmt = Math.round(taxable * cgstRate) / 100;
      sgstAmt = Math.round(taxable * sgstRate) / 100;
      taxAmt = cgstAmt + sgstAmt;
      netReceivable = taxable + taxAmt;
    } else {
      igstRate = rate;
      igstAmt = Math.round(taxable * igstRate) / 100;
      taxAmt = igstAmt;
      netReceivable = taxable + taxAmt;
    }

    return {
      taxable,
      taxAmt,
      netReceivable,
      cgstRate,
      cgstAmt,
      sgstRate,
      sgstAmt,
      igstRate,
      igstAmt,
      isIntra,
      isRcm,
      isExempt,
    };
  }, [
    basicFreight,
    loadingCharges,
    unloadingCharges,
    detentionCharges,
    tollCharges,
    otherCharges,
    discountAmount,
    selectedTaxCatId,
    gstTreatment,
    placeOfSupply,
    supplierState,
    taxCategories,
  ]);

  const isInvoiceEditable = (row: VoucherRecord): boolean => {
    if (row.is_void) return false;
    const payStatus = (row.payment_status || "UNPAID").toUpperCase();
    if (payStatus !== "UNPAID") return false;
    const paid = parseFloat(String(row.paid_amount ?? 0)) || 0;
    if (paid > 0) return false;
    const net = parseFloat(String(row.net_amount ?? 0)) || 0;
    const bal = parseFloat(String(row.balance_amount ?? net)) || 0;
    if (net > 0 && bal <= 0) return false;
    if (Math.abs(bal - net) > 0.01) return false;
    return true;
  };

  const handleOpenEdit = (row: VoucherRecord) => {
    if (!isInvoiceEditable(row)) {
      toast.error(`Invoice ${row.voucher_number} cannot be edited because it is already paid or settled.`);
      return;
    }

    let tb: any = row.tax_breakup;
    if (typeof tb === "string") {
      try {
        tb = JSON.parse(tb);
      } catch {
        tb = {};
      }
    }
    tb = tb || {};

    setEditingVoucher(row);
    setSelectedLrId(row.lr_id ? String(row.lr_id) : "");
    setInvoiceNumber(row.voucher_number || "");
    const matchedLr = lrs.find((lr) => String(lr.id) === String(row.lr_id));
    setSelectedBillingClientId(
      matchedLr?.billing_customer_id
        ? String(matchedLr.billing_customer_id)
        : row.billing_client?.id
        ? String(row.billing_client.id)
        : ""
    );
    setPlaceOfSupply((matchedLr?.origin_state || row.place_of_supply || tb.place_of_supply || "").trim());
    setGstTreatment(row.gst_treatment || "FCM");
    setCreditPeriodDays(row.credit_period_days ?? 30);
    setNarration(row.narration || "");
    setPrintNarration(tb.print_narration || "");

    if (tb.basic_freight !== undefined) {
      setBasicFreight(String(tb.basic_freight ?? 0));
      setLoadingCharges(String(tb.loading_charges ?? 0));
      setUnloadingCharges(String(tb.unloading_charges ?? 0));
      setDetentionCharges(String(tb.detention_charges ?? 0));
      setTollCharges(String(tb.toll_charges ?? 0));
      setOtherCharges(String(tb.other_charges ?? 0));
      setDiscountAmount(String(tb.discount_amount ?? 0));
    } else {
      const items = Array.isArray(row.items) ? row.items : [];
      const findAmt = (re: RegExp) => {
        const itm = items.find((i) => re.test(i.description || ""));
        return itm ? parseFloat(String(itm.total_amount ?? itm.rate ?? 0)) || 0 : 0;
      };
      const bf = items.length > 0 ? (findAmt(/freight charges/i) || parseFloat(String(row.total_amount || 0)) || 0) : (parseFloat(String(row.total_amount || 0)) || 0);
      const lc = findAmt(/hamali|loading charges/i);
      const uc = findAmt(/unloading charges/i);
      const dc = findAmt(/detention|halting/i);
      const tc = findAmt(/toll charges/i);
      const taxable = parseFloat(String(row.total_amount || 0)) || 0;
      const diff = taxable - (bf + lc + uc + dc + tc);

      setBasicFreight(String(bf));
      setLoadingCharges(String(lc));
      setUnloadingCharges(String(uc));
      setDetentionCharges(String(dc));
      setTollCharges(String(tc));
      setOtherCharges(diff > 0.005 ? diff.toFixed(2) : "0.00");
      setDiscountAmount(diff < -0.005 ? Math.abs(diff).toFixed(2) : "0.00");
    }

    const itemTaxCatId = row.items?.find((i) => i.tax_category_id)?.tax_category_id;
    const savedTaxCatId = tb.tax_category_id || itemTaxCatId;
    if (savedTaxCatId) {
      setSelectedTaxCatId(String(savedTaxCatId));
    } else if (taxCategories.length > 0) {
      const totalRate = Number(tb.igst_rate || 0) || (Number(tb.cgst_rate || 0) + Number(tb.sgst_rate || 0));
      const matched = taxCategories.find((t) => Number(t.igst_rate) === totalRate);
      if (matched) setSelectedTaxCatId(String(matched.id));
    }

    setIsCreateOpen(true);
  };

  const handleSaveInvoice = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedBillingClientId && !editingVoucher) {
      toast.warning("Please select a Billing Client first.");
      return;
    }
    if (!selectedLrId) {
      toast.warning("Please select a valid LR.");
      return;
    }

    setIsSubmitting(true);
    setErrorMessage(null);
    const basePayload = {
      lr_id: parseInt(selectedLrId, 10),
      tax_category_id: selectedTaxCatId ? parseInt(selectedTaxCatId, 10) : undefined,
      basic_freight: parseFloat(basicFreight) || 0,
      loading_charges: parseFloat(loadingCharges) || 0,
      unloading_charges: parseFloat(unloadingCharges) || 0,
      detention_charges: parseFloat(detentionCharges) || 0,
      toll_charges: parseFloat(tollCharges) || 0,
      other_charges: parseFloat(otherCharges) || 0,
      discount_amount: parseFloat(discountAmount) || 0,
      place_of_supply: placeOfSupply,
      gst_treatment: gstTreatment,
      credit_period_days: creditPeriodDays,
      narration: narration || undefined,
      print_narration: printNarration.trim() || undefined,
    };

    try {
      if (editingVoucher) {
        await apiClient(`/api/v1/accounts/transport-invoices/${editingVoucher.id}`, {
          method: "PUT",
          body: JSON.stringify(basePayload),
        });
        toast.success(`Transport invoice ${editingVoucher.voucher_number} updated successfully.`);
        setSuccessMessage(`Transport invoice ${editingVoucher.voucher_number} updated and ledger postings refreshed.`);
      } else {
        const effectiveNumber = activeNextNumber || invoiceNumber.trim();
        const parsedSeriesId = selectedRangeId && selectedRangeId !== "default" ? parseInt(selectedRangeId, 10) : undefined;
        await apiClient("/api/v1/accounts/transport-invoices", {
          method: "POST",
          body: JSON.stringify({
            ...basePayload,
            invoice_number: effectiveNumber || undefined,
            voucher_number: effectiveNumber || undefined,
            series_id: parsedSeriesId,
          }),
        });
        toast.success("Transport invoice generated and posted to double-entry ledger successfully.");
        setSuccessMessage("Transport invoice generated and posted to financial ledger successfully.");
      }
      setIsCreateOpen(false);
      setEditingVoucher(null);
      setSelectedBillingClientId("");
      setSelectedLrId("");
      setNarration("");
      setPrintNarration("");
      invoiceLookupsLoadedRef.current = false;
      loadData();
    } catch (err: any) {
      toast.error(err.message || (editingVoucher ? "Failed to update invoice." : "Failed to create invoice."));
      setErrorMessage(err.message || (editingVoucher ? "Failed to update invoice." : "Failed to create invoice."));
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleOpenPaymentDrawer = (invoice: VoucherRecord) => {
    setPaymentInvoice(invoice);
    const balance = parseFloat(String(invoice.balance_amount ?? invoice.net_amount));
    setPaymentAmount(String(balance > 0 ? balance : 0));
    setPaymentTds("0.00");
    setPaymentDiscount("0.00");
    setPaymentMode("BANK");
    setPaymentRef("");
    setPaymentDate(new Date().toISOString().split("T")[0]);
    setPaymentNarration(`Payment received for Transport Invoice ${invoice.voucher_number}`);
  };

  const handleRecordPayment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!paymentInvoice) return;
    const amountVal = parseFloat(paymentAmount) || 0;
    const tdsVal = parseFloat(paymentTds) || 0;
    const discVal = parseFloat(paymentDiscount) || 0;

    if (amountVal <= 0 && tdsVal <= 0 && discVal <= 0) {
      toast.warning("Please enter a valid received amount or TDS/discount adjustment.");
      return;
    }

    setIsSubmittingPayment(true);
    try {
      await apiClient(`/api/v1/accounts/transport-invoices/${paymentInvoice.id}/payments`, {
        method: "POST",
        body: JSON.stringify({
          amount: amountVal,
          tds_amount: tdsVal,
          discount_amount: discVal,
          payment_mode: paymentMode,
          reference_number: paymentRef || undefined,
          voucher_date: paymentDate,
          narration: paymentNarration || undefined,
        }),
      });
      toast.success(`Payment voucher recorded against ${paymentInvoice.voucher_number} successfully!`);
      setPaymentInvoice(null);
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to record payment voucher.");
    } finally {
      setIsSubmittingPayment(false);
    }
  };

  const handleVoidVoucher = async () => {
    if (!voidVoucherId || !voidReason.trim()) {
      toast.warning("Please provide an audit reason for voiding this invoice.");
      return;
    }

    setIsVoiding(true);
    setErrorMessage(null);
    try {
      await apiClient(`/api/v1/accounts/vouchers/${voidVoucherId}/void`, {
        method: "POST",
        body: JSON.stringify({ void_reason: voidReason }),
      });
      toast.success("Invoice voided successfully with automatic reversal entries posted.");
      setSuccessMessage("Invoice voided successfully with automatic reversal entries posted.");
      setIsVoidOpen(false);
      setVoidVoucherId(null);
      setVoidReason("");
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to void invoice.");
      setErrorMessage(err.message || "Failed to void invoice.");
    } finally {
      setIsVoiding(false);
    }
  };

  const handleGenerateIRN = async (voucher: VoucherRecord) => {
    setErrorMessage(null);
    try {
      await apiClient("/api/v1/einvoicing/generate-irn", {
        method: "POST",
        body: JSON.stringify({ voucher_id: voucher.id }),
      });
      toast.success(`IRN Generated successfully for invoice ${voucher.voucher_number}!`);
      setSuccessMessage(`IRN Generated successfully for invoice ${voucher.voucher_number}!`);
      loadData();
    } catch (err: any) {
      toast.error(err.message || "Failed to generate E-Invoice IRN.");
      setErrorMessage(err.message || "Failed to generate E-Invoice IRN.");
    }
  };

  // Helper to extract clean GST tax breakup and rates for table display
  const getVoucherTaxDetails = (row: VoucherRecord) => {
    let tb = row.tax_breakup;
    if (typeof tb === "string") {
      try {
        tb = JSON.parse(tb);
      } catch {
        tb = undefined;
      }
    }

    const taxable =
      parseFloat(String(row.total_amount ?? 0)) ||
      (parseFloat(String(row.net_amount || 0)) - parseFloat(String(row.tax_amount || 0)));
    const totalTax = parseFloat(String(row.tax_amount ?? 0));
    const isRcm = row.gst_treatment === "RCM";
    const isExempt = row.gst_treatment === "EXEMPT";

    if (tb && typeof tb === "object") {
      const cgstAmt = Number(tb.cgst_amount || 0);
      const sgstAmt = Number(tb.sgst_amount || 0);
      const igstAmt = Number(tb.igst_amount || 0);
      const cgstRate = Number(tb.cgst_rate || 0);
      const sgstRate = Number(tb.sgst_rate || 0);
      const igstRate = Number(tb.igst_rate || 0);

      let rateLabel = "0%";
      if (isExempt) {
        rateLabel = "Exempt";
      } else if (isRcm) {
        rateLabel =
          igstRate > 0
            ? `${igstRate}% RCM`
            : cgstRate + sgstRate > 0
            ? `${cgstRate + sgstRate}% RCM`
            : "5% RCM";
      } else if (igstRate > 0) {
        rateLabel = `${igstRate}%`;
      } else if (cgstRate + sgstRate > 0) {
        rateLabel = `${cgstRate + sgstRate}%`;
      } else if (taxable > 0 && totalTax > 0) {
        rateLabel = `${Math.round((totalTax / taxable) * 100)}%`;
      }

      return {
        taxable,
        cgstAmt,
        sgstAmt,
        igstAmt,
        rateLabel,
      };
    }

    // Fallback calculation when tax_breakup is null
    let cgstAmt = 0;
    let sgstAmt = 0;
    let igstAmt = 0;
    let rateLabel = "0%";

    if (isExempt) {
      rateLabel = "Exempt";
    } else if (isRcm) {
      rateLabel = "5% RCM";
    } else if (totalTax > 0 && taxable > 0) {
      const effectiveRate = Math.round((totalTax / taxable) * 100);
      rateLabel = `${effectiveRate}%`;
      const cleanState = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
      const sClean = cleanState(supplierState || "");
      const rClean = cleanState(row.place_of_supply || "");
      const isIntra = Boolean(sClean && rClean && (rClean === sClean || rClean.includes(sClean)));
      if (isIntra) {
        cgstAmt = Math.round((totalTax / 2) * 100) / 100;
        sgstAmt = totalTax - cgstAmt;
      } else {
        igstAmt = totalTax;
      }
    }

    return {
      taxable,
      cgstAmt,
      sgstAmt,
      igstAmt,
      rateLabel,
    };
  };

  const columns: PtColumnDef<VoucherRecord>[] = [
    {
      key: "voucher_number",
      header: "INVOICE & CLIENT",
      sortable: true,
      sticky: "left",
      minWidth: "165px",
      maxWidth: "235px",
      cell: (row) => {
        const clientName =
          row.billing_client?.name || (row as any).billing_client_name || row.party_name || "General Client";
        const metaParts = [
          formatPtDate(row.voucher_date),
          row.due_date ? `Due ${formatPtDate(row.due_date)}` : null,
        ].filter(Boolean);
        return (
          <div className="max-w-[165px] 2xl:max-w-[235px]">
            <IdentityCell
              idText={row.voucher_number}
              primaryName={clientName}
              meta={metaParts.join(" · ")}
              onIdClick={() => setPrintInvoice(row)}
            />
          </div>
        );
      },
    },
    {
      key: "lr_number",
      header: "LINKED JOBS / LRs",
      minWidth: "130px",
      cell: (row) => {
        const lrRef = row.lr_number || (row.lr_id ? String(row.lr_id) : null);
        const { rateLabel } = getVoucherTaxDetails(row);
        return (
          <DocChip
            label={lrRef ? `LR #${lrRef}` : "Direct Invoice"}
            state={lrRef ? "ready" : "na"}
            meta={`GST ${rateLabel}`}
          />
        );
      },
    },
    {
      key: "net_amount",
      header: "AMOUNT",
      sortable: true,
      isNumeric: true,
      align: "right",
      nowrap: true,
      minWidth: "135px",
      cell: (row) => {
        const total = parseFloat(String(row.net_amount ?? 0)) || 0;
        const paid = parseFloat(String(row.paid_amount ?? 0)) || 0;
        const due = parseFloat(String(row.balance_amount ?? total)) || 0;
        const delta = getDueDeltaDays(row.due_date);
        let subLabel: string | null = null;
        let subTone: "green" | "amber" | "red" | "grey" = "grey";

        if (row.is_void) {
          subLabel = "Voided";
          subTone = "grey";
        } else if (row.payment_status === "PAID" || due <= 0) {
          subLabel = `Paid ${formatPtMoney(paid || total, 0)}`;
          subTone = "green";
        } else if (delta !== null && delta > 0) {
          subLabel = `Due ${formatPtMoney(due, 0)} · ${delta}d overdue`;
          subTone = "red";
        } else if (paid > 0) {
          subLabel = `Paid ${formatPtMoney(paid, 0)} · Due ${formatPtMoney(due, 0)}`;
          subTone = "amber";
        } else {
          subLabel = `Due ${formatPtMoney(due, 0)}`;
          subTone = "amber";
        }

        return (
          <MoneyCell
            amount={total}
            subLabel={subLabel}
            subTone={subTone}
          />
        );
      },
    },
    {
      key: "irn",
      header: "GST & IRN",
      minWidth: "130px",
      cell: (row) => {
        const hasIrn = row.irn_status === "GENERATED";
        const irnCancelled = row.irn_status === "CANCELLED";
        const ewb = (row as any).eway_bill_number;
        return (
          <DocChip
            label={hasIrn ? "e-Invoice" : irnCancelled ? "IRN Cancelled" : "IRN pending"}
            state={hasIrn ? "ready" : irnCancelled ? "error" : "pending"}
            secondaryChips={
              ewb
                ? [{ label: "e-Way", state: "ready", title: `EWB #${ewb}` }]
                : [{ label: "e-Way pending", state: "na" }]
            }
          />
        );
      },
    },
    {
      key: "payment_status",
      header: "STATUS & NEXT STEP",
      nowrap: true,
      minWidth: "140px",
      cell: (row) => {
        const delta = getDueDeltaDays(row.due_date);
        const isPaid = !row.is_void && row.payment_status === "PAID";
        const isOverdue = !row.is_void && !isPaid && delta !== null && delta > 0;
        const isDueSoon = !row.is_void && !isPaid && delta !== null && delta <= 0 && delta >= -3;

        const pillStatus = row.is_void
          ? "VOID"
          : isPaid
          ? "PAID"
          : isOverdue
          ? "OVERDUE"
          : isDueSoon
          ? "DUE_SOON"
          : row.payment_status === "PARTIALLY_PAID"
          ? "PARTIALLY_PAID"
          : "UNPAID";

        const pillLabel = row.is_void
          ? "Void"
          : isPaid
          ? "Paid"
          : isOverdue
          ? `Overdue · ${delta}d`
          : isDueSoon
          ? "Due Soon"
          : row.payment_status === "PARTIALLY_PAID"
          ? "Partial Paid"
          : "Unpaid";

        const canPay = !row.is_void && !isPaid;

        return (
          <StatusNextCell
            status={pillStatus}
            statusLabel={pillLabel}
            nextLabel={canPay ? "Record Payment" : "View"}
            nextVariant={canPay ? "action" : "view"}
            onNext={() => (canPay ? handleOpenPaymentDrawer(row) : setPrintInvoice(row))}
          />
        );
      },
    },
  ];

  const actions: RowAction<VoucherRecord>[] = [
    {
      label: "Edit Invoice",
      icon: <Pencil className="w-3.5 h-3.5 text-indigo-600" />,
      hidden: (row) => !isInvoiceEditable(row),
      onClick: (row) => handleOpenEdit(row),
    },
    {
      label: "Print Tax Invoice",
      icon: <Printer className="w-3.5 h-3.5" />,
      onClick: (row) => setPrintInvoice(row),
    },
    {
      label: "Record Customer Payment",
      icon: <CreditCard className="w-3.5 h-3.5 text-emerald-600" />,
      hidden: (row) => row.is_void || row.payment_status === "PAID",
      onClick: (row) => handleOpenPaymentDrawer(row),
    },
    {
      label: "View Ledger Entries & Settlements",
      icon: <Eye className="w-3.5 h-3.5" />,
      onClick: (row) => setSelectedVoucher(row),
    },
    {
      label: "Generate IRN (E-Invoice)",
      icon: <ArrowUpRight className="w-3.5 h-3.5" />,
      hidden: (row) => row.is_void || row.irn_status === "GENERATED",
      onClick: (row) => handleGenerateIRN(row),
    },
    {
      label: "Void Invoice",
      icon: <Ban className="w-3.5 h-3.5" />,
      variant: "danger",
      hidden: (row) => row.is_void,
      onClick: (row) => {
        if (parseFloat(String(row.paid_amount || 0)) > 0) {
          toast.error(
            `Cannot void ${row.voucher_number} because receipts totaling ₹${row.paid_amount} exist. Please void payments first.`
          );
          return;
        }
        setVoidVoucherId(row.id);
        setVoidReason("");
        setIsVoidOpen(true);
      },
    },
  ];

  const openCreateDrawer = (preselectedLrId?: string | unknown) => {
    setEditingVoucher(null);
    const firstOption = seriesInfo?.series_options?.[0];
    const initialRangeId = firstOption
      ? String(firstOption.id)
      : manualSeriesData?.ranges?.[0]
      ? String(manualSeriesData.ranges[0].id)
      : "";
    const initialNo =
      firstOption?.next_number_formatted ||
      seriesInfo?.next_number_formatted ||
      manualSeriesData?.ranges?.[0]?.available_options?.[0]?.value ||
      "";
    if (initialRangeId) {
      setSelectedRangeId(initialRangeId);
    }
    setInvoiceNumber(initialNo);
    if (typeof preselectedLrId === "string" && preselectedLrId) {
      setSelectedLrId(preselectedLrId);
      const matched = lrs.find((lr) => String(lr.id) === preselectedLrId);
      if (matched?.billing_customer_id) {
        setSelectedBillingClientId(String(matched.billing_customer_id));
      }
    } else {
      setSelectedBillingClientId("");
      setSelectedLrId("");
      setBasicFreight("0.00");
      setLoadingCharges("0.00");
      setUnloadingCharges("0.00");
      setDetentionCharges("0.00");
      setTollCharges("0.00");
      setOtherCharges("0.00");
      setDiscountAmount("0.00");
      setPlaceOfSupply("");
      setGstTreatment("FCM");
      setCreditPeriodDays(30);
      setNarration("");
      setPrintNarration("");
    }
    setIsCreateOpen(true);
  };

  useEffect(() => {
    let lrParam = searchParams?.get("lr_id") || searchParams?.get("lr");
    if (!lrParam && typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      lrParam = sp.get("lr_id") || sp.get("lr");
    }

    if (lrParam && handledLrParamRef.current !== lrParam) {
      handledLrParamRef.current = lrParam;
      const targetLrId = String(lrParam);
      setSelectedLrId(targetLrId);
      openCreateDrawer(targetLrId);

      // Fetch LR directly to ensure it is in `lrs` state even if list is loading or filtered
      apiClient<any>(`/api/v1/transport/lrs/${targetLrId}`)
        .then((lrData) => {
          if (lrData && lrData.id) {
            setLrs((prev) => {
              if (prev.some((item) => String(item.id) === String(lrData.id))) {
                return prev.map((item) =>
                  String(item.id) === String(lrData.id) ? { ...item, ...lrData } : item
                );
              }
              return [
                {
                  id: lrData.id,
                  lr_number: lrData.lr_number,
                  lr_date: lrData.lr_date,
                  status: lrData.status,
                  chargeable_weight_mt: lrData.chargeable_weight_mt,
                  package_count: lrData.package_count,
                  vehicle_number: lrData.vehicle_number,
                  freight_amount: lrData.freight_amount,
                  loading_charges: lrData.loading_charges,
                  unloading_charges: lrData.unloading_charges,
                  other_charges: lrData.other_charges,
                  total_freight_amount: lrData.total_freight_amount,
                  consigner_name: lrData.consigner_name,
                  consignee_name: lrData.consignee_name,
                  billing_customer_name: lrData.billing_customer_name,
                  billing_customer_id: lrData.billing_customer_id,
                  is_billed: lrData.is_billed,
                  destination_city: lrData.destination_city,
                  origin_state: lrData.origin_state,
                  issuing_office_id: lrData.issuing_office_id,
                },
                ...prev,
              ];
            });
            setBasicFreight(String(lrData.freight_amount ?? lrData.total_freight_amount ?? 0));
            setLoadingCharges(String(lrData.loading_charges ?? 0));
            setUnloadingCharges(String(lrData.unloading_charges ?? 0));
            setOtherCharges(String(lrData.other_charges ?? 0));
            setDetentionCharges("0.00");
            setTollCharges("0.00");
            setDiscountAmount("0.00");
            if (lrData.billing_customer_id) {
              setSelectedBillingClientId(String(lrData.billing_customer_id));
            }
          }
        })
        .catch(() => {});
    }
  }, [searchParams, seriesInfo, manualSeriesData]);

  return (
    <div className="space-y-6">
      <TableToolbar
        moduleLabel="BILLING & ACCOUNTS"
        title="Transport Invoices"
        recordCount={sortedData.length}
        recordLabel={sortedData.length === 1 ? "invoice" : "invoices"}
        branchScope={getActiveOffice()?.name ? toTitleCase(getActiveOffice()?.name) : "All branches"}
        searchValue={searchTerm}
        onSearchChange={(val) => {
          setSearchTerm(val);
          setCurrentPage(1);
        }}
        searchPlaceholder="Search invoice #, customer, LR, GSTIN, IRN…"
        onExport={handleExportInvoicesCsv}
        exportDisabled={sortedData.length === 0}
        primaryAction={{
          label: "New Invoice",
          onClick: openCreateDrawer,
        }}
      />

      {seriesInfo && !seriesInfo.configured && (!manualSeriesData || manualSeriesData.ranges.length === 0) && (
        <div className="p-4 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/60 text-amber-900 dark:text-amber-200 rounded-xl text-xs flex items-center justify-between gap-3 shadow-2xs">
          <div className="flex items-center gap-2">
            <span className="font-bold">⚠️ Series Master Sequence Required:</span>
            <span>
              {canAccessRoute("/settings/series-master")
                ? "Document series must be configured in Series Master before Transport Invoices can be generated."
                : "Document series must be configured by your Company Admin before Transport Invoices can be generated."}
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
              Configure TI Series
            </Button>
          )}
        </div>
      )}

      {/* Notifications */}
      {errorMessage && (
        <div className="p-3.5 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/60 text-red-700 dark:text-red-300 text-xs flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMessage}</span>
          </div>
          <div className="flex items-center gap-2 ml-auto">
            <Button
              type="button"
              size="sm"
              variant="outline"
              disabled={isSyncingSchema}
              onClick={handleSyncSchema}
              className="text-xs h-7 px-2.5 bg-white text-[#DC2626] border-[#FECDCA] hover:bg-[#FEF2F2]"
            >
              {isSyncingSchema ? "Syncing Schema..." : "Sync Schema & Retry"}
            </Button>
            <button onClick={() => setErrorMessage(null)} className="text-[#DC2626] hover:opacity-80">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
      {successMessage && (
        <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/60 text-emerald-700 dark:text-emerald-300 text-xs flex items-center gap-2.5">
          <CheckCircle className="w-4 h-4 shrink-0" />
          <span>{successMessage}</span>
          <button onClick={() => setSuccessMessage(null)} className="ml-auto text-[#16A34A] hover:opacity-80">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      <StatusTabs
        tabs={[
          { value: "ALL", label: "All Invoices", count: invoiceStats.total, tone: "grey" },
          { value: "UNPAID", label: "Unpaid", count: invoiceStats.unpaid, tone: "amber", hideZeroBadge: true },
          { value: "PARTIALLY_PAID", label: "Partial Paid", count: invoiceStats.partial, tone: "amber", hideZeroBadge: true },
          { value: "OVERDUE", label: "Overdue", count: invoiceStats.overdue, tone: "red", hideZeroBadge: true },
          { value: "PAID", label: "Paid", count: invoiceStats.paid, tone: "green", hideZeroBadge: true },
          { value: "IRN_GENERATED", label: "IRN Ready", count: invoiceStats.irn, tone: "green", hideZeroBadge: true },
          { value: "VOID", label: "Voided", count: invoiceStats.voided, tone: "grey", hideZeroBadge: true },
        ]}
        activeValue={statusFilter}
        onChange={(v) => {
          setStatusFilter(v);
          setCurrentPage(1);
        }}
        onRefresh={() => loadData()}
        isRefreshing={isLoading}
        liveText="Live · Updated just now"
      />

      <TableShell
        columns={columns}
        data={sortedData}
        actions={actions}
        onRowClick={(row) => setPrintInvoice(row)}
        isLoading={isLoading}
        isError={isError}
        errorMessage={errorMessage}
        onRetry={loadData}
        hasActiveFilters={Boolean(searchTerm.trim() || statusFilter !== "ALL")}
        onResetFilters={() => {
          setSearchTerm("");
          setStatusFilter("ALL");
          setCurrentPage(1);
        }}
        emptyTitle="No transport invoices found"
        emptyDescription="Select a delivered LR to generate a formal freight invoice."
        emptyAction={{
          label: "New Invoice",
          onClick: openCreateDrawer,
        }}
        sectionBar={
          statusFilter !== "ALL" && !isLoading && !isError && sortedData.length > 0 ? (
            <SectionBar
              title={`${statusFilter.replace(/_/g, " ")} INVOICES`}
              tone={resolveStatusTone(statusFilter)}
              countText={`${formatPtCount(sortedData.length)} ${sortedData.length === 1 ? "invoice" : "invoices"}`}
              hint="bill-wise GST receivables"
            />
          ) : undefined
        }
        accountingTotals={
          visiblePageRows.length > 0 ? (
            <tr className="pt-grandtotal-row">
              <td colSpan={2} className="px-4 2xl:px-[26px] py-3.5 text-[13px] font-extrabold uppercase tracking-[0.08em] text-[var(--pt-text)]">
                Page Grand Total ({visiblePageRows.length} invoices)
              </td>
              <td className="px-4 2xl:px-[26px] py-3.5 text-right pt-tabular">
                <div className="text-[15px] font-extrabold text-[var(--pt-text)]">
                  {formatPtMoney(visiblePageRows.reduce((s, r) => s + (parseFloat(String(r.net_amount || 0)) || 0), 0))}
                </div>
                <div className="text-[12.5px] font-bold text-[var(--pt-amber-text)]">
                  Due {formatPtMoney(visiblePageRows.reduce((s, r) => s + (r.is_void ? 0 : parseFloat(String(r.balance_amount ?? r.net_amount ?? 0)) || 0), 0))}
                </div>
              </td>
              <td colSpan={3} />
            </tr>
          ) : undefined
        }
        currentPage={currentPage}
        onPageChange={setCurrentPage}
        pageSize={pageSize}
        onPageSizeChange={(s) => {
          setPageSize(s);
          setCurrentPage(1);
        }}
        pageTotalChip={pageTotalChip}
        sortKey={sortKey}
        sortDirection={sortDirection}
        onSortChange={(k, d) => {
          setSortKey(k);
          setSortDirection(d);
        }}
      />

      {/* ---------------------------------------------------------------------- */}
      {/* 1. Create / Edit Invoice Drawer (Tally-Style Freight Breakdown & GST)  */}
      {/* ---------------------------------------------------------------------- */}
      <EntityDrawer
        isOpen={isCreateOpen}
        onClose={() => {
          setIsCreateOpen(false);
          setEditingVoucher(null);
        }}
        title={
          editingVoucher
            ? `Edit Transport Invoice (${editingVoucher.voucher_number})`
            : "Generate Transport Freight Invoice"
        }
        description={
          editingVoucher
            ? "Update freight charges, GST treatment, place of supply, or narration on this unpaid invoice."
            : "Select an unbilled LR to calculate itemized freight charges, apply FCM/RCM GST, and post double-entry vouchers."
        }
        width="xl"
      >
        <form onSubmit={handleSaveInvoice} className="space-y-6">
          {/* Active Series & Numbering Header */}
          <div className="p-5 rounded-2xl bg-white dark:bg-[#12131A] border border-slate-200/90 dark:border-[#22232E] grid grid-cols-1 sm:grid-cols-2 gap-4 shadow-2xs">
            <div className="space-y-1">
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                Numbering Series Sequence
              </label>
              {editingVoucher ? (
                <input
                  type="text"
                  readOnly
                  disabled
                  value="Existing Series (Preserved on Edit)"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-slate-100 dark:bg-[#17171B] text-slate-600 dark:text-slate-400 cursor-not-allowed shadow-2xs"
                />
              ) : (
                <select
                  value={selectedRangeId || (seriesOptions[0]?.value ?? "default")}
                  disabled={seriesOptions.length <= 1}
                  onChange={(e) => {
                    const newId = e.target.value;
                    setSelectedRangeId(newId);
                    const matched = seriesInfo?.series_options?.find((s: any) => String(s.id) === String(newId));
                    if (matched && matched.next_number_formatted) {
                      setInvoiceNumber(matched.next_number_formatted);
                    }
                  }}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                >
                  {seriesOptions.map((opt: any) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              )}
            </div>
            <div className="space-y-1">
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {editingVoucher ? "Invoice Number (Locked)" : "Invoice Number (Auto-Allocated)"}
              </label>
              <input
                type="text"
                readOnly
                disabled
                value={editingVoucher ? editingVoucher.voucher_number : (activeNextNumber || invoiceNumber || "")}
                placeholder={activeNextNumber || "Auto-allocated"}
                className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-bold rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-slate-100 dark:bg-[#17171B] text-slate-700 dark:text-slate-300 cursor-not-allowed shadow-2xs"
              />
            </div>
          </div>

          {/* Consignment LR Selection */}
          <div className="bg-white dark:bg-[#12131A] p-5 sm:p-6 rounded-2xl border border-slate-200/90 dark:border-[#22232E] shadow-2xs">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold text-slate-900 dark:text-white mb-2">
                  Select Billing Client <span className="text-red-500">*</span>
                </label>
                <SearchableSelect
                  value={selectedBillingClientId}
                  onChange={(val) => {
                    const nextClient = String(val || "");
                    setSelectedBillingClientId(nextClient);
                    if (!selectedLr || String(selectedLr.billing_customer_id ?? "") !== nextClient) {
                      setSelectedLrId("");
                      setBasicFreight("0.00");
                      setLoadingCharges("0.00");
                      setUnloadingCharges("0.00");
                      setOtherCharges("0.00");
                      setDetentionCharges("0.00");
                      setTollCharges("0.00");
                      setDiscountAmount("0.00");
                    }
                  }}
                  options={billingClientOptions}
                  placeholder="Select Billing Client first..."
                  searchPlaceholder="Type client name or GSTIN..."
                  disabled={Boolean(editingVoucher)}
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-900 dark:text-white mb-2">
                  Select Lorry Receipt (LR) to Bill <span className="text-red-500">*</span>
                </label>
                <SearchableSelect
                  value={selectedLrId}
                  onChange={(val) => setSelectedLrId(String(val))}
                  options={filteredLrOptions}
                  disabled={!selectedBillingClientId && !editingVoucher}
                  placeholder={
                    selectedBillingClientId
                      ? filteredLrOptions.length > 0
                        ? "Search unbilled Lorry Receipt..."
                        : "No unbilled LRs tagged to this client"
                      : "Select Billing Client first..."
                  }
                  searchPlaceholder="Type LR number or truck..."
                  onAddNew={() => router.push("/transport/lr-booking")}
                  addNewLabel="+ Book New Lorry Receipt"
                  required
                />
              </div>
            </div>
          </div>

          {/* Itemized Transport Freight Charges */}
          <div className="bg-white dark:bg-[#12131A] p-5 sm:p-6 rounded-2xl border border-slate-200/90 dark:border-[#22232E] space-y-4 shadow-2xs">
            <div className="flex items-center justify-between border-b pb-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700">
                Transport Charges & Tariff Breakdown
              </h4>
              <span className="text-[11px] text-slate-500">Auto-populated from LR, editable</span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Basic Freight (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={basicFreight}
                  onChange={(e) => setBasicFreight(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Hamali / Loading (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={loadingCharges}
                  onChange={(e) => setLoadingCharges(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Unloading Charges (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={unloadingCharges}
                  onChange={(e) => setUnloadingCharges(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Detention / Halting (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={detentionCharges}
                  onChange={(e) => setDetentionCharges(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Toll Charges (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={tollCharges}
                  onChange={(e) => setTollCharges(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Other Surcharges (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={otherCharges}
                  onChange={(e) => setOtherCharges(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-red-600 mb-1">
                  Less: Discount (₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={discountAmount}
                  onChange={(e) => setDiscountAmount(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-red-300 dark:border-red-800 bg-red-50/50 dark:bg-red-950/20 text-red-700 dark:text-red-300 focus:outline-none focus:ring-2 focus:ring-red-500/20 focus:border-red-600 shadow-2xs transition-all"
                />
              </div>
              <div className="bg-slate-50 dark:bg-[#17171B] p-3 rounded-xl border border-slate-200/90 dark:border-[#22232E] flex flex-col justify-center">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">
                  Taxable Freight Total
                </span>
                <span className="text-sm font-bold font-mono text-slate-900">
                  {formatCurrency(previewCalculation.taxable)}
                </span>
              </div>
            </div>
          </div>

          {/* GST Configuration & Place of Supply */}
          <div className="bg-white dark:bg-[#12131A] p-5 sm:p-6 rounded-2xl border border-slate-200/90 dark:border-[#22232E] space-y-4 shadow-2xs">
            <div className="flex items-center justify-between border-b pb-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700">
                GST Treatment & Place of Supply (POS)
              </h4>
              <span className="text-[11px] text-slate-500">Sec 9(3) GTA & Sec 12(8) IGST Rules</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  GST Treatment Mechanism
                </label>
                <select
                  value={gstTreatment}
                  onChange={(e) => setGstTreatment(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                >
                  <option value="FCM">FCM — Forward Charge (Transporter collects GST)</option>
                  <option value="RCM">RCM — Reverse Charge (Recipient pays GST under GTA)</option>
                  <option value="EXEMPT">EXEMPT / NIL RATED — Agri & Food Consignments</option>
                </select>
              </div>

              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Place of Supply (Origin Hub State)
                </label>
                <input
                  type="text"
                  readOnly
                  disabled
                  value={placeOfSupply}
                  placeholder="Auto-fetched from LR Origin Hub"
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-slate-100 dark:bg-[#17171B] text-slate-700 dark:text-slate-300 cursor-not-allowed shadow-2xs"
                />
                {placeOfSupply && (
                  <p className="mt-1 text-[10px] text-slate-500 font-medium">
                    Office: {supplierState} · Origin: {placeOfSupply} →{" "}
                    <span className="font-semibold text-indigo-600 dark:text-indigo-400">
                      {gstTreatment !== "FCM"
                        ? gstTreatment
                        : previewCalculation.isIntra
                        ? "CGST + SGST (Intra-State)"
                        : "IGST (Inter-State)"}
                    </span>
                  </p>
                )}
              </div>

              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Credit Terms (Days)
                </label>
                <input
                  type="number"
                  value={creditPeriodDays}
                  onChange={(e) => setCreditPeriodDays(parseInt(e.target.value, 10) || 30)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                />
              </div>
            </div>

            {gstTreatment === "FCM" && (
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Applicable GST Tax Rate Category
                </label>
                <select
                  value={selectedTaxCatId}
                  onChange={(e) => setSelectedTaxCatId(e.target.value)}
                  className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
                >
                  {taxCategories.map((t) => (
                    <option key={t.id} value={String(t.id)}>
                      {t.name} (IGST: {t.igst_rate}%, CGST: {Number(t.igst_rate) / 2}%, SGST:{" "}
                      {Number(t.igst_rate) / 2}%)
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>

          {/* Double-Entry Ledger Posting Preview (Tally Prime Style) */}
          <div className="bg-indigo-50/60 dark:bg-[#171725] border border-indigo-200/70 dark:border-indigo-900/50 p-5 rounded-2xl space-y-3 shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-indigo-950 uppercase tracking-wider flex items-center gap-1.5">
                <FileSpreadsheet className="w-4 h-4 text-indigo-600" />
                Live Double-Entry Ledger Impact Preview
              </span>
              <span className="text-[11px] font-mono font-semibold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded">
                Balanced: Dr. = Cr. {formatCurrency(previewCalculation.netReceivable)}
              </span>
            </div>

            <div className="bg-white dark:bg-[#12131A] rounded-xl border border-indigo-100 dark:border-[#2B2E42] divide-y divide-slate-100 dark:divide-[#22232E] text-xs">
              {/* Debit Line */}
              <div className="p-2.5 flex items-center justify-between font-mono">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-blue-700">[Dr.]</span>
                  <span className="font-semibold text-slate-900">
                    {selectedLr?.billing_customer_name || selectedLr?.consigner_name || selectedLr?.consignee_name || "Sundry Debtor A/c"}
                  </span>
                  <span className="text-[10px] text-slate-500">(Trade Receivable Asset)</span>
                </div>
                <span className="font-bold text-slate-900">
                  {formatCurrency(previewCalculation.netReceivable)}
                </span>
              </div>

              {/* Credit Lines: Revenue Bifurcation by Original Ledger -> Charge Head */}
              {chargeHeadBifurcation.length > 0 ? (
                chargeHeadBifurcation.map((line) => (
                  <div key={line.key} className="p-2.5 flex items-center justify-between font-mono text-[11px]">
                    <div className="flex flex-wrap items-center gap-1.5 pl-4">
                      <span className={cn("font-bold", line.isDeduction ? "text-rose-600" : "text-emerald-700")}>
                        {line.isDeduction ? "[Less]" : "[Cr.]"}
                      </span>
                      <span className="font-semibold text-slate-900 dark:text-white">
                        {line.ledgerName}
                      </span>
                      <span className="text-slate-400">→</span>
                      <span className="text-indigo-700 dark:text-indigo-300 font-medium">
                        {line.chargeHeadName}
                      </span>
                    </div>
                    <span className={cn("font-medium", line.isDeduction ? "text-rose-600" : "text-slate-800 dark:text-slate-200")}>
                      {line.isDeduction ? `- ${formatCurrency(line.amount)}` : formatCurrency(line.amount)}
                    </span>
                  </div>
                ))
              ) : (
                <div className="p-2.5 flex items-center justify-between font-mono">
                  <div className="flex items-center gap-2 pl-4">
                    <span className="font-bold text-emerald-700">[Cr.]</span>
                    <span className="text-slate-800">To Freight Revenue A/c</span>
                    <span className="text-[10px] text-slate-500">(Direct Operating Income)</span>
                  </div>
                  <span className="font-medium text-slate-800">
                    {formatCurrency(previewCalculation.taxable)}
                  </span>
                </div>
              )}

              {/* Credit Line 2: GST Output or RCM Notice */}
              {previewCalculation.isRcm ? (
                <div className="p-2.5 pl-6 text-[11px] text-amber-800 bg-amber-50/50 flex items-center gap-1.5">
                  <Info className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                  <span>
                    <strong>GTA Reverse Charge:</strong> Service recipient is liable to pay tax to
                    Govt. No Output GST is collected or credited in transporter books.
                  </span>
                </div>
              ) : previewCalculation.isIntra ? (
                <>
                  <div className="p-2.5 flex items-center justify-between font-mono text-[11px]">
                    <div className="flex items-center gap-2 pl-4">
                      <span className="font-bold text-emerald-700">[Cr.]</span>
                      <span className="text-slate-800">
                        To GST Output CGST A/c ({previewCalculation.cgstRate}%)
                      </span>
                    </div>
                    <span className="font-medium text-slate-800">
                      {formatCurrency(previewCalculation.cgstAmt)}
                    </span>
                  </div>
                  <div className="p-2.5 flex items-center justify-between font-mono text-[11px]">
                    <div className="flex items-center gap-2 pl-4">
                      <span className="font-bold text-emerald-700">[Cr.]</span>
                      <span className="text-slate-800">
                        To GST Output SGST A/c ({previewCalculation.sgstRate}%)
                      </span>
                    </div>
                    <span className="font-medium text-slate-800">
                      {formatCurrency(previewCalculation.sgstAmt)}
                    </span>
                  </div>
                </>
              ) : (
                <div className="p-2.5 flex items-center justify-between font-mono text-[11px]">
                  <div className="flex items-center gap-2 pl-4">
                    <span className="font-bold text-emerald-700">[Cr.]</span>
                    <span className="text-slate-800">
                      To GST Output IGST A/c ({previewCalculation.igstRate}%)
                    </span>
                  </div>
                  <span className="font-medium text-slate-800">
                    {formatCurrency(previewCalculation.igstAmt)}
                  </span>
                </div>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-slate-900 dark:text-white">
                Remarks
              </label>
              <textarea
                rows={2}
                value={narration}
                onChange={(e) => setNarration(e.target.value)}
                placeholder="Enter invoice remarks"
                className="w-full px-3.5 py-2.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
              />
            </div>

            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-slate-900 dark:text-white">
                Narration
              </label>
              <textarea
                rows={2}
                value={printNarration}
                onChange={(e) => setPrintNarration(e.target.value)}
                placeholder="Enter narration to show in invoice print"
                className="w-full px-3.5 py-2.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs transition-all"
              />
            </div>
          </div>

          <div className="flex items-center justify-end gap-2.5 pt-4 border-t border-slate-200/90 dark:border-[#22232E]">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                setIsCreateOpen(false);
                setEditingVoucher(null);
              }}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              variant="primary"
              size="sm"
              isLoading={isSubmitting}
              disabled={isSubmitting || !selectedLrId}
            >
              {editingVoucher ? "Update Transport Invoice" : "Generate & Post Transport Invoice"}
            </Button>
          </div>
        </form>
      </EntityDrawer>

      {/* ---------------------------------------------------------------------- */}
      {/* 2. Record Customer Payment Drawer (Bill-Wise Settlement & Sec 194C TDS) */}
      {/* ---------------------------------------------------------------------- */}
      <EntityDrawer
        isOpen={!!paymentInvoice}
        onClose={() => setPaymentInvoice(null)}
        title={`Record Customer Payment: ${paymentInvoice?.voucher_number}`}
        description="Allocate incoming funds, handle TDS deductions u/s 194C, and settle customer receivable atomically."
        width="lg"
      >
        {paymentInvoice && (
          <form onSubmit={handleRecordPayment} className="space-y-5">
            {/* Invoice Financial Card */}
            <div className="p-5 rounded-2xl bg-white dark:bg-[#12131A] border border-slate-200/90 dark:border-[#22232E] grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs shadow-2xs">
              <div>
                <span className="text-slate-500 block text-[11px]">Billed Party</span>
                <strong className="text-slate-900 block truncate">{paymentInvoice.party_name}</strong>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Total Net Bill</span>
                <strong className="font-mono text-slate-900">
                  {formatCurrency(paymentInvoice.net_amount)}
                </strong>
              </div>
              <div>
                <span className="text-slate-500 block text-[11px]">Current Outstanding</span>
                <strong className="font-mono text-amber-700 text-sm">
                  {formatCurrency(paymentInvoice.balance_amount ?? paymentInvoice.net_amount)}
                </strong>
              </div>
            </div>

            {/* Payment Inputs */}
            <div className="bg-white dark:bg-[#12131A] p-5 sm:p-6 rounded-2xl border border-slate-200/90 dark:border-[#22232E] space-y-4 shadow-2xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Amount Received in Bank/Cash (₹) <span className="text-red-500">*</span>
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    required
                    value={paymentAmount}
                    onChange={(e) => setPaymentAmount(e.target.value)}
                    className="w-full h-10 px-3.5 text-xs sm:text-sm font-mono font-bold rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Payment Mode
                  </label>
                  <select
                    value={paymentMode}
                    onChange={(e) => setPaymentMode(e.target.value as any)}
                    className="w-full h-10 px-3.5 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#2B2E42] bg-white dark:bg-[#0E0F15] text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600 shadow-2xs"
                  >
                    <option value="BANK">Bank Account (NEFT / RTGS / IMPS / Cheque)</option>
                    <option value="CASH">Cash</option>
                  </select>
                </div>
              </div>

              {/* TDS Section with 1% and 2% helpers */}
              <div className="p-3 bg-amber-50/60 border border-amber-200 rounded-lg space-y-2">
                <div className="flex items-center justify-between">
                  <label className="text-xs font-semibold text-amber-900">
                    TDS Deducted by Client u/s 194C (₹)
                  </label>
                  <div className="flex items-center gap-1.5">
                    <span className="text-[10px] text-amber-700">Quick TDS:</span>
                    <button
                      type="button"
                      onClick={() => {
                        const tot = parseFloat(String(paymentInvoice.total_amount || 0));
                        setPaymentTds((Math.round(tot * 0.01 * 100) / 100).toFixed(2));
                      }}
                      className="px-2 py-0.5 text-[10px] font-mono bg-white border border-amber-300 rounded hover:bg-amber-100 text-amber-900"
                    >
                      1% (Individual/HUF)
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        const tot = parseFloat(String(paymentInvoice.total_amount || 0));
                        setPaymentTds((Math.round(tot * 0.02 * 100) / 100).toFixed(2));
                      }}
                      className="px-2 py-0.5 text-[10px] font-mono bg-white border border-amber-300 rounded hover:bg-amber-100 text-amber-900"
                    >
                      2% (Company)
                    </button>
                  </div>
                </div>
                <input
                  type="number"
                  step="0.01"
                  value={paymentTds}
                  onChange={(e) => setPaymentTds(e.target.value)}
                  className="w-full h-9 px-3 text-xs font-mono rounded-lg border border-amber-300 bg-white text-slate-900 focus:outline-none focus:ring-1 focus:ring-amber-500"
                  placeholder="0.00"
                />
                <span className="text-[10px] text-amber-700 block">
                  Debits TDS Receivable A/c (Current Asset) so the customer receivable is credited in full.
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Discount / Deductions Allowed (₹)
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    value={paymentDiscount}
                    onChange={(e) => setPaymentDiscount(e.target.value)}
                    className="w-full h-9 px-3 text-xs font-mono rounded-lg border border-slate-300"
                    placeholder="0.00"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    UTR / Cheque / Bank Ref No.
                  </label>
                  <input
                    type="text"
                    value={paymentRef}
                    onChange={(e) => setPaymentRef(e.target.value)}
                    placeholder="Enter UTR / transaction reference number"
                    className="w-full h-9 px-3 text-xs rounded-lg border border-slate-300"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Payment Date
                </label>
                <input
                  type="date"
                  value={paymentDate}
                  onChange={(e) => setPaymentDate(e.target.value)}
                  className="w-full h-9 px-3 text-xs rounded-lg border border-slate-300"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Narration / Notes
                </label>
                <textarea
                  rows={2}
                  value={paymentNarration}
                  onChange={(e) => setPaymentNarration(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-lg border border-slate-300"
                />
              </div>
            </div>

            {/* Total Settlement Calculation Card */}
            {(() => {
              const rcvd = parseFloat(paymentAmount) || 0;
              const tds = parseFloat(paymentTds) || 0;
              const disc = parseFloat(paymentDiscount) || 0;
              const totalSettled = rcvd + tds + disc;
              const currentBal = parseFloat(
                String(paymentInvoice.balance_amount ?? paymentInvoice.net_amount)
              );
              const remainingBal = Math.max(0, currentBal - totalSettled);

              return (
                <div className="p-4 bg-emerald-50/70 border border-emerald-200 rounded-xl space-y-2 text-xs">
                  <div className="flex items-center justify-between font-semibold">
                    <span className="text-emerald-900">Total Settlement Value:</span>
                    <span className="font-mono text-sm text-emerald-800 font-bold">
                      {formatCurrency(totalSettled)}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-slate-600">
                    <span>Remaining Balance after Voucher:</span>
                    <span className="font-mono font-bold text-slate-800">
                      {formatCurrency(remainingBal)}
                    </span>
                  </div>
                  <div className="pt-2 border-t border-emerald-200 text-[11px] text-emerald-800 font-mono">
                    Postings: Dr. {paymentMode} ({formatCurrency(rcvd)}) + Dr. TDS (
                    {formatCurrency(tds)}) + Dr. Disc ({formatCurrency(disc)}) = Cr. Debtor (
                    {formatCurrency(totalSettled)})
                  </div>
                </div>
              );
            })()}

            <div className="flex items-center justify-end gap-2.5 pt-4 border-t border-slate-200">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => setPaymentInvoice(null)}
              >
                Cancel
              </Button>
              <Button
                type="submit"
                variant="primary"
                size="sm"
                isLoading={isSubmittingPayment}
                disabled={isSubmittingPayment}
              >
                Post Payment Voucher
              </Button>
            </div>
          </form>
        )}
      </EntityDrawer>

      {/* ---------------------------------------------------------------------- */}
      {/* 3. GST Tax Invoice Print Preview (Indian Transport Standard Format)     */}
      {/* ---------------------------------------------------------------------- */}
      {printInvoice && (
        <TransportInvoicePrintModal
          isOpen={!!printInvoice}
          onClose={() => setPrintInvoice(null)}
          invoice={printInvoice}
          linkedLr={lrs.find((l) => l.id === printInvoice.lr_id || l.lr_number === printInvoice.lr_number)}
          onEdit={
            isInvoiceEditable(printInvoice)
              ? (inv) => {
                  setPrintInvoice(null);
                  handleOpenEdit(inv as VoucherRecord);
                }
              : undefined
          }
        />
      )}

      {/* ---------------------------------------------------------------------- */}
      {/* 4. View Ledger Entries & Bill Allocations Drawer                         */}
      {/* ---------------------------------------------------------------------- */}
      <EntityDrawer
        isOpen={!!selectedVoucher}
        onClose={() => setSelectedVoucher(null)}
        title={`Ledger & Bill Allocations: ${selectedVoucher?.voucher_number}`}
        description="Double-entry journal postings and bill-by-bill customer settlement allocations."
        width="xl"
      >
        {selectedVoucher && (
          <div className="space-y-6">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-white dark:bg-[#12131A] p-5 rounded-2xl border border-slate-200/90 dark:border-[#22232E] shadow-2xs">
              <div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block">Party</span>
                <span className="text-xs font-semibold text-slate-900 dark:text-white">
                  {selectedVoucher.party_name || "-"}
                </span>
              </div>
              <div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block">Date</span>
                <span className="text-xs font-semibold text-slate-900 dark:text-white">
                  {formatDate(selectedVoucher.voucher_date)}
                </span>
              </div>
              <div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block">Outstanding</span>
                <span className="text-xs font-mono font-bold text-amber-700">
                  {formatCurrency(selectedVoucher.balance_amount ?? selectedVoucher.net_amount)}
                </span>
              </div>
              <div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 block">Net Total</span>
                <span className="text-xs font-mono font-bold text-slate-900 dark:text-white">
                  {formatCurrency(selectedVoucher.net_amount)}
                </span>
              </div>
            </div>

            {/* Bill Allocation Settlement History */}
            {selectedVoucher.bill_allocations && selectedVoucher.bill_allocations.length > 0 && (
              <div className="bg-white rounded-xl border border-slate-200/90 dark:border-[#22232E] overflow-hidden">
                <div className="p-4 bg-slate-50 dark:bg-[#17171B] border-b border-slate-200/90 dark:border-[#22232E] flex items-center justify-between">
                  <h4 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
                    Bill-by-Bill Payment Allocations
                  </h4>
                  <span className="text-[11px] text-slate-500 font-mono">
                    Total Settled:{" "}
                    {formatCurrency(
                      selectedVoucher.bill_allocations.reduce(
                        (acc, b) => acc + parseFloat(String(b.total_settled || 0)),
                        0
                      )
                    )}
                  </span>
                </div>
                <div className="overflow-x-auto">
                <table className="w-full min-w-[560px] text-left border-collapse text-xs">
                  <thead className="bg-slate-50 dark:bg-[#17171B] border-b border-slate-200/90 dark:border-[#22232E] text-[11px] font-semibold uppercase text-slate-500 dark:text-slate-400">
                    <tr>
                      <th className="py-2 px-3">Receipt Ref</th>
                      <th className="py-2 px-3 text-right">Received (₹)</th>
                      <th className="py-2 px-3 text-right">TDS u/s 194C (₹)</th>
                      <th className="py-2 px-3 text-right">Discount (₹)</th>
                      <th className="py-2 px-3 text-right">Total Settled (₹)</th>
                      <th className="py-2 px-3">Settlement Date</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200/80 dark:divide-[#22232E]">
                    {selectedVoucher.bill_allocations.map((alloc) => (
                      <tr key={alloc.id} className="hover:bg-slate-50 font-mono">
                        <td className="py-2 px-3 font-semibold text-indigo-700">
                          {alloc.notes || `Receipt #${alloc.voucher_id}`}
                        </td>
                        <td className="py-2 px-3 text-right">{formatCurrency(alloc.allocated_amount)}</td>
                        <td className="py-2 px-3 text-right text-amber-700">
                          {formatCurrency(alloc.tds_amount)}
                        </td>
                        <td className="py-2 px-3 text-right">{formatCurrency(alloc.discount_amount)}</td>
                        <td className="py-2 px-3 text-right font-bold text-emerald-700">
                          {formatCurrency(alloc.total_settled)}
                        </td>
                        <td className="py-2 px-3 font-sans text-slate-500">
                          {formatDate(alloc.created_at)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                </div>
              </div>
            )}

            {/* Double-Entry General Ledger Postings */}
            <div className="bg-white rounded-xl border border-slate-200/90 dark:border-[#22232E] overflow-x-auto">
              <div className="p-4 bg-slate-50 dark:bg-[#17171B] border-b border-slate-200/90 dark:border-[#22232E]">
                <h4 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
                  Balanced Double-Entry Journal Postings
                </h4>
              </div>
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-slate-50 dark:bg-[#17171B] border-b border-slate-200/90 dark:border-[#22232E] text-[11px] font-semibold uppercase text-slate-500 dark:text-slate-400">
                  <tr>
                    <th className="py-2.5 px-4">Account Head</th>
                    <th className="py-2.5 px-4 text-right">Debit (₹)</th>
                    <th className="py-2.5 px-4 text-right">Credit (₹)</th>
                    <th className="py-2.5 px-4">Narration</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200/80 dark:divide-[#22232E] text-slate-900 dark:text-white">
                  {selectedVoucher.ledger_entries?.map((entry) => (
                    <tr
                      key={entry.id}
                      className={cn(
                        "hover:bg-slate-50 dark:bg-[#17171B]",
                        entry.is_reversal && "bg-red-50/50 text-red-900"
                      )}
                    >
                      <td className="py-2.5 px-4 font-medium">
                        {entry.account_name || `Account #${entry.account_id}`}
                        {entry.is_reversal && (
                          <span className="ml-2 text-[10px] text-red-600 font-bold">[REVERSAL]</span>
                        )}
                      </td>
                      <td className="py-2.5 px-4 text-right font-mono tabular-nums">
                        {parseFloat(String(entry.debit_amount)) > 0
                          ? formatCurrency(entry.debit_amount)
                          : "-"}
                      </td>
                      <td className="py-2.5 px-4 text-right font-mono tabular-nums">
                        {parseFloat(String(entry.credit_amount)) > 0
                          ? formatCurrency(entry.credit_amount)
                          : "-"}
                      </td>
                      <td className="py-2.5 px-4 text-slate-500 dark:text-slate-400">{entry.narration || "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </EntityDrawer>

      {/* ---------------------------------------------------------------------- */}
      {/* 5. Void Invoice Dialog                                                 */}
      {/* ---------------------------------------------------------------------- */}
      <ConfirmDialog
        isOpen={isVoidOpen}
        onClose={() => {
          setIsVoidOpen(false);
          setVoidVoucherId(null);
          setVoidReason("");
        }}
        onConfirm={handleVoidVoucher}
        title="Void Freight Transport Invoice"
        consequence="Voiding this invoice will post automatic contra-reversal ledger entries, restore the linked LR to unbilled status, and maintain a permanent audit trail. Please provide a formal reason."
        confirmLabel={isVoiding ? "Voiding..." : "Confirm & Void Invoice"}
        variant="danger"
        isLoading={isVoiding}
      >
        <div className="mt-3">
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Audit Reason for Voiding <span className="text-rose-500">*</span>
          </label>
          <textarea
            rows={2}
            placeholder="Explain why this invoice is being voided..."
            value={voidReason}
            onChange={(e) => setVoidReason(e.target.value)}
            className="w-full px-3.5 py-2 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-rose-500/20 focus:border-rose-500 shadow-2xs"
          />
        </div>
      </ConfirmDialog>
    </div>
  );
}

export default function TransportInvoicePage() {
  return (
    <Suspense fallback={<div className="p-6 text-sm text-slate-500">Loading transport invoices...</div>}>
      <TransportInvoiceContent />
    </Suspense>
  );
}
