# DESCRIPCIÓN: Valida el JWT y resuelve el usuario autenticado y sus
#              permisos por rol.

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.session import get_db
from app.models.usuario import Usuario

settings = get_settings()
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """Decodifica el JWT y retorna el usuario autenticado."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado. Debes enviar un token JWT válido.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        usuario_id = int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El token JWT ha expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token JWT inválido o alterado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    usuario = db.scalar(select(Usuario).where(Usuario.id == usuario_id))
    if usuario is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado.")
    return usuario


def require_roles(roles_permitidos: list[str]):
    """Verifica que el rol del usuario esté permitido."""
    permitidos = {r.value if isinstance(r, UserRole) else str(r) for r in roles_permitidos}

    def role_checker(current_user: Usuario = Depends(get_current_user)):
        rol_actual = current_user.rol.value if isinstance(current_user.rol, UserRole) else str(current_user.rol)
        if rol_actual not in permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acceso denegado. Tu rol ({rol_actual}) no tiene permisos para esta operación.",
            )
        return current_user

    return role_checker
