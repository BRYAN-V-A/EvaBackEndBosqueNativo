from dataclasses import asdict
from rest_framework import status
from rest_framework.response import Response

from reservas.infrastructure.di import get_huesped_repository
from reservas.application.use_cases import (
    ListarHuespedesUseCase, ObtenerHuespedUseCase, CrearHuespedUseCase,
    ActualizarHuespedUseCase, EliminarHuespedUseCase,
)
from reservas.adaptadores.paginacion import paginar
from reservas.adaptadores.serializers import (
    HuespedEntradaSerializer, HuespedSalidaSerializer, FiltroHuespedSerializer,
)
from .base import BaseAPIView


def _salida(huesped):
    return HuespedSalidaSerializer(asdict(huesped)).data


class HuespedListCreateView(BaseAPIView):
    modelo_permiso = "huespedmodel"

    def get(self, request):
        """GET /api/huespedes/?buscar=ana&pais=Chile&pagina=1&tamano=10"""
        filtros = FiltroHuespedSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        huespedes = ListarHuespedesUseCase(get_huesped_repository()).ejecutar(**filtros.validated_data)
        return paginar(request, [asdict(h) for h in huespedes], HuespedSalidaSerializer)

    def post(self, request):
        """POST /api/huespedes/ -> 201 (409 si el documento ya existe)"""
        entrada = HuespedEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        huesped = CrearHuespedUseCase(get_huesped_repository()).ejecutar(entrada.validated_data)
        return Response(_salida(huesped), status=status.HTTP_201_CREATED)


class HuespedDetailView(BaseAPIView):
    modelo_permiso = "huespedmodel"

    def get(self, request, huesped_id):
        return Response(_salida(ObtenerHuespedUseCase(get_huesped_repository()).ejecutar(huesped_id)))

    def _actualizar(self, request, huesped_id, parcial):
        entrada = HuespedEntradaSerializer(data=request.data, partial=parcial)
        entrada.is_valid(raise_exception=True)
        huesped = ActualizarHuespedUseCase(get_huesped_repository()).ejecutar(
            huesped_id, entrada.validated_data)
        return Response(_salida(huesped))

    def put(self, request, huesped_id):
        """PUT: reemplaza el huesped (hay que enviar todos los campos obligatorios)."""
        return self._actualizar(request, huesped_id, parcial=False)

    def patch(self, request, huesped_id):
        """PATCH: cambia solo los campos enviados."""
        return self._actualizar(request, huesped_id, parcial=True)

    def delete(self, request, huesped_id):
        """DELETE -> 204 (409 si el huesped tiene reservas)"""
        EliminarHuespedUseCase(get_huesped_repository()).ejecutar(huesped_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
