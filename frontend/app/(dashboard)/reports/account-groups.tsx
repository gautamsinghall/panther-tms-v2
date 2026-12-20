"use client";

import { useState } from "react";
import { ChevronRight } from "lucide-react";
import { formatCurrency } from "@/lib/utils";

interface AccountItem {
  account_id: number;
  account_code: string;
  account_name: string;
  amount: number;
}

export interface GroupItem {
  group_name: string;
  accounts: AccountItem[];
  group_total: number;
}

export function AccountGroups({ groups }: { groups: GroupItem[] }) {
  return (
    <div className="divide-y divide-gray-100">
      {groups?.map(group => <AccountGroup key={group.group_name} group={group} />)}
    </div>
  );
}

function AccountGroup({ group }: { group: GroupItem }) {
  const [expanded, setExpanded] = useState(false);
  const hasAccounts = !!group.accounts?.length;

  return (
    <div className="py-1 text-xs">
      <button
        type="button"
        disabled={!hasAccounts}
        aria-expanded={hasAccounts ? expanded : undefined}
        onClick={() => setExpanded(open => !open)}
        className="flex w-full items-center gap-2 rounded-lg py-3 pl-2 text-left font-semibold text-gray-800 transition-colors enabled:hover:bg-gray-50 focus-visible:ring-2 focus-visible:ring-primary aria-expanded:bg-primary-50 aria-expanded:text-primary-700 print:pl-0"
      >
        {hasAccounts && (
          <ChevronRight aria-hidden="true" className={`h-4 w-4 shrink-0 text-primary motion-safe:transition-transform print:hidden ${expanded ? "rotate-90" : ""}`} />
        )}
        <span className="min-w-0 flex-1 break-words">{group.group_name}</span>
        <span className="shrink-0 font-mono">{formatCurrency(Number(group.group_total))}</span>
      </button>
      <div className={`ml-4 border-l border-primary-100 pl-4 text-gray-600 print:block ${expanded ? "" : "hidden"}`}>
        {group.accounts?.map(account => (
          <div key={account.account_id} className="flex justify-between gap-2 py-1.5">
            <span className="min-w-0 break-words">{account.account_name}</span>
            <span className="shrink-0 font-mono text-gray-900">{formatCurrency(Number(account.amount))}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
