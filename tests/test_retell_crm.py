#!/usr/bin/env python3
"""
Test script for Retell AI CRM integration
This script tests the API endpoints and data fetching functionality
"""

import requests
import json
from datetime import datetime, timedelta
from config import Config

def test_retell_api():
    """Test Retell AI API endpoints"""
    print("🧪 Testing Retell AI CRM Integration")
    print("=" * 50)
    
    headers = {
        'Authorization': f'Bearer {Config.RETELL_API_KEY}',
        'Content-Type': 'application/json'
    }
    
    # Test 1: List calls
    print("\n📞 Testing list-calls endpoint...")
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)  # Last 7 days
        
        url = f"{Config.RETELL_BASE_URL}/list-calls"
        params = {
            'start_timestamp': int(start_date.timestamp()),
            'end_timestamp': int(end_date.timestamp()),
            'limit': 10
        }
        
        response = requests.get(url, headers=headers, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Successfully fetched {len(data.get('calls', []))} calls")
            
            # Show sample call data
            if data.get('calls'):
                sample_call = data['calls'][0]
                print(f"📋 Sample Call Data:")
                print(f"   Call ID: {sample_call.get('call_id', 'N/A')}")
                print(f"   Status: {sample_call.get('status', 'N/A')}")
                print(f"   Duration: {sample_call.get('duration', 'N/A')} seconds")
                print(f"   Cost: ${sample_call.get('cost', 'N/A')}")
                print(f"   From: {sample_call.get('from_number', 'N/A')}")
                print(f"   To: {sample_call.get('to_number', 'N/A')}")
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 2: Get specific call details
    print("\n📋 Testing get-call endpoint...")
    try:
        # First get a call ID from the list
        url = f"{Config.RETELL_BASE_URL}/list-calls"
        params = {
            'start_timestamp': int(start_date.timestamp()),
            'end_timestamp': int(end_date.timestamp()),
            'limit': 1
        }
        
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            if data.get('calls'):
                call_id = data['calls'][0]['call_id']
                print(f"Testing with call ID: {call_id}")
                
                # Get call details
                url = f"{Config.RETELL_BASE_URL}/get-call/{call_id}"
                response = requests.get(url, headers=headers)
                
                print(f"Status Code: {response.status_code}")
                if response.status_code == 200:
                    call_data = response.json()
                    print("✅ Successfully fetched call details")
                    print(f"📋 Call Details:")
                    print(f"   Transcript: {'Available' if call_data.get('transcript') else 'Not available'}")
                    print(f"   Recording URL: {'Available' if call_data.get('recording_url') else 'Not available'}")
                    print(f"   Sentiment: {call_data.get('sentiment', 'N/A')}")
                else:
                    print(f"❌ Error: {response.text}")
            else:
                print("❌ No calls found to test with")
        else:
            print(f"❌ Error fetching calls: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 3: Check API configuration
    print("\n⚙️ Testing API Configuration...")
    print(f"API Key: {'✅ Set' if Config.RETELL_API_KEY else '❌ Missing'}")
    print(f"Agent ID: {'✅ Set' if Config.RETELL_AGENT_ID else '❌ Missing'}")
    print(f"Base URL: {Config.RETELL_BASE_URL}")
    print(f"Phone Number: {Config.RETELL_NUMBER}")
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    test_retell_api()
