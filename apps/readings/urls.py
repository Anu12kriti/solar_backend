from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EnergyReadingViewSet, CSVUploadView

router = DefaultRouter()
router.register(r'', EnergyReadingViewSet, basename='reading')

urlpatterns = [
    path('upload/', CSVUploadView.as_view(), name='reading-upload'),
    path('', include(router.urls)),
]
