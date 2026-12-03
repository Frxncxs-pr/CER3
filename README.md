# Certamen 3 — Plataforma de Gestión y Reserva de Experiencias Turísticas

Aplicación web desarrollada en **Django** para la gestión, publicación, consulta y reserva de experiencias turísticas en Chile, incorporando panel administrativo, sistema de autenticación, consumo de API meteorológica externa (**Open-Meteo**) y endpoints REST con **Django REST Framework**.

---

## Características Principales

* **Catálogo y Búsqueda Filtrada:** Exploración de experiencias publicadas con filtros por palabra clave (`q`), categoría, región y macrozona, además de sección de próximas salidas en la página de inicio.
* **Detalle de Experiencia y Pronóstico Meteorológico:** Consulta desde el servidor a la API pública de **Open-Meteo** utilizando las coordenadas (`latitud` y `longitud`) y fecha de cada actividad para presentar el estado meteorológico previsto, manejando de forma segura la indisponibilidad del servicio externo.
* **Gestión de Reservas y Cupos:** Cálculo dinámico de cupos disponibles en función de las reservas confirmadas, validación de disponibilidad, cálculo automático del costo total, historial en *Mis Reservas* y cancelación de reservas activas.
* **Autenticación y Control de Acceso:** Inicio y cierre de sesión con redirección automática a vistas protegidas (`@login_required`).
* **Panel de Administración (Django Admin):** Administración completa de categorías, experiencias (con carga de imágenes y publicación) y reservas.
* **API REST:** Exposición de recursos del sistema bajo el prefijo `/api/` mediante **Django REST Framework**.

---

## Estructura del Proyecto

```text
CER3/
├── CER3/
│   ├── CER3/                 # Configuración principal (settings.py, urls.py, wsgi.py)
│   ├── api/                  # Aplicación API REST (Django REST Framework)
│   ├── turismo/              # Aplicación principal del sistema turístico
│   │   ├── migrations/       # Migraciones de base de datos
│   │   ├── static/
│   │   │   └── turismo/
│   │   │       └── css/
│   │   │           └── custom.css
│   │   ├── templates/
│   │   │   └── turismo/      # Plantillas HTML (base, index, catalogo, detalle, login, mis_reservas)
│   │   ├── admin.py          # Configuración del panel administrativo
│   │   ├── models.py         # Modelos Categoria, Experiencia y Reserva
│   │   ├── urls.py           # Rutas de la aplicación turismo
│   │   └── views.py          # Vistas, lógica de reservas y consumo de Open-Meteo
│   ├── experiencias/         # Almacenamiento local de imágenes subidas (MEDIA_ROOT)
│   ├── db.sqlite3            # Base de datos SQLite
│   └── manage.py             # CLI de administración de Django
├── README.md
└── requirements.txt
```

---

## Requisitos Previos

* **Python 3.12+** (probado en Python 3.14)
* **pip** (gestor de paquetes de Python)
* Conexión a internet para la consulta en tiempo real del pronóstico meteorológico en **Open-Meteo** y recursos CDN de Bootstrap / Bootstrap Icons.

---

## Instalación y Ejecución Local

1. **Clonar o descomprimir el repositorio** y ubicarse en la carpeta donde se encuentra `manage.py`:

   ```bash
   cd CER3/CER3
   ```

2. **Instalar las dependencias del proyecto:**

   ```bash
   pip install -r ../requirements.txt
   ```
   *(En caso de instalar manualmente: `pip install django djangorestframework pillow`)*

3. **Aplicar las migraciones de la base de datos:**

   ```bash
   py manage.py migrate
   ```

4. **Crear un superusuario para acceder al panel administrativo (`/admin/`):**

   ```bash
   py manage.py createsuperuser
   ```

5. **Iniciar el servidor de desarrollo:**

   ```bash
   py manage.py runserver
   ```

6. **Abrir en el navegador:**
   * **Sitio principal:** `http://127.0.0.1:8000/`
   * **Catálogo:** `http://127.0.0.1:8000/catalogo/`
   * **Mis Reservas:** `http://127.0.0.1:8000/mis-reservas/`
   * **Inicio de Sesión:** `http://127.0.0.1:8000/login/`
   * **Panel Administrativo:** `http://127.0.0.1:8000/admin/`
   * **API REST:** `http://127.0.0.1:8000/api/experiencias/`

---

## Guía Rápida de Uso

1. Ingresa a `http://127.0.0.1:8000/admin/` con tu cuenta de superusuario.
2. Crea una o más **Categorías** (por ejemplo: *Trekking y Naturaleza*, *Gastronomía y Vinos*, *Cultura y Patrimonio*).
3. Crea **Experiencias** indicando ubicación en formato `Ciudad, Región, Macrozona` (ej. `Valparaíso, Valparaíso, Zona Central`), coordenadas geográficas (`latitud` y `longitud`), fecha, duración, precio, capacidad máxima, imagen opcional y marcando la casilla **Publicada**.
4. Inicia sesión desde `/login/` para realizar y cancelar reservas desde el detalle de cada experiencia y revisarlas en `/mis-reservas/`.


* Ingeniería en Informática, Universidad Técnica Federico Santa María (USM)
