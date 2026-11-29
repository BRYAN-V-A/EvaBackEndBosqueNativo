from rest_framework import serializers
from .vacios import VaciosANullMixin


class HuespedSerializer(VaciosANullMixin, serializers.Serializer):
    campos_opcionales = ("email",)

    id = serializers.IntegerField(read_only=True)
    documento = serializers.CharField(max_length=20)
    nombre = serializers.CharField(max_length=100)
    email = serializers.EmailField(max_length=100, required=False, allow_null=True, allow_blank=True)
    pais = serializers.CharField(max_length=60)
