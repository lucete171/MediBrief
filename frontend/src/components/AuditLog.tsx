import type { AuditEntry } from "@/lib/api";

const STATUS_STYLE: Record<AuditEntry["tx_status"], string> = {
  pending: "bg-amber-100 text-amber-800",
  confirmed: "bg-emerald-100 text-emerald-800",
  failed: "bg-red-100 text-red-800",
};

const STATUS_LABEL: Record<AuditEntry["tx_status"], string> = {
  pending: "기록 중…",
  confirmed: "확정",
  failed: "실패",
};

export function AuditLog({ entries }: { entries: AuditEntry[] }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-4">
      <h2 className="text-sm font-bold text-slate-500">ACCESS LOG (OmniOne Chain)</h2>
      {entries.length === 0 ? (
        <p className="mt-3 text-sm text-slate-400">접근 기록 없음</p>
      ) : (
        <ul className="mt-2 divide-y divide-slate-100">
          {entries.map((e) => (
            <li key={e.id} className="flex items-center justify-between gap-3 py-2 text-sm">
              <div className="min-w-0">
                <span className="font-medium text-slate-800">{e.emergency_code}</span>
                <span className="ml-2 text-xs text-slate-400">{e.scope}</span>
                {e.tx_hash && (
                  <span className="ml-2 break-all font-mono text-xs text-slate-400">
                    {e.tx_hash.slice(0, 18)}…
                  </span>
                )}
              </div>
              <span
                className={`shrink-0 rounded px-2 py-0.5 text-xs font-semibold ${STATUS_STYLE[e.tx_status]}`}
              >
                {STATUS_LABEL[e.tx_status]}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
