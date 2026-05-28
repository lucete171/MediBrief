from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog
from app.schemas import AuditEntry, StaffSession
from app.security import get_current_staff
from app.services import omnione_chain

router = APIRouter(prefix="/patients", tags=["audit"])


@router.get("/{patient_id}/audit", response_model=list[AuditEntry])
def list_audit(
    patient_id: str,
    db: Session = Depends(get_db),
    _: StaffSession = Depends(get_current_staff),
) -> list[AuditEntry]:
    rows = (
        db.query(AuditLog)
        .filter(AuditLog.patient_id == patient_id)
        .order_by(AuditLog.created_at.desc())
        .limit(20)
        .all()
    )

    # pending 트랜잭션은 confirm 여부를 폴링하여 갱신
    dirty = False
    for row in rows:
        if row.tx_status == "pending" and row.tx_hash:
            new_status = omnione_chain.get_tx_status(row.tx_hash)
            if new_status != row.tx_status:
                row.tx_status = new_status
                dirty = True
    if dirty:
        db.commit()

    return [
        AuditEntry(
            id=row.id,
            staff_did=row.staff_did,
            emergency_code=row.emergency_code,
            scope=row.scope,
            emergency_override=row.emergency_override,
            tx_hash=row.tx_hash,
            tx_status=row.tx_status,
            created_at=row.created_at.isoformat() if row.created_at else "",
        )
        for row in rows
    ]
