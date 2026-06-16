from rest_framework.permissions import BasePermission

class IsAdminUser(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'ADMIN'

class IsOperatorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['OPERATOR', 'ADMIN']

class IsCustomerUser(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'CUSTOMER'

class IsOwnerOrStaff(BasePermission):
  def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

  def has_object_permission(self, request, view, obj):
        if request.user.role in ['ADMIN', 'OPERATOR']:
            return True
            
       
        if hasattr(obj, 'customer'):
            return obj.customer == request.user
            
        return False