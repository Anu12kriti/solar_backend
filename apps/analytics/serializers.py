from rest_framework import serializers

class DailyAnalyticsQuerySerializer(serializers.Serializer):
    """
    Query parameter validator for daily analytics endpoint.
    """
    site_id = serializers.IntegerField(required=True, help_text="ID of the site")
    start_date = serializers.DateField(required=True, help_text="Start date (YYYY-MM-DD)")
    end_date = serializers.DateField(required=True, help_text="End date (YYYY-MM-DD)")

    def validate(self, data):
        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError({"start_date": "start_date cannot be after end_date."})
        return data


class MonthlyAnalyticsQuerySerializer(serializers.Serializer):
    """
    Query parameter validator for monthly analytics endpoint.
    """
    site_id = serializers.IntegerField(required=True, help_text="ID of the site")
    year = serializers.IntegerField(required=True, min_value=2000, max_value=2100, help_text="Year (e.g. 2026)")
