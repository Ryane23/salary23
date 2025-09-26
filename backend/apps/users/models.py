from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator

class User(AbstractUser):
    """
    Custom user model for payroll management system.
    
    Roles:
    - Admin: Manages company profile and bank details only
    - HR: Manages employees and payroll operations per department
    - Director: Validates and approves payroll, oversees operations
    """
    
    # Role choices with clear responsibilities
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('hr', 'HR Manager'),
        ('director', 'Director'),
    ]
    
    # Department choices for HR users
    DEPARTMENT_CHOICES = [
        ('engineering', 'Engineering'),
        ('marketing', 'Marketing'),
        ('sales', 'Sales'),
        ('finance', 'Finance'),
        ('human_resources', 'Human Resources'),
        ('operations', 'Operations'),
    ]
    
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='hr',
        help_text="User role determines access permissions"
    )
    
    department = models.CharField(
        max_length=50, 
        choices=DEPARTMENT_CHOICES,
        blank=True, 
        null=True,
        help_text="Required for HR users to manage specific department employees"
    )
    
    phone = models.CharField(
        max_length=15,
        validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be valid")],
        blank=True,
        null=True
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        ordering = ['date_joined']
        
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def can_manage_employees(self):
        """Check if user can manage employee records"""
        return self.role == 'hr'
    
    def can_manage_company(self):
        """Check if user can manage company profile"""
        return self.role == 'admin'
    
    def can_approve_payroll(self):
        """Check if user can approve payroll"""
        return self.role == 'director'
