"""하이브리드 retrieval 오케스트레이터.

1. Critical Alerts 추출 (always-on, 결정적)
2. Patient Snapshot 구성
3. Emergency-code priority profile 매칭 (규칙)
4. LLM refine (retrieval reason + severity 재정렬, 실패 시 규칙 폴백)
"""

from app.models import EMRItem, Patient
from app.services import critical_alerts, llm, priority_profiles

# Snapshot baseline 에 노출할 EMR kind
_SNAPSHOT_KINDS = {"diagnosis", "medication", "surgery"}


def build_brief(patient: Patient, items: list[EMRItem], emergency_code: str) -> dict:
    alerts = critical_alerts.extract(items, patient)
    snapshot_baseline = _snapshot_baseline(items)
    candidates = priority_profiles.match(items, emergency_code)
    relevant_history, llm_used = llm.refine(candidates, emergency_code)

    return {
        "critical_alerts": alerts,
        "snapshot_baseline": snapshot_baseline,
        "relevant_history": relevant_history,
        "llm_used": llm_used,
    }


def _snapshot_baseline(items: list[EMRItem]) -> list[dict]:
    """기저질환/현재 복용약/수술력 등 항상 표시되는 환자 기본 정보."""
    baseline = []
    for item in items:
        if item.kind not in _SNAPSHOT_KINDS:
            continue
        baseline.append(
            {
                "label": item.label,
                "severity": "Low",
                "timestamp": item.timestamp,
                "reason": "",
                "kind": item.kind,
            }
        )
    return baseline
