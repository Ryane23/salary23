from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Company
from ..payroll.models import Employee
from ..users.models import User
from .serializers import CompanySerializer

class CompanyView(APIView):
    """
    View for managing company information.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Allow admin, director, and hr to view company information (hr gets read-only access)
        if request.user.role in ['admin', 'director', 'hr']:
            try:
                company = Company.objects.first()
                if company:
                    serializer = CompanySerializer(company)
                    return Response({
                        'success': True,
                        'data': serializer.data
                    })
                else:
                    # Return mock company data if no company exists
                    mock_company = {
                        'id': 1,
                        'name': 'Sample Company',
                        'address': '123 Business St, City, State 12345',
                        'phone': '+1234567890',
                        'email': 'contact@company.com',
                        'tax_id': 'TAX123456',
                        'registration_number': 'REG789012',
                        'current_balance': 50000.00,
                        'created_at': '2025-09-24T00:00:00Z',
                        'updated_at': '2025-09-24T00:00:00Z'
                    }
                    return Response({
                        'success': True,
                        'data': mock_company
                    })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving company: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        if request.user.role == 'admin':
            serializer = CompanySerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    def put(self, request):
        if request.user.role == 'admin':
            try:
                company = Company.objects.first()
                if company:
                    serializer = CompanySerializer(company, data=request.data)
                    if serializer.is_valid():
                        serializer.save()
                        return Response(serializer.data)
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                return Response({'error': 'No company found'}, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)


class DepartmentsView(APIView):
    """
    View for managing departments.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['admin', 'hr', 'director']:
            try:
                # Get department choices from User model
                department_choices = User.DEPARTMENT_CHOICES
                department_data = []
                
                for dept_code, dept_name in department_choices:
                    # Count employees in each department
                    employee_count = Employee.objects.filter(department=dept_code).count()
                    hr_users = User.objects.filter(department=dept_code, role='hr')
                    
                    department_data.append({
                        'id': dept_code,
                        'code': dept_code,
                        'name': dept_name,
                        'description': f'{dept_name} Department',
                        'manager': hr_users.first().username if hr_users.exists() else None,
                        'employee_count': employee_count
                    })
                
                return Response({
                    'success': True,
                    'message': 'Departments retrieved successfully',
                    'data': {'departments': department_data}
                })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving departments: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class EmployeesView(APIView):
    """
    View for managing employees.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['admin', 'hr', 'director']:
            try:
                employees = Employee.objects.all()
                employee_data = []
                for emp in employees:
                    # Get department display name
                    dept_display = dict(Employee.DEPARTMENT_CHOICES).get(emp.department, emp.department)
                    
                    employee_data.append({
                        'id': emp.id,
                        'employee_id': emp.employee_id,
                        'first_name': emp.first_name,
                        'last_name': emp.last_name,
                        'full_name': emp.full_name,
                        'email': emp.email,
                        'phone': emp.phone or '',
                        'department': emp.department,
                        'department_display': dept_display,
                        'position': emp.position,
                        'hire_date': emp.hire_date.isoformat() if emp.hire_date else None,
                        'base_salary': str(emp.base_salary),
                        'employment_status': emp.employment_status,
                        'is_active': emp.is_active(),
                        'bank_name': emp.bank_name,
                        'account_number': emp.account_number[-4:] if emp.account_number else '',  # Show only last 4 digits
                        'created_at': emp.created_at.isoformat() if emp.created_at else None
                    })
                return Response({
                    'success': True,
                    'message': 'Employees retrieved successfully',
                    'data': {'employees': employee_data}
                })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving employees: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class BankDetailsView(APIView):
    """
    View for managing company bank details.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Allow admin, director, and hr to view bank details (hr gets read-only access for payroll purposes)
        if request.user.role in ['admin', 'director', 'hr']:
            try:
                # Mock bank details data
                bank_details = {
                    'bank_name': 'Sample Bank',
                    'account_number': '*****1234',
                    'routing_number': '*****567',
                    'account_type': 'Business Checking'
                }
                return Response({
                    'success': True,
                    'data': bank_details
                })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving bank details: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class CompanyBalanceView(APIView):
    """
    View for managing company balance.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Allow admin, director, and hr to view balance (hr gets read-only access for payroll purposes)
        if request.user.role in ['admin', 'director', 'hr']:
            try:
                # Mock balance data
                balance_data = {
                    'current_balance': 50000.00,
                    'currency': 'USD',
                    'last_updated': '2025-09-24T13:43:00Z'
                }
                return Response({
                    'success': True,
                    'data': balance_data
                })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving balance: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
