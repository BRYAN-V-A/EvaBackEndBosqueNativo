from django.urls import path
from . import views

urlpatterns = [
    path("huespedes/", views.HuespedListCreateView.as_view(), name="huesped-list-create"),
    path("huespedes/<int:huesped_id>/", views.HuespedDetailView.as_view(), name="huesped-detail"),
    path("cabanas/", views.CabanaListCreateView.as_view(), name="cabana-list-create"),
    path("cabanas/<int:cabana_id>/", views.CabanaDetailView.as_view(), name="cabana-detail"),
    path("servicios-extra/", views.ServicioListCreateView.as_view(), name="servicio-list-create"),
    path("servicios-extra/<int:servicio_id>/", views.ServicioDetailView.as_view(), name="servicio-detail"),
    path("reservas/", views.ReservaListCreateView.as_view(), name="reserva-list-create"),
    path("reservas/<int:reserva_id>/", views.ReservaDetailView.as_view(), name="reserva-detail"),
    path("reservas/<int:reserva_id>/estado/", views.ReservaEstadoView.as_view(), name="reserva-estado"),
]
