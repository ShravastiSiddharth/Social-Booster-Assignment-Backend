"""
Task Serializers for REST API
Handles serialization/deserialization of Task models
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Task, DemoTask
from django.utils import timezone


class TaskSerializer(serializers.ModelSerializer):
    """
    Serializer for Task model with computed fields
    """
    
    is_overdue = serializers.ReadOnlyField()
    days_until_due = serializers.ReadOnlyField()
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id',
            'user',
            'user_email',
            'user_username',
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'tags',
            'assigned_to',
            'reminder_sent',
            'is_overdue',
            'days_until_due',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'reminder_sent']
    
    def validate_title(self, value):
        """Validate that title is not empty"""
        if not value.strip():
            raise serializers.ValidationError("Title cannot be empty")
        return value.strip()
    
    def validate_due_date(self, value):
        """Validate that due date is not in the past"""
        if value and value < timezone.now():
            raise serializers.ValidationError("Due date cannot be in the past")
        return value
    
    def validate_tags(self, value):
        """Validate tags format"""
        if not isinstance(value, list):
            raise serializers.ValidationError("Tags must be an array")
        
        # Ensure all tags are strings
        if value and not all(isinstance(tag, str) for tag in value):
            raise serializers.ValidationError("All tags must be strings")
        
        return value


class TaskCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new tasks
    """
    
    class Meta:
        model = Task
        fields = [
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'tags',
            'assigned_to',
        ]
    
    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Title cannot be empty")
        return value.strip()
    
    def create(self, validated_data):
        # User will be added in the view
        return Task.objects.create(**validated_data)


class TaskUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating tasks (partial updates allowed)
    """
    
    class Meta:
        model = Task
        fields = [
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'tags',
            'assigned_to',
        ]
    
    def validate_title(self, value):
        if value is not None and not value.strip():
            raise serializers.ValidationError("Title cannot be empty")
        return value.strip() if value else value


class DemoTaskSerializer(serializers.ModelSerializer):
    """
    Serializer for Demo Tasks (no authentication)
    """
    
    class Meta:
        model = DemoTask
        fields = [
            'id',
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'tags',
            'assigned_to',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Title cannot be empty")
        return value.strip()


class TaskSummarySerializer(serializers.Serializer):
    """
    Serializer for task summary statistics
    """
    total_tasks = serializers.IntegerField()
    completed_tasks = serializers.IntegerField()
    in_progress_tasks = serializers.IntegerField()
    todo_tasks = serializers.IntegerField()
    overdue_tasks = serializers.IntegerField()
    completion_rate = serializers.FloatField()


class TaskReminderSerializer(serializers.Serializer):
    """
    Serializer for sending task reminders
    """
    task_id = serializers.UUIDField()
    recipient_email = serializers.EmailField(required=False)
    
    def validate_task_id(self, value):
        """Validate that task exists"""
        try:
            task = Task.objects.get(id=value)
        except Task.DoesNotExist:
            raise serializers.ValidationError("Task not found")
        return value
