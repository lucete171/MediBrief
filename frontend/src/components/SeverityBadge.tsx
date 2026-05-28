import type { AlertItem } from "@/lib/api";

const STYLES: Record<AlertItem["severity"], string> = {
  critical: "bg-red-600 text-white",
  High: "bg-red-100 text-red-800 border border-red-300",
  Med: "bg-amber-100 text-amber-800 border border-amber-300",
  Low: "bg-slate-100 text-slate-600 border border-slate-300",
};

const LABEL: Record<AlertItem["severity"], string> = {
  critical: "CRITICAL",
  High: "High",
  Med: "Med",
  Low: "Low",
};

export function SeverityBadge({ severity }: { severity: AlertItem["severity"] }) {
  return (
    <span className={`inline-block rounded px-2 py-0.5 text-xs font-bold ${STYLES[severity]}`}>
      {LABEL[severity]}
    </span>
  );
}
