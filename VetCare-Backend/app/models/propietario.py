# DESCRIPCIÓN: Tabla de perfil 'propietarios' enlazada 1 a 1 con 'usuarios'
#              mediante usuario_id único.

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.infrastructure.database.base import Base


class Propietario(Base):
    __tablename__ = "propietarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)
    direccion: Mapped[str | None] = mapped_column(String(180), nullable=True)

    # Relación inversa con Usuario y relación 1 a N con Mascota
    usuario = relationship("Usuario", back_populates="perfil_propietario")
    mascotas = relationship(
        "Mascota",
        back_populates="propietario",
        cascade="all, delete-orphan",
    )

    @property
    def nombre(self):
        return self.usuario.nombre if self.usuario else None

    @property
    def correo(self):
        return self.usuario.correo if self.usuario else None

    @property
    def rol(self):
        return self.usuario.rol if self.usuario else None

    @property
    def fecha_creacion(self):
        return self.usuario.fecha_creacion if self.usuario else None