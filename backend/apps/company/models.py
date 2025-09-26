from django.db import models
from django.core.validators import RegexValidator
from decimal import Decimal

class Company(models.Model):
    """
    Company model for single company profile.
    
    This system is designed for one company only. Admin users
    can manage company profile information including basic
    details and financial information.
    """
    
    name = models.CharField(
        max_length=200,
        help_text="Official company name"
    )
    
    address = models.TextField(
        help_text="Complete company address"
    )
    
    phone = models.CharField(
        max_length=15,
        validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be valid")],
        help_text="Company contact phone number"
    )
    
    email = models.EmailField(
        help_text="Company official email address"
    )
    
    tax_id = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Company tax identification number"
    )
    
    registration_number = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Company registration number"
    )
    
    logo = models.ImageField(
        upload_to='company/logos/',
        blank=True,
        null=True,
        help_text="Company logo for payslips and documents"
    )
    
    current_balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Current company balance for payroll disbursement"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'company'
        verbose_name = 'Company'
        verbose_name_plural = 'Companies'
        
    def __str__(self):
        return self.name
    
    def can_process_payroll(self, total_amount):
        """Check if company has sufficient balance for payroll"""
        return self.current_balance >= total_amount
    
    def deduct_payroll_amount(self, amount):
        """Deduct payroll amount from company balance"""
        if self.can_process_payroll(amount):
            self.current_balance -= amount
            self.save()
            return True
        return False


class BankDetails(models.Model):
    """
    Bank details for company payroll disbursement.
    
    Only Admin users can manage bank details for security.
    Used for connecting to payment APIs and salary disbursement.
    """
    
    company = models.OneToOneField(
        Company, 
        on_delete=models.CASCADE,
        related_name='bank_details'
    )
    
    bank_name = models.CharField(
        max_length=100,
        help_text="Name of the bank"
    )
    
    account_number = models.CharField(
        max_length=30,
        help_text="Company bank account number"
    )
    
    routing_number = models.CharField(
        max_length=20,
        help_text="Bank routing number for transfers"
    )
    
    account_holder_name = models.CharField(
        max_length=200,
        help_text="Account holder name (should match company name)"
    )
    
    swift_code = models.CharField(
        max_length=11,
        blank=True,
        null=True,
        help_text="SWIFT code for international transfers"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this bank account is active for payroll"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'bank_details'
        verbose_name = 'Bank Details'
        verbose_name_plural = 'Bank Details'
        
    def __str__(self):
        return f"{self.bank_name} - {self.account_number[-4:]}"
