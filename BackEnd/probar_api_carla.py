# Prueba de la API de Carla (huespedes y cabanas) + seguridad, contra la API y Oracle
# (usa el cliente de pruebas de Django: no hace falta levantar el servidor).
# Desde la carpeta BackEnd, con el entorno activado y despues de `crear_roles --usuarios`:
#   python manage.py shell -c "exec(open('probar_api_carla.py', encoding='utf-8').read())"
# Pide la clave de admin_prueba y recepcion_prueba. Crea datos PRUEBA y los borra al final.
import json
from getpass import getpass
from django.test import Client
from reservas.infrastructure.di import (
    get_reserva_repository, get_huesped_repository, get_cabana_repository,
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
    return c


def enviar(c, metodo, url, datos=None):
    tok = c.get("/api/auth/csrf/", **H).json()["csrfToken"]
    return getattr(c, metodo)(url, json.dumps(datos) if datos is not None else "",
                              content_type="application/json", HTTP_X_CSRFTOKEN=tok, **H)


huespedes, cabanas, reservas = [], [], []


def crear_huesped(datos):
    r = enviar(adm, "post", "/api/huespedes/", datos)
    if r.status_code == 201:
        huespedes.append(r.json()["id"])
    return r


def crear_cabana(datos):
    r = enviar(adm, "post", "/api/cabanas/", datos)
    if r.status_code == 201:
        cabanas.append(r.json()["id"])
    return r


try:
    # ---------- seguridad ----------
    r = Client().get("/api/cabanas/", **H)
    ok(r.status_code == 401 and set(r.json()) == {"detail"}, "sin sesion -> 401 con formato {detail}")
    adm, rec = sesion("admin_prueba"), sesion("recepcion_prueba")
    ok(rec.post("/api/huespedes/", "{}", content_type="application/json", **H).status_code == 403,
       "POST sin X-CSRFToken -> 403 (CSRF)")

    # ---------- huespedes: validacion ----------
    r = crear_huesped({"documento": "99999999-0", "nombre": "Prueba Rut", "pais": "Chile"})
    ok(r.status_code == 400 and "documento" in r.json()["campos"], "RUT con digito verificador malo -> 400 en el campo documento")
    r = crear_huesped({"documento": "AB", "nombre": "Prueba Pasaporte", "pais": "Alemania"})
    ok(r.status_code == 400, "pasaporte muy corto -> 400")
    r = crear_huesped({"documento": "PRUEBA123", "nombre": "x", "pais": "Chile", "email": "malo"})
    ok(r.status_code == 400 and {"nombre", "email"} <= set(r.json()["campos"]), "varios errores a la vez, cada uno en su campo")

    r = crear_huesped({"documento": "99.999.999-9", "nombre": "Prueba Rut", "pais": "Chile", "email": ""})
    ok(r.status_code == 201 and r.json()["documento"] == "99999999-9" and r.json()["email"] is None,
       "RUT con puntos se guarda normalizado (99999999-9) y email vacio queda null")
    hid = r.json()["id"]
    r = crear_huesped({"documento": "99999999-9", "nombre": "Otra", "pais": "Chile"})
    ok(r.status_code == 409 and set(r.json()) == {"detail"}, "documento duplicado -> 409 (no 400)")
    r = crear_huesped({"documento": "PRUEBA123", "nombre": "Prueba Pasaporte", "pais": "Alemania"})
    ok(r.status_code == 201, "pasaporte valido -> 201")

    # ---------- huespedes: PUT / PATCH ----------
    ok(enviar(adm, "put", f"/api/huespedes/{hid}/", {"nombre": "Solo nombre"}).status_code == 400, "PUT incompleto -> 400")
    r = enviar(adm, "patch", f"/api/huespedes/{hid}/", {"nombre": "Prueba Rut Editado"})
    ok(r.status_code == 200 and r.json()["nombre"] == "Prueba Rut Editado" and r.json()["pais"] == "Chile",
       "PATCH cambia solo el nombre")
    r = enviar(adm, "put", f"/api/huespedes/{hid}/", {"documento": "99999999-9", "nombre": "Prueba Rut", "pais": "Chile"})
    ok(r.status_code == 200, "PUT con todos los campos -> 200")
    ok(adm.get("/api/huespedes/99999999/", **H).status_code == 404, "huesped inexistente -> 404")

    # ---------- huespedes: paginacion y filtros ----------
    for i in range(12):
        crear_huesped({"documento": f"PRUEBAP{i:02d}", "nombre": f"Prueba Paginacion {i:02d}",
                       "pais": "Peru" if i % 2 else "Bolivia"})
    j = adm.get("/api/huespedes/?buscar=Prueba Paginacion&tamano=5", **H).json()
    ok(set(j) == {"total", "pagina", "paginas", "tamano", "siguiente", "anterior", "resultados"}, "el listado trae la estructura paginada")
    ok(j["total"] == 12 and len(j["resultados"]) == 5 and j["paginas"] == 3, "12 resultados en paginas de 5 -> 3 paginas")
    j = adm.get("/api/huespedes/?buscar=Prueba Paginacion&tamano=5&pagina=3", **H).json()
    ok(len(j["resultados"]) == 2 and j["siguiente"] is None, "la ultima pagina trae 2 y no tiene siguiente")
    ok(adm.get("/api/huespedes/?pagina=9999", **H).status_code == 404, "pagina inexistente -> 404")
    j = adm.get("/api/huespedes/?buscar=Prueba Paginacion&pais=peru", **H).json()
    ok(j["total"] == 6, "filtro por pais (sin distinguir mayusculas)")

    # ---------- cabanas ----------
    r = crear_cabana({"codigo": "PRUEBA-C1", "nombre": "Cabana Prueba Alerce", "capacidad": 4, "valor_noche": "50000"})
    ok(r.status_code == 201 and set(r.json()) == {"id", "codigo", "nombre", "capacidad", "valor_noche", "activa"}, "crear cabana -> 201")
    cid = r.json()["id"]
    crear_cabana({"codigo": "PRUEBA-C2", "nombre": "Cabana Prueba Coihue", "capacidad": 2, "valor_noche": "30000", "activa": False})
    ok(crear_cabana({"codigo": "PRUEBA-C1", "nombre": "Repetida", "capacidad": 2, "valor_noche": "1"}).status_code == 409,
       "codigo duplicado -> 409")
    r = crear_cabana({"codigo": "X", "nombre": "x", "capacidad": 0, "valor_noche": "-1"})
    ok(r.status_code == 400 and {"nombre", "capacidad", "valor_noche"} <= set(r.json()["campos"]), "datos invalidos -> 400 (no 500)")
    j = adm.get("/api/cabanas/?buscar=Cabana Prueba&activa=true", **H).json()
    ok(j["total"] == 1 and j["resultados"][0]["codigo"] == "PRUEBA-C1", "filtro activa=true")
    j = adm.get("/api/cabanas/?buscar=Cabana Prueba&activa=false", **H).json()
    ok(j["total"] == 1 and j["resultados"][0]["codigo"] == "PRUEBA-C2", "filtro activa=false")
    j = adm.get("/api/cabanas/?buscar=Cabana Prueba&capacidad_min=3", **H).json()
    ok(j["total"] == 1, "filtro capacidad_min=3")
    ok(adm.get("/api/cabanas/?activa=quizas", **H).status_code == 400, "filtro invalido -> 400")

    # ---------- permisos por rol ----------
    ok(enviar(rec, "patch", f"/api/cabanas/{cid}/", {"valor_noche": "1"}).status_code == 403, "recepcionista cambia tarifa (PATCH) -> 403")
    r = enviar(adm, "patch", f"/api/cabanas/{cid}/", {"valor_noche": "55000"})
    ok(r.status_code == 200 and r.json()["valor_noche"] == "55000.00", "administrador cambia tarifa -> 200")
    ok(enviar(rec, "delete", f"/api/huespedes/{hid}/").status_code == 403, "recepcionista borra huesped -> 403")

    # ---------- reglas con reservas ----------
    base = {"huesped_id": hid, "cabana_id": cid, "fecha_llegada": "2030-06-10", "fecha_salida": "2030-06-13", "n_personas": 2}
    r = enviar(rec, "post", "/api/reservas/", base)
    ok(r.status_code == 201, "recepcionista crea reserva -> 201"); reservas.append(r.json()["id"])
    ok(enviar(rec, "post", "/api/reservas/", {**base, "fecha_llegada": "2030-06-12", "fecha_salida": "2030-06-15"}).status_code == 409,
       "R1 cruce de fechas -> 409")
    ok(enviar(adm, "delete", f"/api/huespedes/{hid}/").status_code == 409, "borrar huesped con reservas -> 409")
    ok(enviar(adm, "delete", f"/api/cabanas/{cid}/").status_code == 409, "borrar cabana con reservas -> 409")

    ok(enviar(rec, "post", "/api/auth/logout/").status_code == 204, "logout -> 204")
    ok(rec.get("/api/auth/me/", **H).status_code == 401, "tras logout /me/ -> 401")
    print("TODO OK")
finally:
    # limpieza: se borran los datos PRUEBA (primero las reservas, que dependen de huesped y cabana)
    for rid in reservas:
        get_reserva_repository().eliminar(rid)
    for cid_ in cabanas:
        get_cabana_repository().eliminar(cid_)
    for hid_ in huespedes:
        get_huesped_repository().eliminar(hid_)
