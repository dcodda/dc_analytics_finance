"""
Módulo de gestión de configuración centralizada con Pydantic Settings para Mis Finanzas.
"""
import os
import secrets
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de entorno para la aplicación Mis Finanzas (DC Analytics)."""
    
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    COOKIE_NAME: str = "access_token"

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def __init__(self, **values):
        super().__init__(**values)
        # Si no existe SECRET_KEY o es vacía, generar una segura dinámicamente
        if not self.SECRET_KEY or self.SECRET_KEY.startswith("cambiar_este"):
            self.SECRET_KEY = secrets.token_hex(32)


# Instancia única de configuración
settings = Settings()
