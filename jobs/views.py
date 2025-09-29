from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Count, Prefetch
from django.utils import timezone
from datetime import datetime, timedelta
from collections import defaultdict
from .models import Job, JobTask, JobComment
from .serializers import (
    JobSerializer, JobCreateSerializer, JobListSerializer,
    JobTaskSerializer, JobTaskCreateSerializer,
    JobCommentSerializer, TechnicianDashboardSerializer,
    JobStatsSerializer, JobUpdateStatusSerializer,
    JobTaskUpdateStatusSerializer
)
from accounts.permissions import IsAdminOrSalesAgent, IsAssignedTechnicianOrAdmin


class JobListView(generics.ListCreateAPIView):
    """
    List all jobs or create a new job.
    Only admins and sales agents can create jobs.
    """
    
    permission_classes = [permissions.IsAuthenticated, IsAdminOrSalesAgent]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return JobCreateSerializer
        return JobListSerializer
    
    def get_queryset(self):
        """Filter jobs based on search and filters."""
        queryset = Job.objects.select_related(
            'created_by', 'assigned_to'
        ).prefetch_related('tasks')
        
        # Search functionality
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(client_name__icontains=search) |
                Q(description__icontains=search)
            )
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by priority
        priority = self.request.query_params.get('priority', None)
        if priority:
            queryset = queryset.filter(priority=priority)
        
        # Filter by assigned technician
        assigned_to = self.request.query_params.get('assigned_to', None)
        if assigned_to:
            queryset = queryset.filter(assigned_to_id=assigned_to)
        
        # Filter by overdue status
        overdue = self.request.query_params.get('overdue', None)
        if overdue is not None:
            queryset = queryset.filter(overdue=overdue.lower() == 'true')
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        
        if start_date:
            queryset = queryset.filter(scheduled_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(scheduled_date__lte=end_date)
        
        # Filter by technician's assigned jobs
        if self.request.user.is_technician and not self.request.user.is_admin:
            queryset = queryset.filter(assigned_to=self.request.user)
        
        return queryset.order_by('-created_at')


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a job.
    """
    
    queryset = Job.objects.select_related(
        'created_by', 'assigned_to'
    ).prefetch_related('tasks', 'comments')
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated, IsAssignedTechnicianOrAdmin]


class JobTaskListView(generics.ListCreateAPIView):
    """
    List all job tasks or create a new task.
    """
    
    permission_classes = [permissions.IsAuthenticated, IsAssignedTechnicianOrAdmin]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return JobTaskCreateSerializer
        return JobTaskSerializer
    
    def get_queryset(self):
        """Filter tasks based on job and other criteria."""
        queryset = JobTask.objects.select_related(
            'job', 'job__assigned_to'
        ).prefetch_related('required_equipment')
        
        # Filter by job
        job_id = self.request.query_params.get('job', None)
        if job_id:
            queryset = queryset.filter(job_id=job_id)
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by technician's assigned tasks
        if self.request.user.is_technician and not self.request.user.is_admin:
            queryset = queryset.filter(job__assigned_to=self.request.user)
        
        return queryset.order_by('job', 'order')


class JobTaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a job task.
    """
    
    queryset = JobTask.objects.select_related(
        'job', 'job__assigned_to'
    ).prefetch_related('required_equipment', 'comments')
    serializer_class = JobTaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsAssignedTechnicianOrAdmin]


class JobCommentListView(generics.ListCreateAPIView):
    """
    List job comments or create a new comment.
    """
    
    queryset = JobComment.objects.select_related('author', 'job', 'task')
    serializer_class = JobCommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter comments by job or task."""
        queryset = JobComment.objects.select_related('author', 'job', 'task')
        
        job_id = self.request.query_params.get('job', None)
        task_id = self.request.query_params.get('task', None)
        
        if job_id:
            queryset = queryset.filter(job_id=job_id)
        if task_id:
            queryset = queryset.filter(task_id=task_id)
        
        return queryset.order_by('-created_at')


class JobCommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a job comment.
    """
    
    queryset = JobComment.objects.select_related('author', 'job', 'task')
    serializer_class = JobCommentSerializer
    permission_classes = [permissions.IsAuthenticated]


class JobStatsView(APIView):
    """
    Get job statistics and metrics.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get job statistics."""
        # Only admins can view job statistics
        if not request.user.is_admin:
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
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
        
        # Calculate completion rate
        completion_rate = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0
        
        stats = {
            'total_jobs': total_jobs,
            'completed_jobs': completed_jobs,
            'overdue_jobs': overdue_jobs,
            'in_progress_jobs': in_progress_jobs,
            'recent_jobs_30_days': recent_jobs,
            'avg_completion_time_hours': avg_completion_time,
            'completion_rate': round(completion_rate, 2),
            'timestamp': timezone.now().isoformat()
        }
        
        serializer = JobStatsSerializer(stats)
        return Response(serializer.data)


