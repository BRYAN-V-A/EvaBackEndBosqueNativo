"""Lo comun a todas las vistas: autenticacion, permisos por rol y traduccion de las
excepciones de negocio (application/exceptions.py) a codigos HTTP."""

from django.db import DatabaseError, IntegrityError
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView

from bosque_nativo_project.autenticacion import CookieTokenAuthentication
from reservas.adaptadores.permisos import PermisoPorRol
from reservas.application.exceptions import (
    NoEncontradoError, DuplicadoError, ReglaNegocioError,
)


class BaseAPIView(APIView):
    authentication_classes = [CookieTokenAuthentication, TokenAuthentication]
    permission_classes = [PermisoPorRol]
    modelo_permiso = None          # cada vista indica su modelo, ej. "cabanamodel"

    def handle_exception(self, exc):
        if isinstance(exc, NoEncontradoError):
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        if isinstance(exc, DuplicadoError):
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        if isinstance(exc, ReglaNegocioError):
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        # Red de seguridad: si Oracle rechaza un dato (CHECK, UNIQUE, FK) que ningun caso de
        # uso detecto antes, el cliente recibe un error claro y no un 500.
        if isinstance(exc, IntegrityError):
            return Response({"detail": "El dato viola una restricción de la base de datos."},
                            status=status.HTTP_409_CONFLICT)
        if isinstance(exc, DatabaseError):
            return Response({"detail": "Dato inválido para la base de datos."},
                            status=status.HTTP_400_BAD_REQUEST)
        return super().handle_exception(exc)
