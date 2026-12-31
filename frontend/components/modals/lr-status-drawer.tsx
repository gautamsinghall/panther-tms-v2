"use client";

import React, { useState, useEffect, useCallback } from "react";
import {
  Truck,
  Printer,
  CheckCircle2,
  AlertCircle,
  Clock,
  Send,
  Mail,
  RefreshCw,
  ExternalLink,
  ShieldCheck,
  Building,
} from "lucide-react";
import { EntityDrawer } from "@/components/ui/entity-drawer";
import { VehiclePlate } from "@/components/ui/vehicle-plate";
import { apiClient } from "@/lib/api-client";
import { toast } from "@/lib/toast";
import { formatDate, formatDateTime12h, cn } from "@/lib/utils";
import Link from "next/link";

interface StaffRecipientItem {
  id: number;
  name: string;
  email: string;
  department?: string | null;
  designation?: string | null;
  is_active: boolean;
}

interface RecipientsData {
  lr_id: number;
  lr_number: string;
  billing_client_name?: string | null;
  billing_client_email?: string | null;
  staff_recipients: StaffRecipientItem[];
  smtp_configured: boolean;
  smtp_sender?: string | null;
}

interface StatusHistoryItem {
  id: number;
  status: string;
  remarks: string;
  eta?: string;
  dispatch_date?: string;
  updated_at: string;
  updated_by: string;
  email_triggered: boolean;
  recipients?: string[];
}

export interface LRStatusDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  lrId?: number | string | null;
  initialLr?: any | null;
  onStatusUpdated?: (updatedLr: any) => void;
}

