# Cabañas «Bosque Nativo» · API de reservas

Proyecto Final de Back End (INACAP): API REST con arquitectura hexagonal, hecha con Django, Django REST Framework y Oracle (FreeSQL), más un frontend en React + Vite (semanas 6 y 7).
Grupo G08 · Reservas de cabañas con servicios adicionales (tinaja, desayuno, leña).
Sección D-IEI-N4-P2-C2.

## Integrantes y entidades a cargo

- Carla Caro: huespedes y cabanas, más login, logout y permisos por rol.
- Bryan Vallejos: reservas y detalle_servicio.
- Bastián Saez: servicios_extra, reporte de ocupación y panel de administración.

## Qué hay en el repositorio

- `BackEnd/`: proyecto Django (`bosque_nativo_project`) y la app `reservas`.
- `frontend/`: React + Vite (se completa en las semanas 6 y 7).
- `docs/`: modelo ER, diccionario de datos, bitácora, colección de Postman y capturas.
- `sql/`: `01_crear_tablas.sql` y `02_datos_ejemplo.sql`.

## 1. Requisitos (instalar una sola vez)

- Git y GitHub Desktop.
- Visual Studio Code con la extensión de Python.
- Python 3.12 o superior. Al instalarlo, marcar «Add Python to PATH». Descargarlo de python.org.
- Una cuenta en freesql.com (cada integrante usa su propio esquema de Oracle).
- Postman.
- Node.js 20 o superior (solo para el frontend).

## 2. Descargar el proyecto

1. Iniciar sesión en GitHub Desktop con la cuenta propia.
2. File → Clone repository → pestaña URL → `https://github.com/BRYAN-V-A/EvaBackEndBosqueNativo` → Clone.
3. Presionar «Open in Visual Studio Code».
4. En VS Code abrir una terminal (Terminal → New Terminal). Todos los comandos siguientes se escriben en esa terminal.

## 3. Preparar el backEnd (paso a paso)

Todos los comandos se ejecutan dentro de la carpeta `BackEnd`.

1. Entrar a la carpeta:
   ```
   cd BackEnd
   ```
2. Crear el entorno virtual:
   ```
   python -m venv entorno
   ```
3. Activarlo:
   ```
   .\entorno\Scripts\Activate.ps1
   ```
   - Si PowerShell bloquea el script, ejecutar antes: `Set-ExecutionPolicy -Scope Process Bypass`
   - Cuando el entorno está activo, la terminal muestra `(entorno)` al inicio.
4. Instalar las dependencias:
   ```
   python -m pip install -r requirements.txt
   ```
   Se usa `python -m pip` y no `pip` solo, porque en algunos equipos Windows bloquea `pip.exe`.
5. Crear las tablas en TU esquema de FreeSQL (solo la primera vez que se usa un esquema nuevo):
   - Entrar a freesql.com, abrir el editor SQL de tu esquema.
   - Ejecutar como script, en este orden: `sql/01_crear_tablas.sql` y luego `sql/02_datos_ejemplo.sql`.
   - Si las tablas ya existen, no se repite este paso.
6. Crear el archivo `.env` dentro de `BackEnd`:
   ```
   Copy-Item .env.example .env
   ```
   Abrirlo y completar estas líneas con los datos de TU esquema:
   ```
   DB_HOST=db.freesql.com
   DB_PORT=1521
   DB_SERVICE=el_servicio_de_tu_esquema
   DB_USER=tu_usuario_de_freesql
   DB_PASSWORD=tu_clave_de_freesql
   SECRET_KEY='una_clave_secreta_generada'
   DEBUG=True
   ```
   - Para generar la SECRET_KEY:
     ```
     python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
     ```
     Copiar el resultado entre comillas simples.
   - El archivo `.env` está en `.gitignore`: nunca se sube a GitHub y nunca se comparte por chat.
   - El archivo `.env` debe quedar en `BackEnd`, al lado de `manage.py`.
7. Revisar que el proyecto arranca:
   ```
   python manage.py check
   ```
   Debe responder `System check identified no issues (0 silenced).`
