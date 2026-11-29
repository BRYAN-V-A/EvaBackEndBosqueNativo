from rest_framework import serializers


class ServicioExtraSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    nombre = serializers.CharField(max_length=60)
    precio = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
