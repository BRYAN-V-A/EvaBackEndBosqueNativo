# Prueba de login, CSRF y permisos por rol contra la API y Oracle (usa el cliente de pruebas
# de Django: no hace falta levantar el servidor).
# Desde la carpeta BackEnd, con el entorno activado y despues de `crear_roles --usuarios`:
#   python manage.py shell -c "exec(open('probar_seguridad_carla.py', encoding='utf-8').read())"
# Pide la clave de admin_prueba y recepcion_prueba. Crea datos PRUEBA-* y los borra al final.
import json
from getpass import getpass
from django.test import Client
from reservas.infrastructure.di import (
    get_reserva_repository, get_huesped_repository, get_cabana_repository, get_servicio_extra_repository,
)

H = {"HTTP_HOST": "localhost"}
clave = getpass("Clave de admin_prueba y recepcion_prueba: ")


def ok(cond, texto):
    assert cond, "FALLO: " + texto
    print("OK  ", texto)


def sesion(usuario):
    c = Client(enforce_csrf_checks=True)
    r = c.post("/api/auth/login/", json.dumps({"username": usuario, "password": clave}),
               content_type="application/json", HTTP_X_CSRFTOKEN=c.get("/api/auth/csrf/", **H).json()["csrfToken"], **H)
    assert r.status_code == 200, f"No se pudo iniciar sesion como {usuario} ({r.status_code})"
    return c, r


def enviar(c, metodo, url, datos=None):
    tok = c.get("/api/auth/csrf/", **H).json()["csrfToken"]
    return getattr(c, metodo)(url, json.dumps(datos) if datos is not None else "",
                              content_type="application/json", HTTP_X_CSRFTOKEN=tok, **H)


ids = {"reservas": [], "huesped": None, "cabana": None, "servicio": None}
try:
    ok(Client().get("/api/cabanas/", **H).status_code == 401, "sin sesion la API responde 401")
    adm, r = sesion("admin_prueba")
    ok(r.json()["rol"] == "administrador", "login administrador -> rol administrador")
    ok(r.cookies["auth_token"]["httponly"] is True, "la cookie del token es HttpOnly")
    rec, r = sesion("recepcion_prueba")
    ok(r.json()["rol"] == "recepcionista", "login recepcionista -> rol recepcionista")
    ok(rec.get("/api/auth/me/", **H).json()["username"] == "recepcion_prueba", "/api/auth/me/ con sesion")
    ok(rec.post("/api/huespedes/", "{}", content_type="application/json", **H).status_code == 403,
       "POST sin X-CSRFToken -> 403 (CSRF)")

    r = enviar(adm, "post", "/api/huespedes/", {"documento": "PRUEBA-S1", "nombre": "Prueba Seguridad", "pais": "Chile"})
    ok(r.status_code == 201, "crear huesped -> 201"); ids["huesped"] = r.json()["id"]
    ok(enviar(adm, "post", "/api/huespedes/", {"documento": "PRUEBA-S1", "nombre": "X", "pais": "Chile"}).status_code == 400,
       "documento duplicado -> 400")
    r = enviar(adm, "post", "/api/cabanas/", {"codigo": "PRUEBA-CABS", "nombre": "Cabana prueba", "capacidad": 4, "valor_noche": "50000"})
    ok(r.status_code == 201, "crear cabana -> 201"); ids["cabana"] = r.json()["id"]
    r = enviar(adm, "post", "/api/servicios/", {"nombre": "PRUEBA-Tinaja", "precio": "20000"})
    ok(r.status_code == 201, "crear servicio -> 201"); ids["servicio"] = r.json()["id"]
    ok(enviar(adm, "post", "/api/cabanas/", {"codigo": "X", "nombre": "x", "capacidad": 0, "valor_noche": "1"}).status_code == 400,
       "capacidad 0 -> 400 (no 500)")

    base = {"huesped_id": ids["huesped"], "cabana_id": ids["cabana"], "fecha_llegada": "2030-06-10",
            "fecha_salida": "2030-06-13", "n_personas": 2, "servicios": [{"servicio_id": ids["servicio"], "cantidad": 1}]}
    r = enviar(rec, "post", "/api/reservas/", base)
    ok(r.status_code == 201 and r.json()["total"] == "170000.00", "recepcionista crea reserva (3 x 50000 + 20000 = 170000)")
    rid = r.json()["id"]; ids["reservas"].append(rid)
    ok(enviar(rec, "post", "/api/reservas/", {**base, "fecha_llegada": "2030-06-12", "fecha_salida": "2030-06-15"}).status_code == 409, "R1 cruce de fechas -> 409")
    ok(enviar(rec, "post", "/api/reservas/", {**base, "n_personas": 9, "fecha_llegada": "2030-07-01", "fecha_salida": "2030-07-04"}).status_code == 409, "R2 capacidad -> 409")
    ok(enviar(rec, "post", "/api/reservas/", {**base, "fecha_llegada": "2030-07-01", "fecha_salida": "2030-07-02"}).status_code == 409, "R3 minimo 2 noches -> 409")

    ok(enviar(rec, "put", f"/api/cabanas/{ids['cabana']}/", {"valor_noche": "1"}).status_code == 403, "recepcionista cambia tarifa -> 403")
    ok(enviar(rec, "put", f"/api/servicios/{ids['servicio']}/", {"precio": "1"}).status_code == 403, "recepcionista cambia precio -> 403")
    ok(enviar(rec, "delete", f"/api/reservas/{rid}/").status_code == 403, "recepcionista borra reserva -> 403")
    ok(enviar(rec, "put", f"/api/reservas/{rid}/estado/", {"estado": "confirmada"}).status_code == 200, "recepcionista confirma -> 200")
    ok(enviar(rec, "put", f"/api/reservas/{rid}/estado/", {"estado": "cancelada"}).status_code == 403, "recepcionista cancela confirmada -> 403")
    ok(enviar(adm, "put", f"/api/reservas/{rid}/estado/", {"estado": "cancelada"}).status_code == 200, "administrador cancela confirmada -> 200")
    ok(enviar(adm, "delete", f"/api/huespedes/{ids['huesped']}/").status_code == 409, "borrar huesped con reservas -> 409")

    ok(enviar(rec, "post", "/api/auth/logout/").status_code == 204, "logout -> 204")
    ok(rec.get("/api/auth/me/", **H).status_code == 401, "tras logout /me/ -> 401")
    print("TODO OK")
finally:
    for rid in ids["reservas"]:
        get_reserva_repository().eliminar(rid)
    if ids["cabana"]: get_cabana_repository().eliminar(ids["cabana"])
    if ids["huesped"]: get_huesped_repository().eliminar(ids["huesped"])
    if ids["servicio"]: get_servicio_extra_repository().eliminar(ids["servicio"])
