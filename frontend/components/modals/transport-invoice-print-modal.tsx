"use client";

import React, { useState, useEffect, useRef } from "react";
import { apiClient } from "@/lib/api-client";
import { getStoredAuth, getActiveOffice } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { formatDateDMY, formatNumber } from "@/lib/utils";
import {
  PrintPreviewModalShell,
  downloadPrintDocumentPdf,
} from "./print-preview-modal-shell";

export interface TransportInvoicePrintModalProps {
  isOpen: boolean;
  onClose: () => void;
  invoice: any;
  linkedLr?: any;
  companySettings?: any;
  branches?: any[];
  bankAccounts?: any[];
  onEdit?: (invoice: any) => void;
}

const GST_STATE_CODES: Record<string, string> = {
  "01": "JAMMU AND KASHMIR",
  "02": "HIMACHAL PRADESH",
  "03": "PUNJAB",
  "04": "CHANDIGARH",
  "05": "UTTARAKHAND",
  "06": "HARYANA",
  "07": "DELHI",
  "08": "RAJASTHAN",
  "09": "UTTAR PRADESH",
  "10": "BIHAR",
  "11": "SIKKIM",
  "12": "ARUNACHAL PRADESH",
  "13": "NAGALAND",
  "14": "MANIPUR",
  "15": "MIZORAM",
  "16": "TRIPURA",
  "17": "MEGHALAYA",
  "18": "ASSAM",
  "19": "WEST BENGAL",
  "20": "JHARKHAND",
  "21": "ODISHA",
  "22": "CHHATTISGARH",
  "23": "MADHYA PRADESH",
  "24": "GUJARAT",
  "26": "DADRA AND NAGAR HAVELI AND DAMAN AND DIU",
  "27": "MAHARASHTRA",
  "29": "KARNATAKA",
  "30": "GOA",
  "31": "LAKSHADWEEP",
  "32": "KERALA",
  "33": "TAMIL NADU",
  "34": "PUDUCHERRY",
  "35": "ANDAMAN AND NICOBAR ISLANDS",
  "36": "TELANGANA",
  "37": "ANDHRA PRADESH",
  "38": "LADAKH",
};

function formatStateOfSupply(stateNameOrCode?: string | null, gstin?: string | null): string {
  if (gstin && gstin.trim().length >= 2) {
    const code = gstin.trim().slice(0, 2);
    if (GST_STATE_CODES[code]) {
      return `${GST_STATE_CODES[code]} (${code})`;
    }
  }
  if (!stateNameOrCode) return "—";
  const trimmed = stateNameOrCode.trim().toUpperCase();
  for (const [code, name] of Object.entries(GST_STATE_CODES)) {
    if (trimmed === name || trimmed.includes(name) || name.includes(trimmed)) {
      return `${name} (${code})`;
    }
  }
  return trimmed;
}

function extractPan(gstin?: string | null, fallbackPan?: string | null): string {
  if (fallbackPan && fallbackPan.trim()) return fallbackPan.trim().toUpperCase();
  if (gstin && gstin.trim().length === 15) {
    return gstin.trim().slice(2, 12).toUpperCase();
  }
  return "—";
}

function formatDocDate(d?: string | null): string {
  return d ? formatDateDMY(d) : "—";
}

function formatInr(val: number | string | undefined | null): string {
  return formatNumber(val, 2);
}

