from rest_framework import serializers
from .models import Employee, Payroll, Payslip, PayrollRules

class EmployeeSerializer(serializers.ModelSerializer):
    """
    Serializer for Employee.
    """
    class Meta:
        model = Employee
        fields = '__all__'

class PayrollSerializer(serializers.ModelSerializer):
    """Serializer for Payroll with writable employee (by id) and nested read representation."""
    employee = serializers.PrimaryKeyRelatedField(queryset=Employee.objects.all())

    class Meta:
        model = Payroll
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Add nested employee summary for UI convenience
        data['employee_detail'] = EmployeeSerializer(instance.employee).data
        data['employee_name'] = instance.employee.full_name
        return data

class PayslipSerializer(serializers.ModelSerializer):
    """
    Serializer for Payslip.
    """
    class Meta:
        model = Payslip
        fields = '__all__'

class PayrollRulesSerializer(serializers.ModelSerializer):
    """
    Serializer for PayrollRules.
    """
    class Meta:
        model = PayrollRules
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
