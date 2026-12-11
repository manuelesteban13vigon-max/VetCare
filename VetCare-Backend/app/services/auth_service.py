# DESCRIPCIÓN: Autentica usuarios desde la tabla 'usuarios' y genera su JWT.

from datetime import datetime, timedelta, timezone
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.security import verify_password
from app.models.usuario import Usuario

settings = get_settings()


def crear_token_jwt(usuario: Usuario) -> dict[str, str]:
    """Genera el JWT y devuelve los datos estándar de respuesta del login."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(usuario.id),
        "rol": usuario.rol.value,
        "iat": now,
        "exp": expire,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return {
        "access_token": token,
        "token_type": "bearer",
        "rol": usuario.rol.value,
        "usuario": usuario.nombre,
    }


def autenticar_credenciales(db: Session, correo: str, password: str):
    """Valida correo y contraseña en 'usuarios'."""
    correo_norm = correo.lower().strip()
    usuario = db.scalar(select(Usuario).where(Usuario.correo == correo_norm))
    if not usuario or not verify_password(password, usuario.password_hash):
        return None
    return crear_token_jwt(usuario)
