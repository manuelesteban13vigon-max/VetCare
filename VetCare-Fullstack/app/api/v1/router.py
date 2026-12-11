# DESCRIPCIÓN: Agrupa todos los routers de la versión 1 
# bajo el prefijo /api/v1.

from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.mascotas import router as mascotas_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(mascotas_router)