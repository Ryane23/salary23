from django.urls import path
from .views import CompanyView, DepartmentsView, EmployeesView, BankDetailsView, CompanyBalanceView

urlpatterns = [
    path('company/', CompanyView.as_view(), name='company'),
    path('departments/', DepartmentsView.as_view(), name='departments'),
    path('employees/', EmployeesView.as_view(), name='employees'),
    path('bank-details/', BankDetailsView.as_view(), name='bank-details'),
    path('balance/', CompanyBalanceView.as_view(), name='balance'),
]
