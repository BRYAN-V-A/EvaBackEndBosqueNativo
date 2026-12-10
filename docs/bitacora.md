# Bitácora · Cabañas «Bosque Nativo» (G08)

## Semana 1 · Diseño, base de datos y conexión

### Carla Caro
- **Qué hice:** Preparé mi computador (Python, VS Code, GitHub Desktop), cloné el repositorio, creé el entorno virtual y mi .env. Borré las tablas de la actividad anterior de mi esquema de FreeSQL, ejecuté los scripts sql/01_crear_tablas.sql y sql/02_datos_ejemplo.sql, y comprobé en user_tables que quedaron las 5 tablas y que el subtotal de detalle_servicio se calcula bien. Probé la conexión desde Django. En el reparto me quedé con huespedes y cabanas.
- **En qué archivos:** docs/modelo_er.png, docs/diccionario_datos.md, docs/seguimiento_semanal.md, docs/Guia_Proyecto_Cabanas.xlsx, docs/capturas/user_tables_carla.png, sql/01_crear_tablas.sql, sql/02_datos_ejemplo.sql, BackEnd/bosque_nativo_project/settings.py.
- **Problema que tuve y cómo lo resolví:** Al probar la conexión con Django me dio DPY-6003 (SID "26ai_un3c1" no registrado). Con HOST y PORT separados en settings.py, Django usa NAME como SID. Lo corregí dejando HOST y PORT vacíos y poniendo "servidor:puerto/servicio" (Easy Connect) en NAME. Después la conexión funcionó.
- **Qué haré la semana siguiente:** Programar las capas hexagonales de huespedes y cabanas: entidad de dominio, puerto, excepciones, casos de uso CRUD, modelo con managed = False y repositorio.
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para armar el modelo ER, el diccionario de datos, los scripts SQL, la guía de seguimiento en Excel y el README, y para diagnosticar el error DPY-6003. 
- **Qué cambié o revisé yo:** Verifiqué por mi cuenta el resultado de lo que generó la IA. Ejecuté los scripts SQL en mi esquema de FreeSQL y comprobé que se crearon las 5 tablas y que el subtotal virtual de detalle_servicio se calcula correctamente. Probé la conexión de Django con Oracle y, al aparecer el error DPY-6003, apliqué la corrección en settings.py y confirmé que la conexión funcionaba. Además, limpié mi esquema de las tablas de la actividad anterior, configuré mi propio .env con mis credenciales y organicé las carpetas docs/ y sql/ del repositorio.

### Bryan Vallejos
- **Qué hice:** Empece creando el repositorio y agregando a mis compañeros y al profesor, luego hice el BackEnd creando el entorno, bosuqe_nativo_project, reservas, requirements y .env.example, tambien por parte de todos hicimos la Base de Datos de FreeSQL para que la de todos sea igual. Basicamente hice la estructura que tendra el proyecto.
- **En qué archivos:** Todos en la carpeta BackEnd que tambien fue creada por mi, por fuera no modifique ni agregue nada.
- **Problema que tuve y cómo lo resolví:** Como fui el primero en empezar todo solo cree los archivos y no podia probar nada no tuve errores de terminal ni nada pero el que veo es que no cree el gitignore al inicio por lo que se quedo el pychache que mas tarde cosas que faltaban como eso se corrigio por mis compañeros 
- **Qué haré la semana siguiente:** Falta hablar para dividirnos algunas cosas pero lo mas probable es seguir con los archivos del BackEnd como el CRUD y puede que algo mas.
- **Uso de IA (qué pregunté y qué cambié):** Use Claude como tipo guia pero principalmente era seguir pasos que ya habiamos hecho con django en otros proyectos entonces no tuve que preguntar ni modificar nada extra y use gemini para conseguir el script de la base de datos.

