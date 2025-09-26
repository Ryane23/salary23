"""
URL configuration for users app.

This module defines API endpoints for user authentication,
registration, profile management, and user listing.
"""

from django.urls import path
from .views import (
    LoginView, SignupView, LogoutView, UserListView, 
    ProfileView, ChangePasswordView, test_db_connection,
    AdminSystemStatsView, UsersListView
)

app_name = 'users'

urlpatterns = [
    # Authentication endpoints
    path('login/', LoginView.as_view(), name='login'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # User management endpoints
    path('', UsersListView.as_view(), name='user-list'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    
    # System testing endpoint
    path('test-db/', test_db_connection, name='test-db'),
]
