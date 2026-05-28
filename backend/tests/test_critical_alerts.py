from app.services import critical_alerts


def _labels(alerts: list[dict]) -> list[str]:
    return [a["label"] for a in alerts]


def test_park_surfaces_all_critical_items(patients):
    patient, items = patients["park"]
    alerts = critical_alerts.extract(items, patient)
    labels = _labels(alerts)

    assert any("Warfarin" in lbl for lbl in labels)
    assert any("Pacemaker" in lbl for lbl in labels)
    assert any("DNR" in lbl for lbl in labels)
    assert any("혈액형 B+" in lbl for lbl in labels)
    # 모두 critical severity
    assert all(a["severity"] == "critical" for a in alerts)


def test_kim_only_antiplatelet_and_blood_type(patients):
    patient, items = patients["kim"]
    alerts = critical_alerts.extract(items, patient)
    labels = _labels(alerts)

    assert any("Aspirin" in lbl for lbl in labels)
    assert any("혈액형 A+" in lbl for lbl in labels)
    # Pacemaker/DNR 등은 없어야 함
    assert not any("Pacemaker" in lbl for lbl in labels)
    assert not any("DNR" in lbl for lbl in labels)


def test_lee_pregnancy_and_anaphylaxis(patients):
    patient, items = patients["lee"]
    alerts = critical_alerts.extract(items, patient)
    labels = _labels(alerts)

    assert any("임신" in lbl for lbl in labels)
    assert any("Penicillin" in lbl for lbl in labels)
    assert any("혈액형 O-" in lbl for lbl in labels)


def test_blood_type_always_present(patients):
    for pid in ("kim", "park", "lee"):
        patient, items = patients[pid]
        alerts = critical_alerts.extract(items, patient)
        assert any(a["kind"] == "blood_type" for a in alerts)