### Bastián Saez
- **Qué hice:** Revisé el modelo de datos y mi tabla, servicios_extra. Ejecuté los scripts SQL en mi esquema de FreeSQL y comprobé que se crearon las 5 tablas. Preparé mi computador, creé mi .env y probé la conexión con Django, tambien revise y modifique el archivo de 'requirements.txt' para colocar las versiones especificas de lo que estamos utilizando para llevar a cabo el proyecto. 
- **En qué archivos:** requirements.txt sql/01_crear_tablas.sql, sql/02_datos_ejemplo.sql, README.md, docs/anexo_a.md y mi captura en docs/capturas/.
- **Problema que tuve y cómo lo resolví:** En la terminal no se reconocían git ni python. Instalé los dos y reinicié VS Code, y después funcionaron. 
- **Qué haré la semana siguiente:** Aun por organizar con mi equipo de trabajo, me acoplare a lo que me pidan y lo que se necesite realizar.
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para entender mas sobre el proyecto semana 1, arreglar el error de git y python y verificar si la estructura del proyecto estaba bien hecha en base a lo que la rubrica requeria. Revisé lo que me dio con el PDF y con los scripts de Carla, y no usé su settings.py porque tenía un error de conexión.
- **Extra:** Con la ayuda y guia de Bryan pude resolver los problemas y enrredos que tuve para poder desarrollar mis partes del proyecto, por mi parte analice las respuestas de la ia verifique punto por punto tomandome mi tiempo y verifique el orden y la estructura del proyecto organizandolo en base a los que solicita en la rubrica. 

## Semana 2 · Capas hexagonales de las entidades maestras

### Bastián Saez – Semana 2
- **Qué hice:** Dejé listas las capas de servicios_extra: entidad, puerto, casos de uso (crear, listar, obtener, actualizar y eliminar), modelo con managed = False y repositorio. Los casos de uso controlan nombre duplicado, precio negativo y «no encontrado», y no dejan borrar un servicio que ya se usó en una reserva. Agregué mis líneas a los archivos compartidos (__init__.py de cada capa y di.py) y agregué ServicioInvalidoError en exceptions.py.
- **En qué archivos:** servicio_extra.py en domain/entities, domain/repositories, infrastructure/models e infrastructure/repositories, servicio_extra_use_cases.py en application/use_cases, application/exceptions.py, infrastructure/di.py y los __init__.py de cada capa.
- **Problema que tuve y cómo lo resolví:**
  - Al juntar mis archivos con los de Carla quedaron marcas de conflicto de Git (<<<<<<<) en los __init__.py. Dejé las líneas de los dos y borré las marcas.
  - El archivo del puerto en domain/repositories tenía código de otra capa y daba un error de import circular. Lo reemplacé por la clase abstracta correcta.
  - Faltaba mi bloque de imports en use_cases/__init__.py, y daba NameError.
  - No tenía el entorno virtual activado (No module named 'django') ni el .env (KeyError: 'SECRET_KEY').
  - Me daba ORA-01017: en el .env la contraseña del esquema estaba en SECRET_KEY y DB_PASSWORD tenía otra. Las corregí, y aprendí que check --database negocio no prueba la conexión real.
- **Qué haré la semana siguiente:** Adaptarme al trabajo de mis compañeros y poder completar las tareas que se me asignen para los avances de la semana 3.
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para generar las capas de servicios_extra y para encontrar la causa de los errores de arriba. Leí el código para entender cómo viaja una petición (caso de uso, puerto, repositorio, modelo, Oracle). Lo que cambié: el puerto, los __init__.py, el .env y di.py y correji el error de BackEnd/reservas/domain/repositories/servicio_extra_repository.py ya que generaba conflictos en la ejecucion del codigo

