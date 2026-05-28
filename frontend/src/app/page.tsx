import Link from "next/link";

const FEATURES = [
  {
    title: "Critical Alerts (Red Zone)",
    desc: "응급 코드와 무관하게 항응고제·치명적 알레르기·DNR·심박조율기 등 '절대 놓치면 안 되는' 정보를 최상단에 항상 노출",
  },
  {
    title: "Emergency Code 기반 Retrieval",
    desc: "자유 텍스트가 아닌 Chest Pain·Stroke·Trauma 등 표준 응급 코드로 관련 과거력만 선별",
  },
  {
    title: "Retrieval Reason (Explainability)",
    desc: "모든 노출 항목에 '왜 지금 화면에 떴는가' 근거를 한 줄로 동반하여 의료진 신뢰 확보",
  },
  {
    title: "DID + 블록체인 접근 감사",
    desc: "OmniOne CX 모바일 신분증 인증 · OmniOne Chain 에 접근 이력 immutable 기록",
  },
];

export default function Home() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <p className="text-sm font-semibold tracking-wide text-blue-700">MediBrief</p>
      <h1 className="mt-2 text-3xl font-bold leading-snug">
        응급실 워크플로우에 정렬된
        <br />
        의료 컨텍스트 우선순위 시스템
      </h1>
      <p className="mt-4 text-slate-600">
        의료진이 전체 기록을 읽는 대신, <strong>생명과 직결되는 핵심 정보</strong>와{" "}
        <strong>현재 응급 코드와 관련된 과거력</strong>만 5초 내 확인하도록 돕습니다. 진단·치료를
        대체하지 않는 CDSS 보조 도구입니다.
      </p>

      <Link
        href="/login"
        className="mt-8 inline-block rounded-lg bg-blue-700 px-6 py-3 font-semibold text-white hover:bg-blue-800"
      >
        의료진 로그인 →
      </Link>

      <div className="mt-12 grid gap-4 sm:grid-cols-2">
        {FEATURES.map((f) => (
          <div key={f.title} className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="font-semibold text-slate-900">{f.title}</h2>
            <p className="mt-2 text-sm text-slate-600">{f.desc}</p>
          </div>
        ))}
      </div>
    </main>
  );
}
