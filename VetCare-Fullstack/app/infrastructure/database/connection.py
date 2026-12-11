# DESCRIPCIÓN: Se conecta directamente al servidor MySQL mediante PyMySQL (sin
#              indicar base de datos), crea 'vetcare_db' si aún no existe en el
#              computador actual y luego crea el motor (engine) de SQLAlchemy.

import pymysql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from app.core.config import get_settings

settings = get_settings()


def ensure_database_exists() -> None:
    """Crea la base de datos de DATABASE_URL en MySQL si aún no existe."""
    url = make_url(settings.database_url)
    db_name = url.database

    if not db_name:
        return

    # Conecta únicamente al servidor MySQL (sin seleccionar base de datos)
    conn = pymysql.connect(
        host=url.host or "localhost",
        port=url.port or 3306,
        user=url.username or "root",
        password=url.password or "",
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        conn.close()


# Crea 'vetcare_db' automáticamente antes de inicializar el engine principal
ensure_database_exists()

# Motor principal de SQLAlchemy conectado a vetcare_db
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_recycle=3600,
)