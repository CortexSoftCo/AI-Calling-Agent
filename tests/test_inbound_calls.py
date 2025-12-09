#!/usr/bin/env python3
"""
Test script for inbound call functionality
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000"
WEBHOOK_URL = f"{BASE_URL}/webhook"

def test_webhook_endpoint():
    """Test the webhook endpoint"""
    print("🧪 Testing webhook endpoint...")
    
    # Test inbound call webhook
    inbound_call_data = {
        "event": "call_started",
        "call_id": "test_inbound_call_123",
        "from_number": "+1234567890",  # Customer calling in
        "to_number": "+18567024541",   # Your Retell number
        "agent_id": "agent_da7d8bf4a68c35565fd681e196",
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        response = requests.post(WEBHOOK_URL, json=inbound_call_data)
        print(f"✅ Inbound call webhook response: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ Error testing inbound call webhook: {e}")

def test_call_ended_webhook():
    """Test call ended webhook"""
    print("\n🧪 Testing call ended webhook...")
    
    call_ended_data = {
        "event": "call_ended",
        "call_id": "test_inbound_call_123",
        "call_duration": 120,  # 2 minutes
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        response = requests.post(WEBHOOK_URL, json=call_ended_data)
        print(f"✅ Call ended webhook response: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ Error testing call ended webhook: {e}")

def test_outbound_call_webhook():
    """Test outbound call webhook"""
    print("\n🧪 Testing outbound call webhook...")
    
    outbound_call_data = {
        "event": "call_started",
        "call_id": "test_outbound_call_456",
        "from_number": "+18567024541",  # Your Retell number
        "to_number": "+1234567890",     # Customer being called
        "agent_id": "agent_da7d8bf4a68c35565fd681e196",
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        response = requests.post(WEBHOOK_URL, json=outbound_call_data)
        print(f"✅ Outbound call webhook response: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ Error testing outbound call webhook: {e}")

def test_call_statistics():
    """Test call statistics API"""
    print("\n🧪 Testing call statistics API...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/recent-calls")
        print(f"✅ Recent calls API response: {response.status_code}")
        data = response.json()
        print(f"Active calls: {len(data.get('active_calls', []))}")
        print(f"Recent calls: {len(data.get('recent_calls', []))}")
        
        # Print call details
        for call in data.get('active_calls', []):
            print(f"  Active: {call['call_type']} - {call['from_number']} → {call['to_number']} ({call['status']})")
        
        for call in data.get('recent_calls', []):
            print(f"  Recent: {call['call_type']} - {call['from_number']} → {call['to_number']} ({call['status']})")
            
    except Exception as e:
        print(f"❌ Error testing call statistics: {e}")

def test_admin_call_statistics():
    """Test admin call statistics (requires login)"""
    print("\n🧪 Testing admin call statistics...")
    
    # First login
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    session = requests.Session()
    
    try:
        # Login
        login_response = session.post(f"{BASE_URL}/admin/login", data=login_data)
        print(f"Login response: {login_response.status_code}")
        
        if login_response.status_code == 302:  # Redirect after successful login
            # Test call statistics
            stats_response = session.get(f"{BASE_URL}/admin/call-statistics")
            print(f"✅ Admin call statistics response: {stats_response.status_code}")
            
            if stats_response.status_code == 200:
                stats = stats_response.json()
                print(f"Total outbound: {stats.get('total_outbound', 0)}")
                print(f"Total inbound: {stats.get('total_inbound', 0)}")
                print(f"Active calls: {stats.get('active_calls', 0)}")
                
    except Exception as e:
        print(f"❌ Error testing admin call statistics: {e}")

def simulate_call_flow():
    """Simulate a complete call flow"""
    print("\n🎭 Simulating complete call flow...")
    
    call_id = f"simulation_call_{int(time.time())}"
    
    # Step 1: Call started (inbound)
    print("1. Inbound call started...")
    call_started = {
        "event": "call_started",
        "call_id": call_id,
        "from_number": "+1555123456",
        "to_number": "+18567024541",
        "agent_id": "agent_da7d8bf4a68c35565fd681e196",
        "timestamp": datetime.now().isoformat()
    }
    
    requests.post(WEBHOOK_URL, json=call_started)
    time.sleep(1)
    
    # Step 2: Call ended
    print("2. Call ended...")
    call_ended = {
        "event": "call_ended",
        "call_id": call_id,
        "call_duration": 180,  # 3 minutes
        "timestamp": datetime.now().isoformat()
    }
    
    requests.post(WEBHOOK_URL, json=call_ended)
    time.sleep(1)
    
    # Step 3: Check statistics
    print("3. Checking updated statistics...")
    test_call_statistics()

def main():
    """Run all tests"""
    print("🚀 Starting Inbound Call Functionality Tests")
    print("=" * 50)
    
    # Test webhook endpoints
    test_webhook_endpoint()
    test_call_ended_webhook()
    test_outbound_call_webhook()
    
    # Test API endpoints
    test_call_statistics()
    test_admin_call_statistics()
    
    # Simulate complete flow
    simulate_call_flow()
    
    print("\n✅ All tests completed!")
    print("\n📋 Next steps:")
    print("1. Start your Flask app: python app.py")
    print("2. Configure your Retell AI agent to use webhook: http://localhost:5000/webhook")
    print("3. Test inbound calls by calling your Retell number")
    print("4. Check the admin dashboard for call statistics")

if __name__ == "__main__":
    main()
