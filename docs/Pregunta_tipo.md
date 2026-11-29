# Preguntas tipo de la semana

## Semana 1 · Diseño, base de datos y conexión

### Carla Caro (huespedes, cabanas)
**Pregunta:** ¿Por qué `documento` en huespedes y `codigo` en cabanas tienen una restricción UNIQUE, y dónde se controla?

**Respuesta:** Porque no puede haber dos huéspedes con el mismo documento ni dos cabañas con el mismo código. En Oracle lo asegura la restricción UNIQUE de la tabla (`sql/01_crear_tablas.sql`). En la semana 2 los casos de uso lo revisan antes de guardar para devolver un error de negocio claro y no un error de la base.

### Bryan Vallejos (reservas, detalle_servicio)
**Pregunta:** ¿Por qué `detalle_servicio` no tiene un id propio y qué es la columna `subtotal`?

**Respuesta:** Su clave primaria es la pareja (id_reserva, id_servicio): un servicio aparece una sola vez por reserva, así que no hace falta otro id. Resuelve la relación muchos a muchos entre reservas y servicios_extra. `subtotal` es una columna virtual: Oracle la calcula como cantidad × precio_unitario y no se guarda ni se escribe desde Django.

### Bastián Saez (servicios_extra)
**Pregunta:** ¿Por qué el precio se guarda como NUMBER(10,2) y no como un número decimal común?

**Respuesta:** Porque es dinero y los decimales comunes (float) pueden dar errores de redondeo. NUMBER(10,2) guarda el valor exacto con dos decimales. En Python se usa `Decimal` por la misma razón. Además, un CHECK asegura que el precio no sea negativo.

## Semana 2 · Capas hexagonales de las entidades maestras

### Carla Caro (huespedes, cabanas)
**Pregunta:** ¿Qué pasa si intento borrar un huésped que tiene reservas?

**Respuesta:** El caso de uso le pregunta al repositorio si el huésped tiene reservas. Si las tiene, lanza `HuespedConReservasError` y no borra nada. El repositorio lo sabe usando la relación inversa `reservas` del modelo de reservas. Además, Oracle también lo impide con la clave foránea (PROTECT en el modelo).

### Bryan Vallejos (reservas, detalle_servicio)
**Pregunta:** ¿Por qué la reserva y sus detalles se guardan dentro de `transaction.atomic`?

**Respuesta:** Para que se guarde todo o nada. Si falla un detalle (por ejemplo, un servicio repetido), se deshace también la reserva y no queda una reserva a medias. La transacción se abre en la base de Oracle, que se obtiene con el router, y no en la SQLite por defecto.

### Bastián Saez (servicios_extra)
**Pregunta:** ¿Cómo sabe el repositorio de servicios si un servicio ya fue contratado, sin importar el modelo de Bryan?

**Respuesta:** Usa la relación inversa `detalles`, que declara el modelo de detalle_servicio con `related_name="detalles"`. Con `detalles__isnull=False` consulta si hay algún detalle asociado. Si lo hay, el caso de uso lanza `ServicioEnUsoError` y no deja eliminarlo. Así no hay un import cruzado entre los modelos.

## Pregunta común

**Pregunta:** ¿Por qué el caso de uso no importa el modelo de Django?

**Respuesta:** Por la regla de dependencia: la lógica de negocio no debe depender de detalles técnicos. El caso de uso recibe el puerto (la interfaz del repositorio) y no sabe si detrás hay Oracle, Django u otra cosa. Así se prueba sin base de datos y se puede cambiar la persistencia sin tocar la lógica.

## Semana 3 · Entidad principal, reglas de negocio y seguridad

### Carla Caro (login, CSRF y permisos por rol)
**Pregunta:** ¿Por qué la cookie del token es HttpOnly y para qué sirve el CSRF?

**Respuesta:** HttpOnly impide que JavaScript lea la cookie. Si alguien inyecta un script en la página, no puede robar el token, que es lo que pasaría si estuviera en localStorage. Como el navegador envía la cookie solo en cada petición, otro sitio podría hacer que el navegador del usuario mande una petición falsa. El CSRF lo evita: las peticiones que modifican datos (POST, PUT, DELETE) deben traer el header `X-CSRFToken`, que solo nuestro frontend conoce porque lo pide a `/api/auth/csrf/`. Sin él, la API responde 403. Para Postman se usa el header `Authorization: Token ...`, que no se envía solo y por eso no necesita CSRF.

**Demostración de R2 fallando:** crear una reserva con más personas que la capacidad de la cabaña (`POST /api/reservas/` con `n_personas` mayor). Responde 409 con "La cabaña ... admite hasta 4 personas".

### Bryan Vallejos (reservas y reglas)
**Pregunta:** Demuestra tu regla R2 fallando y explica en qué capa vive.

**Respuesta:** Se crea una reserva con más personas que la capacidad de la cabaña y responde 409. La regla vive en el caso de uso `CrearReservaUseCase`, que usa el método `admite()` de la entidad `Cabana` (dominio). El caso de uso la comprueba antes de guardar y lanza `CapacidadExcedidaError`, que la vista traduce a 409. No está en la vista ni en el modelo, así que se puede probar sin Django.

### Bastián Saez (panel de administración y roles)
**Pregunta:** ¿Por qué las reservas son de solo lectura en el panel de administración y por qué `detalle_servicio` no se registra aparte?

**Respuesta:** Las reservas se crean por la API, que aplica R1, R2 y R3. Si se crearan desde el panel, se saltarían esas reglas. `detalle_servicio` tiene clave primaria compuesta (id_reserva, id_servicio), y el admin de Django 5.2 no soporta ese tipo de clave, así que sus líneas se muestran dentro de la reserva.