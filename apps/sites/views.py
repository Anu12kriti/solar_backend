from rest_framework import viewsets
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Site
from .serializers import SiteSerializer

class SiteViewSet(viewsets.ModelViewSet):
    """
    CRUD API ViewSet for Sites.
    Supports filtering, searching, ordering, and pagination.
    """
    queryset = Site.objects.all()
    serializer_class = SiteSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['site_code', 'utility']
    search_fields = ['name', 'utility', 'site_code', 'location', 'address']
    ordering_fields = ['name', 'site_code', 'capacity_kw', 'created_at']
    ordering = ['-created_at']
