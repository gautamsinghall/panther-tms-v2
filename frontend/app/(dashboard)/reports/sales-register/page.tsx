"use client";
import { toast } from "@/lib/toast";

import React, { useState, useEffect } from "react";
import { Download, Printer, RefreshCw, FileCheck2 } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { DataTable } from "@/components/tables/data-table";
import { ColumnDef } from "@/types/table";
import { formatCurrency } from "@/lib/utils";
import { apiClient } from "@/lib/api-client";
import { IdentityCell, MoneyCell, DocChip } from "@/components/panther-table";
import { formatPtDate, formatPtMoney, toTitleCase } from "@/lib/panther-format";

interface SalesRegisterItem {
  voucher_id: number;
  voucher_number: string;
  voucher_date: string;
  party_name?: string;
  party_gstin?: string;
  lr_number?: string;
  taxable_amount: number;
  cgst_amount: number;
  sgst_amount: number;
  igst_amount: number;
  total_tax: number;
  net_amount: number;
  irn?: string;
  irn_status?: string;
}

interface SalesRegisterResponse {
  invoices: SalesRegisterItem[];
  total_taxable: number;
  total_cgst: number;
  total_sgst: number;
  total_igst: number;
  total_tax: number;
  total_net_amount: number;
  invoice_count: number;
}

export default function SalesRegisterPage() {
  const [data, setData] = useState<SalesRegisterResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  async function loadSalesRegister() {
    setIsLoading(true);
    setError(null);
    try {
      const res = await apiClient<SalesRegisterResponse>("/api/v1/reports/sales-register");
      setData(res);
    } catch (err: any) {
      setError(err.message || "Failed to load Sales Register");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadSalesRegister();
  }, []);

  async function handleExport() {
    setIsExporting(true);
    try {
      const job = await apiClient<any>("/api/v1/reports/export", {
        method: "POST",
        body: JSON.stringify({ report_name: "sales-register", format: "csv" }),
      });
      if (job.download_url) {
        window.open(job.download_url, "_blank");
      }
    } catch (err: any) {
      toast.error("Export failed: " + err.message);
    } finally {
      setIsExporting(false);
    }
  }

  const columns: ColumnDef<SalesRegisterItem>[] = [
    {
      key: "voucher_number",
      header: "Invoice & Date",
      sortable: true,
      cell: (row) => (
        <IdentityCell
          idText={row.voucher_number}
          primaryName={row.lr_number ? `LR #${row.lr_number}` : "General Billing"}
          preserveNameCase
          meta={formatPtDate(row.voucher_date)}
        />
      ),
    },
    {
      key: "party_name",
      header: "Client & GSTIN",
      cell: (row) => (
        <div className="space-y-0.5 min-w-0">
          <div className="text-[14.5px] font-bold text-[var(--pt-text)]">
            {toTitleCase(row.party_name || "Unassigned")}
          </div>
          {row.party_gstin && (
            <div className="text-[12px] font-mono text-[var(--pt-muted)] pt-tabular">
              GSTIN: {row.party_gstin}
            </div>
          )}
        </div>
      ),
    },
    {
      key: "taxable_amount",
      header: "Taxable & GST ₹",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.taxable_amount)}
          subLabel={`GST ${formatPtMoney(row.total_tax, 2)}`}
          subTone={Number(row.total_tax) > 0 ? "amber" : "grey"}
          decimals={2}
        />
      ),
    },
    {
      key: "net_amount",
      header: "Total Invoiced ₹",
      align: "right",
      isNumeric: true,
      cell: (row) => (
        <MoneyCell
          amount={Number(row.net_amount)}
          subTone="green"
          decimals={2}
        />
      ),
    },
    {
      key: "irn_status",
      header: "e-Invoice IRN",
      cell: (row) => (
        <DocChip
          label={row.irn_status === "GENERATED" ? "IRN Generated" : "IRN Pending"}
          state={row.irn_status === "GENERATED" ? "ready" : "pending"}
          meta={row.irn ? `${row.irn.slice(0, 12)}…` : undefined}
        />
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Sales Register"
        description="Audit of transport and general billing invoices with tax breakdown and IRN linkage."
        breadcrumbs={[
          { label: "Reports", href: "/reports/daybook" },
          { label: "Sales Register" },
        ]}
        primaryAction={{
          label: isExporting ? "Exporting..." : "Export CSV",
          icon: <Download className="w-4 h-4" />,
          onClick: handleExport,
          disabled: isExporting,
        }}
        secondaryActions={[
          {
            label: "Refresh",
            icon: <RefreshCw className="w-4 h-4" />,
            variant: "outline",
            onClick: loadSalesRegister,
          },
          {
            label: "Print",
            icon: <Printer className="w-4 h-4" />,
            variant: "outline",
            onClick: () => window.print(),
          },
        ]}
      />

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
          {error}
        </div>
      )}

      <DataTable
        columns={columns}
        data={data?.invoices || []}
        isLoading={isLoading}
        searchPlaceholder="Search invoices by number or client name..."
        searchColumn="party_name"
        emptyMessage="No sales invoices found."
        tableFooter={() =>
          data && (data.invoices?.length || 0) > 0 ? (
            <tfoot>
              <tr className="pt-grandtotal-row pt-tabular">
                <td colSpan={2} className="px-4 sm:px-[26px] py-3.5 text-[13.5px] font-extrabold text-[var(--pt-text)] uppercase tracking-wider">
                  Sales Register Total ({data.invoice_count} invoices)
                </td>
                <td className="px-4 sm:px-[26px] py-3.5 text-right text-[13.5px] font-bold text-[var(--pt-text)]">
                  {formatPtMoney(data.total_taxable, 2)}
                  <div className="text-[12px] font-semibold text-[var(--pt-amber-text)]">
                    GST {formatPtMoney(data.total_tax, 2)}
                  </div>
                </td>
                <td className="px-4 sm:px-[26px] py-3.5 text-right text-[15px] font-extrabold text-[var(--pt-green-text)]">
                  {formatPtMoney(data.total_net_amount, 2)}
                </td>
                <td />
              </tr>
            </tfoot>
          ) : undefined
        }
      />
    </div>
  );
}
