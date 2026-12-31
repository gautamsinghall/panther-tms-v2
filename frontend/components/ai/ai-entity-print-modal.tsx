"use client";

import React, { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Loader2 } from "lucide-react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";
import { toast } from "@/lib/toast";
import { LRViewModal } from "@/components/modals/lr-view-modal";
import { HireChallanViewModal } from "@/components/modals/hire-challan-view-modal";
import { JobOrderViewModal } from "@/components/modals/job-order-view-modal";
import { TransportInvoicePrintModal } from "@/components/modals/transport-invoice-print-modal";
import { GeneralInvoicePrintModal } from "@/components/modals/general-invoice-print-modal";
import { AccountVoucherPrintModal } from "@/components/modals/account-voucher-print-modal";
import { TripAdvanceViewModal } from "@/components/modals/trip-advance-view-modal";
import { TripExpenseViewModal } from "@/components/modals/trip-expense-view-modal";
import { FastagExpenseViewModal } from "@/components/modals/fastag-expense-view-modal";
import { LoadingSlipViewModal } from "@/components/modals/loading-slip-view-modal";
import { ArrivalReportViewModal } from "@/components/modals/arrival-report-view-modal";

export type PrintableEntityType =
  | "lr"
  | "hire_challan"
  | "job"
  | "transport_invoice"
  | "general_invoice"
  | "invoice"
  | "voucher"
  | "trip_advance"
  | "trip_expense"
  | "fastag_expense"
  | "loading_slip"
  | "arrival_report";

export interface AIPrintTarget {
  print_type: PrintableEntityType;
  entity_id?: number;
  entity_number?: string;
  fallback_href?: string;
}

export interface AICardTargetInput {
  print_type?: PrintableEntityType | string;
  entity_id?: number;
  entity_number?: string;
  href?: string;
  label?: string;
  primary?: string;
}

export interface AICardContext {
  card_type?: string;
  title?: string;
  subtitle?: string;
}

function unwrapItems(res: any): any[] {
  if (Array.isArray(res)) return res;
  if (res && Array.isArray(res.items)) return res.items;
  return [];
}

/**
 * Resolves a clicked AI card action, list item, or fallback href into a concrete
 * PrintableEntityType target whenever the clicked entry represents a printable record.
 */
