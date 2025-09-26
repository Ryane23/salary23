#!/usr/bin/env python3
"""
Simple Application Test
Tests the PayrollPro application API endpoints and static file serving
"""

import requests
import json

# Test configuration
BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

# Test credentials
TEST_USERS = {
    'admin': {'username': 'admin', 'password': 'admin123'},
    'hr': {'username': 'hr_user', 'password': 'hr123'},
    'director': {'username': 'director', 'password': 'director123'}
}

def test_api_endpoints():
    """Test all API endpoints"""
    print("=" * 50)
    print("TESTING API ENDPOINTS")
    print("=" * 50)
    
    # Test login endpoint
    for role, credentials in TEST_USERS.items():
        print(f"\n📋 Testing login for {role}...")
        try:
            response = requests.post(
                f"{API_BASE_URL}/users/login/",
                json=credentials,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print(f"✅ {role.upper()} login successful!")
                    token = data['data']['access']
                    
                    # Test profile endpoint
                    print(f"🔍 Testing profile endpoint for {role}...")
                    profile_response = requests.get(
                        f"{API_BASE_URL}/users/profile/",
                        headers={'Authorization': f'Bearer {token}'},
                        timeout=10
                    )
                    
                    if profile_response.status_code == 200:
                        profile_data = profile_response.json()
                        if profile_data.get('success'):
                            user_info = profile_data['data']['user']
                            print(f"✅ Profile retrieved: {user_info['username']} ({user_info['role']})")
                        else:
                            print(f"❌ Profile API failed: {profile_data.get('message')}")
                    else:
                        print(f"❌ Profile API failed: {profile_response.status_code}")
                        
                else:
                    print(f"❌ {role.upper()} login failed: {data.get('message')}")
            else:
                print(f"❌ {role.upper()} login failed: HTTP {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ {role.upper()} login error: {e}")

def test_static_files():
    """Test static file serving"""
    print("\n" + "=" * 50)
    print("TESTING STATIC FILES")
    print("=" * 50)
    
    static_files = [
        "/static/css/styles.css",
        "/static/js/main.js"
    ]
    
    for file_path in static_files:
        print(f"\n🔍 Testing {file_path}...")
        try:
            response = requests.get(f"{BASE_URL}{file_path}", timeout=10)
            if response.status_code == 200:
                print(f"✅ {file_path} served successfully ({len(response.content)} bytes)")
            else:
                print(f"❌ {file_path} failed: HTTP {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {file_path} error: {e}")

def test_html_pages():
    """Test HTML page serving"""
    print("\n" + "=" * 50)
    print("TESTING HTML PAGES")
    print("=" * 50)
    
    pages = [
        "/",
        "/login.html",
        "/signup.html",
        "/dashboard_admin.html",
        "/dashboard_hr.html",
        "/dashboard_director.html",
        "/employees.html"
    ]
    
    for page in pages:
        print(f"\n🔍 Testing {page}...")
        try:
            response = requests.get(f"{BASE_URL}{page}", timeout=10)
            if response.status_code == 200:
                # Check if CSS is properly linked
                if 'styles.css' in response.text:
                    print(f"✅ {page} served successfully with CSS links")
                else:
                    print(f"⚠️  {page} served but CSS link may be missing")
            else:
                print(f"❌ {page} failed: HTTP {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {page} error: {e}")

def test_company_api():
    """Test company-related API endpoints"""
    print("\n" + "=" * 50)
    print("TESTING COMPANY API ENDPOINTS")
    print("=" * 50)
    
    # Login as admin to get token
    try:
        response = requests.post(
            f"{API_BASE_URL}/users/login/",
            json=TEST_USERS['admin'],
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                token = data['data']['access']
                headers = {'Authorization': f'Bearer {token}'}
                
                # Test departments endpoint
                print("🔍 Testing departments endpoint...")
                dept_response = requests.get(
                    f"{API_BASE_URL}/company/departments/",
                    headers=headers,
                    timeout=10
                )
                
                if dept_response.status_code == 200:
                    print("✅ Departments API working!")
                else:
                    print(f"❌ Departments API failed: {dept_response.status_code}")
                
                # Test employees endpoint
                print("🔍 Testing employees endpoint...")
                emp_response = requests.get(
                    f"{API_BASE_URL}/company/employees/",
                    headers=headers,
                    timeout=10
                )
                
                if emp_response.status_code == 200:
                    print("✅ Employees API working!")
                else:
                    print(f"❌ Employees API failed: {emp_response.status_code}")
                    
            else:
                print("❌ Could not get admin token for company API tests")
        else:
            print("❌ Could not login as admin for company API tests")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Company API test error: {e}")

def main():
    """Run all tests"""
    print("🚀 STARTING APPLICATION TESTS")
    print(f"🌐 Base URL: {BASE_URL}")
    print(f"🔗 API URL: {API_BASE_URL}")
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test static files
    test_static_files()
    
    # Test HTML pages
    test_html_pages()
    
    # Test company API
    test_company_api()
    
    print("\n" + "=" * 50)
    print("✅ APPLICATION TESTING COMPLETE")
    print("=" * 50)
    print("\n💡 If all tests passed, your PayrollPro application is working correctly!")
    print("🌐 Visit http://127.0.0.1:8000/login.html to access the application")
    print("👤 Test credentials:")
    for role, creds in TEST_USERS.items():
        print(f"   {role.upper()}: {creds['username']} / {creds['password']}")
    print("\n🔧 To test the frontend interface:")
    print("   1. Open http://127.0.0.1:8000/login.html in your browser")
    print("   2. Login with any of the test credentials above")
    print("   3. Verify that you're redirected to the appropriate dashboard")
    print("   4. Check that CSS styles are loading properly")

if __name__ == "__main__":
    main()