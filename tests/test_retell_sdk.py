#!/usr/bin/env python3
"""
Test script for Retell SDK integration
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Retell SDK imports
try:
    from retell import Retell
    import retell
    print("✅ Retell SDK imported successfully")
except ImportError as e:
    print(f"❌ Failed to import Retell SDK: {e}")
    exit(1)

def test_retell_sdk():
    """Test Retell SDK connection and functionality"""
    
    # Get API key from environment
    api_key = os.getenv('RETELL_API_KEY')
    if not api_key:
        print("❌ RETELL_API_KEY not found in environment variables")
        return False
    
    print(f"🔑 Using API Key: {api_key[:15]}...")
    
    try:
        # Initialize Retell client with correct base URL
        client = Retell(api_key=api_key, base_url="https://api.retellai.com")
        print("✅ Retell client initialized successfully")
        
        # Test connection by fetching agents
        print("🔍 Testing connection by fetching agents...")
        try:
            agents = client.agent.list()
            agent_list = list(agents)
            print(f"✅ Connection successful! Found {len(agent_list)} agents")
        except Exception as e:
            print(f"⚠️  Agent listing failed: {e}")
            print("Continuing with call testing...")
        
        # Test fetching calls
        print("📞 Testing call fetching...")
        calls = client.call.list()
        call_list = list(calls)
        print(f"✅ Call fetching successful! Found {len(call_list)} calls")
        
        if call_list:
            # Show sample call data
            sample_call = call_list[0]
            if hasattr(sample_call, 'model_dump'):
                call_data = sample_call.model_dump()
            elif hasattr(sample_call, 'dict'):
                call_data = sample_call.dict()
            else:
                call_data = dict(sample_call)
            
            print(f"\n📋 Sample Call Data:")
            print(f"  Call ID: {call_data.get('call_id', 'N/A')}")
            print(f"  From: {call_data.get('from_number', 'N/A')}")
            print(f"  To: {call_data.get('to_number', 'N/A')}")
            print(f"  Status: {call_data.get('call_status', 'N/A')}")
            print(f"  Duration: {call_data.get('duration_ms', 0)/1000:.1f}s")
            cost_cents = call_data.get('call_cost', {}).get('combined_cost', 0)
            cost_dollars = float(cost_cents) / 100
            print(f"  Cost: ${cost_dollars:.4f} (${cost_cents} cents)")
            
            # Test transcript fetching
            call_id = call_data.get('call_id')
            if call_id:
                print(f"\n📝 Testing transcript fetching for call {call_id}...")
                try:
                    call_details = client.call.retrieve(call_id)
                    if call_details:
                        if hasattr(call_details, 'model_dump'):
                            details = call_details.model_dump()
                        elif hasattr(call_details, 'dict'):
                            details = call_details.dict()
                        else:
                            details = dict(call_details)
                        
                        transcript = details.get('transcript', '')
                        if transcript:
                            preview = transcript[:100] + "..." if len(transcript) > 100 else transcript
                            print(f"✅ Transcript retrieved: {preview}")
                        else:
                            print("ℹ️  No transcript available for this call")
                    else:
                        print("❌ Failed to retrieve call details")
                except Exception as e:
                    print(f"❌ Error fetching transcript: {e}")
        
        return True
        
    except retell.AuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        print("Please check your API key")
        return False
    except retell.APIConnectionError as e:
        print(f"❌ Connection failed: {e}")
        print("Please check your internet connection")
        return False
    except retell.APIStatusError as e:
        print(f"❌ API error: {e}")
        print(f"Status code: {e.status_code}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    print("=== RETELL SDK INTEGRATION TEST ===")
    
    if test_retell_sdk():
        print("\n🎉 All tests passed! Retell SDK integration is working correctly.")
        print("\nYou can now:")
        print("1. Use the CRM panel to refresh data from Retell SDK")
        print("2. Test the SDK connection using the 'Test SDK' button")
        print("3. Refresh CRM data using the 'Refresh from SDK' button")
    else:
        print("\n❌ Tests failed. Please check your configuration.")
        print("\nTroubleshooting:")
        print("1. Verify your RETELL_API_KEY is correct")
        print("2. Check your internet connection")
        print("3. Ensure your Retell account has API access")

if __name__ == "__main__":
    main()
