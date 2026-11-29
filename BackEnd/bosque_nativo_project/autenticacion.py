"""
AUTENTICACION POR COOKIE HttpOnly
------------------------------------
En vez de devolver el token en el JSON (y que el frontend lo guarde en
localStorage, donde cualquier script puede leerlo), el login lo deja en una
cookie HttpOnly: el navegador la guarda y la envia sola en cada peticion, pero
el JavaScript de la pagina NO puede leerla.

Como el navegador envia la cookie automaticamente, se agrega proteccion CSRF:
toda peticion que modifica datos (POST, PUT, DELETE) debe traer ademas el header
X-CSRFToken, que el frontend obtiene de GET /api/auth/csrf/.

Este archivo solo tiene la clase de autenticacion (se referencia en settings.py,
por eso no puede importar vistas de DRF: seria un import circular).
Las vistas de login/logout estan en auth_views.py.
"""

from django.conf import settings
from rest_framework import exceptions
from rest_framework.authentication import TokenAuthentication, CSRFCheck


class CookieTokenAuthentication(TokenAuthentication):
    """Lee el token desde la cookie HttpOnly en vez del header Authorization.
    Si no hay cookie, devuelve None y DRF prueba la siguiente clase
    (TokenAuthentication con el header, util para Postman/curl)."""

    def authenticate(self, request):
        token = request.COOKIES.get(settings.AUTH_COOKIE["NAME"])
        if not token:
            return None
        user, auth = self.authenticate_credentials(token)
        self.enforce_csrf(request)
        return user, auth

    def enforce_csrf(self, request):
        # Misma verificacion que hace SessionAuthentication de DRF:
        # los metodos seguros (GET) pasan; POST/PUT/DELETE exigen X-CSRFToken
        check = CSRFCheck(lambda req: None)
        check.process_request(request)
        razon = check.process_view(request, None, (), {})
        if razon:
            raise exceptions.PermissionDenied(f"CSRF Failed: {razon}")
