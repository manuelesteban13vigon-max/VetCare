# DESCRIPCIÓN: Importa todos los modelos ORM para que SQLAlchemy y Alembic
#              registren sus tablas y claves foráneas en Base.metadata.

from app.infrastructure.database.base import Base
from app.models.mascota import Mascota
from app.models.propietario import Propietario
from app.models.usuario import Usuario
from app.models.veterinario import Veterinario

__all__ = [
    "Base",
    "Usuario",
    "Propietario",
    "Veterinario",
    "Mascota",
]