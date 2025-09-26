from rest_framework import serializers
from backend.apps.payroll.models import Employee
import uuid


class EmployeeSerializer(serializers.ModelSerializer):
    # Expose a 'status' alias expected by frontend referencing emp.status
    status = serializers.CharField(source='employment_status', read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'employee_id', 'first_name', 'last_name', 'email', 'phone',
            'department', 'position', 'hire_date', 'employment_status', 'status',
            'base_salary', 'bank_name', 'account_number', 'routing_number',
            'account_holder_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Auto-generate employee_id if missing
        if not validated_data.get('employee_id'):
            validated_data['employee_id'] = str(uuid.uuid4())[:8]
        # Provide safe defaults for required banking fields if absent (frontend currently omits them)
        validated_data.setdefault('bank_name', 'TBD Bank')
        validated_data.setdefault('account_number', '0000000000')
        validated_data.setdefault('routing_number', '000000000')
        validated_data.setdefault('account_holder_name', f"{validated_data.get('first_name','')} {validated_data.get('last_name','')}".strip())
        # Default department if missing
        validated_data.setdefault('department', 'human_resources')
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # Preserve existing banking details if not supplied
        for field, default in [
            ('bank_name', 'TBD Bank'),
            ('account_number', '0000000000'),
            ('routing_number', '000000000'),
            ('account_holder_name', f"{instance.first_name} {instance.last_name}".strip()),
            ('department', instance.department or 'human_resources'),
        ]:
            if field not in validated_data or validated_data.get(field) in [None, '']:
                validated_data.setdefault(field, getattr(instance, field, default) or default)
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Ensure backward compatibility if some clients expect 'employment_status' or 'status'
        data['status'] = data.get('status') or data.get('employment_status')
        return data