from rest_framework import serializers


class CabanaSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    codigo = serializers.CharField(max_length=20)
    nombre = serializers.CharField(max_length=100)
    # Mismas reglas que los CHECK de Oracle: capacidad > 0 y valor_noche >= 0
    capacidad = serializers.IntegerField(min_value=1, max_value=999)
    valor_noche = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    activa = serializers.BooleanField(required=False)
