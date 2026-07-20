from rest_framework import serializers
from .models import Site

class SiteSerializer(serializers.ModelSerializer):
    """
    Serializer for Site Model CRUD operations.
    """
    class Meta:
        model = Site
        fields = [
            'id', 
            'name', 
            'utility', 
            'address', 
            'site_code', 
            'location', 
            'capacity_kw', 
            'created_at', 
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_capacity_kw(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Capacity in kW must be a positive number.")
        return value

    def validate_site_code(self, value):
        if not value.isalnum() and '_' not in value and '-' not in value:
            raise serializers.ValidationError("Site code should only contain alphanumeric characters, hyphens, or underscores.")
        return value.upper()
