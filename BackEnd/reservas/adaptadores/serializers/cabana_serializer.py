from rest_framework import serializers


class CabanaEntradaSerializer(serializers.Serializer):
    """Lo que se ACEPTA al crear (POST), reemplazar (PUT) o editar (PATCH) una cabana.
    Mismas reglas que los CHECK de Oracle: capacidad > 0 y valor_noche >= 0."""
    codigo = serializers.CharField(max_length=20)
    nombre = serializers.CharField(min_length=2, max_length=100)
    capacidad = serializers.IntegerField(min_value=1, max_value=999)
    valor_noche = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    activa = serializers.BooleanField(required=False)


class CabanaSalidaSerializer(serializers.Serializer):
    """Lo que se DEVUELVE de una cabana."""
    id = serializers.IntegerField()
    codigo = serializers.CharField()
    nombre = serializers.CharField()
    capacidad = serializers.IntegerField()
    valor_noche = serializers.DecimalField(max_digits=10, decimal_places=2)
    activa = serializers.BooleanField()


class FiltroCabanaSerializer(serializers.Serializer):
    """Parametros del listado: GET /api/cabanas/?buscar=alerce&activa=true&capacidad_min=4"""
    buscar = serializers.CharField(required=False, max_length=100)
    # default=None: sin esto DRF lee un parametro ausente como False y filtraria solo las inactivas
    activa = serializers.BooleanField(required=False, allow_null=True, default=None)
    capacidad_min = serializers.IntegerField(required=False, min_value=1, max_value=999)
