"use client";

import React, { Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { ArrowLeft, CreditCard } from "lucide-react";
import { PageHeader } from "@/components/ui/page-header";
import { FastagImportWorkspace } from "@/components/fleet/fastag-import-workspace";

function FastagImportPageInner() {
  const router = useRouter();
  const params = useSearchParams();
  const tabParam = (params.get("tab") || "upload") as any;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Import FASTag Statement"
        description="Upload FASTag issuer statements, reconcile tolls & wallet balances, resolve doubtful items, and post balanced accounting vouchers."
        breadcrumbs={[
          { label: "Fleet", href: "/fleet/trip-expense" },
          { label: "FASTag Expense", href: "/fleet/fastag-expense" },
          { label: "Import FASTag Statement" },
        ]}
        secondaryActions={[
          {
            label: "Back to Manual FASTag Expense",
            icon: <ArrowLeft className="w-4 h-4" />,
            variant: "outline",
            onClick: () => router.push("/fleet/fastag-expense"),
          },
          {
            label: "FASTag Wallets Ledger",
            icon: <CreditCard className="w-4 h-4" />,
            variant: "outline",
            onClick: () => router.push("/accounts/fastag-ledger"),
          },
        ]}
      />
      <FastagImportWorkspace initialTab={tabParam} />
    </div>
  );
}

export default function FastagImportPage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500">Loading FASTag statement workspace...</div>}>
      <FastagImportPageInner />
    </Suspense>
  );
}
