"""
Views for user authentication and management.

This module contains API views for user registration, authentication,
profile management, and role-based access control.
"""

from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db import transaction
from django.utils import timezone

from .models import User
from .serializers import (
    UserSerializer, LoginSerializer, SignupSerializer,
    UserProfileSerializer, ChangePasswordSerializer, UserListSerializer
)
from backend.permissions import IsAdminUser, get_user_permissions


class LoginView(APIView):
    """
    User authentication endpoint.
    
    Authenticates user credentials and returns JWT tokens
    along with user profile and permissions.
    
    POST /api/users/login/
    Body: {"username": "string", "password": "string"}
    """
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """
        Authenticate user and return JWT tokens.
        
        Returns:
            200: Authentication successful with tokens and user data
            400: Invalid request data
            401: Invalid credentials
        """
        serializer = LoginSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'Invalid request data',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        expected_role = serializer.validated_data['role']
        
        # Authenticate user
        user = authenticate(username=username, password=password)
        
        if not user:
            return Response({
                'success': False,
                'message': 'Invalid username or password'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            return Response({
                'success': False,
                'message': 'Account is deactivated'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Validate role matches
        if user.role != expected_role:
            return Response({
                'success': False,
                'message': f'Access denied. You cannot login as {expected_role}. Your role is {user.get_role_display()}.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        # Update last login
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        
        return Response({
            'success': True,
            'message': 'Login successful',
            'data': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }
        }, status=status.HTTP_200_OK)


class SignupView(APIView):
    """
    User registration endpoint.
    
    Creates new user account with role-based validation.
    
    POST /api/users/signup/
    """
    
    permission_classes = [AllowAny]  # Allow registration without authentication
    
    def post(self, request):
        """
        Register new user account.
        
        Returns:
            201: User created successfully
            400: Validation errors
        """
        serializer = SignupSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'Registration failed',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            with transaction.atomic():
                user = serializer.save()
                
                # Generate JWT tokens for immediate login
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'success': True,
                    'message': 'Account created successfully',
                    'data': {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                        'user': UserSerializer(user).data
                    }
                }, status=status.HTTP_201_CREATED)
                
        except Exception as e:
            return Response({
                'success': False,
                'message': 'Registration failed',
                'errors': {'non_field_errors': [str(e)]}
            }, status=status.HTTP_400_BAD_REQUEST)


class UserListView(generics.ListAPIView):
    """
    List users based on role permissions.
    
    GET /api/users/
    
    - Admin: Can view all users
    - HR: Can view users in their department
    - Director: Can view all users
    """
    
    serializer_class = UserListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter users based on requesting user's role"""
        user = self.request.user
        
        if user.role == 'admin':
            # Admin can view all users
            return User.objects.all().order_by('last_name', 'first_name')
        
        elif user.role == 'director':
            # Director can view all users
            return User.objects.all().order_by('last_name', 'first_name')
        
        elif user.role == 'hr':
            # HR can view users in their department
            return User.objects.filter(
                department=user.department
            ).order_by('last_name', 'first_name')
        
        else:
            # Default: empty queryset
            return User.objects.none()
    
    def list(self, request, *args, **kwargs):
        """Override to add custom response format"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'success': True,
            'message': 'Users retrieved successfully',
            'data': {
                'users': serializer.data,
                'count': len(serializer.data)
            }
        })


class ProfileView(APIView):
    """
    Current user profile management.
    
    GET /api/users/profile/ - Get current user profile
    PUT /api/users/profile/ - Update current user profile
    """
    
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Get current user profile with permissions.
        
        Returns user data along with role-based permissions.
        """
        user = request.user
        permissions_data = get_user_permissions(user)
        
        return Response({
            'success': True,
            'message': 'Profile retrieved successfully',
            'data': {
                'user': UserSerializer(user).data,
                'permissions': permissions_data
            }
        })
    
    def put(self, request):
        """
        Update current user profile.
        
        Users can update their personal information but not role/department.
        """
        serializer = UserProfileSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'Profile update failed',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = serializer.save()
            return Response({
                'success': True,
                'message': 'Profile updated successfully',
                'data': {
                    'user': UserSerializer(user).data
                }
            })
        except Exception as e:
            return Response({
                'success': False,
                'message': 'Profile update failed',
                'errors': {'non_field_errors': [str(e)]}
            }, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """
    Change user password endpoint.
    
    PUT /api/users/change-password/
    """
    
    permission_classes = [IsAuthenticated]
    
    def put(self, request):
        """
        Change user password with current password verification.
        """
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'Password change failed',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Set new password
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response({
                'success': True,
                'message': 'Password changed successfully'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': 'Password change failed',
                'errors': {'non_field_errors': [str(e)]}
            }, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """
    User logout endpoint.
    
    POST /api/users/logout/
    
    Blacklists the refresh token to prevent reuse.
    """
    
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Logout user by blacklisting refresh token"""
        try:
            refresh_token = request.data.get('refresh')
            
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                
            return Response({
                'success': True,
                'message': 'Logged out successfully'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': 'Logout failed',
                'errors': {'non_field_errors': [str(e)]}
            }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def test_db_connection(request):
    """
    Test database connection and return system stats.
    
    GET /api/test-db/
    
    Returns counts of users, employees, payrolls, and company info
    to verify database connectivity and data integrity.
    """
    try:
        from backend.apps.payroll.models import Employee, Payroll
        from backend.apps.company.models import Company
        
        stats = {
            'users_count': User.objects.count(),
            'employees_count': Employee.objects.count(),
            'payrolls_count': Payroll.objects.count(),
            'companies_count': Company.objects.count(),
            'database_status': 'connected'
        }
        
        return Response({
            'success': True,
            'message': 'Database connection successful',
            'data': stats
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': 'Database connection failed',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        user = request.user
        serializer = UserSerializer(user)
        return Response(serializer.data)

class SignupView(APIView):
    """
    View for user signup.
    """
    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminSystemStatsView(APIView):
    """
    View for system statistics (admin only).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role == 'admin':
            try:
                total_users = User.objects.count()
                active_users = User.objects.filter(is_active=True).count()
                admin_users = User.objects.filter(role='admin').count()
                hr_users = User.objects.filter(role='hr').count()
                director_users = User.objects.filter(role='director').count()

                stats = {
                    'total_users': total_users,
                    'active_users': active_users,
                    'inactive_users': total_users - active_users,
                    'users_by_role': {
                        'admin': admin_users,
                        'hr': hr_users,
                        'director': director_users
                    },
                    'system_health': 'Good',
                    'last_updated': timezone.now().isoformat()
                }
                return Response({
                    'success': True,
                    'data': stats
                })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving system stats: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)


class UsersListView(APIView):
    """
    View for listing all users (admin/hr only).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role in ['admin', 'hr']:
            try:
                users = User.objects.all()
                users_data = []
                for user in users:
                    users_data.append({
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'full_name': user.get_full_name(),
                        'role': user.role,
                        'is_active': user.is_active,
                        'date_joined': user.date_joined.isoformat() if user.date_joined else None,
                        'last_login': user.last_login.isoformat() if user.last_login else None
                    })
                return Response({
                    'success': True,
                    'data': {'users': users_data}
                })
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'Error retrieving users: {str(e)}'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({
            'success': False,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
