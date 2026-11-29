# Prueba del puerto/repositorio de detalle_servicio contra Oracle.
# Desde BackEnd, con el entorno activado:
#   python manage.py shell -c "exec(open('probar_detalle_bryan.py', encoding='utf-8').read())"
from decimal import Decimal
from reservas.infrastructure.di import (
    get_huesped_repository, get_cabana_repository, get_servicio_extra_repository,
    get_reserva_repository, get_detalle_servicio_repository,
)
from reservas.application.use_cases import (
    CrearHuespedUseCase, CrearCabanaUseCase, CrearServicioUseCase,
    CrearReservaUseCase, ListarDetallesReservaUseCase,
)
from reservas.application.exceptions import ReservaNoEncontradaError
from reservas.domain.entities import DetalleServicio

h, c, s, r, d = (get_huesped_repository(), get_cabana_repository(), get_servicio_extra_repository(),
                 get_reserva_repository(), get_detalle_servicio_repository())
huesped = cabana = serv1 = serv2 = reserva = None
try:
    huesped = CrearHuespedUseCase(h).ejecutar({"documento": "PRUEBA-D1", "nombre": "Prueba Detalle", "pais": "Chile"})
    cabana = CrearCabanaUseCase(c).ejecutar({"codigo": "PRUEBA-CABD", "nombre": "Cabana prueba", "capacidad": 4, "valor_noche": 40000})
    serv1 = CrearServicioUseCase(s).ejecutar({"nombre": "PRUEBA-Tinaja-D", "precio": 20000})
    serv2 = CrearServicioUseCase(s).ejecutar({"nombre": "PRUEBA-Lena-D", "precio": 5000})
    reserva = CrearReservaUseCase(r, h, c, s).ejecutar({
        "huesped_id": huesped.id, "cabana_id": cabana.id, "fecha_llegada": "2030-08-10",
        "fecha_salida": "2030-08-13", "n_personas": 2,
        "servicios": [{"servicio_id": serv1.id, "cantidad": 1}]})
    detalles = ListarDetallesReservaUseCase(d, r).ejecutar(reserva.id)
    assert len(detalles) == 1 and detalles[0].subtotal == Decimal("20000")
    print("listar_por_reserva: OK", detalles)
    nuevo = d.guardar(DetalleServicio(reserva_id=reserva.id, servicio_id=serv2.id, cantidad=3, precio_unitario=Decimal("5000")))
    assert nuevo.subtotal == Decimal("15000") and len(d.listar_por_reserva(reserva.id)) == 2
    print("guardar (crear): OK")
    editado = d.guardar(DetalleServicio(reserva_id=reserva.id, servicio_id=serv2.id, cantidad=4, precio_unitario=Decimal("5000")))
    assert editado.cantidad == 4 and editado.subtotal == Decimal("20000") and len(d.listar_por_reserva(reserva.id)) == 2
    print("guardar (actualizar): OK")
    assert d.obtener(reserva.id, serv2.id) is not None and d.obtener(reserva.id, 99999999) is None
    assert d.eliminar(reserva.id, serv2.id) and not d.eliminar(reserva.id, serv2.id)
    assert len(d.listar_por_reserva(reserva.id)) == 1
    print("obtener y eliminar: OK")
    try:
        ListarDetallesReservaUseCase(d, r).ejecutar(99999999); raise SystemExit("debia fallar")
    except ReservaNoEncontradaError as e:
        print("reserva inexistente:", e)
    print("TODO OK")
finally:
    if reserva: r.eliminar(reserva.id)
    if cabana: c.eliminar(cabana.id)
    if huesped: h.eliminar(huesped.id)
    for sv in (serv1, serv2):
        if sv: s.eliminar(sv.id)