8. Probar la conexión a Oracle:
   ```
   python manage.py shell -c "from django.db import connections; connections['negocio'].ensure_connection(); print('Conexión a Oracle OK')"
   ```
9. Crear la base local (SQLite) con las tablas de usuarios, tokens y sesiones:
   ```
   python manage.py migrate
   ```
   - Nunca se ejecuta `migrate --database negocio`: las tablas de Oracle ya existen y las crean los scripts SQL, no Django.
10. Crear los grupos de permisos y los usuarios de prueba, eligiendo una clave propia (mínimo 8 caracteres, con letras y números):
    ```
    python manage.py crear_roles --usuarios --clave LaClaveQueElijas1
    ```
    - Crea los grupos `administrador` y `recepcionista`, y los usuarios `admin_prueba` y `recepcion_prueba` con esa clave.
    - La clave no se escribe en el README, en la bitácora ni en ningún archivo del repositorio.
11. Crear un superusuario para el panel de administración (opcional):
    ```
    python manage.py createsuperuser
    ```
12. Levantar el servidor:
    ```
    python manage.py runserver
    ```
    La API queda en `http://127.0.0.1:8000/api/` y el panel en `http://127.0.0.1:8000/admin/`. Para detenerlo: Ctrl + C.

## 4. Pruebas automáticas (sin levantar el servidor)

Se ejecutan desde `BackEnd`, con el entorno activo. Cada script crea datos de prueba y los borra al final.

- Verificar las capas hexagonales:
  ```
  python manage.py shell -c "exec(open('probar_capas.py', encoding='utf-8').read())"
  ```
- Probar la API de huéspedes y cabañas, la seguridad y los permisos (Carla); pide la clave que se eligió en el paso 10:
  ```
  python manage.py shell -c "exec(open('probar_api_carla.py', encoding='utf-8').read())"
  ```
- Probar los casos de uso de reservas (Bryan):
  ```
  python manage.py shell -c "exec(open('probar_casos_uso_bryan.py', encoding='utf-8').read())"
  ```
- Cada integrante tiene su propio script de prueba en `BackEnd`. Todos terminan con `TODO OK` si pasan.
- Los scripts se ejecutan siempre con `manage.py shell`, no con el botón «Run» de VS Code.

## 5. Probar la API con Postman

1. Importar `docs/postman/BosqueNativo.postman_collection.json` (Import → seleccionar el archivo).
2. En la colección, pestaña Variables, completar `usuario` (por ejemplo `admin_prueba`) y `clave`. No guardar la clave en el repositorio.
3. Dejar el servidor corriendo (`python manage.py runserver`).
4. Ejecutar primero «0. Autenticación → Obtener token»: guarda el token solo en la variable `token`.
5. Las demás peticiones envían el header `Authorization: Token <token>` automáticamente.
6. Ejecutar las carpetas en orden con Collection Runner. Cada petición verifica su código HTTP esperado.

## 6. Autenticación y roles

- Desde Postman: `POST /api/token/` con `{"username": "...", "password": "..."}` devuelve el token. Se envía en el header `Authorization: Token <token>`.
- Desde el navegador (frontend): `POST /api/auth/login/` deja el token en una cookie HttpOnly (`auth_token`). Las peticiones que modifican datos deben enviar el header `X-CSRFToken`, que se obtiene con `GET /api/auth/csrf/`.
- Otras rutas: `GET /api/auth/me/` (quién soy y mi rol) y `POST /api/auth/logout/` (invalida el token).
- Sin sesión o sin token, la API responde 401.

Roles:

- `administrador`: puede ver, crear, modificar y eliminar en todas las entidades.
- `recepcionista`: ve todo, crea y modifica huéspedes y reservas, y cambia el estado de una reserva. No cambia tarifas de cabañas ni precios de servicios, no elimina registros y no puede cancelar una reserva ya confirmada (responde 403).

## 7. Endpoints de la API

Todas las rutas empiezan con `/api/` y exigen autenticación.

