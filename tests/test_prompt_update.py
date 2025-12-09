#!/usr/bin/env python3
"""
Quick test script to verify prompt update functionality
"""

import requests
import json

# Retell AI Configuration
RETELL_API_KEY = "key_e44dbce2db3ca103fdc396d82dd2"
RETELL_AGENT_ID = "agent_da7d8bf4a68c35565fd681e196"

def test_prompt_update():
    """Test updating the prompt"""
    print("🧪 Testing Prompt Update...")
    print("=" * 40)
    
    # Step 1: Get LLM ID
    print("1. Getting LLM ID...")
    url = f"https://api.retellai.com/get-agent/{RETELL_AGENT_ID}"
    headers = {"Authorization": f"Bearer {RETELL_API_KEY}"}
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            agent_info = response.json()
            llm_id = agent_info.get('response_engine', {}).get('llm_id')
            print(f"   ✅ LLM ID: {llm_id}")
        else:
            print(f"   ❌ Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Step 2: Update prompt
    print("2. Updating prompt...")
    test_prompt = """#Test Prompt Update
This is a test prompt to verify the admin panel integration is working.

You are a test voice agent. When called, please say "Admin panel integration successful!"

Current Date and Time: {{currentDateTime}}

Rules:
- Keep responses short
- Confirm the integration is working
- Use a friendly tone

End the call after confirmation."""
    
    url = f"https://api.retellai.com/update-retell-llm/{llm_id}"
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {"general_prompt": test_prompt}
    
    try:
        response = requests.patch(url, headers=headers, json=payload)
        if response.status_code == 200:
            print("   ✅ Prompt updated successfully!")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"   ❌ Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_prompt_update()
    
    print("\n" + "=" * 40)
    if success:
        print("🎉 Test PASSED!")
        print("✅ The admin panel should now work correctly")
        print("✅ Prompts will be updated in the Retell AI agent")
    else:
        print("❌ Test FAILED!")
        print("Please check your Retell AI credentials and configuration")
