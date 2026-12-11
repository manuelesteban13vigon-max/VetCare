# DESCRIPCIÓN: Esquemas Pydantic para registrar y responder datos de un
#              veterinario vinculado a su usuario sin exponer password_hash.

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class VeterinarioCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, example="Dra. Laura Gómez")
    correo: EmailStr = Field(..., example="laura.vet@vetcare.com")
    password: str = Field(..., min_length=4, example="123456")
    especialidad: str | None = Field(None, max_length=100, example="Medicina Interna")
    tarjeta_profesional: str | None = Field(None, max_length=60, example="TP-10293")


class VeterinarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    nombre: str
    correo: str
    especialidad: str | None
    tarjeta_profesional: str | None = None
    fecha_creacion: datetime
