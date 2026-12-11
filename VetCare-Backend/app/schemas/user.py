# DESCRIPCIÓN: Esquemas de validación para registrar propietarios y
#              responder usuarios, ocultando el hash de la contraseña.

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.domain.enums.user_role import UserRole


class UserCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, example="Juan Pérez")
    correo: EmailStr = Field(..., example="juan@cliente.com")
    password: str = Field(..., min_length=4, example="123456")
    telefono: str | None = Field(None, max_length=30, example="3001234567")
    direccion: str | None = Field(None, max_length=180, example="Calle 10 # 20-30")


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: str
    rol: UserRole
    fecha_creacion: datetime
