"use client";

export function EmergencyCodeSelector({
  codes,
  selected,
  onSelect,
}: {
  codes: Record<string, string>;
  selected: string | null;
  onSelect: (code: string) => void;
}) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-4">
      <h2 className="text-sm font-bold text-slate-500">EMERGENCY CODE</h2>
      <div className="mt-2 flex flex-wrap gap-2">
        {Object.entries(codes).map(([code, label]) => (
          <button
            key={code}
            onClick={() => onSelect(code)}
            className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${
              selected === code
                ? "bg-blue-700 text-white"
                : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
            }`}
          >
            {label}
          </button>
        ))}
      </div>
    </section>
  );
}
