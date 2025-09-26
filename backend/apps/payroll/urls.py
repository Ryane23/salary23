from django.urls import path
from .views import (
    EmployeeView, EmployeeDetailView, PayrollView, PayslipView, PayrollRulesView,
    PayrollPreparationView, PayrollSubmissionView, AnalyticsView
)

urlpatterns = [
    # Primary endpoints
    path('employees/', EmployeeView.as_view(), name='employees'),
    path('employees/<int:pk>/', EmployeeDetailView.as_view(), name='employee-detail'),
    path('payroll/', PayrollView.as_view(), name='payroll'),
    path('payslips/', PayslipView.as_view(), name='payslips'),
    path('rules/', PayrollRulesView.as_view(), name='payroll-rules'),
    path('preparation/', PayrollPreparationView.as_view(), name='payroll-preparation'),
    path('submissions/', PayrollSubmissionView.as_view(), name='payroll-submissions'),
    path('analytics/', AnalyticsView.as_view(), name='analytics'),

    # Legacy /api/payroll/* aliases to prevent 404s from older code
    path('api/employees', EmployeeView.as_view(), name='api-employees-legacy-no-slash'),
    path('api/employees/', EmployeeView.as_view(), name='api-employees-legacy'),
    path('api/employees/<int:pk>/', EmployeeDetailView.as_view(), name='api-employee-detail-legacy'),
    path('api/payroll/', PayrollView.as_view(), name='api-payroll-legacy'),
    path('api/payslips/', PayslipView.as_view(), name='api-payslips-legacy'),
    path('api/rules/', PayrollRulesView.as_view(), name='api-rules-legacy'),
    path('api/preparation/', PayrollPreparationView.as_view(), name='api-preparation-legacy'),
    path('api/submissions/', PayrollSubmissionView.as_view(), name='api-submissions-legacy'),
    path('api/analytics/', AnalyticsView.as_view(), name='api-analytics-legacy'),
]
