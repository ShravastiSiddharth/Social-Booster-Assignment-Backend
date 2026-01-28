"""
Email Service using SendGrid API
Third-party API Integration for sending task reminder emails
"""

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """
    Service class for sending emails via SendGrid API
    """
    
    def __init__(self):
        self.api_key = settings.SENDGRID_API_KEY
        self.from_email = settings.SENDGRID_FROM_EMAIL
        self.from_name = settings.SENDGRID_FROM_NAME
    
    def send_task_reminder(self, recipient_email, task_title, task_description, due_date):
        """
        Send a task reminder email
        
        Args:
            recipient_email (str): Recipient's email address
            task_title (str): Title of the task
            task_description (str): Description of the task
            due_date (datetime): Task due date
            
        Returns:
            dict: Response from SendGrid API
        """
        if not self.api_key:
            logger.warning("SendGrid API key not configured. Email not sent.")
            return {
                'success': False,
                'message': 'Email service not configured'
            }
        
        try:
            subject = f"Task Reminder: {task_title}"
            
            # HTML content for the email
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif; padding: 20px;">
                    <div style="max-width: 600px; margin: 0 auto; background: #f9f9f9; padding: 30px; border-radius: 10px;">
                        <h2 style="color: #333;">📋 Task Reminder</h2>
                        <div style="background: white; padding: 20px; border-radius: 8px; margin-top: 20px;">
                            <h3 style="color: #4CAF50; margin-top: 0;">{task_title}</h3>
                            <p style="color: #666;">{task_description}</p>
                            <div style="margin-top: 20px; padding: 15px; background: #fff3cd; border-left: 4px solid #ffc107; border-radius: 4px;">
                                <strong>Due Date:</strong> {due_date.strftime('%B %d, %Y at %I:%M %p')}
                            </div>
                        </div>
                        <p style="margin-top: 30px; color: #999; font-size: 12px;">
                            This is an automated reminder from Task Manager App
                        </p>
                    </div>
                </body>
            </html>
            """
            
            # Create email message
            message = Mail(
                from_email=Email(self.from_email, self.from_name),
                to_emails=To(recipient_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            # Send email
            sg = SendGridAPIClient(self.api_key)
            response = sg.send(message)
            
            logger.info(f"Email sent successfully to {recipient_email}. Status: {response.status_code}")
            
            return {
                'success': True,
                'message': 'Email sent successfully',
                'status_code': response.status_code
            }
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return {
                'success': False,
                'message': f'Failed to send email: {str(e)}'
            }
    
    def send_bulk_reminders(self, tasks):
        """
        Send reminders for multiple tasks
        
        Args:
            tasks (list): List of task dictionaries
            
        Returns:
            dict: Summary of sent emails
        """
        results = {
            'total': len(tasks),
            'sent': 0,
            'failed': 0,
            'errors': []
        }
        
        for task in tasks:
            result = self.send_task_reminder(
                recipient_email=task.get('recipient_email'),
                task_title=task.get('title'),
                task_description=task.get('description'),
                due_date=task.get('due_date')
            )
            
            if result['success']:
                results['sent'] += 1
            else:
                results['failed'] += 1
                results['errors'].append({
                    'task': task.get('title'),
                    'error': result['message']
                })
        
        return results


# Singleton instance
email_service = EmailService()
