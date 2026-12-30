"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock,
  ExternalLink,
  FileSpreadsheet,
  History,
  Plus,
  RefreshCw,
  RotateCcw,
  ShieldCheck,
  Trash2,
  Truck,
  Upload,
  Wallet,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { KpiCard } from "@/components/ui/kpi-card";
import { Input } from "@/components/ui/input";
import { FastagImportReportsPanel } from "@/components/fleet/fastag-import-reports";
import { apiClient } from "@/lib/api-client";
import { useIsAllOfficesViewOnly } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { cn, formatCurrency, formatDate } from "@/lib/utils";
import type {
  FastagImportBatch,
  FastagImportRow,
  FastagIssuerAccount,
  FastagReportsOverview,
} from "@/types/fastag-import";

type WorkspaceTab = "upload" | "history" | "unassigned" | "reports" | "accounts";

function toPlainError(err: any, fallback: string): string {
  const msg = String(err?.message || "").trim();
  if (!msg || (err?.status && err.status >= 500)) return fallback;
  const low = msg.toLowerCase();
  if (
    low.includes("traceback") ||
    low.includes("keyword argument") ||
    low.includes("sqlalchemy") ||
    low.includes("psycopg") ||
    low.includes("asyncpg") ||
    low.includes("api error 500")
  ) {
    return fallback;
  }
  return msg;
}

function getRowPlateKey(r: FastagImportRow): string {
  if (r.vehicle_no_norm) return r.vehicle_no_norm;
  if (r.tag_id) return `TAG:${r.tag_id.replace(/[^A-Z0-9]/gi, "").toUpperCase()}`;
  return "";
}

function rowNeedsVehicleMapping(r: FastagImportRow): boolean {
  if (["DUPLICATE_SKIPPED", "ZERO_SKIPPED", "POSTED", "REVERSED"].includes(r.status)) return false;
  if (r.company_vehicle_id) return false;
  if (["TOLL", "FEE", "TRANSFER", "DEPOSIT", "TAX_PARKED"].includes(r.row_type)) {
    return Boolean(r.vehicle_no_norm || r.tag_id);
  }
  return false;
}

function rowHasNonVehicleQuestion(r: FastagImportRow): boolean {
  if (["DUPLICATE_SKIPPED", "ZERO_SKIPPED", "POSTED", "REVERSED"].includes(r.status)) return false;
  if (r.row_type === "OTHER") return true;
  if (r.balance_chain_valid === false) return true;
  if (r.row_type === "TOLL" && r.trip_match_status === "MULTIPLE" && !r.lr_id) return true;
  return false;
}

const MAPPING_FIELDS: Array<{ key: string; label: string }> = [
  { key: "txn_datetime", label: "Transaction Date / Time" },
  { key: "vehicle_no", label: "Vehicle Number" },
  { key: "tag_id", label: "Tag ID / Tag Account No." },
  { key: "plaza_code", label: "Toll Plaza" },
  { key: "activity", label: "Transaction Type / Activity" },
  { key: "description", label: "Description / Remarks" },
  { key: "txn_id", label: "Transaction / Reference ID" },
  { key: "cr_amount", label: "Credit Amount (CR - Ignored)" },
  { key: "dr_amount", label: "Debit Amount (DR)" },
  { key: "amount", label: "Single Amount Column" },
  { key: "dr_cr", label: "Dr / Cr Indicator" },
  { key: "running_balance", label: "Running Balance" },
];

