"use client";

import { useEffect, useState } from "react";
import {
  ArrowDownLeft, ArrowUpRight, ChartNoAxesCombined, Landmark, Layers, RefreshCw,
  Scale, Wallet, type LucideIcon,
} from "lucide-react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card } from "@/components/ui/card";
import { PageHeader } from "@/components/ui/page-header";
import { apiClient } from "@/lib/api-client";
import { formatCurrency, formatDate } from "@/lib/utils";

interface Dashboard {
  from_date: string;
  to_date: string;
  trend: { month: string; sales: string; purchases: string }[];
  gross_profit: string;
  net_profit: string;
  revenue: string;
  direct_income: string;
  expenses: string;
  assets: string;
  liabilities: string;
  equity: string;
  cash: string;
  bank: string;
  top_banks: { account_name: string; amount: string }[];
  inflow: string;
  outflow: string;
  receivables: string;
  payables: string;
  overdue_receivables: string;
  overdue_payables: string;
}

const compact = new Intl.NumberFormat("en-IN", { notation: "compact", maximumFractionDigits: 1 });
const monthLabel = new Intl.DateTimeFormat("en-IN", { month: "short", year: "2-digit", timeZone: "UTC" });

function Trend({ data, field }: { data: Dashboard; field: "sales" | "purchases" }) {
  const sales = field === "sales";
  const color = sales ? "#6366f1" : "#0d9488";
  const points = data.trend.map(row => ({ month: monthLabel.format(new Date(row.month)), amount: Number(row[field]) }));
  const total = points.reduce((sum, row) => sum + Math.round(row.amount * 100), 0) / 100;
  return (
    <Card className="min-w-0 p-5">
      <h2 className="flex items-center gap-2 text-sm font-semibold text-gray-700">
        <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: color }} />
        {sales ? "Sales trend" : "Purchase trend"}
      </h2>
      <p className="mt-2 text-2xl font-bold tracking-tight tabular-nums">{formatCurrency(total)}</p>
      <div className="mt-5 h-44">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={points} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id={field} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={color} stopOpacity={0.24} />
                <stop offset="100%" stopColor={color} stopOpacity={0.01} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} stroke="var(--gray-200)" strokeDasharray="3 4" />
            <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fontSize: 10, fill: "var(--gray-500)" }} minTickGap={12} />
            <YAxis width={50} axisLine={false} tickLine={false} tickFormatter={n => compact.format(n)} tick={{ fontSize: 10, fill: "var(--gray-500)" }} />
            <Tooltip formatter={value => [formatCurrency(Number(value)), sales ? "Sales" : "Purchases"]}
              contentStyle={{ background: "var(--gray-50)", borderRadius: 10, borderColor: "var(--gray-200)", fontSize: 12 }} />
            <Area dataKey="amount" type="monotone" stroke={color} strokeWidth={2.5} fill={`url(#${field})`}
              dot={{ r: 3, fill: color, strokeWidth: 1 }} activeDot={{ r: 5 }} isAnimationActive={false} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

