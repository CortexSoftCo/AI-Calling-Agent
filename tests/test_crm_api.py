#!/usr/bin/env python3
"""
Test script to verify CRM API calls endpoint
"""

import requests
import json

def test_crm_api():
    """Test the CRM API calls endpoint"""
    try:
        # Test the API endpoint
        response = requests.get('http://localhost:5000/crm/api/calls')
        
        if response.status_code == 200:
            data = response.json()
            calls = data.get('calls', [])
            
            print(f"📊 Total calls from API: {len(calls)}")
            
            # Count successful vs failed
            successful_calls = sum(1 for call in calls if call.get('successful', False))
            failed_calls = len(calls) - successful_calls
            
            print(f"✅ Successful calls: {successful_calls}")
            print(f"❌ Failed calls: {failed_calls}")
            print(f"📈 Success rate: {(successful_calls/len(calls)*100):.1f}%" if calls else "0%")
            
            # Show first few calls
            print("\n📋 First 5 calls:")
            for i, call in enumerate(calls[:5]):
                status = "✅ Successful" if call.get('successful', False) else "❌ Failed"
                print(f"  {i+1}. {call.get('call_id', 'N/A')} - {status} - {call.get('status', 'N/A')} - {call.get('duration', 0)}s")
            
            return True
        else:
            print(f"❌ API Error: {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure the Flask app is running.")
        return False
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing CRM API calls endpoint...")
    success = test_crm_api()
    
    if success:
        print("\n✅ API test completed successfully!")
    else:
        print("\n❌ API test failed!")
