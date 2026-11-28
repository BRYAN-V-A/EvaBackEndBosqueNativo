"""Crea los grupos administrador y recepcionista con sus permisos.

Uso (desde BackEnd, con el entorno activado, despues de `python manage.py migrate`):
    python manage.py crear_roles
    python manage.py crear_roles --usuarios --clave MiClaveDePrueba

Se puede ejecutar varias veces: deja siempre los permisos como dice roles.py.
Los usuarios quedan en TU db.sqlite3 (cada integrante crea los suyos)."""

from django.apps import apps
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from reservas.roles import ROL_ADMINISTRADOR, ROL_RECEPCIONISTA, PERMISOS_RECEPCIONISTA


class Command(BaseCommand):
    help = "Crea los grupos administrador y recepcionista (y opcionalmente usuarios de prueba)."

    def add_arguments(self, parser):
        parser.add_argument("--usuarios", action="store_true",
                            help="Crea tambien admin_prueba y recepcion_prueba")
        parser.add_argument("--clave", help="Contrasena de los usuarios de prueba")

    def _crear_permisos(self):
        """Django solo crea los permisos de un modelo cuando la app tiene un archivo
        models.py. Aca los modelos estan en infrastructure/models/, asi que
        los creamos nosotros: add_, change_, delete_ y view_ de cada modelo."""
        for modelo in apps.get_app_config("reservas").get_models():
            tipo = ContentType.objects.get_for_model(modelo, for_concrete_model=False)
            for accion in ("add", "change", "delete", "view"):
                Permission.objects.get_or_create(
                    content_type=tipo, codename=f"{accion}_{modelo._meta.model_name}",
                    defaults={"name": f"Can {accion} {modelo._meta.verbose_name}"},
                )

    def handle(self, *args, **opciones):
        if opciones["usuarios"] and not opciones["clave"]:
            raise CommandError("Con --usuarios debes indicar --clave.")
        try:
            self._crear_permisos()
        except Exception as error:   # normalmente: faltan las tablas de Django
            raise CommandError(f"No se pudieron crear los permisos ({error}). Ejecuta primero `python manage.py migrate`.")
        permisos = Permission.objects.filter(content_type__app_label="reservas")

        admin_grupo, _ = Group.objects.get_or_create(name=ROL_ADMINISTRADOR)
        admin_grupo.permissions.set(permisos)

        codigos = [
            f"{accion}_{modelo}"
            for modelo, acciones in PERMISOS_RECEPCIONISTA.items() for accion in acciones
        ]
        recep_grupo, _ = Group.objects.get_or_create(name=ROL_RECEPCIONISTA)
        recep_grupo.permissions.set(permisos.filter(codename__in=codigos))

        self.stdout.write(f"Grupo {ROL_ADMINISTRADOR}: {admin_grupo.permissions.count()} permisos")
        self.stdout.write(f"Grupo {ROL_RECEPCIONISTA}: {recep_grupo.permissions.count()} permisos")

        if opciones["usuarios"]:
            for nombre, grupo in (("admin_prueba", admin_grupo), ("recepcion_prueba", recep_grupo)):
                usuario, _ = User.objects.get_or_create(username=nombre)
                usuario.is_staff = True          # puede entrar al panel /admin/
                usuario.set_password(opciones["clave"])
                usuario.save()
                usuario.groups.set([grupo])
                self.stdout.write(f"Usuario {nombre} -> grupo {grupo.name}")
