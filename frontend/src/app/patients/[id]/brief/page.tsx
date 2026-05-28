"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, type AuditEntry, type BriefResponse } from "@/lib/api";
import { AuditLog } from "@/components/AuditLog";
import { CriticalAlerts } from "@/components/CriticalAlerts";
import { EmergencyCodeSelector } from "@/components/EmergencyCodeSelector";
import { PatientSnapshot } from "@/components/PatientSnapshot";
import { RelevantHistory } from "@/components/RelevantHistory";

export default function BriefPage() {
  const router = useRouter();
  const params = useParams<{ id: string }>();
  const patientId = params.id;

  const [codes, setCodes] = useState<Record<string, string>>({});
  const [selected, setSelected] = useState<string | null>(null);
  const [brief, setBrief] = useState<BriefResponse | null>(null);
  const [audit, setAudit] = useState<AuditEntry[]>([]);
  const [error, setError] = useState("");
  const [loadingBrief, setLoadingBrief] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    api.emergencyCodes().then(setCodes).catch(() => router.replace("/login"));
  }, [router]);

  const refreshAudit = useCallback(() => {
    api.audit(patientId).then(setAudit).catch(() => undefined);
  }, [patientId]);

  async function selectCode(code: string) {
    setSelected(code);
    setLoadingBrief(true);
    setError("");
    try {
      const data = await api.brief(patientId, code);
      setBrief(data);
      refreshAudit();
      // tx confirm 폴링 (최대 ~15초)
      if (pollRef.current) clearInterval(pollRef.current);
      let ticks = 0;
      pollRef.current = setInterval(() => {
        refreshAudit();
        if (++ticks >= 8 && pollRef.current) clearInterval(pollRef.current);
      }, 2000);
    } catch (e) {
      setError(e instanceof Error ? e.message : "요약 생성 실패");
    } finally {
      setLoadingBrief(false);
    }
  }

  useEffect(() => () => { if (pollRef.current) clearInterval(pollRef.current); }, []);

  return (
    <main className="mx-auto max-w-3xl space-y-4 px-6 py-8">
      <Link href="/patients" className="text-sm text-blue-600 hover:underline">
        ← 환자 목록
      </Link>

      <EmergencyCodeSelector codes={codes} selected={selected} onSelect={selectCode} />

      {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      {loadingBrief && <p className="text-sm text-slate-500">응급 요약 생성 중…</p>}

      {brief && (
        <>
          <CriticalAlerts alerts={brief.critical_alerts} />
          <PatientSnapshot snapshot={brief.snapshot} />
          <RelevantHistory items={brief.relevant_history} llmUsed={brief.llm_used} />
          <AuditLog entries={audit} />
        </>
      )}

      {!brief && !loadingBrief && (
        <p className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-slate-400">
          상단에서 Emergency Code 를 선택하면 응급 요약이 표시됩니다.
        </p>
      )}
    </main>
  );
}
