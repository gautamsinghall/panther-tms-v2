"use client";

import React, { useState, useEffect, useRef } from "react";
import { apiClient } from "@/lib/api-client";
import { getActiveOffice, getStoredAuth } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { numberToIndianWords } from "@/types/fleet-trip";
import { PrintPreviewModalShell } from "./print-preview-modal-shell";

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
  toneClass?: string;
  colSpan?: string;
}

export interface TripPrintHighlightItem {
  label: string;
  value: React.ReactNode;
  mono?: boolean;
  alignRight?: boolean;
}

export interface TripPrintFieldItem {
  label: string;
  value: React.ReactNode;
  mono?: boolean;
  highlight?: boolean;
}

export interface TripPrintShellProps {
  isOpen: boolean;
  onClose: () => void;
  onEdit?: () => void;
  editLabel?: string;
  topBarTitle: string;
  subBarText: string;
  docNumber: string;
  docDate?: string | null;
  ribbonTitle: string;
  footerDocLabel: string;
  copyTag?: string;
  pdfFileName: string;
  issuingOfficeId?: number | null;
  issuingOfficeName?: string | null;
  isVoid?: boolean;
  statusBadge?: React.ReactNode;
  referencePill?: React.ReactNode;
  metaItems: TripPrintMetaItem[];
  highlightItems?: [TripPrintHighlightItem, TripPrintHighlightItem, TripPrintHighlightItem];
  fields: Array<TripPrintFieldItem | null | undefined | false>;
  remarks?: string | null;
  voidMessage?: string;
  wordsAmount: number | string;
  partyName?: string | null;
  children: React.ReactNode;
}

export function formatDateDMY(d?: string | null): string {
  if (!d) return "-";
  const parsed = new Date(d);
  if (Number.isNaN(parsed.getTime())) return d;
  const dd = String(parsed.getDate()).padStart(2, "0");
  const mm = String(parsed.getMonth() + 1).padStart(2, "0");
  const yyyy = parsed.getFullYear();
  return `${dd}-${mm}-${yyyy}`;
}

export function extractPan(gstin?: string | null, fallbackPan?: string | null): string {
  if (fallbackPan && fallbackPan.trim().length >= 10) return fallbackPan.trim().toUpperCase();
  if (gstin && gstin.trim().length >= 12) return gstin.trim().substring(2, 12).toUpperCase();
  return "-";
}

/** Pairs non-empty fields into crisp 2-column rows matching Job Order details grid. */
function TripPrintFieldGrid({
  fields,
}: {
  fields: Array<TripPrintFieldItem | null | undefined | false>;
}) {
  const active = fields.filter(Boolean) as TripPrintFieldItem[];
  if (active.length === 0) return null;

  const rows: Array<[TripPrintFieldItem, TripPrintFieldItem | null]> = [];
  for (let i = 0; i < active.length; i += 2) {
    rows.push([active[i], active[i + 1] ?? null]);
  }

  return (
    <div className="border-b border-slate-300 text-[11px]">
      {rows.map(([left, right], idx) => (
        <div
          key={`${left.label}-${idx}`}
          className={`grid grid-cols-2 divide-x divide-slate-300 ${
            idx < rows.length - 1 ? "border-b border-slate-200" : ""
          } ${idx % 2 === 1 ? "bg-slate-50/40" : "bg-white"}`}
        >
          <div className="p-2 pl-3 flex items-start gap-2 min-w-0">
            <span className="font-bold text-slate-700 uppercase w-36 shrink-0 text-[10px] pt-0.5">
              {left.label}
            </span>
            <span
              className={`break-words whitespace-normal min-w-0 flex-1 ${
                left.highlight
                  ? "font-bold text-indigo-700"
                  : "font-semibold text-slate-900"
              } ${left.mono ? "font-mono" : ""}`}
            >
              {left.value}
            </span>
          </div>

          <div className="p-2 pl-3 flex items-start gap-2 min-w-0">
            {right ? (
              <>
                <span className="font-bold text-slate-700 uppercase w-36 shrink-0 text-[10px] pt-0.5">
                  {right.label}
                </span>
                <span
                  className={`break-words whitespace-normal min-w-0 flex-1 ${
                    right.highlight
                      ? "font-bold text-indigo-700"
                      : "font-semibold text-slate-900"
                  } ${right.mono ? "font-mono" : ""}`}
                >
                  {right.value}
                </span>
              </>
            ) : null}
          </div>
        </div>
      ))}
    </div>
  );
}

