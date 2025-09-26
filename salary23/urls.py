"""
URL configuration for salary23 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # Include backend URLs at root (they already namespace with api/). Previous 'api/' prefix caused 404 (/api/api/...).
    path('', include('backend.urls')),
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login.html', TemplateView.as_view(template_name='login.html'), name='login'),
    path('signup.html', TemplateView.as_view(template_name='signup.html'), name='signup'),
    path('dashboard_hr.html', TemplateView.as_view(template_name='dashboard_hr.html'), name='dashboard_hr'),
    path('dashboard_admin.html', TemplateView.as_view(template_name='dashboard_admin.html'), name='dashboard_admin'),
    path('dashboard_director.html', TemplateView.as_view(template_name='dashboard_director.html'), name='dashboard_director'),
    path('employees.html', TemplateView.as_view(template_name='employees.html'), name='employees'),
    path('employee_edit.html', TemplateView.as_view(template_name='employee_edit.html'), name='employee_edit'),
    path('payroll_rules_edit.html', TemplateView.as_view(template_name='payroll_rules_edit.html'), name='payroll_rules_edit'),
    path('debug_login.html', TemplateView.as_view(template_name='debug_login.html'), name='debug_login'),
    path('clear_session.html', TemplateView.as_view(template_name='clear_session.html'), name='clear_session'),
    path('dashboard_test.html', TemplateView.as_view(template_name='dashboard_test.html'), name='dashboard_test'),
]

# Serve static files during development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
