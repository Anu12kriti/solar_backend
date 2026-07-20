from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/sites/', include('apps.sites.urls')),
    path('api/readings/', include('apps.readings.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/jobs/', include('apps.jobs.urls')),
]
