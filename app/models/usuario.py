# DESCRIPCIÓN: Tabla base 'usuarios'. Contiene datos comunes, credenciales,
#              rol y relaciones 1 a 1 con los perfiles de propietario y
#              veterinario.

from datetime import datetime
from sqlalchemy import DateTime, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.base import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    correo: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # Relaciones 1 a 1 hacia el perfil correspondiente según el rol
    perfil_propietario = relationship(
        "Propietario",
        back_populates="usuario",
        uselist=False,
        cascade="all, delete-orphan",
    )
    perfil_veterinario = relationship(
        "Veterinario",
        back_populates="usuario",
        uselist=False,
        cascade="all, delete-orphan",
    )