"""
Core URLs - Main URL configuration for Task Manager Backend
"""

from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from rest_framework import permissions


def health_check(request):
    """Health check endpoint for deployment"""
    return JsonResponse({
        'status': 'healthy',
        'message': 'Task Manager Backend is running',
        'version': '1.0.0'
    })


def api_root(request):
    """API root endpoint"""
    return JsonResponse({
        'message': 'Task Manager REST API',
        'version': '1.0.0',
        'endpoints': {
            'authentication': {
                'register': '/api/auth/register/',
                'login': '/api/auth/login/',
                'logout': '/api/auth/logout/',
                'profile': '/api/auth/profile/',
                'token_refresh': '/api/auth/token/refresh/',
            },
            'tasks': {
                'list_create': '/api/tasks/',
                'detail': '/api/tasks/{id}/',
                'update': '/api/tasks/{id}/',
                'delete': '/api/tasks/{id}/',
                'send_reminder': '/api/tasks/{id}/send-reminder/',
                'summary': '/api/tasks/summary/',
            },
            'demo_tasks': {
                'list_create': '/api/demo-tasks/',
                'detail': '/api/demo-tasks/{id}/',
            },
            'analytics': {
                'dashboard': '/api/analytics/dashboard/',
                'demo': '/api/analytics/demo/',
            },
            'integrations': {
                'github_user': '/api/integrations/github/user/?username={username}',
                'github_repos': '/api/integrations/github/repos/?username={username}',
                'github_commits': '/api/integrations/github/commits/?username={username}&days={days}',
                'github_stats': '/api/integrations/github/stats/?username={username}',
            },
            'admin': '/admin/',
            'health': '/health/',
        },
        'documentation': 'https://github.com/your-repo/task-manager',
    })


urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Health check
    path('health/', health_check, name='health-check'),
    
    # API root
    path('api/', api_root, name='api-root'),
    
    # API endpoints
    path('api/auth/', include('accounts.urls')),
    path('api/',include('tasks.urls')),
    path('api/analytics/', include('analytics.urls')),
    path('api/integrations/', include('integrations.urls')),
]
