from django.db import models
from decimal import Decimal
from django.conf import settings
from django.db.models import Sum


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

#hola como estas
class Experiencia(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=150)
    latitud = models.DecimalField(max_digits=9, decimal_places=6)
    longitud = models.DecimalField(max_digits=9, decimal_places=6)
    imagen = models.ImageField(upload_to="experiencias/", blank=True, null=True)
    fecha = models.DateField()
    duracion_horas = models.PositiveIntegerField()
    precio_por_persona = models.DecimalField(max_digits=10, decimal_places=2)
    capacidad_maxima = models.PositiveIntegerField()
    publicada = models.BooleanField(default=False)
    categorias = models.ManyToManyField(
        Categoria,
        related_name="experiencias",
        blank=True,
    )

    class Meta:
        verbose_name = "Experiencia"
        verbose_name_plural = "Experiencias"
        ordering = ["fecha", "nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.fecha})"

    @property
    def cupos_disponibles(self):
        ocupados = (
            self.reservas.filter(estado=Reserva.ESTADO_CONFIRMADA).aggregate(
                total=Sum("cantidad_participantes")
            )["total"]
            or 0
        )
        disponibles = self.capacidad_maxima - ocupados
        return max(0, disponibles)


class Reserva(models.Model):
    ESTADO_CONFIRMADA = "confirmada"
    ESTADO_CANCELADA = "cancelada"
    ESTADOS_CHOICES = [
        (ESTADO_CONFIRMADA, "Confirmada"),
        (ESTADO_CANCELADA, "Cancelada"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservas",
    )
    experiencia = models.ForeignKey(
        Experiencia,
        on_delete=models.PROTECT,
        related_name="reservas",
    )
    cantidad_participantes = models.PositiveIntegerField()
    costo_total = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS_CHOICES,
        default=ESTADO_CONFIRMADA,
    )
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"
        ordering = ["-creada_en"]

    def __str__(self):
        return f"Reserva #{self.pk} - {self.usuario} - {self.experiencia.nombre}"

    def calcular_costo_total(self):
        return self.experiencia.precio_por_persona * Decimal(
            self.cantidad_participantes
        )

    def cancelar(self):
        if self.estado != self.ESTADO_CANCELADA:
            self.estado = self.ESTADO_CANCELADA
            self.save(update_fields=["estado"])