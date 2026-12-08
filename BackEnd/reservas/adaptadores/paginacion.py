"""Paginacion comun a todos los listados.

    GET /api/huespedes/?pagina=2&tamano=5
Respuesta:
    {"total": 23, "pagina": 2, "paginas": 5, "tamano": 5,
     "siguiente": "http://...", "anterior": "http://...", "resultados": [...]}

Para cambiar el tamano de pagina por defecto: TAMANO_POR_DEFECTO (abajo)."""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

TAMANO_POR_DEFECTO = 10
TAMANO_MAXIMO = 100


class PaginacionEstandar(PageNumberPagination):
    page_size = TAMANO_POR_DEFECTO
    page_query_param = "pagina"
    page_size_query_param = "tamano"
    max_page_size = TAMANO_MAXIMO

    def get_paginated_response(self, data):
        return Response({
            "total": self.page.paginator.count,
            "pagina": self.page.number,
            "paginas": self.page.paginator.num_pages,
            "tamano": self.get_page_size(self.request),
            "siguiente": self.get_next_link(),
            "anterior": self.get_previous_link(),
            "resultados": data,
        })


def paginar(request, elementos, serializer_salida):
    """Pagina una lista de entidades y la devuelve ya serializada.
    Lo usan las vistas de listado: return paginar(request, entidades, MiSerializerSalida)"""
    paginador = PaginacionEstandar()
    pagina = paginador.paginate_queryset(elementos, request)
    return paginador.get_paginated_response(serializer_salida(pagina, many=True).data)
