#!/usr/bin/env python3
"""
Simulate HR Dashboard Loading Sequence
Test exactly what happens when HR dashboard loads
"""
import requests
import json
from urllib.parse import urljoin

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

def simulate_hr_dashboard_loading():
    """Simulate the exact sequence that happens when HR dashboard loads"""
    print("🔄 SIMULATING HR DASHBOARD LOADING SEQUENCE")
    print("=" * 70)
    
    # Step 1: HR Login (what happens in login.html)
    print("1. HR Login (login.html)...")
    login_response = requests.post(f"{API_BASE_URL}/users/login/", 
                                 json={'username': 'hr_user', 'password': 'hr123', 'role': 'hr'})
    
    if login_response.status_code != 200:
        print(f"   ❌ Login failed: {login_response.status_code}")
        return
    
    data = login_response.json()
    token = data['data']['access']
    user_info = data['data']['user']
    print(f"   ✅ Login successful: {user_info['username']} ({user_info['role']})")
    
    # Step 2: Token verification (what login.html does before redirect)
    print("\n2. Token verification (login.html auto-redirect check)...")
    headers = {'Authorization': f'Bearer {token}'}
    profile_response = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers)
    print(f"   Profile check status: {profile_response.status_code}")
    
    if profile_response.status_code != 200:
        print(f"   ❌ Profile check failed, this would prevent redirect")
        return
    
    print(f"   ✅ Profile check successful, would redirect to dashboard")
    
    # Step 3: Dashboard HTML load
    print("\n3. Dashboard HTML loading...")
    dashboard_response = requests.get(f"{BASE_URL}/dashboard_hr.html")
    print(f"   Dashboard HTML status: {dashboard_response.status_code}")
    
    # Step 4: Dashboard initialization (what dashboard_hr.html DOMContentLoaded does)
    print("\n4. Dashboard initialization sequence...")
    
    # 4a: Token check (dashboard does this first)
    print("   4a. Dashboard token check...")
    profile_response2 = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers)
    print(f"       Profile status: {profile_response2.status_code}")
    
    # 4b: Load user profile (loadUserProfile function)
    print("   4b. Load user profile...")
    if profile_response2.status_code == 200:
        profile_data = profile_response2.json()
        print(f"       ✅ User profile loaded: {profile_data['data']['user']['role']}")
    
    # 4c: Load employees (loadEmployees function)
    print("   4c. Load employees...")
    employees_response = requests.get(f"{API_BASE_URL}/payroll/employees/", headers=headers)
    print(f"       Employees status: {employees_response.status_code}")
    
    if employees_response.status_code == 200:
        employees = employees_response.json()
        print(f"       ✅ Employees loaded: {len(employees)} employees")
    else:
        print(f"       ❌ Employees load failed: {employees_response.text[:200]}")
    
    # Step 5: Check if any scripts might be making additional calls
    print("\n5. Checking for potential additional API calls...")
    
    # Check main.js global initialization
    print("   5a. Checking if main.js makes any automatic calls...")
    
    # We know from the debug that these endpoints cause 403:
    problematic_endpoints = [
        '/api/company/company/',
        '/api/company/bank-details/',
        '/api/company/balance/'
    ]
    
    for endpoint in problematic_endpoints:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        if response.status_code == 403:
            print(f"       ❌ 403 ERROR on {endpoint}")
            print(f"          This could be the source of the uncaught promise rejection!")
            
            # Check if this endpoint might be called automatically
            if 'company' in endpoint:
                print(f"          This looks like a company-related call that HR can't access")
    
    print("\n" + "=" * 70)
    print("🎯 ANALYSIS COMPLETE")
    print("\nThe 403 error is likely coming from automatic company endpoint calls")
    print("that the HR dashboard or main.js is trying to make, but HR users don't")
    print("have permission to access these company management endpoints.")
    
    return token

def find_company_api_calls():
    """Look for any JavaScript code that might be calling company endpoints"""
    print("\n🔍 SEARCHING FOR COMPANY API CALLS IN JAVASCRIPT...")
    print("=" * 70)
    
    # Check if any of the JavaScript might be calling company endpoints
    # This would need to be done by examining the actual JS execution
    
    print("Potential sources of company API calls:")
    print("1. Automatic dashboard initialization")  
    print("2. Global JavaScript event handlers")
    print("3. Async functions triggered by DOM events")
    print("4. Third-party scripts or libraries")
    print("\nTo identify the exact source, we need to:")
    print("- Check browser console for the full error stack trace")
    print("- Look for any setTimeout/setInterval calls")
    print("- Check for event listeners that might trigger API calls")

if __name__ == "__main__":
    token = simulate_hr_dashboard_loading()
    find_company_api_calls()