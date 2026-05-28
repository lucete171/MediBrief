"""Emergency-code 기반 retrieval priority profile (규칙 레이어).

자유 텍스트가 아닌 predefined emergency code로 환자 EMR을 매칭하여
관련 과거력 후보를 severity + retrieval reason 과 함께 반환한다.
LLM 이 비활성일 때 이 모듈의 결과가 그대로 노출되므로,
모든 항목은 결정적(deterministic)인 한국어 reason 을 갖는다.
"""

from app.models import EMRItem

# code -> 화면 표시 라벨
EMERGENCY_CODES: dict[str, str] = {
    "chest_pain": "Chest Pain",
    "dyspnea": "Dyspnea",
    "altered_mental_status": "Altered Mental Status",
    "trauma": "Trauma",
    "stroke_alert": "Stroke Alert",
}

_SEVERITY_RANK = {"critical": 0, "High": 1, "Med": 2, "Low": 3}

# 위험 인자 코드별 기본 severity
_RISK_SEVERITY = {
    "prior_stroke": "High",
    "AFib": "High",
    "HTN": "Med",
    "DM": "Med",
    "asthma": "Med",
    "COPD": "Med",
    "smoking": "Low",
    "dyslipidemia": "Low",
    "pregnancy": "High",
    "bleeding_disorder": "High",
    "recent_surgery": "High",
    "seizure": "Med",
    "substance_use": "Med",
}

PROFILES: dict[str, dict] = {
    "chest_pain": {
        "diagnosis_codes": ["I20", "I21", "I25"],  # 협심증 / MI / CAD
        "high_med_classes": ["antiplatelet", "anticoagulant"],
        "med_classes": ["nitrate", "statin"],
        "test_keywords": ["ecg", "troponin", "심전도"],
        "risk_factors": ["smoking", "HTN", "DM", "dyslipidemia"],
    },
    "stroke_alert": {
        "diagnosis_codes": ["I63", "I64", "G45", "I48"],  # 뇌경색 / TIA / AFib
        "high_med_classes": ["anticoagulant", "antiplatelet"],
        "med_classes": ["antihypertensive"],
        "test_keywords": ["ct", "mri", "inr"],
        "risk_factors": ["prior_stroke", "AFib", "HTN", "smoking"],
    },
    "trauma": {
        "diagnosis_codes": ["D68"],  # 출혈성 질환
        "high_med_classes": ["anticoagulant", "antiplatelet"],
        "med_classes": [],
        "test_keywords": ["hb", "hct", "fast", "inr"],
        "risk_factors": ["bleeding_disorder", "recent_surgery", "pregnancy"],
    },
    "altered_mental_status": {
        "diagnosis_codes": ["E10", "E11", "G40", "I63"],  # 당뇨 / 간질 / 뇌졸중
        "high_med_classes": ["anticoagulant"],
        "med_classes": ["insulin", "sedative"],
        "test_keywords": ["glucose", "혈당", "na", "ammonia"],
        "risk_factors": ["DM", "seizure", "substance_use"],
    },
    "dyspnea": {
        "diagnosis_codes": ["J44", "J45", "I50"],  # COPD / 천식 / 심부전
        "high_med_classes": [],
        "med_classes": ["bronchodilator", "diuretic"],
        "test_keywords": ["spo2", "bnp", "cxr"],
        "risk_factors": ["COPD", "asthma", "smoking"],
    },
}


def _classify(item: EMRItem, profile: dict) -> tuple[str, str] | None:
    """단일 EMR 항목을 profile 에 비추어 (severity, reason) 으로 분류. 무관하면 None."""
    meta = item.item_metadata or {}

    if item.kind == "diagnosis" and any(item.code.startswith(p) for p in profile["diagnosis_codes"]):
        return "High", "현재 응급 코드와 직접 관련된 진단"

    if item.kind == "medication":
        cls = meta.get("class")
        if cls in profile["high_med_classes"]:
            if cls in ("anticoagulant", "antiplatelet"):
                return "High", "항응고/항혈소판제 — 시술 시 출혈 위험 평가 필요"
            return "High", "현재 코드와 직접 관련된 약물"
        if cls in profile["med_classes"]:
            return "Med", "현재 코드와 관련된 복용약"

    if item.kind == "test":
        hay = f"{item.label} {item.code}".lower()
        if any(kw in hay for kw in profile["test_keywords"]):
            return "Med", "현재 평가의 baseline 비교 자료"

    risk = meta.get("risk") or item.code
    if risk in profile["risk_factors"]:
        sev = _RISK_SEVERITY.get(risk, "Low")
        return sev, "현재 코드 관련 위험 인자"

    return None


def match(items: list[EMRItem], emergency_code: str) -> list[dict]:
    """emergency_code 의 priority profile 로 관련 과거력 후보를 추출·정렬."""
    profile = PROFILES.get(emergency_code)
    if profile is None:
        return []

    candidates: list[dict] = []
    for item in items:
        result = _classify(item, profile)
        if result is None:
            continue
        severity, reason = result
        candidates.append(
            {
                "label": item.label,
                "severity": severity,
                "timestamp": item.timestamp,
                "reason": reason,
                "kind": item.kind,
            }
        )

    candidates.sort(key=lambda c: (_SEVERITY_RANK.get(c["severity"], 9), _recency_key(c["timestamp"])))
    return candidates


def _recency_key(timestamp: str) -> str:
    # 최신 우선: 내림차순 정렬을 위해 역순 비교용 키 반환
    return "".join(chr(255 - ord(ch)) for ch in timestamp)
