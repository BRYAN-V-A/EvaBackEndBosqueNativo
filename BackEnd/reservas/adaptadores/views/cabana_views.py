from dataclasses import asdict
from rest_framework import status
from rest_framework.response import Response

from reservas.infrastructure.di import get_cabana_repository
from reservas.application.use_cases import (
    ListarCabanasUseCase, ObtenerCabanaUseCase, CrearCabanaUseCase,
    ActualizarCabanaUseCase, EliminarCabanaUseCase,
)
from reservas.adaptadores.serializers import CabanaSerializer
from .base import BaseAPIView


class CabanaListCreateView(BaseAPIView):
    modelo_permiso = "cabanamodel"       # el recepcionista solo tiene view_: GET si, POST no

    def get(self, request):
        cabanas = ListarCabanasUseCase(get_cabana_repository()).ejecutar()
        return Response(CabanaSerializer([asdict(c) for c in cabanas], many=True).data)

    def post(self, request):
        serializer = CabanaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cabana = CrearCabanaUseCase(get_cabana_repository()).ejecutar(serializer.validated_data)
        return Response(CabanaSerializer(asdict(cabana)).data, status=status.HTTP_201_CREATED)


class CabanaDetailView(BaseAPIView):
    modelo_permiso = "cabanamodel"

    def get(self, request, cabana_id):
        cabana = ObtenerCabanaUseCase(get_cabana_repository()).ejecutar(cabana_id)
        return Response(CabanaSerializer(asdict(cabana)).data)

    def put(self, request, cabana_id):
        """Cambiar valor_noche es cambiar una tarifa: solo el administrador (403 al recepcionista)."""
        serializer = CabanaSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        cabana = ActualizarCabanaUseCase(get_cabana_repository()).ejecutar(
            cabana_id, serializer.validated_data)
        return Response(CabanaSerializer(asdict(cabana)).data)

    def delete(self, request, cabana_id):
        EliminarCabanaUseCase(get_cabana_repository()).ejecutar(cabana_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
