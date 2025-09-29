from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError


class Job(models.Model):
    """
    Main Job model representing a complete job with multiple tasks.
    Includes job lifecycle management and business rules.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    title = models.CharField(
        max_length=200,
        help_text="Job title"
    )
    description = models.TextField(
        help_text="Detailed job description"
    )
    client_name = models.CharField(
        max_length=200,
        help_text="Client or customer name"
    )
    client_contact = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Client contact information"
    )
    client_address = models.TextField(
        blank=True,
        null=True,
        help_text="Client address or location"
    )
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='created_jobs',
        help_text="User who created this job"
    )
    assigned_to = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_jobs',
        limit_choices_to={'role': 'technician'},
        help_text="Technician assigned to this job"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Current job status"
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium',
        help_text="Job priority level"
    )
    scheduled_date = models.DateTimeField(
        help_text="Scheduled start date and time"
    )
    estimated_duration = models.DurationField(
        blank=True,
        null=True,
        help_text="Estimated duration to complete the job"
    )
    actual_start_date = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Actual start date and time"
    )
    actual_end_date = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Actual completion date and time"
    )
    overdue = models.BooleanField(
        default=False,
        help_text="Whether the job is overdue"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about the job"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'jobs'
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['scheduled_date']),
            models.Index(fields=['assigned_to']),
            models.Index(fields=['overdue']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.client_name}"
    
    def clean(self):
        """Validate job data."""
        super().clean()
        
        # Ensure only Admins and SalesAgents can create jobs
        if self.created_by and not self.created_by.can_create_jobs():
            raise ValidationError("Only Admins and Sales Agents can create jobs.")
        
        # Validate scheduled date is not in the past
        if self.scheduled_date and self.scheduled_date < timezone.now():
            if not self.pk:  # Only check for new jobs
                raise ValidationError("Scheduled date cannot be in the past.")
        
        # Validate end date is after start date
        if self.actual_start_date and self.actual_end_date:
            if self.actual_end_date <= self.actual_start_date:
                raise ValidationError("End date must be after start date.")
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    @property
    def is_completed(self):
        """Check if job is completed."""
        return self.status == 'completed'
    
    @property
    def is_overdue(self):
        """Check if job is overdue based on scheduled date."""
        if self.status in ['completed', 'cancelled']:
            return False
        return timezone.now() > self.scheduled_date
    
    @property
    def progress_percentage(self):
        """Calculate job progress percentage based on completed tasks."""
        total_tasks = self.tasks.count()
        if total_tasks == 0:
            return 0
        completed_tasks = self.tasks.filter(status='completed').count()
        return round((completed_tasks / total_tasks) * 100, 2)
    
    def can_be_completed(self):
        """Check if job can be marked as completed."""
        return all(task.status == 'completed' for task in self.tasks.all())
    
    def mark_completed(self):
        """Mark job as completed if all tasks are completed."""
        if self.can_be_completed():
            self.status = 'completed'
            self.actual_end_date = timezone.now()
            self.overdue = False
            self.save(update_fields=['status', 'actual_end_date', 'overdue', 'updated_at'])
            return True
        return False
    
    def update_overdue_status(self):
        """Update overdue status based on current time."""
        was_overdue = self.overdue
        self.overdue = self.is_overdue
        if was_overdue != self.overdue:
            self.save(update_fields=['overdue', 'updated_at'])
        return self.overdue


class JobTask(models.Model):
    """
    Individual tasks within a job.
    Each task represents a step in the job workflow.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('on_hold', 'On Hold'),
        ('cancelled', 'Cancelled'),
    ]
    
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='tasks',
        help_text="Parent job"
    )
    title = models.CharField(
        max_length=200,
        help_text="Task title"
    )
    description = models.TextField(
        help_text="Detailed task description"
    )
    order = models.PositiveIntegerField(
        default=1,
        help_text="Order of task in the job workflow"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Current task status"
    )
    required_equipment = models.ManyToManyField(
        'equipment.Equipment',
        blank=True,
        related_name='assigned_tasks',
        help_text="Equipment required for this task"
    )
    estimated_duration = models.DurationField(
        blank=True,
        null=True,
        help_text="Estimated duration to complete the task"
    )
    actual_duration = models.DurationField(
        blank=True,
        null=True,
        help_text="Actual time taken to complete the task"
    )
    started_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When the task was started"
    )
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When the task was completed"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about the task"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'job_tasks'
        verbose_name = 'Job Task'
        verbose_name_plural = 'Job Tasks'
        ordering = ['job', 'order']
        unique_together = ['job', 'order']
        indexes = [
            models.Index(fields=['job', 'order']),
            models.Index(fields=['status']),
            models.Index(fields=['completed_at']),
        ]
    
    def __str__(self):
        return f"{self.job.title} - {self.title}"
    
    def clean(self):
        """Validate task data."""
        super().clean()
        
        # Validate order is positive
        if self.order <= 0:
            raise ValidationError("Task order must be a positive integer.")
        
        # Validate completion date is after start date
        if self.started_at and self.completed_at:
            if self.completed_at <= self.started_at:
                raise ValidationError("Completion date must be after start date.")
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    @property
    def is_completed(self):
        """Check if task is completed."""
        return self.status == 'completed'
    
    @property
    def is_overdue(self):
        """Check if task is overdue based on job scheduled date."""
        if self.status in ['completed', 'cancelled']:
            return False
        return timezone.now() > self.job.scheduled_date
    
    def can_start(self):
        """Check if task can be started."""
        if self.status != 'pending':
            return False
        
        # Check if previous tasks are completed
        previous_tasks = self.job.tasks.filter(order__lt=self.order)
        return all(task.is_completed for task in previous_tasks)
    
    def start_task(self):
        """Start the task."""
        if self.can_start():
            self.status = 'in_progress'
            self.started_at = timezone.now()
            self.save(update_fields=['status', 'started_at', 'updated_at'])
            return True
        return False
    
    def complete_task(self):
        """Complete the task."""
        if self.status == 'in_progress':
            self.status = 'completed'
            self.completed_at = timezone.now()
            
            # Calculate actual duration
            if self.started_at:
                self.actual_duration = self.completed_at - self.started_at
            
            self.save(update_fields=['status', 'completed_at', 'actual_duration', 'updated_at'])
            
            # Check if job can be completed
            self.job.mark_completed()
            return True
        return False
    
    def assign_equipment(self, equipment_list):
        """Assign equipment to this task."""
        for equipment in equipment_list:
            if equipment.can_be_assigned():
                equipment.mark_in_use()
        
        self.required_equipment.set(equipment_list)
    
    def release_equipment(self):
        """Release all equipment assigned to this task."""
        for equipment in self.required_equipment.all():
            equipment.mark_available()
        self.required_equipment.clear()


class JobComment(models.Model):
    """
    Comments and notes for jobs and tasks.
    """
    
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='comments',
        null=True,
        blank=True
    )
    task = models.ForeignKey(
        JobTask,
        on_delete=models.CASCADE,
        related_name='comments',
        null=True,
        blank=True
    )
    author = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='job_comments'
    )
    content = models.TextField(
        help_text="Comment content"
    )
    is_internal = models.BooleanField(
        default=True,
        help_text="Whether this is an internal comment"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'job_comments'
        verbose_name = 'Job Comment'
        verbose_name_plural = 'Job Comments'
        ordering = ['-created_at']
    
    def __str__(self):
        if self.job:
            return f"Comment on {self.job.title} by {self.author.get_full_name()}"
        return f"Comment on {self.task.title} by {self.author.get_full_name()}"
    
    def clean(self):
        """Validate comment data."""
        super().clean()
        if not self.job and not self.task:
            raise ValidationError("Comment must be associated with either a job or task.")
        if self.job and self.task:
            raise ValidationError("Comment cannot be associated with both job and task.")
