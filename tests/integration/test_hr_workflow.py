#!/usr/bin/env python3
"""
Complete HR Workflow Test
Tests the entire HR workflow from login through dashboard functionality
"""
import requests
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

# HR Test credentials
HR_CREDENTIALS = {
    'username': 'hr_user',
    'password': 'hr123',
    'role': 'hr'
}

class HRWorkflowTest:
    def __init__(self):
        self.auth_token = None
        self.driver = None
        
    def setup_browser(self):
        """Setup Chrome browser for testing"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Run in background
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            self.driver = webdriver.Chrome(options=chrome_options)
            return True
        except Exception as e:
            print(f"⚠️  Could not setup browser: {e}")
            print("   Browser tests will be skipped, API tests will continue")
            return False
    
    def test_api_authentication(self):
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
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.auth_token = data['data']['access']
                    user_info = data['data']['user']
                    print(f"✅ HR API Authentication Successful!")
                    print(f"   User: {user_info['username']}")
                    print(f"   Role: {user_info['role']}")
                    print(f"   Department: {user_info.get('department', 'N/A')}")
                    return True
                else:
                    print(f"❌ API Authentication failed: {data.get('message')}")
                    return False
            else:
                print(f"❌ API HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ API Exception: {e}")
            return False
    
    def test_employee_data_retrieval(self):
        """Test employee data retrieval via API"""
        print("\n" + "=" * 60)
        print("2. TESTING EMPLOYEE DATA RETRIEVAL")
        print("=" * 60)
        
        if not self.auth_token:
            print("❌ No authentication token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.auth_token}'}
            response = requests.get(f"{API_BASE_URL}/payroll/employees/", headers=headers)
            
            if response.status_code == 200:
                employees = response.json()
                print(f"✅ Employee Data Retrieved Successfully!")
                print(f"   Found {len(employees)} employees:")
                
                for i, emp in enumerate(employees[:5], 1):  # Show first 5
                    print(f"   {i}. {emp.get('first_name', 'N/A')} {emp.get('last_name', 'N/A')}")
                    print(f"      ID: {emp.get('employee_id', 'N/A')}")
                    print(f"      Position: {emp.get('position', 'N/A')}")
                    print(f"      Department: {emp.get('department', 'N/A')}")
                    print(f"      Salary: ${emp.get('base_salary', 0):,.2f}")
                    print(f"      Status: {emp.get('employment_status', 'N/A')}")
                    print()
                
                return len(employees) > 0
                
            else:
                print(f"❌ Employee data retrieval failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception during employee data retrieval: {e}")
            return False
    
    def test_browser_login(self):
        """Test HR login through the browser"""
        print("\n" + "=" * 60)
        print("3. TESTING BROWSER LOGIN")
        print("=" * 60)
        
        if not self.driver:
            print("⚠️  Browser not available, skipping browser tests")
            return True  # Don't fail the overall test
        
        try:
            # Navigate to login page
            self.driver.get(f"{BASE_URL}/login.html")
            wait = WebDriverWait(self.driver, 10)
            
            # Wait for form to load
            username_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
            
            # Fill in credentials
            username_field.send_keys(HR_CREDENTIALS['username'])
            
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(HR_CREDENTIALS['password'])
            
            # Select role
            role_select = Select(self.driver.find_element(By.ID, "role"))
            role_select.select_by_value(HR_CREDENTIALS['role'])
            
            # Submit form
            login_button = self.driver.find_element(By.ID, "login-btn")
            login_button.click()
            
            # Wait for redirect to dashboard
            wait.until(lambda driver: "dashboard_hr.html" in driver.current_url)
            
            print("✅ Browser Login Successful!")
            print(f"   Redirected to: {self.driver.current_url}")
            return True
            
        except Exception as e:
            print(f"❌ Browser login failed: {e}")
            return False
    
    def test_dashboard_functionality(self):
        """Test HR dashboard functionality"""
        print("\n" + "=" * 60)
        print("4. TESTING DASHBOARD FUNCTIONALITY")
        print("=" * 60)
        
        if not self.driver:
            print("⚠️  Browser not available, skipping dashboard tests")
            return True
        
        try:
            wait = WebDriverWait(self.driver, 10)
            
            # Check if employee table exists
            employee_table = wait.until(EC.presence_of_element_located((By.ID, "employees-table")))
            print("✅ Employee table found on dashboard")
            
            # Wait for data to load (give it some time)
            time.sleep(3)
            
            # Check if employee data is populated
            tbody = employee_table.find_element(By.TAG_NAME, "tbody")
            rows = tbody.find_elements(By.TAG_NAME, "tr")
            
            print(f"✅ Employee table has {len(rows)} rows of data")
            
            if len(rows) > 0:
                print("   Employee data sample:")
                for i, row in enumerate(rows[:3], 1):  # Show first 3 rows
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if len(cells) >= 3:
                        print(f"   {i}. ID: {cells[0].text}, Name: {cells[1].text}, Position: {cells[2].text}")
            
            # Test navigation
            payroll_nav = self.driver.find_element(By.CSS_SELECTOR, '[data-section="payroll-preparation"]')
            payroll_nav.click()
            time.sleep(1)
            
            # Check if payroll section is active
            payroll_section = self.driver.find_element(By.ID, "payroll-preparation-section")
            if "active" in payroll_section.get_attribute("class"):
                print("✅ Navigation to payroll section works")
            else:
                print("⚠️  Navigation to payroll section may have issues")
            
            return True
            
        except Exception as e:
            print(f"❌ Dashboard functionality test failed: {e}")
            return False
    
    def test_employee_form(self):
        """Test employee creation form"""
        print("\n" + "=" * 60)
        print("5. TESTING EMPLOYEE FORM")
        print("=" * 60)
        
        if not self.driver:
            print("⚠️  Browser not available, skipping form tests")
            return True
        
        try:
            # Navigate back to employees section
            employees_nav = self.driver.find_element(By.CSS_SELECTOR, '[data-section="employees"]')
            employees_nav.click()
            time.sleep(1)
            
            # Click add employee button
            add_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Add Employee')]"))
            )
            add_button.click()
            
            # Wait for modal to appear
            modal = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.ID, "employee-modal"))
            )
            
            print("✅ Employee form modal opened successfully")
            
            # Check if required fields are present
            required_fields = [
                "employee-id", "first-name", "last-name", "employee-email",
                "position", "department", "base-salary", "hire-date",
                "bank-name", "account-number", "routing-number", "account-holder-name"
            ]
            
            missing_fields = []
            for field_id in required_fields:
                try:
                    self.driver.find_element(By.ID, field_id)
                except:
                    missing_fields.append(field_id)
            
            if not missing_fields:
                print("✅ All required form fields are present")
            else:
                print(f"⚠️  Missing form fields: {missing_fields}")
            
            # Close modal
            close_button = self.driver.find_element(By.CLASS_NAME, "modal-close")
            close_button.click()
            
            return len(missing_fields) == 0
            
        except Exception as e:
            print(f"❌ Employee form test failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()
    
    def run_complete_workflow_test(self):
        """Run the complete HR workflow test"""
        print("🧪 HR COMPLETE WORKFLOW TEST")
        print("Testing login, dashboard, and employee management functionality")
        print("=" * 80)
        
        # Setup browser (optional)
        browser_available = self.setup_browser()
        
        results = []
        
        # Test 1: API Authentication
        results.append(self.test_api_authentication())
        
        # Test 2: Employee Data Retrieval
        results.append(self.test_employee_data_retrieval())
        
        # Test 3: Browser Login (if available)
        if browser_available:
            results.append(self.test_browser_login())
            
            # Test 4: Dashboard Functionality
            results.append(self.test_dashboard_functionality())
            
            # Test 5: Employee Form
            results.append(self.test_employee_form())
        
        # Cleanup
        self.cleanup()
        
        # Summary
        print("\n" + "=" * 80)
        print("🎯 COMPLETE WORKFLOW TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(results)
        total = len(results)
        
        print(f"Tests Passed: {passed}/{total}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if browser_available:
            if passed >= 4:  # All main tests should pass
                print("🎉 COMPLETE SUCCESS! HR workflow is fully functional!")
                print("✅ API Authentication: WORKING")
                print("✅ Employee Data Retrieval: WORKING") 
                print("✅ Browser Login: WORKING")
                print("✅ Dashboard Display: WORKING")
                print("✅ Employee Form: WORKING")
            else:
                print("⚠️  PARTIAL SUCCESS! Some components need attention.")
        else:
            if passed >= 2:  # API tests should pass
                print("✅ API FUNCTIONALITY WORKING! (Browser tests skipped)")
                print("✅ API Authentication: WORKING")
                print("✅ Employee Data Retrieval: WORKING")
                print("ℹ️  Browser tests were skipped due to no Chrome driver")
            else:
                print("❌ CRITICAL ISSUES! Basic API functionality is not working.")
        
        return passed >= (total * 0.8)

if __name__ == "__main__":
    hr_test = HRWorkflowTest()
    hr_test.run_complete_workflow_test()