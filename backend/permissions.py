"""
Custom permissions for role-based access control in payroll management system.

This module defines permission classes that restrict access based on user roles:
- Admin: Can manage company profile and bank details
- HR: Can manage employees and payroll for their department
- Director: Can approve payroll and view all departments
"""

from rest_framework import permissions
from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """
    Permission class for Admin users only.
    
    Admin users can:
    - Manage company profile
    - Update bank details
    - View system analytics
    """
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'admin'
        )


class IsHRUser(BasePermission):
    """
    Permission class for HR users only.
    
    HR users can:
    - Manage employees in their department
    - Prepare and submit payroll
    - Generate payslips
    - Set payroll rules for their department
    """
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'hr'
        )


class IsDirectorUser(BasePermission):
    """
    Permission class for Director users only.
    
    Director users can:
    - Review and approve payroll submissions
    - View all department payrolls
    - Download payslips
    - View company-wide analytics
    """
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'director'
        )


class IsHROrDirector(BasePermission):
    """
    Permission class for HR or Director users.
    
    Used for endpoints that both HR and Director should access
    like viewing employee information or payroll data.
    """
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['hr', 'director']
        )


class IsSameDepartmentHR(BasePermission):
    """
    Permission class to ensure HR users can only manage their department.
    
    HR users should only access employees and payroll data
    from their assigned department.
    """
    
    def has_permission(self, request, view):
        # First check if user is HR
        if not (request.user and request.user.is_authenticated and request.user.role == 'hr'):
            return False
        return True
    
    def has_object_permission(self, request, view, obj):
        """
        Object-level permission to check department access.
        
        Args:
            obj: The object being accessed (Employee, Payroll, etc.)
        """
        # If user is not HR, deny access
        if request.user.role != 'hr':
            return False
        
        # Check if object has department attribute
        if hasattr(obj, 'department'):
            return obj.department == request.user.department
        
        # For Payroll objects, check through employee
        if hasattr(obj, 'employee') and hasattr(obj.employee, 'department'):
            return obj.employee.department == request.user.department
        
        # Default deny
        return False


class CanManageCompany(BasePermission):
    """
    Permission for managing company profile and bank details.
    Only Admin users can modify company information.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            # Allow read access to authenticated users
            return request.user and request.user.is_authenticated
        else:
            # Allow write access only to Admin users
            return (
                request.user and 
                request.user.is_authenticated and 
                request.user.role == 'admin'
            )


class CanManageEmployees(BasePermission):
    """
    Permission for managing employee records.
    HR users can manage employees in their department.
    Directors can view all employees but not modify.
    """
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        if request.method in permissions.SAFE_METHODS:
            # Allow read access to HR and Director
            return request.user.role in ['hr', 'director']
        else:
            # Allow write access only to HR
            return request.user.role == 'hr'


class CanManagePayroll(BasePermission):
    """
    Permission for managing payroll operations.
    HR users can prepare payroll for their department.
    Directors can approve/reject payroll for all departments.
    """
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        # Both HR and Director can access payroll endpoints
        return request.user.role in ['hr', 'director']
    
    def has_object_permission(self, request, view, obj):
        """Check object-level permissions for payroll"""
        
        # Directors can access all payroll records
        if request.user.role == 'director':
            return True
        
        # HR users can only access their department's payroll
        if request.user.role == 'hr':
            if hasattr(obj, 'employee') and hasattr(obj.employee, 'department'):
                return obj.employee.department == request.user.department
        
        return False


class CanApprovePayroll(BasePermission):
    """
    Permission for approving payroll submissions.
    Only Directors can approve payroll.
    """
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'director'
        )


def get_user_permissions(user):
    """
    Helper function to get all permissions for a user based on their role.
    
    Args:
        user: User instance
        
    Returns:
        dict: Dictionary of permissions with boolean values
    """
    if not user or not user.is_authenticated:
        return {
            'can_manage_company': False,
            'can_manage_employees': False,
            'can_manage_payroll': False,
            'can_approve_payroll': False,
            'can_view_analytics': False,
        }
    
    permissions = {
        'can_manage_company': user.role == 'admin',
        'can_manage_employees': user.role == 'hr',
        'can_manage_payroll': user.role in ['hr', 'director'],
        'can_approve_payroll': user.role == 'director',
        'can_view_analytics': user.role in ['admin', 'director'],
    }
    
    return permissions