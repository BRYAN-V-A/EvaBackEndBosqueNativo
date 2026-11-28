"""Panel de administracion (http://localhost:8000/admin/).

Maestras (huespedes, cabanas, servicios_extra): se editan desde el panel.
Reservas: SOLO LECTURA. Se crean por la API, que es la que aplica R1, R2 y R3;
si se crearan desde aca se saltarian las reglas de negocio.
DetalleServicio no se registra aparte: el admin de Django 5.2 no admite modelos
con clave primaria compuesta; sus lineas se ven dentro de la reserva."""

from django.contrib import admin
from reservas.infrastructure.models import (
    HuespedModel, CabanaModel, ServicioExtraModel, ReservaModel,
)


@admin.register(HuespedModel)
class HuespedAdmin(admin.ModelAdmin):
    list_display = ("id", "documento", "nombre", "email", "pais")
    list_display_links = ("id", "documento")
    list_filter = ("pais",)
    search_fields = ("documento", "nombre", "email")
    ordering = ("nombre",)


@admin.register(CabanaModel)
class CabanaAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nombre", "capacidad", "valor_noche", "activa")
    list_display_links = ("id", "codigo")
    list_filter = ("activa", "capacidad")
    search_fields = ("codigo", "nombre")
    ordering = ("codigo",)


@admin.register(ServicioExtraModel)
class ServicioExtraAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "precio")
    search_fields = ("nombre",)
    ordering = ("nombre",)


@admin.register(ReservaModel)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("id", "huesped", "cabana", "fecha_llegada", "fecha_salida",
                    "n_personas", "total", "estado", "servicios")
    list_filter = ("estado", "cabana", "fecha_llegada")
    search_fields = ("huesped__nombre", "huesped__documento", "cabana__codigo")
    list_select_related = ("huesped", "cabana")      # evita una consulta por fila
    ordering = ("-id",)
    readonly_fields = ("huesped", "cabana", "fecha_llegada", "fecha_salida",
                       "n_personas", "total", "estado", "servicios")
    fields = readonly_fields

    def get_queryset(self, request):
        # trae los detalles de todas las reservas en UNA consulta extra
        return super().get_queryset(request).prefetch_related("detalles__servicio")

    @admin.display(description="Servicios extra")
    def servicios(self, obj):
        return ", ".join(
            f"{d.servicio.nombre} x {d.cantidad} = ${d.subtotal}" for d in obj.detalles.all()
        ) or "-"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
