#!/usr/bin/env python3
"""
Debug HR Login Flow
Test to identify where the 403 error is coming from
"""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

# HR Test credentials  
HR_CREDENTIALS = {
    'username': 'hr_user',
    'password': 'hr123',
    'role': 'hr'
}

def test_hr_login_sequence():
    """Test the complete HR login sequence to find the 403 error"""
    print("🔍 DEBUGGING HR LOGIN FLOW")
    print("=" * 60)
    
    # Step 1: Login
    print("1. Testing HR Login...")
    try:
        response = requests.post(f"{API_BASE_URL}/users/login/", json=HR_CREDENTIALS)
        print(f"   Login Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ Login failed: {response.text}")
            return
            
        data = response.json()
        if not data.get('success'):
            print(f"   ❌ Login unsuccessful: {data}")
            return
            
        token = data['data']['access']
        user_info = data['data']['user']
        print(f"   ✅ Login successful for: {user_info['username']} ({user_info['role']})")
        
    except Exception as e:
        print(f"   ❌ Login exception: {e}")
        return
    
    # Step 2: Test Profile Access (what dashboard does first)
    print("\n2. Testing Profile Access...")
    try:
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers)
        print(f"   Profile Status: {response.status_code}")
        
        if response.status_code == 403:
            print(f"   ❌ 403 Error on Profile: {response.text}")
            return
        elif response.status_code != 200:
            print(f"   ⚠️  Profile issue: {response.text}")
        else:
            print(f"   ✅ Profile access successful")
            
    except Exception as e:
        print(f"   ❌ Profile exception: {e}")
    
    # Step 3: Test Employee Data Access (dashboard loads this)
    print("\n3. Testing Employee Data Access...")
    try:
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get(f"{API_BASE_URL}/payroll/employees/", headers=headers)
        print(f"   Employee Data Status: {response.status_code}")
        
        if response.status_code == 403:
            print(f"   ❌ 403 Error on Employee Data: {response.text}")
        elif response.status_code != 200:
            print(f"   ⚠️  Employee data issue: {response.text}")
        else:
            data = response.json()
            print(f"   ✅ Employee data access successful ({len(data)} employees)")
            
    except Exception as e:
        print(f"   ❌ Employee data exception: {e}")
    
    # Step 4: Test Dashboard HTML Access
    print("\n4. Testing Dashboard HTML Access...")
    try:
        response = requests.get(f"{BASE_URL}/dashboard_hr.html")
        print(f"   Dashboard HTML Status: {response.status_code}")
        
        if response.status_code == 403:
            print(f"   ❌ 403 Error on Dashboard HTML")
        elif response.status_code != 200:
            print(f"   ⚠️  Dashboard HTML issue: {response.status_code}")
        else:
            print(f"   ✅ Dashboard HTML accessible")
            
    except Exception as e:
        print(f"   ❌ Dashboard HTML exception: {e}")
    
    # Step 5: Test Token Validation (similar to login page auto-check)
    print("\n5. Testing Token Validation (Login Page Auto-Check)...")
    try:
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers)
        print(f"   Token Validation Status: {response.status_code}")
        
        if response.status_code == 403:
            print(f"   ❌ 403 Error on Token Validation")
            print(f"   Response: {response.text[:200]}")
        elif response.status_code != 200:
            print(f"   ⚠️  Token validation issue: {response.text[:200]}")
        else:
            print(f"   ✅ Token validation successful")
            
    except Exception as e:
        print(f"   ❌ Token validation exception: {e}")
    
    # Step 6: Check for any other API endpoints that might be called
    print("\n6. Testing Other Potential API Calls...")
    
    # Check payroll endpoint
    try:
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get(f"{API_BASE_URL}/payroll/payroll/", headers=headers)
        print(f"   Payroll Status: {response.status_code}")
        
        if response.status_code == 403:
            print(f"   ❌ 403 Error on Payroll endpoint")
        
    except Exception as e:
        print(f"   ❌ Payroll exception: {e}")
    
    # Check company endpoint
    try:
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get(f"{API_BASE_URL}/company/company/", headers=headers)
        print(f"   Company Status: {response.status_code}")
        
        if response.status_code == 403:
            print(f"   ❌ 403 Error on Company endpoint")
        
    except Exception as e:
        print(f"   ❌ Company exception: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 DEBUGGING COMPLETE")
    print("Check the results above to identify where the 403 error occurs")

if __name__ == "__main__":
    test_hr_login_sequence()