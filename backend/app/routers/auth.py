from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.config import get_settings
from app.schemas import CXVerifyRequest, StaffSession
from app.security import COOKIE_NAME, get_current_staff, issue_session
from app.services import omnione_cx

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/cx/verify", response_model=StaffSession)
def verify_cx(body: CXVerifyRequest, response: Response) -> StaffSession:
    """표준인증창 token 을 검증하여 의료진 세션(JWT 쿠키)을 발급한다."""
    try:
        staff = omnione_cx.verify_token(body.token)
    except omnione_cx.CXVerificationError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    settings = get_settings()
    response.set_cookie(
        key=COOKIE_NAME,
        value=issue_session(staff),
        httponly=True,
        samesite="lax",
        max_age=settings.jwt_ttl_seconds,
    )
    return StaffSession(**staff)


@router.get("/me", response_model=StaffSession)
def me(staff: StaffSession = Depends(get_current_staff)) -> StaffSession:
    return staff


@router.post("/logout")
def logout(response: Response) -> dict:
    response.delete_cookie(COOKIE_NAME)
    return {"ok": True}
