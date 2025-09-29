from django.contrib import admin
from .models import Equipment, EquipmentMaintenanceLog


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    """Admin configuration for Equipment model."""
    
    list_display = ('name', 'serial_number', 'type', 'status', 'is_active', 'location', 'created_at')
    list_filter = ('type', 'status', 'is_active', 'created_at')
    search_fields = ('name', 'serial_number', 'model_number', 'manufacturer')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'type', 'serial_number', 'model_number', 'manufacturer', 'description')
        }),
        ('Status & Location', {
            'fields': ('status', 'is_active', 'location')
        }),
        ('Purchase & Warranty', {
            'fields': ('purchase_date', 'warranty_expiry')
        }),
        ('Maintenance', {
            'fields': ('last_maintenance_date', 'next_maintenance_date')
        }),
        ('Additional Info', {
            'fields': ('notes', 'created_by')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(EquipmentMaintenanceLog)
class EquipmentMaintenanceLogAdmin(admin.ModelAdmin):
    """Admin configuration for EquipmentMaintenanceLog model."""
    
    list_display = ('equipment', 'maintenance_date', 'maintenance_type', 'performed_by', 'cost')
    list_filter = ('maintenance_type', 'maintenance_date', 'equipment__type')
    search_fields = ('equipment__name', 'equipment__serial_number', 'description')
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Maintenance Details', {
            'fields': ('equipment', 'maintenance_date', 'maintenance_type', 'description')
        }),
        ('Performance & Cost', {
            'fields': ('performed_by', 'cost', 'next_maintenance_date')
        }),
        ('Additional Info', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