function amountToWords(num: number | string): string {
  const n = typeof num === "number" ? num : parseFloat(String(num).replace(/,/g, ""));
  if (isNaN(n) || n === 0) return "ZERO RUPEES ONLY";

  const ones = [
    "",
    "ONE",
    "TWO",
    "THREE",
    "FOUR",
    "FIVE",
    "SIX",
    "SEVEN",
    "EIGHT",
    "NINE",
    "TEN",
    "ELEVEN",
    "TWELVE",
    "THIRTEEN",
    "FOURTEEN",
    "FIFTEEN",
    "SIXTEEN",
    "SEVENTEEN",
    "EIGHTEEN",
    "NINETEEN",
  ];
  const tens = ["", "", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY"];

  function convertChunk(val: number): string {
    let out = "";
    if (val >= 100) {
      out += ones[Math.floor(val / 100)] + " HUNDRED ";
      val %= 100;
    }
    if (val > 0) {
      if (val < 20) {
        out += ones[val] + " ";
      } else {
        out += tens[Math.floor(val / 10)] + " ";
        if (val % 10 > 0) out += ones[val % 10] + " ";
      }
    }
    return out;
  }

  let whole = Math.floor(Math.abs(n));
  const paise = Math.round((Math.abs(n) - whole) * 100);

  let result = "";
  if (whole >= 10000000) {
    result += convertChunk(Math.floor(whole / 10000000)) + "CRORE ";
    whole %= 10000000;
  }
  if (whole >= 100000) {
    result += convertChunk(Math.floor(whole / 100000)) + "LAKH ";
    whole %= 100000;
  }
  if (whole >= 1000) {
    result += convertChunk(Math.floor(whole / 1000)) + "THOUSAND ";
    whole %= 1000;
  }
  if (whole > 0) {
    result += convertChunk(whole);
  }

  result = result.trim() + " RUPEES";
  if (paise > 0) {
    result += " AND " + convertChunk(paise).trim() + " PAISE";
  }
  return result + " ONLY";
}

export function TransportInvoicePrintModal({
  isOpen,
  onClose,
  invoice,
  linkedLr: propLinkedLr,
  companySettings: propCompany,
  branches: propBranches,
  bankAccounts: propBankAccounts,
  onEdit,
}: TransportInvoicePrintModalProps) {
  const [company, setCompany] = useState<any>(propCompany || null);
  const [branches, setBranches] = useState<any[]>(propBranches || []);
  const [bankAccounts, setBankAccounts] = useState<any[]>(propBankAccounts || []);
  const [resolvedLr, setResolvedLr] = useState<any>(propLinkedLr || invoice?.lr_details || invoice?.lr || null);
  const [selectedCopy, setSelectedCopy] = useState<string>("ORIGINAL FOR RECIPIENT");
  const [isDownloadingPdf, setIsDownloadingPdf] = useState(false);
  const printRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!isOpen) return;

    // Load company details if not provided
    if (!propCompany) {
      apiClient<any>("/api/v1/profile/company")
        .then((data) => setCompany(data))
        .catch(() => {});
    } else {
      setCompany(propCompany);
    }

    // Load branches if not provided
    if (!propBranches || propBranches.length === 0) {
      apiClient<any[]>("/api/v1/profile/branches")
        .then((data) => setBranches(Array.isArray(data) ? data : []))
        .catch(() => {});
    } else {
      setBranches(propBranches);
    }

    // Load bank accounts if not provided
    if (!propBankAccounts || propBankAccounts.length === 0) {
      apiClient<any[]>("/api/v1/accounts/bank-accounts")
        .then((data) => setBankAccounts(Array.isArray(data) ? data : []))
        .catch(() => {});
    } else {
      setBankAccounts(propBankAccounts);
    }

    // Resolve LR if not fully populated
    if (propLinkedLr) {
      setResolvedLr(propLinkedLr);
    } else if (invoice?.lr_details) {
      setResolvedLr(invoice.lr_details);
    } else if (invoice?.lr_id) {
      apiClient<any>(`/api/v1/transport/lrs/${invoice.lr_id}`)
        .then((data) => setResolvedLr(data))
        .catch(() => {
          if (invoice?.lr) setResolvedLr(invoice.lr);
        });
    } else if (invoice?.lr) {
      setResolvedLr(invoice.lr);
    }
  }, [isOpen, invoice, propCompany, propBranches, propBankAccounts, propLinkedLr]);

  if (!isOpen || !invoice) return null;

  const auth = getStoredAuth();
  const activeOffice = getActiveOffice();

  // 1. Resolve Company Details
  const companyName = company?.company_name?.trim() || auth?.tenantName || "PANTHER LOGISTICS";
  const companyLogoUrl = company?.logo_url || null;
  const companyFirstLetter = companyName.charAt(0).toUpperCase() || "P";

  // 2. Resolve Issuing Office / Branch
  const targetOfficeId = invoice.issuing_office_id || activeOffice?.id;
  const issuingBranch =
    branches.find((b) => b.id === targetOfficeId) ||
    branches.find((b) => b.is_head_office) ||
    branches[0] ||
    null;

  const issuingOfficeName =
    invoice.issuing_office_details?.name ||
    invoice.issuing_office_name ||
    issuingBranch?.name ||
    activeOffice?.name ||
    "HEAD OFFICE";

  const companyGstin =
    issuingBranch?.gstin?.trim() || company?.gstin?.trim() || invoice.issuing_office_details?.gstin || "—";
  const companyPan =
    company?.pan?.trim() ||
    issuingBranch?.pan?.trim() ||
    invoice.issuing_office_details?.pan ||
    extractPan(companyGstin);
  const companyMsme =
    company?.msme_registration_no?.trim() ||
    issuingBranch?.msme_registration_no?.trim() ||
    invoice.issuing_office_details?.msme_registration_no ||
    "—";

  // Company Address for Header
  const headOfficeAddress =
    company?.address?.trim() ||
    issuingBranch?.address?.trim() ||
    `${issuingBranch?.city || "Delhi"}, ${issuingBranch?.state || "Delhi"}`;
  const headOfficePhone = company?.phone?.trim() || issuingBranch?.phone?.trim() || "—";
  const headOfficeEmail = company?.email?.trim() || issuingBranch?.email?.trim() || "—";

  // 3. Resolve Client / Consignee Details
  const clientData = invoice.client_details || invoice.billing_client || resolvedLr?.billing_customer || null;
  const clientName =
    invoice.party_name ||
    clientData?.name ||
    clientData?.company_name ||
    resolvedLr?.consignee_name ||
    "Consignee Client";
  const clientTradeName =
    clientData?.company_name && clientData.company_name !== clientName ? clientData.company_name : null;
  const clientAddress =
    clientData?.address ||
    resolvedLr?.consignee?.address ||
    [clientData?.city, clientData?.state].filter(Boolean).join(", ") ||
    "—";
  const clientCity = clientData?.city || resolvedLr?.consignee?.city || resolvedLr?.destination_city || "";
  const clientState = clientData?.state || resolvedLr?.consignee?.state || invoice.place_of_supply || "";
  const clientGstin = invoice.party_gstin || clientData?.gstin || resolvedLr?.consignee?.gstin || "—";
  const clientPan = clientData?.pan || extractPan(clientGstin);

  // 4. Resolve Invoice Credentials
  const invoiceNo = invoice.voucher_number || "—";
  const invoiceDate = formatDocDate(invoice.voucher_date);
  const dueDate = invoice.due_date ? formatDocDate(invoice.due_date) : null;
  const creditDays = invoice.credit_period_days;
  const stateOfSupply = formatStateOfSupply(
    invoice.place_of_supply || clientState,
    clientGstin !== "—" ? clientGstin : null
  );
  const gstTreatment = (invoice.gst_treatment || "FCM").toUpperCase();
  const isRcm = gstTreatment === "RCM";
  const remarks = invoice.narration || resolvedLr?.remarks || resolvedLr?.particulars || "—";

  // 5. Consignment / LR Details
  const lrNumber = invoice.lr_number || resolvedLr?.lr_number || "—";
  const lrDate = formatDocDate(resolvedLr?.lr_date || resolvedLr?.dispatch_date || invoice.voucher_date);
  const vehicleNumber = resolvedLr?.vehicle_number || "—";
  const fromCity =
    resolvedLr?.from_city ||
    resolvedLr?.origin_location?.city ||
    resolvedLr?.origin_location?.name ||
    resolvedLr?.origin_city ||
    "—";
  const fromState = resolvedLr?.from_state || resolvedLr?.origin_location?.state || "";
  const toCity =
    resolvedLr?.to_city ||
    resolvedLr?.destination_city ||
    resolvedLr?.destination_location?.city ||
    resolvedLr?.destination_location?.name ||
    clientCity ||
    "—";
  const toState = resolvedLr?.to_state || resolvedLr?.destination_location?.state || clientState || "";

  // 6. Financials & Tax Calculations
  const taxableAmount = parseFloat(String(invoice.total_amount || 0));
  const taxAmount = parseFloat(String(invoice.tax_amount || 0));
  const netAmount = parseFloat(String(invoice.net_amount || taxableAmount + taxAmount));
  const paidAmount = parseFloat(String(invoice.paid_amount || 0));
  const balanceAmount = parseFloat(String(invoice.balance_amount ?? Math.max(0, netAmount - paidAmount)));
  const paymentStatus = (invoice.payment_status || "").toUpperCase();

  // Determine tax rates & custom print narration
  const rawTaxBreakup = invoice.tax_breakup;
  const taxBreakup =
    typeof rawTaxBreakup === "string"
      ? (() => {
          try {
            return JSON.parse(rawTaxBreakup) || {};
          } catch {
            return {};
          }
        })()
      : rawTaxBreakup || {};
  const customPrintNarration = String(taxBreakup.print_narration || "").trim();
  let cgstRate = taxBreakup.cgst_rate !== undefined ? Number(taxBreakup.cgst_rate) : 0;
  let sgstRate = taxBreakup.sgst_rate !== undefined ? Number(taxBreakup.sgst_rate) : 0;
  let igstRate = taxBreakup.igst_rate !== undefined ? Number(taxBreakup.igst_rate) : 0;
  let cgstAmount = taxBreakup.cgst_amount !== undefined ? Number(taxBreakup.cgst_amount) : 0;
  let sgstAmount = taxBreakup.sgst_amount !== undefined ? Number(taxBreakup.sgst_amount) : 0;
  let igstAmount = taxBreakup.igst_amount !== undefined ? Number(taxBreakup.igst_amount) : 0;

  if (taxAmount > 0 && cgstRate === 0 && sgstRate === 0 && igstRate === 0) {
    const calcRate = Math.round((taxAmount / (taxableAmount || 1)) * 100);
    // Check if intra-state or inter-state
    const isIntra =
      taxBreakup.is_intra_state ??
      (companyGstin.slice(0, 2) && clientGstin.slice(0, 2)
        ? companyGstin.slice(0, 2) === clientGstin.slice(0, 2)
        : false);
    if (isIntra) {
      cgstRate = calcRate / 2;
      sgstRate = calcRate / 2;
      cgstAmount = taxAmount / 2;
      sgstAmount = taxAmount / 2;
    } else {
      igstRate = calcRate;
      igstAmount = taxAmount;
    }
  }

  // 7. Bank Account Details
  const defaultBank =
    bankAccounts.find((b) => b.is_default) ||
    bankAccounts.find((b) => b.issuing_office_id === targetOfficeId) ||
    bankAccounts[0] ||
    null;

  const bankName =
    defaultBank?.custom_bank_name ||
    defaultBank?.bank_name ||
    issuingBranch?.bank_name ||
    company?.bank_name ||
    "";
  const bankBranch =
    defaultBank?.branch_name ||
    issuingBranch?.bank_branch ||
    company?.bank_branch ||
    "";
  const bankAccountNo =
    defaultBank?.account_number ||
    defaultBank?.account_number_masked ||
    issuingBranch?.bank_account_no ||
    company?.bank_account_no ||
    "—";
  const bankIfsc =
    defaultBank?.ifsc_code ||
    issuingBranch?.bank_ifsc ||
    company?.bank_ifsc ||
    "—";
  const bankSwift =
    issuingBranch?.swift_code ||
    company?.swift_code ||
    defaultBank?.micr_code ||
    "";

  // Jurisdiction city for Terms
  const jurisdictionCity =
    issuingBranch?.city ||
    company?.city ||
    (companyGstin.startsWith("07") ? "Delhi" : companyGstin.startsWith("27") ? "Mumbai" : "Head Office");

  // Items for line-item rendering
  const items = Array.isArray(invoice.items) && invoice.items.length > 0 ? invoice.items : null;
  const officeCode = issuingBranch?.code || activeOffice?.code || "";

  const handleDownloadPdf = async () => {
    setIsDownloadingPdf(true);
    const safeNo = String(invoiceNo || "invoice").replace(/[^a-zA-Z0-9_-]/g, "_");
    const ok = await downloadPrintDocumentPdf(
      printRef.current,
      `Transport_Tax_Invoice_${safeNo}.pdf`,
      { marginMm: 5 }
    );
    if (ok) toast.success(`Transport Invoice ${invoiceNo} PDF downloaded.`);
    setIsDownloadingPdf(false);
  };

  return (
    <PrintPreviewModalShell
      isOpen={isOpen}
      onClose={onClose}
      title="Transport Tax Invoice"
      docNumber={invoiceNo}
      officeBadge={
        officeCode ? (
          <span className="text-xs px-2 py-0.5 rounded bg-blue-100 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300 font-semibold border border-blue-200 dark:border-blue-800 hidden sm:inline-block">
            {officeCode} - {issuingOfficeName}
          </span>
        ) : undefined
      }
      copyOptions={[
        { id: "ORIGINAL FOR RECIPIENT", label: "Original" },
        { id: "DUPLICATE FOR TRANSPORTER", label: "Duplicate" },
        { id: "TRIPLICATE FOR CONSIGNOR", label: "Triplicate" },
      ]}
      selectedCopy={selectedCopy}
      onSelectCopy={setSelectedCopy}
      onPrint={() => window.print()}
      onDownloadPdf={handleDownloadPdf}
      isDownloadingPdf={isDownloadingPdf}
      onEdit={onEdit ? () => { onClose(); onEdit(invoice); } : undefined}
      editLabel="Edit Invoice"
      editTitle="Edit this transport invoice"
      issuingOfficeName={issuingOfficeName}
      portalClassName="transport-invoice-modal-portal z-[100]"
      backdropClassName="transport-invoice-backdrop"
      containerClassName="transport-invoice-container"
      extraStyles={
        <style jsx global>{`
        @media print {
          @page {
            size: A4 portrait;
            margin: 5mm;
          }
          html,
          body {
            margin: 0 !important;
            padding: 0 !important;
            height: auto !important;
            min-height: 0 !important;
            background: #ffffff !important;
            overflow: visible !important;
          }
          body > *:not(.transport-invoice-modal-portal) {
            display: none !important;
          }
          body * {
            visibility: hidden;
          }
          .transport-invoice-modal-portal,
          .transport-invoice-modal-portal * {
            visibility: visible;
          }
          .no-print,
          .no-print *,
          .transport-invoice-backdrop {
            display: none !important;
            visibility: hidden !important;
          }
          .transport-invoice-modal-portal {
            position: static !important;
            display: block !important;
            width: 100% !important;
            height: auto !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
            inset: auto !important;
            z-index: auto !important;
          }
          .transport-invoice-container {
            position: static !important;
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            height: auto !important;
            max-height: none !important;
            margin: 0 !important;
            padding: 0 !important;
            border: none !important;
            box-shadow: none !important;
            border-radius: 0 !important;
            overflow: visible !important;
            background: #ffffff !important;
          }
          #printable-tax-invoice {
            position: static !important;
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            margin: 0 auto !important;
            padding: 0 !important;
            border: none !important;
            box-shadow: none !important;
            break-inside: avoid !important;
            page-break-inside: avoid !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
          }
        }
      `}</style>
      }
    >
      {/* Printable Document Sheet (Single-Page A4 Layout) */}
      <div
        id="printable-tax-invoice"
        ref={printRef}
        className="printable-paper-sheet printable-document-sheet min-w-[680px] md:min-w-0 w-full max-w-[780px] mx-auto bg-white p-4 sm:p-5 border border-slate-300 shadow-sm print:min-w-0 print:shadow-none print:border-none print:p-0 text-slate-900 font-sans h-fit flex flex-col justify-between"
      >
        <div className="bg-transparent">
          {/* Header: Logo, Company Name, Contact, TAX INVOICE title */}
          <div className="flex items-start justify-between gap-3">
            {/* Left: Monogram / Logo + Company Info */}
            <div className="flex items-start gap-3">
              {companyLogoUrl ? (
                <img
                  src={companyLogoUrl}
                  alt={companyName}
                  className="h-14 w-auto max-w-[130px] object-contain rounded-lg border border-slate-200"
                />
              ) : (
                <div className="w-10 h-10 rounded-lg bg-[#1e40af] text-white flex items-center justify-center font-black text-xl shadow-xs shrink-0">
                  {companyFirstLetter}
                </div>
              )}
              <div>
                <h1 className="text-lg font-black uppercase text-slate-900 tracking-tight leading-tight">
                  {companyName}
                </h1>
                <p className="text-[11px] text-slate-600 mt-0.5 leading-snug">
                  Head Office: {headOfficeAddress}
                </p>
                <p className="text-[11px] text-slate-600 leading-snug">
                  Phone: {headOfficePhone} &nbsp;|&nbsp; Email: {headOfficeEmail}
                </p>
              </div>
            </div>

              {/* Right: TAX INVOICE + Copy Badge */}
              <div className="text-right shrink-0">
                <h2 className="text-xl font-black uppercase text-[#1d4ed8] tracking-tight leading-tight">
                  TAX INVOICE
                </h2>
                <div className="mt-1">
                  <span className="inline-block bg-blue-50 text-[#1d4ed8] text-[9.5px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-sm border border-blue-200">
                    {selectedCopy}
                  </span>
                </div>
              </div>
            </div>

            {/* Blue Divider Bar */}
            <div className="h-[2.5px] bg-[#1d4ed8] my-2" />

            {/* Row 1: Company Registration Details & Invoice Credentials (Two Columns) */}
            <div className="grid grid-cols-2 gap-2.5 text-[11px] mb-2">
              {/* Company Registration Details */}
              <div className="border border-slate-200 border-t-2 border-t-[#1e40af] rounded-xs p-2 bg-slate-50/40">
                <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-1">
                  COMPANY REGISTRATION DETAILS
                </span>
                <div className="space-y-0.5 text-slate-700 leading-snug">
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">GSTIN:</span>
                    <span className="font-mono font-bold text-slate-900">{companyGstin}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">PAN Number:</span>
                    <span className="font-mono font-bold text-slate-900">{companyPan}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">MSME Registration No:</span>
                    <span className="font-bold text-slate-900">{companyMsme}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">Issuing Office:</span>
                    <span className="font-bold uppercase text-slate-900">{issuingOfficeName}</span>
                  </div>
                </div>
              </div>

              {/* Invoice Credentials */}
              <div className="border border-slate-200 border-t-2 border-t-[#1e40af] rounded-xs p-2 bg-slate-50/40">
                <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-1">
                  INVOICE CREDENTIALS
                </span>
                <div className="space-y-0.5 text-slate-700 leading-snug">
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">Invoice No:</span>
                    <span className="font-mono font-bold text-[#1e40af]">{invoiceNo}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">Invoice Date:</span>
                    <span className="font-bold text-slate-900">{invoiceDate}</span>
                  </div>
                  {(dueDate || creditDays) && (
                    <div className="flex justify-between items-center">
                      <span className="text-slate-500">Due Date:</span>
                      <span className="font-bold text-slate-900">
                        {dueDate || "—"}{creditDays ? ` (${creditDays} Days)` : ""}
                      </span>
                    </div>
                  )}
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">State of Supply:</span>
                    <span className="font-bold text-slate-900">{stateOfSupply}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">GST / RCM:</span>
                    <span className="font-bold text-slate-900">
                      {gstTreatment} {isRcm ? "(Reverse Charge)" : ""}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Row 2: IRN & ACK Strip */}
            <div className="bg-[#f0f7ff] border border-blue-200 rounded-xs px-2 py-1.5 text-[11px] mb-2">
              <div className="flex items-center gap-2">
                <span className="font-bold text-[#1e40af] shrink-0">IRN:</span>
                <span className="font-mono text-[10px] text-slate-800 break-all select-all">
                  {invoice.irn || "—"}
                </span>
              </div>
              <div className="flex items-center gap-6 mt-0.5 text-[10.5px]">
                <div>
                  <span className="font-bold text-[#1e40af]">ACK No:</span>{" "}
                  <span className="font-mono text-slate-900">{invoice.ack_no || "—"}</span>
                </div>
                <div>
                  <span className="font-bold text-[#1e40af]">ACK Date:</span>{" "}
                  <span className="text-slate-900">{invoice.ack_date || "—"}</span>
                </div>
              </div>
            </div>

            {/* Row 3: Billed To / Consignee & Client Compliance Details */}
            <div className="grid grid-cols-2 gap-2.5 text-[11px] mb-2">
              {/* Billed To / Consignee */}
              <div className="border border-slate-200 border-t-2 border-t-[#1e40af] rounded-xs p-2 bg-white">
                <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-0.5">
                  BILLED TO / CONSIGNEE
                </span>
                <p className="font-black text-slate-900 text-xs uppercase leading-snug">
                  {clientName}
                </p>
                {clientTradeName && (
                  <p className="text-[10.5px] font-semibold text-slate-700 mt-0.5">
                    M/S: {clientTradeName}
                  </p>
                )}
                <p className="text-slate-600 mt-0.5 leading-snug text-[10.5px]">
                  {clientAddress}
                </p>
                {(clientCity || clientState) && (
                  <p className="text-slate-600 text-[10.5px] leading-snug">
                    {[clientCity, clientState].filter(Boolean).join(", ")}
                  </p>
                )}
              </div>

              {/* Client Compliance Details */}
              <div className="border border-slate-200 border-t-2 border-t-[#1e40af] rounded-xs p-2 bg-white flex flex-col justify-between">
                <div>
                  <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-1">
                    CLIENT COMPLIANCE DETAILS
                  </span>
                  <div className="space-y-0.5 text-slate-700">
                    <div className="flex items-center gap-2">
                      <span className="text-slate-500 w-24 shrink-0">Client GSTIN:</span>
                      <span className="font-mono font-bold text-slate-900">{clientGstin}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-slate-500 w-24 shrink-0">Client PAN:</span>
                      <span className="font-mono font-bold text-slate-900">{clientPan}</span>
                    </div>
                  </div>
                </div>
                <div className="mt-1.5 pt-1.5 border-t border-slate-100 flex items-start gap-2">
                  <span className="text-slate-500 shrink-0">Remarks:</span>
                  <span className="font-medium text-slate-800 text-[10.5px] leading-snug">
                    {remarks}
                  </span>
                </div>
              </div>
            </div>

            {/* Row 3b: Linked Consignment Operational Strip */}
            {resolvedLr && (
              <div className="grid grid-cols-2 sm:grid-cols-4 print:grid-cols-4 gap-2 border border-slate-200 bg-slate-50/60 rounded-xs px-2 py-1.5 text-[10px] mb-2">
                <div>
                  <span className="text-slate-500 block text-[8.5px] font-bold uppercase">Consignor</span>
                  <span className="font-semibold text-slate-900">{resolvedLr.consigner_name || "—"}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[8.5px] font-bold uppercase">Job / E-Way Bill</span>
                  <span className="font-mono font-semibold text-slate-900">
                    {[resolvedLr.job_number, resolvedLr.eway_bill_number ? `EWB: ${resolvedLr.eway_bill_number}` : null]
                      .filter(Boolean)
                      .join(" · ") || "—"}
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[8.5px] font-bold uppercase">Packages &amp; Weight</span>
                  <span className="font-mono font-semibold text-slate-900">
                    {resolvedLr.package_count ?? 0} Pkgs · {Number(resolvedLr.chargeable_weight_mt || resolvedLr.actual_weight_mt || 0).toFixed(3)} MT
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[8.5px] font-bold uppercase">Driver / Load Type</span>
                  <span className="font-semibold text-slate-900">
                    {[resolvedLr.load_type_name || resolvedLr.load_type, resolvedLr.driver_name].filter(Boolean).join(" · ") || "—"}
                  </span>
                </div>
              </div>
            )}

            {/* Consignments Line Items Table */}
            <div className="border border-slate-300 rounded-xs overflow-hidden mb-2 bg-white">
              <table className="w-full border-collapse text-[11px]">
                <thead>
                  <tr className="bg-[#0f172a] text-white text-[9.5px] font-bold uppercase tracking-wider">
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-center w-9">S.NO</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-left w-28">GR/LR NO. & DATE</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-left w-[88px]">VEHICLE NO.</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-left w-[88px]">FROM</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-left w-[88px]">TO</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-left">NARRATION</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-center w-14">SAC</th>
                    <th className="py-1.5 px-1.5 border-r border-slate-700 text-right w-[88px]">TAXABLE (₹)</th>
                    <th className="py-1.5 px-1.5 text-right w-[88px]">TOTAL (₹)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {items && items.length > 0 ? (
                    items.map((itm: any, idx: number) => {
                      const itmTax = parseFloat(String(itm.tax_amount || 0));
                      const rawTaxable = itm.taxable_amount ?? itm.amount;
                      const itmTaxable =
                        rawTaxable !== undefined && rawTaxable !== null && rawTaxable !== ""
                          ? parseFloat(String(rawTaxable))
                          : itm.total_amount !== undefined && itm.total_amount !== null && itm.total_amount !== ""
                          ? parseFloat(String(itm.total_amount))
                          : itm.rate && itm.quantity
                          ? parseFloat(String(itm.rate)) * parseFloat(String(itm.quantity))
                          : taxableAmount || 0;
                      const itmTotal = parseFloat(
                        String(
                          itm.net_amount ??
                            (itm.total_amount !== undefined &&
                            itm.tax_amount !== undefined &&
                            Number(itm.total_amount) > Number(itmTaxable)
                              ? itm.total_amount
                              : itmTaxable + itmTax)
                        )
                      );
                      return (
                        <tr key={idx} className="hover:bg-slate-50/50">
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-center font-mono">{idx + 1}</td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-left">
                            <span className="font-mono font-bold block">{lrNumber}</span>
                            <span className="text-[9.5px] text-slate-500">Date: {lrDate}</span>
                          </td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 font-mono font-bold text-left">
                            {vehicleNumber}
                          </td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-left">
                            <span>{fromCity}</span>
                            {fromState && (
                              <span className="block text-[9.5px] text-slate-500">({fromState})</span>
                            )}
                          </td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-left">
                            <span>{toCity}</span>
                            {toState && (
                              <span className="block text-[9.5px] text-slate-500">({toState})</span>
                            )}
                          </td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-left uppercase text-[10.5px] font-medium">
                            {idx === 0 && customPrintNarration
                              ? customPrintNarration
                              : itm.charge_head_name || itm.description || itm.narration || "FREIGHT CHARGES"}
                          </td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-center font-mono">
                            {itm.hsn_sac || "996511"}
                          </td>
                          <td className="py-1.5 px-1.5 border-r border-slate-200 text-right font-mono font-semibold">
                            {formatInr(itmTaxable)}
                          </td>
                          <td className="py-1.5 px-1.5 text-right font-mono font-bold text-slate-900">
                            {formatInr(itmTotal)}
                          </td>
                        </tr>
                      );
                    })
                  ) : (
                    <tr>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-center font-mono">1</td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-left">
                        <span className="font-mono font-bold block">{lrNumber}</span>
                        <span className="text-[9.5px] text-slate-500">Date: {lrDate}</span>
                      </td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 font-mono font-bold text-left">
                        {vehicleNumber}
                      </td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-left">
                        <span>{fromCity}</span>
                        {fromState && (
                          <span className="block text-[9.5px] text-slate-500">({fromState})</span>
                        )}
                      </td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-left">
                        <span>{toCity}</span>
                        {toState && (
                          <span className="block text-[9.5px] text-slate-500">({toState})</span>
                        )}
                      </td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-left uppercase text-[10.5px] font-medium">
                        {customPrintNarration || resolvedLr?.particulars || invoice.narration || "FREIGHT CHARGES"}
                      </td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-center font-mono">996511</td>
                      <td className="py-1.5 px-1.5 border-r border-slate-200 text-right font-mono font-semibold">
                        {formatInr(taxableAmount)}
                      </td>
                      <td className="py-1.5 px-1.5 text-right font-mono font-bold text-slate-900">
                        {formatInr(netAmount)}
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            {/* Middle Section: Amount in Words + Tax Breakdown (Left) & Financial Summary Box (Right) */}
            <div className="grid grid-cols-12 gap-2.5 text-[11px] mb-2">
              {/* Left Column (Span 7) */}
              <div className="col-span-7 space-y-2">
                {/* Amount Chargeable In Words Box */}
                <div className="bg-[#f0f7ff] border border-blue-200 rounded-xs px-2 py-1.5">
                  <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-0.5">
                    AMOUNT CHARGEABLE IN WORDS
                  </span>
                  <p className="font-bold text-slate-900 uppercase text-[10.5px] leading-snug">
                    {amountToWords(netAmount)}
                  </p>
                </div>

                {/* Tax Breakdown Table */}
                <div className="border border-slate-300 rounded-xs overflow-hidden bg-white">
                  <table className="w-full border-collapse text-[10.5px]">
                    <thead>
                      <tr className="bg-slate-100 border-b border-slate-300 text-slate-800 font-bold uppercase text-[9.5px]">
                        <th className="p-1 border-r border-slate-300 text-center">SAC</th>
                        <th className="p-1 border-r border-slate-300 text-right">Taxable Value</th>
                        <th className="p-1 border-r border-slate-300 text-right">
                          CGST ({cgstRate}%)
                        </th>
                        <th className="p-1 border-r border-slate-300 text-right">
                          SGST ({sgstRate}%)
                        </th>
                        <th className="p-1 border-r border-slate-300 text-right">
                          IGST ({igstRate}%)
                        </th>
                        <th className="p-1 text-right">Total Tax</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr className="border-b border-slate-300 bg-white">
                        <td className="p-1 border-r border-slate-200 text-center font-mono text-slate-900">996511</td>
                        <td className="p-1 border-r border-slate-200 text-right font-mono text-slate-900">
                          {formatInr(taxableAmount)}
                        </td>
                        <td className="p-1 border-r border-slate-200 text-right font-mono text-slate-900">
                          {formatInr(cgstAmount)}
                        </td>
                        <td className="p-1 border-r border-slate-200 text-right font-mono text-slate-900">
                          {formatInr(sgstAmount)}
                        </td>
                        <td className="p-1 border-r border-slate-200 text-right font-mono text-slate-900">
                          {formatInr(igstAmount)}
                        </td>
                        <td className="p-1 text-right font-mono font-bold text-slate-900">
                          {formatInr(taxAmount)}
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Right Column (Span 5): Financial Totals Box */}
              <div className="col-span-5 border border-slate-300 rounded-xs overflow-hidden flex flex-col justify-between bg-white">
                <div className="p-2 space-y-0.5 text-[11px]">
                  {Number(taxBreakup.discount_amount || 0) > 0 && (
                    <div className="flex justify-between items-center text-rose-700">
                      <span>Discount Allowed:</span>
                      <span className="font-mono font-semibold">- ₹ {formatInr(taxBreakup.discount_amount)}</span>
                    </div>
                  )}
                  <div className="flex justify-between items-center text-slate-700">
                    <span>Sub Total (Taxable):</span>
                    <span className="font-mono font-semibold">₹ {formatInr(taxableAmount)}</span>
                  </div>
                  <div className="flex justify-between items-center text-slate-700">
                    <span>Add CGST:</span>
                    <span className="font-mono font-semibold">₹ {formatInr(cgstAmount)}</span>
                  </div>
                  <div className="flex justify-between items-center text-slate-700">
                    <span>Add SGST:</span>
                    <span className="font-mono font-semibold">₹ {formatInr(sgstAmount)}</span>
                  </div>
                  <div className="flex justify-between items-center text-slate-700">
                    <span>Add IGST ({igstRate}%):</span>
                    <span className="font-mono font-semibold">₹ {formatInr(igstAmount)}</span>
                  </div>
                  <div className="flex justify-between items-center text-slate-900 pt-1 border-t border-slate-200 font-bold">
                    <span>Total Tax Amount:</span>
                    <span className="font-mono">₹ {formatInr(taxAmount)}</span>
                  </div>
                  {paidAmount > 0 && (
                    <>
                      <div className="flex justify-between items-center text-emerald-700 pt-0.5 border-t border-slate-200">
                        <span>Paid / Received ({paymentStatus || "PARTIAL"}):</span>
                        <span className="font-mono font-semibold">- ₹ {formatInr(paidAmount)}</span>
                      </div>
                      <div className="flex justify-between items-center text-slate-900 font-bold">
                        <span>Balance Due:</span>
                        <span className="font-mono">₹ {formatInr(balanceAmount)}</span>
                      </div>
                    </>
                  )}
                </div>

                {/* Grand Total Bar */}
                <div className="bg-[#1e3a8a] text-white px-2.5 py-1.5 flex justify-between items-center font-bold text-xs tracking-wide">
                  <span className="uppercase">Grand Total (INR):</span>
                  <span className="font-mono text-sm">₹ {formatInr(netAmount)}</span>
                </div>
              </div>
            </div>

            {/* Bottom Section: Bank & Terms (Left) + Authorized Signatory Block (Right) */}
            <div className="grid grid-cols-12 gap-2.5 text-[11px]">
              {/* Left Column (Span 7): Bank Account Details & Terms */}
              <div className="col-span-7 space-y-2">
                {/* Bank Account Details */}
                <div className="border border-slate-200 border-t-2 border-t-[#1e40af] rounded-xs p-2 bg-slate-50/40">
                  <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-0.5">
                    BANK ACCOUNT DETAILS
                  </span>
                  <div className="space-y-0.5 text-slate-700 text-[10.5px] leading-snug">
                    <div className="flex justify-between">
                      <span className="text-slate-500">Account Name:</span>
                      <span className="font-bold text-slate-900 uppercase">{companyName}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-500">Bank & Branch:</span>
                      <span className="font-bold text-slate-900">
                        {bankName || "—"}
                        {bankBranch ? `, ${bankBranch}` : ""}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-500">Account No:</span>
                      <span className="font-mono font-bold text-slate-900">{bankAccountNo}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-500">IFSC Code:</span>
                      <span className="font-mono font-bold text-slate-900">{bankIfsc}</span>
                    </div>
                    {bankSwift && (
                      <div className="flex justify-between">
                        <span className="text-slate-500">Swift Code:</span>
                        <span className="font-mono font-bold text-slate-900">{bankSwift}</span>
                      </div>
                    )}
                  </div>
                </div>

                {/* Terms & Conditions */}
                <div className="bg-transparent">
                  <span className="text-[9.5px] font-bold uppercase tracking-wider text-[#1e40af] block mb-0.5">
                    TERMS & CONDITIONS
                  </span>
                  <ol className="list-decimal list-inside space-y-0.5 text-[9.5px] text-slate-600 leading-snug">
                    <li>Any discrepancies in the bill must be reported within 10 days from the bill date.</li>
                    <li>
                      Interest @ 24% per annum will be charged if payment is not settled within 7 days of
                      presentation.
                    </li>
                    <li>
                      Party paying freight is liable to comply with GST regulations / RCM provisions as
                      applicable.
                    </li>
                    <li>All legal disputes are subject to {jurisdictionCity} jurisdiction only.</li>
                    {companyMsme && companyMsme !== "—" && (
                      <li>Registered MSME Unit (Registration No: {companyMsme}).</li>
                    )}
                  </ol>
                </div>
              </div>

              {/* Right Column (Span 5): Authorized Signatory */}
              <div className="col-span-5 border border-slate-200 rounded-xs p-2.5 flex flex-col justify-between bg-white text-right">
                <div>
                  <p className="text-[11px] font-bold uppercase text-slate-900">
                    For {companyName}
                  </p>
                </div>

                {/* Signature Box */}
                {company?.signature_url ? (
                  <div className="my-1.5 flex flex-col items-end justify-center min-h-[48px]">
                    <img
                      src={company.signature_url}
                      alt="Signature"
                      crossOrigin="anonymous"
                      className="h-12 max-h-14 max-w-[200px] object-contain mr-1"
                    />
                  </div>
                ) : (
                  <div className="my-2 flex flex-col items-end">
                    <div className="border border-dashed border-slate-300 rounded px-3 py-2 text-center text-slate-400 text-[10px] w-44">
                      Authorized Signatory / Seal
                    </div>
                  </div>
                )}

                {/* Signatory Footer */}
                <div className="pt-1.5 border-t border-slate-200">
                  <p className="font-bold text-[11px] text-slate-900">
                    {company?.signing_authority_name || "Authorized Signatory"}
                  </p>
                  <p className="text-[9.5px] text-slate-500 italic mt-0.5">
                    This is a computer-generated invoice, no physical signature required.
                  </p>
                </div>
              </div>
            </div>
            </div>

            {/* Bottom Footer Line */}
            <div className="border-t border-slate-200 mt-2.5 pt-1.5 flex justify-between items-center text-[9.5px] text-slate-500">
              <span>
                {companyName} — TAX INVOICE {invoiceNo}
              </span>
              <span>Page 1 of 1</span>
            </div>
      </div>
    </PrintPreviewModalShell>
  );
}

