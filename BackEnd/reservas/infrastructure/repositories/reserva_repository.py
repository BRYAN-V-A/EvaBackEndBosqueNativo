from datetime import date
from typing import List, Optional
from django.db import router, transaction
from reservas.domain.entities import Reserva, DetalleServicio
from reservas.domain.repositories import ReservaRepository
from reservas.infrastructure.models import ReservaModel, DetalleServicioModel


def _to_entity(m: ReservaModel) -> Reserva:
    detalles = [
        DetalleServicio(
            reserva_id=d.reserva_id, servicio_id=d.servicio_id,
            cantidad=d.cantidad, precio_unitario=d.precio_unitario,
        )
        for d in m.detalles.all()
    ]
    return Reserva(
        id=m.id, huesped_id=m.huesped_id, cabana_id=m.cabana_id,
        fecha_llegada=m.fecha_llegada, fecha_salida=m.fecha_salida,
        n_personas=m.n_personas, total=m.total, estado=m.estado, detalles=detalles,
        huesped_nombre=m.huesped.nombre, huesped_documento=m.huesped.documento,
        cabana_codigo=m.cabana.codigo, cabana_nombre=m.cabana.nombre,
    )


def _atomic():
    return transaction.atomic(using=router.db_for_write(ReservaModel))


def _consulta_base():
    return ReservaModel.objects.select_related("huesped", "cabana").prefetch_related("detalles")


class DjangoReservaRepository(ReservaRepository):

    def listar(self, estado: Optional[str] = None, cabana_id: Optional[int] = None,
               huesped_id: Optional[int] = None, desde: Optional[date] = None,
               hasta: Optional[date] = None) -> List[Reserva]:
        consulta = _consulta_base()
        if estado:
            consulta = consulta.filter(estado=estado)
        if cabana_id is not None:
            consulta = consulta.filter(cabana_id=cabana_id)
        if huesped_id is not None:
            consulta = consulta.filter(huesped_id=huesped_id)
        if desde is not None:
            consulta = consulta.filter(fecha_salida__gt=desde)
        if hasta is not None:
            consulta = consulta.filter(fecha_llegada__lt=hasta)
        return [_to_entity(m) for m in consulta.order_by("-id")]

    def obtener_por_id(self, reserva_id: int) -> Optional[Reserva]:
        m = _consulta_base().filter(id=reserva_id).first()
        return _to_entity(m) if m else None

    def hay_cruce(self, cabana_id: int, llegada: date, salida: date,
                  excluir_id: Optional[int] = None) -> bool:
        return (
            ReservaModel.objects
            .filter(cabana_id=cabana_id, fecha_llegada__lt=salida, fecha_salida__gt=llegada)
            .exclude(estado="cancelada")
            .exclude(id=excluir_id)
            .exists()
        )

    def registrar(self, reserva: Reserva) -> Reserva:
        with _atomic():
            m = ReservaModel.objects.create(
                huesped_id=reserva.huesped_id, cabana_id=reserva.cabana_id,
                fecha_llegada=reserva.fecha_llegada, fecha_salida=reserva.fecha_salida,
                n_personas=reserva.n_personas, total=reserva.total, estado=reserva.estado,
            )
            for d in reserva.detalles:
                DetalleServicioModel.objects.create(
                    reserva=m, servicio_id=d.servicio_id,
                    cantidad=d.cantidad, precio_unitario=d.precio_unitario,
                )
        return self.obtener_por_id(m.id)

    def cambiar_estado(self, reserva: Reserva, nuevo_estado: str) -> Reserva:
        ReservaModel.objects.filter(id=reserva.id).update(estado=nuevo_estado)
        return self.obtener_por_id(reserva.id)

    def eliminar(self, reserva_id: int) -> bool:
        borrados, _ = ReservaModel.objects.filter(id=reserva_id).delete()
        return borrados > 0
