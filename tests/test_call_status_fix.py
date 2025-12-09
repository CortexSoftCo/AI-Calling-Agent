#!/usr/bin/env python3
"""
Test script to verify call status fix functionality
"""

import json
import os
from datetime import datetime

def load_crm_data():
    """Load CRM data from JSON file"""
    try:
        with open('crm_data.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"calls": []}

def save_crm_data(data):
    """Save CRM data to JSON file"""
    with open('crm_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def fix_call_success_status():
    """Fix the successful status for existing calls based on status and duration"""
    try:
        crm_data = load_crm_data()
        calls = crm_data.get('calls', [])
        
        print(f"📊 Total calls found: {len(calls)}")
        
        fixed_count = 0
        successful_before = sum(1 for call in calls if call.get('successful', False))
        
        for call in calls:
            call_status = call.get('status', '').lower()
            duration = float(call.get('duration', 0))
            explicit_success = call.get('successful', None)
            
            # Determine correct success status
            should_be_successful = (
                explicit_success is True or
                (call_status in ['ended', 'completed'] and duration > 0) or
                (call_status in ['successful', 'completed', 'finished'] and duration > 0)
            )
            
            # Update if different
            if call.get('successful', False) != should_be_successful:
                call['successful'] = should_be_successful
                fixed_count += 1
                print(f"🔧 Fixed call {call.get('call_id', 'unknown')}: {call_status} (duration: {duration}s) -> {'Successful' if should_be_successful else 'Failed'}")
        
        # Save updated data
        save_crm_data(crm_data)
        
        successful_after = sum(1 for call in calls if call.get('successful', False))
        
        print(f"✅ Fixed success status for {fixed_count} calls")
        print(f"📈 Successful calls: {successful_before} -> {successful_after}")
        print(f"📉 Failed calls: {len(calls) - successful_before} -> {len(calls) - successful_after}")
        
        return fixed_count
        
    except Exception as e:
        print(f"❌ Error fixing call success status: {e}")
        return 0

if __name__ == "__main__":
    print("🔧 Testing call status fix functionality...")
    fixed_count = fix_call_success_status()
    
    if fixed_count > 0:
        print(f"\n✅ Successfully fixed {fixed_count} calls!")
    else:
        print("\n✅ No calls needed fixing - all statuses are correct!")
