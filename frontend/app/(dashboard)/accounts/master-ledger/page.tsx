import { Suspense } from "react";
import { MasterLedgerWorkspace } from "@/components/accounts/master-ledger-workspace";

export default function MasterLedgerPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500 dark:text-slate-400">Loading Master Ledger...</div>}>
      <MasterLedgerWorkspace mode="master" />
    </Suspense>
  );
}
