"""LLM 래퍼 — retrieval reason 생성 및 severity 재정렬.

하이브리드 retrieval 의 2차 단계. priority profile 이 만든 후보에 대해
LLM 이 한국어 retrieval reason(≤80자, 1문장)과 severity(High/Med/Low)를
재조정한다. 제공자가 mock 이거나 호출이 실패/타임아웃하면 규칙 기반
후보를 그대로 사용하므로 데모 안정성이 보장된다.
"""

import json
import logging

from app.config import get_settings
from app.services.priority_profiles import EMERGENCY_CODES

logger = logging.getLogger(__name__)

_ALLOWED_SEVERITY = {"High", "Med", "Low"}

_SYSTEM_PROMPT = (
    "당신은 응급실 임상의사결정지원(CDSS) 보조 도구입니다. "
    "주어진 응급 코드와 환자의 후보 의료 항목 목록에 대해, 각 항목이 "
    "'왜 지금 화면에 떠야 하는가'를 설명하는 retrieval reason 을 작성합니다.\n"
    "규칙:\n"
    "- reason 은 한국어 1문장, 80자 이내, 의학 약어는 영문 유지(HTN, DM, AFib, CAD, MI, CVA 등)\n"
    "- severity 는 High/Med/Low 중 하나로 임상 위험도에 맞게 재조정\n"
    "- 진단/치료를 결정하지 말고, 정보 우선순위만 제시\n"
    "- 입력 항목 수와 동일한 개수를 동일한 순서로 반환"
)


def refine(candidates: list[dict], emergency_code: str) -> tuple[list[dict], bool]:
    """후보에 LLM retrieval reason/severity 를 적용. (refined, llm_used) 반환."""
    settings = get_settings()
    if not candidates or settings.llm_provider == "mock":
        return candidates, False

    try:
        if settings.llm_provider == "openai":
            raw = _call_openai(candidates, emergency_code, settings)
        elif settings.llm_provider == "gemini":
            raw = _call_gemini(candidates, emergency_code, settings)
        else:
            return candidates, False
    except Exception as exc:  # noqa: BLE001 — 데모 안정성: 어떤 실패든 규칙으로 폴백
        logger.warning("LLM refine 실패, 규칙 기반으로 폴백: %s", exc)
        return candidates, False

    refined = _merge(candidates, raw)
    return refined, True


def _build_user_prompt(candidates: list[dict], emergency_code: str) -> str:
    label = EMERGENCY_CODES.get(emergency_code, emergency_code)
    items = [
        {"index": i, "label": c["label"], "kind": c["kind"], "timestamp": c["timestamp"]}
        for i, c in enumerate(candidates)
    ]
    return (
        f"응급 코드: {label}\n"
        f"후보 항목(JSON):\n{json.dumps(items, ensure_ascii=False)}\n\n"
        '응답은 다음 JSON 형식만 출력하세요: '
        '{"items": [{"index": 0, "severity": "High", "reason": "..."}, ...]}'
    )


def _call_openai(candidates: list[dict], emergency_code: str, settings) -> list[dict]:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key, timeout=settings.llm_timeout_seconds)
    resp = client.chat.completions.create(
        model=settings.openai_model,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(candidates, emergency_code)},
        ],
        max_tokens=600,
        temperature=0.2,
    )
    return json.loads(resp.choices[0].message.content).get("items", [])


def _call_gemini(candidates: list[dict], emergency_code: str, settings) -> list[dict]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    resp = client.models.generate_content(
        model=settings.gemini_model,
        contents=f"{_SYSTEM_PROMPT}\n\n{_build_user_prompt(candidates, emergency_code)}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            max_output_tokens=600,
            temperature=0.2,
        ),
    )
    payload = json.loads(resp.text)
    return payload.get("items", payload if isinstance(payload, list) else [])


def _merge(candidates: list[dict], raw: list[dict]) -> list[dict]:
    """LLM 결과를 index 기준으로 후보에 병합. 누락/불일치 항목은 규칙값 유지."""
    by_index = {r.get("index"): r for r in raw if isinstance(r, dict)}
    merged = []
    for i, cand in enumerate(candidates):
        out = dict(cand)
        r = by_index.get(i)
        if r:
            sev = r.get("severity")
            if sev in _ALLOWED_SEVERITY:
                out["severity"] = sev
            reason = (r.get("reason") or "").strip()
            if reason:
                out["reason"] = reason[:80]
        merged.append(out)

    rank = {"High": 1, "Med": 2, "Low": 3}
    merged.sort(key=lambda c: rank.get(c["severity"], 9))
    return merged
