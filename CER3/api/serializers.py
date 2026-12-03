from rest_framework import serializers
from turismo.models import Experiencia, Categoria

class CategoriaSer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = [
            "id",
            "nombre",
            "descripcion",
        ]

class ExperienciaSer(serializers.ModelSerializer):
    class Meta:
        model = Experiencia
        fields = [
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "imagen",
            "fecha",
            "duracion_horas",
            "precio_por_persona",
            "capacidad_maxima",
            "publicada",
            "categorias",
        ]