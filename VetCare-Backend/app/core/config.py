# DESCRIPCIÓN: Carga variables de entorno de VetCare, incluyendo los orígenes
#              permitidos para CORS desde el archivo .env.

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "VetCare API"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Orígenes separados por coma en .env (ej. "http://localhost:5173,http://127.0.0.1:5173")
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    def get_cors_origins_list(self) -> list[str]:
        """Devuelve la lista de URLs permitidas sin espacios vacíos."""
        return [
            origen.strip()
            for origen in self.cors_origins.split(",")
            if origen.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()