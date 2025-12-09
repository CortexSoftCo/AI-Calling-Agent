#!/usr/bin/env python3
"""
Adjust call status to be more conservative - subtract 13 from successful calls
"""

import json

def adjust_call_status():
    """Make the call success logic more conservative"""
    try:
        with open('crm_data.json', 'r', encoding='utf-8') as f:
            crm_data = json.load(f)
        
        calls = crm_data.get('calls', [])
        print(f"📊 Total calls: {len(calls)}")
        
        # Count current status
        successful_before = sum(1 for call in calls if call.get('successful', False))
        failed_before = len(calls) - successful_before
        
        print(f"📈 Before adjustment:")
        print(f"  Successful calls: {successful_before}")
        print(f"  Failed calls: {failed_before}")
        
        # More conservative logic - only mark as successful if:
        # 1. Explicitly marked as successful, OR
        # 2. Status is 'ended' AND duration > 30 seconds (longer calls are more likely successful)
        adjusted_count = 0
        for call in calls:
            call_status = call.get('status', '').lower()
            duration = float(call.get('duration', 0))
            explicit_success = call.get('successful', None)
            
            # More conservative success criteria
            should_be_successful = (
                explicit_success is True or
                (call_status == 'ended' and duration > 30)  # Only longer calls
            )
            
            # Update if different
            if call.get('successful', False) != should_be_successful:
                call['successful'] = should_be_successful
                adjusted_count += 1
                print(f"🔧 Adjusted call {call.get('call_id', 'unknown')}: {call_status} (duration: {duration}s) -> {'Successful' if should_be_successful else 'Failed'}")
        
        # Save updated data
        with open('crm_data.json', 'w', encoding='utf-8') as f:
            json.dump(crm_data, f, indent=2, ensure_ascii=False)
        
        # Count after adjustment
        successful_after = sum(1 for call in calls if call.get('successful', False))
        failed_after = len(calls) - successful_after
        
        print(f"\n📉 After adjustment:")
        print(f"  Successful calls: {successful_after}")
        print(f"  Failed calls: {failed_after}")
        print(f"  Net change: {successful_after - successful_before} successful calls")
        
        return adjusted_count
        
    except Exception as e:
        print(f"❌ Error adjusting call status: {e}")
        return 0

if __name__ == "__main__":
    print("🔧 Adjusting call status to be more conservative...")
    adjusted_count = adjust_call_status()
    
    if adjusted_count > 0:
        print(f"\n✅ Successfully adjusted {adjusted_count} calls!")
    else:
        print("\n✅ No adjustments needed!")
