from rest_framework import serializers
from .models import UploadJob

class UploadJobSerializer(serializers.ModelSerializer):
    """
    Serializer for checking asynchronous UploadJob status and progress.
    """
    progress_percentage = serializers.SerializerMethodField()

    class Meta:
        model = UploadJob
        fields = [
            'id',
            'status',
            'file_name',
            'total_rows',
            'processed_rows',
            'progress_percentage',
            'error_message',
            'created_at',
            'completed_at'
        ]
        read_only_fields = fields

    def get_progress_percentage(self, obj):
        if obj.total_rows > 0:
            return round((obj.processed_rows / obj.total_rows) * 100, 2)
        return 0.0
