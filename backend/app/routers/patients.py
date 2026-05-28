from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Patient
from app.schemas import PatientSummary, StaffSession
from app.security import get_current_staff

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=list[PatientSummary])
def list_patients(
    db: Session = Depends(get_db),
    _: StaffSession = Depends(get_current_staff),
) -> list[Patient]:
    return db.query(Patient).all()


@router.get("/{patient_id}", response_model=PatientSummary)
def get_patient(
    patient_id: str,
    db: Session = Depends(get_db),
    _: StaffSession = Depends(get_current_staff),
) -> Patient:
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="환자를 찾을 수 없습니다")
    return patient
