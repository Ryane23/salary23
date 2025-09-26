#!/usr/bin/env python3
"""
Login Form Role Dropdown Test
Tests that the role dropdown is working properly and role validation is functioning
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

def test_role_dropdown_validation():
    """Test role dropdown validation for all combinations"""
    print("🔍 TESTING ROLE DROPDOWN VALIDATION")
    print("=" * 60)
    
    # Test cases: [username, password, selected_role, expected_result]
    test_cases = [
        # Valid role matches
        ["admin", "admin123", "admin", "✅ SUCCESS"],
        ["hr_user", "hr123", "hr", "✅ SUCCESS"],
        ["director", "director123", "director", "✅ SUCCESS"],
        
        # Invalid role matches (should fail)
        ["admin", "admin123", "hr", "🚫 ROLE_MISMATCH"],
        ["admin", "admin123", "director", "🚫 ROLE_MISMATCH"],
        ["hr_user", "hr123", "admin", "🚫 ROLE_MISMATCH"],
        ["hr_user", "hr123", "director", "🚫 ROLE_MISMATCH"],
        ["director", "director123", "admin", "🚫 ROLE_MISMATCH"],
        ["director", "director123", "hr", "🚫 ROLE_MISMATCH"],
        
        # Invalid credentials
        ["wrong_user", "wrong_pass", "admin", "❌ INVALID_CREDS"],
        
        # Missing role (empty string)
        ["admin", "admin123", "", "⚠️  MISSING_ROLE"],
    ]
    
    results = []
    
    for i, (username, password, role, expected) in enumerate(test_cases, 1):
        print(f"\n{i:2d}. Testing: {username} + {role if role else 'NO_ROLE'}")
        print("-" * 40)
        
        # Prepare request data
        login_data = {
            "username": username,
            "password": password,
        }
        
        # Only add role if it's not empty (to test missing role scenario)
        if role:
            login_data["role"] = role
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/users/login/",
                json=login_data,
                timeout=10
            )
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    user_info = data['data']['user']
                    actual_result = "✅ SUCCESS"
                    print(f"   Result: LOGIN SUCCESSFUL")
                    print(f"   User: {user_info['username']} (Role: {user_info['role']})")
                else:
                    actual_result = "❌ LOGIN_FAILED"
                    print(f"   Result: LOGIN FAILED - {data.get('message')}")
                    
            elif response.status_code == 403:
                data = response.json()
                actual_result = "🚫 ROLE_MISMATCH"
                print(f"   Result: ROLE MISMATCH - {data.get('message')}")
                
            elif response.status_code == 401:
                data = response.json()
                actual_result = "❌ INVALID_CREDS"
                print(f"   Result: INVALID CREDENTIALS - {data.get('message')}")
                
            elif response.status_code == 400:
                data = response.json()
                actual_result = "⚠️  MISSING_ROLE"
                print(f"   Result: BAD REQUEST - {data.get('message')}")
                print(f"   Errors: {data.get('errors', {})}")
                
            else:
                actual_result = f"❓ UNEXPECTED_{response.status_code}"
                print(f"   Result: UNEXPECTED STATUS - {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Raw: {response.text}")
            
            # Check if result matches expectation
            if expected.split()[0] == actual_result.split()[0]:  # Compare emoji/status part
                print(f"   ✅ Expected: {expected} | Got: {actual_result}")
                results.append(True)
            else:
                print(f"   ❌ Expected: {expected} | Got: {actual_result}")
                results.append(False)
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 ROLE DROPDOWN TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Tests Passed: {passed}/{total}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Role dropdown validation is working perfectly!")
    elif passed >= total * 0.8:
        print("✅ MOSTLY WORKING! Role dropdown validation is mostly functional.")
    else:
        print("❌ NEEDS FIXING! Role dropdown validation has significant issues.")
    
    return passed == total

def test_frontend_dropdown_accessibility():
    """Test that the dropdown HTML is properly served"""
    print("\n🌐 TESTING FRONTEND DROPDOWN ACCESSIBILITY")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/login.html")
        
        if response.status_code == 200:
            html_content = response.text
            
            # Check for dropdown elements
            checks = [
                ('Role dropdown exists', '<select id="role"' in html_content),
                ('Admin option exists', '<option value="admin">Admin</option>' in html_content),
                ('HR option exists', '<option value="hr">HR Manager</option>' in html_content),
                ('Director option exists', '<option value="director">Director</option>' in html_content),
                ('Required attribute', 'required' in html_content and 'role' in html_content),
                ('Form select class', 'form-select' in html_content),
            ]
            
            print("Frontend Dropdown Checks:")
            all_passed = True
            for check_name, result in checks:
                status = "✅" if result else "❌"
                print(f"   {status} {check_name}")
                if not result:
                    all_passed = False
            
            if all_passed:
                print("\n✅ Frontend dropdown is properly implemented!")
            else:
                print("\n❌ Frontend dropdown has missing elements!")
                
            return all_passed
            
        else:
            print(f"❌ Cannot access login page: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Exception accessing login page: {e}")
        return False

if __name__ == "__main__":
    print("🧪 LOGIN FORM ROLE DROPDOWN COMPREHENSIVE TEST")
    print("Testing both frontend implementation and backend validation")
    print("=" * 80)
    
    # Test frontend implementation
    frontend_ok = test_frontend_dropdown_accessibility()
    
    # Test backend validation
    backend_ok = test_role_dropdown_validation()
    
    print("\n" + "=" * 80)
    print("🎯 OVERALL TEST SUMMARY")
    print("=" * 80)
    
    if frontend_ok and backend_ok:
        print("🎉 COMPLETE SUCCESS! Role dropdown is fully functional!")
        print("✅ Frontend HTML implementation: WORKING")
        print("✅ Backend role validation: WORKING")
    elif backend_ok:
        print("⚠️  PARTIAL SUCCESS! Backend validation works but frontend may have issues.")
        print("❌ Frontend HTML implementation: NEEDS CHECK")
        print("✅ Backend role validation: WORKING")
    elif frontend_ok:
        print("⚠️  PARTIAL SUCCESS! Frontend exists but backend validation has issues.")
        print("✅ Frontend HTML implementation: WORKING")
        print("❌ Backend role validation: NEEDS FIXING")
    else:
        print("❌ CRITICAL ISSUES! Both frontend and backend need attention.")
        print("❌ Frontend HTML implementation: NEEDS FIXING")
        print("❌ Backend role validation: NEEDS FIXING")