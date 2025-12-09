#!/usr/bin/env python3
"""
Test script for AI Call Manager functionality
"""

import requests
import json
import time

def test_configuration():
    """Test configuration endpoint"""
    print("🔧 Testing configuration...")
    try:
        response = requests.get('http://localhost:5000/api/config-check', timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Configuration check successful")
            print(f"   API Key: {data.get('retell_api_key', 'unknown')}")
            print(f"   Agent ID: {data.get('retell_agent_id', 'unknown')}")
            print(f"   API Connection: {data.get('api_connection', 'unknown')}")
            if data.get('agent_name'):
                print(f"   Agent Name: {data.get('agent_name')}")
            return data.get('api_connection') == 'success'
        else:
            print(f"❌ Configuration check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Configuration check error: {e}")
        return False

def test_health():
    """Test health endpoint"""
    print("\n🏥 Testing health endpoint...")
    try:
        response = requests.get('http://localhost:5000/health', timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check successful")
            print(f"   Status: {data.get('status', 'unknown')}")
            print(f"   Service: {data.get('service', 'unknown')}")
            print(f"   Features: {data.get('features', {})}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_call_interface():
    """Test call interface page"""
    print("\n📞 Testing call interface...")
    try:
        response = requests.get('http://localhost:5000/call', timeout=10)
        if response.status_code == 200:
            print("✅ Call interface accessible")
            return True
        else:
            print(f"❌ Call interface failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Call interface error: {e}")
        return False

def test_make_call(test_number="+1234567890"):
    """Test making a call (with a test number)"""
    print(f"\n📱 Testing call initiation to {test_number}...")
    try:
        response = requests.post('http://localhost:5000/make_call', 
                               data={'phone_number': test_number}, 
                               timeout=30)
        if response.status_code == 200:
            print("✅ Call initiation request successful")
            # Check if response contains success message
            if "successfully initiated" in response.text.lower():
                print("✅ Call was successfully initiated")
                return True
            else:
                print("⚠️ Call request processed but may have failed")
                return False
        else:
            print(f"❌ Call initiation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Call initiation error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 AI Call Manager Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Call Interface", test_call_interface),
        ("Configuration", test_configuration),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Only test call initiation if configuration is OK
    if results.get("Configuration", False):
        print("\n" + "=" * 50)
        print("📞 Testing call functionality...")
        print("Note: This will attempt to make an actual call!")
        response = input("Do you want to test call initiation? (y/N): ")
        if response.lower() == 'y':
            results["Call Initiation"] = test_make_call()
        else:
            print("⏭️ Skipping call initiation test")
            results["Call Initiation"] = "Skipped"
    else:
        print("\n⚠️ Skipping call initiation test due to configuration issues")
        results["Call Initiation"] = "Skipped"
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    for test_name, result in results.items():
        if result is True:
            print(f"✅ {test_name}: PASSED")
        elif result is False:
            print(f"❌ {test_name}: FAILED")
        else:
            print(f"⏭️ {test_name}: {result}")
    
    passed = sum(1 for r in results.values() if r is True)
    total = sum(1 for r in results.values() if r is not False)
    
    print(f"\n📈 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! AI Call Manager is working correctly.")
    else:
        print("⚠️ Some tests failed. Check the setup guide for troubleshooting.")

if __name__ == "__main__":
    main()
