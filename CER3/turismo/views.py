from decimal import Decimal
import json
from urllib.parse import urlencode
from urllib.request import urlopen
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Categoria, Experiencia, Reserva
from django.db.models import Q
from django.contrib.auth.decorators import login_required


def obtener_pronostico_open_meteo(latitud, longitud):
    if latitud is None or longitud is None:
        return None

    params = urlencode(
        {
            "latitude": float(latitud),
            "longitude": float(longitud),
            "current": "temperature_2m,wind_speed_10m,precipitation_probability",
            "timezone": "auto",
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"

    try:
        with urlopen(url, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        current = data.get("current") or {}
        if "temperature_2m" not in current:
            return None

        hora_raw = current.get("time", "")
        actualizado = hora_raw.replace("T", " ")[:16] if hora_raw else "Ahora"

        return {
            "temperatura": current.get("temperature_2m"),
            "viento": current.get("wind_speed_10m"),
            "precipitacion": current.get("precipitation_probability", 0),
            "actualizado": actualizado,
        }
    except Exception:
        return None

def _formatear_experiencia(exp):
    cats = list(exp.categorias.all())
    categoria_obj = cats[0] if cats else None

    partes = [p.strip() for p in (exp.ubicacion or "").split(",") if p.strip()]
    ciudad = partes[0] if len(partes) >= 1 else (exp.ubicacion or "")
    region = partes[1] if len(partes) >= 2 else ""
    macrozona = partes[2] if len(partes) >= 3 else ""

    cupos = exp.cupos_disponibles()
    estado = "Agotada" if cupos <= 0 else "Disponible"
    imagen_url = exp.imagen.url if exp.imagen else ""

    return {
        "id": exp.id,
        "pk": exp.pk,
        "nombre": exp.nombre,
        "descripcion": exp.descripcion,
        "categoria": categoria_obj,
        "categorias": cats,
        "estado": estado,
        "ciudad": ciudad,
        "region": region,
        "macrozona": macrozona,
        "ubicacion": exp.ubicacion,
        "fecha": exp.fecha,
        "duracion": f"{exp.duracion_horas} h",
        "precio": exp.precio_por_persona,
        "cupos_disponibles": cupos,
        "imagen": imagen_url,
        "obj": exp,
    }

def _formatear_reserva(reserva):
    exp_data = _formatear_experiencia(reserva.experiencia)
    return {
        "id": reserva.id,
        "pk": reserva.pk,
        "experiencia": exp_data,
        "estado": reserva.estado,
        "get_estado_display": reserva.get_estado_display(),
        "fecha": reserva.experiencia.fecha,
        "personas": reserva.cantidad_participantes,
        "codigo": f"RES-{reserva.id:05d}",
        "costo_total": reserva.costo_total,
        "obj": reserva,
    }

def home_view(request):
    qs = (
        Experiencia.objects.filter(publicada=True, fecha__gte=timezone.localdate())
        .prefetch_related("categorias")
        .order_by("fecha", "nombre")[:6]
    )
    experiencias_proximas = [_formatear_experiencia(exp) for exp in qs]
    return render(
        request,
        "turismo/index.html",
        {"experiencias_proximas": experiencias_proximas},
    )

def catalogo_view(request):
    qs = (
        Experiencia.objects.filter(publicada=True)
        .prefetch_related("categorias")
        .order_by("fecha", "nombre")
    )

    q = (request.GET.get("q") or "").strip()
    categoria_nombre = (request.GET.get("categoria") or "").strip()
    region = (request.GET.get("region") or "").strip()
    macrozona = (request.GET.get("macrozona") or "").strip()

    if q:
        qs = qs.filter(
            Q(nombre__icontains=q)
            | Q(descripcion__icontains=q)
            | Q(ubicacion__icontains=q)
            | Q(categorias__nombre__icontains=q)
        ).distinct()

    if categoria_nombre:
        qs = qs.filter(categorias__nombre__iexact=categoria_nombre).distinct()

    if region:
        qs = qs.filter(ubicacion__icontains=region)

    if macrozona:
        qs = qs.filter(ubicacion__icontains=macrozona)

    experiencias = [_formatear_experiencia(exp) for exp in qs]
    categorias = list(Categoria.objects.values_list("nombre", flat=True))

    todas_publicadas = Experiencia.objects.filter(publicada=True).values_list(
        "ubicacion", flat=True
    )
    regiones_set = set()
    macrozonas_set = set()
    for ubi in todas_publicadas:
        partes = [p.strip() for p in (ubi or "").split(",") if p.strip()]
        if len(partes) >= 2:
            regiones_set.add(partes[1])
        if len(partes) >= 3:
            macrozonas_set.add(partes[2])

    context = {
        "experiencias": experiencias,
        "categorias": categorias,
        "regiones": sorted(regiones_set),
        "macrozonas": sorted(macrozonas_set),
    }
    return render(request, "turismo/catalogo.html", context)


def detalle_experiencia_view(request, pk):
    exp = get_object_or_404(
        Experiencia.objects.prefetch_related("categorias"),
        pk=pk,
        publicada=True,
    )
    exp_data = _formatear_experiencia(exp)
    cupos = exp_data["cupos_disponibles"]

    fechas_disponibles = []
    if cupos > 0 and exp.fecha >= timezone.localdate():
        fechas_disponibles.append(
            {
                "id": exp.fecha.isoformat(),
                "etiqueta": f"{exp.fecha.strftime('%d-%m-%Y')} ({cupos} cupos)",
            }
        )

    pronostico = obtener_pronostico_open_meteo(exp.latitud, exp.longitud)

    return render(
        request,
        "turismo/detalle.html",
        {
            "experiencia": exp_data,
            "fechas_disponibles": fechas_disponibles,
            "pronostico": pronostico,
        },
    )


@login_required
@require_POST
def crear_reserva_view(request, pk):
    exp = get_object_or_404(Experiencia, pk=pk, publicada=True)
    try:
        personas = int(request.POST.get("participantes", "0"))
    except ValueError:
        personas = 0

    if personas <= 0:
        messages.error(request, "La cantidad de participantes debe ser mayor que cero.")
        return redirect("detalle_experiencia", pk=exp.pk)

    if exp.fecha < timezone.localdate():
        messages.error(request, "No es posible reservar una experiencia cuya fecha ya pasó.")
        return redirect("detalle_experiencia", pk=exp.pk)

    cupos = exp.cupos_disponibles()
    if personas > cupos:
        messages.error(request, f"Solo quedan {cupos} cupos disponibles para esta experiencia.")
        return redirect("detalle_experiencia", pk=exp.pk)

    costo_total = exp.precio_por_persona * Decimal(personas)
    Reserva.objects.create(
        usuario=request.user,
        experiencia=exp,
        cantidad_participantes=personas,
        costo_total=costo_total,
        estado=Reserva.ESTADO_CONFIRMADA,
    )
    messages.success(request, "Reserva confirmada correctamente.")
    return redirect("mis_reservas")


@login_required
def mis_reservas_view(request):
    qs = (
        Reserva.objects.filter(usuario=request.user)
        .select_related("experiencia")
        .prefetch_related("experiencia__categorias")
    )
    reservas = [_formatear_reserva(r) for r in qs]
    return render(request, "turismo/mis_reservas.html", {"reservas": reservas})


@login_required
@require_POST
def cancelar_reserva_view(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk, usuario=request.user)
    reserva.cancelar()
    messages.info(request, "Reserva cancelada.")
    return redirect("mis_reservas")


def _estilo_form_login(form):
    for field in form.fields.values():
        existing = field.widget.attrs.get("class", "")
        if "form-control" not in existing:
            field.widget.attrs["class"] = f"{existing} form-control".strip()
    return form


def login_view(request):
    if request.user.is_authenticated:
        return redirect("mis_reservas")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "Sesión iniciada correctamente.")
            next_url = request.GET.get("next") or "mis_reservas"
            return redirect(next_url)
        messages.error(request, "Usuario o contraseña inválidos.")
    else:
        form = AuthenticationForm(request)

    return render(request, "turismo/login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Cerraste sesión.")
    return redirect("login")

