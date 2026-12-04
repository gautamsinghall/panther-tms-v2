"use client";

import React, { useState, useEffect, useRef } from "react";
import { createPortal } from "react-dom";
import {
  Printer,
  X,
  Building2,
  Edit3,
  Download,
  Loader2,
  Truck,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice, getStoredAuth } from "@/lib/auth";
import { formatDate } from "@/lib/utils";
import { toast } from "@/lib/toast";
import { numberToIndianWords } from "@/types/fleet-trip";

export interface CompanySettingData {
  company_name?: string | null;
  logo_url?: string | null;
  signature_url?: string | null;
  signing_authority_name?: string | null;
  signing_authority_designation?: string | null;
  address?: string | null;
  city?: string | null;
  state?: string | null;
  pincode?: string | null;
  phone?: string | null;
  email?: string | null;
  gstin?: string | null;
  pan?: string | null;
  issuing_office?: string | null;
}

export interface BranchData {
  id: number;
  name: string;
  code: string;
  address?: string | null;
  city?: string | null;
  state?: string | null;
  pincode?: string | null;
  phone?: string | null;
  email?: string | null;
  gstin?: string | null;
  pan?: string | null;
  is_head_office?: boolean;
}

export interface TripPrintMetaItem {
  label: string;
  value: React.ReactNode;
  mono?: boolean;
}

export interface TripPrintFieldItem {
  label: string;
  value: React.ReactNode;
  mono?: boolean;
}

export interface TripPrintTotalRow {
  label: string;
  amount: string;
  emphasis?: "normal" | "muted" | "positive" | "negative" | "highlight";
}

export interface TripPrintShellProps {
  isOpen: boolean;
  onClose: () => void;
  onEdit?: () => void;
  topBarTitle: string;
  docNumber: string;
  docDate?: string | null;
  bannerTitle: string;
  bannerSubtitle: string;
  copyTag?: string;
  pdfFileName: string;
  issuingOfficeId?: number | null;
  issuingOfficeName?: string | null;
  isVoid?: boolean;
  statusBadge?: React.ReactNode;
  metaItems: TripPrintMetaItem[];
  thirdPartySignLabel?: string;
  thirdPartySignSub?: string;
  children: React.ReactNode;
}

export function extractPan(gstin?: string | null, fallbackPan?: string | null): string {
  if (fallbackPan && fallbackPan.trim().length >= 10) return fallbackPan.trim().toUpperCase();
  if (gstin && gstin.trim().length >= 12) return gstin.trim().substring(2, 12).toUpperCase();
  return "-";
}

