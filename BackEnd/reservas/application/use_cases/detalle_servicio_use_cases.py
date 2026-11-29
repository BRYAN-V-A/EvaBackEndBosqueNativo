"""Casos de uso de DetalleServicio: consultar las lineas de una reserva existente.
Crear la reserva con sus servicios sigue siendo CrearReservaUseCase (una transaccion)."""

from typing import List
from reservas.domain.entities import DetalleServicio
from reservas.domain.repositories import DetalleServicioRepository, ReservaRepository
from reservas.application.exceptions import ReservaNoEncontradaError


class ListarDetallesReservaUseCase:
    def __init__(self, detalle_repo: DetalleServicioRepository, reserva_repo: ReservaRepository):
        self.detalle_repo = detalle_repo
        self.reserva_repo = reserva_repo

    def ejecutar(self, reserva_id: int) -> List[DetalleServicio]:
        if self.reserva_repo.obtener_por_id(reserva_id) is None:
            raise ReservaNoEncontradaError(f"No existe una reserva con id {reserva_id}")
        return self.detalle_repo.listar_por_reserva(reserva_id)
