from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    redis_url: str = "redis://localhost:6379/0"
    upstream_base_url: str = "http://127.0.0.1:9000"
    upstream_api_key: str = ""
    session_ttl_seconds: int = 3600
    policy_path: str = "configs/policy.yaml"