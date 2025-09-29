from django.urls import path
from . import views

app_name = 'equipment'

urlpatterns = [
    # Equipment endpoints
    path('', views.EquipmentListView.as_view(), name='equipment-list'),
    path('<int:pk>/', views.EquipmentDetailView.as_view(), name='equipment-detail'),
    path('stats/', views.EquipmentStatsView.as_view(), name='equipment-stats'),
    path('available/', views.available_equipment, name='available-equipment'),
    path('needing-maintenance/', views.equipment_needing_maintenance, name='equipment-needing-maintenance'),
    
    # Equipment status management
    path('<int:equipment_id>/mark-in-use/', views.mark_equipment_in_use, name='mark-equipment-in-use'),
    path('<int:equipment_id>/mark-available/', views.mark_equipment_available, name='mark-equipment-available'),
    path('<int:equipment_id>/mark-maintenance/', views.mark_equipment_maintenance, name='mark-equipment-maintenance'),
    
    # Maintenance log endpoints
    path('maintenance-logs/', views.EquipmentMaintenanceLogListView.as_view(), name='maintenance-log-list'),
    path('maintenance-logs/<int:pk>/', views.EquipmentMaintenanceLogDetailView.as_view(), name='maintenance-log-detail'),
]