class TechnicianDashboardView(APIView):
    """
    Technician dashboard with daily task grouping.
    Returns upcoming and in-progress tasks grouped by day.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get technician dashboard data."""
        user = request.user
        
        # Only technicians can access this endpoint
        if not user.is_technician and not user.is_admin:
            return Response(
                {'error': 'Access denied. Only technicians can view this dashboard.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get date range (default: next 7 days)
        days_ahead = int(request.query_params.get('days', 7))
        start_date = timezone.now().date()
        end_date = start_date + timedelta(days=days_ahead)
        
        # Get tasks for the technician
        if user.is_admin:
            # Admins can see all tasks
            tasks = JobTask.objects.filter(
                job__scheduled_date__date__range=[start_date, end_date],
                status__in=['pending', 'in_progress']
            ).select_related('job', 'job__assigned_to').prefetch_related('required_equipment')
        else:
            # Technicians see only their assigned tasks
            tasks = JobTask.objects.filter(
                job__assigned_to=user,
                job__scheduled_date__date__range=[start_date, end_date],
                status__in=['pending', 'in_progress']
            ).select_related('job', 'job__assigned_to').prefetch_related('required_equipment')
        
        # Group tasks by date
        tasks_by_date = defaultdict(list)
        
        for task in tasks:
            task_date = task.job.scheduled_date.date()
            tasks_by_date[task_date].append(task)
        
        # Create dashboard data
        dashboard_data = []
        
        for date in sorted(tasks_by_date.keys()):
            date_tasks = tasks_by_date[date]
            
            # Calculate statistics for this date
            job_count = len(set(task.job.id for task in date_tasks))
            completed_count = len([task for task in date_tasks if task.status == 'completed'])
            overdue_count = len([task for task in date_tasks if task.is_overdue])
            
            serializer = TechnicianDashboardSerializer({
                'date': date,
                'tasks': date_tasks,
                'job_count': job_count,
                'completed_count': completed_count,
                'overdue_count': overdue_count
            })
            
            dashboard_data.append(serializer.data)
        
        return Response({
            'dashboard_data': dashboard_data,
            'total_tasks': len(tasks),
            'date_range': {
                'start_date': start_date,
                'end_date': end_date,
                'days': days_ahead
            },
            'technician': {
                'id': user.id,
                'name': user.get_full_name(),
                'role': user.get_role_display()
            }
        })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def overdue_jobs(request):
    """
    Get list of overdue jobs.
    """
    overdue_jobs = Job.objects.filter(
        overdue=True,
        status__in=['pending', 'in_progress', 'on_hold']
    ).select_related('created_by', 'assigned_to')
    
    serializer = JobListSerializer(overdue_jobs, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_jobs(request):
    """
    Get jobs assigned to the current user.
    """
    user = request.user
    
    if user.is_technician:
        jobs = Job.objects.filter(assigned_to=user).select_related(
            'created_by', 'assigned_to'
        ).prefetch_related('tasks')
    else:
        # For non-technicians, return jobs they created
        jobs = Job.objects.filter(created_by=user).select_related(
            'created_by', 'assigned_to'
        ).prefetch_related('tasks')
    
    serializer = JobListSerializer(jobs, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, IsAssignedTechnicianOrAdmin])
def update_job_status(request, job_id):
    """
    Update job status.
    Only assigned technicians can update job progress.
    """
    try:
        job = Job.objects.get(id=job_id)
        
        # Check if user can update this job
        if not request.user.is_admin and job.assigned_to != request.user:
            return Response(
                {'error': 'You can only update jobs assigned to you.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = JobUpdateStatusSerializer(
            data=request.data,
            context={'request': request, 'job': job}
        )
        
        if serializer.is_valid():
            job.status = serializer.validated_data['status']
            
            # Update notes if provided
            if 'notes' in serializer.validated_data:
                job.notes = serializer.validated_data['notes']
            
            # Set actual start date if starting job
            if job.status == 'in_progress' and not job.actual_start_date:
                job.actual_start_date = timezone.now()
            
            # Set actual end date if completing job
            if job.status == 'completed':
                job.actual_end_date = timezone.now()
                job.overdue = False
            
            job.save()
            
            return Response(
                {'message': f'Job status updated to {job.get_status_display()}.'},
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    except Job.DoesNotExist:
        return Response(
            {'error': 'Job not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, IsAssignedTechnicianOrAdmin])
def update_task_status(request, task_id):
    """
    Update task status.
    Only assigned technicians can update task progress.
    """
    try:
        task = JobTask.objects.get(id=task_id)
        
        # Check if user can update this task
        if not request.user.is_admin and task.job.assigned_to != request.user:
            return Response(
                {'error': 'You can only update tasks assigned to you.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = JobTaskUpdateStatusSerializer(
            data=request.data,
            context={'request': request, 'task': task}
        )
        
        if serializer.is_valid():
            task.status = serializer.validated_data['status']
            
            # Update notes if provided
            if 'notes' in serializer.validated_data:
                task.notes = serializer.validated_data['notes']
            
            # Handle status-specific logic
            if task.status == 'in_progress':
                task.start_task()
            elif task.status == 'completed':
                task.complete_task()
            
            return Response(
                {'message': f'Task status updated to {task.get_status_display()}.'},
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    except JobTask.DoesNotExist:
        return Response(
            {'error': 'Task not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
