#!/usr/bin/env python3
"""
Test signup API to debug the 400 error
"""

import requests
import json

def test_signup():
    url = "http://localhost:8000/api/users/signup/"
    
    # Test data matching what the form sends
    test_data = {
        "username": "ryan",
        "email": "ryan@example.com",
        "password": "fominyen",
        "password_confirm": "fominyen",
        "role": "hr",
        "department": "engineering",
        "first_name": "ryan",
        "last_name": "erick"
    }
    
    print("Testing signup with data:")
    print(json.dumps(test_data, indent=2))
    
    try:
        response = requests.post(url, json=test_data)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 400:
            data = response.json()
            print("\nValidation errors:")
            if 'errors' in data:
                for field, errors in data['errors'].items():
                    print(f"  {field}: {errors}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_signup()