from celery import shared_task
from django.utils import timezone
from django.db.models import Q
from .models import Equipment, EquipmentMaintenanceLog
import logging

logger = logging.getLogger(__name__)


@shared_task
def update_equipment_maintenance():
    """
    Check equipment maintenance schedules and update status.
    This task runs every hour via Celery Beat.
    """
    try:
        # Get equipment that needs maintenance
        today = timezone.now().date()
        equipment_needing_maintenance = Equipment.objects.filter(
            next_maintenance_date__lte=today,
            is_active=True,
            status__in=['available', 'in_use']
        )
        
        maintenance_count = 0
        updated_equipment = []
        
        for equipment in equipment_needing_maintenance:
            # Mark equipment as needing maintenance
            equipment.mark_maintenance()
            maintenance_count += 1
            updated_equipment.append(equipment.id)
            
            logger.info(
                f"Equipment {equipment.id} ({equipment.name}) "
                f"marked for maintenance (due: {equipment.next_maintenance_date})"
            )
        
        # Get equipment that's been under maintenance for too long
        long_maintenance_threshold = timezone.now().date() - timezone.timedelta(days=7)
        long_maintenance_equipment = Equipment.objects.filter(
            status='maintenance',
            last_maintenance_date__lt=long_maintenance_threshold
        )
        
        long_maintenance_count = 0
        for equipment in long_maintenance_equipment:
            logger.warning(
                f"Equipment {equipment.id} ({equipment.name}) "
                f"has been under maintenance for over 7 days"
            )
            long_maintenance_count += 1
        
        logger.info(
            f"Equipment maintenance check completed. "
            f"{maintenance_count} equipment marked for maintenance, "
            f"{long_maintenance_count} equipment in long-term maintenance"
        )
        
        return {
            'status': 'success',
            'maintenance_count': maintenance_count,
            'long_maintenance_count': long_maintenance_count,
            'updated_equipment': updated_equipment,
            'timestamp': timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in update_equipment_maintenance task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }


@shared_task
def send_maintenance_reminders():
    """
    Send reminders for upcoming equipment maintenance.
    This task can be called manually or scheduled.
    """
    try:
        from datetime import timedelta
        
        # Get equipment with maintenance due in the next 7 days
        next_week = timezone.now().date() + timedelta(days=7)
        upcoming_maintenance = Equipment.objects.filter(
            next_maintenance_date__lte=next_week,
            next_maintenance_date__gt=timezone.now().date(),
            is_active=True
        )
        
        reminder_count = 0
        
        for equipment in upcoming_maintenance:
            days_until_maintenance = (equipment.next_maintenance_date - timezone.now().date()).days
            
            logger.info(
                f"MAINTENANCE REMINDER: Equipment {equipment.name} "
                f"({equipment.serial_number}) needs maintenance in {days_until_maintenance} days "
                f"(due: {equipment.next_maintenance_date})"
            )
            reminder_count += 1
        
        logger.info(f"Sent {reminder_count} maintenance reminders")
        
        return {
            'status': 'success',
            'reminder_count': reminder_count,
            'timestamp': timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in send_maintenance_reminders task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }


@shared_task
def cleanup_old_maintenance_logs():
    """
    Cleanup old maintenance logs (optional archiving task).
    This task can be scheduled to run monthly.
    """
    try:
        from datetime import timedelta
        
        # Get maintenance logs older than 2 years
        cutoff_date = timezone.now().date() - timedelta(days=730)
        old_logs = EquipmentMaintenanceLog.objects.filter(
            maintenance_date__lt=cutoff_date
        )
        
        cleanup_count = old_logs.count()
        
        # Here you could implement archiving logic instead of deletion
        # For now, we'll just log what would be cleaned up
        logger.info(f"Would cleanup {cleanup_count} old maintenance logs")
        
        return {
            'status': 'success',
            'cleanup_count': cleanup_count,
            'timestamp': timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in cleanup_old_maintenance_logs task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }


@shared_task
def update_equipment_statistics():
    """
    Update equipment statistics and metrics.
    This task can be scheduled to run daily.
    """
    try:
        from django.db.models import Count
        
        # Calculate various statistics
        total_equipment = Equipment.objects.filter(is_active=True).count()
        available_equipment = Equipment.objects.filter(
            is_active=True,
            status='available'
        ).count()
        in_use_equipment = Equipment.objects.filter(
            is_active=True,
            status='in_use'
        ).count()
        maintenance_equipment = Equipment.objects.filter(
            is_active=True,
            status='maintenance'
        ).count()
        
        # Get equipment by type
        equipment_by_type = Equipment.objects.filter(
            is_active=True
        ).values('type').annotate(count=Count('id'))
        
        # Get equipment needing maintenance
        today = timezone.now().date()
        equipment_needing_maintenance = Equipment.objects.filter(
            next_maintenance_date__lte=today,
            is_active=True
        ).count()
        
        statistics = {
            'total_equipment': total_equipment,
            'available_equipment': available_equipment,
            'in_use_equipment': in_use_equipment,
            'maintenance_equipment': maintenance_equipment,
            'equipment_needing_maintenance': equipment_needing_maintenance,
            'equipment_by_type': list(equipment_by_type),
            'utilization_rate': (in_use_equipment / total_equipment * 100) if total_equipment > 0 else 0,
            'timestamp': timezone.now().isoformat()
        }
        
        logger.info(f"Equipment statistics updated: {statistics}")
        
        return {
            'status': 'success',
            'statistics': statistics
        }
        
    except Exception as e:
        logger.error(f"Error in update_equipment_statistics task: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }
