"""OmniOne CX (모바일 신분증, 필수과제) 연동 — 표준인증창 토큰 검증.

프론트의 표준인증창(OACX.LOAD_MODULE) 콜백으로 받은 token 을
백엔드가 검증·파싱하여 의료진 신원으로 변환한다.
가이드북 p.25: GET {base}/oacx/api/v1.0/trans?token={token}

USE_OMNIONE_MOCK=true 면 sandbox/네트워크 없이 모의 신원을 반환한다.
"""

import hashlib
import logging

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


class CXVerificationError(Exception):
    pass


def verify_token(token: str) -> dict:
    """표준인증창 token 검증 → {did, name, org} 반환."""
    settings = get_settings()

    if settings.use_omnione_mock:
        return _mock_identity(token)

    url = f"{settings.omnione_cx_base_url}/oacx/api/v1.0/trans"
    try:
        resp = httpx.get(url, params={"token": token}, timeout=10.0)
        resp.raise_for_status()
        payload = resp.json()
    except httpx.HTTPError as exc:
        raise CXVerificationError(f"OmniOne CX 검증 요청 실패: {exc}") from exc

    return _parse_identity(payload)


def _parse_identity(payload: dict) -> dict:
    """OmniOne CX 응답에서 의료진 신원 추출 (claim 키는 신분증 종류별 상이)."""
    data = payload.get("data", payload) or {}
    name = data.get("name") or data.get("username") or "의료진"
    org = data.get("locpanm") or data.get("issuer") or ""

    # 안정적 식별자: did/ci 우선, 없으면 신원 해시로 대체
    raw_id = data.get("did") or data.get("ci") or f"{name}:{data.get('birthdate', '')}"
    did = raw_id if str(raw_id).startswith("did:") else _derive_did(raw_id)
    return {"did": did, "name": name, "org": org}


def _derive_did(seed: str) -> str:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]
    return f"did:omn:staff-{digest}"


def _mock_identity(token: str) -> dict:
    # token 별로 안정적 did 생성 (데모 중 동일 로그인 → 동일 did)
    digest = hashlib.sha256((token or "demo").encode("utf-8")).hexdigest()[:8]
    return {
        "did": f"did:omn:staff-{digest}",
        "name": "데모 의료진",
        "org": "MediBrief 응급의료센터",
    }
