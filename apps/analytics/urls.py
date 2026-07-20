from django.urls import path
from .views import DailyAnalyticsView, MonthlyAnalyticsView

urlpatterns = [
    path('daily/', DailyAnalyticsView.as_view(), name='analytics-daily'),
    path('monthly/', MonthlyAnalyticsView.as_view(), name='analytics-monthly'),
]
