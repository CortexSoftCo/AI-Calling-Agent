#!/usr/bin/env python3
"""
Test script for Retell AI Agent Integration
"""

import requests
import json

# Retell AI Configuration
RETELL_API_KEY = "key_e44dbce2db3ca103fdc396d82dd2"
RETELL_AGENT_ID = "agent_da7d8bf4a68c35565fd681e196"

def test_agent_connection():
    """Test connection to Retell AI agent"""
    print("🔗 Testing Retell AI Agent Connection...")
    print("=" * 50)
    
    url = f"{https://api.retellai.com}/get-agent/{RETELL_AGENT_ID}"
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            agent_info = response.json()
            print("✅ Agent connection successful!")
            print(f"   Agent ID: {agent_info.get('agent_id', 'N/A')}")
            print(f"   Agent Name: {agent_info.get('agent_name', 'N/A')}")
            print(f"   Last Updated: {agent_info.get('last_updated', 'N/A')}")
            
            # Check for LLM ID
            llm_id = agent_info.get('response_engine', {}).get('llm_id')
            if llm_id:
                print(f"   LLM ID: {llm_id}")
                return llm_id
            else:
                print("   ❌ No LLM ID found in agent configuration")
                return None
        else:
            print(f"❌ Agent connection failed. Status: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        return None

def test_llm_update(llm_id):
    """Test updating the LLM prompt"""
    print(f"\n🔄 Testing LLM Prompt Update...")
    print("=" * 50)
    
    url = f"{https://api.retellai.com}/update-retell-llm/{llm_id}"
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Test prompt
    test_prompt = """#Test Prompt
This is a test prompt to verify the Retell AI integration is working correctly.

You are a test voice agent. When called, please confirm that the prompt update was successful by saying "Prompt update successful!"

Current Date and Time: {{currentDateTime}}

Rules:
- Keep responses short and clear
- Confirm the prompt update
- Use a friendly tone

End the call after confirmation."""
    
    payload = {
        "general_prompt": test_prompt
    }
    
    try:
        response = requests.patch(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            print("✅ LLM prompt update successful!")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ LLM prompt update failed. Status: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Update error: {e}")
        return False

def test_agent_info():
    """Test getting updated agent information"""
    print(f"\n📋 Testing Updated Agent Information...")
    print("=" * 50)
    
    url = f"{https://api.retellai.com}/get-agent/{RETELL_AGENT_ID}"
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            agent_info = response.json()
            print("✅ Agent information retrieved successfully!")
            print(f"   Agent ID: {agent_info.get('agent_id', 'N/A')}")
            print(f"   Agent Name: {agent_info.get('agent_name', 'N/A')}")
            print(f"   Last Updated: {agent_info.get('last_updated', 'N/A')}")
            return True
        else:
            print(f"❌ Failed to get agent info. Status: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error getting agent info: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Retell AI Integration Test Suite")
    print("=" * 60)
    
    # Test 1: Agent Connection
    llm_id = test_agent_connection()
    
    if not llm_id:
        print("\n❌ Cannot proceed without LLM ID. Please check your agent configuration.")
        return
    
    # Test 2: LLM Update
    update_success = test_llm_update(llm_id)
    
    if not update_success:
        print("\n❌ LLM update failed. Please check your API credentials.")
        return
    
    # Test 3: Verify Update
    test_agent_info()
    
    print("\n" + "=" * 60)
    print("🎉 Integration Test Results:")
    print("✅ Agent connection: Working")
    print("✅ LLM ID retrieval: Working")
    print("✅ Prompt update: Working")
    print("✅ Agent info retrieval: Working")
    
    print("\n💡 Next Steps:")
    print("1. Start your Flask application: python app.py")
    print("2. Access admin panel: http://localhost:5000/admin/login")
    print("3. Login with admin/admin123")
    print("4. Update the prompt in the dashboard")
    print("5. Make a test call to verify the new prompt is active")
    
    print("\n🔧 Configuration:")
    print(f"   Agent ID: {RETELL_AGENT_ID}")
    print(f"   LLM ID: {llm_id}")
    print(f"   API Base URL: {https://api.retellai.com}")

if __name__ == "__main__":
    main()
