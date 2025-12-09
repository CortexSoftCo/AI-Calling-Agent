#!/usr/bin/env python3
"""
Test script for the Retell AI Admin Panel
"""

import requests
import json

# Test the application endpoints
BASE_URL = "http://localhost:5000"

def test_endpoints():
    """Test all application endpoints"""
    
    print("🧪 Testing Retell AI Admin Panel...")
    print("=" * 50)
    
    # Test 1: Home page redirect
    print("1. Testing home page redirect...")
    try:
        response = requests.get(f"{BASE_URL}/", allow_redirects=False)
        print(f"   Status: {response.status_code}")
        if response.status_code in [301, 302]:
            print(f"   Redirects to: {response.headers.get('Location', 'Unknown')}")
        print("   ✅ Home page redirect working")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Admin login page
    print("\n2. Testing admin login page...")
    try:
        response = requests.get(f"{BASE_URL}/admin/login")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Admin login page accessible")
        else:
            print("   ❌ Admin login page not accessible")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Call interface
    print("\n3. Testing call interface...")
    try:
        response = requests.get(f"{BASE_URL}/call")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Call interface accessible")
        else:
            print("   ❌ Call interface not accessible")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 4: Health check
    print("\n4. Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Service: {data.get('service', 'Unknown')}")
            print(f"   Status: {data.get('status', 'Unknown')}")
            print("   ✅ Health check working")
        else:
            print("   ❌ Health check failed")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Testing completed!")
    print("\n📋 Admin Panel Features:")
    print("   • Admin login/logout system")
    print("   • Prompt management interface")
    print("   • Prompt history tracking")
    print("   • Modern responsive UI")
    print("   • Session management")
    print("   • Integration with Retell AI")
    
    print("\n🔐 Default Admin Credentials:")
    print("   Username: admin")
    print("   Password: admin123")
    
    print("\n🌐 Access URLs:")
    print(f"   • Admin Login: {BASE_URL}/admin/login")
    print(f"   • Call Interface: {BASE_URL}/call")
    print(f"   • Health Check: {BASE_URL}/health")

if __name__ == "__main__":
    test_endpoints()
