"""Critical Alerts (Red Zone) 추출기.

Emergency code 와 무관하게 "절대 놓치면 안 되는" 치명적 위험 정보만
별도 채널로 추출한다. severity 는 항상 'critical'.
"""

from app.models import EMRItem, Patient

_CRITICAL_MED_CLASSES = {"anticoagulant", "antiplatelet"}
_CRITICAL_ALLERGY_SEVERITY = {"critical", "anaphylaxis"}
_CRITICAL_DEVICE_CODES = {"pacemaker", "icd"}
_CRITICAL_DIRECTIVE_CODES = {"dnr", "ad"}
_CRITICAL_SURGERY_CODES = {"organ_transplant"}
_CRITICAL_DIAGNOSIS_CODES = {"dialysis", "pregnancy"}


def _alert(label: str, timestamp: str, reason: str, kind: str) -> dict:
    return {"label": label, "severity": "critical", "timestamp": timestamp, "reason": reason, "kind": kind}


def extract(items: list[EMRItem], patient: Patient) -> list[dict]:
    alerts: list[dict] = []

    for item in items:
        meta = item.item_metadata or {}

        if item.kind == "medication" and meta.get("class") in _CRITICAL_MED_CLASSES:
            alerts.append(_alert(item.label, item.timestamp, "항응고/항혈소판제 — 출혈 위험", "medication"))

        elif item.kind == "allergy" and meta.get("severity") in _CRITICAL_ALLERGY_SEVERITY:
            alerts.append(_alert(item.label, item.timestamp, "치명적 알레르기 — 투약 금기", "allergy"))

        elif item.kind == "device" and item.code in _CRITICAL_DEVICE_CODES:
            alerts.append(_alert(item.label, item.timestamp, "삽입형 기기 — 처치 시 주의", "device"))

        elif item.kind == "directive" and item.code in _CRITICAL_DIRECTIVE_CODES:
            alerts.append(_alert(item.label, item.timestamp, "사전연명의료의향 — 처치 범위 확인 필수", "directive"))

        elif item.kind == "surgery" and item.code in _CRITICAL_SURGERY_CODES:
            alerts.append(_alert(item.label, item.timestamp, "장기이식력 — 면역억제/거부 위험", "surgery"))

        elif item.kind == "diagnosis" and item.code in _CRITICAL_DIAGNOSIS_CODES:
            why = "임신 — 투약/영상검사 주의" if item.code == "pregnancy" else "투석 환자 — 약물/수액 주의"
            alerts.append(_alert(item.label, item.timestamp, why, "diagnosis"))

    # 혈액형은 대량수혈 대비 항상 노출
    alerts.append(_alert(f"혈액형 {patient.blood_type}", "", "대량수혈 대비", "blood_type"))
    return alerts
