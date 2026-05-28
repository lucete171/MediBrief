import type { Snapshot } from "@/lib/api";

const SEX_LABEL: Record<string, string> = { M: "남", F: "여" };

export function PatientSnapshot({ snapshot }: { snapshot: Snapshot }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-4">
      <h2 className="text-sm font-bold text-slate-500">PATIENT SNAPSHOT</h2>
      <div className="mt-2 flex flex-wrap items-baseline gap-x-4 gap-y-1">
        <span className="text-lg font-bold">{snapshot.name}</span>
        <span className="text-slate-600">
          {snapshot.age}세 / {SEX_LABEL[snapshot.sex] ?? snapshot.sex}
        </span>
        <span className="rounded bg-slate-800 px-2 py-0.5 text-sm font-semibold text-white">
          {snapshot.blood_type}
        </span>
        <span className="text-sm text-slate-500">응급연락처 {snapshot.emergency_contact}</span>
      </div>

      {snapshot.baseline.length > 0 && (
        <ul className="mt-3 flex flex-wrap gap-1.5">
          {snapshot.baseline.map((b, i) => (
            <li
              key={i}
              className="rounded border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs text-slate-700"
            >
              {b.label}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
