from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone


class Equipment(models.Model):
    """
    Global equipment catalog for tracking tools and equipment.
    Equipment can be linked to multiple JobTasks via many-to-many relationship.
    """
    
    EQUIPMENT_TYPE_CHOICES = [
        ('tool', 'Tool'),
        ('vehicle', 'Vehicle'),
        ('safety_equipment', 'Safety Equipment'),
        ('testing_equipment', 'Testing Equipment'),
        ('communication', 'Communication Device'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('in_use', 'In Use'),
        ('maintenance', 'Under Maintenance'),
        ('retired', 'Retired'),
    ]
    
    name = models.CharField(
        max_length=200,
        help_text="Equipment name or model"
    )
    type = models.CharField(
        max_length=50,
        choices=EQUIPMENT_TYPE_CHOICES,
        default='tool',
        help_text="Type of equipment"
    )
    serial_number = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique serial number"
    )
    model_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Model number"
    )
    manufacturer = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Manufacturer name"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the equipment"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available',
        help_text="Current status of the equipment"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether the equipment is active in the system"
    )
    purchase_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date when equipment was purchased"
    )
    warranty_expiry = models.DateField(
        blank=True,
        null=True,
        help_text="Warranty expiry date"
    )
    last_maintenance_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date of last maintenance"
    )
    next_maintenance_date = models.DateField(
        blank=True,
        null=True,
        help_text="Scheduled next maintenance date"
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Current location of the equipment"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about the equipment"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_equipment',
        help_text="User who added this equipment"
    )
    
    class Meta:
        db_table = 'equipment'
        verbose_name = 'Equipment'
        verbose_name_plural = 'Equipment'
        ordering = ['name', 'serial_number']
        indexes = [
            models.Index(fields=['serial_number']),
            models.Index(fields=['type']),
            models.Index(fields=['status']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.serial_number})"
    
    @property
    def is_available(self):
        """Check if equipment is available for assignment."""
        return self.status == 'available' and self.is_active
    
    @property
    def needs_maintenance(self):
        """Check if equipment needs maintenance."""
        if not self.next_maintenance_date:
            return False
        return timezone.now().date() >= self.next_maintenance_date
    
    def can_be_assigned(self):
        """Check if equipment can be assigned to a task."""
        return self.is_available and not self.needs_maintenance
    
    def mark_in_use(self):
        """Mark equipment as in use."""
        self.status = 'in_use'
        self.save(update_fields=['status', 'updated_at'])
    
    def mark_available(self):
        """Mark equipment as available."""
        self.status = 'available'
        self.save(update_fields=['status', 'updated_at'])
    
    def mark_maintenance(self):
        """Mark equipment as under maintenance."""
        self.status = 'maintenance'
        self.save(update_fields=['status', 'updated_at'])


class EquipmentMaintenanceLog(models.Model):
    """
    Maintenance log for tracking equipment maintenance history.
    """
    
    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        related_name='maintenance_logs'
    )
    maintenance_date = models.DateField()
    maintenance_type = models.CharField(
        max_length=50,
        choices=[
            ('routine', 'Routine Maintenance'),
            ('repair', 'Repair'),
            ('inspection', 'Inspection'),
            ('calibration', 'Calibration'),
            ('other', 'Other'),
        ]
    )
    description = models.TextField(
        help_text="Description of maintenance performed"
    )
    performed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='performed_maintenance'
    )
    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Cost of maintenance"
    )
    next_maintenance_date = models.DateField(
        blank=True,
        null=True,
        help_text="Scheduled next maintenance date"
    )
    notes = models.TextField(
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'equipment_maintenance_logs'
        verbose_name = 'Equipment Maintenance Log'
        verbose_name_plural = 'Equipment Maintenance Logs'
        ordering = ['-maintenance_date']
    
    def __str__(self):
        return f"{self.equipment.name} - {self.maintenance_type} ({self.maintenance_date})"