### Bryan Vallejos
- **Qué hice:** Cree las entidades y los puertos junto con los juntos con los modelos y sus repositorios que fueron previamente definidos con mis compañeros que serian de mi parte del trabajo y al finalizar eso se creo un  .py para probar mi parte igual que mis compañeros y asi verificar si funciona con exepciones por si faltaba algo de alguien.
- **En qué archivos:** En la carpeta de reservas, agregando los archivos dentro de domain/entities, domain/repositories,  y tambien en infrastructure/models, infrastructure/repositories todos vinculados con su init y el tambien agregando mi parte al di.py de infrastructure y por ultimo la un .py con la prueba de que esta correcto que todos hicimos.
- **Problema que tuve y cómo lo resolví:** No tuve problemas ni a la hora de crear los archivos ni de hacer las pruebas.
- **Qué haré la semana siguiente:** Aun falta por ver con mis compañeros para dividir el trabajo correctamente pero posiblemente me toque hacer algunos CRUD y algo mas que pense que era para la semana anterior.
- **Uso de IA (qué pregunté y qué cambié):** Mas que nada Claude para hacer como una guia de que sigue o que falta para que la semana este completa pero al no tener errores no pregunte nada.

### Carla Caro
- **Qué hice:** Programé las capas hexagonales de huespedes y cabanas. En el dominio, las entidades `Huesped` y `Cabana` (esta última con los métodos `admite()` y `costo_estadia()`, que se usarán en las reglas R2 y R3) y sus puertos (`HuespedRepository` y `CabanaRepository`). En application, el archivo de excepciones y los casos de uso listar, obtener, crear, actualizar y eliminar de cada entidad, con control de duplicados (documento y código) y borrado protegido cuando hay reservas. En infrastructure, los modelos con `managed = False`, los repositorios y el contenedor `di.py`. Probé las capas contra Oracle con el script `probar_capas.py` (creó y borró datos de prueba, detectó duplicados y validó la capacidad). Después de subir todo, comprobé que el proyecto sigue funcionando.
- **En qué archivos:** `BackEnd/reservas/application/exceptions.py`, `application/use_cases/huesped_use_cases.py`, `application/use_cases/cabana_use_cases.py`, `domain/entities/huesped.py`, `domain/entities/cabana.py`, `domain/repositories/huesped_repository.py`, `domain/repositories/cabana_repository.py`, `infrastructure/models/huesped.py`, `infrastructure/models/cabana.py`, `infrastructure/repositories/huesped_repository.py`, `infrastructure/repositories/cabana_repository.py`, `infrastructure/di.py`, los `__init__.py` de cada carpeta y `BackEnd/probar_capas.py`.
- **Problema que tuve y cómo lo resolví:** Al abrir de nuevo el repositorio desde GitHub Desktop en Visual Studio Code tuve que reactivar el entorno virtual y comprobar que el `.env` y las carpetas seguían en su lugar. Revisé que las carpetas de las capas estuvieran vacías antes de copiar mis archivos, para no pisar trabajo de otros. En la terminal `git` no se reconocía, así que hice los commits y el push desde GitHub Desktop. El borrado protegido no se podía probar hasta que existiera el modelo de reservas de Brayan; quedó marcado como pendiente en el script y lo probamos cuando se subió.
- **Qué haré la semana siguiente:** completare cada tarea según lo que nos repartamos la siguiente semana. Apoyar en las reglas de negocio de la reserva (capacidad con `admite()` y total con `costo_estadia()`), y en el login, logout y roles.
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para generar el código base de las capas de huespedes y cabanas siguiendo el manual hexagonal, junto con el script de prueba. Le pedí también las capas de Brayan y de Bastián como punto de partida, que cada uno revisó y subió con su cuenta. Qué cambié o revisé yo: leí cada archivo, ejecuté el script de prueba contra mi esquema de FreeSQL, y fui capaz de explicar para qué sirve `managed = False` y cómo funciona el borrado protegido a demas de encargarme de repartir cada parte y dar recuerdo de todos los pendientes de la semana. Complete la guia semanal de pendientes a medida que avanzamos y actualice el readme a demas de preparar la pregunta tipo de la semana.

## Semana 3 · Entidad principal, reglas de negocio y seguridad:

