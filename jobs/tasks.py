from celery import shared_task
from django.utils import timezone
from django.db.models import Q
from .models import Job, JobTask
import logging

logger = logging.getLogger(__name__)


@shared_task
def check_overdue_jobs():
    """
    Check for overdue jobs and update their overdue status.
    This task runs every 5 minutes via Celery Beat.
    """
    try:
        # Get all active jobs that are not completed or cancelled
        active_jobs = Job.objects.filter(
            status__in=['pending', 'in_progress', 'on_hold']
        )
        
        overdue_count = 0
        updated_jobs = []
        
        for job in active_jobs:
            # Update overdue status
            was_overdue = job.overdue
            job.update_overdue_status()
            
            if job.overdue and not was_overdue:
                overdue_count += 1
                updated_jobs.append(job.id)
                logger.info(f"Job {job.id} ({job.title}) marked as overdue")
        
        logger.info(f"Overdue check completed. {overdue_count} jobs marked as overdue.")
        
        return {
            'status': 'success',
            'overdue_count': overdue_count,
            'updated_jobs': updated_jobs,
            'timestamp': timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in check_overdue_jobs task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }


@shared_task
def send_overdue_notifications():
    """
    Send notifications for overdue jobs.
    This task can be called manually or scheduled.
    """
    try:
        overdue_jobs = Job.objects.filter(
            overdue=True,
            status__in=['pending', 'in_progress', 'on_hold']
        )
        
        notification_count = 0
        
        for job in overdue_jobs:
            # Here you would implement actual notification logic
            # For now, we'll just log the notification
            logger.warning(
                f"OVERDUE JOB NOTIFICATION: Job {job.id} ({job.title}) "
                f"assigned to {job.assigned_to} is overdue since {job.scheduled_date}"
            )
            notification_count += 1
        
        logger.info(f"Sent {notification_count} overdue job notifications")
        
        return {
            'status': 'success',
            'notification_count': notification_count,
            'timestamp': timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in send_overdue_notifications task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }


@shared_task
def cleanup_completed_jobs():
    """
    Cleanup old completed jobs (optional archiving task).
    This task can be scheduled to run weekly or monthly.
    """
    try:
        from datetime import timedelta
        
        # Get jobs completed more than 90 days ago
        cutoff_date = timezone.now() - timedelta(days=90)
        old_completed_jobs = Job.objects.filter(
            status='completed',
            actual_end_date__lt=cutoff_date
        )
        
        cleanup_count = old_completed_jobs.count()
        
        # Here you could implement archiving logic instead of deletion
        # For now, we'll just log what would be cleaned up
        logger.info(f"Would cleanup {cleanup_count} old completed jobs")
        
        return {
            'status': 'success',
            'cleanup_count': cleanup_count,
            'timestamp': timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in cleanup_completed_jobs task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }


@shared_task
def update_job_statistics():
    """
    Update job statistics and metrics.
    This task can be scheduled to run daily.
    """
    try:
        from django.db.models import Count, Avg
        from datetime import timedelta
        
        # Calculate various statistics
        total_jobs = Job.objects.count()
        completed_jobs = Job.objects.filter(status='completed').count()
        overdue_jobs = Job.objects.filter(overdue=True).count()
        in_progress_jobs = Job.objects.filter(status='in_progress').count()
        
        # Calculate average completion time for completed jobs
        completed_jobs_with_duration = Job.objects.filter(
            status='completed',
            actual_start_date__isnull=False,
            actual_end_date__isnull=False
        )
        
        avg_completion_time = None
        if completed_jobs_with_duration.exists():
            durations = []
            for job in completed_jobs_with_duration:
                duration = job.actual_end_date - job.actual_start_date
                durations.append(duration.total_seconds() / 3600)  # Convert to hours
            
            avg_completion_time = sum(durations) / len(durations)
        
        # Get jobs created in the last 30 days
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_jobs = Job.objects.filter(created_at__gte=thirty_days_ago).count()
        
        statistics = {
            'total_jobs': total_jobs,
            'completed_jobs': completed_jobs,
            'overdue_jobs': overdue_jobs,
            'in_progress_jobs': in_progress_jobs,
            'recent_jobs_30_days': recent_jobs,
            'avg_completion_time_hours': avg_completion_time,
            'completion_rate': (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0,
            'timestamp': timezone.now().isoformat()
        }
        
        logger.info(f"Job statistics updated: {statistics}")
        
        return {
            'status': 'success',
            'statistics': statistics
        }
        
    except Exception as e:
        logger.error(f"Error in update_job_statistics task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }
