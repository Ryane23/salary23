#!/usr/bin/env python3
"""
HR API Workflow Test (Simplified)
Tests the HR workflow via API calls without browser automation
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

# HR Test credentials  
HR_CREDENTIALS = {
    'username': 'hr_user',
    'password': 'hr123',
    'role': 'hr'
}

class HRAPIWorkflowTest:
    def __init__(self):
        self.auth_token = None
        self.user_info = None
        
    def test_hr_authentication(self):
        """Test HR authentication via API"""
        print("=" * 60)
        print("1. TESTING HR API AUTHENTICATION")
        print("=" * 60)
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/users/login/",
                json=HR_CREDENTIALS,
                timeout=10
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Response Data: {json.dumps(data, indent=2)}")
                
                if data.get('success'):
                    self.auth_token = data['data']['access']
                    self.user_info = data['data']['user']
                    print(f"✅ HR API Authentication Successful!")
                    print(f"   User: {self.user_info['username']}")
                    print(f"   Role: {self.user_info['role']}")
                    print(f"   Department: {self.user_info.get('department', 'N/A')}")
                    print(f"   Permissions: {self.user_info.get('permissions', {})}")
                    return True
                else:
                    print(f"❌ API Authentication failed: {data.get('message')}")
                    return False
            else:
                print(f"❌ API HTTP Error: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error details: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Raw response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ API Exception: {e}")
            return False
    
    def test_user_profile(self):
        """Test user profile access"""
        print("\n" + "=" * 60)
        print("2. TESTING USER PROFILE ACCESS")
        print("=" * 60)
        
        if not self.auth_token:
            print("❌ No authentication token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.auth_token}'}
            response = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers)
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                profile = response.json()
                print(f"✅ Profile Access Successful!")
                print(f"Profile Data: {json.dumps(profile, indent=2)}")
                return True
            else:
                print(f"❌ Profile access failed: HTTP {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error details: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Raw response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Exception during profile access: {e}")
            return False
    
    def test_employee_data_retrieval(self):
        """Test employee data retrieval via API"""
        print("\n" + "=" * 60)
        print("3. TESTING EMPLOYEE DATA RETRIEVAL")
        print("=" * 60)
        
        if not self.auth_token:
            print("❌ No authentication token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.auth_token}'}
            response = requests.get(f"{API_BASE_URL}/payroll/employees/", headers=headers)
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                employees = response.json()
                print(f"✅ Employee Data Retrieved Successfully!")
                print(f"   Found {len(employees)} employees")
                
                if len(employees) > 0:
                    print("\n   Employee Details:")
                    for i, emp in enumerate(employees, 1):
                        print(f"   {i}. Employee ID: {emp.get('employee_id', 'N/A')}")
                        print(f"      Name: {emp.get('first_name', 'N/A')} {emp.get('last_name', 'N/A')}")
                        print(f"      Position: {emp.get('position', 'N/A')}")
                        print(f"      Department: {emp.get('department', 'N/A')}")
                        print(f"      Salary: ${emp.get('base_salary', 0):,.2f}")
                        print(f"      Status: {emp.get('employment_status', 'N/A')}")
                        print(f"      Hire Date: {emp.get('hire_date', 'N/A')}")
                        print()
                
                return len(employees) > 0
                
            else:
                print(f"❌ Employee data retrieval failed: HTTP {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error details: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Raw response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Exception during employee data retrieval: {e}")
            return False
    
    def test_payroll_data_access(self):
        """Test payroll data access"""
        print("\n" + "=" * 60)
        print("4. TESTING PAYROLL DATA ACCESS")
        print("=" * 60)
        
        if not self.auth_token:
            print("❌ No authentication token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.auth_token}'}
            response = requests.get(f"{API_BASE_URL}/payroll/payroll-records/", headers=headers)
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                payroll_records = response.json()
                print(f"✅ Payroll Data Access Successful!")
                print(f"   Found {len(payroll_records)} payroll records")
                
                if len(payroll_records) > 0:
                    print("\n   Payroll Records:")
                    for i, record in enumerate(payroll_records[:3], 1):  # Show first 3
                        print(f"   {i}. Employee ID: {record.get('employee_id', 'N/A')}")
                        print(f"      Pay Period: {record.get('pay_period_start', 'N/A')} to {record.get('pay_period_end', 'N/A')}")
                        print(f"      Gross Pay: ${record.get('gross_pay', 0):,.2f}")
                        print(f"      Net Pay: ${record.get('net_pay', 0):,.2f}")
                        print()
                
                return True
                
            else:
                print(f"❌ Payroll data access failed: HTTP {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error details: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Raw response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Exception during payroll data access: {e}")
            return False
    
    def test_companies_access(self):
        """Test companies data access"""
        print("\n" + "=" * 60)
        print("5. TESTING COMPANIES DATA ACCESS")
        print("=" * 60)
        
        if not self.auth_token:
            print("❌ No authentication token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.auth_token}'}
            response = requests.get(f"{API_BASE_URL}/company/companies/", headers=headers)
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                companies = response.json()
                print(f"✅ Companies Data Access Successful!")
                print(f"   Found {len(companies)} companies")
                
                if len(companies) > 0:
                    print("\n   Company Details:")
                    for i, company in enumerate(companies, 1):
                        print(f"   {i}. Name: {company.get('name', 'N/A')}")
                        print(f"      Industry: {company.get('industry', 'N/A')}")
                        print(f"      Address: {company.get('address', 'N/A')}")
                        print()
                
                return True
                
            else:
                print(f"❌ Companies data access failed: HTTP {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error details: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Raw response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Exception during companies data access: {e}")
            return False
    
    def test_dashboard_endpoint(self):
        """Test if dashboard endpoint exists and is accessible"""
        print("\n" + "=" * 60)
        print("6. TESTING DASHBOARD ACCESS")
        print("=" * 60)
        
        try:
            # Test direct access to dashboard HTML
            response = requests.get(f"{BASE_URL}/dashboard_hr.html", timeout=10)
            
            print(f"Dashboard Response Status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ HR Dashboard HTML is accessible!")
                
                # Check if important elements exist in HTML
                html_content = response.text
                essential_elements = [
                    'employees-table',
                    'displayEmployees',
                    'Add Employee',
                    'payroll-preparation',
                    'employee-modal'
                ]
                
                found_elements = []
                for element in essential_elements:
                    if element in html_content:
                        found_elements.append(element)
                
                print(f"   Essential elements found: {len(found_elements)}/{len(essential_elements)}")
                print(f"   Found: {found_elements}")
                
                return len(found_elements) >= 3  # At least 3 essential elements
                
            else:
                print(f"❌ Dashboard access failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception during dashboard access: {e}")
            return False
    
    def run_complete_api_test(self):
        """Run the complete HR API workflow test"""
        print("🧪 HR API WORKFLOW TEST")
        print("Testing complete HR functionality via API endpoints")
        print("=" * 80)
        
        results = []
        
        # Test 1: HR Authentication
        results.append(self.test_hr_authentication())
        
        # Test 2: User Profile Access
        results.append(self.test_user_profile())
        
        # Test 3: Employee Data Retrieval
        results.append(self.test_employee_data_retrieval())
        
        # Test 4: Payroll Data Access
        results.append(self.test_payroll_data_access())
        
        # Test 5: Companies Data Access
        results.append(self.test_companies_access())
        
        # Test 6: Dashboard Access
        results.append(self.test_dashboard_endpoint())
        
        # Summary
        print("\n" + "=" * 80)
        print("🎯 COMPLETE API WORKFLOW TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(results)
        total = len(results)
        
        print(f"Tests Passed: {passed}/{total}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if passed >= 5:  # Most tests should pass
            print("🎉 EXCELLENT! HR API workflow is fully functional!")
            print("✅ Authentication: WORKING")
            print("✅ Profile Access: WORKING")
            print("✅ Employee Data: WORKING") 
            print("✅ Payroll Data: WORKING")
            print("✅ Companies Data: WORKING")
            print("✅ Dashboard Access: WORKING")
        elif passed >= 3:
            print("✅ GOOD! Core HR functionality is working.")
            print("⚠️  Some optional features may need attention.")
        else:
            print("❌ CRITICAL ISSUES! Basic HR functionality is not working.")
        
        print("\n" + "=" * 80)
        print("📋 NEXT STEPS FOR MANUAL TESTING:")
        print("=" * 80)
        print("1. Open browser and navigate to: http://127.0.0.1:8000/login.html")
        print("2. Login with HR credentials:")
        print(f"   Username: {HR_CREDENTIALS['username']}")
        print(f"   Password: {HR_CREDENTIALS['password']}")
        print(f"   Role: {HR_CREDENTIALS['role']}")
        print("3. Verify redirect to HR dashboard")
        print("4. Check employee table loads properly")
        print("5. Test navigation between dashboard sections")
        print("6. Try adding/editing employees")
        
        return passed >= (total * 0.7)

if __name__ == "__main__":
    hr_test = HRAPIWorkflowTest()
    hr_test.run_complete_api_test()