export function FastagImportWorkspace({ initialTab = "upload" }: { initialTab?: WorkspaceTab }) {
  const isAllOfficesViewOnly = useIsAllOfficesViewOnly();
  const [activeTab, setActiveTab] = useState<WorkspaceTab>(initialTab);
  const [issuerAccounts, setIssuerAccounts] = useState<FastagIssuerAccount[]>([]);
  const [selectedAccountId, setSelectedAccountId] = useState<string>("");
  const [batches, setBatches] = useState<FastagImportBatch[]>([]);
  const [activeBatch, setActiveBatch] = useState<FastagImportBatch | null>(null);
  const [overview, setOverview] = useState<FastagReportsOverview | null>(null);

  const [vehicles, setVehicles] = useState<Array<{ id: number; vehicle_number: string }>>([]);

  // Upload state
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [filePassword, setFilePassword] = useState<string>("");
  const [needsPassword, setNeedsPassword] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isPosting, setIsPosting] = useState(false);
  const [pdfPreviewConfirmed, setPdfPreviewConfirmed] = useState(false);

  // Per-row decisions & plate-level vehicle decisions on Review Screen
  const [decisions, setDecisions] = useState<Record<number, any>>({});
  const [plateDecisions, setPlateDecisions] = useState<Record<string, string>>({});

  // Inline Create Vehicle modal/form inside plate-level mapping
  const [createVehiclePlateKey, setCreateVehiclePlateKey] = useState<string | null>(null);
  const [newVehicleNumber, setNewVehicleNumber] = useState("");
  const [newVehicleType, setNewVehicleType] = useState("Commercial Truck");
  const [newVehicleCapacity, setNewVehicleCapacity] = useState("20");
  const [isCreatingVehicle, setIsCreatingVehicle] = useState(false);

  // Preview table filter
  const [previewFilter, setPreviewFilter] = useState<string>("ALL");
  const [showAllPreviewRows, setShowAllPreviewRows] = useState(false);

  // Custom Format Mapping state
  const [mappingProfileName, setMappingProfileName] = useState("");
  const [mappingHeaderIdx, setMappingHeaderIdx] = useState(0);
  const [mappingAmountStyle, setMappingAmountStyle] = useState("SEPARATE_CR_DR");
  const [mappingDateFmt, setMappingDateFmt] = useState("%d/%m/%Y %H:%M:%S");
  const [colMapping, setColMapping] = useState<Record<string, string>>({});

  // New Issuer Account Form
  const [showNewAccForm, setShowNewAccForm] = useState(false);
  const hasPromptedInitialAcc = useRef(false);
  const [newAccIssuer, setNewAccIssuer] = useState("ICICI Bank");
  const [newAccLabel, setNewAccLabel] = useState("");
  const [newAccIdentifier, setNewAccIdentifier] = useState("");
  const [newAccMode, setNewAccMode] = useState<"SHARED_POOL" | "PER_VEHICLE">("SHARED_POOL");
  const [newAccThreshold, setNewAccThreshold] = useState("5000");
  const [newAccOpeningBalance, setNewAccOpeningBalance] = useState("0");
  const [newAccOpeningType, setNewAccOpeningType] = useState<"DR" | "CR">("DR");

  // Batch Undo confirm dialog
  const [undoBatchTarget, setUndoBatchTarget] = useState<FastagImportBatch | null>(null);
  const [undoReason, setUndoReason] = useState("");

  const loadAll = useCallback(async () => {
    try {
      const [accs, batchList, ov, vehs] = await Promise.all([
        apiClient<FastagIssuerAccount[]>("/api/v1/fleet/fastag-import/issuer-accounts").catch(() => []),
        apiClient<FastagImportBatch[]>("/api/v1/fleet/fastag-import/batches").catch(() => []),
        apiClient<FastagReportsOverview>("/api/v1/fleet/fastag-import/reports/overview").catch(() => null),
        apiClient<any[]>("/api/v1/transport/company-vehicles").catch(() => []),
      ]);
      setIssuerAccounts(accs || []);
      if ((accs || []).length > 0 && !selectedAccountId) {
        setSelectedAccountId(String(accs[0].id));
      } else if ((accs || []).length === 0 && !hasPromptedInitialAcc.current) {
        hasPromptedInitialAcc.current = true;
        setShowNewAccForm(true);
      }
      setBatches(batchList || []);
      setOverview(ov);
      setVehicles(vehs || []);
    } catch {
      toast.error("Failed to load FASTag import data.");
    }
  }, [selectedAccountId]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const seedDecisionMapFromBatch = (batch: FastagImportBatch) => {
    const map: Record<number, any> = {};
    for (const r of batch.rows || []) {
      map[r.id] = {
        row_id: r.id,
        row_type: r.row_type,
        company_vehicle_id: r.company_vehicle_id ?? "",
        save_vehicle_alias: true,
        lr_id: r.lr_id ?? "",
        mark_trip_unassigned: r.trip_match_status === "UNASSIGNED",
        proof_attachment: r.proof_attachment ?? "",
        edited_amount: "",
      };
    }
    setDecisions(map);
    setPlateDecisions({});
    setCreateVehiclePlateKey(null);
    setPreviewFilter("ALL");
    setShowAllPreviewRows(false);
    setPdfPreviewConfirmed(false);
    if (batch.status === "NEEDS_MAPPING") {
      setColMapping(batch.suggested_mapping || {});
      setMappingProfileName(`${batch.issuer_name || "FASTag"} Custom Format`);
    }
  };

  const handleOpenBatch = async (batchId: number) => {
    try {
      const detail = await apiClient<FastagImportBatch>(`/api/v1/fleet/fastag-import/batches/${batchId}`);
      setActiveBatch(detail);
      seedDecisionMapFromBatch(detail);
      setActiveTab("upload");
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not load batch details."));
    }
  };

  const handleCreateIssuerAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const created = await apiClient<FastagIssuerAccount>("/api/v1/fleet/fastag-import/issuer-accounts", {
        method: "POST",
        body: JSON.stringify({
          issuer_name: newAccIssuer,
          account_label: newAccLabel || `${newAccIssuer} FASTag Wallet`,
          account_identifier: newAccIdentifier || null,
          wallet_mode: newAccMode,
          low_balance_threshold: Number(newAccThreshold || 5000),
          opening_balance: newAccMode === "SHARED_POOL" ? Number(newAccOpeningBalance || 0) : 0,
          opening_balance_type: newAccOpeningType,
        }),
      });
      toast.success("FASTag issuer account added.");
      setShowNewAccForm(false);
      setNewAccLabel("");
      setNewAccIdentifier("");
      setNewAccOpeningBalance("0");
      await loadAll();
      setSelectedAccountId(String(created.id));
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not save issuer account. Please check details and try again."));
    }
  };

  const handleUploadStatement = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedAccountId) {
      setShowNewAccForm(true);
      toast.error("Please select or create a FASTag Issuer Account before uploading.");
      return;
    }
    if (!selectedFile) {
      toast.error("Please choose a FASTag statement file (Excel, CSV, or PDF).");
      return;
    }
    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append("issuer_account_id", selectedAccountId);
      if (filePassword) formData.append("password", filePassword);
      formData.append("file", selectedFile);

      const res = await apiClient<FastagImportBatch>("/api/v1/fleet/fastag-import/upload", {
        method: "POST",
        body: formData,
      });
      setFilePassword("");
      setNeedsPassword(false);
      setActiveBatch(res);
      seedDecisionMapFromBatch(res);
      await loadAll();
      toast.success(`Loaded ${res.total_rows} statement row(s) for preview.`);
    } catch (err: any) {
      const msg = toPlainError(err, "Could not read FASTag statement file.");
      if (msg.toLowerCase().includes("password")) {
        setNeedsPassword(true);
      }
      toast.error(msg);
    } finally {
      setIsUploading(false);
    }
  };

  const handleSaveMapping = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeBatch) return;
    setIsUploading(true);
    try {
      const res = await apiClient<FastagImportBatch>(`/api/v1/fleet/fastag-import/batches/${activeBatch.id}/mapping`, {
        method: "POST",
        body: JSON.stringify({
          profile_name: mappingProfileName || "Saved Statement Format",
          header_row_index: mappingHeaderIdx,
          date_format: mappingDateFmt,
          amount_style: mappingAmountStyle,
          column_mapping: colMapping,
          save_for_account: true,
        }),
      });
      setActiveBatch(res);
      seedDecisionMapFromBatch(res);
      toast.success("Statement format saved and applied.");
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not apply column mapping."));
    } finally {
      setIsUploading(false);
    }
  };

  const updateDecision = (rowId: number, patch: Record<string, any>) => {
    setDecisions((prev) => ({
      ...prev,
      [rowId]: { ...(prev[rowId] || { row_id: rowId }), ...patch },
    }));
  };

  const buildDecisionPayload = () => {
    if (!activeBatch) return [];
    const byRowId: Record<number, any> = {};

    // 1. Plate-level vehicle mappings (one representative row per unknown plate; backend propagates across all matching rows)
    for (const grp of unknownVehiclePlates) {
      const chosenVehId = plateDecisions[grp.plateKey];
      if (!chosenVehId) continue;
      byRowId[grp.representativeRowId] = {
        row_id: grp.representativeRowId,
        company_vehicle_id: Number(chosenVehId),
        save_vehicle_alias: true,
      };
    }

    // 2. Row-specific decisions (classification, multiple-trip selection, etc.)
    for (const r of activeBatch.rows || []) {
      if (!rowHasNonVehicleQuestion(r)) continue;
      const d = decisions[r.id];
      if (!d) continue;
      const existing = byRowId[r.id] || { row_id: r.id };
      byRowId[r.id] = {
        ...existing,
        row_type: d.row_type || existing.row_type || undefined,
        lr_id: d.lr_id ? Number(d.lr_id) : null,
        mark_trip_unassigned: Boolean(d.mark_trip_unassigned),
        proof_attachment: d.proof_attachment || null,
        edited_amount: d.edited_amount ? Number(d.edited_amount) : null,
      };
    }
    return Object.values(byRowId);
  };

  const handleCreateVehicleForPlate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!createVehiclePlateKey || !newVehicleNumber.trim()) {
      toast.error("Please enter a valid vehicle number.");
      return;
    }
    setIsCreatingVehicle(true);
    try {
      const created = await apiClient<{ id: number; vehicle_number: string }>("/api/v1/transport/company-vehicles", {
        method: "POST",
        body: JSON.stringify({
          vehicle_number: newVehicleNumber.trim().toUpperCase(),
          vehicle_type: newVehicleType.trim() || "Commercial Truck",
          capacity_mt: Number(newVehicleCapacity || 0),
        }),
      });
      setVehicles((prev) =>
        prev.some((v) => v.id === created.id) ? prev : [...prev, { id: created.id, vehicle_number: created.vehicle_number }]
      );
      setPlateDecisions((prev) => ({ ...prev, [createVehiclePlateKey]: String(created.id) }));
      setCreateVehiclePlateKey(null);
      toast.success(`Vehicle ${created.vehicle_number} created and mapped to all matching rows.`);
    } catch (err: any) {
      toast.error(toPlainError(err, "Could not create vehicle. Check vehicle number and try again."));
    } finally {
      setIsCreatingVehicle(false);
    }
  };

  const handleSaveReviewAnswers = async () => {
    if (!activeBatch) return;
    const payload = buildDecisionPayload();
    if (payload.length === 0) {
      toast.info("Select vehicle mappings or review answers first.");
      return;
    }
    setIsPosting(true);
    try {
      const updated = await apiClient<FastagImportBatch>(`/api/v1/fleet/fastag-import/batches/${activeBatch.id}/review`, {
        method: "POST",
        body: JSON.stringify({ decisions: payload }),
      });
      setActiveBatch(updated);
      seedDecisionMapFromBatch(updated);
      await loadAll();
      toast.success("Review mappings saved and applied across matching rows.");
    } catch (err: any) {
      toast.error(toPlainError(err, "Could not save review mappings."));
    } finally {
      setIsPosting(false);
    }
  };

  const handleDiscardBatch = async (batchId: number) => {
    try {
      await apiClient(`/api/v1/fleet/fastag-import/batches/${batchId}`, { method: "DELETE" });
      if (activeBatch?.id === batchId) {
        setActiveBatch(null);
        setDecisions({});
        setPlateDecisions({});
      }
      await loadAll();
      toast.success("Unposted preview batch discarded.");
    } catch (err: any) {
      toast.error(toPlainError(err, "Could not discard batch."));
    }
  };

  const handlePostBatch = async () => {
    if (!activeBatch) return;
    if (activeBatch.is_pdf && !pdfPreviewConfirmed) {
      toast.error("Please confirm you have verified the PDF statement preview before posting.");
      return;
    }
    setIsPosting(true);
    try {
      const posted = await apiClient<FastagImportBatch>(`/api/v1/fleet/fastag-import/batches/${activeBatch.id}/post`, {
        method: "POST",
        body: JSON.stringify({
          confirm_pdf_preview: pdfPreviewConfirmed,
          decisions: buildDecisionPayload(),
        }),
      });
      setActiveBatch(posted);
      await loadAll();
      toast.success(`Posted ${posted.posted_count} entries to ledgers cleanly!`);
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not post entries. Please resolve pending questions and totals."));
    } finally {
      setIsPosting(false);
    }
  };

  const handleConfirmUndoBatch = async () => {
    if (!undoBatchTarget || undoReason.trim().length < 3) {
      toast.error("Please enter a short reason to reverse this batch.");
      return;
    }
    try {
      const undone = await apiClient<FastagImportBatch>(`/api/v1/fleet/fastag-import/batches/${undoBatchTarget.id}/undo`, {
        method: "POST",
        body: JSON.stringify({ reason: undoReason.trim() }),
      });
      toast.success(`Batch ${undone.batch_number} reversed cleanly. You can re-import anytime.`);
      setUndoBatchTarget(null);
      setUndoReason("");
      if (activeBatch?.id === undone.id) setActiveBatch(undone);
      await loadAll();
    } catch (e: any) {
      toast.error(toPlainError(e, "Could not reverse batch. Please try again."));
    }
  };

  const unknownVehiclePlates = React.useMemo(() => {
    if (!activeBatch || activeBatch.status !== "IN_REVIEW") return [];
    const map = new Map<
      string,
      {
        plateKey: string;
        displayLabel: string;
        rawPlate: string;
        tagId: string;
        rowCount: number;
        totalAmount: number;
        representativeRowId: number;
      }
    >();
    for (const r of activeBatch.rows || []) {
      if (!rowNeedsVehicleMapping(r)) continue;
      const key = getRowPlateKey(r);
      if (!key) continue;
      const amt = Number(r.amount || 0);
      const existing = map.get(key);
      if (existing) {
        existing.rowCount += 1;
        existing.totalAmount += amt;
      } else {
        map.set(key, {
          plateKey: key,
          displayLabel: r.vehicle_no_raw || r.tag_id || key,
          rawPlate: r.vehicle_no_raw || "",
          tagId: r.tag_id || "",
          rowCount: 1,
          totalAmount: amt,
          representativeRowId: r.id,
        });
      }
    }
    return Array.from(map.values());
  }, [activeBatch]);

  const rowSpecificReviewItems = React.useMemo(() => {
    if (!activeBatch || activeBatch.status !== "IN_REVIEW") return [];
    return (activeBatch.rows || []).filter((r) => rowHasNonVehicleQuestion(r));
  }, [activeBatch]);

  const currentPreviewBatch = activeBatch ?? (batches[0]?.status === "IN_REVIEW" ? batches[0] : null);
  const totalPendingReview =
    currentPreviewBatch && currentPreviewBatch.status === "IN_REVIEW"
      ? currentPreviewBatch.review_pending_count
      : 0;
  const unassignedTollsCount = overview?.unassigned_tolls?.length || 0;

  const newAccountFormPanel = showNewAccForm ? (
    <div className="p-4 rounded-xl bg-slate-50 dark:bg-[#1E1E24] border border-indigo-200 dark:border-indigo-900/60 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="text-xs font-semibold text-slate-800 dark:text-slate-200">
          {issuerAccounts.length === 0
            ? "First-Time Setup: Add Your FASTag Issuer Wallet Account"
            : "New FASTag Issuer Wallet Account"}
        </div>
        <Button type="button" size="sm" variant="ghost" onClick={() => setShowNewAccForm(false)}>
          Close
        </Button>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <div className="min-w-0">
          <label className="block text-[11px] font-medium mb-1">Issuer Bank / Portal</label>
          <select value={newAccIssuer} onChange={(e) => setNewAccIssuer(e.target.value)} className="w-full h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]">
            <option value="ICICI Bank">ICICI Bank</option>
            <option value="HDFC Bank">HDFC Bank</option>
            <option value="IDFC First">IDFC First</option>
            <option value="SBI">SBI FASTag</option>
            <option value="Paytm / NHAI">Paytm / IHMCL</option>
            <option value="Airtel Payments">Airtel Payments</option>
            <option value="Other">Other Issuer</option>
          </select>
        </div>
        <div className="min-w-0">
          <label className="block text-[11px] font-medium mb-1">Account Label *</label>
          <Input value={newAccLabel} onChange={(e) => setNewAccLabel(e.target.value)} placeholder="e.g. ICICI Fleet Wallet" />
        </div>
        <div className="min-w-0">
          <label className="block text-[11px] font-medium mb-1">Customer / Account ID</label>
          <Input value={newAccIdentifier} onChange={(e) => setNewAccIdentifier(e.target.value)} placeholder="Optional verification ID" />
        </div>
        <div className="min-w-0">
          <label className="block text-[11px] font-medium mb-1">Wallet Ledger Structure</label>
          <select value={newAccMode} onChange={(e) => setNewAccMode(e.target.value as any)} className="w-full h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]">
            <option value="SHARED_POOL">Single Shared Wallet (All Vehicles)</option>
            <option value="PER_VEHICLE">Per-Vehicle Wallets</option>
          </select>
        </div>
        {newAccMode === "SHARED_POOL" ? (
          <div className="min-w-0">
            <label className="block text-[11px] font-medium mb-1">Opening Balance (Rs)</label>
            <div className="flex gap-1.5">
              <Input type="number" step="0.01" min="0" value={newAccOpeningBalance} onChange={(e) => setNewAccOpeningBalance(e.target.value)} placeholder="0.00" />
              <select value={newAccOpeningType} onChange={(e) => setNewAccOpeningType(e.target.value as "DR" | "CR")} className="h-9 rounded-lg border px-1.5 text-xs bg-white dark:bg-[#17171B]">
                <option value="DR">Dr</option>
                <option value="CR">Cr</option>
              </select>
            </div>
          </div>
        ) : (
          <div className="min-w-0 flex items-center text-[11px] text-slate-600 dark:text-slate-400">
            <span>
              Vehicle opening balances sync from{" "}
              <Link href="/accounts/fastag-ledger" className="text-indigo-600 underline font-medium">
                Accounts → FASTag Ledger
              </Link>
              .
            </span>
          </div>
        )}
      </div>
      <div className="flex items-center justify-end gap-2 pt-1">
        <Button type="button" size="sm" variant="ghost" onClick={() => setShowNewAccForm(false)}>Cancel</Button>
        <Button type="button" size="sm" onClick={handleCreateIssuerAccount}>Save Account</Button>
      </div>
    </div>
  ) : null;

  return (
    <div className="space-y-5">
      {isAllOfficesViewOnly && (
        <div className="p-3.5 rounded-xl border border-amber-300 bg-amber-50 dark:bg-amber-950/30 text-amber-900 dark:text-amber-200 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0 text-amber-600" />
          <span>All Offices View-Only Mode is active. Select a specific issuing office in the top bar to add issuer accounts or upload statements.</span>
        </div>
      )}
      {/* Section Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 dark:border-[#303036] pb-3">
        {[
          { id: "upload", label: "Upload & Review", icon: Upload },
          { id: "history", label: `Import History (${batches.length})`, icon: History },
          { id: "unassigned", label: `Unassigned & Skipped (${unassignedTollsCount})`, icon: Clock },
          { id: "reports", label: "Wallets & Reports", icon: Wallet },
          { id: "accounts", label: "Issuer Accounts", icon: ShieldCheck },
        ].map((t) => {
          const Icon = t.icon;
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTab(t.id as WorkspaceTab)}
              className={cn(
                "inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-medium transition-colors",
                active
                  ? "bg-indigo-600 text-white shadow-xs"
                  : "bg-white dark:bg-[#17171B] text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-[#303036] hover:bg-slate-50 dark:hover:bg-[#1E1E24]"
              )}
            >
              <Icon className="w-3.5 h-3.5" />
              {t.label}
              {t.id === "upload" && totalPendingReview > 0 && (
                <span className="ml-1 px-1.5 py-0.2 rounded-full text-[10px] bg-amber-400 text-slate-950 font-semibold">
                  {totalPendingReview}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* TAB 1: UPLOAD, FORMAT MAPPING, PREVIEW & REVIEW QUEUE */}
      {activeTab === "upload" && (
        <div className="space-y-6">
          {/* Step 0 + Upload Card */}
          <form
            onSubmit={handleUploadStatement}
            className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5 space-y-4"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-semibold text-slate-900 dark:text-white">
                  Step 1: Select FASTag Account &amp; Upload Issuer Statement
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Upload only the FASTag portal statement (ICICI / HDFC / IDFC / SBI / Paytm etc.) here. Only Dr. (toll/debit) transactions are recorded; Cr. recharge entries are ignored. Excel / CSV is best; PDF requires one preview confirmation.
                </p>
              </div>
              <Button type="button" size="sm" variant="outline" onClick={() => setShowNewAccForm((v) => !v)}>
                <Plus className="w-3.5 h-3.5 mr-1" /> Add Issuer Account
              </Button>
            </div>

            {newAccountFormPanel}

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-3 items-end">
              <div className="lg:col-span-4 min-w-0">
                <label className="block text-xs font-medium mb-1">FASTag Issuer Account (Mandatory) *</label>
                <select
                  value={selectedAccountId}
                  onChange={(e) => setSelectedAccountId(e.target.value)}
                  className="w-full min-w-0 h-10 rounded-xl border border-slate-200 dark:border-[#303036] bg-white dark:bg-[#101013] px-3 text-xs truncate"
                >
                  <option value="">Select FASTag Issuer Account...</option>
                  {issuerAccounts.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.issuer_name} — {a.account_label} ({a.wallet_mode === "PER_VEHICLE" ? "Per-Vehicle" : "Shared Pool"} · Bal {formatCurrency(Number(a.ledger_balance))})
                    </option>
                  ))}
                </select>
              </div>
              <div className={cn("lg:col-span-5 min-w-0", needsPassword && "lg:col-span-3")}>
                <label className="block text-xs font-medium mb-1">Statement File (.xlsx, .xls, .csv, .pdf)</label>
                <input
                  type="file"
                  accept=".xlsx,.xls,.csv,.pdf"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="block w-full min-w-0 text-xs text-slate-600 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-medium file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
                />
              </div>
              {needsPassword && (
                <div className="lg:col-span-2 min-w-0">
                  <label className="block text-xs font-medium mb-1">File Password</label>
                  <Input
                    type="password"
                    value={filePassword}
                    onChange={(e) => setFilePassword(e.target.value)}
                    placeholder="Used once, not saved"
                  />
                </div>
              )}
              <div className="lg:col-span-3 min-w-0 flex justify-end">
                <Button type="submit" disabled={isUploading} className="w-full whitespace-nowrap">
                  <Upload className="w-4 h-4 mr-1.5 shrink-0" />
                  {isUploading ? "Reading File..." : "Preview Statement"}
                </Button>
              </div>
            </div>
          </form>

          {/* Column Mapping Screen if Unknown / Changed Statement Format */}
          {activeBatch && activeBatch.status === "NEEDS_MAPPING" && (
            <form onSubmit={handleSaveMapping} className="bg-amber-50/70 dark:bg-amber-950/20 rounded-2xl border border-amber-300 p-5 space-y-4">
              <div>
                <h3 className="text-base font-semibold text-slate-900 dark:text-white flex items-center gap-2">
                  <FileSpreadsheet className="w-4 h-4 text-amber-600" />
                  Map Statement Columns (One-Time Setup)
                </h3>
                <p className="text-xs text-slate-600 dark:text-slate-300 mt-0.5">
                  This file format was not recognized automatically. Confirm how your columns map below — we will remember it for future uploads of this format.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <div>
                  <label className="block text-xs font-medium mb-1">Format Name</label>
                  <Input value={mappingProfileName} onChange={(e) => setMappingProfileName(e.target.value)} required />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Amount Column Style</label>
                  <select value={mappingAmountStyle} onChange={(e) => setMappingAmountStyle(e.target.value)} className="w-full h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]">
                    <option value="SEPARATE_CR_DR">Separate Credit (CR) &amp; Debit (DR) Columns</option>
                    <option value="SINGLE_SIGNED">Single Signed Amount (+/-)</option>
                    <option value="AMOUNT_DR_CR_COL">Single Amount + Dr/Cr Column</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Header Row Number (0-based)</label>
                  <Input type="number" min={0} value={mappingHeaderIdx} onChange={(e) => setMappingHeaderIdx(Number(e.target.value))} />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3">
                {MAPPING_FIELDS.map((mf) => (
                  <div key={mf.key}>
                    <label className="block text-[11px] font-medium mb-1">{mf.label}</label>
                    <select
                      value={colMapping[mf.key] || ""}
                      onChange={(e) => setColMapping((p) => ({ ...p, [mf.key]: e.target.value }))}
                      className="w-full h-9 rounded-lg border px-2 text-xs bg-white dark:bg-[#17171B]"
                    >
                      <option value="">-- Not in file --</option>
                      {activeBatch.detected_headers.map((h) => (
                        <option key={h} value={h}>{h}</option>
                      ))}
                    </select>
                  </div>
                ))}
              </div>

              {activeBatch.sample_raw_rows.length > 0 && (
                <div className="overflow-x-auto bg-white dark:bg-[#17171B] rounded-xl border p-3">
                  <div className="text-[11px] font-medium text-slate-500 mb-2">Sample Rows from File</div>
                  <table className="w-full text-[11px]">
                    <thead>
                      <tr className="border-b text-left">
                        {activeBatch.detected_headers.map((h, i) => <th key={i} className="py-1 px-2">{h}</th>)}
                      </tr>
                    </thead>
                    <tbody>
                      {activeBatch.sample_raw_rows.slice(0, 4).map((r, ri) => (
                        <tr key={ri} className="border-b last:border-0">
                          {r.map((c: any, ci: number) => <td key={ci} className="py-1 px-2 text-slate-600">{String(c ?? "")}</td>)}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="flex justify-end">
                <Button type="submit" disabled={isUploading}>Save Format &amp; Preview Rows</Button>
              </div>
            </form>
          )}

          {/* Active Batch Preview, Review Queue & Result Screen */}
          {activeBatch && activeBatch.status !== "NEEDS_MAPPING" && (() => {
            const adjDrTotal = Number(activeBatch.adjustment_dr_total || 0);
            const adjRowsCount = activeBatch.adjustment_dr_rows || 0;
            const mappedPlateCount = unknownVehiclePlates.filter((p) => Boolean(plateDecisions[p.plateKey])).length;
            const filteredPreviewRows = (activeBatch.rows || []).filter((r) => {
              if (previewFilter === "ADJUSTMENTS") return r.row_type !== "TOLL" && !["DUPLICATE_SKIPPED", "ZERO_SKIPPED"].includes(r.status);
              if (previewFilter === "TOLL") return r.row_type === "TOLL" && !["DUPLICATE_SKIPPED", "ZERO_SKIPPED"].includes(r.status);
              if (previewFilter === "NEEDS_REVIEW") return r.status === "NEEDS_REVIEW";
              if (previewFilter === "SKIPPED") return ["DUPLICATE_SKIPPED", "ZERO_SKIPPED"].includes(r.status);
              return true;
            });

            return (
            <div className="space-y-5">
              {/* Summary Cards */}
              <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-5 gap-3">
                <KpiCard title="Total Dr. Rows" value={activeBatch.total_rows} subtext={`${activeBatch.duplicate_skipped_count} dup · ${activeBatch.zero_amount_skipped_count} zero skipped`} />
                <KpiCard title="Tolls to Post" value={formatCurrency(Number(activeBatch.toll_total))} subtext={`${activeBatch.toll_rows} toll crossings`} />
                <KpiCard
                  title="Fees & Other Dr."
                  value={`${adjRowsCount} rows`}
                  subtext={`DR ${formatCurrency(adjDrTotal)}`}
                />
                <KpiCard
                  title="Needs Review"
                  value={activeBatch.review_pending_count}
                  subtext={`${activeBatch.unknown_vehicle_count} unknown vehicles · ${activeBatch.unassigned_trip_count} unassigned trips`}
                />
                <KpiCard
                  title="Statement Check"
                  value={activeBatch.reconciliation_passed ? "Matched" : "Mismatch"}
                  subtext={activeBatch.reconciliation_message || ""}
                />
              </div>

              {/* Statement Debit Totals Bar */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-slate-50 dark:bg-[#1E1E24] rounded-xl border border-slate-200 dark:border-[#303036] px-4 py-3 text-xs">
                <div>
                  <span className="text-slate-500 block text-[11px]">Statement Total Debit (DR) to Record</span>
                  <span className="font-bold text-rose-700 dark:text-rose-400">
                    {formatCurrency(Number(activeBatch.parsed_dr_total))}
                  </span>
                  {activeBatch.footer_dr_total !== null && activeBatch.footer_dr_total !== undefined && (
                    <span className="ml-1.5 text-[10px] text-slate-500">(Footer {formatCurrency(Number(activeBatch.footer_dr_total))})</span>
                  )}
                </div>
                <div>
                  <span className="text-slate-500 block text-[11px]">Postable vs Skipped (Cr. rows ignored)</span>
                  <span className="font-semibold text-slate-800 dark:text-slate-200">
                    {activeBatch.total_rows - activeBatch.duplicate_skipped_count - activeBatch.zero_amount_skipped_count} postable · {activeBatch.zero_amount_skipped_count} zero · {activeBatch.duplicate_skipped_count} dup
                  </span>
                </div>
              </div>

              {/* Balance Mismatch Stopper */}
              {!activeBatch.reconciliation_passed && (
                <div className="p-4 rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/30 text-rose-900 dark:text-rose-200 text-xs flex items-start gap-2.5">
                  <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0 text-rose-600" />
                  <div>
                    <div className="font-semibold">Totals / Balance Check Failed — Posting Blocked</div>
                    <div>{activeBatch.reconciliation_message}</div>
                  </div>
                </div>
              )}

              {/* Result Screen when POSTED */}
              {activeBatch.status === "POSTED" && (
                <div className="p-5 rounded-2xl border border-emerald-300 bg-emerald-50/70 dark:bg-emerald-950/20 space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2 text-emerald-900 dark:text-emerald-200 font-semibold text-sm">
                      <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                      Batch {activeBatch.batch_number} Posted Atomically ({activeBatch.posted_count} entries created, {activeBatch.duplicate_skipped_count} duplicates skipped)
                    </div>
                    {activeBatch.wallet_balance_after !== null && activeBatch.wallet_balance_after !== undefined && (
                      <div className="text-xs font-semibold text-emerald-800 dark:text-emerald-300">
                        Wallet Balance After Import:{" "}
                        {Number(activeBatch.wallet_balance_after) < 0
                          ? `-${formatCurrency(Math.abs(Number(activeBatch.wallet_balance_after)))}`
                          : formatCurrency(Number(activeBatch.wallet_balance_after))}
                      </div>
                    )}
                  </div>
                  <div className="flex flex-wrap gap-2 text-xs">
                    <Link href="/accounts/fastag-ledger" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border text-slate-700 hover:bg-slate-50">
                      FASTag Wallet Ledger <ExternalLink className="w-3 h-3" />
                    </Link>
                    <Link href="/reports/daybook" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border text-slate-700 hover:bg-slate-50">
                      Daybook <ExternalLink className="w-3 h-3" />
                    </Link>
                    <Link href="/reports/trial-balance" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border text-slate-700 hover:bg-slate-50">
                      Trial Balance <ExternalLink className="w-3 h-3" />
                    </Link>
                    <Link href="/reports/profit-loss" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border text-slate-700 hover:bg-slate-50">
                      Profit &amp; Loss <ExternalLink className="w-3 h-3" />
                    </Link>
                    <Link href="/reports/balance-sheet" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border text-slate-700 hover:bg-slate-50">
                      Balance Sheet <ExternalLink className="w-3 h-3" />
                    </Link>
                    <Link href="/fleet/truck-pnl" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border text-slate-700 hover:bg-slate-50">
                      Truck-Wise P&amp;L <ExternalLink className="w-3 h-3" />
                    </Link>
                  </div>
                </div>
              )}

              {/* Doubtful Items — Plate-Level Vehicle Mapping + Row-Specific Questions */}
              {activeBatch.status === "IN_REVIEW" && (unknownVehiclePlates.length > 0 || rowSpecificReviewItems.length > 0) && (
                <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-amber-300 dark:border-amber-800 p-5 space-y-5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                        Resolve Doubtful Items ({unknownVehiclePlates.length} vehicle{unknownVehiclePlates.length === 1 ? "" : "s"} · {rowSpecificReviewItems.length} row question{rowSpecificReviewItems.length === 1 ? "" : "s"})
                      </h3>
                      <p className="text-xs text-slate-500">
                        Map each unknown plate once (applies to all its rows and saves for future imports), and answer remaining source/trip questions.
                      </p>
                    </div>
                    <Button type="button" size="sm" variant="outline" disabled={isPosting} onClick={handleSaveReviewAnswers}>
                      Save Review Decisions
                    </Button>
                  </div>

                  {/* Section A: Plate-Level Vehicle Mapping */}
                  {unknownVehiclePlates.length > 0 && (
                    <div className="space-y-2.5">
                      <div className="flex items-center justify-between text-xs font-semibold text-slate-800 dark:text-slate-200">
                        <span className="flex items-center gap-1.5">
                          <Truck className="w-4 h-4 text-amber-600" />
                          Unknown Vehicles / Plates ({unknownVehiclePlates.length} unique · {mappedPlateCount}/{unknownVehiclePlates.length} mapped)
                        </span>
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                        {unknownVehiclePlates.map((grp) => {
                          const selectedVehId = plateDecisions[grp.plateKey] || "";
                          const isCreatingThis = createVehiclePlateKey === grp.plateKey;
                          return (
                            <div key={grp.plateKey} className="p-3 rounded-xl border border-slate-200 dark:border-[#303036] bg-slate-50/70 dark:bg-[#1E1E24] space-y-2 text-xs">
                              <div className="flex items-center justify-between gap-2">
                                <div>
                                  <span className="font-bold text-slate-900 dark:text-white">{grp.displayLabel}</span>
                                  {grp.tagId && grp.rawPlate && (
                                    <span className="ml-1.5 text-[10px] text-slate-500">Tag {grp.tagId}</span>
                                  )}
                                  <div className="text-[11px] text-slate-500">
                                    Applies to <span className="font-semibold text-slate-700 dark:text-slate-300">{grp.rowCount}</span> row{grp.rowCount === 1 ? "" : "s"} · {formatCurrency(grp.totalAmount)}
                                  </div>
                                </div>
                                {selectedVehId && (
                                  <Badge variant="success">Mapped</Badge>
                                )}
                              </div>
                              <div className="flex flex-wrap items-center gap-2">
                                <select
                                  value={selectedVehId}
                                  onChange={(e) => setPlateDecisions((prev) => ({ ...prev, [grp.plateKey]: e.target.value }))}
                                  className="flex-1 min-w-[160px] h-9 rounded-lg border px-2 bg-white dark:bg-[#17171B]"
                                >
                                  <option value="">Map plate to Fleet Vehicle...</option>
                                  {vehicles.map((v) => (
                                    <option key={v.id} value={v.id}>{v.vehicle_number}</option>
                                  ))}
                                </select>
                                <Button
                                  type="button"
                                  size="sm"
                                  variant="outline"
                                  onClick={() => {
                                    if (isCreatingThis) {
                                      setCreateVehiclePlateKey(null);
                                    } else {
                                      setCreateVehiclePlateKey(grp.plateKey);
                                      setNewVehicleNumber((grp.rawPlate || grp.displayLabel || "").toUpperCase());
                                      setNewVehicleType("Commercial Truck");
                                      setNewVehicleCapacity("20");
                                    }
                                  }}
                                >
                                  <Plus className="w-3.5 h-3.5 mr-1" /> Create Vehicle
                                </Button>
                              </div>
                              {isCreatingThis && (
                                <div className="p-2.5 rounded-lg border border-indigo-200 dark:border-indigo-900 bg-white dark:bg-[#17171B] space-y-2">
                                  <div className="text-[11px] font-semibold text-indigo-700 dark:text-indigo-300">
                                    Quick Add Company Vehicle
                                  </div>
                                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                                    <Input
                                      value={newVehicleNumber}
                                      onChange={(e) => setNewVehicleNumber(e.target.value.toUpperCase())}
                                      placeholder="Vehicle No."
                                    />
                                    <Input
                                      value={newVehicleType}
                                      onChange={(e) => setNewVehicleType(e.target.value)}
                                      placeholder="Type (e.g. 32ft MXL)"
                                    />
                                    <Input
                                      type="number"
                                      step="0.1"
                                      min="0"
                                      value={newVehicleCapacity}
                                      onChange={(e) => setNewVehicleCapacity(e.target.value)}
                                      placeholder="Capacity MT"
                                    />
                                  </div>
                                  <div className="flex justify-end gap-1.5">
                                    <Button type="button" size="sm" variant="ghost" onClick={() => setCreateVehiclePlateKey(null)}>
                                      Cancel
                                    </Button>
                                    <Button type="button" size="sm" disabled={isCreatingVehicle} onClick={handleCreateVehicleForPlate}>
                                      {isCreatingVehicle ? "Creating..." : "Create & Map"}
                                    </Button>
                                  </div>
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Section B: Row-Specific Questions (Classification, Multi-Trip, Balance Mismatch) */}
                  {rowSpecificReviewItems.length > 0 && (
                  <div className="space-y-3">
                    <div className="text-xs font-semibold text-slate-800 dark:text-slate-200">
                      Row-Specific Questions ({rowSpecificReviewItems.length})
                    </div>
                    {rowSpecificReviewItems.map((r: FastagImportRow) => {
                        const d = decisions[r.id] || {};
                        return (
                          <div key={r.id} className="p-3.5 rounded-xl border border-slate-200 dark:border-[#303036] bg-slate-50/70 dark:bg-[#1E1E24] space-y-2.5 text-xs">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <div>
                                <span className="font-semibold text-slate-900 dark:text-white">Row #{r.row_number}</span> · {formatDate(r.txn_date || "")} ·{" "}
                                <span className="font-medium">{r.matched_vehicle_number || r.vehicle_no_raw || r.tag_id || "No Vehicle"}</span> · {r.plaza_code || r.description || r.activity}
                              </div>
                              <div className="font-bold text-indigo-600 dark:text-indigo-400">
                                {r.dr_cr} {formatCurrency(Number(r.amount))}
                              </div>
                            </div>
                            <div className="text-amber-700 dark:text-amber-300 font-medium">{r.review_question}</div>

                            <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                              {/* Unclassified Row Question */}
                              {r.row_type === "OTHER" && (
                                <select
                                  value={d.row_type || "OTHER"}
                                  onChange={(e) => updateDecision(r.id, { row_type: e.target.value })}
                                  className="h-9 rounded-lg border px-2 bg-white dark:bg-[#17171B]"
                                >
                                  <option value="OTHER">Classify Row...</option>
                                  <option value="TOLL">Toll Expense</option>
                                  <option value="FEE">Issuer Fee / Charges</option>
                                  <option value="TRANSFER">Inter-Vehicle Transfer</option>
                                  <option value="DEPOSIT">Security Deposit</option>
                                </select>
                              )}

                              {/* Multiple Trip Question */}
                              {r.trip_match_status === "MULTIPLE" && (
                                <select
                                  value={d.mark_trip_unassigned ? "__UNASSIGNED__" : (d.lr_id || "")}
                                  onChange={(e) =>
                                    e.target.value === "__UNASSIGNED__"
                                      ? updateDecision(r.id, { lr_id: "", mark_trip_unassigned: true })
                                      : updateDecision(r.id, { lr_id: e.target.value, mark_trip_unassigned: false })
                                  }
                                  className="h-9 rounded-lg border px-2 bg-white dark:bg-[#17171B]"
                                >
                                  <option value="">Select Trip (LR)...</option>
                                  {(r.candidate_trip_ids || []).map((t) => (
                                    <option key={t.lr_id} value={t.lr_id}>{t.lr_number} ({t.lr_date})</option>
                                  ))}
                                  <option value="__UNASSIGNED__">I don&apos;t know / Leave Unassigned</option>
                                </select>
                              )}
                            </div>
                          </div>
                        );
                      })}
                  </div>
                  )}
                </div>
              )}

              {/* Preview Table of All Rows */}
              <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                      Statement Preview — {activeBatch.file_name} ({activeBatch.batch_number})
                    </h3>
                    <p className="text-xs text-slate-500">
                      Review rows before atomic posting. Duplicate and zero-amount rows are highlighted cleanly.
                    </p>
                  </div>
                  {activeBatch.status === "IN_REVIEW" && (
                    <div className="flex flex-wrap items-center gap-2.5">
                      {activeBatch.is_pdf && (
                        <label className="inline-flex items-center gap-2 text-xs font-medium text-amber-800 dark:text-amber-300 bg-amber-50 px-3 py-1.5 rounded-lg border border-amber-300">
                          <input
                            type="checkbox"
                            checked={pdfPreviewConfirmed}
                            onChange={(e) => setPdfPreviewConfirmed(e.target.checked)}
                          />
                          I confirmed all PDF rows &amp; totals
                        </label>
                      )}
                      <Button type="button" variant="outline" size="sm" onClick={() => handleDiscardBatch(activeBatch.id)}>
                        <Trash2 className="w-3.5 h-3.5 mr-1 text-rose-600" /> Discard Preview
                      </Button>
                      <Button onClick={handlePostBatch} disabled={isPosting || !activeBatch.reconciliation_passed}>
                        {isPosting ? "Posting Entries..." : "Post All Entries"}
                        <ArrowRight className="w-4 h-4 ml-1.5" />
                      </Button>
                    </div>
                  )}
                </div>

                {/* Filter pills */}
                <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                  {[
                    { id: "ALL", label: `All (${activeBatch.rows.length})` },
                    { id: "TOLL", label: `Tolls (${activeBatch.toll_rows})` },
                    { id: "ADJUSTMENTS", label: `Fees & Other Dr. (${adjRowsCount})` },
                    { id: "NEEDS_REVIEW", label: `Needs Review (${activeBatch.rows.filter((r) => r.status === "NEEDS_REVIEW").length})` },
                    { id: "SKIPPED", label: `Skipped (${activeBatch.duplicate_skipped_count + activeBatch.zero_amount_skipped_count})` },
                  ].map((f) => (
                    <button
                      key={f.id}
                      type="button"
                      onClick={() => { setPreviewFilter(f.id); setShowAllPreviewRows(false); }}
                      className={cn(
                        "px-2.5 py-1 rounded-lg border font-medium transition-colors",
                        previewFilter === f.id
                          ? "bg-indigo-600 text-white border-indigo-600"
                          : "bg-slate-50 dark:bg-[#1E1E24] text-slate-600 dark:text-slate-300 border-slate-200 dark:border-[#303036]"
                      )}
                    >
                      {f.label}
                    </button>
                  ))}
                </div>

                <div className="overflow-x-auto max-h-[420px]">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 dark:border-[#303036] text-left text-slate-500 uppercase">
                        <th className="py-2 px-2">#</th>
                        <th className="py-2 px-2">Date</th>
                        <th className="py-2 px-2">Vehicle</th>
                        <th className="py-2 px-2">Plaza / Description</th>
                        <th className="py-2 px-2">Type</th>
                        <th className="py-2 px-2 text-right">Amount</th>
                        <th className="py-2 px-2">Trip</th>
                        <th className="py-2 px-2">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                      {(showAllPreviewRows ? filteredPreviewRows : filteredPreviewRows.slice(0, 200)).map((r) => {
                        const pk = getRowPlateKey(r);
                        const mappedPlateVehId = pk ? plateDecisions[pk] : "";
                        const mappedPlateVeh = mappedPlateVehId ? vehicles.find((v) => String(v.id) === mappedPlateVehId) : null;
                        return (
                        <tr
                          key={r.id}
                          className={cn(
                            r.balance_chain_valid === false && "bg-rose-50 dark:bg-rose-950/30",
                            r.status === "DUPLICATE_SKIPPED" && "opacity-60"
                          )}
                        >
                          <td className="py-2 px-2">{r.row_number}</td>
                          <td className="py-2 px-2 whitespace-nowrap">{formatDate(r.txn_date || "")}</td>
                          <td className="py-2 px-2 font-medium">
                            {r.matched_vehicle_number || mappedPlateVeh?.vehicle_number || r.vehicle_no_raw || "-"}
                          </td>
                          <td className="py-2 px-2 max-w-[260px] truncate" title={r.description || r.plaza_code || ""}>
                            {r.plaza_code || r.description || "-"}
                          </td>
                          <td className="py-2 px-2">{r.row_type}</td>
                          <td className="py-2 px-2 text-right font-medium">
                            {r.dr_cr} {formatCurrency(Number(r.amount))}
                          </td>
                          <td className="py-2 px-2 text-slate-600">
                            {r.matched_lr_number || (r.trip_match_status === "UNASSIGNED" ? "Unassigned Trip" : "-")}
                            {r.voucher_number && <div className="text-[10px] text-indigo-600">{r.voucher_number}</div>}
                          </td>
                          <td className="py-2 px-2">
                            <Badge
                              variant={
                                r.status === "POSTED"
                                  ? "success"
                                  : r.status === "NEEDS_REVIEW"
                                  ? "warning"
                                  : r.status === "DUPLICATE_SKIPPED"
                                  ? "secondary"
                                  : "neutral"
                              }
                            >
                              {r.status.replace(/_/g, " ")}
                            </Badge>
                          </td>
                        </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
                {!showAllPreviewRows && filteredPreviewRows.length > 200 && (
                  <div className="flex justify-center pt-1">
                    <Button type="button" size="sm" variant="outline" onClick={() => setShowAllPreviewRows(true)}>
                      Show all {filteredPreviewRows.length} rows
                    </Button>
                  </div>
                )}
              </div>
            </div>
            );
          })()}
        </div>
      )}

      {/* TAB 2: IMPORT HISTORY & UNDO */}
      {activeTab === "history" && (
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-semibold text-slate-900 dark:text-white">Import Batches History</h3>
            <Button variant="outline" size="sm" onClick={loadAll}>
              <RefreshCw className="w-3.5 h-3.5 mr-1.5" /> Refresh
            </Button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left text-slate-500 uppercase">
                  <th className="py-2.5 px-3">Batch #</th>
                  <th className="py-2.5 px-3">Account &amp; File</th>
                  <th className="py-2.5 px-3">Uploaded By</th>
                  <th className="py-2.5 px-3 text-right">Tolls</th>
                  <th className="py-2.5 px-3 text-right">Posted / Skipped</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {batches.length === 0 && (
                  <tr><td colSpan={7} className="py-8 text-center text-slate-500">No statements uploaded yet.</td></tr>
                )}
                {batches.map((b) => (
                  <tr key={b.id}>
                    <td className="py-2.5 px-3 font-medium">{b.batch_number}</td>
                    <td className="py-2.5 px-3">
                      <div className="font-medium text-slate-900 dark:text-white">{b.file_name}</div>
                      <div className="text-[11px] text-slate-500">{b.issuer_account_label} · {b.file_type}</div>
                    </td>
                    <td className="py-2.5 px-3">{b.uploaded_by_name || "-"}</td>
                    <td className="py-2.5 px-3 text-right">{formatCurrency(Number(b.toll_total))}</td>
                    <td className="py-2.5 px-3 text-right">{b.posted_count} / {b.duplicate_skipped_count} dup</td>
                    <td className="py-2.5 px-3">
                      <Badge variant={b.status === "POSTED" ? "success" : b.status === "UNDONE" ? "secondary" : b.status === "REJECTED" ? "danger" : "warning"}>
                        {b.status.replace(/_/g, " ")}
                      </Badge>
                    </td>
                    <td className="py-2.5 px-3 text-right space-x-1.5">
                      <Button size="sm" variant="outline" onClick={() => handleOpenBatch(b.id)}>Open</Button>
                      {["NEEDS_MAPPING", "IN_REVIEW", "REJECTED"].includes(b.status) && (
                        <Button size="sm" variant="ghost" onClick={() => handleDiscardBatch(b.id)}>
                          <Trash2 className="w-3.5 h-3.5 mr-1 text-rose-600" /> Discard
                        </Button>
                      )}
                      {b.status === "POSTED" && (
                        <Button size="sm" variant="ghost" onClick={() => setUndoBatchTarget(b)}>
                          <RotateCcw className="w-3.5 h-3.5 mr-1 text-rose-600" /> Undo Batch
                        </Button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TABS 3, 4: UNASSIGNED/SKIPPED, WALLETS/REPORTS */}
      {(activeTab === "unassigned" || activeTab === "reports") && (
        <FastagImportReportsPanel
          activeSection={activeTab}
          overview={overview}
        />
      )}

      {/* TAB 6: ISSUER ACCOUNTS */}
      {activeTab === "accounts" && (
        <div className="bg-white dark:bg-[#17171B] rounded-2xl border border-slate-200 dark:border-[#303036] p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-semibold text-slate-900 dark:text-white">Configured FASTag Issuer Accounts</h3>
            <Button size="sm" onClick={() => setShowNewAccForm(true)}>
              <Plus className="w-3.5 h-3.5 mr-1" /> Add Issuer Account
            </Button>
          </div>
          {newAccountFormPanel}
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b text-left text-slate-500 uppercase">
                  <th className="py-2.5 px-3">Issuer &amp; Label</th>
                  <th className="py-2.5 px-3">Account ID</th>
                  <th className="py-2.5 px-3">Wallet Mode</th>
                  <th className="py-2.5 px-3 text-right">Opening Balance</th>
                  <th className="py-2.5 px-3 text-right">Current Balance</th>
                  <th className="py-2.5 px-3 text-right">Low Alert Below</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-[#26262C]">
                {issuerAccounts.map((a) => (
                  <tr key={a.id}>
                    <td className="py-2.5 px-3">
                      <div className="font-medium text-slate-900 dark:text-white">{a.account_label}</div>
                      <div className="text-[11px] text-slate-500">{a.issuer_name}</div>
                    </td>
                    <td className="py-2.5 px-3">{a.account_identifier || "-"}</td>
                    <td className="py-2.5 px-3">{a.wallet_mode === "PER_VEHICLE" ? "Per-Vehicle Wallets" : "Shared Pool"}</td>
                    <td className="py-2.5 px-3 text-right">
                      {formatCurrency(Number(a.opening_balance || 0))} {a.opening_balance_type || "DR"}
                    </td>
                    <td className="py-2.5 px-3 text-right font-semibold">{formatCurrency(Number(a.ledger_balance))}</td>
                    <td className="py-2.5 px-3 text-right">{formatCurrency(Number(a.low_balance_threshold))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Undo Confirmation Modal */}
      {undoBatchTarget && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-[#17171B] rounded-2xl border max-w-md w-full p-5 space-y-4">
            <h4 className="text-base font-semibold text-slate-900 dark:text-white">
              Reverse Batch {undoBatchTarget.batch_number}?
            </h4>
            <p className="text-xs text-slate-600 dark:text-slate-300">
              This posts reversing ledger entries for every row in this batch so balances return to prior state, and allows re-importing the statement cleanly.
            </p>
            <Input
              value={undoReason}
              onChange={(e) => setUndoReason(e.target.value)}
              placeholder="Reason for reversing this batch (mandatory)..."
            />
            <div className="flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={() => setUndoBatchTarget(null)}>Cancel</Button>
              <Button variant="destructive" size="sm" onClick={handleConfirmUndoBatch}>Confirm Reversal</Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
