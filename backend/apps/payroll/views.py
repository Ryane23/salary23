from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Employee, Payroll, Payslip, PayrollRules, PayrollSubmission
from datetime import date
from .serializers import EmployeeSerializer, PayrollSerializer, PayslipSerializer, PayrollRulesSerializer
from django.db.models import Sum, Count
from decimal import Decimal

class EmployeeView(APIView):
    """List & create employees (HR/Admin only) with lenient defaults to avoid 400s from minimal forms."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin']:
            employees = Employee.objects.all()
            serializer = EmployeeSerializer(employees, many=True)
            return Response({
                'success': True,
                'message': 'Employees retrieved successfully',
                'count': len(serializer.data),
                'data': serializer.data
            })
        return Response({'success': False, 'message': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        if request.user.role in ['hr', 'admin']:
            incoming = request.data.copy()
            # Lenient defaults (mirror logic in top-level EmployeeListCreateView to unify behavior)
            defaults = {
                'first_name': 'Unknown',
                'last_name': 'Employee',
                'email': None,  # will auto-generate
                'department': 'human_resources',
                'position': 'Staff',
                'hire_date': date.today().isoformat(),
                'base_salary': '0.00',
                'employment_status': 'active'
            }
            for k, v in defaults.items():
                if not incoming.get(k):
                    incoming[k] = v
            if not incoming.get('email'):
                from uuid import uuid4
                incoming['email'] = f"emp_{uuid4().hex[:8]}@auto.local"

            serializer = EmployeeSerializer(data=incoming)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'success': True,
                    'message': 'Employee created successfully',
                    'data': serializer.data
                }, status=status.HTTP_201_CREATED)
            return Response({
                'success': False,
                'message': 'Validation failed',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        return Response({'success': False, 'message': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)


class EmployeeDetailView(APIView):
    """Retrieve / update / delete a single employee. PUT treated as partial update (forgiving)."""
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return Employee.objects.get(pk=pk)
        except Employee.DoesNotExist:
            return None

    def get(self, request, pk):
        if request.user.role not in ['hr', 'admin']:
            return Response({'success': False, 'message': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        employee = self.get_object(pk)
        if not employee:
            return Response({'success': False, 'message': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = EmployeeSerializer(employee)
        return Response({'success': True, 'data': serializer.data})

    def put(self, request, pk):
        return self._update(request, pk)

    def patch(self, request, pk):
        return self._update(request, pk)

    def _update(self, request, pk):
        if request.user.role not in ['hr', 'admin']:
            return Response({'success': False, 'message': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        employee = self.get_object(pk)
        if not employee:
            return Response({'success': False, 'message': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)
        # Partial update always
        serializer = EmployeeSerializer(employee, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'success': True, 'data': serializer.data})
        return Response({'success': False, 'message': 'Validation failed', 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        if request.user.role not in ['hr', 'admin']:
            return Response({'success': False, 'message': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        employee = self.get_object(pk)
        if not employee:
            return Response({'success': False, 'message': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)
        employee.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class PayrollView(APIView):
    """
    View for managing payroll.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin', 'director']:
            payrolls = Payroll.objects.all()
            serializer = PayrollSerializer(payrolls, many=True)
            return Response(serializer.data)
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        if request.user.role in ['hr', 'admin']:
            serializer = PayrollSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

