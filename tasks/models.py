"""
Task Model - Core entity for task management
Supports full CRUD operations with user ownership
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class Task(models.Model):
    """
    Task model representing a single task in the system
    """
    
    # Status choices
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    # Priority choices
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]
    
    # Primary key (UUID for better security)
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    # User relationship (for authentication)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tasks',
        help_text="Owner of the task"
    )
    
    # Task details
    title = models.CharField(
        max_length=200,
        help_text="Task title"
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the task"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='TODO',
        help_text="Current status of the task"
    )
    
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='MEDIUM',
        help_text="Priority level of the task"
    )
    
    due_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Task due date and time"
    )
    
    # Additional fields
    tags = models.JSONField(
        default=list,
        blank=True,
        help_text="Array of tags for categorization"
    )
    
    assigned_to = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Person assigned to this task"
    )
    
    reminder_sent = models.BooleanField(
        default=False,
        help_text="Whether reminder email has been sent"
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the task was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the task was last updated"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['due_date']),
            models.Index(fields=['user', 'status']),
        ]
        verbose_name = 'Task'
        verbose_name_plural = 'Tasks'
    
    def __str__(self):
        return f"{self.title} - {self.status}"
    
    @property
    def is_overdue(self):
        """Check if task is overdue"""
        if self.due_date and self.status not in ['COMPLETED', 'CANCELLED']:
            return timezone.now() > self.due_date
        return False
    
    @property
    def days_until_due(self):
        """Calculate days until due date"""
        if self.due_date:
            delta = self.due_date - timezone.now()
            return delta.days
        return None
    
    def mark_as_completed(self):
        """Mark task as completed"""
        self.status = 'COMPLETED'
        self.save()
    
    def send_reminder_email(self):
        """Send reminder email for this task"""
        from core.utils.email_service import email_service
        
        if not self.user.email:
            return {'success': False, 'message': 'User has no email'}
        
        result = email_service.send_task_reminder(
            recipient_email=self.user.email,
            task_title=self.title,
            task_description=self.description or 'No description provided',
            due_date=self.due_date or timezone.now()
        )
        
        if result['success']:
            self.reminder_sent = True
            self.save()
        
        return result


class DemoTask(models.Model):
    """
    Demo Task model for demo mode (no authentication required)
    Similar to Task but without user association
    """
    
    STATUS_CHOICES = Task.STATUS_CHOICES
    PRIORITY_CHOICES = Task.PRIORITY_CHOICES
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TODO')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    due_date = models.DateTimeField(null=True, blank=True)
    tags = models.JSONField(default=list, blank=True)
    assigned_to = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Demo Task'
        verbose_name_plural = 'Demo Tasks'
    
    def __str__(self):
        return f"[DEMO] {self.title}"
