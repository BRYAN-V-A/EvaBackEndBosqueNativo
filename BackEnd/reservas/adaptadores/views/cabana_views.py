from dataclasses import asdict
from rest_framework import status
from rest_framework.response import Response

from reservas.infrastructure.di import get_cabana_repository
from reservas.application.use_cases import (
    ListarCabanasUseCase, ObtenerCabanaUseCase, CrearCabanaUseCase,
    ActualizarCabanaUseCase, EliminarCabanaUseCase,
)
from reservas.adaptadores.paginacion import paginar
from reservas.adaptadores.serializers import (
    CabanaEntradaSerializer, CabanaSalidaSerializer, FiltroCabanaSerializer,
)
from .base import BaseAPIView


def _salida(cabana):
    return CabanaSalidaSerializer(asdict(cabana)).data


class CabanaListCreateView(BaseAPIView):
    modelo_permiso = "cabanamodel"       # el recepcionista solo tiene view_: GET si, POST no

    def get(self, request):
        """GET /api/cabanas/?buscar=alerce&activa=true&capacidad_min=4&pagina=1&tamano=10"""
        filtros = FiltroCabanaSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        cabanas = ListarCabanasUseCase(get_cabana_repository()).ejecutar(**filtros.validated_data)
        return paginar(request, [asdict(c) for c in cabanas], CabanaSalidaSerializer)

    def post(self, request):
        """POST /api/cabanas/ -> 201 (409 si el codigo ya existe)"""
        entrada = CabanaEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        cabana = CrearCabanaUseCase(get_cabana_repository()).ejecutar(entrada.validated_data)
        return Response(_salida(cabana), status=status.HTTP_201_CREATED)


class CabanaDetailView(BaseAPIView):
    modelo_permiso = "cabanamodel"

    def get(self, request, cabana_id):
        return Response(_salida(ObtenerCabanaUseCase(get_cabana_repository()).ejecutar(cabana_id)))

    def _actualizar(self, request, cabana_id, parcial):
        """Cambiar valor_noche es cambiar una tarifa: solo el administrador (403 al recepcionista)."""
        entrada = CabanaEntradaSerializer(data=request.data, partial=parcial)
        entrada.is_valid(raise_exception=True)
        cabana = ActualizarCabanaUseCase(get_cabana_repository()).ejecutar(
            cabana_id, entrada.validated_data)
        return Response(_salida(cabana))

    def put(self, request, cabana_id):
        """PUT: reemplaza la cabana (todos los campos obligatorios)."""
        return self._actualizar(request, cabana_id, parcial=False)

    def patch(self, request, cabana_id):
        """PATCH: cambia solo los campos enviados."""
        return self._actualizar(request, cabana_id, parcial=True)

    def delete(self, request, cabana_id):
        EliminarCabanaUseCase(get_cabana_repository()).ejecutar(cabana_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
