"use client";

import React from "react";
import {
  formatDateDMY,
  TripPrintFieldItem,
  TripPrintShell,
} from "./trip-print-shell";

export interface PODPrintRecord {
  id: number;
  pod_number: string;
  lr_id: number;
  lr_number?: string;
  delivery_date: string;
  receiver_name: string;
  receiver_phone?: string;
  received_condition: "OK" | "DAMAGED" | "SHORTAGE" | string;
  packages_delivered: number;
  document_path?: string;
  verification_status: "PENDING" | "VERIFIED" | "REJECTED" | string;
  verified_at?: string;
  remarks?: string;
}

interface PODViewModalProps {
  isOpen: boolean;
  pod: PODPrintRecord | null;
  onClose: () => void;
}

export function PODViewModal({ isOpen, pod, onClose }: PODViewModalProps) {
  if (!isOpen || !pod) return null;

  const isVerified = pod.verification_status === "VERIFIED";
  const isRejected = pod.verification_status === "REJECTED";
  const statusLabel = (pod.verification_status || "PENDING").replace(/_/g, " ");
  const statusPillClass = isRejected
    ? "bg-rose-50 text-rose-700 border-rose-200"
    : isVerified
      ? "bg-emerald-50 text-emerald-700 border-emerald-200"
      : "bg-amber-50 text-amber-700 border-amber-200";
  const statusToneText = isRejected
    ? "text-rose-700"
    : isVerified
      ? "text-emerald-700"
      : "text-amber-700";

  const statusBadge = (
    <span
      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${statusPillClass}`}
    >
      {statusLabel}
    </span>
  );

  const referencePill = (
    <span className="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
      {pod.lr_number ? `LR #${pod.lr_number}` : `LR #${pod.lr_id}`}
    </span>
  );

  const detailFields: Array<TripPrintFieldItem | false> = [
    {
      label: "Linked LR / GR No.",
      value: pod.lr_number || `LR #${pod.lr_id}`,
      mono: true,
      highlight: true,
    },
    {
      label: "Actual Delivery Date",
      value: formatDateDMY(pod.delivery_date),
      mono: true,
    },
    {
      label: "Receiver Name",
      value: pod.receiver_name || "—",
    },
    {
      label: "Receiver Phone",
      value: pod.receiver_phone || "—",
      mono: true,
    },
    {
      label: "Packages Delivered",
      value: `${pod.packages_delivered ?? 0} Pkgs`,
      mono: true,
    },
    {
      label: "Cargo Condition",
      value: pod.received_condition || "OK",
      highlight: pod.received_condition !== "OK",
    },
    {
      label: "Audit Status",
      value: statusLabel,
    },
    Boolean(pod.verified_at) && {
      label: "Verified Timestamp",
      value: formatDateDMY(pod.verified_at),
      mono: true,
    },
  ];

  const isImageAttachment = Boolean(
    pod.document_path &&
      (pod.document_path.startsWith("data:image/") ||
        /\.(png|jpe?g|webp|gif)$/i.test(pod.document_path))
  );

  return (
    <TripPrintShell
      isOpen={isOpen}
      onClose={onClose}
      topBarTitle="POD Acknowledgment"
      subBarText={`Proof of Delivery #${pod.id} · Delivered ${formatDateDMY(pod.delivery_date)}`}
      docNumber={pod.pod_number}
      docDate={pod.delivery_date}
      ribbonTitle="PROOF OF DELIVERY"
      footerDocLabel="Proof of Delivery (POD) Slip"
      copyTag="POD AUDIT COPY"
      pdfFileName={`POD_${pod.pod_number.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`}
      isVoid={isRejected}
      statusBadge={statusBadge}
      referencePill={referencePill}
      metaItems={[
        { label: "POD NUMBER", value: pod.pod_number, mono: true, colSpan: "col-span-3" },
        { label: "DELIVERY DATE", value: formatDateDMY(pod.delivery_date), mono: true, colSpan: "col-span-2" },
        { label: "LR / GR NO.", value: pod.lr_number || `LR #${pod.lr_id}`, mono: true, colSpan: "col-span-2" },
        { label: "STATUS", value: statusLabel, toneClass: `${statusToneText} uppercase`, colSpan: "col-span-2" },
      ]}
      highlightItems={[
        { label: "RECEIVER / SIGNATORY", value: pod.receiver_name || "—" },
        { label: "DELIVERY CONDITION", value: pod.received_condition || "OK" },
        { label: "PACKAGES DELIVERED", value: `${pod.packages_delivered ?? 0} Pkgs`, mono: true },
      ]}
      fields={detailFields}
      remarks={pod.remarks}
      voidMessage="REJECTED POD: Delivery acknowledgment flagged as rejected during audit."
      wordsAmount={0}
      partyName={pod.receiver_name}
    >
      <div className="border-b border-slate-300">
        <div className="bg-slate-50 px-3 py-1.5 text-[10.5px] font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 flex items-center justify-between">
          <span>DELIVERY ACKNOWLEDGMENT &amp; ATTACHMENT SUMMARY</span>
          <span className="text-[10px] font-semibold text-slate-500 normal-case">
            {pod.document_path ? "Signed POD copy attached" : "No scanned file attached"}
          </span>
        </div>

        <div className="p-3 bg-white text-[11px] space-y-2">
          <div className="grid grid-cols-3 gap-3 border border-slate-200 rounded p-2.5 bg-slate-50/50">
            <div>
              <span className="text-[9.5px] font-bold uppercase text-slate-500 block">Consignee Receiver</span>
              <span className="font-bold text-slate-900">{pod.receiver_name}</span>
              {pod.receiver_phone && <span className="block font-mono text-slate-600">{pod.receiver_phone}</span>}
            </div>
            <div>
              <span className="text-[9.5px] font-bold uppercase text-slate-500 block">Condition on Unloading</span>
              <span className="font-bold text-slate-900">{pod.received_condition}</span>
              <span className="block text-slate-600">{pod.packages_delivered} Packages Delivered</span>
            </div>
            <div>
              <span className="text-[9.5px] font-bold uppercase text-slate-500 block">Verification Status</span>
              <span className={`font-bold uppercase ${statusToneText}`}>{statusLabel}</span>
            </div>
          </div>

          {isImageAttachment && pod.document_path ? (
            <div className="border border-slate-200 rounded p-2 text-center bg-white">
              <div className="text-[9.5px] font-bold uppercase text-slate-500 mb-1.5">
                Attached Signed POD Copy
              </div>
              <img
                src={pod.document_path}
                alt={`POD ${pod.pod_number}`}
                className="max-h-[260px] mx-auto object-contain border border-slate-200 rounded"
              />
            </div>
          ) : null}
        </div>
      </div>
    </TripPrintShell>
  );
}