class PayslipView(APIView):
    """
    View for managing payslips.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin', 'director']:
            payslips = Payslip.objects.all()
            serializer = PayslipSerializer(payslips, many=True)
            return Response(serializer.data)
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)


class PayrollRulesView(APIView):
    """
    View for managing payroll rules per department.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin']:
            # Get rules for HR's department or all for admin
            if request.user.role == 'admin':
                rules = PayrollRules.objects.all()
            else:
                # For HR, get rules for their department
                rules = PayrollRules.objects.filter(department=request.user.department)

            rules_data = []
            for rule in rules:
                rules_data.append({
                    'id': rule.id,
                    'department': rule.department,
                    'department_display': rule.get_department_display(),
                    'absence_penalty_percentage': str(rule.absence_penalty_percentage),
                    'performance_bonus_percentage': str(rule.performance_bonus_percentage),
                    'overtime_rate': str(rule.overtime_rate),
                    'created_at': rule.created_at.isoformat() if rule.created_at else None,
                    'updated_at': rule.updated_at.isoformat() if rule.updated_at else None
                })

            return Response({
                'success': True,
                'message': 'Payroll rules retrieved successfully',
                'data': rules_data
            })
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        if request.user.role in ['hr', 'admin']:
            # For HR, ensure they can only set rules for their department
            if request.user.role == 'hr':
                request.data['department'] = request.user.department

            serializer = PayrollRulesSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(created_by=request.user)
                return Response({
                    'success': True,
                    'message': 'Payroll rules saved successfully',
                    'data': serializer.data
                }, status=status.HTTP_201_CREATED)
            return Response({
                'success': False,
                'message': 'Validation failed',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class PayrollPreparationView(APIView):
    """
    View for payroll preparation - loading data for a specific month/year.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin']:
            month = request.GET.get('month')
            year = request.GET.get('year')

            if not month or not year:
                return Response({
                    'success': False,
                    'message': 'Month and year parameters are required'
                }, status=status.HTTP_400_BAD_REQUEST)

            try:
                month = int(month)
                year = int(year)
            except ValueError:
                return Response({
                    'success': False,
                    'message': 'Invalid month or year format'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Get employees for HR's department or all for admin
            if request.user.role == 'admin':
                employees = Employee.objects.filter(employment_status='active')
            else:
                employees = Employee.objects.filter(
                    department=request.user.department,
                    employment_status='active'
                )

            # Get existing payrolls for this period
            existing_payrolls = Payroll.objects.filter(
                employee__in=employees,
                month=month,
                year=year
            )

            payroll_data = []
            total_gross = Decimal('0.00')
            total_deductions = Decimal('0.00')

            for employee in employees:
                existing_payroll = existing_payrolls.filter(employee=employee).first()

                if existing_payroll:
                    payroll_data.append({
                        'employee_id': employee.id,
                        'employee_name': employee.full_name,
                        'base_salary': str(existing_payroll.base_salary),
                        'bonuses': str(existing_payroll.bonuses),
                        'overtime_hours': str(existing_payroll.overtime_hours),
                        'overtime_amount': str(existing_payroll.overtime_amount),
                        'deductions': str(existing_payroll.deductions),
                        'gross_salary': str(existing_payroll.gross_salary),
                        'net_salary': str(existing_payroll.net_salary),
                        'status': existing_payroll.status
                    })
                    total_gross += existing_payroll.gross_salary
                    total_deductions += existing_payroll.deductions
                else:
                    # Default values for new payroll
                    payroll_data.append({
                        'employee_id': employee.id,
                        'employee_name': employee.full_name,
                        'base_salary': str(employee.base_salary),
                        'bonuses': '0.00',
                        'overtime_hours': '0.00',
                        'overtime_amount': '0.00',
                        'deductions': '0.00',
                        'gross_salary': str(employee.base_salary),
                        'net_salary': str(employee.base_salary),
                        'status': 'draft'
                    })
                    total_gross += employee.base_salary

            return Response({
                'success': True,
                'message': f'Payroll data loaded for {month}/{year}',
                'data': {
                    'payroll_data': payroll_data,
                    'summary': {
                        'total_employees': len(payroll_data),
                        'total_gross': str(total_gross),
                        'total_deductions': str(total_deductions),
                        'net_payroll': str(total_gross - total_deductions)
                    }
                }
            })
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class PayrollSubmissionView(APIView):
    """
    View for managing payroll submissions and history.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin', 'director']:
            # Get submissions for HR's department or all for admin/director
            if request.user.role == 'hr':
                submissions = PayrollSubmission.objects.filter(department=request.user.department)
            else:
                submissions = PayrollSubmission.objects.all()

            submissions_data = []
            for submission in submissions:
                submissions_data.append({
                    'id': submission.id,
                    'submission_id': submission.submission_id,
                    'department': submission.department,
                    'department_display': submission.get_department_display(),
                    'month': submission.month,
                    'year': submission.year,
                    'total_amount': str(submission.total_amount),
                    'status': submission.status,
                    'submitted_by': submission.submitted_by.username if submission.submitted_by else None,
                    'reviewed_by': submission.reviewed_by.username if submission.reviewed_by else None,
                    'created_at': submission.created_at.isoformat() if submission.created_at else None,
                    'updated_at': submission.updated_at.isoformat() if submission.updated_at else None
                })

            return Response({
                'success': True,
                'message': 'Payroll submissions retrieved successfully',
                'data': submissions_data
            })
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        if request.user.role in ['hr', 'admin']:
            # Create payroll submission for the department
            month = request.data.get('month')
            year = request.data.get('year')
            department = request.user.department if request.user.role == 'hr' else request.data.get('department')

            if not month or not year:
                return Response({
                    'success': False,
                    'message': 'Month and year are required'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Get all draft payrolls for the period and department
            payrolls = Payroll.objects.filter(
                employee__department=department,
                month=month,
                year=year,
                status='draft'
            )

            if not payrolls.exists():
                return Response({
                    'success': False,
                    'message': 'No draft payrolls found for submission'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Calculate total amount
            total_amount = payrolls.aggregate(total=Sum('net_salary'))['total'] or Decimal('0.00')

            # Create submission
            submission = PayrollSubmission.objects.create(
                submission_id=f"PR-{department}-{month:02d}-{year}-{payrolls.count()}",
                department=department,
                month=month,
                year=year,
                total_amount=total_amount,
                submitted_by=request.user,
                status='pending'
            )

            # Add payrolls to submission and update status
            submission.payrolls.set(payrolls)
            payrolls.update(status='submitted')

            return Response({
                'success': True,
                'message': 'Payroll submitted to director successfully',
                'data': {
                    'submission_id': submission.submission_id,
                    'total_amount': str(total_amount),
                    'payroll_count': payrolls.count()
                }
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class AnalyticsView(APIView):
    """
    View for department analytics.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['hr', 'admin']:
            # Get analytics for HR's department or all for admin
            if request.user.role == 'hr':
                department_filter = {'department': request.user.department}
            else:
                department_filter = {}

            # Active employees count
            active_employees = Employee.objects.filter(
                employment_status='active',
                **department_filter
            ).count()

            # Average salary
            avg_salary_result = Employee.objects.filter(
                employment_status='active',
                **department_filter
            ).aggregate(avg_salary=Sum('base_salary') / Count('id'))

            average_salary = avg_salary_result['avg_salary'] or Decimal('0.00')

            # Monthly payroll total (current month)
            from datetime import datetime
            current_month = datetime.now().month
            current_year = datetime.now().year

            monthly_payroll = Payroll.objects.filter(
                employee__department=request.user.department if request.user.role == 'hr' else None,
                month=current_month,
                year=current_year,
                status__in=['approved', 'paid']
            ).aggregate(total=Sum('net_salary'))['total'] or Decimal('0.00')

            # Yearly total
            yearly_total = Payroll.objects.filter(
                employee__department=request.user.department if request.user.role == 'hr' else None,
                year=current_year,
                status__in=['approved', 'paid']
            ).aggregate(total=Sum('net_salary'))['total'] or Decimal('0.00')

            return Response({
                'success': True,
                'message': 'Analytics retrieved successfully',
                'data': {
                    'active_employees': active_employees,
                    'average_salary': str(average_salary),
                    'monthly_payroll': str(monthly_payroll),
                    'yearly_total': str(yearly_total)
                }
            })
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
