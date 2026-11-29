from typing import List, Optional
from reservas.domain.entities import DetalleServicio
from reservas.domain.repositories import DetalleServicioRepository
from reservas.infrastructure.models import DetalleServicioModel


def _to_entity(m: DetalleServicioModel) -> DetalleServicio:
    return DetalleServicio(
        reserva_id=m.reserva_id, servicio_id=m.servicio_id,
        cantidad=m.cantidad, precio_unitario=m.precio_unitario,
    )


class DjangoDetalleServicioRepository(DetalleServicioRepository):
    # La clave primaria es compuesta (reserva, servicio): por eso se busca
    # siempre por las dos columnas y no por un id.

    def listar_por_reserva(self, reserva_id: int) -> List[DetalleServicio]:
        return [_to_entity(m) for m in
                DetalleServicioModel.objects.filter(reserva_id=reserva_id).order_by("servicio_id")]

    def obtener(self, reserva_id: int, servicio_id: int) -> Optional[DetalleServicio]:
        m = DetalleServicioModel.objects.filter(reserva_id=reserva_id, servicio_id=servicio_id).first()
        return _to_entity(m) if m else None

    def guardar(self, detalle: DetalleServicio) -> DetalleServicio:
        filas = DetalleServicioModel.objects.filter(
            reserva_id=detalle.reserva_id, servicio_id=detalle.servicio_id)
        if filas.exists():
            filas.update(cantidad=detalle.cantidad, precio_unitario=detalle.precio_unitario)
        else:
            DetalleServicioModel.objects.create(
                reserva_id=detalle.reserva_id, servicio_id=detalle.servicio_id,
                cantidad=detalle.cantidad, precio_unitario=detalle.precio_unitario,
            )
        return self.obtener(detalle.reserva_id, detalle.servicio_id)

    def eliminar(self, reserva_id: int, servicio_id: int) -> bool:
        borrados, _ = DetalleServicioModel.objects.filter(
            reserva_id=reserva_id, servicio_id=servicio_id).delete()
        return borrados > 0
