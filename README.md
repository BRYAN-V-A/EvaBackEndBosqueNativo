# Cabañas «Bosque Nativo» · API de reservas

Proyecto Final de Back End (INACAP): API hexagonal con Django, Oracle (FreeSQL) y React.
Grupo G08 · Reservas de cabañas con servicios adicionales (tinaja, desayuno, leña).

## Integrantes y entidades a cargo

- **Carla Caro:** huespedes, cabanas, login y permisos por rol
- **Bryan Vallejos:** reservas, detalle_servicio
- **Bastián Saez:** servicios_extra, reporte de ocupación, panel de administración

## Requisitos

- Python 3.12 o superior (con `python.exe` en el PATH)
- Visual Studio Code
- GitHub Desktop
- Una cuenta en [freesql.com](https://freesql.com) (cada integrante usa su propio esquema)
- Postman
- Node.js 20 o superior (solo para el frontend)

## Puesta en marcha desde cero

Todos los comandos se ejecutan en PowerShell dentro de Visual Studio Code.

### 1. Clonar y preparar el entorno

1. Clonar el repositorio con GitHub Desktop y abrir la carpeta en Visual Studio Code.
2. Crear y activar el entorno virtual (en la raíz del repositorio):
   ```
   python -m venv entorno
   .\entorno\Scripts\Activate.ps1
   ```
   Si PowerShell bloquea el script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
3. Instalar las dependencias (desde `BackEnd`):
   ```
   cd BackEnd
   pip install -r requirements.txt
   ```

### 2. Crear las tablas en tu esquema de FreeSQL

En freesql.com, abrir el editor SQL y ejecutar como script, en este orden, el contenido de:
1. `BackEnd/sql/01_crear_tablas.sql`
2. `BackEnd/sql/02_datos_ejemplo.sql`

Para comprobar que se crearon: `SELECT table_name FROM user_tables;` debe mostrar
`HUESPEDES`, `CABANAS`, `SERVICIOS_EXTRA`, `RESERVAS` y `DETALLE_SERVICIO`.

### 3. Configurar el archivo `.env`

1. Copiar la plantilla (desde `BackEnd`):
   ```
   Copy-Item .env.example .env
   ```
2. Generar una SECRET_KEY propia y copiar el resultado:
   ```
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
3. Abrir `.env` y completarlo (la SECRET_KEY entre comillas simples, porque puede traer símbolos):
   ```
   SECRET_KEY='clave-generada'
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DB_HOST=db.freesql.com
   DB_PORT=1521
   DB_SERVICE=servicio-de-freesql
   DB_USER=tu-usuario
   DB_PASSWORD=tu-contraseña
   ```
   Los datos de conexión salen de tu cuenta de FreeSQL (menú de la base de datos).
   El archivo `.env` nunca se sube al repositorio.

### 4. Probar el proyecto y la conexión a Oracle

```
python manage.py check
python manage.py shell -c "from django.db import connections; connections['negocio'].ensure_connection(); print('Conexion a Oracle OK')"
```

Debe responder `System check identified no issues` y `Conexion a Oracle OK`.

La conexión usa el formato `host:puerto/servicio` dentro de `NAME`
(ver `bosque_nativo_project/settings.py`); `HOST` y `PORT` quedan vacíos.

### 5. Crear la base local, los roles y los usuarios de prueba

```
python manage.py migrate
python manage.py crear_roles --usuarios --clave <una-clave-de-prueba>
```

- `migrate` crea `db.sqlite3` con las tablas de Django (usuarios, tokens, sesiones). No toca Oracle.
- **Nunca ejecutar `migrate --database negocio`.**
- `crear_roles` crea los grupos `administrador` y `recepcionista` y los usuarios `admin_prueba` y
  `recepcion_prueba` (con la clave que se indique). Los usuarios quedan en el `db.sqlite3` de cada
  computador, así que cada integrante debe ejecutar este paso.
- Opcional, para entrar al panel como superusuario: `python manage.py createsuperuser`.

### 6. Levantar el servidor

```
python manage.py runserver
```

- Panel de administración: http://localhost:8000/admin/
- API: http://localhost:8000/api/

## Estructura del repositorio

```
BackEnd/     proyecto Django (bosque_nativo_project), app reservas y carpeta sql/
frontend/    React + Vite (semana 6)
docs/        modelo ER, diccionario de datos, bitácora, preguntas tipo, colección de Postman, capturas
```

## Arquitectura hexagonal (app `reservas`)

```
reservas/
  domain/            núcleo: sin Django ni base de datos
    entities/          una entidad (dataclass) por tabla
    repositories/      puertos: interfaces abstractas de cada repositorio
  application/       lógica de negocio
    exceptions.py      excepciones de negocio
    use_cases/         casos de uso (reciben el puerto por constructor)
  infrastructure/    detalles técnicos
    models/            modelos de Django (managed = False, tablas ya creadas en Oracle)
    repositories/      adaptadores: implementan los puertos con Django ORM
    di.py              contenedor simple que entrega cada repositorio
  adaptadores/       API: serializers, vistas, rutas y permisos por rol
  admin.py, roles.py panel de administración y roles
```

**Regla de dependencia:** las dependencias apuntan hacia adentro.
`infrastructure` conoce a `application` y `domain`; `application` solo conoce a `domain`;
`domain` no importa nada de Django ni de las otras capas.

Hay dos bases de datos: `default` (SQLite: usuarios, tokens, sesiones) y `negocio` (Oracle: tablas
del negocio). Un router (`routers.py`) decide a cuál va cada modelo.

## Reglas de negocio

- **R1:** una cabaña no puede tener dos reservas no canceladas con fechas que se crucen.
- **R2:** el número de personas no supera la capacidad de la cabaña.
- **R3:** total = noches × valor_noche + servicios; mínimo 2 noches.

Estados de la reserva: pendiente → confirmada → finalizada · pendiente o confirmada → cancelada.

## Seguridad y roles

El login deja el token en una cookie **HttpOnly** (JavaScript no puede leerla) y las peticiones
que modifican datos exigen el header `X-CSRFToken` (protección CSRF). Sin sesión, la API responde 401.
Para Postman se usa el header `Authorization: Token <token>`.

**Administrador** puede:
- Ver huéspedes, cabañas, servicios y reservas
- Registrar y editar huéspedes
- Crear, confirmar y cancelar reservas (también las confirmadas)
- Cambiar tarifas (valor_noche y precio de servicios)
- Crear cabañas y servicios
- Eliminar registros

**Recepcionista** puede:
- Ver huéspedes, cabañas, servicios y reservas
- Registrar y editar huéspedes
- Crear y confirmar reservas
- Cancelar una reserva pendiente

**Recepcionista** no puede (responde 403):
- Cancelar una reserva confirmada
- Cambiar tarifas
- Crear cabañas y servicios
- Eliminar registros

Códigos HTTP:
- 200, 201, 204: éxito
- 400: dato inválido o duplicado
- 401: sin sesión
- 403: sin permiso
- 404: no existe
- 409: regla de negocio (R1, R2, R3, estado inválido, borrado protegido)

## Endpoints principales

Sesión:
- `GET /api/auth/csrf/`: obtiene el token CSRF
- `POST /api/auth/login/`: inicia sesión (cookie HttpOnly)
- `GET /api/auth/me/`: usuario y rol de la sesión
- `POST /api/auth/logout/`: cierra sesión
- `POST /api/token/`: token para Postman (`username` y `password`)

Huéspedes, cabañas y servicios extra (`huespedes`, `cabanas`, `servicios`):
- `GET /api/<recurso>/` y `POST /api/<recurso>/`: listar y crear
- `GET /api/<recurso>/<id>/`, `PUT` y `DELETE`: detalle, actualizar y eliminar

Reservas:
- `GET /api/reservas/` y `POST /api/reservas/`: listar y crear con sus servicios
- `GET /api/reservas/<id>/` y `DELETE`: detalle y eliminar (solo pendientes)
- `PUT /api/reservas/<id>/estado/`: cambiar estado, por ejemplo `{"estado": "confirmada"}`

## Pruebas de cada integrante

Se ejecutan desde `BackEnd`, con el entorno activado. **Siempre con `manage.py shell`**
(no con el botón Run de Visual Studio Code). Cada script crea datos de prueba y los borra al final.
El comando es el mismo y solo cambia el nombre del archivo:

```
python manage.py shell -c "exec(open('ARCHIVO.py', encoding='utf-8').read())"
```

Semana 2:
- Carla: `probar_capas.py`
- Bryan: `probar_capas_bryan.py`
- Bastián: `probar_capas_bastian.py`

Semana 3:
- Bryan (reservas, R1 a R3): `probar_casos_uso_bryan.py`
- Carla (login y roles): `probar_seguridad_carla.py`

El script de seguridad pide la clave de `admin_prueba` y `recepcion_prueba`.

## Usuarios de prueba

Se crean con `python manage.py crear_roles --usuarios --clave <clave>`:
- `admin_prueba`: rol administrador
- `recepcion_prueba`: rol recepcionista

La clave la elige cada integrante al crearlos.

## Avance por semana

- **Semana 1:** modelo ER, diccionario de datos, scripts SQL, repositorio, proyecto Django y conexión a Oracle.
- **Semana 2:** capas hexagonales (dominio, puertos, excepciones, casos de uso, modelos, repositorios y contenedor) de huespedes, cabanas y servicios_extra, y modelos de reservas y detalle_servicio.
- **Semana 3:** casos de uso de reservas con R1, R2 y R3 y cambio de estados, panel de administración, roles (administrador y recepcionista), login y logout con cookie HttpOnly y CSRF, permisos por rol y API (serializers, vistas y rutas).