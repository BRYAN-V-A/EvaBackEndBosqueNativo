from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from reservas.infrastructure.di import (
    get_reserva_repository, get_huesped_repository,
    get_cabana_repository, get_servicio_extra_repository,
)
from reservas.application.use_cases import (
    ListarReservasUseCase, ObtenerReservaUseCase, CrearReservaUseCase,
    CambiarEstadoReservaUseCase, EliminarReservaUseCase,
)
from reservas.adaptadores.permisos import es_administrador
from reservas.adaptadores.serializers import (
    ReservaSerializer, CrearReservaSerializer, CambiarEstadoReservaSerializer,
    FiltroReservaSerializer,
)
from reservas.adaptadores.paginacion import paginar
from .base import BaseAPIView


class ReservaListCreateView(BaseAPIView):
    modelo_permiso = "reservamodel"

    def get(self, request):
        """GET /api/reservas/?estado=&cabana_id=&huesped_id=&desde=&hasta=&pagina=&tamano="""
        filtros = FiltroReservaSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        reservas = ListarReservasUseCase(get_reserva_repository()).ejecutar(**filtros.validated_data)
        return paginar(request, reservas, ReservaSerializer)

    def post(self, request):
        """POST /api/reservas/ -> crea una reserva (aplica R1, R2 y R3).
        Body: {"huesped_id":1,"cabana_id":2,"fecha_llegada":"2026-12-10","fecha_salida":"2026-12-13",
               "n_personas":2,"servicios":[{"servicio_id":1,"cantidad":2}]}"""
        serializer = CrearReservaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reserva = CrearReservaUseCase(
            get_reserva_repository(), get_huesped_repository(),
            get_cabana_repository(), get_servicio_extra_repository(),
        ).ejecutar(serializer.validated_data)
        return Response(ReservaSerializer(reserva).data, status=status.HTTP_201_CREATED)


class ReservaDetailView(BaseAPIView):
    modelo_permiso = "reservamodel"

    def get(self, request, reserva_id):
        reserva = ObtenerReservaUseCase(get_reserva_repository()).ejecutar(reserva_id)
        return Response(ReservaSerializer(reserva).data)

    def delete(self, request, reserva_id):
        """Solo se elimina una reserva pendiente (lo valida el caso de uso)."""
        EliminarReservaUseCase(get_reserva_repository()).ejecutar(reserva_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ReservaEstadoView(BaseAPIView):
    modelo_permiso = "reservamodel"

    def put(self, request, reserva_id):
        """PUT o PATCH /api/reservas/<id>/estado/  Body: {"estado": "confirmada"}
        (una sola cosa se cambia, asi que PUT y PATCH hacen lo mismo)"""
        serializer = CambiarEstadoReservaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        nuevo_estado = serializer.validated_data["estado"]

        repo = get_reserva_repository()
        reserva = ObtenerReservaUseCase(repo).ejecutar(reserva_id)
        # Regla de rol: el recepcionista no cancela una reserva ya confirmada
        if nuevo_estado == "cancelada" and reserva.estado == "confirmada" \
                and not es_administrador(request.user):
            raise PermissionDenied("Solo el administrador puede cancelar una reserva confirmada.")

        reserva = CambiarEstadoReservaUseCase(repo).ejecutar(reserva_id, nuevo_estado)
        return Response(ReservaSerializer(reserva).data)

    patch = put
