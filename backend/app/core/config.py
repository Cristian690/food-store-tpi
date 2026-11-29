"""Configuración centralizada leída desde variables de entorno."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url_tpi: str | None = None
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/food_store"
    secret_key: str | None = None
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    frontend_origin: str = "http://localhost:5173"

    @property
    def active_database_url(self) -> str:
        """Prioriza el entorno aislado del TPI sin alterar DATABASE_URL histórico."""
        return self.database_url_tpi or self.database_url


settings = Settings()
