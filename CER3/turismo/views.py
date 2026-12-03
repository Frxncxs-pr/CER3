from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST

# todas las demas vistas




# vistas de autenticación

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

