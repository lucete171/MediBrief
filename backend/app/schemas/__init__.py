from pydantic import BaseModel


class StaffSession(BaseModel):
    did: str
    name: str
    org: str = ""


class CXVerifyRequest(BaseModel):
    token: str


class PatientSummary(BaseModel):
    id: str
    did: str
    name: str
    age: int
    sex: str
    blood_type: str


class AlertItem(BaseModel):
    label: str
    severity: str  # critical | High | Med | Low
    timestamp: str = ""
    reason: str = ""
    kind: str = ""


class Snapshot(BaseModel):
    name: str
    age: int
    sex: str
    blood_type: str
    emergency_contact: str
    baseline: list[AlertItem] = []  # 기저질환/현재 복용약 등


class BriefRequest(BaseModel):
    emergency_code: str
    emergency_override: bool = False


class BriefResponse(BaseModel):
    patient_id: str
    emergency_code: str
    critical_alerts: list[AlertItem]
    snapshot: Snapshot
    relevant_history: list[AlertItem]
    llm_used: bool


class AuditEntry(BaseModel):
    id: int
    staff_did: str
    emergency_code: str
    scope: str
    emergency_override: bool
    tx_hash: str
    tx_status: str
    created_at: str
