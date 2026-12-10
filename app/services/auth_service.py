# DESCRIPCIÓN: Autentica tanto a usuarios (PROPIETARIO / SUPER_ADMIN) como a
#              veterinarios de la tabla 'veterinarios' y genera su JWT.

from datetime import datetime, timedelta, timezone
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.security import verify_password
from app.models.usuario import Usuario
from app.models.veterinario import Veterinario

settings = get_settings()


def crear_token_jwt(
    entidad_id: int,
    rol_o_tipo: str,
    nombre: str,
    es_veterinario: bool = False,
) -> dict[str, str]:
    """Genera el JWT y devuelve los datos estándar de respuesta del login."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(entidad_id),
        "rol": rol_o_tipo,
        "es_veterinario": es_veterinario,
        "iat": now,
        "exp": expire,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return {
        "access_token": token,
        "token_type": "bearer",
        "rol": rol_o_tipo,
        "usuario": nombre,
    }


def autenticar_credenciales(db: Session, correo: str, password: str):
    """Valida correo y contraseña en 'usuarios' o en 'veterinarios'."""
    correo_norm = correo.lower().strip()

    usuario = db.scalar(select(Usuario).where(Usuario.correo == correo_norm))
    if usuario and verify_password(password, usuario.password_hash):
        return crear_token_jwt(
            entidad_id=usuario.id,
            rol_o_tipo=usuario.rol.value,
            nombre=usuario.nombre,
            es_veterinario=False,
        )

    vet = db.scalar(select(Veterinario).where(Veterinario.correo == correo_norm))
    if vet and verify_password(password, vet.password_hash):
        return crear_token_jwt(
            entidad_id=vet.id,
            rol_o_tipo="VETERINARIO",
            nombre=vet.nombre,
            es_veterinario=True,
        )

    return None