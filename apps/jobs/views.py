from rest_framework import viewsets
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import UploadJob
from .serializers import UploadJobSerializer

class UploadJobViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ReadOnly API ViewSet to monitor UploadJob progress and status.
    GET /api/jobs/
    GET /api/jobs/<job_id>/
    """
    queryset = UploadJob.objects.all()
    serializer_class = UploadJobSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['file_name', 'id']
    ordering_fields = ['created_at', 'status']
    ordering = ['-created_at']
