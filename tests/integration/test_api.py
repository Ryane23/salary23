#!/usr/bin/env python
import requests
import json

# Test the API endpoints
base_url = "http://127.0.0.1:8000/api"

print("Testing PayrollPro API Endpoints...")
print("="*50)

# Test 1: Login API
print("\n1. Testing Login API...")
login_data = {
    "username": "admin",
    "password": "admin123"
}

try:
    response = requests.post(f"{base_url}/users/login/", json=login_data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text[:200]}...")
    
    if response.status_code == 200:
        data = response.json()
        token = data.get('data', {}).get('access')
        print(f"✅ Login successful! Token: {token[:50]}...")
        
        # Test 2: Profile API with token
        print("\n2. Testing Profile API...")
        headers = {"Authorization": f"Bearer {token}"}
        profile_response = requests.get(f"{base_url}/users/profile/", headers=headers)
        print(f"Status Code: {profile_response.status_code}")
        print(f"Response: {profile_response.text[:200]}...")
        
        if profile_response.status_code == 200:
            print("✅ Profile API working!")
        else:
            print("❌ Profile API failed")
    else:
        print("❌ Login failed")
        
except requests.exceptions.RequestException as e:
    print(f"❌ Connection error: {e}")

print("\n" + "="*50)
print("API Test Complete!")