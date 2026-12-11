# DESCRIPCIÓN: Tabla de perfil 'veterinarios' enlazada 1 a 1 con 'usuarios'
#              mediante usuario_id único.

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.infrastructure.database.base import Base


class Veterinario(Base):
    __tablename__ = "veterinarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    especialidad: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tarjeta_profesional: Mapped[str | None] = mapped_column(String(60), nullable=True)

    # Relación inversa con Usuario y relación 1 a N con Mascota
    usuario = relationship("Usuario", back_populates="perfil_veterinario")
    mascotas_atendidas = relationship("Mascota", back_populates="veterinario")