Huéspedes (Carla):
- `GET /api/huespedes/`: lista paginada. Filtros: `buscar` (nombre, documento o email) y `pais`.
- `POST /api/huespedes/`: crea un huésped (201).
- `GET /api/huespedes/<id>/`: detalle.
- `PUT /api/huespedes/<id>/`: reemplaza el huésped completo (todos los campos).
- `PATCH /api/huespedes/<id>/`: cambia solo los campos enviados.
- `DELETE /api/huespedes/<id>/`: elimina (204; 409 si tiene reservas).
- El documento acepta RUT chileno (se valida el dígito verificador y se guarda como `12345678-5`) o pasaporte (5 a 20 letras o números).

Cabañas (Carla):
- `GET /api/cabanas/`: lista paginada. Filtros: `buscar`, `activa` (true o false) y `capacidad_min`.
- `POST /api/cabanas/`, `GET`, `PUT`, `PATCH` y `DELETE` en `/api/cabanas/<id>/`, igual que huéspedes. No se puede borrar una cabaña con reservas (409).

Servicios extra (Bastián):
- `GET /api/servicios-extra/`: lista paginada. Filtro: `buscar`.
- `POST /api/servicios-extra/`, y `GET`, `PUT`, `PATCH` y `DELETE` en `/api/servicios-extra/<id>/`. No se borra un servicio ya contratado (409).

Reservas (Bryan):
- `GET /api/reservas/`: lista paginada con el huésped y la cabaña anidados. Filtros: `estado`, `cabana_id`, `huesped_id`, `desde` y `hasta` (fechas AAAA-MM-DD).
- `POST /api/reservas/`: crea una reserva con sus servicios en una sola transacción. Ejemplo de cuerpo:
  ```
  {
    "huesped_id": 1,
    "cabana_id": 2,
    "fecha_llegada": "2026-12-10",
    "fecha_salida": "2026-12-13",
    "n_personas": 2,
    "servicios": [{"servicio_id": 1, "cantidad": 2}]
  }
  ```
- `GET /api/reservas/<id>/`: detalle.
- `PUT` o `PATCH /api/reservas/<id>/estado/` con `{"estado": "confirmada"}`.
- `DELETE /api/reservas/<id>/`: solo una reserva pendiente, y solo el administrador.

Reporte (Bastián):
- `GET /api/reportes/ocupacion/?desde=2026-12-01&hasta=2027-01-01`: por cabaña, noches ocupadas, porcentaje de ocupación, cantidad de reservas e ingreso por alojamiento, más el total. Las reservas canceladas no cuentan. El periodo máximo es de 366 días.

## 8. Paginación

Los listados devuelven este formato:

```
{
  "total": 28,
  "pagina": 1,
  "paginas": 3,
  "tamano": 10,
  "siguiente": "http://127.0.0.1:8000/api/huespedes/?pagina=2",
  "anterior": null,
  "resultados": [ ... ]
}
```

- Parámetros: `pagina` (por defecto 1) y `tamano` (por defecto 10, máximo 100).
- El tamaño por defecto se cambia en `BackEnd/reservas/adaptadores/paginacion.py` (`TAMANO_POR_DEFECTO`).
- Una página que no existe responde 404.

## 9. Códigos de respuesta y formato de errores

- 200: lectura o modificación correcta.
- 201: recurso creado.
- 204: eliminado, sin contenido.
- 400: datos inválidos (formato, campos faltantes, RUT incorrecto, fecha de salida anterior a la de llegada, filtro mal escrito).
- 401: sin sesión o token inválido.
- 403: el rol no tiene permiso para esa acción.
- 404: el recurso no existe.
- 409: conflicto con el estado actual: documento, código o nombre duplicado, cruce de fechas (R1), capacidad excedida (R2), menos de 2 noches (R3), cambio de estado no permitido, o borrar algo que tiene reservas.
- 503: la base de datos no responde.

Todos los errores tienen el mismo formato:

```
{"detail": "Mensaje para el usuario."}
```

Los errores de validación agregan los campos con problema:

```
{
  "detail": "Hay datos inválidos: revisa los campos indicados.",
  "campos": {"documento": ["El RUT no es válido."], "email": ["Introduzca una dirección de correo válida."]}
}
```

