from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    # Job endpoints
    path('', views.JobListView.as_view(), name='job-list'),
    path('<int:pk>/', views.JobDetailView.as_view(), name='job-detail'),
    path('my-jobs/', views.my_jobs, name='my-jobs'),
    path('overdue/', views.overdue_jobs, name='overdue-jobs'),
    
    # Job status management
    path('<int:job_id>/update-status/', views.update_job_status, name='update-job-status'),
    
    # Task endpoints
    path('tasks/', views.JobTaskListView.as_view(), name='task-list'),
    path('tasks/<int:pk>/', views.JobTaskDetailView.as_view(), name='task-detail'),
    path('tasks/<int:task_id>/update-status/', views.update_task_status, name='update-task-status'),
    
    # Comment endpoints
    path('comments/', views.JobCommentListView.as_view(), name='comment-list'),
    path('comments/<int:pk>/', views.JobCommentDetailView.as_view(), name='comment-detail'),
    
    # Dashboard and statistics
    path('technician-dashboard/', views.TechnicianDashboardView.as_view(), name='technician-dashboard'),
    path('stats/', views.JobStatsView.as_view(), name='job-stats'),
]
