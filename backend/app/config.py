from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # General
    database_url: str = "sqlite:///./medibrief.db"
    jwt_secret: str = "dev-only-change-me"
    jwt_ttl_seconds: int = 60 * 60 * 8
    cors_origins: str = "http://localhost:3000"

    # OmniOne CX (mobile ID, 필수과제)
    use_omnione_mock: bool = True
    omnione_cx_base_url: str = "https://cx.raonsecure.co.kr:18543"

    # OmniOne Chain (선택과제 2)
    omnione_chain_rpc_url: str = ""
    omnione_chain_api_key: str = ""
    omnione_chain_id: int = 0
    eoa_private_key: str = ""
    access_audit_contract_address: str = ""

    # LLM (하이브리드 retrieval)
    llm_provider: str = "mock"  # mock | openai | gemini
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    llm_timeout_seconds: float = 5.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