## 10. Reglas de negocio

- R1: una cabaña no puede tener dos reservas no canceladas con fechas que se crucen. Si una sale el mismo día que otra llega, no se cruzan.
- R2: el número de personas no supera la capacidad de la cabaña.
- R3: total = noches × valor_noche + servicios; mínimo 2 noches.
- El precio de cada servicio se guarda en la reserva al momento de contratarlo, así el total no cambia si el precio sube después.

Estados de la reserva: pendiente → confirmada → finalizada. Pendiente o confirmada → cancelada. Finalizada y cancelada no cambian más.

## 11. Arquitectura hexagonal (dentro de `BackEnd/reservas/`)

- `domain/`: entidades y puertos (interfaces de repositorio). No conoce Django.
- `application/`: casos de uso y excepciones de negocio. Solo conoce los puertos.
- `infrastructure/`: modelos Django (`managed = False`), repositorios que implementan los puertos y `di.py` (inyección de dependencias).
- `adaptadores/`: serializers, vistas, rutas, permisos y paginación (la capa HTTP).
- Regla de dependencia: las capas internas nunca importan las externas.
- Dos bases de datos: `default` (SQLite, para usuarios y tokens) y `negocio` (Oracle, para los datos del negocio). Un router decide cuál usa cada modelo.

## 12. Solución de problemas

- `pip.exe` bloqueado por Windows: usar `python -m pip install -r requirements.txt`.
- `KeyError: 'SECRET_KEY'`: el `.env` no está en `BackEnd`, tiene otro nombre (por ejemplo `.env.txt`) o le falta esa línea.
- `ImproperlyConfigured: INSTALLED_APPS ... not configured`: el script se ejecutó con el botón «Run» de VS Code. Usar `python manage.py shell -c "exec(open('archivo.py', encoding='utf-8').read())"`.
- Error `ORA-` o `DPY-` al conectar: revisar `DB_HOST`, `DB_SERVICE`, `DB_USER` y `DB_PASSWORD` del `.env`, sin espacios sobrantes.
- Login con 400: el usuario no existe o la clave no coincide. Ejecutar de nuevo el paso 10 con una clave conocida.
- `git` no se reconoce en la terminal: usar GitHub Desktop para los commits.

## 13. Cómo trabajamos en el repositorio

- Cada integrante hace commit con su propia cuenta de GitHub.
- Antes de empezar a trabajar: Fetch y Pull en GitHub Desktop.
- No se suben `.env`, `db.sqlite3` ni la carpeta `entorno`.
- La bitácora (`docs/bitacora.md`) se actualiza cada semana con lo que hizo cada integrante, incluido el uso de IA.
- Cada lunes antes de las 08:30, el último commit de `main` es la entrega de la semana.

## 14. Usuarios de prueba

- `admin_prueba`: rol administrador.
- `recepcion_prueba`: rol recepcionista.
- La clave la elige cada persona con `crear_roles --clave` y no se publica.

## 15. Avance por semana

- Semana 1: modelo ER, diccionario de datos, scripts SQL, repositorio, proyecto Django y conexión a Oracle.
- Semana 2: dominio, puertos, excepciones, casos de uso, modelos y repositorios de huéspedes, cabañas y servicios extra.
- Semana 3: reserva con detalle en una transacción, reglas R1 a R3, panel de administración, roles, login y logout.
- Semana 4: revisión del backEnd terminado: archivos ordenados y README completo. Sin cambios de funcionalidad.
- Semana 5: API REST completa con DRF: serializers de entrada y salida, PUT y PATCH, filtros, paginación, errores uniformes con códigos 400/401/403/404/409, reporte de ocupación y colección de Postman.
- Semana 6: frontend React + Vite (login, mantenciones, reserva con detalle, reporte y mensajes de error). Pendiente.
- Semana 7: demostración final y defensa. Pendiente.

## 16. Frontend (semanas 6 y 7)

Esta sección se completa cuando el frontend esté listo (comandos `npm install` y `npm run dev` dentro de `frontend/`).