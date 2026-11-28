"use client";

import React, { useState, useEffect, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import {
  Truck,
  ArrowLeft,
  Printer,
  CheckCircle2,
  AlertCircle,
  Clock,
  Send,
  Mail,
  MapPin,
  Calendar,
  Building,
  User,
  ShieldCheck,
  RefreshCw,
  ExternalLink,
} from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { apiClient } from "@/lib/api-client";
import { toast } from "@/lib/toast";
import { formatDate } from "@/lib/utils";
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

function ShipmentStatusContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const lrId = searchParams.get("id") || searchParams.get("lr_id");

  const [lr, setLr] = useState<any>(null);
  const [recipientsData, setRecipientsData] = useState<RecipientsData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form State
  const [statusVal, setStatusVal] = useState<string>("Pending");
  const [remarks, setRemarks] = useState<string>("");
  const [eta, setEta] = useState<string>("");
  const [notifyBillingClient, setNotifyBillingClient] = useState<boolean>(true);
  const [notifyStaff, setNotifyStaff] = useState<boolean>(true);

  const loadData = async () => {
    if (!lrId) {
      setIsLoading(false);
      return;
    }
    try {
      setIsLoading(true);
      const [lrRes, recipRes] = await Promise.all([
        apiClient<any>(`/api/v1/transport/lrs/${lrId}`),
        apiClient<RecipientsData>(`/api/v1/transport/lrs/${lrId}/shipment-status-recipients`).catch(() => null),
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
      toast.error(err.message || "Failed to load consignment details");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [lrId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!lrId) return;

    if (!statusVal) {
      toast.error("Please select a valid shipment status.");
      return;
    }

    try {
      setIsSubmitting(true);
      const updatedLr = await apiClient<any>(`/api/v1/transport/lrs/${lrId}/shipment-status`, {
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
      toast.success(`Shipment status updated to "${statusVal}" successfully.`);
    } catch (err: any) {
      toast.error(err.message || "Failed to update shipment status.");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] space-y-3">
        <RefreshCw className="w-8 h-8 text-indigo-600 animate-spin" />
        <p className="text-sm text-slate-500 font-medium">Loading consignment tracking record...</p>
      </div>
    );
  }

  if (!lr) {
    return (
      <div className="max-w-2xl mx-auto mt-12 p-8 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl text-center space-y-4">
        <AlertCircle className="w-12 h-12 text-rose-500 mx-auto" />
        <h2 className="text-lg font-bold text-slate-900 dark:text-white">Lorry Receipt Not Found</h2>
        <p className="text-sm text-slate-500">The requested LR record could not be loaded or has an invalid reference.</p>
        <Button variant="primary" onClick={() => router.push("/transport/lr-booking")}>
          Return to LR Booking
        </Button>
      </div>
    );
  }

  const history: StatusHistoryItem[] = Array.isArray(lr.shipment_status_history)
    ? [...lr.shipment_status_history].reverse()
    : [];

  const getStatusBadge = (st: string) => {
    const s = (st || "").toLowerCase();
    if (s === "delivered") {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
          Delivered
        </span>
      );
    }
    if (s === "in transit") {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950/40 dark:text-blue-300 dark:border-blue-800">
          <span className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse"></span>
          In Transit
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800">
        <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
        Pending
      </span>
    );
  };

  const hasBillingEmail = Boolean(recipientsData?.billing_client_email);
  const staffCount = recipientsData?.staff_recipients?.length || 0;

  return (
    <div className="space-y-6 pb-12 max-w-6xl mx-auto">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-2 border-b border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => {
              if (window.opener) {
                window.close();
              } else {
                router.push("/transport/lr-booking");
              }
            }}
            className="p-2 rounded-xl border border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors text-slate-600 dark:text-slate-300 cursor-pointer"
            title="Back to LR Booking"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
                Edit LR Status
              </h1>
              <span className="px-2.5 py-0.5 rounded-md font-mono font-bold text-xs bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 border border-slate-200 dark:border-slate-700">
                #{lr.lr_number}
              </span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Consignment milestone tracking, client notification & staff alert gateway
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => window.print()}
            className="flex items-center gap-1.5"
          >
            <Printer className="w-4 h-4" />
            <span>Print Tracking</span>
          </Button>
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => {
              if (window.opener) {
                window.close();
              } else {
                router.push("/transport/lr-booking");
              }
            }}
            className="flex items-center gap-1.5"
          >
            <span>Back to Booking</span>
          </Button>
        </div>
      </div>

      {/* 1. Consignment Overview Card */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-5 shadow-2xs space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
          <span className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
            <Truck className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
            Consignment Specification
          </span>
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-500">Current Status:</span>
            {getStatusBadge(lr.shipment_status || "Pending")}
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Dispatch Date</span>
            <span className="font-semibold text-slate-800 dark:text-slate-200">
              {formatDate(lr.dispatch_date || lr.lr_date)}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">LR No.</span>
            <span className="font-mono font-bold text-slate-900 dark:text-white">
              {lr.lr_number}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">From (Origin)</span>
            <span className="font-medium text-slate-800 dark:text-slate-200">
              {lr.origin_location_display || lr.origin_city || "—"}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">To (Destination)</span>
            <span className="font-medium text-slate-800 dark:text-slate-200">
              {lr.destination_location_display || lr.destination_city || "—"}
            </span>
          </div>

          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Truck No.</span>
            <span className="font-mono font-bold text-indigo-600 dark:text-indigo-400">
              {lr.vehicle_number || "—"}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Billing Client</span>
            <span className="font-semibold text-slate-800 dark:text-slate-200 truncate block" title={lr.billing_customer_name}>
              {lr.billing_customer_name || "—"}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Consignor</span>
            <span className="font-medium text-slate-700 dark:text-slate-300 truncate block" title={lr.consigner_name}>
              {lr.consigner_name || "—"}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px] uppercase tracking-wider">Consignee</span>
            <span className="font-medium text-slate-700 dark:text-slate-300 truncate block" title={lr.consignee_name}>
              {lr.consignee_name || "—"}
            </span>
          </div>
        </div>
      </div>

      {/* 2. Status Update Form */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-6">
        <div className="pb-3 border-b border-slate-100 dark:border-slate-800">
          <h2 className="text-sm font-bold uppercase tracking-wider text-slate-800 dark:text-slate-200">
            Update Shipment Milestone
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Select the current stage, enter live checkpoint remarks, and verify automatic email notifications.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {/* Stage Dropdown */}
            <div>
              <label className="block text-xs font-bold text-slate-800 dark:text-slate-200 mb-1.5">
                Stage / Shipment Status <span className="text-red-500">*</span>
              </label>
              <select
                value={statusVal}
                onChange={(e) => setStatusVal(e.target.value)}
                className="w-full h-10 px-3 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500 shadow-2xs"
                required
              >
                <option value="Pending">Pending (Default)</option>
                <option value="In Transit">In Transit</option>
                <option value="Delivered">Delivered</option>
              </select>
            </div>

            {/* Remarks / Milestone Details */}
            <div>
              <label className="block text-xs font-bold text-slate-800 dark:text-slate-200 mb-1.5">
                Remarks / Milestone Details
              </label>
              <input
                type="text"
                placeholder="e.g. In Transit: NAGPUR / AT UNLOADING POINT"
                value={remarks}
                onChange={(e) => setRemarks(e.target.value)}
                className="w-full h-10 px-3 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500 shadow-2xs"
              />
            </div>

            {/* ETA */}
            <div>
              <label className="block text-xs font-bold text-slate-800 dark:text-slate-200 mb-1.5">
                Estimated Delivery (ETA)
              </label>
              <input
                type="date"
                value={eta}
                onChange={(e) => setEta(e.target.value)}
                className="w-full h-10 px-3 text-xs sm:text-sm font-medium rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500 shadow-2xs"
              />
            </div>
          </div>

          {/* 3. Automated Email Notification Preview Section */}
          <div className="bg-slate-50 dark:bg-slate-950/40 rounded-xl border border-slate-200 dark:border-slate-800 p-4 sm:p-5 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 border-b border-slate-200 dark:border-slate-800/80 pb-3">
              <div className="flex items-center gap-2">
                <Mail className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
                <span className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white">
                  Automated Stakeholder Email Alerts
                </span>
              </div>
              <div className="flex items-center gap-2 text-xs">
                {recipientsData?.smtp_configured ? (
                  <span className="inline-flex items-center gap-1 text-emerald-700 dark:text-emerald-400 font-medium">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    SMTP Gateway Active ({recipientsData.smtp_sender || "Configured"})
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 text-amber-600 dark:text-amber-400 font-medium">
                    <AlertCircle className="w-3.5 h-3.5" />
                    SMTP Gateway Pending
                  </span>
                )}
                <Link
                  href="/settings/email-settings"
                  target="_blank"
                  className="inline-flex items-center gap-0.5 text-indigo-600 hover:text-indigo-700 font-semibold text-xs ml-2"
                >
                  <span>Email Settings</span>
                  <ExternalLink className="w-3 h-3" />
                </Link>
              </div>
            </div>

            <p className="text-xs text-slate-500 dark:text-slate-400">
              Upon clicking Submit, an automated dispatch tracking email will be triggered to the recipients below:
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Billing Client Box */}
              <div className="p-3.5 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2 shadow-2xs">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                    <Building className="w-3.5 h-3.5 text-indigo-500" />
                    Billing Client Recipient
                  </span>
                  <label className="flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-400 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={notifyBillingClient && hasBillingEmail}
                      disabled={!hasBillingEmail}
                      onChange={(e) => setNotifyBillingClient(e.target.checked)}
                      className="rounded text-indigo-600 focus:ring-indigo-500 h-3.5 w-3.5"
                    />
                    <span>Notify Client</span>
                  </label>
                </div>

                <div className="text-xs space-y-1">
                  <div className="font-semibold text-slate-800 dark:text-slate-200">
                    {lr.billing_customer_name || "General Client"}
                  </div>
                  {hasBillingEmail ? (
                    <div className="inline-flex items-center gap-1 text-emerald-600 dark:text-emerald-400 font-mono text-[11px] bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                      <Mail className="w-3 h-3" />
                      {recipientsData?.billing_client_email}
                    </div>
                  ) : (
                    <div className="inline-flex items-center gap-1 text-amber-600 dark:text-amber-400 text-[11px]">
                      <AlertCircle className="w-3 h-3" />
                      No email configured on Billing Client master record.
                    </div>
                  )}
                </div>
              </div>

              {/* Staff Recipients Box */}
              <div className="p-3.5 bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2 shadow-2xs">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                    <User className="w-3.5 h-3.5 text-indigo-500" />
                    Internal Staff Recipients ({staffCount})
                  </span>
                  <label className="flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-400 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={notifyStaff && staffCount > 0}
                      disabled={staffCount === 0}
                      onChange={(e) => setNotifyStaff(e.target.checked)}
                      className="rounded text-indigo-600 focus:ring-indigo-500 h-3.5 w-3.5"
                    />
                    <span>Notify Staff</span>
                  </label>
                </div>

                {staffCount > 0 ? (
                  <div className="max-h-24 overflow-y-auto space-y-1 pr-1 text-xs">
                    {recipientsData?.staff_recipients.map((st) => (
                      <div
                        key={st.id}
                        className="flex items-center justify-between py-0.5 border-b border-slate-100 dark:border-slate-800 last:border-0"
                      >
                        <span className="font-medium text-slate-700 dark:text-slate-300 truncate max-w-[140px]">
                          {st.name} ({st.department || "Ops"})
                        </span>
                        <span className="font-mono text-[11px] text-slate-500 truncate max-w-[160px]">
                          {st.email}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-xs text-amber-600 dark:text-amber-400 space-y-1">
                    <div className="flex items-center gap-1">
                      <AlertCircle className="w-3.5 h-3.5" />
                      <span>No staff alert recipients configured.</span>
                    </div>
                    <Link
                      href="/settings/email-settings"
                      target="_blank"
                      className="text-indigo-600 dark:text-indigo-400 underline text-[11px] block"
                    >
                      Configure Staff Recipients in Settings &rarr;
                    </Link>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Submit Button */}
          <div className="flex items-center justify-end gap-3 pt-2">
            <Button
              type="submit"
              variant="primary"
              isLoading={isSubmitting}
              className="px-6 h-10 text-xs sm:text-sm font-semibold flex items-center gap-2 shadow-sm"
            >
              <Send className="w-4 h-4" />
              <span>Submit Status & Trigger Alerts</span>
            </Button>
          </div>
        </form>
      </div>

      {/* 4. Consignment Milestone History Table */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
          <div>
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-800 dark:text-slate-200">
              Shipment Status Update History
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Chronological log of transit milestones and email dispatch records for LR #{lr.lr_number}
            </p>
          </div>
          <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
            {history.length} {history.length === 1 ? "Update" : "Updates"}
          </span>
        </div>

        {history.length === 0 ? (
          <div className="text-center py-8 text-xs text-slate-400 space-y-1">
            <Clock className="w-6 h-6 mx-auto text-slate-300 mb-2" />
            <p className="font-semibold text-slate-600 dark:text-slate-400">No status updates recorded yet.</p>
            <p>Use the form above to record the initial transit milestone for this consignment.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-400 text-[11px] font-bold uppercase tracking-wider">
                  <th className="py-2.5 px-3">S. NO</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3">Remarks / Milestone</th>
                  <th className="py-2.5 px-3">Status Update Date</th>
                  <th className="py-2.5 px-3">Dispatch Date</th>
                  <th className="py-2.5 px-3">ETA</th>
                  <th className="py-2.5 px-3">Updated By</th>
                  <th className="py-2.5 px-3 text-right">Email Alerts</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60">
                {history.map((item, idx) => (
                  <tr
                    key={item.id || idx}
                    className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition-colors"
                  >
                    <td className="py-3 px-3 font-semibold text-slate-500">{history.length - idx}</td>
                    <td className="py-3 px-3">
                      <div className="space-y-0.5">
                        {getStatusBadge(item.status)}
                      </div>
                    </td>
                    <td className="py-3 px-3">
                      <span className="font-medium text-slate-900 dark:text-white">
                        {item.remarks || "—"}
                      </span>
                    </td>
                    <td className="py-3 px-3 text-slate-600 dark:text-slate-300 whitespace-nowrap">
                      {item.updated_at || "—"}
                    </td>
                    <td className="py-3 px-3 text-slate-600 dark:text-slate-300 whitespace-nowrap">
                      {formatDate(item.dispatch_date || lr.dispatch_date || lr.lr_date)}
                    </td>
                    <td className="py-3 px-3 text-slate-600 dark:text-slate-300 whitespace-nowrap">
                      {item.eta || lr.eta || "—"}
                    </td>
                    <td className="py-3 px-3 text-slate-600 dark:text-slate-300">
                      {item.updated_by || "Staff"}
                    </td>
                    <td className="py-3 px-3 text-right">
                      {item.email_triggered ? (
                        <span
                          className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800"
                          title={item.recipients ? `Sent to: ${item.recipients.join(", ")}` : "Dispatched"}
                        >
                          <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                          <span>Sent ({item.recipients?.length || 0})</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[11px] text-slate-400">
                          <span>Logged</span>
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default function ShipmentStatusPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center min-h-[400px]">
          <RefreshCw className="w-6 h-6 text-indigo-600 animate-spin" />
        </div>
      }
    >
      <ShipmentStatusContent />
    </Suspense>
  );
}
