"""
Task URLs - API routing for task endpoints
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TaskViewSet, DemoTaskViewSet

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'demo-tasks', DemoTaskViewSet, basename='demo-task')

urlpatterns = [
    path('', include(router.urls)),
]
