from django.contrib import admin
from .models import Job, JobTask, JobComment


class JobTaskInline(admin.TabularInline):
    """Inline admin for JobTask."""
    model = JobTask
    extra = 0
    fields = ('title', 'order', 'status', 'estimated_duration', 'started_at', 'completed_at')
    readonly_fields = ('started_at', 'completed_at')


class JobCommentInline(admin.TabularInline):
    """Inline admin for JobComment."""
    model = JobComment
    extra = 0
    fields = ('author', 'content', 'is_internal', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """Admin configuration for Job model."""
    
    list_display = ('title', 'client_name', 'status', 'priority', 'assigned_to', 'scheduled_date', 'overdue', 'created_at')
    list_filter = ('status', 'priority', 'overdue', 'created_at', 'scheduled_date')
    search_fields = ('title', 'client_name', 'description')
    readonly_fields = ('created_at', 'updated_at', 'actual_start_date', 'actual_end_date', 'overdue')
    
    fieldsets = (
        ('Job Information', {
            'fields': ('title', 'description', 'client_name', 'client_contact', 'client_address')
        }),
        ('Assignment & Scheduling', {
            'fields': ('created_by', 'assigned_to', 'status', 'priority', 'scheduled_date', 'estimated_duration')
        }),
        ('Progress Tracking', {
            'fields': ('actual_start_date', 'actual_end_date', 'overdue')
        }),
        ('Additional Info', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [JobTaskInline, JobCommentInline]


@admin.register(JobTask)
class JobTaskAdmin(admin.ModelAdmin):
    """Admin configuration for JobTask model."""
    
    list_display = ('title', 'job', 'order', 'status', 'started_at', 'completed_at')
    list_filter = ('status', 'job__status', 'created_at')
    search_fields = ('title', 'description', 'job__title', 'job__client_name')
    readonly_fields = ('created_at', 'updated_at', 'started_at', 'completed_at', 'actual_duration')
    
    fieldsets = (
        ('Task Information', {
            'fields': ('job', 'title', 'description', 'order')
        }),
        ('Status & Timing', {
            'fields': ('status', 'estimated_duration', 'actual_duration', 'started_at', 'completed_at')
        }),
        ('Equipment & Notes', {
            'fields': ('required_equipment', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(JobComment)
class JobCommentAdmin(admin.ModelAdmin):
    """Admin configuration for JobComment model."""
    
    list_display = ('author', 'job', 'task', 'is_internal', 'created_at')
    list_filter = ('is_internal', 'created_at')
    search_fields = ('content', 'author__username', 'job__title', 'task__title')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Comment Information', {
            'fields': ('author', 'job', 'task', 'content', 'is_internal')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
