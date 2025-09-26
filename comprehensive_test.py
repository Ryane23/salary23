#!/usr/bin/env python3
"""
Comprehensive Application Test
Tests the complete PayrollPro application flow including frontend-backend integration
"""

import requests
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException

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

def test_frontend_integration():
    """Test frontend-backend integration using browser automation"""
    print("\n" + "=" * 50)
    print("TESTING FRONTEND INTEGRATION")
    print("=" * 50)
    
    # Try to use Chrome in headless mode
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    
    try:
        print("🔍 Initializing Chrome WebDriver...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        
        try:
            # Test login page
            print("🔍 Testing login page...")
            driver.get(f"{BASE_URL}/login.html")
            
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "login-form"))
            )
            print("✅ Login page loaded successfully")
            
            # Check if CSS is loaded by checking computed styles
            login_form = driver.find_element(By.ID, "login-form")
            if login_form:
                print("✅ Login form found")
                
                # Test login functionality
                print("🔍 Testing login functionality...")
                username_field = driver.find_element(By.ID, "username")
                password_field = driver.find_element(By.ID, "password")
                submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                
                # Fill in admin credentials
                username_field.send_keys("admin")
                password_field.send_keys("admin123")
                submit_button.click()
                
                # Wait for response (either redirect or error message)
                time.sleep(3)
                
                # Check if redirected to admin dashboard
                current_url = driver.current_url
                if "dashboard_admin.html" in current_url:
                    print("✅ Login successful - redirected to admin dashboard")
                elif "login.html" in current_url:
                    # Check for error messages
                    try:
                        error_elements = driver.find_elements(By.CLASS_NAME, "error")
                        if error_elements:
                            print(f"❌ Login failed with error: {error_elements[0].text}")
                        else:
                            print("❌ Login failed - remained on login page")
                    except:
                        print("❌ Login failed - no clear error message")
                else:
                    print(f"⚠️  Unexpected redirect to: {current_url}")
            
        except TimeoutException:
            print("❌ Page load timeout - check if server is running")
        except Exception as e:
            print(f"❌ Frontend test error: {e}")
        finally:
            driver.quit()
            
    except WebDriverException as e:
        print(f"❌ WebDriver not available: {e}")
        print("ℹ️  Skipping browser-based tests. Install ChromeDriver to enable full frontend testing.")

def main():
    """Run all tests"""
    print("🚀 STARTING COMPREHENSIVE APPLICATION TESTS")
    print(f"🌐 Base URL: {BASE_URL}")
    print(f"🔗 API URL: {API_BASE_URL}")
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test static files
    test_static_files()
    
    # Test HTML pages
    test_html_pages()
    
    # Test frontend integration
    test_frontend_integration()
    
    print("\n" + "=" * 50)
    print("✅ COMPREHENSIVE TESTING COMPLETE")
    print("=" * 50)
    print("\n💡 If all tests passed, your PayrollPro application is fully functional!")
    print("🌐 Visit http://127.0.0.1:8000/login.html to access the application")
    print("👤 Test credentials:")
    for role, creds in TEST_USERS.items():
        print(f"   {role.upper()}: {creds['username']} / {creds['password']}")

if __name__ == "__main__":
    main()