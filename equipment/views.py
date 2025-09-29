from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Count
from django.utils import timezone
from .models import Equipment, EquipmentMaintenanceLog
from .serializers import (
    EquipmentSerializer, EquipmentListSerializer,
    EquipmentMaintenanceLogSerializer, EquipmentMaintenanceLogCreateSerializer,
    EquipmentStatsSerializer
)
from accounts.permissions import CanManageEquipment


class EquipmentListView(generics.ListCreateAPIView):
    """
    List all equipment or create new equipment.
    """
    
    permission_classes = [permissions.IsAuthenticated, CanManageEquipment]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EquipmentSerializer
        return EquipmentListSerializer
    
    def get_queryset(self):
        """Filter equipment based on search and filters."""
        queryset = Equipment.objects.all()
        
        # Search functionality
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(serial_number__icontains=search) |
                Q(model_number__icontains=search) |
                Q(manufacturer__icontains=search)
            )
        
        # Filter by type
        equipment_type = self.request.query_params.get('type', None)
        if equipment_type:
            queryset = queryset.filter(type=equipment_type)
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        # Filter available equipment
        available_only = self.request.query_params.get('available_only', None)
        if available_only and available_only.lower() == 'true':
            queryset = queryset.filter(status='available', is_active=True)
        
        return queryset.order_by('name', 'serial_number')


class EquipmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete equipment.
    """
    
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    permission_classes = [permissions.IsAuthenticated, CanManageEquipment]


class EquipmentMaintenanceLogListView(generics.ListCreateAPIView):
    """
    List maintenance logs or create new maintenance log.
    """
    
    queryset = EquipmentMaintenanceLog.objects.all()
    permission_classes = [permissions.IsAuthenticated, CanManageEquipment]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EquipmentMaintenanceLogCreateSerializer
        return EquipmentMaintenanceLogSerializer
    
    def get_queryset(self):
        """Filter maintenance logs."""
        queryset = EquipmentMaintenanceLog.objects.all()
        
        # Filter by equipment
        equipment_id = self.request.query_params.get('equipment', None)
        if equipment_id:
            queryset = queryset.filter(equipment_id=equipment_id)
        
        # Filter by maintenance type
        maintenance_type = self.request.query_params.get('maintenance_type', None)
        if maintenance_type:
            queryset = queryset.filter(maintenance_type=maintenance_type)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        
        if start_date:
            queryset = queryset.filter(maintenance_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(maintenance_date__lte=end_date)
        
        return queryset.order_by('-maintenance_date')


class EquipmentMaintenanceLogDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete maintenance log.
    """
    
    queryset = EquipmentMaintenanceLog.objects.all()
    serializer_class = EquipmentMaintenanceLogSerializer
    permission_classes = [permissions.IsAuthenticated, CanManageEquipment]


class EquipmentStatsView(APIView):
    """
    Get equipment statistics.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # Calculate various statistics
        total_equipment = Equipment.objects.filter(is_active=True).count()
        available_equipment = Equipment.objects.filter(
            is_active=True, status='available'
        ).count()
        in_use_equipment = Equipment.objects.filter(
            is_active=True, status='in_use'
        ).count()
        maintenance_equipment = Equipment.objects.filter(
            is_active=True, status='maintenance'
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
        
        # Calculate utilization rate
        utilization_rate = (in_use_equipment / total_equipment * 100) if total_equipment > 0 else 0
        
        stats = {
            'total_equipment': total_equipment,
            'available_equipment': available_equipment,
            'in_use_equipment': in_use_equipment,
            'maintenance_equipment': maintenance_equipment,
            'equipment_needing_maintenance': equipment_needing_maintenance,
            'equipment_by_type': list(equipment_by_type),
            'utilization_rate': round(utilization_rate, 2),
            'timestamp': timezone.now().isoformat()
        }
        
        serializer = EquipmentStatsSerializer(stats)
        return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, CanManageEquipment])
def mark_equipment_in_use(request, equipment_id):
    """
    Mark equipment as in use.
    """
    try:
        equipment = Equipment.objects.get(id=equipment_id)
        
        if not equipment.can_be_assigned():
            return Response(
                {'error': 'Equipment cannot be assigned (not available or needs maintenance).'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        equipment.mark_in_use()
        
        return Response(
            {'message': f'Equipment {equipment.name} marked as in use.'},
            status=status.HTTP_200_OK
        )
        
    except Equipment.DoesNotExist:
        return Response(
            {'error': 'Equipment not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, CanManageEquipment])
def mark_equipment_available(request, equipment_id):
    """
    Mark equipment as available.
    """
    try:
        equipment = Equipment.objects.get(id=equipment_id)
        equipment.mark_available()
        
        return Response(
            {'message': f'Equipment {equipment.name} marked as available.'},
            status=status.HTTP_200_OK
        )
        
    except Equipment.DoesNotExist:
        return Response(
            {'error': 'Equipment not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, CanManageEquipment])
def mark_equipment_maintenance(request, equipment_id):
    """
    Mark equipment as under maintenance.
    """
    try:
        equipment = Equipment.objects.get(id=equipment_id)
        equipment.mark_maintenance()
        
        return Response(
            {'message': f'Equipment {equipment.name} marked as under maintenance.'},
            status=status.HTTP_200_OK
        )
        
    except Equipment.DoesNotExist:
        return Response(
            {'error': 'Equipment not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def equipment_needing_maintenance(request):
    """
    Get list of equipment that needs maintenance.
    """
    today = timezone.now().date()
    equipment = Equipment.objects.filter(
        next_maintenance_date__lte=today,
        is_active=True
    ).order_by('next_maintenance_date')
    
    serializer = EquipmentListSerializer(equipment, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def available_equipment(request):
    """
    Get list of available equipment.
    """
    equipment = Equipment.objects.filter(
        status='available',
        is_active=True
    ).order_by('name')
    
    serializer = EquipmentListSerializer(equipment, many=True)
    return Response(serializer.data)