### Bastián Saez – Semana 3
- **Qué hice:** Instalé el panel de administración y los roles (administrador y recepcionista) con el comando crear_roles. Creé el superusuario y los usuarios de prueba y probé en /admin/ que cada rol tenga permisos distintos. Corregí un error en la actualización de servicios extra ademas de adjuntar capturas con algunas partes del proceso realizado.
- **En qué archivos:** reservas/admin.py, reservas/roles.py, reservas/management/commands/crear_roles.py, servicio_extra_use_cases.py y README.md.
- **Problema que tuve y cómo lo resolví:** Todo normal dentro del proyecto, no ubieron complicaciones por mi parte dentro de esta semana
- **Qué haré la semana siguiente:** Adaptarme al trabajo de mis compañeros y poder completar las tareas que se me asignen para los avances de la semana 4
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para revisar el panel y los roles que me envió Carla y para detectar el error de _validar_precio el cual ya esta cambiado y funciona en orden. 

### Carla Caro
- **Qué hice:** Programé la seguridad de acceso de la API. Hice el login, logout y `/api/auth/me/`, con el token guardado en una cookie HttpOnly y protección CSRF (el header `X-CSRFToken` es obligatorio en las peticiones que modifican datos). Sin sesión, toda la API responde 401. Implementé los permisos por rol (administrador y recepcionista): cada vista traduce el método HTTP al permiso de Django y, sin permiso, responde 403; el recepcionista no cambia tarifas, no borra y no cancela una reserva confirmada. Agregué una vista base que traduce las excepciones de negocio a códigos HTTP (404, 400 y 409) y evita errores 500 por datos inválidos. Para poder probar los permisos creé los serializers, las vistas y las rutas de huéspedes, cabañas, servicios y reservas. Configuré DRF, CORS y la cookie en `settings.py`. Probé todo contra Oracle con `probar_seguridad_carla.py`.
- **En qué archivos:** `BackEnd/bosque_nativo_project/settings.py`, `autenticacion.py`, `auth_views.py`, `urls.py`; `BackEnd/reservas/adaptadores/permisos.py`, `adaptadores/urls.py`, `adaptadores/views/*`, `adaptadores/serializers/*`; `BackEnd/probar_seguridad_carla.py`.
- **Problema que tuve y cómo lo resolví:** Al probar el login apareció `AttributeError: type object 'Token' has no attribute 'objects'`. Mi `settings.py` no tenía `rest_framework.authtoken` en `INSTALLED_APPS` (ni `rest_framework` ni `corsheaders`). Las agregué, puse `CorsMiddleware` en el middleware y ejecuté `python manage.py migrate` para crear la tabla de tokens. También intenté correr el script de prueba con el botón de Run de VS Code y dio `ImproperlyConfigured`: los scripts deben correrse con `python manage.py shell`, que carga la configuración de Django.
- **Qué haré la semana siguiente:** Revisión del backEnd terminado (Nota 1): comprobar que el proyecto se instale desde cero siguiendo el README, subir mi captura de `user_tables`, dejar completa mi bitácora y preparar la defensa individual de mis entidades y de la seguridad.
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para generar la autenticación con cookie, los permisos por rol, los serializers, las vistas y el script de prueba, siguiendo el manual. Qué cambié o revisé yo: corregí mi `settings.py`, ejecuté el script contra mi esquema de FreeSQL, probé en Postman que el recepcionista recibe 403, y puedo explicar por qué la cookie es HttpOnly y para qué sirve el CSRF.

### Bryan Vallejos
- **Qué hice:** Complete los casos de uso de reserva y de detalle servicio junto lo que me falto de la semana 1 que fue subir la imagen y completar el anexo
- **En qué archivos:** reservas\application\use_cases, reservas\domain\repositories, infrastructure\repositories.
- **Problema que tuve y cómo lo resolví:** No tuve problemas por mi parte.
- **Qué haré la semana siguiente:** Aun me falta por revisar cuales son los siguientes paso y ya con eso prepararme con mi parte que se tiene que dividir.
- **Uso de IA (qué pregunté y qué cambié):** No pregunte ni cambie nada sigo usando claude como guia.

