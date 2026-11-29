"""
Vistas de sesion para el navegador (ver autenticacion.py):
    GET  /api/auth/csrf/    -> {"csrfToken": "..."} (y cookie csrftoken)
    POST /api/auth/login/   -> {"username": "...", "rol": "..."} (y cookie HttpOnly con el token)
    GET  /api/auth/me/      -> {"username": "...", "rol": "..."} (401 si no hay sesion)
    POST /api/auth/logout/  -> 204, borra el token y la cookie
"""

from django.conf import settings
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from reservas.adaptadores.permisos import rol_de
from .autenticacion import CookieTokenAuthentication


def _poner_cookie(response, token_key):
    c = settings.AUTH_COOKIE
    response.set_cookie(
        c["NAME"], token_key,
        max_age=c["MAX_AGE"], path=c["PATH"],
        httponly=True, secure=c["SECURE"], samesite=c["SAMESITE"],
    )


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"csrfToken": get_token(request)})


class LoginView(APIView):
    # Sin autenticacion: una cookie vieja o invalida no debe impedir el login
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AuthTokenSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response({"detail": "Usuario o contraseña incorrectos."},
                            status=status.HTTP_400_BAD_REQUEST)

        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)

        response = Response({"username": user.username, "rol": rol_de(user)},
                            status=status.HTTP_200_OK)
        _poner_cookie(response, token.key)
        return response


class MeView(APIView):
    authentication_classes = [CookieTokenAuthentication, TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"username": request.user.username, "rol": rol_de(request.user)})


class LogoutView(APIView):
    authentication_classes = [CookieTokenAuthentication, TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Borrar el token lo invalida en el servidor, aunque alguien
        # hubiera copiado la cookie
        request.auth.delete()
        response = Response(status=status.HTTP_204_NO_CONTENT)
        c = settings.AUTH_COOKIE
        response.delete_cookie(c["NAME"], path=c["PATH"], samesite=c["SAMESITE"])
        return response
