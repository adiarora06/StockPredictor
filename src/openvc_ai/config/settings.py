from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    groq_api_key: str | None = None
    openai_api_key: str | None = None
    alpha_vantage_api_key: str | None = None
    finnhub_api_key: str | None = None

    primary_llm_provider: str = "groq"
    groq_model: str = "llama-3.3-70b-versatile"
    openai_model: str = "gpt-4.1-mini"

    request_timeout_seconds: float = 30.0


settings = Settings()
