import type { AlertItem } from "@/lib/api";
import { SeverityBadge } from "./SeverityBadge";

export function RelevantHistory({ items, llmUsed }: { items: AlertItem[]; llmUsed: boolean }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold text-slate-500">RELEVANT HISTORY (응급 코드 기반)</h2>
        <span className="text-xs text-slate-400">
          {llmUsed ? "AI 재정렬 적용" : "규칙 기반"}
        </span>
      </div>

      {items.length === 0 ? (
        <p className="mt-3 text-sm text-slate-400">관련 과거력 없음</p>
      ) : (
        <ul className="mt-2 divide-y divide-slate-100">
          {items.map((h, i) => (
            <li key={i} className="flex items-start gap-3 py-2">
              <SeverityBadge severity={h.severity} />
              <div className="min-w-0 flex-1">
                <div className="flex items-baseline justify-between gap-2">
                  <span className="font-semibold text-slate-900">{h.label}</span>
                  {h.timestamp && <span className="shrink-0 text-xs text-slate-400">{h.timestamp}</span>}
                </div>
                {h.reason && <p className="text-xs text-slate-500">{h.reason}</p>}
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
