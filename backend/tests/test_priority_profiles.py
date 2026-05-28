from app.services import priority_profiles


def _labels(candidates: list[dict]) -> list[str]:
    return [c["label"] for c in candidates]


def test_chest_pain_surfaces_cardiac_history(patients):
    patient, items = patients["kim"]
    result = priority_profiles.match(items, "chest_pain")
    labels = _labels(result)

    # CAD 진단, Aspirin(항혈소판제)이 상위 High 로 노출되어야 함
    assert any("CAD" in lbl for lbl in labels)
    assert any("Aspirin" in lbl for lbl in labels)
    assert result[0]["severity"] == "High"
    # 모든 항목에 retrieval reason 동반
    assert all(c["reason"] for c in result)


def test_stroke_alert_prioritizes_anticoagulant_and_afib(patients):
    patient, items = patients["park"]
    result = priority_profiles.match(items, "stroke_alert")
    labels = _labels(result)

    assert any("Warfarin" in lbl for lbl in labels)
    assert any("AFib" in lbl for lbl in labels)
    assert any("CVA" in lbl for lbl in labels)
    # Warfarin(항응고제)은 High
    warfarin = next(c for c in result if "Warfarin" in c["label"])
    assert warfarin["severity"] == "High"


def test_trauma_surfaces_pregnancy_as_risk(patients):
    patient, items = patients["lee"]
    result = priority_profiles.match(items, "trauma")
    labels = _labels(result)

    # 임산부의 외상: 임신이 trauma 위험 인자로 노출
    assert any("임신" in lbl for lbl in labels)


def test_severity_sorted_high_first(patients):
    patient, items = patients["park"]
    result = priority_profiles.match(items, "stroke_alert")
    rank = {"critical": 0, "High": 1, "Med": 2, "Low": 3}
    ranks = [rank[c["severity"]] for c in result]
    assert ranks == sorted(ranks)


def test_unknown_code_returns_empty(patients):
    patient, items = patients["kim"]
    assert priority_profiles.match(items, "nonexistent") == []
