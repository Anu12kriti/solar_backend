import os
import tempfile
import logging
from rest_framework import viewsets, status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.conf import settings

from .models import EnergyReading
from .serializers import EnergyReadingSerializer, CSVUploadSerializer
from .tasks import process_csv_upload_task
from apps.jobs.models import UploadJob
from apps.jobs.serializers import UploadJobSerializer

logger = logging.getLogger('apps')

class EnergyReadingViewSet(viewsets.ModelViewSet):
    """
    CRUD API ViewSet for Energy Readings.
    Supports filtering by site and date ranges.
    """
    queryset = EnergyReading.objects.select_related('site').all()
    serializer_class = EnergyReadingSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = {
        'site': ['exact'],
        'site__site_code': ['exact'],
        'timestamp': ['gte', 'lte', 'exact'],
    }
    search_fields = ['site__name', 'site__site_code']
    ordering_fields = ['timestamp', 'imported_kwh', 'exported_kwh', 'solar_generation_kwh']
    ordering = ['-timestamp']


class CSVUploadView(APIView):
    """
    POST /api/readings/upload/
    Uploads energy readings CSV file, creates an UploadJob record,
    and dispatches asynchronous parsing task to Celery.
    """
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        serializer = CSVUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data['file']

        # Save uploaded file temporarily on server for Celery worker to read
        temp_dir = os.path.join(settings.BASE_DIR, 'tmp_uploads')
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_file_path = os.path.join(temp_dir, f"upload_{uploaded_file.name}")
        with open(temp_file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        # Create tracking UploadJob object
        job = UploadJob.objects.create(
            file_name=uploaded_file.name,
            status=UploadJob.STATUS_PENDING
        )

        # Trigger background Celery task
        process_csv_upload_task.delay(str(job.id), temp_file_path)

        logger.info(f"Dispatched CSV upload task for file '{uploaded_file.name}' with Job ID: {job.id}")

        return Response(
            {
                "success": True,
                "message": "CSV file upload initiated successfully. Processing in background.",
                "job_id": str(job.id),
                "status": job.status,
                "file_name": job.file_name,
                "check_status_url": f"/api/jobs/{job.id}/"
            },
            status=status.HTTP_202_ACCEPTED
        )
