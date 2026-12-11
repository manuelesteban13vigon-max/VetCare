# DESCRIPCIÓN: Encripta contraseñas antes de guardarlas en MySQL y verifica
#              la contraseña ingresada durante el inicio de sesión.

from pwdlib import PasswordHash

# Hasher seguro basado en Argon2id
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Convierte una contraseña en texto plano a un hash seguro."""
    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña ingresada coincide con el hash almacenado."""
    return password_hasher.verify(plain_password, hashed_password)