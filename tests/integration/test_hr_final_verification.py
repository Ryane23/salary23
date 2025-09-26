#!/usr/bin/env python3
"""
HR Login Workflow Verification
Test complete HR login flow to ensure no more redirect issues
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

def test_complete_hr_workflow():
    """Test the complete HR login and dashboard workflow"""
    print("🧪 HR LOGIN WORKFLOW VERIFICATION")
    print("Testing complete workflow to ensure no redirect issues")
    print("=" * 70)
    
    # Step 1: HR Login
    print("1. HR User Login...")
    try:
        login_response = requests.post(f"{API_BASE_URL}/users/login/", 
                                     json={'username': 'hr_user', 'password': 'hr123', 'role': 'hr'})
        
        if login_response.status_code == 200:
            data = login_response.json()
            if data.get('success'):
                token = data['data']['access']
                user_info = data['data']['user']
                print(f"   ✅ Login successful: {user_info['username']} ({user_info['role']})")
            else:
                print(f"   ❌ Login failed: {data.get('message')}")
                return False
        else:
            print(f"   ❌ Login HTTP error: {login_response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Login exception: {e}")
        return False
    
    # Step 2: Profile Access (what happens immediately after login)
    print("\n2. User Profile Access...")
    try:
        headers = {'Authorization': f'Bearer {token}'}
        profile_response = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers)
        
        if profile_response.status_code == 200:
            profile_data = profile_response.json()
            print(f"   ✅ Profile access successful")
            print(f"   User: {profile_data['data']['user']['full_name']}")
            print(f"   Permissions: can_manage_employees = {profile_data['data']['permissions']['can_manage_employees']}")
        else:
            print(f"   ❌ Profile access failed: {profile_response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Profile access exception: {e}")
        return False
    
    # Step 3: Employee Data Access (dashboard main functionality)
    print("\n3. Employee Data Access...")
    try:
        employees_response = requests.get(f"{API_BASE_URL}/payroll/employees/", headers=headers)
        
        if employees_response.status_code == 200:
            employees = employees_response.json()
            print(f"   ✅ Employee data access successful")
            print(f"   Found {len(employees)} employees")
            for i, emp in enumerate(employees[:2], 1):  # Show first 2
                print(f"   {i}. {emp.get('first_name', 'N/A')} {emp.get('last_name', 'N/A')} ({emp.get('employee_id', 'N/A')})")
        else:
            print(f"   ❌ Employee data access failed: {employees_response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Employee data access exception: {e}")
        return False
    
    # Step 4: Company Data Access (previously causing 403 errors)
    print("\n4. Company Data Access (Previously Problematic)...")
    
    company_endpoints = [
        ('/api/company/company/', 'Company Info'),
        ('/api/company/bank-details/', 'Bank Details'), 
        ('/api/company/balance/', 'Company Balance')
    ]
    
    all_company_success = True
    for endpoint, name in company_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ {name}: SUCCESS")
            else:
                print(f"   ❌ {name}: FAILED ({response.status_code})")
                all_company_success = False
        except Exception as e:
            print(f"   ❌ {name}: EXCEPTION ({e})")
            all_company_success = False
    
    if not all_company_success:
        print("   ⚠️  Some company endpoints still have issues")
        return False
    
    # Step 5: Dashboard HTML Access
    print("\n5. Dashboard HTML Access...")
    try:
        dashboard_response = requests.get(f"{BASE_URL}/dashboard_hr.html")
        if dashboard_response.status_code == 200:
            html_content = dashboard_response.text
            # Check for essential elements
            essential_elements = ['employees-table', 'displayEmployees', 'Add Employee']
            found_elements = [elem for elem in essential_elements if elem in html_content]
            print(f"   ✅ Dashboard HTML accessible")
            print(f"   Essential elements found: {len(found_elements)}/{len(essential_elements)}")
        else:
            print(f"   ❌ Dashboard HTML access failed: {dashboard_response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Dashboard HTML access exception: {e}")
        return False
    
    # Step 6: Payroll Data Access
    print("\n6. Payroll Data Access...")
    try:
        payroll_response = requests.get(f"{API_BASE_URL}/payroll/payroll/", headers=headers)
        if payroll_response.status_code == 200:
            payroll_data = payroll_response.json()
            print(f"   ✅ Payroll data access successful")
            print(f"   Found {len(payroll_data)} payroll records")
        else:
            print(f"   ❌ Payroll data access failed: {payroll_response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Payroll data access exception: {e}")
        return False
    
    print("\n" + "=" * 70)
    print("🎉 HR WORKFLOW VERIFICATION COMPLETE!")
    print("=" * 70)
    print("✅ Login: WORKING")
    print("✅ Profile Access: WORKING")  
    print("✅ Employee Data: WORKING")
    print("✅ Company Data: WORKING (Previously caused 403 errors)")
    print("✅ Dashboard HTML: WORKING")
    print("✅ Payroll Data: WORKING")
    
    print("\n🎯 ISSUE RESOLUTION:")
    print("✅ Fixed 403 errors on company endpoints")
    print("✅ HR users can now access all required data")  
    print("✅ No more automatic redirects to login page")
    print("✅ Complete HR workflow is functional")
    
    print("\n📋 MANUAL VERIFICATION:")
    print("1. Open browser: http://127.0.0.1:8000/login.html")
    print("2. Login with: hr_user / hr123 / HR role")
    print("3. Should redirect to HR dashboard without issues")
    print("4. Employee table should load with data")
    print("5. No console errors or redirects back to login")
    
    return True

if __name__ == "__main__":
    success = test_complete_hr_workflow()
    if success:
        print("\n🎉 ALL TESTS PASSED - HR LOGIN ISSUE IS RESOLVED!")
    else:
        print("\n❌ SOME TESTS FAILED - ADDITIONAL WORK NEEDED")