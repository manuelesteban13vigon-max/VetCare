# DESCRIPCIÓN: Endpoints administrativos restringidos a SUPER_ADMIN para
#              registrar veterinarios y propietarios vinculados 1:1 con
#              'usuarios', y consultar listados.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.dependencies import require_roles
from app.core.security import hash_password
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.session import get_db
from app.models.propietario import Propietario
from app.models.usuario import Usuario
from app.models.veterinario import Veterinario
from app.schemas.user import UserCreate, UserResponse
from app.schemas.veterinario import VeterinarioCreate, VeterinarioResponse

router = APIRouter(prefix="/usuarios", tags=["Administración de Usuarios"])


def _serializar_veterinario(vet: Veterinario, usuario: Usuario) -> dict:
    return {
        "id": vet.id,
        "usuario_id": usuario.id,
        "nombre": usuario.nombre,
        "correo": usuario.correo,
        "especialidad": vet.especialidad,
        "tarjeta_profesional": vet.tarjeta_profesional,
        "fecha_creacion": usuario.fecha_creacion,
    }


@router.post(
    "/veterinarios",
    response_model=VeterinarioResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_veterinario(
    datos: VeterinarioCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Crea un usuario con rol VETERINARIO y su perfil 1:1 en 'veterinarios'."""
    correo_norm = datos.correo.lower().strip()
    existe_usr = db.scalar(select(Usuario).where(Usuario.correo == correo_norm))
    if existe_usr:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya se encuentra registrado.",
        )

    nuevo_usuario = Usuario(
        nombre=datos.nombre,
        correo=correo_norm,
        password_hash=hash_password(datos.password),
        rol=UserRole.VETERINARIO,
    )
    db.add(nuevo_usuario)
    db.flush()

    vet = Veterinario(
        usuario_id=nuevo_usuario.id,
        especialidad=datos.especialidad,
        tarjeta_profesional=datos.tarjeta_profesional,
    )
    db.add(vet)
    db.commit()
    db.refresh(vet)
    db.refresh(nuevo_usuario)
    return _serializar_veterinario(vet, nuevo_usuario)


@router.get("/veterinarios", response_model=list[VeterinarioResponse])
def listar_veterinarios(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Lista todos los veterinarios con datos de 'usuarios' y 'veterinarios'."""
    filas = db.execute(
        select(Veterinario, Usuario).join(Usuario, Veterinario.usuario_id == Usuario.id)
    ).all()
    return [_serializar_veterinario(vet, usr) for vet, usr in filas]


@router.post(
    "/propietarios",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_propietario_admin(
    datos: UserCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Crea un usuario con rol PROPIETARIO y su perfil 1:1 en 'propietarios'."""
    correo_norm = datos.correo.lower().strip()
    existe_usr = db.scalar(select(Usuario).where(Usuario.correo == correo_norm))
    if existe_usr:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya se encuentra registrado.",
        )

    nuevo_usuario = Usuario(
        nombre=datos.nombre,
        correo=correo_norm,
        password_hash=hash_password(datos.password),
        rol=UserRole.PROPIETARIO,
    )
    db.add(nuevo_usuario)
    db.flush()

    perfil = Propietario(
        usuario_id=nuevo_usuario.id,
        telefono=datos.telefono,
        direccion=datos.direccion,
    )
    db.add(perfil)
    db.commit()
    db.refresh(nuevo_usuario)
    return nuevo_usuario


@router.get("", response_model=list[UserResponse])
def listar_usuarios(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles([UserRole.SUPER_ADMIN])),
):
    """Lista todos los usuarios registrados en la tabla 'usuarios'."""
    return list(db.scalars(select(Usuario)).all())
