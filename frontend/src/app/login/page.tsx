"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api } from "@/lib/api";

const OACX_CONFIG = "https://cx.raonsecure.co.kr:17543/ent/esign/config/config.mid.json";

export default function LoginPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function finishLogin(token: string) {
    setBusy(true);
    setError("");
    try {
      await api.verifyCx(token);
      router.push("/patients");
    } catch (e) {
      setError(e instanceof Error ? e.message : "로그인 실패");
      setBusy(false);
    }
  }

  function loginWithMobileId() {
    setError("");
    if (typeof window === "undefined" || !window.OACX) {
      setError("표준인증창 SDK 를 불러오지 못했습니다. 데모는 'Mock 의료진 로그인'을 사용하세요.");
      return;
    }
    window.OACX.LOAD_MODULE(
      OACX_CONFIG,
      { contentInfo: { signType: "ENT_MID" }, compareCI: false },
      (res) => finishLogin(res.token)
    );
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-6">
      <h1 className="text-2xl font-bold">의료진 로그인</h1>
      <p className="mt-2 text-sm text-slate-600">
        모바일 신분증(OmniOne CX)으로 본인 확인 후 환자 응급 요약에 접근합니다. 모든 접근은
        블록체인에 기록됩니다.
      </p>

      <div id="oacxDiv" className="mt-6" />

      <button
        onClick={loginWithMobileId}
        disabled={busy}
        className="mt-6 rounded-lg bg-blue-700 px-5 py-3 font-semibold text-white hover:bg-blue-800 disabled:opacity-50"
      >
        모바일 신분증으로 로그인 (OmniOne CX)
      </button>

      <button
        onClick={() => finishLogin(`demo-${Date.now()}`)}
        disabled={busy}
        className="mt-3 rounded-lg border border-slate-300 bg-white px-5 py-3 font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
      >
        Mock 의료진으로 로그인 (데모용)
      </button>

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}
    </main>
  );
}
