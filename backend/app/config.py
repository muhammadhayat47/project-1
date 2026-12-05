"""
Central application settings, loaded from environment variables / .env.
Every "optional" key below has a safe, fully-functional fallback elsewhere
in the codebase, so the app runs end-to-end with zero configuration.
"""
from functools import lru_cache
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_DEFAULT_SECRET = "dev-only-insecure-key-change-me"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Security
    SECRET_KEY: str = INSECURE_DEFAULT_SECRET
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Optional AI provider
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Optional job data provider
    ADZUNA_APP_ID: str | None = None
    ADZUNA_APP_KEY: str | None = None

    # Live market data for the salary map (World Bank, plus Adzuna when its
    # keys above are set). Set to false to run fully offline on the built-in model.
    LIVE_DATA_ENABLED: bool = True

    # Real job listings from free, keyless public job boards (Remotive, Arbeitnow),
    # used when Adzuna keys are not set. Set to false to use only the demo feed.
    OPEN_JOB_FEEDS_ENABLED: bool = True

    # Built-in sample data (sample job listings, simulated hiring history, sample company
    # names). OFF by default so the app only ever shows real data or says "no data".
    # Turn on only for offline demos and automated tests.
    DEMO_DATA_ENABLED: bool = False

    # Optional: send real password-reset emails via SMTP. Without these, the
    # reset token is logged server-side (and returned in the API response
    # only outside production) so the flow is still fully testable.
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM_EMAIL: str = "no-reply@careernova.app"

    # App
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    DATABASE_URL: str = "sqlite:///./careernova.db"

    @model_validator(mode="after")
    def _refuse_insecure_secret_in_production(self) -> "Settings":
        # Anyone who knows the default key can forge login tokens, so never
        # let a production deployment start with it.
        if self.ENVIRONMENT.lower() == "production" and self.SECRET_KEY == INSECURE_DEFAULT_SECRET:
            raise ValueError("SECRET_KEY must be set to a strong random value when ENVIRONMENT=production")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def ai_enabled(self) -> bool:
        return bool(self.OPENAI_API_KEY)

    @property
    def live_jobs_enabled(self) -> bool:
        return bool(self.ADZUNA_APP_ID and self.ADZUNA_APP_KEY)

    @property
    def email_enabled(self) -> bool:
        return bool(self.SMTP_HOST and self.SMTP_USERNAME and self.SMTP_PASSWORD)


@lru_cache
def get_settings() -> Settings:
    return Settings()
