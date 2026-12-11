# DESCRIPCIÓN: Esquemas Pydantic para el inicio de sesión y la respuesta del
#              token JWT.

from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    correo: EmailStr = Field(..., example="juan@cliente.com")
    password: str = Field(..., min_length=4, example="123456")


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    rol: str
    usuario: str