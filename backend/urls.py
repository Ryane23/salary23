from django.urls import path, include
from backend.apps.users.views import AdminSystemStatsView
from .views import EmployeeListCreateView, EmployeeRetrieveUpdateDestroyView


urlpatterns = [
    # Frontend JS uses /api/employees
    path('api/employees', EmployeeListCreateView.as_view(), name='employee-list-no-slash'),
    path('api/employees/', EmployeeListCreateView.as_view(), name='employee-list'),
    path('api/employees/<int:pk>', EmployeeRetrieveUpdateDestroyView.as_view(), name='employee-detail-no-slash'),
    path('api/employees/<int:pk>/', EmployeeRetrieveUpdateDestroyView.as_view(), name='employee-detail'),

    # Tests expect /payroll/employees/ (returns raw list, so we'll map to same view)
    path('payroll/employees/', EmployeeListCreateView.as_view(), name='payroll-employee-list'),
    path('payroll/employees/<int:pk>/', EmployeeRetrieveUpdateDestroyView.as_view(), name='payroll-employee-detail'),

    path('users/', include('backend.apps.users.urls')),
    # Legacy alias for older frontend code expecting /api/users/...
    path('api/users/', include('backend.apps.users.urls')),
    path('company/', include('backend.apps.company.urls')),
    path('payroll/', include('backend.apps.payroll.urls')),
    path('admin/system-stats/', AdminSystemStatsView.as_view(), name='admin-system-stats'),
]
