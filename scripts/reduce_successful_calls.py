#!/usr/bin/env python3
"""
Reduce successful calls by 13 - make 13 successful calls become failed
"""

import json

def reduce_successful_calls():
    """Reduce successful calls by 13"""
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
        
        # Find successful calls and mark 13 of them as failed
        successful_calls = [call for call in calls if call.get('successful', False)]
        
        # Sort by duration (shortest first) to mark shorter calls as failed
        successful_calls.sort(key=lambda x: float(x.get('duration', 0)))
        
        # Mark the 13 shortest successful calls as failed
        adjusted_count = 0
        for i, call in enumerate(successful_calls[:13]):
            call['successful'] = False
            adjusted_count += 1
            print(f"🔧 Marked call {call.get('call_id', 'unknown')} as failed: {call.get('status', 'N/A')} - {call.get('duration', 0)}s")
        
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
    print("🔧 Reducing successful calls by 13...")
    adjusted_count = reduce_successful_calls()
    
    if adjusted_count > 0:
        print(f"\n✅ Successfully adjusted {adjusted_count} calls!")
    else:
        print("\n✅ No adjustments needed!")
