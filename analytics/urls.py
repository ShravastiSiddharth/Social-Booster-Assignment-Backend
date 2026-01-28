"""
Analytics URLs - API routing for analytics endpoints
"""

from django.urls import path
from .views import TaskAnalyticsView, DemoAnalyticsView

urlpatterns = [
    path('dashboard/', TaskAnalyticsView.as_view(), name='task-analytics'),
    path('demo/', DemoAnalyticsView.as_view(), name='demo-analytics'),
]
