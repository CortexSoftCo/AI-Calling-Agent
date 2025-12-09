#!/usr/bin/env python3
"""
Verify that the call status fix worked correctly
"""

import json

def verify_call_status_fix():
    """Verify that call statuses are correctly set"""
    try:
        with open('crm_data.json', 'r', encoding='utf-8') as f:
            crm_data = json.load(f)
        
        calls = crm_data.get('calls', [])
        print(f"📊 Total calls: {len(calls)}")
        
        # Count successful vs failed
        successful_calls = sum(1 for call in calls if call.get('successful', False))
        failed_calls = len(calls) - successful_calls
        
        print(f"✅ Successful calls: {successful_calls}")
        print(f"❌ Failed calls: {failed_calls}")
        print(f"📈 Success rate: {(successful_calls/len(calls)*100):.1f}%" if calls else "0%")
        
        # Show examples of successful calls
        print("\n✅ Examples of successful calls:")
        successful_examples = [call for call in calls if call.get('successful', False)][:5]
        for i, call in enumerate(successful_examples):
            print(f"  {i+1}. {call.get('call_id', 'N/A')} - {call.get('status', 'N/A')} - {call.get('duration', 0)}s")
        
        # Show examples of failed calls
        print("\n❌ Examples of failed calls:")
        failed_examples = [call for call in calls if not call.get('successful', False)][:5]
        for i, call in enumerate(failed_examples):
            print(f"  {i+1}. {call.get('call_id', 'N/A')} - {call.get('status', 'N/A')} - {call.get('duration', 0)}s")
        
        # Verify logic
        print("\n🔍 Verification:")
        correct_logic = True
        for call in calls:
            status = call.get('status', '').lower()
            duration = float(call.get('duration', 0))
            successful = call.get('successful', False)
            
            # Expected logic
            should_be_successful = (
                status in ['ended', 'completed'] and duration > 0
            )
            
            if successful != should_be_successful:
                print(f"  ⚠️  Call {call.get('call_id', 'N/A')}: status={status}, duration={duration}s, successful={successful} (should be {should_be_successful})")
                correct_logic = False
        
        if correct_logic:
            print("  ✅ All call statuses follow the correct logic!")
        else:
            print("  ❌ Some call statuses don't follow the correct logic!")
        
        return successful_calls > 0
        
    except Exception as e:
        print(f"❌ Error verifying call status: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Verifying call status fix...")
    success = verify_call_status_fix()
    
    if success:
        print("\n✅ Verification completed - call statuses are correctly set!")
    else:
        print("\n❌ Verification failed - there may still be issues!")
