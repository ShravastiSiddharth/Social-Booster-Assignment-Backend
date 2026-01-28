"""
Analytics Views - Data Visualization Endpoints
Provides aggregated statistics and insights for dashboard
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.db.models import Count, Q, F
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task, DemoTask
import logging

logger = logging.getLogger(__name__)


class TaskAnalyticsView(APIView):
    """
    Analytics endpoint for user tasks (requires authentication)
    
    GET /api/analytics/dashboard/
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """
        Get comprehensive analytics for user's tasks
        """
        try:
            user = request.user
            tasks = Task.objects.filter(user=user)
            
            # Status breakdown
            status_breakdown = tasks.values('status').annotate(count=Count('id'))
            status_data = {item['status']: item['count'] for item in status_breakdown}
            
            # Priority distribution
            priority_breakdown = tasks.values('priority').annotate(count=Count('id'))
            priority_data = {item['priority']: item['count'] for item in priority_breakdown}
            
            # Completion metrics
            total_tasks = tasks.count()
            completed_tasks = tasks.filter(status='COMPLETED').count()
            in_progress_tasks = tasks.filter(status='IN_PROGRESS').count()
            todo_tasks = tasks.filter(status='TODO').count()
            cancelled_tasks = tasks.filter(status='CANCELLED').count()
            
            # Overdue tasks
            overdue_tasks = tasks.filter(
                due_date__lt=timezone.now(),
                status__in=['TODO', 'IN_PROGRESS']
            ).count()
            
            # Completion rate
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            # Tasks created in last 7 days
            seven_days_ago = timezone.now() - timedelta(days=7)
            recent_tasks = tasks.filter(created_at__gte=seven_days_ago).count()
            
            # Tasks by due date (upcoming)
            upcoming_tasks = tasks.filter(
                due_date__gte=timezone.now(),
                status__in=['TODO', 'IN_PROGRESS']
            ).order_by('due_date')[:5]
            
            upcoming_data = [
                {
                    'id': str(task.id),
                    'title': task.title,
                    'due_date': task.due_date,
                    'priority': task.priority,
                    'days_until_due': task.days_until_due
                }
                for task in upcoming_tasks
            ]
            
            # Trends - tasks created per day for last 30 days
            thirty_days_ago = timezone.now() - timedelta(days=30)
            
            trends = []
            for i in range(30):
                day = thirty_days_ago + timedelta(days=i)
                day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
                day_end = day_start + timedelta(days=1)
                
                created_count = tasks.filter(
                    created_at__gte=day_start,
                    created_at__lt=day_end
                ).count()
                
                completed_count = tasks.filter(
                    updated_at__gte=day_start,
                    updated_at__lt=day_end,
                    status='COMPLETED'
                ).count()
                
                trends.append({
                    'date': day.strftime('%Y-%m-%d'),
                    'created': created_count,
                    'completed': completed_count
                })
            
            return Response({
                'success': True,
                'data': {
                    'overview': {
                        'total_tasks': total_tasks,
                        'completed_tasks': completed_tasks,
                        'in_progress_tasks': in_progress_tasks,
                        'todo_tasks': todo_tasks,
                        'cancelled_tasks': cancelled_tasks,
                        'overdue_tasks': overdue_tasks,
                        'completion_rate': round(completion_rate, 2),
                        'recent_tasks_7days': recent_tasks,
                    },
                    'status_breakdown': {
                        'TODO': status_data.get('TODO', 0),
                        'IN_PROGRESS': status_data.get('IN_PROGRESS', 0),
                        'COMPLETED': status_data.get('COMPLETED', 0),
                        'CANCELLED': status_data.get('CANCELLED', 0),
                    },
                    'priority_distribution': {
                        'LOW': priority_data.get('LOW', 0),
                        'MEDIUM': priority_data.get('MEDIUM', 0),
                        'HIGH': priority_data.get('HIGH', 0),
                        'URGENT': priority_data.get('URGENT', 0),
                    },
                    'upcoming_tasks': upcoming_data,
                    'trends_30days': trends,
                }
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(f"Error in analytics: {str(e)}")
            return Response({
                'success': False,
                'message': 'Failed to generate analytics',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DemoAnalyticsView(APIView):
    """
    Analytics endpoint for demo tasks (no authentication)
    
    GET /api/analytics/demo/
    """
    
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """
        Get analytics for demo tasks
        """
        try:
            tasks = DemoTask.objects.all()
            
            #Status breakdown
            status_breakdown = tasks.values('status').annotate(count=Count('id'))
            status_data = {item['status']: item['count'] for item in status_breakdown}
            
            # Priority distribution
            priority_breakdown = tasks.values('priority').annotate(count=Count('id'))
            priority_data = {item['priority']: item['count'] for item in priority_breakdown}
            
            # Basic metrics
            total_tasks = tasks.count()
            completed_tasks = tasks.filter(status='COMPLETED').count()
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            return Response({
                'success': True,
                'data': {
                    'overview': {
                        'total_tasks': total_tasks,
                        'completed_tasks': completed_tasks,
                        'completion_rate': round(completion_rate, 2),
                    },
                    'status_breakdown': status_data,
                    'priority_distribution': priority_data,
                }
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(f"Error in demo analytics: {str(e)}")
            return Response({
                'success': False,
                'message': 'Failed to generate demo analytics',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
