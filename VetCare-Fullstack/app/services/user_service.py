# DESCRIPCIÓN: Valida credenciales contra MySQL y genera el token JWT firmado
#              con el ID y rol del usuario autenticado.

from datetime import datetime, timedelta, timezone
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import verify_password
from app.models.usuario import Usuario


def crear_token_jwt(usuario: Usuario) -> str:
    """Genera un token JWT con expiración e incluye 'sub' (ID) y 'rol'."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(usuario.id),
        "rol": usuario.rol.value,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def autenticar_usuario(db: Session, correo: str, password: str) -> Usuario | None:
    """Busca al usuario por correo y comprueba su contraseña encriptada."""
    usuario = db.scalar(select(Usuario).where(Usuario.correo == correo.lower().strip()))
    if not usuario or not verify_password(password, usuario.password_hash):
        return None
    return usuario