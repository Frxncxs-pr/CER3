from django.urls import path
from api import views

urlpatterns = [
    path("experiencias/", views.VistaListaExpAPI.as_view(), name="api-lista-experiencias"),
    path("experiencias/<int:pk>/", views.VistaExpDetalleAPI.as_view(), name="api-detalle-experiencia"),
]