# ============================================================================
# ARCHIVO: app/api/v1/mascotas.py
# DESCRIPCIÓN: Endpoints de mascotas en VetCare con aislamiento por
#              propietario, consulta clínica para VETERINARIO y acceso total
#              para SUPER_ADMIN.
# ============================================================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.api.dependencies import get_current_user, require_roles
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.session import get_db
from app.models.mascota import Mascota
from app.models.propietario import Propietario
from app.models.usuario import Usuario
from app.models.veterinario import Veterinario
from app.schemas.mascota import MascotaCreate, MascotaResponse

router = APIRouter(prefix="/mascotas", tags=["Mascotas"])


def _obtener_o_crear_propietario(db: Session, usuario: Usuario) -> Propietario:
    perfil = db.scalar(select(Propietario).where(Propietario.usuario_id == usuario.id))
    if perfil is None:
        perfil = Propietario(usuario_id=usuario.id)
        db.add(perfil)
        db.flush()
    return perfil


@router.post("", response_model=MascotaResponse, status_code=status.HTTP_201_CREATED)
def registrar_mascota(
    datos: MascotaCreate,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(require_roles([UserRole.PROPIETARIO, UserRole.SUPER_ADMIN])),
):
    """Registra una mascota asociada al perfil de propietario del usuario autenticado."""
    if datos.veterinario_id is not None:
        vet = db.scalar(select(Veterinario).where(Veterinario.id == datos.veterinario_id))
        if not vet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El veterinario indicado no existe.",
            )

    perfil_prop = _obtener_o_crear_propietario(db, usuario_actual)

    mascota = Mascota(
        nombre=datos.nombre,
        especie=datos.especie,
        raza=datos.raza,
        fecha_nacimiento=datos.fecha_nacimiento,
        propietario_id=perfil_prop.id,
        veterinario_id=datos.veterinario_id,
    )
    db.add(mascota)
    db.commit()
    db.refresh(mascota)
    return mascota


@router.get("/mis-mascotas", response_model=list[MascotaResponse])
def consultar_mis_mascotas(
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(require_roles([UserRole.PROPIETARIO, UserRole.SUPER_ADMIN])),
):
    """Consulta las mascotas pertenecientes al propietario autenticado."""
    perfil_prop = db.scalar(select(Propietario).where(Propietario.usuario_id == usuario_actual.id))
    if perfil_prop is None:
        return []

    consulta = (
        select(Mascota)
        .options(joinedload(Mascota.propietario).joinedload(Propietario.usuario))
        .where(Mascota.propietario_id == perfil_prop.id)
    )
    return list(db.scalars(consulta).all())


@router.get("", response_model=list[MascotaResponse])
def consultar_todas_las_mascotas(
    solo_asignadas: bool = False,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(require_roles([UserRole.VETERINARIO, UserRole.SUPER_ADMIN])),
):
    """Permite a VETERINARIO y SUPER_ADMIN consultar todas las mascotas."""
    consulta = select(Mascota).options(joinedload(Mascota.propietario).joinedload(Propietario.usuario))
    if usuario_actual.rol == UserRole.VETERINARIO and solo_asignadas:
        vet = db.scalar(select(Veterinario).where(Veterinario.usuario_id == usuario_actual.id))
        if vet is None:
            return []
        consulta = consulta.where(Mascota.veterinario_id == vet.id)
    return list(db.scalars(consulta).all())


@router.get("/{mascota_id}", response_model=MascotaResponse)
def consultar_mascota_detalle(
    mascota_id: int,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(get_current_user),
):
    """Consulta una mascota por ID; bloquea si un PROPIETARIO intenta ver la de otro dueño."""
    mascota = db.scalar(
        select(Mascota)
        .options(joinedload(Mascota.propietario).joinedload(Propietario.usuario))
        .where(Mascota.id == mascota_id)
    )
    if not mascota:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mascota no encontrada.")

    if usuario_actual.rol == UserRole.PROPIETARIO:
        perfil_prop = db.scalar(select(Propietario).where(Propietario.usuario_id == usuario_actual.id))
        if perfil_prop is None or mascota.propietario_id != perfil_prop.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes autorización para consultar la mascota de otro propietario.",
            )
    return mascota
