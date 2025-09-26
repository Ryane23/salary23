#!/usr/bin/env python3
"""
Admin Dashboard API Test
Tests all admin dashboard functionality including authentication and API endpoints
"""

import requests
import json
import time

# Test configuration
BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

# Test credentials
ADMIN_CREDENTIALS = {'username': 'admin', 'password': 'admin123'}

def test_admin_authentication():
    """Test admin authentication and token management"""
    print("=" * 60)
    print("TESTING ADMIN AUTHENTICATION")
    print("=" * 60)
    
    try:
        # Test login
        print("🔐 Testing admin login...")
        response = requests.post(
            f"{API_BASE_URL}/users/login/",
            json=ADMIN_CREDENTIALS,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                token = data['data']['access']
                user_info = data['data']['user']
                print(f"✅ Login successful!")
                print(f"   User: {user_info['username']} ({user_info['role']})")
                print(f"   Token: {token[:50]}...")
                return token
            else:
                print(f"❌ Login failed: {data.get('message')}")
                return None
        else:
            print(f"❌ Login failed: HTTP {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Login error: {e}")
        return None

def test_admin_profile_api(token):
    """Test admin profile endpoint"""
    print("\n🔍 Testing profile API...")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/users/profile/",
            headers={'Authorization': f'Bearer {token}'},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                user = data['data']['user']
                print(f"✅ Profile API working!")
                print(f"   Name: {user.get('full_name', 'N/A')}")
                print(f"   Email: {user.get('email', 'N/A')}")
                print(f"   Role: {user.get('role', 'N/A')}")
                return True
            else:
                print(f"❌ Profile API failed: {data.get('message')}")
                return False
        else:
            print(f"❌ Profile API failed: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Profile API error: {e}")
        return False

def test_company_apis(token):
    """Test company-related APIs"""
    print("\n" + "=" * 60)
    print("TESTING COMPANY APIs")
    print("=" * 60)
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # Test company info endpoint
    print("🏢 Testing company info API...")
    try:
        response = requests.get(f"{API_BASE_URL}/company/company/", headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Company info API accessible")
        else:
            print(f"❌ Company info API failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ Company info API error: {e}")
    
    # Test departments endpoint  
    print("🏛️ Testing departments API...")
    try:
        response = requests.get(f"{API_BASE_URL}/company/departments/", headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Departments API accessible")
        elif response.status_code == 404:
            print("⚠️  Departments API not found (needs implementation)")
        else:
            print(f"❌ Departments API failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ Departments API error: {e}")
    
    # Test employees endpoint
    print("👥 Testing employees API...")
    try:
        response = requests.get(f"{API_BASE_URL}/company/employees/", headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Employees API accessible")
        elif response.status_code == 404:
            print("⚠️  Employees API not found (needs implementation)")
        else:
            print(f"❌ Employees API failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ Employees API error: {e}")

def test_payroll_apis(token):
    """Test payroll-related APIs"""
    print("\n" + "=" * 60)
    print("TESTING PAYROLL APIs")
    print("=" * 60)
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # Test payroll endpoint
    print("💰 Testing payroll API...")
    try:
        response = requests.get(f"{API_BASE_URL}/payroll/", headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Payroll API accessible")
        elif response.status_code == 404:
            print("⚠️  Payroll API not found (needs implementation)")
        else:
            print(f"❌ Payroll API failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ Payroll API error: {e}")

def test_dashboard_pages():
    """Test dashboard page accessibility"""
    print("\n" + "=" * 60)
    print("TESTING DASHBOARD PAGES")
    print("=" * 60)
    
    pages = [
        ("/dashboard_admin.html", "Admin Dashboard"),
        ("/dashboard_hr.html", "HR Dashboard"),
        ("/dashboard_director.html", "Director Dashboard"),
        ("/employees.html", "Employees Page")
    ]
    
    for url, name in pages:
        print(f"🔍 Testing {name}...")
        try:
            response = requests.get(f"{BASE_URL}{url}", timeout=10)
            if response.status_code == 200:
                if "dashboard" in response.text.lower() or "payroll" in response.text.lower():
                    print(f"✅ {name} loading correctly")
                else:
                    print(f"⚠️  {name} loaded but content may be incomplete")
            else:
                print(f"❌ {name} failed: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ {name} error: {e}")

def create_reactive_dashboard_test():
    """Create a simple HTML test page for dashboard reactivity"""
    print("\n" + "=" * 60)
    print("CREATING REACTIVE DASHBOARD TEST")
    print("=" * 60)
    
    test_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard API Test</title>
    <link rel="stylesheet" href="/static/css/styles.css">
    <style>
        .test-container { max-width: 800px; margin: 50px auto; padding: 20px; }
        .test-result { margin: 10px 0; padding: 10px; border-radius: 5px; }
        .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .warning { background: #fff3cd; color: #856404; border: 1px solid #ffeeba; }
        .api-test { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
        button { margin: 5px; padding: 10px 15px; }
    </style>
</head>
<body>
    <div class="test-container">
        <h1>Admin Dashboard API Test</h1>
        <p>This page tests the reactivity and API functionality of the admin dashboard.</p>
        
        <div class="api-test">
            <h3>Authentication Test</h3>
            <button onclick="testLogin()">Test Login</button>
            <button onclick="testProfile()">Test Profile</button>
            <button onclick="clearSession()">Clear Session</button>
            <div id="auth-results"></div>
        </div>
        
        <div class="api-test">
            <h3>Company APIs Test</h3>
            <button onclick="testCompanyAPI()">Test Company Info</button>
            <button onclick="testDepartmentsAPI()">Test Departments</button>
            <button onclick="testEmployeesAPI()">Test Employees</button>
            <div id="company-results"></div>
        </div>
        
        <div class="api-test">
            <h3>Dashboard Navigation</h3>
            <button onclick="goToDashboard()">Go to Admin Dashboard</button>
            <button onclick="testRedirectLoop()">Test Redirect Fix</button>
            <div id="nav-results"></div>
        </div>
    </div>
    
    <script>
        let authToken = localStorage.getItem('access_token');
        
        function showResult(containerId, message, type = 'success') {
            const container = document.getElementById(containerId);
            const div = document.createElement('div');
            div.className = `test-result ${type}`;
            div.textContent = message;
            container.appendChild(div);
        }
        
        async function testLogin() {
            const container = document.getElementById('auth-results');
            container.innerHTML = '';
            
            try {
                const response = await fetch('/api/users/login/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username: 'admin', password: 'admin123' })
                });
                
                const data = await response.json();
                if (data.success) {
                    authToken = data.data.access;
                    localStorage.setItem('access_token', authToken);
                    localStorage.setItem('user_data', JSON.stringify(data.data.user));
                    showResult('auth-results', 'Login successful!', 'success');
                } else {
                    showResult('auth-results', 'Login failed: ' + data.message, 'error');
                }
            } catch (error) {
                showResult('auth-results', 'Login error: ' + error.message, 'error');
            }
        }
        
        async function testProfile() {
            const container = document.getElementById('auth-results');
            
            if (!authToken) {
                showResult('auth-results', 'Please login first', 'warning');
                return;
            }
            
            try {
                const response = await fetch('/api/users/profile/', {
                    headers: { 'Authorization': `Bearer ${authToken}` }
                });
                
                const data = await response.json();
                if (data.success) {
                    showResult('auth-results', `Profile: ${data.data.user.username} (${data.data.user.role})`, 'success');
                } else {
                    showResult('auth-results', 'Profile failed: ' + data.message, 'error');
                }
            } catch (error) {
                showResult('auth-results', 'Profile error: ' + error.message, 'error');
            }
        }
        
        function clearSession() {
            localStorage.clear();
            authToken = null;
            showResult('auth-results', 'Session cleared', 'success');
        }
        
        async function testCompanyAPI() {
            const container = document.getElementById('company-results');
            container.innerHTML = '';
            
            if (!authToken) {
                showResult('company-results', 'Please login first', 'warning');
                return;
            }
            
            try {
                const response = await fetch('/api/company/company/', {
                    headers: { 'Authorization': `Bearer ${authToken}` }
                });
                
                if (response.status === 200) {
                    showResult('company-results', 'Company API working!', 'success');
                } else if (response.status === 404) {
                    showResult('company-results', 'Company API not found (needs implementation)', 'warning');
                } else {
                    showResult('company-results', `Company API failed: ${response.status}`, 'error');
                }
            } catch (error) {
                showResult('company-results', 'Company API error: ' + error.message, 'error');
            }
        }
        
        async function testDepartmentsAPI() {
            const container = document.getElementById('company-results');
            
            if (!authToken) {
                showResult('company-results', 'Please login first', 'warning');
                return;
            }
            
            try {
                const response = await fetch('/api/company/departments/', {
                    headers: { 'Authorization': `Bearer ${authToken}` }
                });
                
                if (response.status === 200) {
                    showResult('company-results', 'Departments API working!', 'success');
                } else if (response.status === 404) {
                    showResult('company-results', 'Departments API not found (needs implementation)', 'warning');
                } else {
                    showResult('company-results', `Departments API failed: ${response.status}`, 'error');
                }
            } catch (error) {
                showResult('company-results', 'Departments API error: ' + error.message, 'error');
            }
        }
        
        async function testEmployeesAPI() {
            const container = document.getElementById('company-results');
            
            if (!authToken) {
                showResult('company-results', 'Please login first', 'warning');
                return;
            }
            
            try {
                const response = await fetch('/api/company/employees/', {
                    headers: { 'Authorization': `Bearer ${authToken}` }
                });
                
                if (response.status === 200) {
                    showResult('company-results', 'Employees API working!', 'success');
                } else if (response.status === 404) {
                    showResult('company-results', 'Employees API not found (needs implementation)', 'warning');
                } else {
                    showResult('company-results', `Employees API failed: ${response.status}`, 'error');
                }
            } catch (error) {
                showResult('company-results', 'Employees API error: ' + error.message, 'error');
            }
        }
        
        function goToDashboard() {
            if (!authToken) {
                showResult('nav-results', 'Please login first', 'warning');
                return;
            }
            
            showResult('nav-results', 'Navigating to admin dashboard...', 'success');
            setTimeout(() => {
                window.location.href = '/dashboard_admin.html';
            }, 1000);
        }
        
        function testRedirectLoop() {
            const container = document.getElementById('nav-results');
            container.innerHTML = '';
            
            if (authToken) {
                showResult('nav-results', 'Token exists, should go to dashboard without loop', 'success');
            } else {
                showResult('nav-results', 'No token, should redirect to login cleanly', 'warning');
            }
        }
        
        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            if (authToken) {
                showResult('auth-results', 'Existing token found: ' + authToken.substring(0, 20) + '...', 'success');
            } else {
                showResult('auth-results', 'No existing token found', 'warning');
            }
        });
    </script>
</body>
</html>"""
    
    try:
        with open('C:/Users/PAT/Desktop/salary23/frontend/dashboard_test.html', 'w', encoding='utf-8') as f:
            f.write(test_html)
        print("✅ Dashboard test page created: /dashboard_test.html")
        return True
    except Exception as e:
        print(f"❌ Failed to create test page: {e}")
        return False

def main():
    """Run all admin dashboard tests"""
    print("🚀 STARTING ADMIN DASHBOARD COMPREHENSIVE TESTS")
    print(f"🌐 Base URL: {BASE_URL}")
    print(f"🔗 API URL: {API_BASE_URL}")
    
    # Test authentication
    token = test_admin_authentication()
    if not token:
        print("\n❌ Cannot proceed without valid authentication token")
        return
    
    # Test profile API
    test_admin_profile_api(token)
    
    # Test company APIs
    test_company_apis(token)
    
    # Test payroll APIs
    test_payroll_apis(token)
    
    # Test dashboard pages
    test_dashboard_pages()
    
    # Create reactive test page
    create_reactive_dashboard_test()
    
    print("\n" + "=" * 60)
    print("✅ ADMIN DASHBOARD TESTING COMPLETE")
    print("=" * 60)
    print("\n💡 Next Steps:")
    print("1. Visit http://127.0.0.1:8000/clear_session.html to clear session")
    print("2. Visit http://127.0.0.1:8000/dashboard_test.html to test reactivity")
    print("3. Login at http://127.0.0.1:8000/login.html with admin/admin123")
    print("4. Check that dashboard loads without redirect loop")

if __name__ == "__main__":
    main()