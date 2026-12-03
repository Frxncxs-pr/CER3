from django.contrib import admin
from .models import Categoria, Experiencia, Reserva 


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nombre",
        "ubicacion",
        "fecha",
        "duracion_horas",
        "precio_por_persona",
        "capacidad_maxima",
        "publicada",
    )
    list_filter = ("publicada", "fecha", "categorias")
    search_fields = ("nombre", "ubicacion", "descripcion")
    filter_horizontal = ("categorias",)


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "usuario",
        "experiencia",
        "cantidad_participantes",
        "costo_total",
        "estado",
        "creada_en",
    )
    list_filter = ("estado", "creada_en")
    search_fields = ("usuario__username", "experiencia__nombre")
    readonly_fields = ("creada_en",)


