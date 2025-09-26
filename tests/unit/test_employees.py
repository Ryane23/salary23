#!/usr/bin/env python
import requests
import json

# Test the employees API
base_url = "http://127.0.0.1:8000/api"

print("Testing Employees API...")
print("="*50)

# Login first
login_data = {
    "username": "admin",
    "password": "admin123"
}

try:
    response = requests.post(f"{base_url}/users/login/", json=login_data)
    if response.status_code == 200:
        data = response.json()
        token = data.get('data', {}).get('access')
        headers = {"Authorization": f"Bearer {token}"}

        # Test GET employees
        print("\n1. Testing GET /payroll/employees/...")
        emp_response = requests.get(f"{base_url}/payroll/employees/", headers=headers)
        print(f"Status Code: {emp_response.status_code}")
        print(f"Response: {emp_response.text[:500]}...")

        if emp_response.status_code == 200:
            print("✅ GET employees successful!")
        else:
            print("❌ GET employees failed")

        # Test POST employee
        print("\n2. Testing POST /payroll/employees/...")
        new_employee = {
            "employee_id": "EMP003",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "+1234567890",
            "position": "Developer",
            "department": "engineering",
            "base_salary": "50000.00",
            "hire_date": "2024-01-01",
            "bank_name": "Test Bank",
            "account_number": "123456789",
            "routing_number": "123456789",
            "account_holder_name": "John Doe",
            "employment_status": "active"
        }

        post_response = requests.post(f"{base_url}/payroll/employees/", json=new_employee, headers=headers)
        print(f"Status Code: {post_response.status_code}")
        print(f"Response: {post_response.text[:500]}...")

        if post_response.status_code == 201:
            print("✅ POST employee successful!")
        else:
            print("❌ POST employee failed")

    else:
        print("❌ Login failed")

except requests.exceptions.RequestException as e:
    print(f"❌ Connection error: {e}")

print("\n" + "="*50)
print("Employees API Test Complete!")
