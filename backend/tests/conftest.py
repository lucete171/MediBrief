import json
from pathlib import Path

import pytest

from app.models import EMRItem, Patient

_SEED = json.loads((Path(__file__).parents[1] / "app/seed/dummy_patients.json").read_text(encoding="utf-8"))


def _build(entry: dict) -> tuple[Patient, list[EMRItem]]:
    items = [EMRItem(patient_id=entry["id"], **it) for it in entry["emr_items"]]
    patient = Patient(**{k: v for k, v in entry.items() if k != "emr_items"})
    return patient, items


@pytest.fixture
def patients() -> dict[str, tuple[Patient, list[EMRItem]]]:
    return {entry["id"]: _build(entry) for entry in _SEED}