### Semana 5 · API RESTful completa
### Carla Caro
- **Qué hice:**
Completé la API REST de huespedes y cabanas con serializers separados de entrada, salida y filtros.
Agregué PUT (reemplazo completo, exige todos los campos) y PATCH (cambia solo lo enviado).
Agregué paginación con pagina y tamano (10 por defecto, máximo 100) y filtros: huéspedes por buscar y pais; cabañas por buscar, activa y capacidad_min.
Agregué validación del RUT chileno (dígito verificador, se guarda normalizado como 12345678-5) y del pasaporte (5 a 20 letras o números).
Creé un manejador de errores único (errores.py): todos los errores salen como {"detail": ...}, y los de validación agregan campos con el problema de cada campo. Los duplicados responden 409, no 400.
Cambié la ruta /api/servicios/ por /api/servicios-extra/.
Reemplacé mi script de prueba por probar_api_carla.py.
Preparé mi computador nuevo: cloné el repositorio, creé el entorno, el .env y la base local con migrate y crear_roles.
- **En qué archivos:** bosque_nativo_project/errores.py y settings.py (se agregó EXCEPTION_HANDLER); reservas/adaptadores/paginacion.py, serializers/documentos.py, huesped_serializer.py, cabana_serializer.py, serializers/__init__.py, views/base.py, huesped_views.py, cabana_views.py y urls.py; casos de uso y repositorios (puerto e implementación) de huespedes y cabanas; BackEnd/probar_api_carla.py.
- **Problema que tuve y cómo lo resolví:**
Windows bloqueó pip.exe en el computador nuevo; lo resolví instalando con python -m pip install -r requirements.txt.
Django dio KeyError: 'SECRET_KEY': el .env no estaba en BackEnd; lo dejé junto a manage.py.
Al aplicar los archivos nuevos borré carpetas por error y GitHub Desktop mostró 68 cambios. No hice commit: descarté los cambios y copié de nuevo los archivos sin borrar nada.
El script de prueba falló al iniciar sesión porque escribí mal la clave; ejecuté otra vez crear_roles y la escribí bien. Después pasaron todas las comprobaciones contra Oracle.
Qué haré la semana siguiente: Empezar el frontend con React + Vite: pantalla de login y la mantención de huéspedes y cabañas consumiendo esta API.
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para generar el código de esta semana (serializers, vistas, manejador de errores, paginación, validación de RUT) y el script de prueba. Le pregunté también cómo configurar en un computador nuevo y cómo deshacer el error del reemplazo de archivos. Lo que revisé y comprobé yo: ejecuté probar_api_carla.py contra mi Oracle y pasó completo, probé que check no diera errores y revisé los cambios en GitHub Desktop antes de subir.actualice el readme y la bitacora, a demas gestione el archivo excel personal del equipo para ir marcando lo terminado en tiempo real.

### Bryan Vallejos
- **Qué hice:**Completé la parte de reservas de la API. Agregué filtros al listado (estado, cabaña, huésped y rango de fechas) y el método noches_dentro_de() para el reporte de Bastián. Hice los serializers de reserva (salida anidada con huésped, cabaña y detalles; entrada para crear; cambio de estado; filtros) y las vistas de /api/reservas/ (listar con paginación, crear, obtener, eliminar y cambiar estado, donde el recepcionista no puede cancelar una reserva confirmada).
- **En qué archivos:**reserva.py (en domain/entities), reserva_repository.py (en domain/repositories e infrastructure/repositories), reserva_use_cases.py, reserva_serializer.py, serializers/__init__.py y reserva_views.py.
- **Problema que tuve y cómo lo resolví:**No tuve problemas por mi parte.
- **Uso de IA (qué pregunté y qué cambié):**Seguí usando Claude como guía y para revisar que las capas de reservas estuvieran completas; no cambié nada extra.
