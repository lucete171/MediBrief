import type { AlertItem } from "@/lib/api";

export function CriticalAlerts({ alerts }: { alerts: AlertItem[] }) {
  return (
    <section className="overflow-hidden rounded-xl border-2 border-red-600">
      <div className="bg-red-600 px-4 py-2 text-sm font-bold tracking-wide text-white">
        ⚠ CRITICAL ALERTS
      </div>
      <ul className="divide-y divide-red-200 bg-red-50">
        {alerts.map((a, i) => (
          <li key={i} className="flex items-baseline justify-between gap-3 px-4 py-2">
            <span className="font-semibold text-red-900">{a.label}</span>
            <span className="flex items-baseline gap-3 text-right">
              <span className="text-xs text-red-700">{a.reason}</span>
              {a.timestamp && <span className="text-xs text-red-400">{a.timestamp}</span>}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