/** Filters out empty/null/undefined entries and renders a 2-column Details + Financial Summary block. */
export function TripPrintSummarySplit({
  detailsTitle,
  fields,
  totalsTitle,
  totals,
  footerNote,
}: {
  detailsTitle: string;
  fields: Array<TripPrintFieldItem | null | undefined | false>;
  totalsTitle: string;
  totals: Array<TripPrintTotalRow | null | undefined | false>;
  footerNote?: string | null;
}) {
  const activeFields = fields.filter(Boolean) as TripPrintFieldItem[];
  const activeTotals = totals.filter(Boolean) as TripPrintTotalRow[];

  return (
    <div className="grid grid-cols-1 md:grid-cols-12 border-b border-slate-300">
      {/* Left 7 cols: Dynamic Details */}
      <div className="md:col-span-7 p-4 md:border-r border-b md:border-b-0 border-slate-300 bg-white">
        <p className="text-[9px] font-black uppercase tracking-widest text-slate-500 mb-2">
          {detailsTitle}
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-5 gap-y-1.5 text-[11px]">
          {activeFields.map((item) => (
            <div
              key={item.label}
              className="flex items-baseline justify-between gap-2 border-b border-slate-100 pb-1"
            >
              <span className="text-slate-500 font-semibold shrink-0">{item.label}</span>
              <span
                className={`text-right text-slate-900 font-bold break-words ${
                  item.mono ? "font-mono" : ""
                }`}
              >
                {item.value}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Right 5 cols: Financial Totals */}
      <div className="md:col-span-5 p-4 bg-slate-50/70 flex flex-col justify-between">
        <div>
          <p className="text-[9px] font-black uppercase tracking-widest text-slate-500 mb-2">
            {totalsTitle}
          </p>
          <div className="space-y-1.5 text-[11px]">
            {activeTotals.map((row) => {
              if (row.emphasis === "highlight") {
                return (
                  <div
                    key={row.label}
                    className="flex items-center justify-between pt-2 mt-2 border-t-2 border-slate-900 text-xs font-black text-slate-950"
                  >
                    <span className="uppercase tracking-wide">{row.label}</span>
                    <span className="font-mono text-sm tabular-nums">{row.amount}</span>
                  </div>
                );
              }
              const valTone =
                row.emphasis === "positive"
                  ? "text-emerald-700"
                  : row.emphasis === "negative"
                    ? "text-rose-700"
                    : row.emphasis === "muted"
                      ? "text-slate-600"
                      : "text-slate-900";
              return (
                <div key={row.label} className="flex items-center justify-between gap-2">
                  <span className="text-slate-600 font-semibold">{row.label}</span>
                  <span className={`font-mono font-bold tabular-nums ${valTone}`}>
                    {row.amount}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
        {footerNote ? (
          <p className="mt-3 pt-2 border-t border-slate-200 text-[10px] font-semibold text-slate-500">
            {footerNote}
          </p>
        ) : null}
      </div>
    </div>
  );
}

export function TripPrintWordsBanner({
  label = "Amount in Words",
  amount,
}: {
  label?: string;
  amount: number | string;
}) {
  return (
    <div className="px-4 py-2 bg-slate-100 border-b border-slate-300 flex flex-wrap items-center justify-between gap-2 text-[11px]">
      <span className="font-black uppercase tracking-wider text-slate-600">{label}:</span>
      <span className="font-bold text-slate-900 uppercase tracking-tight">
        {numberToIndianWords(Math.abs(Number(amount) || 0))}
      </span>
    </div>
  );
}

export function TripPrintRemarksBox({
  remarks,
  isVoid,
  voidMessage,
}: {
  remarks?: string | null;
  isVoid?: boolean;
  voidMessage?: string;
}) {
  if (!remarks && !isVoid) return null;
  return (
    <div className="p-4 border-t border-slate-300 space-y-2">
      {isVoid && voidMessage ? (
        <div className="px-3 py-2 rounded border border-rose-300 bg-rose-50 text-[11px] font-bold text-rose-800 uppercase tracking-wide">
          {voidMessage}
        </div>
      ) : null}
      {remarks ? (
        <div className="text-[11px] leading-relaxed text-slate-700">
          <span className="font-black uppercase tracking-wider text-slate-500 mr-2">
            Remarks / Narration:
          </span>
          <span className="font-medium text-slate-900">{remarks}</span>
        </div>
      ) : null}
    </div>
  );
}

export function TripPrintShell({
  isOpen,
  onClose,
  onEdit,
  topBarTitle,
  docNumber,
  docDate,
  bannerTitle,
  bannerSubtitle,
  copyTag = "ORIGINAL FOR RECORD",
  pdfFileName,
  issuingOfficeId,
  issuingOfficeName,
  isVoid = false,
  statusBadge,
  metaItems,
  thirdPartySignLabel = "Driver / Receiver Signature",
  thirdPartySignSub = "Sign & Verified",
  children,
}: TripPrintShellProps) {
  const [company, setCompany] = useState<CompanySettingData | null>(null);
  const [branches, setBranches] = useState<BranchData[]>([]);
  const [isDownloading, setIsDownloading] = useState(false);
  const [logoFailed, setLogoFailed] = useState(false);
  const [sigFailed, setSigFailed] = useState(false);
  const printRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!isOpen) return;
    setLogoFailed(false);
    setSigFailed(false);

    const handleEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handleEsc);

    Promise.allSettled([
      apiClient<CompanySettingData>("/api/v1/profile/company"),
      apiClient<BranchData[]>("/api/v1/profile/branches"),
    ]).then(([compRes, branchRes]) => {
      if (compRes.status === "fulfilled" && compRes.value) setCompany(compRes.value);
      if (branchRes.status === "fulfilled" && Array.isArray(branchRes.value)) {
        setBranches(branchRes.value);
      }
    });

    if (printRef.current) {
      printRef.current.scrollTop = 0;
    }

    return () => window.removeEventListener("keydown", handleEsc);
  }, [isOpen, onClose]);

  if (!isOpen || typeof document === "undefined") return null;

  const activeOffice = getActiveOffice();
  const storedAuth = getStoredAuth();

  const issuingBranch =
    (issuingOfficeId ? branches.find((b) => b.id === issuingOfficeId) : undefined) ||
    (issuingOfficeName
      ? branches.find((b) => b.name.toLowerCase() === issuingOfficeName.toLowerCase())
      : undefined) ||
    (activeOffice ? branches.find((b) => b.id === activeOffice.id) : undefined) ||
    branches.find((b) => b.is_head_office) ||
    branches[0];

  const companyName =
    company?.company_name ||
    storedAuth?.tenantName ||
    "PANTHER LOGISTICS & TRANSPORT";
  const officeName =
    issuingBranch?.name ||
    issuingOfficeName ||
    activeOffice?.name ||
    company?.issuing_office ||
    "Head Office";
  const officeCode = issuingBranch?.code || activeOffice?.code || "";
  const officeAddress =
    issuingBranch?.address || company?.address || "Corporate Logistics Hub";
  const officeCity = issuingBranch?.city || company?.city || "Mumbai";
  const officeState = issuingBranch?.state || company?.state || "Maharashtra";
  const officePincode = issuingBranch?.pincode || company?.pincode || "";
  const officePhone = issuingBranch?.phone || company?.phone || "-";
  const officeEmail = issuingBranch?.email || company?.email || "-";
  const officeGstin = issuingBranch?.gstin || company?.gstin || "-";
  const officePan = extractPan(officeGstin, issuingBranch?.pan || company?.pan);
  const logoSrc = !logoFailed && company?.logo_url ? company.logo_url : "/panther-logo-transparent.png";

  const handlePrint = () => {
    window.print();
  };

  const handleDownloadPdf = async () => {
    const element = document.getElementById("trip-printable-document");
    if (!element) {
      toast.error("Document preview not ready for PDF export");
      return;
    }

    try {
      setIsDownloading(true);
      const [{ default: html2canvas }, { jsPDF }] = await Promise.all([
        import("html2canvas"),
        import("jspdf"),
      ]);

      const canvas = await html2canvas(element, {
        scale: 2.5,
        useCORS: true,
        allowTaint: true,
        backgroundColor: "#ffffff",
        logging: false,
      });

      const imgData = canvas.toDataURL("image/jpeg", 0.96);
      const pdf = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
      const pdfWidth = pdf.internal.pageSize.getWidth();
      const pdfHeight = pdf.internal.pageSize.getHeight();
      const imgWidth = pdfWidth;
      const imgHeight = (canvas.height * imgWidth) / canvas.width;
      let heightLeft = imgHeight;
      let position = 0;

      pdf.addImage(imgData, "JPEG", 0, position, imgWidth, imgHeight);
      heightLeft -= pdfHeight;
      while (heightLeft > 2) {
        position = heightLeft - imgHeight;
        pdf.addPage();
        pdf.addImage(imgData, "JPEG", 0, position, imgWidth, imgHeight);
        heightLeft -= pdfHeight;
      }

      pdf.save(pdfFileName);
    } catch (err) {
      console.error("Failed to generate Trip PDF:", err);
      toast.error("PDF generation failed. Use Print -> Save as PDF as fallback.");
    } finally {
      setIsDownloading(false);
    }
  };

  const formattedDate = docDate ? formatDate(docDate) : "-";

  const modalContent = (
    <div
      className="trip-print-modal-portal fixed inset-0 z-50 flex flex-col bg-slate-950/75 backdrop-blur-sm overflow-y-auto"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      ref={printRef}
    >
      <style>{`
        @media print {
          @page { size: A4 portrait; margin: 6mm; }
          html, body {
            background: #ffffff !important;
            color: #000000 !important;
            margin: 0 !important;
            padding: 0 !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
          }
          body > *:not(.trip-print-modal-portal) {
            display: none !important;
          }
          .trip-print-modal-portal {
            position: static !important;
            inset: auto !important;
            width: 100% !important;
            height: auto !important;
            overflow: visible !important;
            background: #ffffff !important;
            padding: 0 !important;
            margin: 0 !important;
            display: block !important;
          }
          .no-print {
            display: none !important;
          }
          #trip-print-wrapper {
            max-width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            background: #ffffff !important;
            box-shadow: none !important;
          }
          #trip-printable-document {
            width: 100% !important;
            max-width: 100% !important;
            border: 1.5px solid #0f172a !important;
            box-shadow: none !important;
          }
        }
      `}</style>

      {/* Top Sticky Control Bar */}
      <div className="no-print sticky top-0 z-20 flex flex-wrap items-center justify-between gap-3 bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 px-4 sm:px-6 py-3 shadow-sm">
        <div className="flex items-center gap-3 min-w-0">
          <div className="h-9 w-9 rounded-lg bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 flex items-center justify-center shrink-0">
            <Truck className="h-4.5 w-4.5 text-indigo-600 dark:text-indigo-400" />
          </div>
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-sm font-bold text-slate-900 dark:text-white truncate">
                {topBarTitle}
              </span>
              <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
                {docNumber}
              </span>
              {statusBadge}
            </div>
            <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              <span>{formattedDate}</span>
              <span>•</span>
              <span className="inline-flex items-center gap-1 font-medium text-slate-600 dark:text-slate-300">
                <Building2 className="h-3 w-3" />
                {officeCode ? `${officeCode} - ${officeName}` : officeName}
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {onEdit ? (
            <Button variant="outline" size="sm" onClick={onEdit} className="gap-1.5">
              <Edit3 className="h-3.5 w-3.5" />
              Edit
            </Button>
          ) : null}
          <Button variant="outline" size="sm" onClick={handlePrint} className="gap-1.5">
            <Printer className="h-3.5 w-3.5" />
            Print
          </Button>
          <Button
            size="sm"
            onClick={handleDownloadPdf}
            disabled={isDownloading}
            className="gap-1.5 bg-indigo-600 hover:bg-indigo-700 text-white"
          >
            {isDownloading ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <Download className="h-3.5 w-3.5" />
            )}
            {isDownloading ? "Exporting..." : "Download PDF"}
          </Button>
          <button
            type="button"
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            title="Close (Esc)"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Printable A4 Sheet Wrapper */}
      <div
        id="trip-print-wrapper"
        className="flex-1 w-full max-w-[920px] mx-auto my-4 sm:my-6 px-3 sm:px-6 pb-8"
        onClick={(e) => e.stopPropagation()}
      >
        <div
          id="trip-printable-document"
          className="bg-white text-slate-900 border-[1.5px] border-slate-900 shadow-2xl overflow-hidden"
        >
          {/* 1. Global 3-Column Company & Branch Letterhead */}
          <div className="grid grid-cols-1 sm:grid-cols-12 border-b-[1.5px] border-slate-900 bg-white">
            {/* Logo */}
            <div className="sm:col-span-3 p-3.5 flex items-center justify-center sm:border-r border-b sm:border-b-0 border-slate-300 bg-white">
              <img
                src={logoSrc}
                alt={companyName}
                crossOrigin="anonymous"
                onError={() => setLogoFailed(true)}
                className="max-h-16 max-w-[140px] object-contain"
              />
            </div>

            {/* Company & Issuing Branch Details */}
            <div className="sm:col-span-6 p-3.5 text-center flex flex-col justify-center sm:border-r border-b sm:border-b-0 border-slate-300">
              <h1 className="text-base sm:text-lg font-black uppercase tracking-wide text-slate-950 leading-tight">
                {companyName}
              </h1>
              <p className="text-[10.5px] text-slate-600 font-medium mt-1 leading-snug">
                {officeAddress}
                {officeCity ? `, ${officeCity}` : ""}
                {officeState ? `, ${officeState}` : ""}
                {officePincode ? ` - ${officePincode}` : ""}
              </p>
              <p className="text-[10px] text-slate-600 font-medium mt-0.5">
                Ph: <span className="font-mono font-semibold text-slate-800">{officePhone}</span>
                {" | "}
                Email: <span className="font-semibold text-slate-800">{officeEmail}</span>
              </p>
              <div className="mt-1.5 inline-flex items-center justify-center">
                <span className="text-[9.5px] font-black uppercase tracking-wider px-2.5 py-0.5 rounded bg-slate-100 border border-slate-300 text-slate-800">
                  BRANCH: {officeCode ? `${officeCode} - ${officeName}` : officeName}
                </span>
              </div>
            </div>

            {/* Copy Tag & Tax Jurisdiction */}
            <div className="sm:col-span-3 p-3.5 flex flex-col justify-between bg-slate-50/70 text-[10px]">
              <div className="text-center border border-slate-900 bg-white px-2 py-1 font-black uppercase tracking-wider text-slate-950 text-[9px]">
                {copyTag}
              </div>
              <div className="space-y-1 mt-2">
                <div className="flex justify-between gap-1">
                  <span className="font-bold text-slate-500">GSTIN:</span>
                  <span className="font-mono font-bold text-slate-900">{officeGstin}</span>
                </div>
                <div className="flex justify-between gap-1">
                  <span className="font-bold text-slate-500">PAN:</span>
                  <span className="font-mono font-bold text-slate-900">{officePan}</span>
                </div>
                <div className="pt-1 border-t border-slate-200 text-[9px] text-slate-500 font-semibold text-center">
                  Subject to {officeCity} Jurisdiction
                </div>
              </div>
            </div>
          </div>

          {/* 2. Dark Banner */}
          <div className="bg-slate-900 text-white px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-900">
            <div>
              <h2 className="text-sm sm:text-base font-black uppercase tracking-widest">
                {bannerTitle}
              </h2>
              <p className="text-[10px] text-slate-300 font-medium">{bannerSubtitle}</p>
            </div>
            <div className="text-right">
              <div className="font-mono text-sm font-black tracking-wide text-white">
                {docNumber}
              </div>
              <div className="text-[10px] text-slate-300 font-semibold">
                Date: {formattedDate}
                {isVoid ? (
                  <span className="ml-2 px-1.5 py-0.5 rounded bg-rose-600 text-white text-[9px] font-black uppercase">
                    VOIDED
                  </span>
                ) : null}
              </div>
            </div>
          </div>

          {/* 3. 4-Column Metadata Strip */}
          <div className="grid grid-cols-2 sm:grid-cols-4 border-b border-slate-300 bg-slate-50/50">
            {metaItems.map((item, idx) => (
              <div
                key={item.label}
                className={`px-3.5 py-2 border-slate-300 ${
                  idx < metaItems.length - 1 ? "border-r" : ""
                } ${idx < 2 ? "border-b sm:border-b-0" : ""}`}
              >
                <p className="text-[9px] font-black uppercase tracking-wider text-slate-500">
                  {item.label}
                </p>
                <div
                  className={`text-xs font-bold text-slate-900 mt-0.5 break-words ${
                    item.mono ? "font-mono" : ""
                  }`}
                >
                  {item.value || "-"}
                </div>
              </div>
            ))}
          </div>

          {/* 4. Document Specific Body */}
          {children}

          {/* 5. Global 4-Column Signature Block with Company Signature Fetch */}
          <div className="grid grid-cols-2 sm:grid-cols-4 border-t-[1.5px] border-slate-900 bg-white">
            <div className="p-3.5 border-r border-b sm:border-b-0 border-slate-300 flex flex-col justify-between min-h-[108px]">
              <p className="text-[9px] font-black uppercase tracking-wider text-slate-500">
                Prepared By
              </p>
              <div className="pt-8 border-b border-dashed border-slate-300" />
              <p className="text-[9.5px] font-bold text-slate-700 mt-1 text-center">
                Fleet / Dispatch Desk
              </p>
            </div>

            <div className="p-3.5 sm:border-r border-b sm:border-b-0 border-slate-300 flex flex-col justify-between min-h-[108px]">
              <p className="text-[9px] font-black uppercase tracking-wider text-slate-500">
                Verified By
              </p>
              <div className="pt-8 border-b border-dashed border-slate-300" />
              <p className="text-[9.5px] font-bold text-slate-700 mt-1 text-center">
                Accounts / Auditor
              </p>
            </div>

            <div className="p-3.5 border-r border-slate-300 flex flex-col justify-between min-h-[108px]">
              <p className="text-[9px] font-black uppercase tracking-wider text-slate-500">
                {thirdPartySignLabel}
              </p>
              <div className="pt-8 border-b border-dashed border-slate-300" />
              <p className="text-[9.5px] font-bold text-slate-700 mt-1 text-center">
                {thirdPartySignSub}
              </p>
            </div>

            <div className="p-3.5 flex flex-col justify-between min-h-[108px] text-center bg-slate-50/40">
              <p className="text-[9px] font-black uppercase tracking-wider text-slate-700 truncate">
                For {companyName}
              </p>
              <div className="flex-1 flex items-center justify-center py-1">
                {company?.signature_url && !sigFailed ? (
                  <img
                    src={company.signature_url}
                    alt="Authorized Signatory"
                    crossOrigin="anonymous"
                    onError={() => setSigFailed(true)}
                    className="max-h-12 max-w-[130px] object-contain mx-auto"
                  />
                ) : (
                  <div className="h-8" />
                )}
              </div>
              <div className="border-t border-slate-300 pt-1">
                <p className="text-[10px] font-black text-slate-900 leading-tight">
                  {company?.signing_authority_name || "Authorized Signatory"}
                </p>
                {company?.signing_authority_designation ? (
                  <p className="text-[8.5px] font-semibold text-slate-500 leading-tight">
                    {company.signing_authority_designation}
                  </p>
                ) : null}
              </div>
            </div>
          </div>

          {/* 6. Computer-Generated Print Stamp */}
          <div className="px-4 py-1.5 bg-slate-100 border-t border-slate-300 flex flex-wrap items-center justify-between gap-2 text-[9px] font-semibold text-slate-500">
            <span>This is a computer-generated transport accounting document.</span>
            <span>Printed on {new Date().toLocaleDateString("en-IN")}</span>
          </div>
        </div>
      </div>
    </div>
  );

  return createPortal(modalContent, document.body);
}