export function resolvePrintTarget(
  input: AICardTargetInput,
  card?: AICardContext
): AIPrintTarget | null {
  if (input.print_type) {
    return {
      print_type: input.print_type as PrintableEntityType,
      entity_id: input.entity_id,
      entity_number: input.entity_number,
      fallback_href: input.href,
    };
  }

  const href = input.href || "";
  const primary = input.primary || "";
  const label = input.label || "";
  const cardType = card?.card_type || "";
  const cardTitle = card?.title || "";

  // 1. Check explicit query parameters in href
  if (href.includes("?")) {
    try {
      const qs = href.split("?")[1]?.split("#")[0] || "";
      const params = new URLSearchParams(qs);
      const lrNum = params.get("lr_number");
      if (lrNum && !href.includes("pod-records")) {
        return { print_type: "lr", entity_number: lrNum, fallback_href: href };
      }
      const hcNum = params.get("challan_number");
      if (hcNum) {
        return { print_type: "hire_challan", entity_number: hcNum, fallback_href: href };
      }
      const jobNum = params.get("job_number");
      if (jobNum) {
        return { print_type: "job", entity_number: jobNum, fallback_href: href };
      }
      const invNum = params.get("invoice_number") || params.get("voucher_number");
      if (invNum) {
        return { print_type: "voucher", entity_number: invNum, fallback_href: href };
      }
    } catch {
      // Ignore malformed query string
    }
  }

  // 2. Card-level action fallback (legacy / cached messages without print_type)
  if (label && !href.includes("action=add")) {
    if (cardType === "lr_detail" || cardType === "lr_created") {
      const m = cardTitle.match(/LR\s*(?:Details:|Number:)?\s*([A-Za-z0-9/_-]+)/i) ||
        label.match(/LR\s+([A-Za-z0-9/_-]+)/i);
      if (m && !cardTitle.includes("Search")) {
        return { print_type: "lr", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "hire_challan_detail" || cardType === "hire_challan_created") {
      const m = cardTitle.match(/Challan:\s*([A-Za-z0-9/_-]+)/i) ||
        label.match(/Challan\s+([A-Za-z0-9/_-]+)/i);
      if (m && !cardTitle.includes("Search")) {
        return { print_type: "hire_challan", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "job_detail" || cardType === "job_created") {
      const m = cardTitle.match(/Job\s*#?([A-Za-z0-9/_-]+)/i);
      if (m && !cardTitle.includes("Search")) {
        return { print_type: "job", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "invoice_detail") {
      const m = cardTitle.match(/Invoice\s*#([A-Za-z0-9/_-]+)/i);
      if (m) {
        return { print_type: "invoice", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "trip_advance_detail") {
      const m = cardTitle.match(/Advance\s*#?([A-Za-z0-9/_-]+)/i);
      if (m) {
        return { print_type: "trip_advance", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "trip_expense_detail") {
      const m = cardTitle.match(/(?:Expense|Settlement)\s*#?([A-Za-z0-9/_-]+)/i);
      if (m) {
        return { print_type: "trip_expense", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "voucher_detail") {
      const m = cardTitle.match(/Voucher\s*#?([A-Za-z0-9/_-]+)/i);
      if (m) {
        return { print_type: "voucher", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "loading_slip_detail") {
      const m = cardTitle.match(/Loading\s+Slip\s*#?([A-Za-z0-9/_-]+)/i);
      if (m) {
        return { print_type: "loading_slip", entity_number: m[1], fallback_href: href };
      }
    }
    if (cardType === "arrival_report_detail") {
      const m = cardTitle.match(/Arrival\s+Report\s*#?([A-Za-z0-9/_-]+)/i);
      if (m) {
        return { print_type: "arrival_report", entity_number: m[1], fallback_href: href };
      }
    }
  }

  // 3. Item-level fallback matching (e.g. "Hire Memo: HC-0002", "Linked LR: LR-...")
  if (primary) {
    const mHc = primary.match(/^(?:Hire\s+Memo|Hire\s+Challan|Challan):\s*([A-Za-z0-9/_-]+)/i);
    if (mHc) {
      return { print_type: "hire_challan", entity_number: mHc[1], fallback_href: href };
    }
    const mLr = primary.match(/^(?:Linked\s+LR|Linked\s+Consignment\s*\(LR\)):\s*([A-Za-z0-9/_-]+)/i);
    if (mLr && mLr[1] !== "Direct" && mLr[1] !== "N/A") {
      return { print_type: "lr", entity_number: mLr[1], fallback_href: href };
    }
  }

  return null;
}

interface AIEntityPrintModalProps {
  target: AIPrintTarget | null;
  onClose: () => void;
}

export function AIEntityPrintModal({ target, onClose }: AIEntityPrintModalProps) {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [resolvedType, setResolvedType] = useState<PrintableEntityType | null>(null);
  const [record, setRecord] = useState<any>(null);
  const [linkedLr, setLinkedLr] = useState<any>(null);

  useEffect(() => {
    if (!target) {
      setResolvedType(null);
      setRecord(null);
      setLinkedLr(null);
      return;
    }

    let cancelled = false;
    setIsLoading(true);
    setResolvedType(null);
    setRecord(null);
    setLinkedLr(null);

    const fetchEntity = async () => {
      try {
        const { print_type, entity_id, entity_number } = target;
        const cleanNum = (entity_number || "").trim();

        if (print_type === "lr") {
          let lrData: any = null;
          if (entity_id) {
            lrData = await apiClient<any>(`/api/v1/transport/lrs/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>(`/api/v1/transport/lrs?search=${encodeURIComponent(cleanNum)}`)
            );
            lrData =
              list.find((r) => String(r.lr_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list[0] ||
              null;
          }
          if (!lrData) throw new Error(`LR ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(lrData);
            setResolvedType("lr");
          }
          return;
        }

        if (print_type === "hire_challan") {
          let hcData: any = null;
          if (entity_id) {
            hcData = await apiClient<any>(`/api/v1/transport/hire-challans/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>("/api/v1/transport/hire-challans")
            );
            hcData =
              list.find((r) => String(r.challan_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list.find((r) => String(r.challan_number).toLowerCase().includes(cleanNum.toLowerCase())) ||
              null;
          }
          if (!hcData) throw new Error(`Hire Challan ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(hcData);
            setResolvedType("hire_challan");
          }
          return;
        }

        if (print_type === "job") {
          let jobData: any = null;
          if (entity_id) {
            jobData = await apiClient<any>(`/api/v1/transport/jobs/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>(`/api/v1/transport/jobs?search=${encodeURIComponent(cleanNum)}`)
            );
            jobData =
              list.find((r) => String(r.job_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list[0] ||
              null;
          }
          if (!jobData) throw new Error(`Job Order ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(jobData);
            setResolvedType("job");
          }
          return;
        }

        if (
          print_type === "transport_invoice" ||
          print_type === "general_invoice" ||
          print_type === "invoice" ||
          print_type === "voucher"
        ) {
          let voucherData: any = null;
          if (entity_id) {
            voucherData = await apiClient<any>(`/api/v1/accounts/vouchers/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>(`/api/v1/accounts/vouchers?search=${encodeURIComponent(cleanNum)}`)
            );
            voucherData =
              list.find((r) => String(r.voucher_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list[0] ||
              null;
          }
          if (!voucherData) throw new Error(`Voucher / Invoice ${cleanNum || entity_id} not found`);

          const vType = String(voucherData.voucher_type || "").toUpperCase();
          let extraLr: any = null;
          if (vType === "TRANSPORT_INVOICE" && voucherData.lr_id) {
            try {
              extraLr = await apiClient<any>(`/api/v1/transport/lrs/${voucherData.lr_id}`);
            } catch {
              extraLr = null;
            }
          }

          if (!cancelled) {
            setRecord(voucherData);
            setLinkedLr(extraLr);
            setResolvedType(
              vType === "TRANSPORT_INVOICE"
                ? "transport_invoice"
                : vType === "GENERAL_INVOICE"
                  ? "general_invoice"
                  : "voucher"
            );
          }
          return;
        }

        if (print_type === "trip_advance") {
          let advData: any = null;
          if (entity_id) {
            advData = await apiClient<any>(`/api/v1/fleet/trip-advances/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>(
                `/api/v1/fleet/trip-advances?voucher_number=${encodeURIComponent(cleanNum)}`
              )
            );
            advData =
              list.find((r) => String(r.advance_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list[0] ||
              null;
          }
          if (!advData) throw new Error(`Trip Advance ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(advData);
            setResolvedType("trip_advance");
          }
          return;
        }

        if (print_type === "trip_expense") {
          let expData: any = null;
          if (entity_id) {
            expData = await apiClient<any>(`/api/v1/fleet/trip-expenses/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>(
                `/api/v1/fleet/trip-expenses?voucher_number=${encodeURIComponent(cleanNum)}`
              )
            );
            expData =
              list.find((r) => String(r.expense_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list[0] ||
              null;
          }
          if (!expData) throw new Error(`Trip Expense ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(expData);
            setResolvedType("trip_expense");
          }
          return;
        }

        if (print_type === "fastag_expense") {
          let feData: any = null;
          if (entity_id) {
            feData = await apiClient<any>(`/api/v1/fleet/fastag-expenses/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(
              await apiClient<any>(
                `/api/v1/fleet/fastag-expenses?voucher_number=${encodeURIComponent(cleanNum)}`
              )
            );
            feData =
              list.find((r) => String(r.expense_number).toLowerCase() === cleanNum.toLowerCase()) ||
              list[0] ||
              null;
          }
          if (!feData) throw new Error(`FASTag Expense ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(feData);
            setResolvedType("fastag_expense");
          }
          return;
        }

        if (print_type === "loading_slip") {
          let slipData: any = null;
          if (entity_id) {
            slipData = await apiClient<any>(`/api/v1/transport/loading-slips/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(await apiClient<any>("/api/v1/transport/loading-slips"));
            slipData =
              list.find((r) => String(r.slip_number).toLowerCase() === cleanNum.toLowerCase()) ||
              null;
          }
          if (!slipData) throw new Error(`Loading Slip ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(slipData);
            setResolvedType("loading_slip");
          }
          return;
        }

        if (print_type === "arrival_report") {
          let repData: any = null;
          if (entity_id) {
            repData = await apiClient<any>(`/api/v1/transport/arrival-reports/${entity_id}`);
          } else if (cleanNum) {
            const list = unwrapItems(await apiClient<any>("/api/v1/transport/arrival-reports"));
            repData =
              list.find((r) => String(r.report_number).toLowerCase() === cleanNum.toLowerCase()) ||
              null;
          }
          if (!repData) throw new Error(`Arrival Report ${cleanNum || entity_id} not found`);
          if (!cancelled) {
            setRecord(repData);
            setResolvedType("arrival_report");
          }
          return;
        }
      } catch (err: any) {
        if (!cancelled) {
          toast.error(err?.message || "Failed to load print preview");
          onClose();
        }
      } finally {
        if (!cancelled) {
          setIsLoading(false);
        }
      }
    };

    fetchEntity();
    return () => {
      cancelled = true;
    };
  }, [target, onClose]);

  if (!target) return null;

  if (isLoading) {
    if (typeof document === "undefined") return null;
    return createPortal(
      <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/50 backdrop-blur-xs">
        <div className="flex items-center gap-3 px-5 py-3.5 rounded-2xl bg-white dark:bg-[#141727] border border-slate-200 dark:border-[#262B44] shadow-xl text-xs font-semibold text-slate-800 dark:text-slate-100">
          <Loader2 className="w-4 h-4 text-indigo-600 animate-spin" />
          <span>Opening print preview{target.entity_number ? ` (${target.entity_number})` : ""}...</span>
        </div>
      </div>,
      document.body
    );
  }

  if (!record || !resolvedType) return null;

  const navigateFallback = (href?: string) => {
    const dest = target.fallback_href || href;
    onClose();
    if (dest) router.push(dest);
  };

  switch (resolvedType) {
    case "lr":
      return (
        <LRViewModal
          isOpen
          lr={record}
          onClose={onClose}
          onEdit={(lr) => {
            onClose();
            router.push(`/transport/lr-booking?lr_number=${encodeURIComponent(lr.lr_number)}`);
          }}
        />
      );
    case "hire_challan":
      return (
        <HireChallanViewModal
          isOpen
          challan={record}
          onClose={onClose}
          onEdit={() => navigateFallback("/transport/hire-challan")}
        />
      );
    case "job":
      return (
        <JobOrderViewModal
          isOpen
          job={record}
          onClose={onClose}
          onEdit={() => navigateFallback("/transport/jobs")}
        />
      );
    case "transport_invoice":
      return (
        <TransportInvoicePrintModal
          isOpen
          onClose={onClose}
          invoice={record}
          linkedLr={linkedLr}
          onEdit={() => navigateFallback("/accounts/transport-invoice")}
        />
      );
    case "general_invoice":
      return (
        <GeneralInvoicePrintModal
          isOpen
          onClose={onClose}
          invoice={record}
          onEdit={() => navigateFallback("/accounts/general-invoice")}
        />
      );
    case "voucher": {
      const vt = String(record.voucher_type || "").toUpperCase();
      const voucherTitles: Record<string, string> = {
        NORMAL_PURCHASE: "Normal Purchase Voucher",
        GENERAL_PURCHASE: "General Purchase Voucher",
        PROFORMA_INVOICE: "Proforma Invoice",
        RECEIPT_VOUCHER: "Receipt Voucher",
        PAYMENT_VOUCHER: "Payment Voucher",
        PAYMENT_ATH: "Payment Voucher (ATH)",
        PAYMENT_BTH: "Payment Voucher (BTH)",
        CONTRA_VOUCHER: "Contra Voucher",
        JOURNAL_VOUCHER: "Journal Voucher",
        DEBIT_NOTE: "Debit Note",
        CREDIT_NOTE: "Credit Note",
      };
      return (
        <AccountVoucherPrintModal
          isOpen
          onClose={onClose}
          voucher={record}
          title={voucherTitles[vt]}
          onEdit={() => navigateFallback("/accounts/vouchers")}
        />
      );
    }
    case "trip_advance":
      return (
        <TripAdvanceViewModal
          isOpen
          onClose={onClose}
          advance={record}
          onEdit={() => navigateFallback("/fleet/trip-advance")}
        />
      );
    case "trip_expense":
      return (
        <TripExpenseViewModal
          isOpen
          onClose={onClose}
          expense={record}
          onEdit={() => navigateFallback("/fleet/trip-expense")}
        />
      );
    case "fastag_expense":
      return (
        <FastagExpenseViewModal
          isOpen
          onClose={onClose}
          expense={record}
          onEdit={() => navigateFallback("/fleet/fastag-expense")}
        />
      );
    case "loading_slip":
      return (
        <LoadingSlipViewModal
          isOpen
          onClose={onClose}
          slip={record}
          onEdit={() => navigateFallback("/transport/loading-slip")}
        />
      );
    case "arrival_report":
      return (
        <ArrivalReportViewModal
          isOpen
          onClose={onClose}
          report={record}
          onEdit={() => navigateFallback("/transport/arrival-reports")}
        />
      );
    default:
      return null;
  }
}
