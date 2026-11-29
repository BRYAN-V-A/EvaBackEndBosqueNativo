"""Permisos por rol (administrador / recepcionista).

Los grupos y sus permisos los crea `python manage.py crear_roles` (ver roles.py).
Cada vista dice sobre que modelo trabaja (`modelo_permiso`) y esta clase traduce
el metodo HTTP al permiso de Django:
    GET -> view_    POST -> add_    PUT/PATCH -> change_    DELETE -> delete_
Sin ese permiso, la respuesta es 403 (y 401 si ni siquiera hay sesion)."""

from rest_framework.permissions import BasePermission
from reservas.roles import ROL_ADMINISTRADOR, ROL_RECEPCIONISTA

METODO_A_ACCION = {
    "GET": "view", "HEAD": "view", "OPTIONS": "view",
    "POST": "add", "PUT": "change", "PATCH": "change", "DELETE": "delete",
}


def es_administrador(user) -> bool:
    return bool(user and user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=ROL_ADMINISTRADOR).exists()
    ))


def rol_de(user) -> str:
    """Nombre del rol para mostrarlo en /api/auth/me/ y en el frontend."""
    if es_administrador(user):
        return ROL_ADMINISTRADOR
    if user.groups.filter(name=ROL_RECEPCIONISTA).exists():
        return ROL_RECEPCIONISTA
    return "sin rol"


class PermisoPorRol(BasePermission):
    message = "Tu rol no tiene permiso para esta operación."

    def has_permission(self, request, view):
        accion = METODO_A_ACCION.get(request.method)
        modelo = getattr(view, "modelo_permiso", None)
        if not (request.user and request.user.is_authenticated) or not accion or not modelo:
            return False
        return request.user.has_perm(f"reservas.{accion}_{modelo}")
