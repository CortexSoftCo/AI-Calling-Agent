#!/usr/bin/env python3
"""
Test script to verify Retell AI API call
"""

import requests
import json

# Configuration
RETELL_API_KEY = "key_e44dbce2db3ca103fdc396d82dd2"
RETELL_AGENT_ID = "agent_da7d8bf4a68c35565fd681e196"
RETELL_NUMBER = "+923035758636"

def test_api_call():
    """Test the Retell AI API call"""
    print("🧪 Testing Retell AI API Call")
    print("=" * 50)
    
    # Test payload
    call_payload = {
        "from_number": RETELL_NUMBER,
        "to_number": "+923001234567",  # Test Pakistani number
        "agent_id": RETELL_AGENT_ID,
        "retell_llm_dynamic_variables": {
            "customer_name": "Test Customer",
            "call_purpose": "API Test Call"
        }
    }
    
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    print(f"📞 Payload: {json.dumps(call_payload, indent=2)}")
    print(f"🔗 URL: https://api.retellai.com/v2/create-phone-call")
    print(f"🔑 API Key: {RETELL_API_KEY[:10]}...")
    
    try:
        response = requests.post(
            "https://api.retellai.com/v2/create-phone-call",
            json=call_payload,
            headers=headers
        )
        
        print(f"\n📊 Response Status: {response.status_code}")
        print(f"📋 Response Headers: {dict(response.headers)}")
        print(f"📄 Response Body: {response.text}")
        
        if response.status_code == 201:
            print("\n✅ SUCCESS! Call initiated successfully")
            call_data = response.json()
            print(f"📞 Call ID: {call_data.get('call_id')}")
        else:
            print(f"\n❌ FAILED! Status: {response.status_code}")
            try:
                error_data = response.json()
                print(f"Error details: {error_data}")
            except:
                print(f"Raw error: {response.text}")
                
    except requests.exceptions.RequestException as e:
        print(f"\n❌ REQUEST ERROR: {e}")
    except Exception as e:
        print(f"\n❌ GENERAL ERROR: {e}")

def test_agent_info():
    """Test getting agent information"""
    print("\n🧪 Testing Agent Info API")
    print("=" * 50)
    
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }
    
    try:
        response = requests.get(
            f"https://api.retellai.com/get-agent/{RETELL_AGENT_ID}",
            headers=headers
        )
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            agent_data = response.json()
            print("✅ Agent info retrieved successfully")
            print(f"Agent ID: {agent_data.get('agent_id')}")
            print(f"Agent Name: {agent_data.get('agent_name')}")
        else:
            print(f"❌ Failed to get agent info: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_agent_info()
    test_api_call()
    
    print("\n📋 Next steps:")
    print("1. Check if your Retell AI account is active")
    print("2. Verify the API key is correct")
    print("3. Ensure the agent ID exists")
    print("4. Check if your Retell number is properly configured")
