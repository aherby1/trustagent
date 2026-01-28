from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://trustagent:trustagent@localhost:5432/trustagent"
    database_url_sync: str = "postgresql://trustagent:trustagent@localhost:5432/trustagent"
    app_name: str = "TrustAgent"
    debug: bool = False
    nonce_expiry_seconds: int = 300  # 5 minutes
    default_trust_score: int = 50
    min_trust_score: int = 0
    max_trust_score: int = 100

    model_config = {"env_file": ".env"}


settings = Settings()
