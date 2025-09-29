from rest_framework import serializers
from django.utils import timezone
from .models import Job, JobTask, JobComment
from accounts.serializers import UserListSerializer
from equipment.serializers import EquipmentListSerializer


class JobTaskSerializer(serializers.ModelSerializer):
    """Serializer for JobTask model."""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    can_start = serializers.BooleanField(read_only=True)
    required_equipment = EquipmentListSerializer(many=True, read_only=True)
    equipment_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = JobTask
        fields = [
            'id', 'title', 'description', 'order', 'status', 'status_display',
            'required_equipment', 'equipment_ids', 'estimated_duration',
            'actual_duration', 'started_at', 'completed_at', 'notes',
            'created_at', 'updated_at', 'is_completed', 'is_overdue', 'can_start'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'actual_duration']
    
    def create(self, validated_data):
        """Create new job task."""
        equipment_ids = validated_data.pop('equipment_ids', [])
        task = super().create(validated_data)
        
        if equipment_ids:
            from equipment.models import Equipment
            equipment = Equipment.objects.filter(id__in=equipment_ids)
            task.assign_equipment(equipment)
        
        return task
    
    def update(self, instance, validated_data):
        """Update job task."""
        equipment_ids = validated_data.pop('equipment_ids', None)
        task = super().update(instance, validated_data)
        
        if equipment_ids is not None:
            from equipment.models import Equipment
            equipment = Equipment.objects.filter(id__in=equipment_ids)
            task.assign_equipment(equipment)
        
        return task


class JobTaskCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating job tasks."""
    
    equipment_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    
    class Meta:
        model = JobTask
        fields = [
            'title', 'description', 'order', 'estimated_duration',
            'notes', 'equipment_ids'
        ]
    
    def create(self, validated_data):
        """Create new job task."""
        equipment_ids = validated_data.pop('equipment_ids', [])
        task = super().create(validated_data)
        
        if equipment_ids:
            from equipment.models import Equipment
            equipment = Equipment.objects.filter(id__in=equipment_ids)
            task.assign_equipment(equipment)
        
        return task


class JobCommentSerializer(serializers.ModelSerializer):
    """Serializer for JobComment model."""
    
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    author_role = serializers.CharField(source='author.get_role_display', read_only=True)
    
    class Meta:
        model = JobComment
        fields = [
            'id', 'job', 'task', 'author', 'author_name', 'author_role',
            'content', 'is_internal', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Create new job comment."""
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


class JobSerializer(serializers.ModelSerializer):
    """Serializer for Job model."""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    progress_percentage = serializers.FloatField(read_only=True)
    can_be_completed = serializers.BooleanField(read_only=True)
    
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    
    tasks = JobTaskSerializer(many=True, read_only=True)
    comments = JobCommentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'description', 'client_name', 'client_contact',
            'client_address', 'created_by', 'created_by_name', 'assigned_to',
            'assigned_to_name', 'status', 'status_display', 'priority',
            'priority_display', 'scheduled_date', 'estimated_duration',
            'actual_start_date', 'actual_end_date', 'overdue', 'notes',
            'created_at', 'updated_at', 'is_completed', 'is_overdue',
            'progress_percentage', 'can_be_completed', 'tasks', 'comments'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'actual_start_date',
            'actual_end_date', 'overdue'
        ]
    
    def create(self, validated_data):
        """Create new job."""
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class JobCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating jobs."""
    
    tasks = JobTaskCreateSerializer(many=True, required=False)
    
    class Meta:
        model = Job
        fields = [
            'title', 'description', 'client_name', 'client_contact',
            'client_address', 'assigned_to', 'priority', 'scheduled_date',
            'estimated_duration', 'notes', 'tasks'
        ]
    
    def create(self, validated_data):
        """Create new job with tasks."""
        tasks_data = validated_data.pop('tasks', [])
        validated_data['created_by'] = self.context['request'].user
        
        job = super().create(validated_data)
        
        # Create tasks
        for task_data in tasks_data:
            JobTask.objects.create(job=job, **task_data)
        
        return job


class JobListSerializer(serializers.ModelSerializer):
    """Simplified serializer for job lists."""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    progress_percentage = serializers.FloatField(read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    task_count = serializers.SerializerMethodField()
    completed_task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'client_name', 'status', 'status_display',
            'priority', 'priority_display', 'scheduled_date', 'overdue',
            'created_by_name', 'assigned_to_name', 'is_completed',
            'is_overdue', 'progress_percentage', 'task_count',
            'completed_task_count', 'created_at'
        ]
    
    def get_task_count(self, obj):
        """Get total number of tasks."""
        return obj.tasks.count()
    
    def get_completed_task_count(self, obj):
        """Get number of completed tasks."""
        return obj.tasks.filter(status='completed').count()


class TechnicianDashboardSerializer(serializers.Serializer):
    """Serializer for technician dashboard data."""
    
    date = serializers.DateField()
    tasks = JobTaskSerializer(many=True)
    job_count = serializers.IntegerField()
    completed_count = serializers.IntegerField()
    overdue_count = serializers.IntegerField()


class JobStatsSerializer(serializers.Serializer):
    """Serializer for job statistics."""
    
    total_jobs = serializers.IntegerField()
    completed_jobs = serializers.IntegerField()
    overdue_jobs = serializers.IntegerField()
    in_progress_jobs = serializers.IntegerField()
    recent_jobs_30_days = serializers.IntegerField()
    avg_completion_time_hours = serializers.FloatField(allow_null=True)
    completion_rate = serializers.FloatField()
    timestamp = serializers.DateTimeField()


class JobUpdateStatusSerializer(serializers.Serializer):
    """Serializer for updating job status."""
    
    status = serializers.ChoiceField(choices=Job.STATUS_CHOICES)
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_status(self, value):
        """Validate status change."""
        job = self.context['job']
        user = self.context['request'].user
        
        # Only assigned technicians can update job progress
        if value in ['in_progress', 'completed'] and job.assigned_to != user:
            if not user.is_admin:
                raise serializers.ValidationError(
                    "Only the assigned technician can update job progress."
                )
        
        # Validate completion
        if value == 'completed' and not job.can_be_completed():
            raise serializers.ValidationError(
                "Cannot complete job until all tasks are completed."
            )
        
        return value


class JobTaskUpdateStatusSerializer(serializers.Serializer):
    """Serializer for updating task status."""
    
    status = serializers.ChoiceField(choices=JobTask.STATUS_CHOICES)
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_status(self, value):
        """Validate status change."""
        task = self.context['task']
        user = self.context['request'].user
        
        # Only assigned technicians can update task progress
        if value in ['in_progress', 'completed'] and task.job.assigned_to != user:
            if not user.is_admin:
                raise serializers.ValidationError(
                    "Only the assigned technician can update task progress."
                )
        
        # Validate task can start
        if value == 'in_progress' and not task.can_start():
            raise serializers.ValidationError(
                "Cannot start task until previous tasks are completed."
            )
        
        return value
