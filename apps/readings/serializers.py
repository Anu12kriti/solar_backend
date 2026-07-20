from rest_framework import serializers
from .models import EnergyReading
from apps.sites.models import Site

class EnergyReadingSerializer(serializers.ModelSerializer):
    """
    Serializer for EnergyReading CRUD operations.
    """
    site_code = serializers.CharField(source='site.site_code', read_only=True)

    class Meta:
        model = EnergyReading
        fields = [
            'id',
            'site',
            'site_code',
            'timestamp',
            'imported_kwh',
            'exported_kwh',
            'solar_generation_kwh',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def validate_imported_kwh(self, value):
        if value < 0:
            raise serializers.ValidationError("Imported kWh cannot be negative.")
        return value

    def validate_exported_kwh(self, value):
        if value < 0:
            raise serializers.ValidationError("Exported kWh cannot be negative.")
        return value

    def validate_solar_generation_kwh(self, value):
        if value < 0:
            raise serializers.ValidationError("Solar generation kWh cannot be negative.")
        return value


class CSVUploadSerializer(serializers.Serializer):
    """
    Serializer for handling and validating energy reading CSV uploads.
    """
    file = serializers.FileField(help_text="CSV file containing meter readings")

    def validate_file(self, file_obj):
        if not file_obj.name.endswith('.csv'):
            raise serializers.ValidationError("Only CSV files (.csv) are allowed.")

        # Max file size: 10MB
        max_size = 10 * 1024 * 1024
        if file_obj.size > max_size:
            raise serializers.ValidationError("File size exceeds maximum limit of 10MB.")

        return file_obj
