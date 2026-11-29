"""Puerto de salida para DetalleServicio."""

from abc import ABC, abstractmethod
from typing import List, Optional
from reservas.domain.entities import DetalleServicio


class DetalleServicioRepository(ABC):

    @abstractmethod
    def listar_por_reserva(self, reserva_id: int) -> List[DetalleServicio]:
        ...

    @abstractmethod
    def obtener(self, reserva_id: int, servicio_id: int) -> Optional[DetalleServicio]:
        ...

    @abstractmethod
    def guardar(self, detalle: DetalleServicio) -> DetalleServicio:
        """Crea la linea si no existe esa pareja (reserva, servicio), o actualiza
        cantidad y precio_unitario si ya existe."""
        ...

    @abstractmethod
    def eliminar(self, reserva_id: int, servicio_id: int) -> bool:
        ...
