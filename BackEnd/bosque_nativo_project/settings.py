"""
Configuración de bosque_nativo_project (Django 5.2 LTS).

Dos bases de datos:
- default: SQLite, solo para tablas internas de Django (usuarios, grupos, sesiones, tokens).
- negocio: Oracle (FreeSQL), solo para las tablas del negocio (app "reservas").
Las credenciales se leen del archivo .env (que NO se sube al repositorio).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.getenv("DEBUG", "False").lower() in ("1", "true", "yes")
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "corsheaders",
    "reservas",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "bosque_nativo_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "bosque_nativo_project.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    },
        "negocio": {
        "ENGINE": "django.db.backends.oracle",
        # Easy Connect: servidor:puerto/servicio. HOST y PORT van vacios porque ya
        # estan dentro de NAME (si se separan, Django trata NAME como SID y Oracle
        # responde DPY-6003).
        "NAME": f"{os.getenv('DB_HOST', 'db.freesql.com')}:{os.getenv('DB_PORT', '1521')}/{os.getenv('DB_SERVICE', '')}",
        "USER": os.getenv("DB_USER", ""),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": "",
        "PORT": "",
    },
}

DATABASE_ROUTERS = ["bosque_nativo_project.routers.NegocioRouter"]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "bosque_nativo_project.autenticacion.CookieTokenAuthentication",
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "EXCEPTION_HANDLER": "bosque_nativo_project.errores.manejador_excepciones",
}

# CORS: origenes de desarrollo de React/Vite
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
]
# Permite que el navegador envie/reciba cookies en peticiones CORS
# (el frontend debe usar fetch con credentials: 'include')
CORS_ALLOW_CREDENTIALS = True
# El chequeo CSRF valida el header Origin: estos frontends son de confianza
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

# Cookie HttpOnly con el token (ver bosque_nativo_project/autenticacion.py)
AUTH_COOKIE = {
    "NAME": "auth_token",
    "MAX_AGE": 60 * 60 * 8,   # 8 horas
    "PATH": "/api/",
    "SAMESITE": "Lax",        # no se envia desde otros sitios
    "SECURE": not DEBUG,      # en produccion solo por HTTPS
}
