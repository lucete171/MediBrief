import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import SessionLocal, get_db
from app.models import AuditLog, EMRItem, Patient
from app.schemas import AlertItem, BriefRequest, BriefResponse, Snapshot, StaffSession
from app.security import get_current_staff
from app.services import omnione_chain, retrieval
from app.services.priority_profiles import EMERGENCY_CODES

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/patients", tags=["emergency"])


@router.post("/{patient_id}/brief", response_model=BriefResponse)
def build_brief(
    patient_id: str,
    body: BriefRequest,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
    staff: StaffSession = Depends(get_current_staff),
) -> BriefResponse:
    if body.emergency_code not in EMERGENCY_CODES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="알 수 없는 emergency code")

    patient = db.get(Patient, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="환자를 찾을 수 없습니다")

    items = db.query(EMRItem).filter(EMRItem.patient_id == patient_id).all()
    result = retrieval.build_brief(patient, items, body.emergency_code)

    # 접근 이력: 응답 직후 비동기로 블록체인 기록 (5초 UI 원칙 보호)
    scope = "full" if body.emergency_override else "relevant_history"
    audit = AuditLog(
        staff_did=staff.did,
        patient_id=patient_id,
        emergency_code=body.emergency_code,
        scope=scope,
        emergency_override=body.emergency_override,
        tx_status="pending",
    )
    db.add(audit)
    db.commit()
    db.refresh(audit)

    background.add_task(
        _record_on_chain,
        audit.id,
        staff.did,
        patient.did,
        body.emergency_code,
        scope,
        body.emergency_override,
    )

    snapshot = Snapshot(
        name=patient.name,
        age=patient.age,
        sex=patient.sex,
        blood_type=patient.blood_type,
        emergency_contact=patient.emergency_contact,
        baseline=[AlertItem(**b) for b in result["snapshot_baseline"]],
    )
    return BriefResponse(
        patient_id=patient_id,
        emergency_code=body.emergency_code,
        critical_alerts=[AlertItem(**a) for a in result["critical_alerts"]],
        snapshot=snapshot,
        relevant_history=[AlertItem(**h) for h in result["relevant_history"]],
        llm_used=result["llm_used"],
    )


def _record_on_chain(
    audit_id: int,
    staff_did: str,
    patient_did: str,
    emergency_code: str,
    scope: str,
    emergency_override: bool,
) -> None:
    """백그라운드: OmniOne Chain 에 접근 이력 기록 후 AuditLog 갱신."""
    result = omnione_chain.log_access(staff_did, patient_did, emergency_code, scope, emergency_override)
    db = SessionLocal()
    try:
        audit = db.get(AuditLog, audit_id)
        if audit is not None:
            audit.tx_hash = result["tx_hash"]
            audit.tx_status = result["status"]
            db.commit()
    finally:
        db.close()
