# DESCRIPCIÓN: Tabla 'mascotas' vinculada a 'propietarios.id' y
#              opcionalmente a 'veterinarios.id'.

from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.infrastructure.database.base import Base


class Mascota(Base):
    __tablename__ = "mascotas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    especie: Mapped[str] = mapped_column(String(60), nullable=False)
    raza: Mapped[str | None] = mapped_column(String(80), nullable=True)
    fecha_nacimiento: Mapped[date | None] = mapped_column(Date, nullable=True)

    propietario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("propietarios.id", ondelete="CASCADE"), nullable=False
    )
    veterinario_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("veterinarios.id", ondelete="SET NULL"), nullable=True
    )
    fecha_registro: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    propietario = relationship("Propietario", back_populates="mascotas")
    veterinario = relationship("Veterinario", back_populates="mascotas_atendidas")