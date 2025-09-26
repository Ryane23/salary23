"""
Serializers for Company and BankDetails models.

This module contains serializers for company profile management
and secure bank details handling with role-based access control.
"""

from rest_framework import serializers
from decimal import Decimal
from .models import Company, BankDetails


class BankDetailsSerializer(serializers.ModelSerializer):
    """
    Serializer for company bank details.
    
    Includes security measures for sensitive financial information.
    Only Admin users can create/update bank details.
    """
    
    # Mask account number in responses for security
    account_number_masked = serializers.SerializerMethodField()
    
    class Meta:
        model = BankDetails
        fields = [
            'id', 'bank_name', 'account_number', 'account_number_masked',
            'routing_number', 'account_holder_name', 'swift_code',
            'is_active', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'account_number': {'write_only': True},  # Hide full account number in responses
        }
    
    def get_account_number_masked(self, obj):
        """Return masked account number for security"""
        if obj.account_number and len(obj.account_number) > 4:
            return f"****{obj.account_number[-4:]}"
        return "****"
    
    def validate_account_number(self, value):
        """Validate account number format"""
        if not value.isdigit():
            raise serializers.ValidationError("Account number must contain only digits")
        if len(value) < 8 or len(value) > 20:
            raise serializers.ValidationError("Account number must be between 8-20 digits")
        return value
    
    def validate_routing_number(self, value):
        """Validate routing number format"""
        if not value.isdigit():
            raise serializers.ValidationError("Routing number must contain only digits")
        if len(value) != 9:
            raise serializers.ValidationError("Routing number must be exactly 9 digits")
        return value
    
    def validate_swift_code(self, value):
        """Validate SWIFT code format if provided"""
        if value and (len(value) not in [8, 11] or not value.isalnum()):
            raise serializers.ValidationError("SWIFT code must be 8 or 11 alphanumeric characters")
        return value


class BankDetailsPublicSerializer(serializers.ModelSerializer):
    """
    Public serializer for bank details (minimal information).
    
    Used when bank details need to be shown to non-admin users
    with limited information for security.
    """
    
    account_number_masked = serializers.SerializerMethodField()
    
    class Meta:
        model = BankDetails
        fields = ['id', 'bank_name', 'account_number_masked', 'is_active']
    
    def get_account_number_masked(self, obj):
        """Return masked account number"""
        if obj.account_number and len(obj.account_number) > 4:
            return f"****{obj.account_number[-4:]}"
        return "****"


class CompanySerializer(serializers.ModelSerializer):
    """
    Complete serializer for Company with nested bank details.
    
    Includes business logic for balance management and
    payroll processing capabilities.
    """
    
    bank_details = BankDetailsSerializer(read_only=True)
    can_process_payroll = serializers.SerializerMethodField()
    formatted_balance = serializers.SerializerMethodField()
    
    class Meta:
        model = Company
        fields = [
            'id', 'name', 'address', 'phone', 'email',
            'tax_id', 'registration_number', 'logo',
            'current_balance', 'formatted_balance', 'can_process_payroll',
            'bank_details', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_can_process_payroll(self, obj):
        """Check if company can process payroll based on balance"""
        # This is a basic check - in real implementation, you'd calculate current payroll total
        minimum_balance = Decimal('10000.00')  # Minimum balance threshold
        return obj.current_balance >= minimum_balance
    
    def get_formatted_balance(self, obj):
        """Return formatted balance for display"""
        return f"${obj.current_balance:,.2f}"
    
    def validate_current_balance(self, value):
        """Validate balance is not negative"""
        if value < Decimal('0.00'):
            raise serializers.ValidationError("Company balance cannot be negative")
        return value
    
    def validate_phone(self, value):
        """Validate phone number format"""
        import re
        if not re.match(r'^\+?1?\d{9,15}$', value):
            raise serializers.ValidationError("Enter a valid phone number")
        return value


class CompanyPublicSerializer(serializers.ModelSerializer):
    """
    Public serializer for company information.
    
    Used for displaying company info on payslips and public areas
    without sensitive financial information.
    """
    
    bank_details = BankDetailsPublicSerializer(read_only=True)
    
    class Meta:
        model = Company
        fields = [
            'id', 'name', 'address', 'phone', 'email',
            'logo', 'bank_details'
        ]


class CompanyUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating company information.
    
    Excludes balance field which should be updated through
    specific balance management endpoints.
    """
    
    class Meta:
        model = Company
        fields = [
            'name', 'address', 'phone', 'email',
            'tax_id', 'registration_number', 'logo'
        ]
    
    def validate_phone(self, value):
        """Validate phone number format"""
        import re
        if not re.match(r'^\+?1?\d{9,15}$', value):
            raise serializers.ValidationError("Enter a valid phone number")
        return value


class BalanceUpdateSerializer(serializers.Serializer):
    """
    Serializer for updating company balance.
    
    Used for adding funds or processing payments with
    proper validation and audit trail.
    """
    
    TRANSACTION_TYPES = [
        ('add', 'Add Funds'),
        ('deduct', 'Deduct Funds'),
        ('payroll', 'Payroll Processing'),
    ]
    
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.01'),
        help_text="Amount to add or deduct"
    )
    
    transaction_type = serializers.ChoiceField(
        choices=TRANSACTION_TYPES,
        help_text="Type of balance transaction"
    )
    
    description = serializers.CharField(
        max_length=255,
        help_text="Description of the transaction"
    )
    
    def validate(self, attrs):
        """Validate transaction doesn't result in negative balance"""
        amount = attrs['amount']
        transaction_type = attrs['transaction_type']
        
        # Get company from context
        company = self.context.get('company')
        if not company:
            raise serializers.ValidationError("Company context required")
        
        # Check if deduction would result in negative balance
        if transaction_type in ['deduct', 'payroll']:
            if company.current_balance < amount:
                raise serializers.ValidationError(
                    f"Insufficient balance. Current balance: ${company.current_balance:,.2f}"
                )
        
        return attrs

    def create(self, validated_data):
        bank_data = validated_data.pop('bank_details')
        company = Company.objects.create(**validated_data)
        BankDetails.objects.create(company=company, **bank_data)
        return company

    def update(self, instance, validated_data):
        bank_data = validated_data.pop('bank_details')
        instance = super().update(instance, validated_data)
        bank_instance = instance.bank_details
        for attr, value in bank_data.items():
            setattr(bank_instance, attr, value)
        bank_instance.save()
        return instance
