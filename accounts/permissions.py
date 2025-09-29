from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow admins to edit objects.
    """
    
    def has_permission(self, request, view):
        # Read permissions are allowed for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        
        # Write permissions are only allowed for admins
        return request.user.is_authenticated and request.user.is_admin


class IsAdminOrOwner(permissions.BasePermission):
    """
    Custom permission to only allow admins or the owner to access objects.
    """
    
    def has_object_permission(self, request, view, obj):
        # Admins can access everything
        if request.user.is_admin:
            return True
        
        # Users can only access their own objects
        return obj == request.user


class IsAdminOrSalesAgent(permissions.BasePermission):
    """
    Custom permission to only allow admins and sales agents to create jobs.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Admins and sales agents can create jobs
        if request.method == 'POST':
            return request.user.is_admin or request.user.is_sales_agent
        
        # All authenticated users can read
        return True


class IsAssignedTechnicianOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow assigned technicians or admins to update job progress.
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Admins can do everything
        if request.user.is_admin:
            return True
        
        # Only assigned technicians can update job progress
        if hasattr(obj, 'assigned_to'):
            return obj.assigned_to == request.user
        
        # For job tasks, check the parent job's assigned technician
        if hasattr(obj, 'job'):
            return obj.job.assigned_to == request.user
        
        return False


class CanCreateUsers(permissions.BasePermission):
    """
    Custom permission to only allow admins to create users.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Only admins can create users
        if request.method == 'POST':
            return request.user.is_admin
        
        # All authenticated users can read
        return True


class CanManageEquipment(permissions.BasePermission):
    """
    Custom permission for equipment management.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Admins and technicians can manage equipment
        return request.user.is_admin or request.user.is_technician