function Details({ title, icon: Icon, rows }: { title: string; icon: LucideIcon; rows: [string, string][] }) {
  return (
    <Card className="min-w-0 p-5">
      <h2 className="mb-2 flex items-center gap-2 text-sm font-semibold">
        <Icon aria-hidden className="h-4 w-4 text-primary" />{title}
      </h2>
      <dl className="divide-y divide-gray-100 text-[13px]">
        {rows.map(([label, value], index) => (
          <div key={index} className="flex flex-wrap items-baseline justify-between gap-x-3 py-2.5 last:pb-0">
            <dt className="min-w-0 break-words text-gray-600">{label}</dt>
            <dd className="ml-auto font-semibold tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>
      {!rows.length && <p className="py-6 text-sm text-gray-500">No bank activity or opening balances.</p>}
    </Card>
  );
}

function ratio(amount: string, base: string, percent = false) {
  if (Number(base) <= 0) return "—";
  return (Number(amount) / Number(base) * (percent ? 100 : 1)).toFixed(2) + (percent ? "%" : " : 1");
}

function Overview({ data }: { data: Dashboard }) {
  const incoming = Number(data.inflow);
  const outgoing = Number(data.outflow);
  const flow = incoming + outgoing;
  const balance = (amount: string) => formatCurrency(Math.abs(Number(amount))) + (Number(amount) < 0 ? " Cr" : " Dr");
  return (
    <div className="grid gap-4 text-gray-900 md:grid-cols-2 xl:grid-cols-3">
      <Trend data={data} field="sales" />
      <Trend data={data} field="purchases" />
      <section className="rounded-card bg-gradient-to-br from-slate-900 to-indigo-950 p-5 text-white shadow-card">
        <h2 className="flex items-center gap-2 text-sm font-semibold text-indigo-100"><Wallet className="h-4 w-4" />Net cash flow</h2>
        <p className="mt-2 text-2xl font-bold tabular-nums">{formatCurrency(incoming - outgoing)}</p>
        <p className="mt-1 text-xs text-indigo-200">Cash and bank · internal transfers excluded</p>
        <div className="my-6 flex h-2 overflow-hidden rounded-full bg-white/10" aria-hidden>
          {flow > 0 && <><div className="bg-teal-300" style={{ width: incoming / flow * 100 + "%" }} /><div className="flex-1 bg-orange-300" /></>}
        </div>
        <div className="flex items-center gap-2 py-3 text-sm"><ArrowDownLeft className="h-4 w-4 text-teal-300" />Inflow <strong className="ml-auto tabular-nums">{formatCurrency(incoming)}</strong></div>
        <div className="flex items-center gap-2 border-t border-white/10 py-3 text-sm"><ArrowUpRight className="h-4 w-4 text-orange-300" />Outflow <strong className="ml-auto tabular-nums">{formatCurrency(outgoing)}</strong></div>
      </section>
      <Details title="Trading details" icon={ChartNoAxesCombined} rows={[
        ["Revenue", formatCurrency(data.revenue)], ["Expenses", formatCurrency(data.expenses)],
        ["Gross profit", formatCurrency(data.gross_profit)], ["Net profit", formatCurrency(data.net_profit)],
      ]} />
      <Details title="Assets & liabilities" icon={Scale} rows={[
        ["Total assets", formatCurrency(data.assets)], ["Total liabilities", formatCurrency(data.liabilities)],
        ["Equity", formatCurrency(data.equity)],
      ]} />
      <Details title="Outstanding bills" icon={Layers} rows={[
        ["Receivables", formatCurrency(data.receivables)], ["Overdue receivables", formatCurrency(data.overdue_receivables)],
        ["Payables", formatCurrency(data.payables)], ["Overdue payables", formatCurrency(data.overdue_payables)],
      ]} />
      <Details title="Cash & bank balances" icon={Wallet} rows={[
        ["Cash in hand", balance(data.cash)], ["Bank accounts", balance(data.bank)],
      ]} />
      <Details title="Top bank ledgers" icon={Landmark} rows={data.top_banks.map(bank => [bank.account_name, balance(bank.amount)])} />
      <Details title="Accounting ratios" icon={ChartNoAxesCombined} rows={[
        ["Gross margin", ratio(data.gross_profit, data.direct_income, true)],
        ["Net margin", ratio(data.net_profit, data.revenue, true)],
        ["Liabilities / equity", ratio(data.liabilities, data.equity)],
      ]} />
    </div>
  );
}

export default function AccountDashboardPage() {
  const [months, setMonths] = useState("0");
  const [revision, setRevision] = useState(0);
  const [data, setData] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setError("");
    setData(null);
    apiClient<Dashboard>(`/api/v1/reports/account-dashboard?months=${months}`, { skipCache: true })
      .then(result => { if (active) setData(result); })
      .catch(err => { if (active) setError(err.message || "Unable to load the dashboard."); });
    return () => { active = false; };
  }, [months, revision]);

  return (
    <div className="space-y-5">
      <PageHeader title="Account Dashboard" breadcrumbs={[{ label: "Reports" }, { label: "Account Dashboard" }]}
        description="Sales, purchases, cash flow and closing balances for the selected office."
        secondaryActions={[{ label: "Refresh", icon: <RefreshCw className="h-4 w-4" />, variant: "outline", onClick: () => setRevision(v => v + 1) }]} />
      <div className="flex flex-wrap items-center justify-between gap-3">
        <select aria-label="Reporting period" value={months} onChange={event => setMonths(event.target.value)}
          className="rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm font-semibold text-gray-800 focus-visible:ring-2 focus-visible:ring-primary">
          <option value="0">Financial year to date</option>
          <option value="3">Last 3 months</option>
          <option value="6">Last 6 months</option>
          <option value="12">Last 12 months</option>
        </select>
        {data && <p className="text-xs text-gray-600">{formatDate(data.from_date)} – {formatDate(data.to_date)} · Balances and outstanding bills as of {formatDate(data.to_date)}</p>}
      </div>
      {error ? <p role="alert" className="rounded-xl bg-rose-50 p-4 text-sm text-rose-700">{error}</p> :
        data ? <Overview data={data} /> : <p role="status" className="p-10 text-center text-sm text-gray-500">Loading account reports…</p>}
    </div>
  );
}