export function TripPrintShell({
  isOpen,
  onClose,
  onEdit,
  editLabel = "Edit",
  topBarTitle,
  subBarText,
  docNumber,
  ribbonTitle,
  footerDocLabel,
  copyTag = "DISPATCH COPY",
  pdfFileName,
  issuingOfficeId,
  issuingOfficeName,
  isVoid = false,
  statusBadge,
  referencePill,
  metaItems,
  highlightItems,
  fields,
  remarks,
  voidMessage,
  wordsAmount,
  partyName,
  children,
}: TripPrintShellProps) {
  const [company, setCompany] = useState<CompanySettingData | null>(null);
  const [branches, setBranches] = useState<BranchData[]>([]);
  const [isDownloading, setIsDownloading] = useState(false);
  const [logoFailed, setLogoFailed] = useState(false);
  const [sigFailed, setSigFailed] = useState(false);
  const modalBodyRef = useRef<HTMLDivElement>(null);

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

    if (modalBodyRef.current) {
      modalBodyRef.current.scrollTop = 0;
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
  const officeAddress =
    issuingBranch?.address || company?.address || "Headquarters";
  const officeCity = issuingBranch?.city || company?.city || "Delhi";
  const officeState = issuingBranch?.state || company?.state || "Delhi";
  const officePincode = issuingBranch?.pincode || company?.pincode || "";
  const officePhone = issuingBranch?.phone || company?.phone || "—";
  const officeEmail = issuingBranch?.email || company?.email || "—";
  const officeGstin = issuingBranch?.gstin || company?.gstin || "—";
  const officePan = extractPan(officeGstin, issuingBranch?.pan || company?.pan);
  const useCustomLogo = Boolean(company?.logo_url && !logoFailed);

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
        onclone: (clonedDoc) => {
          clonedDoc.documentElement.classList.remove("dark");
          const el = clonedDoc.getElementById("trip-printable-document");
          if (el) {
            el.style.width = "780px";
            el.style.maxWidth = "780px";
            el.style.margin = "0 auto";
            el.style.boxShadow = "none";
            el.style.backgroundColor = "#ffffff";
            el.style.color = "#0f172a";
          }
        },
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

  const kpiColSpans = ["col-span-3", "col-span-2", "col-span-2", "col-span-2"];
  const officeCode = issuingBranch?.code || activeOffice?.code || "";

  return (
    <PrintPreviewModalShell
      isOpen={isOpen}
      onClose={onClose}
      title={topBarTitle}
      docNumber={docNumber}
      officeBadge={
        officeCode ? (
          <span className="text-xs px-2 py-0.5 rounded bg-blue-100 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300 font-semibold border border-blue-200 dark:border-blue-800 hidden sm:inline-block">
            {officeCode} - {officeName}
          </span>
        ) : undefined
      }
      badges={
        <>
          {statusBadge}
          {referencePill}
        </>
      }
      toolbarLeftExtra={
        subBarText ? (
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
            {subBarText}
          </span>
        ) : undefined
      }
      onPrint={handlePrint}
      onDownloadPdf={handleDownloadPdf}
      isDownloadingPdf={isDownloading}
      onEdit={
        onEdit
          ? () => {
              onClose();
              onEdit();
            }
          : undefined
      }
      editLabel={editLabel}
      issuingOfficeName={officeName}
      bodyRef={modalBodyRef}
      portalClassName="trip-print-modal-portal"
      containerClassName="trip-modal-container"
      bodyClassName="trip-modal-body p-2 sm:p-4"
      extraStyles={
        <style>{`
        @media print {
          @page { size: A4 portrait; margin: 6mm; }
          html, body {
            background: #ffffff !important;
            color: #000000 !important;
            margin: 0 !important;
            padding: 0 !important;
            height: auto !important;
            overflow: visible !important;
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
          .trip-modal-container {
            position: static !important;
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
            transform: none !important;
            animation: none !important;
            background: #ffffff !important;
          }
          .trip-modal-body {
            position: static !important;
            display: block !important;
            width: 100% !important;
            height: auto !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
            background: transparent !important;
          }
          #trip-print-wrapper {
            position: static !important;
            display: flex !important;
            justify-content: center !important;
            padding: 0 !important;
            margin: 0 !important;
            width: 100% !important;
          }
          #trip-printable-document {
            position: static !important;
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            margin: 0 auto !important;
            padding: 0 !important;
            box-shadow: none !important;
            border: 1px solid #94a3b8 !important;
            background: #ffffff !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
          }
        }
      `}</style>
      }
    >
      <div id="trip-print-wrapper" className="w-full min-w-fit">
        <div
          id="trip-printable-document"
          data-printable-sheet="true"
          data-printable-document="true"
          className="printable-paper-sheet printable-document-sheet min-w-[660px] md:min-w-0 w-full max-w-[780px] mx-auto bg-white border border-slate-300 text-black font-sans select-text shadow-sm print:min-w-0"
          style={{
            fontFamily: "Arial, Helvetica, sans-serif",
            backgroundColor: "#ffffff",
                color: "#0f172a",
              }}
            >
              {/* 1. Top Header: Logo (Left), Dynamic Company Info (Center), Issuing Office/Tax (Right) */}
              <div className="flex items-center justify-between p-3.5 border-b border-slate-300 gap-2">
                <div className="w-[24%] min-h-[56px] flex flex-col items-center justify-center shrink-0">
                  {useCustomLogo ? (
                    <img
                      src={company!.logo_url!}
                      alt={companyName}
                      crossOrigin="anonymous"
                      onError={() => setLogoFailed(true)}
                      className="max-h-[80px] max-w-full object-contain mx-auto"
                    />
                  ) : (
                    <div className="flex flex-col items-center justify-center">
                      <img
                        src="/panthertms-logo.png"
                        alt={companyName}
                        crossOrigin="anonymous"
                        className="h-12 sm:h-14 w-auto object-contain mx-auto"
                      />
                      <div className="text-[10px] font-black text-[#0f2147] tracking-wider leading-tight text-center mt-0.5">
                        PANTHER
                      </div>
                      <div className="text-[8.5px] font-black text-[#0f2147] tracking-wide text-center leading-tight">
                        DIGITAL SOLUTIONS
                      </div>
                      <div className="text-[7px] font-bold text-[#0f2147] tracking-widest text-center leading-tight">
                        PRIVATE LIMITED
                      </div>
                    </div>
                  )}
                </div>

                <div className="w-[52%] text-center px-2">
                  <div className="text-base sm:text-[17px] font-black text-[#0f2147] uppercase tracking-wide leading-tight">
                    {companyName}
                  </div>
                  <div className="text-[11px] text-slate-600 font-medium leading-tight mt-1">
                    {officeAddress} · {officeCity}, {officeState}{" "}
                    {officePincode ? `- ${officePincode}` : ""}
                  </div>
                  <div className="text-[11px] text-slate-600 font-medium leading-tight mt-0.5">
                    Phone: {officePhone} | Email: {officeEmail}
                  </div>
                </div>

                <div className="w-[24%] text-right text-[11px] text-slate-800 leading-snug space-y-0.5 pr-1">
                  <div>
                    <span className="font-semibold text-slate-700">ISSUING OFFICE </span>
                    <span className="font-medium text-slate-900">{officeName}</span>
                  </div>
                  <div>
                    <span className="font-semibold text-slate-700">GST NO. </span>
                    <span className="font-medium font-mono text-slate-900">{officeGstin}</span>
                  </div>
                  <div>
                    <span className="font-semibold text-slate-700">PAN NO. </span>
                    <span className="font-medium font-mono text-slate-900">{officePan}</span>
                  </div>
                </div>
              </div>

              {/* 2. Dark Navy Ribbon + 4 KPI Blocks */}
              <div className="grid grid-cols-12 border-b border-slate-300 divide-x divide-slate-300 text-[11px]">
                <div
                  className="col-span-3 bg-[#1a365d] font-bold text-xs tracking-wider flex flex-col items-center justify-center p-2 text-center uppercase"
                  style={{ color: "#ffffff" }}
                >
                  <span>{ribbonTitle}</span>
                  {isVoid ? (
                    <span
                      className="mt-1 px-1.5 py-0.5 rounded bg-rose-600 text-[9px] font-black uppercase"
                      style={{ color: "#ffffff" }}
                    >
                      VOIDED
                    </span>
                  ) : null}
                </div>
                {metaItems.slice(0, 4).map((item, idx) => (
                  <div
                    key={item.label}
                    className={`${item.colSpan || kpiColSpans[idx] || "col-span-2"} bg-[#f1f5f9] p-2 pl-3`}
                  >
                    <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                      {item.label}
                    </span>
                    <span
                      className={`text-xs font-bold block mt-0.5 break-words whitespace-normal ${
                        item.toneClass || "text-slate-900"
                      } ${item.mono ? "font-mono" : ""}`}
                    >
                      {item.value || "—"}
                    </span>
                  </div>
                ))}
              </div>

              {/* 3. Optional 3-Column Highlight Corridor / Key Strip */}
              {highlightItems ? (
                <div className="grid grid-cols-12 border-b border-slate-300 divide-x divide-slate-300 text-[11px]">
                  <div className="col-span-5 p-2 pl-3">
                    <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                      {highlightItems[0].label}
                    </span>
                    <span
                      className={`text-xs font-semibold text-slate-900 block mt-0.5 ${
                        highlightItems[0].mono ? "font-mono" : ""
                      }`}
                    >
                      {highlightItems[0].value || "—"}
                    </span>
                  </div>
                  <div className="col-span-4 p-2 pl-3">
                    <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                      {highlightItems[1].label}
                    </span>
                    <span
                      className={`text-xs font-semibold text-slate-900 block mt-0.5 ${
                        highlightItems[1].mono ? "font-mono" : ""
                      }`}
                    >
                      {highlightItems[1].value || "—"}
                    </span>
                  </div>
                  <div
                    className={`col-span-3 p-2 ${
                      highlightItems[2].alignRight !== false ? "pr-3 text-right" : "pl-3"
                    }`}
                  >
                    <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                      {highlightItems[2].label}
                    </span>
                    <span
                      className={`text-xs font-bold text-slate-900 block mt-0.5 ${
                        highlightItems[2].mono ? "font-mono" : ""
                      }`}
                    >
                      {highlightItems[2].value || "—"}
                    </span>
                  </div>
                </div>
              ) : null}

              {/* 4. Dynamic 2-Column All-Fields Grid */}
              <TripPrintFieldGrid fields={fields} />

              {/* 5. Document Specific Tables */}
              {children}

              {/* 6. Footer 3-Column Block matching Job Order Section 6 */}
              <div>
                <div className="grid grid-cols-12 bg-[#eef4f9] border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase">
                  <div className="col-span-5 py-1.5 px-3">REMARKS / NARRATION</div>
                  <div className="col-span-3 py-1.5 px-3">PARTY &amp; AMOUNT IN WORDS</div>
                  <div className="col-span-4 py-1.5 px-3 text-right">AUTHORIZED SIGNATORY</div>
                </div>

                <div className="grid grid-cols-12 divide-x divide-slate-300 min-h-[100px] text-[11px]">
                  <div className="col-span-5 p-3 flex flex-col justify-between">
                    <div className="space-y-1.5">
                      {isVoid && voidMessage ? (
                        <div className="text-[10px] font-bold text-rose-700 bg-rose-50 border border-rose-200 px-2 py-1 rounded">
                          {voidMessage}
                        </div>
                      ) : null}
                      <div className="text-slate-800 break-words leading-relaxed">
                        {remarks || "None"}
                      </div>
                    </div>
                    <div className="text-[9.5px] text-slate-500 mt-3">
                      Subject to {officeCity} Jurisdiction only
                    </div>
                  </div>

                  <div className="col-span-3 p-3 flex flex-col justify-between">
                    <div>
                      <div className="font-bold text-slate-900 text-xs break-words">
                        {partyName || "—"}
                      </div>
                      <div className="text-[9.5px] text-slate-600 font-semibold mt-1 uppercase leading-snug">
                        {numberToIndianWords(Math.abs(Number(wordsAmount) || 0))}
                      </div>
                    </div>
                    <div className="text-center mt-3">
                      <div className="text-[10px] font-bold tracking-wider text-slate-900 uppercase">
                        VERIFIED RECORD
                      </div>
                      <div className="text-[10.5px] font-bold text-slate-700 uppercase mt-0.5">
                        {copyTag}
                      </div>
                    </div>
                  </div>

                  <div className="col-span-4 p-3 flex flex-col justify-between text-right">
                    <div>
                      <div className="font-bold text-slate-900 uppercase text-xs">
                        {companyName}
                      </div>
                      <div className="text-[10px] text-slate-600 font-medium mt-0.5">
                        {company?.signing_authority_name || "Authorized Signatory"}
                        {company?.signing_authority_designation
                          ? ` (${company.signing_authority_designation})`
                          : ""}
                      </div>
                      {company?.signature_url && !sigFailed ? (
                        <div className="flex justify-end mt-1.5">
                          <img
                            src={company.signature_url}
                            alt="Signing Authority"
                            crossOrigin="anonymous"
                            onError={() => setSigFailed(true)}
                            className="h-8 max-w-[110px] object-contain"
                          />
                        </div>
                      ) : null}
                    </div>
                    <div className="text-[10.5px] text-slate-700 font-mono mt-3">
                      Signature: ____________________
                    </div>
                  </div>
                </div>

                {/* Black Electronic Footer Bar */}
                <div
                  className="bg-black text-center py-2 px-3 text-[10px] sm:text-[11px] font-medium tracking-wide"
                  style={{ color: "#ffffff" }}
                >
                  This {footerDocLabel} is electronically generated from {officeState}.
                </div>
              </div>
            </div>
      </div>
    </PrintPreviewModalShell>
  );
}
