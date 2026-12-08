"""Lo comun a todas las vistas: autenticacion y permisos por rol.
La traduccion de errores a codigos HTTP la hace bosque_nativo_project/errores.py
(configurado en settings.py), por eso las vistas no necesitan try/except."""

from rest_framework.authentication import TokenAuthentication
from rest_framework.views import APIView

from bosque_nativo_project.autenticacion import CookieTokenAuthentication
from reservas.adaptadores.permisos import PermisoPorRol


class BaseAPIView(APIView):
    authentication_classes = [CookieTokenAuthentication, TokenAuthentication]
    permission_classes = [PermisoPorRol]
    modelo_permiso = None          # cada vista indica su modelo, ej. "cabanamodel"
