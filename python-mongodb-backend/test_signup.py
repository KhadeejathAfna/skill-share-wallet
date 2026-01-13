"""
Simple script to test the signup endpoint.
Run this after starting your Flask server.
"""
import requests
import json

# Test data
test_user = {
    "firstname": "John",
    "lastname": "Doe",
    "email": "john.doe@example.com",
    "password": "testpassword123"
}

# Flask server URL (default port 5000)
url = "http://localhost:5000/signup"

try:
    print("Testing signup endpoint...")
    print(f"Sending request to: {url}")
    print(f"Data: {json.dumps(test_user, indent=2)}")
    
    response = requests.post(url, json=test_user)
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        print("\n✅ SUCCESS! User created. Check MongoDB Compass now!")
    else:
        print("\n❌ FAILED! Check the error message above.")
        
except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to Flask server.")
    print("Make sure Flask is running on http://localhost:5000")
except Exception as e:
    print(f"❌ ERROR: {e}")
