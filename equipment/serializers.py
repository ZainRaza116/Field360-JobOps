from rest_framework import serializers
from .models import Equipment, EquipmentMaintenanceLog


class EquipmentSerializer(serializers.ModelSerializer):
    """Serializer for Equipment model."""
    
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_available = serializers.BooleanField(read_only=True)
    needs_maintenance = serializers.BooleanField(read_only=True)
    can_be_assigned = serializers.BooleanField(read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = Equipment
        fields = [
            'id', 'name', 'type', 'type_display', 'serial_number', 'model_number',
            'manufacturer', 'description', 'status', 'status_display', 'is_active',
            'purchase_date', 'warranty_expiry', 'last_maintenance_date',
            'next_maintenance_date', 'location', 'notes', 'created_at', 'updated_at',
            'created_by', 'created_by_name', 'is_available', 'needs_maintenance',
            'can_be_assigned'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']
    
    def create(self, validated_data):
        """Create new equipment."""
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class EquipmentListSerializer(serializers.ModelSerializer):
    """Simplified serializer for equipment lists."""
    
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_available = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Equipment
        fields = [
            'id', 'name', 'type', 'type_display', 'serial_number',
            'status', 'status_display', 'is_active', 'location', 'is_available'
        ]


class EquipmentMaintenanceLogSerializer(serializers.ModelSerializer):
    """Serializer for EquipmentMaintenanceLog model."""
    
    maintenance_type_display = serializers.CharField(source='get_maintenance_type_display', read_only=True)
    equipment_name = serializers.CharField(source='equipment.name', read_only=True)
    performed_by_name = serializers.CharField(source='performed_by.get_full_name', read_only=True)
    
    class Meta:
        model = EquipmentMaintenanceLog
        fields = [
            'id', 'equipment', 'equipment_name', 'maintenance_date',
            'maintenance_type', 'maintenance_type_display', 'description',
            'performed_by', 'performed_by_name', 'cost', 'next_maintenance_date',
            'notes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def create(self, validated_data):
        """Create new maintenance log."""
        validated_data['performed_by'] = self.context['request'].user
        return super().create(validated_data)


class EquipmentMaintenanceLogCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating maintenance logs."""
    
    class Meta:
        model = EquipmentMaintenanceLog
        fields = [
            'equipment', 'maintenance_date', 'maintenance_type',
            'description', 'cost', 'next_maintenance_date', 'notes'
        ]
    
    def create(self, validated_data):
        """Create new maintenance log and update equipment."""
        validated_data['performed_by'] = self.context['request'].user
        maintenance_log = super().create(validated_data)
        
        # Update equipment's last maintenance date and next maintenance date
        equipment = maintenance_log.equipment
        equipment.last_maintenance_date = maintenance_log.maintenance_date
        if maintenance_log.next_maintenance_date:
            equipment.next_maintenance_date = maintenance_log.next_maintenance_date
        equipment.mark_available()  # Mark as available after maintenance
        equipment.save()
        
        return maintenance_log


class EquipmentStatsSerializer(serializers.Serializer):
    """Serializer for equipment statistics."""
    
    total_equipment = serializers.IntegerField()
    available_equipment = serializers.IntegerField()
    in_use_equipment = serializers.IntegerField()
    maintenance_equipment = serializers.IntegerField()
    equipment_needing_maintenance = serializers.IntegerField()
    utilization_rate = serializers.FloatField()
    equipment_by_type = serializers.ListField()
    timestamp = serializers.DateTimeField()
