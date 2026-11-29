from rest_framework import serializers


class VaciosANullMixin(serializers.Serializer):
    """Los campos opcionales que llegan vacios ('') se guardan como NULL."""

    campos_opcionales = ()

    def to_internal_value(self, data):
        valores = super().to_internal_value(data)
        for campo in self.campos_opcionales:
            if valores.get(campo) == "":
                valores[campo] = None
        return valores
