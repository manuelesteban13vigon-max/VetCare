# DESCRIPCIÓN: Esquemas de validación para registrar propietarios y
#              veterinarios, ocultando el hash de la contraseña al responder.

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.domain.enums.user_role import UserRole


class UserCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, example="Juan Pérez")
    correo: EmailStr = Field(..., example="juan@cliente.com")
    password: str = Field(..., min_length=4, example="123456")


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: str
    rol: UserRole
    fecha_creacion: datetime