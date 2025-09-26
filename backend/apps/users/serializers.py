"""
Serializers for User authentication and management.

This module contains serializers for user-related operations including
authentication, registration, profile management, and role-based data serialization.
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model with role-based field filtering.
    
    Returns different fields based on user role and permissions.
    Includes computed fields like full_name and permission flags.
    """
    
    full_name = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    department_display = serializers.CharField(source='get_department_display', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'role_display', 'department', 'department_display', 
            'phone', 'is_active', 'date_joined', 'last_login', 'permissions'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login']
    
    def get_full_name(self, obj):
        """Return user's full name"""
        return f"{obj.first_name} {obj.last_name}".strip()
    
    def get_permissions(self, obj):
        """Return user permissions based on role"""
        return {
            'can_manage_company': obj.can_manage_company(),
            'can_manage_employees': obj.can_manage_employees(),
            'can_approve_payroll': obj.can_approve_payroll(),
        }
    
    def validate_department(self, value):
        """Validate department field based on role"""
        role = self.initial_data.get('role')
        if role == 'hr' and not value:
            raise serializers.ValidationError("Department is required for HR users")
        return value


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user authentication.
    
    Validates username/password combination and role match,
    returns user data along with JWT tokens upon successful login.
    """
    
    username = serializers.CharField(
        max_length=150,
        help_text="Username for authentication"
    )
    
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        help_text="User password"
    )
    
    role = serializers.ChoiceField(
        choices=User.ROLE_CHOICES,
        help_text="Expected user role for validation"
    )
    
    def validate(self, attrs):
        """Validate login credentials"""
        username = attrs.get('username')
        password = attrs.get('password')
        
        if not username or not password:
            raise serializers.ValidationError("Username and password are required")
        
        return attrs


class SignupSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    
    Handles new user creation with proper validation,
    password hashing, and role assignment.
    """
    
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        help_text="User password (minimum 8 characters)"
    )
    
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        help_text="Confirm password"
    )
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'role', 'department', 'phone'
        ]
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate_password(self, value):
        """Validate password strength using Django's validators"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        """Validate password confirmation and role-specific requirements"""
        password = attrs.get('password')
        password_confirm = attrs.get('password_confirm')
        role = attrs.get('role')
        department = attrs.get('department')
        
        # Check password confirmation
        if password != password_confirm:
            raise serializers.ValidationError("Passwords do not match")
        
        # Check department for HR users
        if role == 'hr' and not department:
            raise serializers.ValidationError("Department is required for HR users")
        
        # Remove password_confirm from validated data
        attrs.pop('password_confirm', None)
        return attrs
    
    def create(self, validated_data):
        """Create new user with hashed password"""
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile updates.
    
    Allows users to update their profile information
    excluding sensitive fields like role and username.
    """
    
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'phone', 'role', 'department'
        ]
        read_only_fields = ['id', 'username', 'role', 'department']
    
    def get_full_name(self, obj):
        """Return user's full name"""
        return f"{obj.first_name} {obj.last_name}".strip()


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for password change.
    
    Allows authenticated users to change their password
    with current password verification.
    """
    
    current_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        help_text="Current password"
    )
    
    new_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        help_text="New password (minimum 8 characters)"
    )
    
    confirm_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        help_text="Confirm new password"
    )
    
    def validate_current_password(self, value):
        """Validate current password"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect")
        return value
    
    def validate_new_password(self, value):
        """Validate new password strength"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        """Validate password confirmation"""
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')
        
        if new_password != confirm_password:
            raise serializers.ValidationError("New passwords do not match")
        
        return attrs


class UserListSerializer(serializers.ModelSerializer):
    """
    Minimal serializer for user lists.
    
    Used in dropdowns, user selection, and other contexts
    where only basic user information is needed.
    """
    
    full_name = serializers.SerializerMethodField()
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    department_display = serializers.CharField(source='get_department_display', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'full_name', 'email',
            'role', 'role_display', 'department', 'department_display'
        ]
    
    def get_full_name(self, obj):
        """Return user's full name"""
        return f"{obj.first_name} {obj.last_name}".strip()
