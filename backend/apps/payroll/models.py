from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator, MinValueValidator
from decimal import Decimal
from datetime import datetime

class Employee(models.Model):
    """
    Employee model for storing employee records.
    
    HR users can perform full CRUD operations on employees.
    Each employee belongs to a department and has salary components.
    """
    
    # Department choices matching User model
    DEPARTMENT_CHOICES = [
        ('engineering', 'Engineering'),
        ('marketing', 'Marketing'),
        ('sales', 'Sales'),
        ('finance', 'Finance'),
        ('human_resources', 'Human Resources'),
        ('operations', 'Operations'),
    ]
    
    EMPLOYMENT_STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('terminated', 'Terminated'),
    ]
    
    # Personal Information
    employee_id = models.CharField(
        max_length=20,
        unique=True,
        help_text="Unique employee identifier"
    )
    
    first_name = models.CharField(
        max_length=50,
        help_text="Employee first name"
    )
    
    last_name = models.CharField(
        max_length=50,
        help_text="Employee last name"
    )
    
    email = models.EmailField(
        unique=True,
        help_text="Employee email address"
    )
    
    phone = models.CharField(
        max_length=15,
        validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be valid")],
        blank=True,
        null=True
    )
    
    # Employment Information
    department = models.CharField(
        max_length=50,
        choices=DEPARTMENT_CHOICES,
        help_text="Employee department"
    )
    
    position = models.CharField(
        max_length=100,
        help_text="Job position/title"
    )
    
    hire_date = models.DateField(
        help_text="Employee hire date"
    )
    
    employment_status = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_STATUS_CHOICES,
        default='active'
    )
    
    # Salary Information
    base_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Monthly base salary"
    )
    
    # Bank Details
    bank_name = models.CharField(
        max_length=100,
        help_text="Employee bank name"
    )
    
    account_number = models.CharField(
        max_length=30,
        help_text="Employee bank account number"
    )
    
    routing_number = models.CharField(
        max_length=20,
        help_text="Bank routing number"
    )
    
    account_holder_name = models.CharField(
        max_length=200,
        help_text="Account holder name"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'employees'
        ordering = ['last_name', 'first_name']
        
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.employee_id})"
    
    @property
    def full_name(self):
        """Return employee's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def is_active(self):
        """Check if employee is active"""
        return self.employment_status == 'active'


class PayrollRules(models.Model):
    """
    Payroll rules and settings per department.
    
    HR users can set rules for their department including
    absence penalties, performance bonuses, and other deductions.
    """
    
    department = models.CharField(
        max_length=50,
        choices=Employee.DEPARTMENT_CHOICES,
        unique=True,
        help_text="Department these rules apply to"
    )
    
    absence_penalty_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Percentage deducted per absence day"
    )
    
    performance_bonus_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Performance bonus percentage"
    )
    
    overtime_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('1.50'),
        validators=[MinValueValidator(Decimal('1.00'))],
        help_text="Overtime hourly rate multiplier"
    )
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_payroll_rules'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payroll_rules'
        verbose_name = 'Payroll Rules'
        verbose_name_plural = 'Payroll Rules'
        
    def __str__(self):
        return f"Payroll Rules - {self.get_department_display()}"


class Payroll(models.Model):
    """
    Payroll model for monthly salary calculations.
    
    Tracks salary calculations per employee per month with
    status tracking from preparation to payment.
    """
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted to Director'),
        ('approved', 'Approved by Director'),
        ('rejected', 'Rejected by Director'),
        ('paid', 'Paid'),
    ]
    
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='payrolls'
    )
    
    # Payroll Period
    month = models.IntegerField(
        help_text="Payroll month (1-12)"
    )
    
    year = models.IntegerField(
        help_text="Payroll year"
    )
    
    # Salary Components
    base_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Base salary for the period"
    )
    
    bonuses = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Total bonuses for the period"
    )
    
    deductions = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Total deductions for the period"
    )
    
    overtime_hours = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Overtime hours worked"
    )
    
    overtime_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Overtime payment amount"
    )
    
    # Calculated Fields
    gross_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Gross salary before deductions"
    )
    
    net_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Net salary after deductions"
    )
    
    # Status and Workflow
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    
    # Processing Information
    prepared_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='prepared_payrolls',
        help_text="HR user who prepared this payroll"
    )
    
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_payrolls',
        help_text="Director who approved this payroll"
    )
    
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When payroll was approved"
    )
    
    rejection_reason = models.TextField(
        blank=True,
        null=True,
        help_text="Reason for rejection by director"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payrolls'
        unique_together = ['employee', 'month', 'year']
        ordering = ['-year', '-month', 'employee__last_name']
        
    def __str__(self):
        return f"{self.employee.full_name} - {self.month}/{self.year}"
    
    def calculate_gross_salary(self):
        """Calculate gross salary including bonuses and overtime"""
        return self.base_salary + self.bonuses + self.overtime_amount
    
    def calculate_net_salary(self):
        """Calculate net salary after deductions"""
        return self.calculate_gross_salary() - self.deductions
    
    def save(self, *args, **kwargs):
        """Auto-calculate gross and net salary before saving"""
        self.gross_salary = self.calculate_gross_salary()
        self.net_salary = self.calculate_net_salary()
        super().save(*args, **kwargs)


class Payslip(models.Model):
    """
    Payslip model for storing generated payslip PDFs.
    
    Contains PDF payslip for each payroll record with
    detailed salary breakdown and company information.
    """
    
    payroll = models.OneToOneField(
        Payroll,
        on_delete=models.CASCADE,
        related_name='payslip'
    )
    
    pdf_file = models.FileField(
        upload_to='payslips/%Y/%m/',
        help_text="Generated payslip PDF file"
    )
    
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        help_text="User who generated this payslip"
    )
    
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'payslips'
        ordering = ['-generated_at']
        
    def __str__(self):
        return f"Payslip - {self.payroll}"


class PayrollSubmission(models.Model):
    """
    Payroll submission model for tracking batch submissions to Director.
    
    Groups multiple payroll records submitted together for approval.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('processed', 'Payment Processed'),
    ]
    
    submission_id = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique submission identifier"
    )
    
    department = models.CharField(
        max_length=50,
        choices=Employee.DEPARTMENT_CHOICES,
        help_text="Department submitting payroll"
    )
    
    month = models.IntegerField()
    year = models.IntegerField()
    
    payrolls = models.ManyToManyField(
        Payroll,
        related_name='submissions',
        help_text="Payroll records in this submission"
    )
    
    total_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Total amount for all payrolls in submission"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Workflow tracking
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_payroll_batches'
    )
    
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_payroll_batches'
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes from HR or Director"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payroll_submissions'
        unique_together = ['department', 'month', 'year']
        ordering = ['-created_at']
        
    def __str__(self):
        return f"Payroll Submission {self.submission_id} - {self.get_department_display()}"
