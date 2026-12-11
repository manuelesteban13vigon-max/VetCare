# DESCRIPCIÓN: Esquemas para registrar y consultar mascotas. Nota: no pide
#              'propietario_id' en la entrada porque se extrae del token JWT.

from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.user import UserResponse


class MascotaCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100, example="Max")
    especie: str = Field(..., min_length=1, max_length=60, example="Perro")
    raza: str | None = Field(None, max_length=80, example="Labrador")
    fecha_nacimiento: date | None = Field(None, example="2023-05-10")
    veterinario_id: int | None = Field(None, example=2)


class MascotaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    especie: str
    raza: str | None
    fecha_nacimiento: date | None
    propietario_id: int
    veterinario_id: int | None
    fecha_registro: datetime
    propietario: UserResponse | None = None