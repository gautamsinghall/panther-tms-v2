"use client";

import React, { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { X, Printer, Download, Edit, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { toast } from "@/lib/toast";

export interface PrintPreviewCopyOption {
  id: string;
  label: string;
}

export interface PrintPreviewModalShellProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  docNumber: string;
  officeBadge?: React.ReactNode;
  badges?: React.ReactNode;

  // Row 2 Left: Copy selector OR custom left controls
  copyOptions?: PrintPreviewCopyOption[];
  selectedCopy?: string;
  onSelectCopy?: (id: string) => void;
  toolbarLeftExtra?: React.ReactNode;

  // Row 2 Right: Standardized actions (matching LR Print Preview layout)
  onPrint: () => void;
  onPrintAll?: () => void;
  onDownloadPdf?: () => void;
  isDownloadingPdf?: boolean;
  onDownloadAllPdf?: () => void;
  isDownloadingAllPdf?: boolean;
  extraActions?: React.ReactNode;
  onEdit?: () => void;
  editLabel?: string;
  editTitle?: string;

  // Row 3: Scrollable document canvas
  children: React.ReactNode;
  bodyRef?: React.Ref<HTMLDivElement>;

  // Row 4: Footer
  issuingOfficeName?: string | null;
  footerLeft?: React.ReactNode;

  // Optional class overrides so each document's print CSS rules keep working seamlessly
  portalClassName?: string;
  backdropClassName?: string;
  containerClassName?: string;
  bodyClassName?: string;
  modalRef?: React.Ref<HTMLDivElement>;
  tabIndex?: number;
  ariaLabelledBy?: string;
  ariaDescribedBy?: string;
  maxWidthClass?: string;
  extraStyles?: React.ReactNode;
}

/**
 * Shared high-DPI A4 PDF exporter used across print preview modals.
 * Captures the white printable sheet inside a clean light-mode clone and slices cleanly across A4 pages.
 */
export async function downloadPrintDocumentPdf(
  element: HTMLElement | null,
  fileName: string,
  options?: {
    cloneId?: string;
    marginMm?: number;
  }
): Promise<boolean> {
  if (!element) {
    toast.error("Document preview not ready for PDF export.");
    return false;
  }

  try {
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
      scrollY: 0,
      scrollX: 0,
      onclone: (clonedDoc) => {
        clonedDoc.documentElement.classList.remove("dark");
        const target = options?.cloneId
          ? clonedDoc.getElementById(options.cloneId)
          : clonedDoc.getElementById(element.id);
        if (target) {
          target.style.width = "780px";
          target.style.maxWidth = "780px";
          target.style.margin = "0 auto";
          target.style.boxShadow = "none";
          target.style.backgroundColor = "#ffffff";
          target.style.color = "#0f172a";
        }
      },
    });

    const imgData = canvas.toDataURL("image/jpeg", 0.96);
    const pdf = new jsPDF({
      orientation: "portrait",
      unit: "mm",
      format: "a4",
      compress: true,
    });
    const pdfWidth = pdf.internal.pageSize.getWidth();
    const pdfHeight = pdf.internal.pageSize.getHeight();
    const margin = options?.marginMm ?? 6;
    const renderWidth = pdfWidth - margin * 2;
    const imgHeight = (canvas.height * renderWidth) / canvas.width;
    const pageContentHeight = pdfHeight - margin * 2;

    let heightLeft = imgHeight;
    let position = margin;

    pdf.addImage(imgData, "JPEG", margin, position, renderWidth, imgHeight, undefined, "FAST");
    heightLeft -= pageContentHeight;

    while (heightLeft > 2) {
      position = margin - (imgHeight - heightLeft);
      pdf.addPage();
      pdf.addImage(imgData, "JPEG", margin, position, renderWidth, imgHeight, undefined, "FAST");
      heightLeft -= pageContentHeight;
    }

    pdf.save(fileName);
    return true;
  } catch (err) {
    console.error("Failed to generate PDF:", err);
    toast.error("PDF export failed. You can also use Print -> Save as PDF.");
    return false;
  }
}

