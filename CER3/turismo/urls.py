from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("catalogo/", views.catalogo_view, name="catalogo"),
    path("experiencias/<int:pk>/", views.detalle_experiencia_view, name="detalle_experiencia"),
    path("experiencias/<int:pk>/reservar/", views.crear_reserva_view, name="crear_reserva"),
    path("mis-reservas/", views.mis_reservas_view, name="mis_reservas"),
    path("reservas/<int:pk>/cancelar/", views.cancelar_reserva_view, name="cancelar_reserva"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
]