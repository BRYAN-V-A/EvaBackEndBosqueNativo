"""Roles del sistema (grupos de Django) y que permisos tiene cada uno.

Los grupos y usuarios viven en la base `default` (SQLite). Los permisos son los
que Django crea solos para cada modelo: add_ / change_ / delete_ / view_ + modelo.
La API (semana 3 y 5) usa estos nombres para decidir quien puede hacer que."""

ROL_ADMINISTRADOR = "administrador"
ROL_RECEPCIONISTA = "recepcionista"

# administrador: todos los permisos de todos los modelos de la app.

# recepcionista: ve todo, registra huespedes, y crea / confirma reservas.
# NO cambia tarifas (no tiene change_ en cabanas ni servicios_extra) y NO borra nada.
# "No cancela una reserva confirmada" no se puede expresar como permiso de modelo:
# lo comprueba la API mirando el rol (ver ROL_ADMINISTRADOR).
PERMISOS_RECEPCIONISTA = {
    "huespedmodel": ("view", "add", "change"),
    "cabanamodel": ("view",),
    "servicioextramodel": ("view",),
    "reservamodel": ("view", "add", "change"),
    "detalleserviciomodel": ("view", "add"),
}
