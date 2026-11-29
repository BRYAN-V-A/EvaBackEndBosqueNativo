"""
Vistas HTTP, un archivo por recurso. Requieren autenticacion por token y permisos
por rol (ver permisos.py): desde la cookie HttpOnly que deja POST /api/auth/login/
(navegador) o desde el header (Postman/curl):  Authorization: Token <token>
"""

from .huesped_views import HuespedListCreateView, HuespedDetailView
from .cabana_views import CabanaListCreateView, CabanaDetailView
from .servicio_extra_views import ServicioListCreateView, ServicioDetailView
from .reserva_views import ReservaListCreateView, ReservaDetailView, ReservaEstadoView
