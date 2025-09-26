#!/usr/bin/env python3
"""
Quick test script to verify the API fixes work properly.
Tests the new endpoints and verifies no double /api/ prefix issues.
"""

import requests
import json
import sys

# Test configuration
BASE_URL = "http://localhost:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/users/login/"

def test_login():
    """Test login functionality"""
    print("Testing login...")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(LOGIN_ENDPOINT, json=login_data)
        print(f"Login response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('data', {}).get('access')
            user = data.get('data', {}).get('user')
            print(f"Login successful! User: {user.get('username')}, Role: {user.get('role')}")
            return token
        else:
            print(f"Login failed: {response.text}")
            return None
            
    except Exception as e:
        print(f"Login error: {e}")
        return None

def test_endpoints(token):
    """Test the fixed endpoints"""
    if not token:
        print("No token available, skipping endpoint tests")
        return False
        
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test endpoints that were failing
    endpoints_to_test = [
        "/api/company/company/",
        "/api/company/bank-details/",
        "/api/company/balance/",
        "/api/admin/system-stats/",
        "/api/users/",
        "/api/company/departments/",
        "/api/company/employees/"
    ]
    
    success_count = 0
    total_count = len(endpoints_to_test)
    
    for endpoint in endpoints_to_test:
        try:
            url = f"{BASE_URL}{endpoint}"
            print(f"Testing: {url}")
            
            response = requests.get(url, headers=headers)
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                success_count += 1
                print(f"  ✓ Success")
            elif response.status_code == 404:
                print(f"  ✗ Not Found (404)")
            elif response.status_code == 403:
                print(f"  ✗ Forbidden (403)")
            else:
                print(f"  ✗ Error: {response.status_code}")
                
        except Exception as e:
            print(f"  ✗ Exception: {e}")
    
    print(f"\nResults: {success_count}/{total_count} endpoints working")
    return success_count == total_count

def main():
    """Main test function"""
    print("=== API Fix Verification Test ===")
    print("Testing the fixes for double /api/ prefix and missing endpoints\n")
    
    # Test login
    token = test_login()
    
    if not token:
        print("Cannot proceed without valid authentication")
        sys.exit(1)
    
    print("\n" + "="*50)
    print("Testing Fixed Endpoints")
    print("="*50)
    
    # Test endpoints
    all_working = test_endpoints(token)
    
    print("\n" + "="*50)
    print("Test Summary")
    print("="*50)
    
    if all_working:
        print("✅ All API endpoints are working correctly!")
        print("✅ No more double /api/ prefix issues")
        print("✅ Dashboard should now load without errors")
    else:
        print("❌ Some endpoints are still failing")
        print("❌ Dashboard may still have issues")
    
    return 0 if all_working else 1

if __name__ == "__main__":
    sys.exit(main())