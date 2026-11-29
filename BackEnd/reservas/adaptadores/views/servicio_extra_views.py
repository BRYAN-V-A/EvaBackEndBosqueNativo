from dataclasses import asdict
from rest_framework import status
from rest_framework.response import Response

from reservas.infrastructure.di import get_servicio_extra_repository
from reservas.application.use_cases import (
    ListarServiciosUseCase, ObtenerServicioUseCase, CrearServicioUseCase,
    ActualizarServicioUseCase, EliminarServicioUseCase,
)
from reservas.adaptadores.serializers import ServicioExtraSerializer
from .base import BaseAPIView


class ServicioListCreateView(BaseAPIView):
    modelo_permiso = "servicioextramodel"

    def get(self, request):
        servicios = ListarServiciosUseCase(get_servicio_extra_repository()).ejecutar()
        return Response(ServicioExtraSerializer([asdict(s) for s in servicios], many=True).data)

    def post(self, request):
        serializer = ServicioExtraSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        servicio = CrearServicioUseCase(get_servicio_extra_repository()).ejecutar(
            serializer.validated_data)
        return Response(ServicioExtraSerializer(asdict(servicio)).data, status=status.HTTP_201_CREATED)


class ServicioDetailView(BaseAPIView):
    modelo_permiso = "servicioextramodel"

    def get(self, request, servicio_id):
        servicio = ObtenerServicioUseCase(get_servicio_extra_repository()).ejecutar(servicio_id)
        return Response(ServicioExtraSerializer(asdict(servicio)).data)

    def put(self, request, servicio_id):
        """Cambiar el precio es cambiar una tarifa: solo el administrador (403 al recepcionista)."""
        serializer = ServicioExtraSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        servicio = ActualizarServicioUseCase(get_servicio_extra_repository()).ejecutar(
            servicio_id, serializer.validated_data)
        return Response(ServicioExtraSerializer(asdict(servicio)).data)

    def delete(self, request, servicio_id):
        EliminarServicioUseCase(get_servicio_extra_repository()).ejecutar(servicio_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
