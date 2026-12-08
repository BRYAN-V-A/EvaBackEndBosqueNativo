from rest_framework import serializers
from .documentos import normalizar_rut, normalizar_pasaporte, parece_rut
from .vacios import VaciosANullMixin


class HuespedEntradaSerializer(VaciosANullMixin, serializers.Serializer):
    """Lo que se ACEPTA al crear (POST), reemplazar (PUT) o editar (PATCH) un huesped."""
    campos_opcionales = ("email",)

    documento = serializers.CharField(max_length=20)
    nombre = serializers.CharField(min_length=2, max_length=100)
    email = serializers.EmailField(max_length=100, required=False, allow_null=True, allow_blank=True)
    pais = serializers.CharField(min_length=2, max_length=60)

    def validate(self, datos):
        documento = datos.get("documento")
        if documento is None:                       # PATCH sin documento
            return datos
        pais = datos.get("pais")
        # Chile -> RUT. Otro pais -> pasaporte. Si en un PATCH no viene el pais, se
        # decide por la forma del documento.
        es_rut = (pais.strip().lower() == "chile") if pais else parece_rut(documento)
        if es_rut:
            rut = normalizar_rut(documento)
            if rut is None:
                raise serializers.ValidationError({"documento": "RUT inválido (revisa el dígito verificador)."})
            datos["documento"] = rut
        else:
            pasaporte = normalizar_pasaporte(documento)
            if pasaporte is None:
                raise serializers.ValidationError(
                    {"documento": "Pasaporte inválido: use entre 5 y 20 letras o números, sin símbolos."})
            datos["documento"] = pasaporte
        return datos


class HuespedSalidaSerializer(serializers.Serializer):
    """Lo que se DEVUELVE de un huesped."""
    id = serializers.IntegerField()
    documento = serializers.CharField()
    nombre = serializers.CharField()
    email = serializers.EmailField(allow_null=True)
    pais = serializers.CharField()


class FiltroHuespedSerializer(serializers.Serializer):
    """Parametros del listado: GET /api/huespedes/?buscar=ana&pais=Chile"""
    buscar = serializers.CharField(required=False, max_length=100)
    pais = serializers.CharField(required=False, max_length=60)
