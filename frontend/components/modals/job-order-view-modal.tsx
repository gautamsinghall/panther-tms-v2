"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import { createPortal } from "react-dom";
import {
  X,
  Printer,
  Download,
  Pencil,
  Truck,
  Loader2,
  FileText,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { apiClient } from "@/lib/api-client";
import { getStoredAuth, getActiveOffice } from "@/lib/auth";
import { formatDate } from "@/lib/utils";
import { StatusBadge } from "@/components/ui/badge";
import { toast } from "@/lib/toast";

export interface JobViewRecord {
  id: number;
  job_type?: "TRANSPORT" | "PACKING" | string;
  job_number: string;
  job_date: string;
  consigner_id?: number | null;
  consignee_id?: number | null;
  origin_location_id?: number;
  destination_location_id?: number;
  billing_client_id?: number;
  billing_party?: string;
  billing_client_name?: string;
  consigner_name?: string;
  consigner_code?: string;
  consignee_name?: string;
  consignee_code?: string;
  origin_city?: string;
  destination_city?: string;
  expected_dispatch_date?: string;
  cargo_description?: string;
  estimated_weight_mt?: string | number;
  estimated_packages?: number;
  packing_pcs?: number;
  expected_pallets?: number;
  module_product?: string;
  module_dimensions?: string;
  pallet_dimensions?: string;
  packing_location_id?: number;
  packing_location_name?: string;
  packing_address?: string;
  packing_contact_person?: string;
  packing_mobile?: string;
  pickup_location_id?: number;
  pickup_location_name?: string;
  pickup_address?: string;
  pickup_contact_person?: string;
  pickup_mobile?: string;
  vehicle_type?: string;
  status: string;
  special_instructions?: string;
  lr_id?: number;
  lr_number?: string;
  vehicle_number?: string;
  driver_name?: string;
  driver_phone?: string;
  challan_number?: string;
  otc_number?: string;
  invoice_number?: string;
  total_freight_amount?: string | number;
  created_at: string;
  issuing_office_name?: string;
}

interface CompanySettingData {
  id?: number;
  company_name: string;
  gstin?: string | null;
  pan?: string | null;
  address?: string | null;
  city?: string | null;
  state?: string | null;
  pincode?: string | null;
  phone?: string | null;
  email?: string | null;
  website?: string | null;
  logo_url?: string | null;
  signature_url?: string | null;
  signing_authority_name?: string | null;
  signing_authority_designation?: string | null;
  issuing_office?: string | null;
  default_issuing_office_id?: number;
}

interface BranchData {
  id: number;
  code: string;
  name: string;
  city?: string | null;
  state?: string | null;
  address?: string | null;
  pincode?: string | null;
  phone?: string | null;
  email?: string | null;
  gstin?: string | null;
  pan?: string | null;
  document_notes?: string | null;
  is_head_office: boolean;
}

interface JobOrderViewModalProps {
  isOpen: boolean;
  job: JobViewRecord | null;
  onClose: () => void;
  onEdit?: (job: JobViewRecord) => void;
  onBookLR?: (jobId: number) => void;
}

export function JobOrderViewModal({
  isOpen,
  job,
  onClose,
  onEdit,
  onBookLR,
}: JobOrderViewModalProps) {
  const [mounted, setMounted] = useState(false);
  const [isLoadingDetails, setIsLoadingDetails] = useState(true);
  const [loadingError, setLoadingError] = useState<string | null>(null);

  const [company, setCompany] = useState<CompanySettingData | null>(null);
  const [issuingBranch, setIssuingBranch] = useState<BranchData | null>(null);
  const [isDownloadingPdf, setIsDownloadingPdf] = useState(false);

  const modalRef = useRef<HTMLDivElement>(null);
  const triggerElementRef = useRef<HTMLElement | null>(null);
  const printRef = useRef<HTMLDivElement>(null);
  const modalBodyRef = useRef<HTMLDivElement>(null);
  const primaryActionRef = useRef<HTMLButtonElement>(null);

  // Mount on client
  useEffect(() => {
    setMounted(true);
  }, []);

  // Fetch company & branch details with loading stabilization
  const loadCompanyDetails = useCallback(async () => {
    setIsLoadingDetails(true);
    setLoadingError(null);
    try {
      const [compData, branchList] = await Promise.all([
        apiClient<CompanySettingData>("/api/v1/profile/company").catch(() => null),
        apiClient<BranchData[]>("/api/v1/profile/branches").catch(() => []),
      ]);

      if (compData) {
        setCompany(compData);
      }

      const validBranches = Array.isArray(branchList) ? branchList : [];
      if (validBranches.length > 0) {
        const activeOffice = getActiveOffice();
        let selected: BranchData | undefined;

        // 1. First priority: active office from top bar (current issuing office in view)
        if (activeOffice && activeOffice.id !== 0) {
          selected = validBranches.find(
            (b) =>
              b.id === activeOffice.id ||
              b.code?.toUpperCase() === activeOffice.code?.toUpperCase() ||
              b.name?.toLowerCase() === activeOffice.name?.toLowerCase()
          );
        }

        // 2. Second priority: job order record's specific issuing office
        if (!selected && (job as any)?.issuing_office_id) {
          selected = validBranches.find((b) => b.id === (job as any).issuing_office_id);
        }
        if (!selected && (job as any)?.issuing_office_code) {
          selected = validBranches.find(
            (b) => b.code?.toUpperCase() === (job as any).issuing_office_code?.toUpperCase()
          );
        }
        if (!selected && job?.issuing_office_name) {
          selected = validBranches.find(
            (b) => b.name?.toLowerCase() === job.issuing_office_name?.toLowerCase()
          );
        }

        // 3. Fallback to company default issuing office
        if (!selected && compData?.default_issuing_office_id) {
          selected = validBranches.find((b) => b.id === compData.default_issuing_office_id);
        }

        // 4. Fallback to Head Office or first branch
        if (!selected) {
          selected = validBranches.find((b) => b.is_head_office) || validBranches[0];
        }

        setIssuingBranch(selected || null);
      }
    } catch {
      const auth = getStoredAuth();
      if (auth?.tenantName) {
        setCompany({ company_name: auth.tenantName });
      }
      setLoadingError("Unable to fetch fresh company settings; using fallback workspace profile.");
    } finally {
      setIsLoadingDetails(false);
    }
  }, [job]);

  // Re-sync whenever the user switches active office in the top bar
  useEffect(() => {
    if (!isOpen) return;
    const handleOfficeChange = () => {
      loadCompanyDetails();
    };
    window.addEventListener("panther_office_changed", handleOfficeChange);
    return () => {
      window.removeEventListener("panther_office_changed", handleOfficeChange);
    };
  }, [isOpen, loadCompanyDetails]);

  // Focus trap, scroll lock, and ESC key listener
  useEffect(() => {
    if (!isOpen) return;

    // 1. Capture triggering element to restore focus on close
    triggerElementRef.current = document.activeElement as HTMLElement;

    // 2. Lock body scroll
    const originalOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    // Guarantee view opens at top
    if (modalBodyRef.current) {
      modalBodyRef.current.scrollTop = 0;
    }
    window.scrollTo({ top: 0, left: 0, behavior: "instant" });

    // 3. Load company settings
    loadCompanyDetails();

    // 4. Initial focus inside dialog
    const focusTimer = setTimeout(() => {
      if (modalBodyRef.current) {
        modalBodyRef.current.scrollTop = 0;
      }
      if (primaryActionRef.current) {
        primaryActionRef.current.focus();
      } else if (modalRef.current) {
        const focusable = modalRef.current.querySelectorAll<HTMLElement>(
          'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
        );
        if (focusable.length > 0) {
          focusable[0].focus();
        } else {
          modalRef.current.focus();
        }
      }
    }, 50);

    // 5. Keydown handler for Escape and Tab trapping
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
        return;
      }

      if (e.key === "Tab" && modalRef.current) {
        const focusable = modalRef.current.querySelectorAll<HTMLElement>(
          'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
        );
        if (focusable.length === 0) return;

        const firstElement = focusable[0];
        const lastElement = focusable[focusable.length - 1];

        if (e.shiftKey) {
          if (document.activeElement === firstElement || !modalRef.current.contains(document.activeElement)) {
            e.preventDefault();
            lastElement.focus();
          }
        } else {
          if (document.activeElement === lastElement || !modalRef.current.contains(document.activeElement)) {
            e.preventDefault();
            firstElement.focus();
          }
        }
      }
    };

    window.addEventListener("keydown", handleKeyDown);

    return () => {
      document.body.style.overflow = originalOverflow;
      window.removeEventListener("keydown", handleKeyDown);
      clearTimeout(focusTimer);
      if (triggerElementRef.current && typeof triggerElementRef.current.focus === "function") {
        triggerElementRef.current.focus();
      }
    };
  }, [isOpen, onClose, loadCompanyDetails]);

  if (!isOpen || !mounted || !job) return null;

  const handlePrint = () => {
    if (modalBodyRef.current) {
      modalBodyRef.current.scrollTop = 0;
    }
    window.scrollTo(0, 0);
    window.print();
  };

  const handleDownloadPdf = async () => {
    if (!printRef.current) return;
    setIsDownloadingPdf(true);
    try {
      const html2canvas = (await import("html2canvas")).default;
      const { jsPDF } = await import("jspdf");

      const element = printRef.current;

      const canvas = await html2canvas(element, {
        scale: 2.5,
        useCORS: true,
        allowTaint: false,
        logging: false,
        backgroundColor: "#ffffff",
        scrollY: 0,
        scrollX: 0,
        onclone: (clonedDoc) => {
          const wrapper = clonedDoc.getElementById("job-order-voucher-wrapper");
          if (wrapper) {
            wrapper.style.position = "static";
            wrapper.style.left = "auto";
            wrapper.style.top = "auto";
            wrapper.style.opacity = "1";
            wrapper.style.display = "flex";
            wrapper.style.justifyContent = "center";
            wrapper.style.width = "780px";
            wrapper.style.height = "auto";
            wrapper.style.overflow = "visible";
          }
          const el = clonedDoc.getElementById("job-order-printable-document");
          if (el) {
            el.style.width = "780px";
            el.style.maxWidth = "780px";
            el.style.margin = "0 auto";
            el.style.boxShadow = "none";
            el.style.overflow = "visible";
          }
        },
      });

      if (!canvas || canvas.width === 0 || canvas.height === 0) {
        throw new Error("Canvas render failed with zero dimensions");
      }

      const imgData = canvas.toDataURL("image/png");

      const pdf = new jsPDF({
        orientation: "portrait",
        unit: "mm",
        format: "a4",
        compress: true,
      });

      const pdfWidth = 210;
      const pdfHeight = 297;
      const margin = 8;
      const maxW = pdfWidth - margin * 2;
      const maxH = pdfHeight - margin * 2;

      let renderWidth = maxW;
      let renderHeight = (canvas.height * renderWidth) / canvas.width;

      if (renderHeight > maxH) {
        renderHeight = maxH;
        renderWidth = (canvas.width * renderHeight) / canvas.height;
      }

      const posX = (pdfWidth - renderWidth) / 2;
      const posY = margin;

      pdf.addImage(imgData, "PNG", posX, posY, renderWidth, renderHeight, undefined, "FAST");
      pdf.save(`Job_Order_${job.job_number}.pdf`);
      toast.success(`Job Order ${job.job_number} PDF downloaded.`);
    } catch (err) {
      console.error("Failed to generate PDF:", err);
      toast.error("Failed to export Job Order PDF. You can also use the Print button to print or save as PDF.");
    } finally {
      setIsDownloadingPdf(false);
    }
  };

  const formatDateDMY = (dateStr?: string) => {
    if (!dateStr) return "-";
    try {
      const trimmed = dateStr.trim();
      if (/^\d{2}-\d{2}-\d{4}$/.test(trimmed)) return trimmed;

      const datePart = trimmed.split("T")[0];
      const ymdMatch = datePart.match(/^(\d{4})-(\d{2})-(\d{2})$/);
      if (ymdMatch) {
        return `${ymdMatch[3]}-${ymdMatch[2]}-${ymdMatch[1]}`;
      }

      const d = new Date(trimmed);
      if (isNaN(d.getTime())) return dateStr;
      const day = String(d.getDate()).padStart(2, "0");
      const month = String(d.getMonth() + 1).padStart(2, "0");
      const year = d.getFullYear();
      return `${day}-${month}-${year}`;
    } catch {
      return dateStr;
    }
  };

  const auth = getStoredAuth();
  const activeOffice = getActiveOffice();
  const companyName = company?.company_name?.trim() || auth?.tenantName || "PANTHER LOGISTICS";
  const officeName = issuingBranch?.name?.trim() || activeOffice?.name?.trim() || company?.issuing_office?.trim() || "Head Office";
  const officeCode = issuingBranch?.code?.trim() || activeOffice?.code?.trim() || "";
  const officeCity = issuingBranch?.city?.trim() || activeOffice?.city?.trim() || (officeCode === "MUM" ? "Mumbai" : company?.city?.trim() || "DELHI");
  const officeState = issuingBranch?.state?.trim() || activeOffice?.state?.trim() || (officeCode === "MUM" ? "Maharashtra" : company?.state?.trim() || "DELHI");
  const officePincode = issuingBranch?.pincode?.trim() || company?.pincode?.trim() || "";
  const officePhone = issuingBranch?.phone?.trim() || company?.phone?.trim() || "—";
  const officeEmail = issuingBranch?.email?.trim() || company?.email?.trim() || "—";
  const officeGstin = issuingBranch?.gstin?.trim() || company?.gstin?.trim() || "—";
  const officePan = company?.pan?.trim() || issuingBranch?.pan?.trim() || "—";
  const officeAddress = issuingBranch?.address?.trim() || (officeCity.toLowerCase() !== (company?.city || "").toLowerCase() ? `${officeName} Branch Office` : company?.address?.trim()) || "Registered Corporate Office";
  const jurisdictionText = issuingBranch?.document_notes?.trim() || `Subject to ${officeCity} Jurisdiction only`;
  const issuingOfficeState = issuingBranch?.state?.trim() || issuingBranch?.city?.trim() || activeOffice?.state?.trim() || activeOffice?.city?.trim() || (officeCode === "MUM" ? "Maharashtra" : company?.state?.trim() || "Delhi");

  // Weight display
  const hasWeight =
    job.estimated_weight_mt !== null &&
    job.estimated_weight_mt !== undefined &&
    String(job.estimated_weight_mt).trim() !== "";
  const weightDisplay = hasWeight
    ? `${parseFloat(String(job.estimated_weight_mt)).toFixed(3)} MT`
    : "— (Not Specified)";

  const modalNode = (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="job-order-dialog-title"
      aria-describedby="job-order-dialog-description"
      className="job-order-modal-portal fixed inset-0 z-[85] flex items-center justify-center p-3 sm:p-6 overflow-y-auto print:p-0 print:m-0 print:static print:overflow-visible print:block print:inset-auto"
    >
      {/* Accessible Backdrop */}
      <div
        className="job-order-modal-backdrop fixed inset-0 bg-slate-900/60 backdrop-blur-xs transition-opacity animate-in fade-in print:hidden"
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Print Style Injector for 1-page A4 output */}
      <style jsx global>{`
        @media print {
          @page {
            size: A4 portrait;
            margin: 6mm;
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
          /* Completely hide the rest of the application outside the modal portal */
          body > *:not(.job-order-modal-portal) {
            display: none !important;
          }
          body * {
            visibility: hidden;
          }
          .job-order-modal-portal,
          .job-order-modal-portal * {
            visibility: visible;
          }
          .no-print,
          .no-print *,
          .job-order-modal-backdrop,
          .job-order-modal-backdrop *,
          .job-order-details-container,
          .job-order-details-container * {
            display: none !important;
            visibility: hidden !important;
          }
          .job-order-modal-portal {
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
          .job-order-modal-container {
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
            transform: none !important;
            animation: none !important;
            background: #ffffff !important;
          }
          .job-order-modal-body {
            position: static !important;
            display: block !important;
            width: 100% !important;
            height: auto !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
            background: transparent !important;
          }
          #job-order-voucher-wrapper {
            position: static !important;
            display: flex !important;
            justify-content: center !important;
            left: auto !important;
            top: auto !important;
            opacity: 1 !important;
            pointer-events: auto !important;
            padding: 0 !important;
            margin: 0 !important;
            width: 100% !important;
            visibility: visible !important;
          }
          #job-order-printable-document {
            position: static !important;
            display: block !important;
            left: auto !important;
            top: auto !important;
            width: 100% !important;
            max-width: 100% !important;
            margin: 0 auto !important;
            padding: 0 !important;
            box-shadow: none !important;
            border: 1px solid #94a3b8 !important;
            background: #ffffff !important;
            page-break-inside: avoid !important;
            break-inside: avoid !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
            visibility: visible !important;
          }
        }
      `}</style>

      {/* Modal Dialog Container */}
      <div
        ref={modalRef}
        tabIndex={-1}
        className="job-order-modal-container relative w-full max-w-4xl h-[94dvh] sm:h-[88dvh] bg-white dark:bg-[#12131A] rounded-2xl shadow-2xl border border-slate-200 dark:border-[#22232E] overflow-hidden z-10 animate-in zoom-in-95 duration-150 flex flex-col focus:outline-none print:h-auto print:max-h-none print:shadow-none print:border-none print:w-full print:rounded-none"
      >
        {/* Top Control Bar (Hidden in Print) */}
        <div className="px-5 py-3.5 border-b border-slate-200 dark:border-[#22232E] bg-slate-50/90 dark:bg-[#161722] flex flex-wrap items-center justify-between gap-3 shrink-0 no-print">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 rounded-xl bg-indigo-600/10 dark:bg-indigo-950/40 border border-indigo-600/20 dark:border-indigo-800 flex items-center justify-center text-indigo-700 dark:text-indigo-400 shrink-0">
              <FileText className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <h3 id="job-order-dialog-title" className="font-mono text-sm font-bold text-slate-900 dark:text-slate-100 truncate">
                  Job Order: {job.job_number}
                </h3>
                <StatusBadge status={job.status} />
                {job.lr_number && (
                  <span className="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
                    LR #{job.lr_number}
                  </span>
                )}
              </div>
              <p id="job-order-dialog-description" className="text-[11px] text-slate-500 dark:text-slate-400 truncate">
                Trip Indent #{job.id} · Created {formatDate(job.job_date || job.created_at)}
              </p>
            </div>
          </div>

          {/* Action Group: Secondary Actions, Primary Action, and Close */}
          <div className="flex items-center gap-2 flex-wrap">

            {/* Secondary: Edit */}
            {onEdit && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => {
                  onClose();
                  onEdit(job);
                }}
                className="text-xs font-medium h-8 gap-1.5 bg-white border-slate-300 text-slate-700 hover:bg-slate-100 dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837] shadow-2xs cursor-pointer"
              >
                <Pencil className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
                <span>Edit</span>
              </Button>
            )}

            {/* Secondary: Print */}
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handlePrint}
              className="text-xs font-medium h-8 gap-1.5 bg-white border-slate-300 text-slate-700 hover:bg-slate-100 dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837] shadow-2xs cursor-pointer"
            >
              <Printer className="w-3.5 h-3.5 text-slate-600 dark:text-slate-300" />
              <span>Print</span>
            </Button>

            {/* Secondary: Download PDF */}
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={isDownloadingPdf || isLoadingDetails}
              onClick={handleDownloadPdf}
              title="Download Job Order PDF"
              className="text-xs font-medium h-8 gap-1.5 bg-white border-slate-300 text-slate-700 hover:bg-slate-100 dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837] shadow-2xs cursor-pointer"
            >
              {isDownloadingPdf ? (
                <Loader2 className="w-3.5 h-3.5 animate-spin text-slate-600 dark:text-slate-300" />
              ) : (
                <Download className="w-3.5 h-3.5 text-slate-600 dark:text-slate-300" />
              )}
              <span>PDF</span>
            </Button>

            {/* Prioritized Primary Action: View LR if linked, otherwise Book GR/LR (Transport Jobs only) */}
            {job.job_type !== "PACKING" && job.lr_number ? (
              <Button
                type="button"
                variant="primary"
                size="sm"
                onClick={() => {
                  onClose();
                  if (typeof window !== "undefined") {
                    window.location.href = `/transport/lr-booking?search=${encodeURIComponent(job.lr_number!)}`;
                  }
                }}
                className="text-xs font-semibold h-8 gap-1.5 shadow-xs cursor-pointer bg-indigo-600 hover:bg-indigo-700 text-white border-indigo-700"
              >
                <Truck className="w-3.5 h-3.5" />
                <span>View LR #{job.lr_number}</span>
              </Button>
            ) : job.job_type !== "PACKING" && job.status === "OPEN" && onBookLR ? (
              <Button
                ref={primaryActionRef}
                type="button"
                variant="primary"
                size="sm"
                onClick={() => {
                  onClose();
                  onBookLR(job.id);
                }}
                className="text-xs font-semibold h-8 gap-1.5 shadow-xs cursor-pointer bg-emerald-600 hover:bg-emerald-700 text-white border-emerald-700"
              >
                <Truck className="w-3.5 h-3.5" />
                <span>Book GR/LR</span>
              </Button>
            ) : null}

            {/* Dialog Close Button */}
            <button
              type="button"
              onClick={onClose}
              className="p-1.5 text-slate-400 hover:text-slate-700 dark:text-slate-400 dark:hover:text-white hover:bg-slate-200/60 dark:hover:bg-white/10 rounded-lg transition-colors ml-1 cursor-pointer"
              title="Close Job Order dialog (Esc)"
              aria-label="Close dialog"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Modal Scrollable Body */}
        <div ref={modalBodyRef} className="job-order-modal-body overflow-y-auto overflow-x-auto flex-1 bg-slate-50/60 dark:bg-[#0B0B0E] [webkit-overflow-scrolling:touch]">
          {isLoadingDetails ? (
            <div className="min-h-[420px] flex flex-col items-center justify-center p-8 space-y-3">
              <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
              <p className="text-xs font-medium text-slate-500 font-mono">
                Loading Trip Order details & branch profile...
              </p>
            </div>
          ) : (
            <div
              id="job-order-voucher-wrapper"
              className="p-2 sm:p-6 w-full min-w-fit"
            >
                <div
                  id="job-order-printable-document"
                  ref={printRef}
                  className="min-w-[660px] md:min-w-0 w-full max-w-[780px] mx-auto bg-white border border-slate-300 text-black font-sans select-text shadow-sm printable-paper-sheet printable-document-sheet print:min-w-0"
                  style={{
                    fontFamily: "Arial, Helvetica, sans-serif",
                    backgroundColor: "#ffffff",
                    color: "#0f172a",
                  }}
                >
                  {/* 1. Top Header: Logo (Left), Dynamic Company Info (Center), Issuing Office/Tax (Right) */}
                  <div className="flex items-center justify-between p-3.5 border-b border-slate-300 gap-2">
                    {/* Left: Dynamic Company Logo */}
                    <div className="w-[24%] min-h-[56px] flex flex-col items-center justify-center shrink-0">
                      {company?.logo_url ? (
                        <img
                          src={company.logo_url}
                          alt={companyName}
                          crossOrigin="anonymous"
                          className="max-h-[80px] max-w-full object-contain mx-auto"
                        />
                      ) : (
                        <div className="flex flex-col items-center justify-center">
                          <img
                            src="/panthertms-logo.png"
                            alt="Panther Logo"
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

                    {/* Middle: Company Legal Name & Registered Office */}
                    <div className="w-[52%] text-center px-2">
                      <div className="text-base sm:text-[17px] font-black text-[#0f2147] uppercase tracking-wide leading-tight">
                        {companyName}
                      </div>
                      <div className="text-[11px] text-slate-600 font-medium leading-tight mt-1">
                        {officeAddress} · {officeCity}, {officeState} {officePincode ? `- ${officePincode}` : ""}
                      </div>
                      <div className="text-[11px] text-slate-600 font-medium leading-tight mt-0.5">
                        Phone: {officePhone} | Email: {officeEmail}
                      </div>
                    </div>

                    {/* Right: Issuing Office, GST No, PAN No */}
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

                  {/* 2. Dark Navy Ribbon + 4 KPI blocks */}
                  <div className="grid grid-cols-12 border-b border-slate-300 divide-x divide-slate-300 text-[11px]">
                    <div className="col-span-2 bg-[#1a365d] text-white font-bold text-xs sm:text-sm tracking-wider flex items-center justify-center p-2 text-center uppercase">
                      {job.job_type === "PACKING" ? "PACKING JOB" : "JOB ORDER"}
                    </div>
                    <div className="col-span-3 bg-[#f1f5f9] p-2 pl-3">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        JOB NO.
                      </span>
                      <span className="text-xs font-bold font-mono text-slate-900 block mt-0.5">
                        {job.job_number}
                      </span>
                    </div>
                    <div className="col-span-2 bg-[#f1f5f9] p-2 pl-3">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        ORDER DATE
                      </span>
                      <span className="text-xs font-mono font-medium text-slate-900 block mt-0.5">
                        {formatDateDMY(job.job_date || job.created_at)}
                      </span>
                    </div>
                    <div className="col-span-3 bg-[#f1f5f9] p-2 pl-3">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        SCHEDULED DISPATCH
                      </span>
                      <span className="text-xs font-mono font-medium text-slate-900 block mt-0.5">
                        {formatDateDMY(job.expected_dispatch_date || job.job_date)}
                      </span>
                    </div>
                    <div className="col-span-2 bg-[#f1f5f9] p-2 pl-3">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        ORDER STATUS
                      </span>
                      <span className="text-xs font-bold text-emerald-700 uppercase block mt-0.5">
                        {job.status}
                      </span>
                    </div>
                  </div>

                  {/* 3. Route Corridor & Date Row */}
                  <div className="grid grid-cols-12 border-b border-slate-300 divide-x divide-slate-300 text-[11px]">
                    <div className="col-span-5 p-2 pl-3">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        {job.job_type === "PACKING" ? "PACKING LOCATION" : "FROM"}
                      </span>
                      <span className="text-xs font-semibold text-slate-900 block mt-0.5">
                        {job.job_type === "PACKING"
                          ? job.packing_location_name || "—"
                          : job.origin_city || "Ghaziabad"}
                      </span>
                    </div>
                    <div className="col-span-5 p-2 pl-3">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        {job.job_type === "PACKING" ? "PICKUP LOCATION" : "TO"}
                      </span>
                      <span className="text-xs font-semibold text-slate-900 block mt-0.5">
                        {job.job_type === "PACKING"
                          ? job.pickup_location_name || "—"
                          : job.destination_city || "Faridabad"}
                      </span>
                    </div>
                    <div className="col-span-2 p-2 pr-3 text-right">
                      <span className="text-[9.5px] font-bold uppercase tracking-wider text-slate-600 block">
                        DATE
                      </span>
                      <span className="text-xs font-mono font-medium text-slate-900 block mt-0.5">
                        {formatDateDMY(job.job_date || job.created_at)}
                      </span>
                    </div>
                  </div>

                  {/* 4. Parties & Dispatch Row */}
                  <div className="border-b border-slate-300 text-[11px]">
                    {job.job_type === "PACKING" ? (
                      <>
                        <div className="grid grid-cols-2 divide-x divide-slate-300 border-b border-slate-200">
                          <div className="p-2 pl-3 flex items-start gap-2">
                            <span className="font-bold text-slate-800 w-36 shrink-0">MODULE / PRODUCT</span>
                            <span className="font-medium text-slate-900 break-words">
                              {job.module_product || "—"}
                            </span>
                          </div>
                          <div className="p-2 pl-3 flex items-start gap-2">
                            <span className="font-bold text-slate-800 w-36 shrink-0">VEHICLE TYPE</span>
                            <span className="font-medium text-slate-900 break-words">
                              {job.vehicle_type || "—"}
                            </span>
                          </div>
                        </div>
                        <div className="grid grid-cols-2 divide-x divide-slate-300 border-b border-slate-200">
                          <div className="p-2 pl-3 flex items-center">
                            <span className="font-bold text-slate-800 w-36 shrink-0">PCS FOR PACKING</span>
                            <span className="font-mono font-semibold text-slate-900">
                              {job.packing_pcs ?? "—"}
                            </span>
                          </div>
                          <div className="p-2 pl-3 flex items-center">
                            <span className="font-bold text-slate-800 w-36 shrink-0">EXPECTED PALLETS</span>
                            <span className="font-mono font-semibold text-slate-900">
                              {job.expected_pallets ?? "—"}
                            </span>
                          </div>
                        </div>
                        <div className="grid grid-cols-2 divide-x divide-slate-300 border-b border-slate-200">
                          <div className="p-2 pl-3 flex items-start gap-2">
                            <span className="font-bold text-slate-800 w-36 shrink-0">MODULE DIM (L×W×H)</span>
                            <span className="font-medium text-slate-900 break-words">
                              {job.module_dimensions || "—"}
                            </span>
                          </div>
                          <div className="p-2 pl-3 flex items-start gap-2">
                            <span className="font-bold text-slate-800 w-36 shrink-0">PALLET DIM (L×W×H)</span>
                            <span className="font-medium text-slate-900 break-words">
                              {job.pallet_dimensions || "—"}
                            </span>
                          </div>
                        </div>
                        {(job.consigner_name || job.consignee_name) && (
                          <div className="grid grid-cols-2 divide-x divide-slate-300 border-b border-slate-200">
                            <div className="p-2 pl-3 flex items-start gap-2">
                              <span className="font-bold text-slate-800 w-36 shrink-0">CONSIGNOR</span>
                              <span className="font-medium text-slate-900 break-words">
                                {job.consigner_name || job.consigner_code || "—"}
                              </span>
                            </div>
                            <div className="p-2 pl-3 flex items-start gap-2">
                              <span className="font-bold text-slate-800 w-36 shrink-0">CONSIGNEE</span>
                              <span className="font-medium text-slate-900 break-words">
                                {job.consignee_name || job.consignee_code || "—"}
                              </span>
                            </div>
                          </div>
                        )}
                        <div className="grid grid-cols-2 divide-x divide-slate-300">
                          <div className="p-2 pl-3 space-y-0.5">
                            <span className="font-bold text-slate-800 block">PACKING CONTACT & ADDRESS</span>
                            <span className="text-slate-900 block">
                              {[job.packing_contact_person, job.packing_mobile].filter(Boolean).join(" • ") || "—"}
                            </span>
                            {job.packing_address && (
                              <span className="text-slate-600 block">{job.packing_address}</span>
                            )}
                          </div>
                          <div className="p-2 pl-3 space-y-0.5">
                            <span className="font-bold text-slate-800 block">PICKUP CONTACT & ADDRESS</span>
                            <span className="text-slate-900 block">
                              {[job.pickup_contact_person, job.pickup_mobile].filter(Boolean).join(" • ") || "—"}
                            </span>
                            {job.pickup_address && (
                              <span className="text-slate-600 block">{job.pickup_address}</span>
                            )}
                          </div>
                        </div>
                      </>
                    ) : (
                      <>
                    {/* Row 1: Consignor & Consignee */}
                    <div className="grid grid-cols-2 divide-x divide-slate-300 border-b border-slate-200">
                      <div className="p-2 pl-3 flex items-start gap-2">
                        <span className="font-bold text-slate-800 w-28 shrink-0">CONSIGNOR</span>
                        <span className="font-medium text-slate-900 break-words">
                          {job.consigner_name || job.consigner_code || "—"}
                        </span>
                      </div>
                      <div className="p-2 pl-3 flex items-start gap-2">
                        <span className="font-bold text-slate-800 w-28 shrink-0">CONSIGNEE</span>
                        <span className="font-medium text-slate-900 break-words">
                          {job.consignee_name || job.consignee_code || "—"}
                        </span>
                      </div>
                    </div>

                    {/* Row 2: Job No & Vehicle Type / Scheduled Dispatch */}
                    <div className="grid grid-cols-2 divide-x divide-slate-300">
                      <div className="p-2 pl-3 flex items-center">
                        <span className="font-bold text-slate-800 w-28 shrink-0">JOB NO.</span>
                        <span className="font-bold font-mono text-slate-900">
                          {job.job_number}
                        </span>
                      </div>
                      <div className="p-2 pl-3 flex items-center">
                        <span className="font-bold text-slate-800 w-52 shrink-0">
                          {job.vehicle_type ? "VEHICLE TYPE REQUIRED" : "SCHEDULED DISPATCH DATE"}
                        </span>
                        <span className="font-mono font-medium text-slate-900">
                          {job.vehicle_type || formatDateDMY(job.expected_dispatch_date || job.job_date)}
                        </span>
                      </div>
                    </div>
                      </>
                    )}

                    {/* Row 3: Linked LR, Vehicle, Driver & Challan/Invoice */}
                    {(job.lr_number || job.vehicle_number || job.driver_name || job.challan_number || job.otc_number || job.invoice_number) && (
                      <div className="grid grid-cols-2 divide-x divide-slate-300 border-t border-slate-200 bg-slate-50/50">
                        <div className="p-2 pl-3 space-y-1">
                          <div className="flex items-center">
                            <span className="font-bold text-slate-800 w-28 shrink-0">LINKED LR NO.</span>
                            <span className="font-bold font-mono text-indigo-700">
                              {job.lr_number || "—"}
                            </span>
                          </div>
                          {(job.challan_number || job.otc_number || job.invoice_number) && (
                            <div className="flex items-center">
                              <span className="font-bold text-slate-800 w-28 shrink-0">CHALLAN / INV</span>
                              <span className="font-mono text-slate-900">
                                {[job.challan_number || job.otc_number, job.invoice_number].filter(Boolean).join(" · ")}
                              </span>
                            </div>
                          )}
                        </div>
                        <div className="p-2 pl-3 space-y-1">
                          <div className="flex items-center">
                            <span className="font-bold text-slate-800 w-36 shrink-0">ASSIGNED VEHICLE</span>
                            <span className="font-mono font-semibold text-slate-900">
                              {job.vehicle_number || "—"}
                            </span>
                          </div>
                          {(job.driver_name || job.driver_phone) && (
                            <div className="flex items-center">
                              <span className="font-bold text-slate-800 w-36 shrink-0">DRIVER</span>
                              <span className="font-medium text-slate-900">
                                {[job.driver_name, job.driver_phone].filter(Boolean).join(" · ")}
                              </span>
                            </div>
                          )}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* 5. CARGO / CONSIGNMENT DETAILS Table */}
                  <div className="border-b border-slate-300">
                    <div className="bg-slate-50 px-3 py-1 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300">
                      CARGO / CONSIGNMENT DETAILS
                    </div>
                    <div className="grid grid-cols-12 bg-[#eef4f9] border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase text-center">
                      <div className="col-span-3 py-2 px-2">
                        NO. OF PACKAGES
                      </div>
                      <div className="col-span-4 py-2 px-2">
                        PARTICULARS / CARGO DESCRIPTION
                      </div>
                      <div className="col-span-3 py-2 px-2">
                        ESTIMATED WEIGHT (MT)
                      </div>
                      <div className="col-span-2 py-2 px-2">
                        ORDER STATUS
                      </div>
                    </div>

                    <div className="grid grid-cols-12 divide-x divide-slate-300 min-h-[110px] text-xs">
                      {/* Packages */}
                      <div className="col-span-3 p-3 text-center flex flex-col justify-center">
                        <span className="font-bold text-slate-900 text-sm">
                          {job.estimated_packages !== null && job.estimated_packages !== undefined
                            ? `${job.estimated_packages} Pkgs`
                            : "—"}
                        </span>
                        {job.estimated_packages !== null && job.estimated_packages !== undefined && (
                          <span className="text-[10px] text-slate-500 mt-0.5">
                            Declared: {job.estimated_packages}
                          </span>
                        )}
                      </div>

                      {/* Cargo Description */}
                      <div className="col-span-4 p-3 flex items-center justify-center text-slate-800 break-words text-center">
                        {job.cargo_description || "—"}
                      </div>

                      {/* Weight */}
                      <div className="col-span-3 p-3 flex items-center justify-center font-mono font-bold text-slate-900 text-sm">
                        {weightDisplay}
                      </div>

                      {/* Status */}
                      <div className="col-span-2 p-3 bg-[#f0fdf4] flex items-center justify-center font-bold text-emerald-700 uppercase tracking-wide">
                        {job.status}
                      </div>
                    </div>
                  </div>

                  {/* 6. Footer 3-Column Block */}
                  <div>
                    {/* Headers */}
                    <div className="grid grid-cols-12 bg-[#eef4f9] border-b border-slate-300 divide-x divide-slate-300 text-[10px] font-bold text-slate-700 uppercase">
                      <div className="col-span-5 py-1.5 px-3">
                        SPECIAL INSTRUCTIONS
                      </div>
                      <div className="col-span-3 py-1.5 px-3">
                        BILLING CUSTOMER
                      </div>
                      <div className="col-span-4 py-1.5 px-3 text-right">
                        AUTHORIZED DISPATCHER
                      </div>
                    </div>

                    {/* Content */}
                    <div className="grid grid-cols-12 divide-x divide-slate-300 min-h-[95px] text-[11px]">
                      {/* Special Instructions */}
                      <div className="col-span-5 p-3 flex flex-col justify-between">
                        <div className="text-slate-800 break-words leading-relaxed">
                          {job.special_instructions || "None"}
                        </div>
                        <div className="text-[9.5px] text-slate-500 mt-3">
                          {jurisdictionText}
                        </div>
                      </div>

                      {/* Billing Customer */}
                      <div className="col-span-3 p-3 flex flex-col justify-between">
                        <div className="font-bold text-slate-900 text-xs break-words">
                          {job.billing_client_name || job.billing_party || "—"}
                        </div>
                        <div className="text-center mt-3">
                          <div className="text-[10px] font-bold tracking-wider text-slate-900 uppercase">
                            AT OWNER&apos;S RISK
                          </div>
                          <div className="text-[10.5px] font-bold text-slate-700 uppercase mt-0.5">
                            DISPATCH COPY
                          </div>
                        </div>
                      </div>

                      {/* Authorized Dispatcher */}
                      <div className="col-span-4 p-3 flex flex-col justify-between text-right">
                        <div>
                          <div className="font-bold text-slate-900 uppercase text-xs">
                            {companyName}
                          </div>
                          <div className="text-[10px] text-slate-600 font-medium mt-0.5">
                            {company?.signing_authority_name || "Authorized Dispatcher"}
                            {company?.signing_authority_designation ? ` (${company.signing_authority_designation})` : ""}
                          </div>
                          {company?.signature_url && (
                            <div className="flex justify-end mt-1">
                              <img
                                src={company.signature_url}
                                alt="Signing Authority"
                                crossOrigin="anonymous"
                                className="h-7 max-w-[100px] object-contain"
                              />
                            </div>
                          )}
                        </div>
                        <div className="text-[10.5px] text-slate-700 font-mono mt-3">
                          Signature: ____________________
                        </div>
                      </div>
                    </div>

                    {/* Dynamic Footer Bar */}
                    <div className="bg-black text-white text-center py-2 px-3 text-[10px] sm:text-[11px] font-medium tracking-wide">
                      This Trip Job Order is electronically generated from {issuingOfficeState}.
                    </div>
                  </div>
                </div>
              </div>
          )}
        </div>

        {/* Modal Bottom Bar (Hidden in Print) */}
        <div className="px-6 py-3 border-t border-slate-200 dark:border-[#22232E] bg-slate-50 dark:bg-[#161722] flex items-center justify-between shrink-0 no-print">
          <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
            <span>Trip Order:</span>
            <span className="font-mono font-semibold text-slate-800 dark:text-slate-200">{job.job_number}</span>
            <span>·</span>
            <span>Status:</span>
            <StatusBadge status={job.status} />
          </div>

          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={onClose}
              className="text-xs font-semibold px-4 cursor-pointer dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837]"
            >
              Close
            </Button>
          </div>
        </div>
      </div>
    </div>
  );

  return createPortal(modalNode, document.body);
}
