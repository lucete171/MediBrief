import type { Metadata } from "next";
import Script from "next/script";
import "./globals.css";

export const metadata: Metadata = {
  title: "MediBrief — 응급 의료 컨텍스트 우선순위 시스템",
  description: "응급실 워크플로우 정렬 · DID 인증 · 블록체인 접근 감사",
};

// OmniOne CX 표준인증창 SDK (sandbox). mock 모드에서는 로드 실패해도 무방.
const OACX_BASE = "https://cx.raonsecure.co.kr:17543/ent/esign";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <head>
        <link href={`${OACX_BASE}/oacx-ux.css`} rel="stylesheet" />
        <Script src={`${OACX_BASE}/oacx-vendor.js`} strategy="afterInteractive" />
        <Script src={`${OACX_BASE}/oacx-ux.js`} strategy="afterInteractive" />
      </head>
      <body>{children}</body>
    </html>
  );
}
