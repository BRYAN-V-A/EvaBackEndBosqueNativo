from rest_framework import serializers
from reservas.domain.entities import ESTADOS_RESERVA


class DetalleServicioSerializer(serializers.Serializer):
    """Una linea de la reserva, tal como se devuelve."""
    servicio_id = serializers.IntegerField()
    cantidad = serializers.IntegerField()
    precio_unitario = serializers.DecimalField(max_digits=10, decimal_places=2)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2)


class ReservaSerializer(serializers.Serializer):
    """Salida: la reserva con sus servicios."""
    id = serializers.IntegerField()
    huesped_id = serializers.IntegerField()
    cabana_id = serializers.IntegerField()
    fecha_llegada = serializers.DateField()
    fecha_salida = serializers.DateField()
    n_personas = serializers.IntegerField()
    total = serializers.DecimalField(max_digits=12, decimal_places=2)
    estado = serializers.CharField()
    detalles = DetalleServicioSerializer(many=True)


class LineaServicioSerializer(serializers.Serializer):
    """Entrada: que servicio y cuantas veces. El precio lo pone el sistema."""
    servicio_id = serializers.IntegerField()
    cantidad = serializers.IntegerField(min_value=1, max_value=999)


class CrearReservaSerializer(serializers.Serializer):
    """Entrada de POST /api/reservas/. El total y el estado los calcula el sistema."""
    huesped_id = serializers.IntegerField()
    cabana_id = serializers.IntegerField()
    fecha_llegada = serializers.DateField()
    fecha_salida = serializers.DateField()
    n_personas = serializers.IntegerField(min_value=1, max_value=999)
    servicios = LineaServicioSerializer(many=True, required=False)


class CambiarEstadoReservaSerializer(serializers.Serializer):
    """Entrada de PUT /api/reservas/<id>/estado/"""
    estado = serializers.ChoiceField(choices=ESTADOS_RESERVA)
