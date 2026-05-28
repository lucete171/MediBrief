from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db import Base, SessionLocal, engine
from app.routers import audit, auth, emergency, patients
from app.seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(title="MediBrief API", version="0.1.0", lifespan=lifespan)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(emergency.router)
app.include_router(audit.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok", "mock": settings.use_omnione_mock, "llm": settings.llm_provider}


@app.get("/emergency-codes", tags=["meta"])
def emergency_codes() -> dict:
    from app.services.priority_profiles import EMERGENCY_CODES

    return EMERGENCY_CODES
