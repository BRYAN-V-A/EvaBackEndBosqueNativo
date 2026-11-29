from dataclasses import asdict
from rest_framework import status
from rest_framework.response import Response

from reservas.infrastructure.di import get_huesped_repository
from reservas.application.use_cases import (
    ListarHuespedesUseCase, ObtenerHuespedUseCase, CrearHuespedUseCase,
    ActualizarHuespedUseCase, EliminarHuespedUseCase,
)
from reservas.adaptadores.serializers import HuespedSerializer
from .base import BaseAPIView


class HuespedListCreateView(BaseAPIView):
    modelo_permiso = "huespedmodel"

    def get(self, request):
        """GET /api/huespedes/ -> lista los huespedes"""
        huespedes = ListarHuespedesUseCase(get_huesped_repository()).ejecutar()
        return Response(HuespedSerializer([asdict(h) for h in huespedes], many=True).data)

    def post(self, request):
        """POST /api/huespedes/ -> registra un huesped"""
        serializer = HuespedSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        huesped = CrearHuespedUseCase(get_huesped_repository()).ejecutar(serializer.validated_data)
        return Response(HuespedSerializer(asdict(huesped)).data, status=status.HTTP_201_CREATED)


class HuespedDetailView(BaseAPIView):
    modelo_permiso = "huespedmodel"

    def get(self, request, huesped_id):
        huesped = ObtenerHuespedUseCase(get_huesped_repository()).ejecutar(huesped_id)
        return Response(HuespedSerializer(asdict(huesped)).data)

    def put(self, request, huesped_id):
        serializer = HuespedSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        huesped = ActualizarHuespedUseCase(get_huesped_repository()).ejecutar(
            huesped_id, serializer.validated_data)
        return Response(HuespedSerializer(asdict(huesped)).data)

    def delete(self, request, huesped_id):
        """DELETE /api/huespedes/<id>/ -> elimina un huesped (si no tiene reservas)"""
        EliminarHuespedUseCase(get_huesped_repository()).ejecutar(huesped_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