export function PrintPreviewModalShell({
  isOpen,
  onClose,
  title,
  docNumber,
  officeBadge,
  badges,
  copyOptions,
  selectedCopy,
  onSelectCopy,
  toolbarLeftExtra,
  onPrint,
  onPrintAll,
  onDownloadPdf,
  isDownloadingPdf = false,
  onDownloadAllPdf,
  isDownloadingAllPdf = false,
  extraActions,
  onEdit,
  editLabel = "Edit",
  editTitle,
  children,
  bodyRef,
  issuingOfficeName,
  footerLeft,
  portalClassName,
  backdropClassName,
  containerClassName,
  bodyClassName,
  modalRef,
  tabIndex = -1,
  ariaLabelledBy,
  ariaDescribedBy,
  maxWidthClass = "max-w-4xl",
  extraStyles,
}: PrintPreviewModalShellProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!isOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.stopPropagation();
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose]);

  if (!mounted || !isOpen) return null;

  const isAnyDownloading = isDownloadingPdf || isDownloadingAllPdf;

  const modalNode = (
    <div
      className={cn(
        "panther-print-modal-portal fixed inset-0 z-50 flex items-center justify-center p-2 sm:p-4 overflow-y-auto print:p-0 print:m-0 print:static print:overflow-visible print:block print:inset-auto",
        portalClassName
      )}
      role="dialog"
      aria-modal="true"
      aria-labelledby={ariaLabelledBy}
      aria-describedby={ariaDescribedBy}
    >
      {/* Backdrop */}
      <div
        className={cn(
          "fixed inset-0 bg-black/60 backdrop-blur-xs transition-opacity print:hidden",
          backdropClassName
        )}
        onClick={onClose}
      />

      {extraStyles}

      {/* Modal Dialog Container (Matches LR Print Preview Shell) */}
      <div
        ref={modalRef}
        tabIndex={tabIndex}
        className={cn(
          "relative w-full max-h-[94dvh] sm:max-h-[92dvh] my-auto bg-white dark:bg-[#12131A] rounded-2xl shadow-2xl border border-slate-200 dark:border-[#22232E] overflow-hidden z-10 animate-in zoom-in-95 duration-150 flex flex-col focus:outline-none print:h-auto print:max-h-none print:shadow-none print:border-none print:w-full print:rounded-none",
          maxWidthClass,
          containerClassName
        )}
      >
        {/* Row 1: Top Header Bar (Document Title, Doc #, Office/Status Pills & Close X) */}
        <div className="px-4 sm:px-6 py-2.5 border-b border-slate-200 dark:border-[#22232E] bg-slate-50 dark:bg-[#161722] flex items-center justify-between shrink-0 no-print gap-2">
          <div className="flex items-center gap-2 flex-wrap min-w-0">
            <span className="text-xs font-bold text-slate-700 dark:text-slate-200 uppercase tracking-wider">
              {title}
            </span>
            <span className="text-slate-300 dark:text-slate-600">•</span>
            <span className="font-mono text-sm font-bold text-blue-700 dark:text-blue-400">
              {docNumber}
            </span>
            {officeBadge}
            {badges}
          </div>

          <button
            type="button"
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-slate-700 dark:text-slate-400 dark:hover:text-white hover:bg-slate-200/60 dark:hover:bg-white/10 rounded-lg transition-colors cursor-pointer shrink-0"
            title="Close preview (Esc)"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Row 2: Top Control Toolbar (Copy Selector / Left Context & Standardized Action Buttons) */}
        <div className="px-4 sm:px-6 py-2 border-b border-slate-200 dark:border-[#22232E] bg-white dark:bg-[#12131A] flex items-center justify-between shrink-0 no-print flex-wrap gap-2">
          <div className="flex items-center gap-2 flex-wrap">
            {copyOptions && copyOptions.length > 0 ? (
              <div className="flex bg-slate-100 dark:bg-[#1E1F2B] border border-slate-200 dark:border-[#2B2D3D] rounded-lg p-0.5 text-xs font-semibold">
                {copyOptions.map((copy) => (
                  <button
                    key={copy.id}
                    type="button"
                    onClick={() => onSelectCopy?.(copy.id)}
                    className={`px-2.5 py-1 rounded-md transition-colors cursor-pointer ${
                      selectedCopy === copy.id
                        ? "bg-white dark:bg-[#2B2D3D] text-slate-900 dark:text-white shadow-xs"
                        : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                    }`}
                  >
                    {copy.label}
                  </button>
                ))}
              </div>
            ) : null}
            {toolbarLeftExtra}
          </div>

          <div className="flex items-center gap-1.5 sm:gap-2 flex-wrap">
            {/* Print Current View */}
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={onPrint}
              className="text-xs font-medium h-8 gap-1.5 bg-white border-slate-300 text-slate-700 hover:bg-slate-100 dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837] shadow-2xs cursor-pointer"
              title="Print document"
            >
              <Printer className="w-3.5 h-3.5 text-slate-600 dark:text-slate-300" />
              <span>Print</span>
            </Button>

            {/* Optional Print All Copies */}
            {onPrintAll ? (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={onPrintAll}
                className="text-xs font-semibold h-8 gap-1.5 bg-indigo-50 border-indigo-200 text-indigo-700 hover:bg-indigo-100 dark:bg-indigo-950/40 dark:border-indigo-800 dark:text-indigo-300 dark:hover:bg-indigo-900/60 shadow-2xs cursor-pointer"
                title="Print all copies in one job"
              >
                <Printer className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
                <span>Print All</span>
              </Button>
            ) : null}

            {/* Download PDF */}
            {onDownloadPdf ? (
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={isAnyDownloading}
                onClick={onDownloadPdf}
                className="text-xs font-medium h-8 gap-1.5 bg-white border-slate-300 text-slate-700 hover:bg-slate-100 dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837] shadow-2xs cursor-pointer"
                title="Download as PDF"
              >
                {isDownloadingPdf ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin text-slate-600 dark:text-slate-300" />
                ) : (
                  <Download className="w-3.5 h-3.5 text-slate-600 dark:text-slate-300" />
                )}
                <span>Download PDF</span>
              </Button>
            ) : null}

            {/* Optional Download All Copies PDF */}
            {onDownloadAllPdf ? (
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={isAnyDownloading}
                onClick={onDownloadAllPdf}
                className="text-xs font-semibold h-8 gap-1.5 bg-blue-50 border-blue-200 text-blue-700 hover:bg-blue-100 dark:bg-blue-950/40 dark:border-blue-800 dark:text-blue-300 dark:hover:bg-blue-900/60 shadow-2xs cursor-pointer"
                title="Download all copies as single PDF"
              >
                {isDownloadingAllPdf ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin text-blue-600 dark:text-blue-400" />
                ) : (
                  <Download className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
                )}
                <span>{isDownloadingAllPdf ? "Downloading..." : "Download All"}</span>
              </Button>
            ) : null}

            {/* Optional Module-Specific Action (e.g. Book LR / View LR) */}
            {extraActions}

            {/* Standardized Edit Action (Matching LR Print Preview) */}
            {onEdit ? (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={onEdit}
                className="text-xs font-semibold h-8 gap-1.5 bg-amber-50 border-amber-300 text-amber-800 hover:bg-amber-100 dark:bg-amber-950/40 dark:border-amber-800 dark:text-amber-300 dark:hover:bg-amber-900/60 shadow-2xs cursor-pointer ml-0.5"
                title={editTitle || editLabel}
              >
                <Edit className="w-3.5 h-3.5 text-amber-700 dark:text-amber-400" />
                <span>{editLabel}</span>
              </Button>
            ) : null}
          </div>
        </div>

        {/* Row 3: Scrollable Printable Canvas */}
        <div
          ref={bodyRef}
          className={cn(
            "p-2 sm:p-4 bg-slate-100 dark:bg-[#0B0B0E] overflow-y-auto overflow-x-auto flex-1 [webkit-overflow-scrolling:touch] print:p-0 print:bg-white print:overflow-visible",
            bodyClassName
          )}
        >
          {children}
        </div>

        {/* Row 4: Modal Bottom Bar */}
        <div className="px-4 sm:px-6 py-2 border-t border-slate-200 dark:border-[#22232E] bg-slate-50 dark:bg-[#161722] flex items-center justify-between shrink-0 no-print flex-wrap gap-2">
          <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-2 flex-wrap">
            {footerLeft ? (
              footerLeft
            ) : issuingOfficeName ? (
              <>
                <span>Issuing Office:</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200">
                  {issuingOfficeName}
                </span>
              </>
            ) : (
              <span className="font-mono font-semibold text-slate-700 dark:text-slate-300">
                {docNumber}
              </span>
            )}
          </div>

          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={onClose}
            className="text-xs cursor-pointer dark:bg-[#1F202B] dark:border-[#2B2D3D] dark:text-slate-200 dark:hover:bg-[#262837]"
          >
            Close
          </Button>
        </div>
      </div>
    </div>
  );

  return createPortal(modalNode, document.body);
}
