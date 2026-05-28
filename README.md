# MediBrief

> 응급실 워크플로우(Triage → ABCDE)에 정렬된 **의료 컨텍스트 우선순위 시스템**
> 2026 블록체인 & AI 해커톤 (모바일 신분증 활용) · Track 2 MVP

MediBrief는 응급 상황에서 의료진이 환자의 전체 기록을 읽는 대신 **생명과 직결되는 핵심 정보**와 **현재 응급 코드와 관련된 과거력**만 5초 내 확인하도록 돕습니다. 진단·치료를 대체하지 않는 **CDSS 보조 도구**입니다.

## 핵심 차별점

1. **Critical Alerts (Red Zone)** — 응급 코드와 무관하게 항응고제·치명적 알레르기·Pacemaker·DNR 등 "절대 놓치면 안 되는" 정보를 최상단에 항상 노출
2. **Emergency Code 기반 Retrieval** — 자유 텍스트가 아닌 표준 응급 코드(Chest Pain / Dyspnea / AMS / Trauma / Stroke)로 관련 과거력만 선별
3. **Retrieval Reason (Explainability)** — 모든 노출 항목에 "왜 지금 화면에 떴는가" 근거를 한 줄로 동반
4. **5초 UI 원칙** — bullet + severity tag + 색상 + timestamp, paragraph 금지
5. **DID + 블록체인 접근 감사** — OmniOne CX 모바일 신분증 인증(필수과제) · OmniOne Chain 접근 이력 immutable 기록(선택과제 2)

## 해커톤 과제 매핑

| 과제 | 구현 | 가산점 |
|---|---|---|
| 필수 | 모바일 신분증(**OmniOne CX**) — 의료진 표준인증창 로그인 | — |
| 선택 2 | **OmniOne Chain** — AccessAudit 스마트 컨트랙트에 접근 이력 기록 | +5% |

## 아키텍처

```
frontend (Next.js 15 + Tailwind)
   └─ 의료진 로그인 → 환자 선택 → Emergency Code → 응급 요약 대시보드
        │  Critical Alerts · Snapshot · Relevant History(근거) · Access Log
        ▼
backend (FastAPI)
   ├─ services/critical_alerts.py     always-on Red Zone 추출 (결정적)
   ├─ services/priority_profiles.py   5개 emergency code → 관련 과거력 매칭(규칙)
   ├─ services/llm.py                 retrieval reason/severity 재정렬(LLM, 실패 시 규칙 폴백)
   ├─ services/omnione_cx.py          모바일 신분증 token 검증 (필수과제)
   └─ services/omnione_chain.py       AccessAudit 컨트랙트 기록 (선택과제 2)

contracts/AccessAudit.sol             OmniOne Chain(BESU) 배포용
```

> **하이브리드 retrieval**: priority profile 규칙으로 1차 후보 선별 → LLM이 한국어 retrieval reason과 severity를 2차 재정렬. LLM/CX/Chain은 미설정 시 자동으로 mock으로 동작하여 데모가 끊기지 않습니다.

## 빠른 시작 (mock 모드 — 외부 키 불필요)

### 1) 백엔드

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate           # Windows (PowerShell: .venv\Scripts\Activate.ps1)
pip install -r requirements.txt
cp ../.env.example .env          # 기본값이 모두 mock
uvicorn app.main:app --reload    # http://localhost:8000
```

### 2) 프론트엔드

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev                      # http://localhost:3000
```

## 데모 시나리오 (5초 흐름)

1. http://localhost:3000 → **의료진 로그인** → "Mock 의료진으로 로그인"
2. 환자 **박위험(72/F)** 선택
3. Emergency Code **Stroke Alert** 클릭 →
   - **Red Zone**: Warfarin · Pacemaker · DNR · 혈액형 B+
   - **Relevant History**: 뇌경색 과거력(CVA) · 심방세동(AFib) · Warfarin — 각 항목에 근거 한 줄
   - **Access Log**: "기록 중…" → "확정 (0x…)"
4. 같은 환자에 **Trauma** 선택 → Relevant History가 **항응고제(Warfarin)·INR 중심**으로 재정렬 (emergency-code 기반 retrieval 증명)
5. 환자 **이임산(28/F)** → **Trauma** → 임신 22주·Penicillin 아나필락시스가 Red Zone 최상단 (Critical Alerts 증명)

시드 환자: `김응급`(Chest Pain), `박위험`(Stroke), `이임산`(Trauma).

## 실연동 전환

`backend/.env`에서 mock 토글을 끄고 키를 채우면 실제 연동됩니다.

| 기능 | 설정 |
|---|---|
| LLM retrieval reason | `LLM_PROVIDER=openai` + `OPENAI_API_KEY=...` (또는 `gemini` + `GEMINI_API_KEY`) |
| OmniOne CX 로그인 | `USE_OMNIONE_MOCK=false` — 프론트 표준인증창(OACX.LOAD_MODULE) → 백엔드가 `/oacx/api/v1.0/trans?token=`로 검증 |
| OmniOne Chain 기록 | `USE_OMNIONE_MOCK=false` + `OMNIONE_CHAIN_RPC_URL` / `OMNIONE_CHAIN_API_KEY` / `OMNIONE_CHAIN_ID` / `EOA_PRIVATE_KEY` / `ACCESS_AUDIT_CONTRACT_ADDRESS` |

OmniOne Chain 배포: 콘솔에서 `contracts/AccessAudit.sol` 등록 → BESU 배포 → 컨트랙트 주소를 `.env`에 주입. 쓰기는 `eth_sendRawTransaction`(EOA 로컬 서명), 읽기는 `eth_call`을 사용합니다.

## 검증

```bash
cd backend
.venv/Scripts/python -m pytest -q          # 규칙 레이어 단위 테스트 (9개)
```

`docker compose up --build` 로 backend(8000) + frontend(3000)을 함께 띄울 수도 있습니다.

## 면책

본 시스템은 의료 진단·치료를 결정하지 않으며, 응급실 의사결정의 **보조 정보 우선순위 도구**입니다. 시드 데이터는 모두 가상의 더미 환자입니다.
