"""Formato UNICO de error para toda la API. Siempre un JSON con:
    {"detail": "mensaje entendible"}
y, si el error es de validacion, ademas el campo con error:
    {"detail": "Hay datos inválidos: revisa los campos indicados.",
     "campos": {"email": ["Introduzca una dirección de correo electrónico válida."]}}

Codigos HTTP:
    400 datos invalidos · 401 sin sesion · 403 sin permiso · 404 no existe
    409 duplicado o regla de negocio · 503 base de datos no disponible
Se activa en settings.py con REST_FRAMEWORK["EXCEPTION_HANDLER"]. Asi las vistas no
necesitan try/except: lanzan la excepcion y este archivo la traduce."""

import logging
from django.db import DataError, DatabaseError, IntegrityError, OperationalError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as manejador_drf

from reservas.application.exceptions import NoEncontradoError, DuplicadoError, ReglaNegocioError

registro = logging.getLogger(__name__)


def _error(mensaje, codigo, campos=None):
    cuerpo = {"detail": mensaje}
    if campos:
        cuerpo["campos"] = campos
    return Response(cuerpo, status=codigo)


def _aplanar(detalle, prefijo=""):
    """Convierte los errores de DRF (anidados) en {"campo.sub.0": ["mensaje", ...]}."""
    planos = {}
    if isinstance(detalle, dict):
        for clave, valor in detalle.items():
            planos.update(_aplanar(valor, f"{prefijo}.{clave}" if prefijo else str(clave)))
    elif isinstance(detalle, list):
        if detalle and all(isinstance(x, (dict, list)) for x in detalle):
            for i, valor in enumerate(detalle):
                if valor:
                    planos.update(_aplanar(valor, f"{prefijo}.{i}" if prefijo else str(i)))
        else:
            planos[prefijo or "general"] = [str(x) for x in detalle]
    else:
        planos[prefijo or "general"] = [str(detalle)]
    return planos


def manejador_excepciones(exc, context):
    # --- errores de negocio (application/exceptions.py)
    if isinstance(exc, NoEncontradoError):
        return _error(str(exc), status.HTTP_404_NOT_FOUND)
    if isinstance(exc, DuplicadoError):
        # 409 y no 400: la peticion esta bien escrita; choca con un dato que YA existe
        return _error(str(exc), status.HTTP_409_CONFLICT)
    if isinstance(exc, ReglaNegocioError):
        return _error(str(exc), status.HTTP_409_CONFLICT)

    # --- validacion de formato (serializers)
    if isinstance(exc, ValidationError):
        return _error("Hay datos inválidos: revisa los campos indicados.",
                      status.HTTP_400_BAD_REQUEST, _aplanar(exc.detail))

    # --- red de seguridad: Oracle rechaza algo que nadie detecto antes
    if isinstance(exc, IntegrityError):
        return _error("El dato viola una restricción de la base de datos.", status.HTTP_409_CONFLICT)
    if isinstance(exc, DataError):
        return _error("Un dato no cabe en la base de datos (revisa largos y rangos).",
                      status.HTTP_400_BAD_REQUEST)
    if isinstance(exc, OperationalError):
        registro.exception("Base de datos no disponible")
        return _error("La base de datos no está disponible. Intenta de nuevo en un momento.",
                      status.HTTP_503_SERVICE_UNAVAILABLE)

    # --- el resto de errores de DRF/Django (401, 403, 404, 405, JSON malformado...)
    respuesta = manejador_drf(exc, context)
    if respuesta is not None:
        mensaje = respuesta.data.get("detail") if isinstance(respuesta.data, dict) else None
        return _error(str(mensaje) if mensaje else "Error en la petición.", respuesta.status_code)

    # --- error inesperado: JSON en vez de una pagina HTML, y queda en el registro
    registro.exception("Error inesperado en la API")
    if isinstance(exc, DatabaseError):
        return _error("Dato inválido para la base de datos.", status.HTTP_400_BAD_REQUEST)
    return _error("Error interno del servidor.", status.HTTP_500_INTERNAL_SERVER_ERROR)
