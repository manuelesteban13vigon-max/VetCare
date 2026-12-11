# DESCRIPCIÓN: Registro público de propietarios e inicio de sesión JWT.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.session import get_db
from app.models.propietario import Propietario
from app.models.usuario import Usuario
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import autenticar_credenciales

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/registro", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def registrar_propietario(datos: UserCreate, db: Session = Depends(get_db)):
    """Registra un nuevo propietario y su perfil 1:1 en 'propietarios'."""
    correo_norm = datos.correo.lower().strip()
    if db.scalar(select(Usuario).where(Usuario.correo == correo_norm)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya se encuentra registrado.",
        )

    nuevo = Usuario(
        nombre=datos.nombre,
        correo=correo_norm,
        password_hash=hash_password(datos.password),
        rol=UserRole.PROPIETARIO,
    )
    db.add(nuevo)
    db.flush()

    perfil = Propietario(
        usuario_id=nuevo.id,
        telefono=datos.telefono,
        direccion=datos.direccion,
    )
    db.add(perfil)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@router.post("/login", response_model=TokenResponse)
def login(datos: LoginRequest, db: Session = Depends(get_db)):
    """Valida credenciales y devuelve el token JWT."""
    resultado = autenticar_credenciales(db, datos.correo, datos.password)
    if not resultado:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
        )

    return TokenResponse(**resultado)
