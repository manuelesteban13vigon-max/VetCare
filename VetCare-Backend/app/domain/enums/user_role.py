# DESCRIPCIÓN: Define los roles del sistema VetCare: SUPER_ADMIN (control
#              total), VETERINARIO (consulta clínica de mascotas) y
#              PROPIETARIO (gestión de sus propias mascotas).

import enum


class UserRole(str, enum.Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    VETERINARIO = "VETERINARIO"
    PROPIETARIO = "PROPIETARIO"