export function LRStatusDrawer({
  isOpen,
  onClose,
  lrId,
  initialLr,
  onStatusUpdated,
}: LRStatusDrawerProps) {
  const [lr, setLr] = useState<any>(initialLr || null);
  const [recipientsData, setRecipientsData] = useState<RecipientsData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form State
  const [statusVal, setStatusVal] = useState<string>("Pending");
  const [remarks, setRemarks] = useState<string>("");
  const [eta, setEta] = useState<string>("");
  const [notifyBillingClient, setNotifyBillingClient] = useState<boolean>(true);
  const [notifyStaff, setNotifyStaff] = useState<boolean>(true);

  const effectiveId = lrId || initialLr?.id;

  const loadData = useCallback(async () => {
    if (!effectiveId) return;
    try {
      setIsLoading(true);
      const [lrRes, recipRes] = await Promise.all([
        apiClient<any>(`/api/v1/transport/lrs/${effectiveId}`),
        apiClient<RecipientsData>(`/api/v1/transport/lrs/${effectiveId}/shipment-status-recipients`).catch(() => null),
      ]);
      setLr(lrRes);
      setRecipientsData(recipRes);
      if (lrRes?.shipment_status) {
        setStatusVal(lrRes.shipment_status);
      }
      if (lrRes?.eta) {
        setEta(lrRes.eta);
      }
    } catch (err: any) {
      toast.error(err.message || "Failed to load consignment tracking details.");
    } finally {
      setIsLoading(false);
    }
  }, [effectiveId]);

  useEffect(() => {
    if (isOpen && effectiveId) {
      loadData();
    } else {
      setRemarks("");
    }
  }, [isOpen, effectiveId, loadData]);

  useEffect(() => {
    if (initialLr) {
      setLr((prev: any) => ({ ...prev, ...initialLr }));
      if (initialLr.shipment_status) {
        setStatusVal(initialLr.shipment_status);
      }
      if (initialLr.eta) {
        setEta(initialLr.eta);
      }
    }
  }, [initialLr]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!effectiveId) return;

    if (!statusVal) {
      toast.error("Please select a valid shipment status stage.");
      return;
    }

    try {
      setIsSubmitting(true);
      const updatedLr = await apiClient<any>(`/api/v1/transport/lrs/${effectiveId}/shipment-status`, {
        method: "POST",
        body: JSON.stringify({
          status: statusVal,
          remarks: remarks.trim() || undefined,
          eta: eta.trim() || undefined,
          notify_billing_client: notifyBillingClient,
          notify_staff: notifyStaff,
        }),
      });
      setLr(updatedLr);
      setRemarks("");
      onStatusUpdated?.(updatedLr);
      toast.success(`Shipment status updated to "${statusVal}" successfully.`);
    } catch (err: any) {
      toast.error(err.message || "Failed to update shipment status.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const getStatusBadge = (st: string) => {
    const s = (st || "").toLowerCase();
    if (s === "delivered") {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
          Delivered
        </span>
      );
    }
    if (s === "in transit") {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950/40 dark:text-blue-300 dark:border-blue-800">
          <span className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse" />
          In Transit
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800">
        <span className="w-1.5 h-1.5 rounded-full bg-amber-500" />
        Pending
      </span>
    );
  };

  if (!isOpen || (!effectiveId && !lr)) return null;

  const history: StatusHistoryItem[] = Array.isArray(lr?.shipment_status_history)
    ? [...lr.shipment_status_history].reverse()
    : [];

  const hasBillingEmail = Boolean(recipientsData?.billing_client_email);
  const staffCount = recipientsData?.staff_recipients?.length || 0;

  return (
    <EntityDrawer
      isOpen={isOpen}
      onClose={onClose}
      title={lr ? `Update Shipment Status — LR #${lr.lr_number}` : "Update Shipment Status"}
      subtitle="Consignment milestone tracking, client notification & staff alert gateway"
      contextLabel="Shipment Status"
      badge="Status Tab"
      icon={Truck}
      backButtonText="Back to LRs (Keep Tab)"
      closeButtonText="Close Status"
      size="full"
      headerActions={
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-white dark:bg-[#1A1D2B] border border-slate-200/90 dark:border-slate-800 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors shadow-2xs cursor-pointer"
          >
            <Printer className="w-3.5 h-3.5 text-slate-500" />
            <span>Print Tracking</span>
          </button>
          <button
            type="button"
            onClick={loadData}
            disabled={isLoading}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-white dark:bg-[#1A1D2B] border border-slate-200/90 dark:border-slate-800 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800 disabled:opacity-50 transition-colors shadow-2xs cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-slate-500 ${isLoading ? "animate-spin" : ""}`} />
            <span>Refresh</span>
          </button>
        </div>
      }
    >
      <div className="space-y-6 printable-paper-sheet">
        {/* 1. Consignment Overview Card */}
        <div className="bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-slate-800/80 p-5 shadow-2xs space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800 gap-2">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-600 dark:text-slate-300 flex items-center gap-2">
              <Truck className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
              Consignment Specification
            </span>
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-500 dark:text-slate-400">Current Status:</span>
              {getStatusBadge(lr?.shipment_status || "Pending")}
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Dispatch Date</span>
              <span className="font-semibold text-slate-800 dark:text-slate-200">
                {lr ? formatDate(lr.dispatch_date || lr.lr_date) : "—"}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">LR No.</span>
              <span className="font-mono font-bold text-slate-900 dark:text-white">
                {lr?.lr_number || "—"}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">From (Origin)</span>
              <span className="font-medium text-slate-800 dark:text-slate-200 truncate block">
                {lr?.origin_location_display || lr?.origin_city || "—"}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">To (Destination)</span>
              <span className="font-medium text-slate-800 dark:text-slate-200 truncate block">
                {lr?.destination_location_display || lr?.destination_city || "—"}
              </span>
            </div>

            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider mb-1">Truck No.</span>
              {lr?.vehicle_number ? (
                <VehiclePlate vehicleNumber={lr.vehicle_number} source={lr.vehicle_source} />
              ) : (
                <span className="font-mono text-slate-400">—</span>
              )}
            </div>
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Billing Client</span>
              <span className="font-semibold text-slate-800 dark:text-slate-200 truncate block" title={lr?.billing_customer_name}>
                {lr?.billing_customer_name || "—"}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Consignor</span>
              <span className="font-medium text-slate-700 dark:text-slate-300 truncate block" title={lr?.consigner_name}>
                {lr?.consigner_name || "—"}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Consignee</span>
              <span className="font-medium text-slate-700 dark:text-slate-300 truncate block" title={lr?.consignee_name}>
                {lr?.consignee_name || "—"}
              </span>
            </div>
          </div>
        </div>

        {/* 2. Status Update Form Card */}
        <div className="bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-slate-800/80 p-5 sm:p-6 shadow-2xs space-y-6 print:hidden">
          <div className="pb-3 border-b border-slate-100 dark:border-slate-800">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-800 dark:text-slate-200">
              Update Shipment Milestone
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Select current delivery stage, enter live checkpoint remarks, and verify automatic email notifications.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              {/* Stage Dropdown */}
              <div>
                <label className="block text-xs font-bold text-slate-800 dark:text-slate-200 mb-1.5">
                  Stage / Shipment Status <span className="text-rose-500">*</span>
                </label>
                <select
                  value={statusVal}
                  onChange={(e) => setStatusVal(e.target.value)}
                  className="w-full h-10 px-3 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-[#181926] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 shadow-2xs"
                  required
                >
                  <option value="Pending">Pending (Default)</option>
                  <option value="In Transit">In Transit</option>
                  <option value="Delivered">Delivered</option>
                </select>
                <span className="text-[11px] text-slate-400 mt-1 block">
                  Current physical milestone of consignment
                </span>
              </div>

              {/* Edit Status / Remarks */}
              <div>
                <label className="block text-xs font-bold text-slate-800 dark:text-slate-200 mb-1.5">
                  Milestone Remarks / Checkpoint Location
                </label>
                <input
                  type="text"
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  placeholder="e.g. In Transit: NAGPUR / AT UNLOADING POINT"
                  className="w-full h-10 px-3 text-xs sm:text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-[#181926] text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 shadow-2xs"
                />
                <span className="text-[11px] text-slate-400 mt-1 block">
                  Specific transit checkpoint, hub, or delivery remark
                </span>
              </div>

              {/* ETA */}
              <div>
                <label className="block text-xs font-bold text-slate-800 dark:text-slate-200 mb-1.5">
                  Estimated Arrival (ETA)
                </label>
                <input
                  type="date"
                  value={eta}
                  onChange={(e) => setEta(e.target.value)}
                  className="w-full h-10 px-3 text-xs sm:text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-[#181926] text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 shadow-2xs"
                />
                <span className="text-[11px] text-slate-400 mt-1 block">
                  Projected date of delivery at destination
                </span>
              </div>
            </div>

            <div className="flex items-center justify-between pt-2">
              <button
                type="submit"
                disabled={isSubmitting}
                className="inline-flex items-center justify-center gap-2 px-5 py-2.5 bg-gradient-to-b from-indigo-500 to-indigo-600 border border-indigo-700/40 text-white text-xs sm:text-sm font-semibold rounded-xl shadow-2xs hover:from-indigo-400 hover:to-indigo-500 disabled:opacity-50 transition-all cursor-pointer"
              >
                {isSubmitting ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    <span>Updating Status & Triggering Emails...</span>
                  </>
                ) : (
                  <>
                    <Send className="w-4 h-4" />
                    <span>Submit & Trigger Email Alerts</span>
                  </>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* 3. Email Alert Recipients Preview Card */}
        <div className="bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-slate-800/80 p-5 shadow-2xs space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800 gap-1">
            <div className="flex items-center gap-2">
              <Mail className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                Automated Notification Gateway
              </h3>
            </div>
            <span className="text-xs text-slate-500 dark:text-slate-400">
              Preview stakeholders who will receive milestone email dispatch
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Billing Client Email Preview */}
            <div className="p-4 rounded-xl border border-slate-200/80 dark:border-slate-800 bg-slate-50/50 dark:bg-[#181926]/50 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                  <Building className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
                  Billing Customer
                </span>
                <label className="flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-400 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={notifyBillingClient}
                    onChange={(e) => setNotifyBillingClient(e.target.checked)}
                    className="rounded text-indigo-600 focus:ring-indigo-500 w-3.5 h-3.5"
                  />
                  <span>Send Alert</span>
                </label>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-900 dark:text-slate-100">
                  {recipientsData?.billing_client_name || lr?.billing_customer_name || "—"}
                </p>
                {hasBillingEmail ? (
                  <span className="inline-flex items-center gap-1 mt-1 text-xs text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-950/40 px-2 py-0.5 rounded-md border border-indigo-200/60 dark:border-indigo-800">
                    <Mail className="w-3 h-3" />
                    {recipientsData?.billing_client_email}
                  </span>
                ) : (
                  <p className="text-[11px] text-amber-600 dark:text-amber-400 mt-1 flex items-center gap-1">
                    <AlertCircle className="w-3.5 h-3.5 shrink-0" />
                    No email address configured in Billing Client profile.
                  </p>
                )}
              </div>
            </div>

            {/* Internal Staff Recipients */}
            <div className="p-4 rounded-xl border border-slate-200/80 dark:border-slate-800 bg-slate-50/50 dark:bg-[#181926]/50 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                  <ShieldCheck className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
                  Staff Alert Recipients ({staffCount})
                </span>
                <label className="flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-400 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={notifyStaff}
                    onChange={(e) => setNotifyStaff(e.target.checked)}
                    className="rounded text-indigo-600 focus:ring-indigo-500 w-3.5 h-3.5"
                  />
                  <span>Send Alert</span>
                </label>
              </div>

              {staffCount > 0 ? (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {recipientsData?.staff_recipients.map((s) => (
                    <span
                      key={s.id}
                      className="inline-flex items-center gap-1 bg-white dark:bg-[#12131A] text-slate-800 dark:text-slate-200 text-xs px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-700 shadow-2xs"
                      title={`${s.name} (${s.email})`}
                    >
                      <span className="font-semibold">{s.name}</span>
                      <span className="text-[10px] text-slate-400 font-mono">({s.email})</span>
                    </span>
                  ))}
                </div>
              ) : (
                <p className="text-[11px] text-slate-400 mt-1">
                  No staff members configured under Email Settings.{" "}
                  <Link
                    href="/settings/email-settings"
                    className="text-indigo-600 dark:text-indigo-400 hover:underline font-semibold"
                  >
                    Configure Recipients
                  </Link>
                </p>
              )}
            </div>
          </div>
        </div>

        {/* 4. Milestone History & Audit Trail Card */}
        <div className="bg-white dark:bg-[#12131A] rounded-2xl border border-slate-200/90 dark:border-slate-800/80 shadow-2xs overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
              <Clock className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
              Milestone History & Checkpoint Log ({history.length})
            </span>
            <span className="text-xs text-slate-400">Chronological consignment timeline</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead className="bg-slate-50/80 dark:bg-[#181926] text-slate-600 dark:text-slate-300 font-semibold border-b border-slate-200 dark:border-slate-800">
                <tr>
                  <th className="py-3 px-4 w-12 text-center">S. NO</th>
                  <th className="py-3 px-4">Stage</th>
                  <th className="py-3 px-4">Milestone Remarks / Checkpoint</th>
                  <th className="py-3 px-4">Status Update Date</th>
                  <th className="py-3 px-4">Dispatch Date</th>
                  <th className="py-3 px-4">ETA</th>
                  <th className="py-3 px-4 text-center">Email Alert</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60 bg-white dark:bg-[#12131A]">
                {history.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="py-12 text-center text-slate-400">
                      No status checkpoint updates recorded yet for this consignment.
                    </td>
                  </tr>
                ) : (
                  history.map((h, idx) => (
                    <tr key={idx} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-4 text-center font-mono text-slate-400">{history.length - idx}</td>
                      <td className="py-3 px-4">{getStatusBadge(h.status)}</td>
                      <td className="py-3 px-4 font-semibold text-slate-800 dark:text-slate-200">
                        {h.remarks || "Status Updated"}
                      </td>
                      <td className="py-3 px-4 text-slate-600 dark:text-slate-400 font-mono">
                        {h.updated_at ? formatDateTime12h(h.updated_at) : "—"}
                      </td>
                      <td className="py-3 px-4 text-slate-600 dark:text-slate-400 font-mono">
                        {h.dispatch_date ? formatDate(h.dispatch_date) : lr?.dispatch_date ? formatDate(lr.dispatch_date) : "—"}
                      </td>
                      <td className="py-3 px-4 text-slate-600 dark:text-slate-400 font-mono">
                        {h.eta || lr?.eta || "—"}
                      </td>
                      <td className="py-3 px-4 text-center">
                        {h.email_triggered ? (
                          <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded-full border border-emerald-200/60 dark:border-emerald-800">
                            <CheckCircle2 className="w-3 h-3" />
                            Dispatched ({h.recipients?.length || 0})
                          </span>
                        ) : (
                          <span className="text-[11px] text-slate-400 font-mono">—</span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </EntityDrawer>
  );
}
