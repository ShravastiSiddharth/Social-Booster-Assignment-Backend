"""
Task Views - REST API endpoints for CRUD operations
Includes authentication, filtering, and third-party integration
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
import logging

from .models import Task, DemoTask
from .serializers import (
    TaskSerializer,
    TaskCreateSerializer,
    TaskUpdateSerializer,
    DemoTaskSerializer,
    TaskReminderSerializer,
)
from core.utils.email_service import email_service

logger = logging.getLogger(__name__)


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Task CRUD operations
    
    Provides:
    - list: GET /api/tasks/
    - create: POST /api/tasks/
    - retrieve: GET /api/tasks/{id}/
    - update: PUT /api/tasks/{id}/
    - partial_update: PATCH /api/tasks/{id}/
    - destroy: DELETE /api/tasks/{id}/
    - send_reminder: POST /api/tasks/{id}/send-reminder/
    """
    
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'assigned_to']
    search_fields = ['title', 'description', 'tags']
    ordering_fields = ['created_at', 'updated_at', 'due_date', 'priority']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Return tasks for the current user only
        """
        user = self.request.user
        queryset = Task.objects.filter(user=user)
        
        # Custom filters
        status_filter = self.request.query_params.get('status', None)
        priority_filter = self.request.query_params.get('priority', None)
        overdue_filter = self.request.query_params.get('overdue', None)
        
        if status_filter:
            queryset = queryset.filter(status=status_filter.upper())
        
        if priority_filter:
            queryset = queryset.filter(priority=priority_filter.upper())
        
        if overdue_filter == 'true':
            queryset = queryset.filter(
                due_date__lt=timezone.now(),
                status__in=['TODO', 'IN_PROGRESS']
            )
        
        return queryset
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action
        """
        if self.action == 'create':
            return TaskCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TaskUpdateSerializer
        return TaskSerializer
    
    def perform_create(self, serializer):
        """
        Save the task with the current user
        """
        task = serializer.save(user=self.request.user)
        logger.info(f"Task created: {task.id} by user {self.request.user.username}")
    
    def perform_update(self, serializer):
        """
        Log task updates
        """
        task = serializer.save()
        logger.info(f"Task updated: {task.id} by user {self.request.user.username}")
    
    def perform_destroy(self, instance):
        """
        Log task deletion
        """
        task_id = instance.id
        logger.info(f"Task deleted: {task_id} by user {self.request.user.username}")
        instance.delete()
    
    def list(self, request, *args, **kwargs):
        """
        List all tasks for the current user with optional filters
        """
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'count': queryset.count(),
            'results': serializer.data
        })
    
    def create(self, request, *args, **kwargs):
        """
        Create a new task
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # Return full task data
        task = Task.objects.get(id=serializer.instance.id)
        output_serializer = TaskSerializer(task)
        
        return Response({
            'success': True,
            'message': 'Task created successfully',
            'data': output_serializer.data
        }, status=status.HTTP_201_CREATED)
    
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a single task
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        """
        Update a task (full update)
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # Return full task data
        task = Task.objects.get(id=instance.id)
        output_serializer = TaskSerializer(task)
        
        return Response({
            'success': True,
            'message': 'Task updated successfully',
            'data': output_serializer.data
        })
    
    def partial_update(self, request, *args, **kwargs):
        """
        Partially update a task (PATCH)
        """
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete a task
        """
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({
            'success': True,
            'message': 'Task deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'], url_path='send-reminder')
    def send_reminder(self, request, pk=None):
        """
        Send email reminder for a task (Third-party API integration)
        
        POST /api/tasks/{id}/send-reminder/
        """
        task = self.get_object()
        
        # Check if user has email
        if not request.user.email:
            return Response({
                'success': False,
                'message': 'User email not found. Please update your profile.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Send reminder email
        result = task.send_reminder_email()
        
        if result['success']:
            return Response({
                'success': True,
                'message': f'Reminder email sent successfully to {request.user.email}',
                'details': result
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'message': 'Failed to send reminder email',
                'details': result
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'], url_path='summary')
    def summary(self, request):
        """
        Get task summary statistics
        
        GET /api/tasks/summary/
        """
        tasks = self.get_queryset()
        
        total = tasks.count()
        completed = tasks.filter(status='COMPLETED').count()
        in_progress = tasks.filter(status='IN_PROGRESS').count()
        todo = tasks.filter(status='TODO').count()
        overdue = tasks.filter(
            due_date__lt=timezone.now(),
            status__in=['TODO', 'IN_PROGRESS']
        ).count()
        
        completion_rate = (completed / total * 100) if total > 0 else 0
        
        return Response({
            'success': True,
            'data': {
                'total_tasks': total,
                'completed_tasks': completed,
                'in_progress_tasks': in_progress,
                'todo_tasks': todo,
                'overdue_tasks': overdue,
                'completion_rate': round(completion_rate, 2)
            }
        })


class DemoTaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Demo Tasks (No authentication required)
    
    Allows users to try the app without signing up
    """
    
    permission_classes = [permissions.AllowAny]
    queryset = DemoTask.objects.all()
    serializer_class = DemoTaskSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority']
    search_fields = ['title', 'description']
    ordering = ['-created_at']
    
    def list(self, request, *args, **kwargs):
        """List all demo tasks"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'count': queryset.count(),
            'results': serializer.data
        })
    
    def create(self, request, *args, **kwargs):
        """Create a demo task"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'success': True,
            'message': 'Demo task created successfully',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    def update(self, request, *args, **kwargs):
        """Update a demo task"""
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'success': True,
            'message': 'Demo task updated successfully',
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """Delete a demo task"""
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'Demo task deleted successfully'
        }, status=status.HTTP_200_OK)
