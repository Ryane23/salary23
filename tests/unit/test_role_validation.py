#!/usr/bin/env python3
"""
Test the updated login system with role validation
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

# Test cases for different roles
test_cases = [
    {
        'name': 'Admin user with admin role',
        'credentials': {'username': 'admin', 'password': 'admin123', 'role': 'admin'},
        'expected': 'success'
    },
    {
        'name': 'Admin user with wrong role (hr)',
        'credentials': {'username': 'admin', 'password': 'admin123', 'role': 'hr'},
        'expected': 'role_mismatch'
    },
    {
        'name': 'HR user with hr role (if exists)',
        'credentials': {'username': 'hr_user', 'password': 'hr123', 'role': 'hr'},
        'expected': 'success_or_not_exist'
    },
    {
        'name': 'Director user with director role (if exists)',
        'credentials': {'username': 'director', 'password': 'director123', 'role': 'director'},
        'expected': 'success_or_not_exist'
    }
]

def test_login_with_role_validation():
    """Test the updated login system"""
    print("=" * 60)
    print("TESTING UPDATED LOGIN SYSTEM WITH ROLE VALIDATION")
    print("=" * 60)
    
    success_count = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print("-" * 40)
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/users/login/",
                json=test_case['credentials'],
                timeout=10
            )
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    user_info = data['data']['user']
                    print(f"✅ Login successful!")
                    print(f"   User: {user_info['username']}")
                    print(f"   Role: {user_info['role']}")
                    print(f"   Role Display: {user_info.get('role_display', 'N/A')}")
                    
                    if test_case['expected'] in ['success', 'success_or_not_exist']:
                        success_count += 1
                        print("   ✅ Expected result: SUCCESS")
                    else:
                        print("   ⚠️  Unexpected success - should have failed role validation")
                else:
                    print(f"❌ Login failed: {data.get('message')}")
                    if test_case['expected'] == 'role_mismatch':
                        success_count += 1
                        print("   ✅ Expected result: ROLE MISMATCH")
                        
            elif response.status_code == 403:
                data = response.json()
                print(f"🚫 Access denied: {data.get('message')}")
                if test_case['expected'] == 'role_mismatch':
                    success_count += 1
                    print("   ✅ Expected result: ROLE MISMATCH")
                    
            elif response.status_code == 401:
                data = response.json()
                print(f"🔐 Authentication failed: {data.get('message')}")
                if test_case['expected'] == 'success_or_not_exist':
                    print("   ℹ️  User may not exist - this is acceptable")
                    success_count += 1
                    
            else:
                print(f"❌ Unexpected status code: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Raw response: {response.text}")
                    
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {success_count}/{len(test_cases)} tests passed")
    print("=" * 60)
    
    if success_count == len(test_cases):
        print("🎉 All tests passed! Role validation is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above.")
    
    return success_count == len(test_cases)

if __name__ == "__main__":
    test_login_with_role_validation()