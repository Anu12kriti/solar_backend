from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.readings.models import EnergyReading
from apps.sites.models import Site
from .serializers import DailyAnalyticsQuerySerializer, MonthlyAnalyticsQuerySerializer
from .engine import compute_daily_analytics, compute_monthly_analytics

class DailyAnalyticsView(APIView):
    """
    GET /api/analytics/daily/?site_id=1&start_date=2026-07-01&end_date=2026-07-20
    Computes daily energy aggregates and NumPy statistical metrics.
    """
    def get(self, request, *args, **kwargs):
        serializer = DailyAnalyticsQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        site_id = serializer.validated_data['site_id']
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']

        # Ensure site exists
        if not Site.objects.filter(id=site_id).exists():
            return Response(
                {"success": False, "error": "NotFound", "details": f"Site with ID {site_id} does not exist."},
                status=status.HTTP_404_NOT_FOUND
            )

        readings_qs = EnergyReading.objects.filter(
            site_id=site_id,
            timestamp__date__gte=start_date,
            timestamp__date__lte=end_date
        ).order_by('timestamp')

        analytics_result = compute_daily_analytics(readings_qs, site_id)
        return Response({"success": True, "data": analytics_result}, status=status.HTTP_200_OK)


class MonthlyAnalyticsView(APIView):
    """
    GET /api/analytics/monthly/?site_id=1&year=2026
    Computes monthly energy aggregates and NumPy statistical metrics.
    """
    def get(self, request, *args, **kwargs):
        serializer = MonthlyAnalyticsQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        site_id = serializer.validated_data['site_id']
        year = serializer.validated_data['year']

        if not Site.objects.filter(id=site_id).exists():
            return Response(
                {"success": False, "error": "NotFound", "details": f"Site with ID {site_id} does not exist."},
                status=status.HTTP_404_NOT_FOUND
            )

        readings_qs = EnergyReading.objects.filter(
            site_id=site_id,
            timestamp__year=year
        ).order_by('timestamp')

        analytics_result = compute_monthly_analytics(readings_qs, site_id)
        return Response({"success": True, "data": analytics_result}, status=status.HTTP_200_OK)
