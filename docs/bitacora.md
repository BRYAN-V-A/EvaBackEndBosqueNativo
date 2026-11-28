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

##Semana 3

### Bastián Saez – Semana 3
- **Qué hice:** Instalé el panel de administración y los roles (administrador y recepcionista) con el comando crear_roles. Creé el superusuario y los usuarios de prueba y probé en /admin/ que cada rol tenga permisos distintos. Corregí un error en la actualización de servicios extra ademas de adjuntar capturas con algunas partes del proceso realizado.
- **En qué archivos:** reservas/admin.py, reservas/roles.py, reservas/management/commands/crear_roles.py, servicio_extra_use_cases.py y README.md.
- **Problema que tuve y cómo lo resolví:** Todo normal dentro del proyecto, no ubieron complicaciones por mi parte dentro de esta semana
- **Qué haré la semana siguiente:** Adaptarme al trabajo de mis compañeros y poder completar las tareas que se me asignen para los avances de la semana 4
- **Uso de IA (qué pregunté y qué cambié):** Usé Claude para revisar el panel y los roles que me envió Carla y para detectar el error de _validar_precio el cual ya esta cambiado y funciona en orden. 