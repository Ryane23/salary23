#!/usr/bin/env python3
"""
Test Authentication Fix
Quick test to verify login and profile API endpoints work correctly
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = f"{BASE_URL}/api"

def test_authentication_fix():
    print("=== Testing Authentication Fix ===\n")
    
    # Test 1: Login
    print("1. Testing Login API...")
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{API_BASE_URL}/users/login/", json=login_data, timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                token = data['data']['access']
                user_info = data['data']['user']
                print(f"   ✅ Login successful!")
                print(f"   User: {user_info['username']} ({user_info['role']})")
                print(f"   Token: {token[:50]}...")
                
                # Test 2: Profile with token
                print("\n2. Testing Profile API with token...")
                headers = {"Authorization": f"Bearer {token}"}
                profile_response = requests.get(f"{API_BASE_URL}/users/profile/", headers=headers, timeout=10)
                
                print(f"   Status Code: {profile_response.status_code}")
                
                if profile_response.status_code == 200:
                    profile_data = profile_response.json()
                    if profile_data.get('success'):
                        user = profile_data['data']['user']
                        print(f"   ✅ Profile retrieved successfully!")
                        print(f"   Profile: {user['username']} ({user['role']})")
                        print(f"   Email: {user.get('email', 'N/A')}")
                        print(f"   Department: {user.get('department', 'N/A')}")
                        
                        print("\n🎉 AUTHENTICATION FIX SUCCESSFUL!")
                        print("✅ Login returns JWT token")
                        print("✅ Profile endpoint accepts Bearer token")
                        print("✅ No 401 Unauthorized errors")
                        return True
                    else:
                        print(f"   ❌ Profile API failed: {profile_data.get('message')}")
                        return False
                else:
                    print(f"   ❌ Profile API failed: HTTP {profile_response.status_code}")
                    try:
                        error_data = profile_response.json()
                        print(f"   Error: {error_data}")
                    except:
                        print(f"   Error: {profile_response.text}")
                    return False
            else:
                print(f"   ❌ Login failed: {data.get('message')}")
                return False
        else:
            print(f"   ❌ Login failed: HTTP {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {error_data}")
            except:
                print(f"   Error: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request error: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_authentication_fix()
    if success:
        print("\n" + "="*50)
        print("🎯 NEXT STEPS:")
        print("1. Your login.html should now work correctly")
        print("2. All API calls will include Bearer token automatically")
        print("3. No more 401 Unauthorized errors for authenticated users")
        print("4. Dashboard should load without redirect loops")
        print("="*50)
    else:
        print("\n❌ Authentication still has issues. Check server logs.")