# DESCRIPCIÓN: Script interactivo por terminal para crear el usuario
#              SUPER_ADMIN de VetCare API tras ejecutar las migraciones.
#
# Uso desde la raíz del proyecto (con venv activo):
#     python -m scripts.create_super_admin

from getpass import getpass
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.security import hash_password
from app.domain.enums.user_role import UserRole
from app.infrastructure.database.session import SessionLocal
from app.models.usuario import Usuario


def solicitar_datos() -> dict[str, str]:
    """Solicita por consola todos los datos requeridos para el SUPER_ADMIN."""
    print("\n=== CREACIÓN DEL SUPER_ADMIN (VETCARE) ===\n")

    nombre = input("Nombre completo: ").strip()
    correo = input("Correo electrónico: ").strip().lower()

    if len(nombre) < 2 or len(nombre) > 100:
        raise ValueError("El nombre debe tener entre 2 y 100 caracteres.")

    if "@" not in correo or "." not in correo.split("@")[-1]:
        raise ValueError("Debes ingresar un correo electrónico válido.")

    if len(correo) > 120:
        raise ValueError("El correo no puede superar los 120 caracteres.")

    password = getpass("Crea una contraseña (mínimo 8 caracteres): ")
    confirmacion = getpass("Confirma la contraseña: ")

    if len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")

    if password != confirmacion:
        raise ValueError("Las contraseñas no coinciden.")

    return {
        "nombre": nombre,
        "correo": correo,
        "password": password,
    }


def crear_super_admin() -> None:
    """Crea el usuario SUPER_ADMIN en MySQL si aún no existe."""
    db = SessionLocal()

    try:
        # 1. Verificar si ya existe un SUPER_ADMIN registrado
        super_admin_existente = db.scalar(
            select(Usuario).where(Usuario.rol == UserRole.SUPER_ADMIN)
        )
        if super_admin_existente:
            print("\nYa existe un SUPER_ADMIN registrado en VetCare:")
            print(f" - Nombre: {super_admin_existente.nombre}")
            print(f" - Correo: {super_admin_existente.correo}")
            return

        # 2. Pedir los datos por terminal
        datos = solicitar_datos()

        # 3. Verificar que el correo no esté usado por otro usuario
        correo_existente = db.scalar(
            select(Usuario).where(Usuario.correo == datos["correo"])
        )
        if correo_existente:
            raise ValueError("Ese correo electrónico ya está registrado en la base de datos.")

        # 4. Crear el registro con contraseña encriptada (Argon2id)
        nuevo_super_admin = Usuario(
            nombre=datos["nombre"],
            correo=datos["correo"],
            password_hash=hash_password(datos["password"]),
            rol=UserRole.SUPER_ADMIN,
        )

        db.add(nuevo_super_admin)
        db.commit()
        db.refresh(nuevo_super_admin)

        print("\nSUPER_ADMIN creado correctamente en VetCare.")
        print(f" - ID: {nuevo_super_admin.id}")
        print(f" - Nombre: {nuevo_super_admin.nombre}")
        print(f" - Correo: {nuevo_super_admin.correo}")
        print(f" - Rol: {nuevo_super_admin.rol.value}")

    except IntegrityError:
        db.rollback()
        print("\nError de integridad: el correo ya existe en la base de datos.")
    except (ValueError, SQLAlchemyError) as error:
        db.rollback()
        print(f"\nNo se pudo crear el SUPER_ADMIN: {error}")
    finally:
        db.close()


if __name__ == "__main__":
    crear_super_admin()