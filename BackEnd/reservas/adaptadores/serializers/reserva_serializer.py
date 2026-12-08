from rest_framework import serializers
from reservas.domain.entities import ESTADOS_RESERVA


class DetalleServicioSerializer(serializers.Serializer):
    """Una linea de la reserva, tal como se devuelve."""
    servicio_id = serializers.IntegerField()
    cantidad = serializers.IntegerField()
    precio_unitario = serializers.DecimalField(max_digits=10, decimal_places=2)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2)


class ReservaSerializer(serializers.Serializer):
    """SALIDA: la reserva anidada, con el huesped y la cabana como objetos
    (no solo ids) y sus servicios. Se le pasa la ENTIDAD, no un dict."""
    id = serializers.IntegerField()
    huesped = serializers.SerializerMethodField()
    cabana = serializers.SerializerMethodField()
    fecha_llegada = serializers.DateField()
    fecha_salida = serializers.DateField()
    noches = serializers.IntegerField()          # llama al metodo noches() de la entidad
    n_personas = serializers.IntegerField()
    total = serializers.DecimalField(max_digits=12, decimal_places=2)
    estado = serializers.CharField()
    detalles = DetalleServicioSerializer(many=True)

    def get_huesped(self, r):
        return {"id": r.huesped_id, "nombre": r.huesped_nombre, "documento": r.huesped_documento}

    def get_cabana(self, r):
        return {"id": r.cabana_id, "codigo": r.cabana_codigo, "nombre": r.cabana_nombre}


class LineaServicioSerializer(serializers.Serializer):
    """Entrada: que servicio y cuantas veces. El precio lo pone el sistema."""
    servicio_id = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1, max_value=999)


class CrearReservaSerializer(serializers.Serializer):
    """ENTRADA de POST /api/reservas/. El total y el estado los calcula el sistema.
    Aqui se validan los DATOS (formato y coherencia de la propia peticion -> 400);
    las reglas que consultan la base (cruce, capacidad, 2 noches -> 409) viven en el caso de uso."""
    huesped_id = serializers.IntegerField(min_value=1)
    cabana_id = serializers.IntegerField(min_value=1)
    fecha_llegada = serializers.DateField()
    fecha_salida = serializers.DateField()
    n_personas = serializers.IntegerField(min_value=1, max_value=999)
    servicios = LineaServicioSerializer(many=True, required=False)

    def validate(self, datos):
        if datos["fecha_salida"] <= datos["fecha_llegada"]:
            raise serializers.ValidationError(
                {"fecha_salida": ["La fecha de salida debe ser posterior a la de llegada."]})
        ids = [s["servicio_id"] for s in datos.get("servicios", [])]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError(
                {"servicios": ["Un servicio no puede repetirse: suma las cantidades en una sola linea."]})
        return datos


class CambiarEstadoReservaSerializer(serializers.Serializer):
    """Entrada de PUT/PATCH /api/reservas/<id>/estado/"""
    estado = serializers.ChoiceField(choices=ESTADOS_RESERVA)


class FiltroReservaSerializer(serializers.Serializer):
    """Parametros del listado:
    GET /api/reservas/?estado=pendiente&cabana_id=2&huesped_id=1&desde=2026-12-01&hasta=2026-12-31"""
    estado = serializers.ChoiceField(choices=ESTADOS_RESERVA, required=False)
    cabana_id = serializers.IntegerField(required=False, min_value=1)
    huesped_id = serializers.IntegerField(required=False, min_value=1)
    desde = serializers.DateField(required=False)
    hasta = serializers.DateField(required=False)

    def validate(self, datos):
        if "desde" in datos and "hasta" in datos and datos["hasta"] <= datos["desde"]:
            raise serializers.ValidationError({"hasta": ["'hasta' debe ser posterior a 'desde'."]})
        return datos
