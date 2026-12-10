# DESCRIPCIÓN: Endpoints administrativos restringidos a SUPER_ADMIN para
#              registrar veterinarios en su tabla independiente, crear
#              propietarios y consultar listados de veterinarios y usuarios.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.dependencies import require_roles
from app.core.security import hash_password
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.session import get_db
from app.models.usuario import Usuario
from app.models.veterinario import Veterinario
from app.schemas.user import UserCreate, UserResponse
from app.schemas.veterinario import VeterinarioCreate, VeterinarioResponse

router = APIRouter(prefix="/usuarios", tags=["Administración de Usuarios"])


@router.post("/veterinarios", response_model=VeterinarioResponse, status_code=status.HTTP_201_CREATED)
def crear_veterinario(
    datos: VeterinarioCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Crea un veterinario en su propia tabla 'veterinarios'."""
    correo_norm = datos.correo.lower().strip()
    existe_vet = db.scalar(select(Veterinario).where(Veterinario.correo == correo_norm))
    existe_usr = db.scalar(select(Usuario).where(Usuario.correo == correo_norm))
    if existe_vet or existe_usr:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya se encuentra registrado.",
        )

    vet = Veterinario(
        nombre=datos.nombre,
        correo=correo_norm,
        password_hash=hash_password(datos.password),
        especialidad=datos.especialidad,
    )
    db.add(vet)
    db.commit()
    db.refresh(vet)
    return vet


@router.get("/veterinarios", response_model=list[VeterinarioResponse])
def listar_veterinarios(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Lista todos los veterinarios registrados en la tabla 'veterinarios'."""
    return list(db.scalars(select(Veterinario)).all())


@router.get("", response_model=list[UserResponse])
def listar_usuarios(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Lista todos los usuarios registrados en la tabla 'usuarios'."""
    return list(db.scalars(select(Usuario)).all())