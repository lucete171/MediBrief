"""JWT 세션 발급/검증 및 현재 의료진 의존성."""

from datetime import datetime, timedelta, timezone

from fastapi import Cookie, HTTPException, status
from jose import JWTError, jwt

from app.config import get_settings
from app.schemas import StaffSession

_ALGORITHM = "HS256"
COOKIE_NAME = "medibrief_session"


def issue_session(staff: dict) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    claims = {
        "sub": staff["did"],
        "name": staff["name"],
        "org": staff.get("org", ""),
        "iat": now,
        "exp": now + timedelta(seconds=settings.jwt_ttl_seconds),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=_ALGORITHM)


def get_current_staff(medibrief_session: str | None = Cookie(default=None)) -> StaffSession:
    if not medibrief_session:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="의료진 인증이 필요합니다")
    settings = get_settings()
    try:
        claims = jwt.decode(medibrief_session, settings.jwt_secret, algorithms=[_ALGORITHM])
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="세션이 만료되었거나 유효하지 않습니다"
        ) from exc
    return StaffSession(did=claims["sub"], name=claims.get("name", ""), org=claims.get("org", ""))
