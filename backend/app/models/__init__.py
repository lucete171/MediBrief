from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    did: Mapped[str] = mapped_column(String, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    age: Mapped[int] = mapped_column(Integer)
    sex: Mapped[str] = mapped_column(String)  # M | F
    blood_type: Mapped[str] = mapped_column(String)
    emergency_contact: Mapped[str] = mapped_column(String, default="")

    emr_items: Mapped[list["EMRItem"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )


class EMRItem(Base):
    __tablename__ = "emr_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.id"), index=True)
    # diagnosis | medication | allergy | test | surgery | device | directive
    kind: Mapped[str] = mapped_column(String, index=True)
    code: Mapped[str] = mapped_column(String, default="")  # ICD-10 / ATC / 자체 키
    label: Mapped[str] = mapped_column(String)
    value: Mapped[str] = mapped_column(String, default="")
    timestamp: Mapped[str] = mapped_column(String, default="")  # YYYY-MM 또는 YYYY-MM-DD
    item_metadata: Mapped[dict] = mapped_column(JSON, default=dict)

    patient: Mapped[Patient] = relationship(back_populates="emr_items")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    staff_did: Mapped[str] = mapped_column(String, index=True)
    patient_id: Mapped[str] = mapped_column(String, index=True)
    emergency_code: Mapped[str] = mapped_column(String)
    scope: Mapped[str] = mapped_column(String)
    emergency_override: Mapped[bool] = mapped_column(default=False)
    tx_hash: Mapped[str] = mapped_column(String, default="")
    tx_status: Mapped[str] = mapped_column(String, default="pending")  # pending | confirmed | failed
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
