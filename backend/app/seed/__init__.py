import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models import EMRItem, Patient

_SEED_FILE = Path(__file__).parent / "dummy_patients.json"


def seed_if_empty(db: Session) -> None:
    if db.query(Patient).first() is not None:
        return

    data = json.loads(_SEED_FILE.read_text(encoding="utf-8"))
    for entry in data:
        items = entry.pop("emr_items", [])
        patient = Patient(**entry)
        db.add(patient)
        for item in items:
            db.add(EMRItem(patient_id=patient.id, **item))
    db.commit()
