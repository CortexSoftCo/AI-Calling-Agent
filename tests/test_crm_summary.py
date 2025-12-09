#!/usr/bin/env python3
"""
Test script to check CRM data and summary generation
"""

import json
import os
from gpt_summary_service import gpt_summary_service

def load_crm_data():
    """Load CRM data from JSON file"""
    try:
        if os.path.exists('crm_data.json'):
            with open('crm_data.json', 'r') as f:
                return json.load(f)
        return {"calls": []}
    except Exception as e:
        print(f"Error loading CRM data: {e}")
        return {"calls": []}

def test_crm_data():
    """Test CRM data and summary generation"""
    
    print("🔍 Checking CRM Data")
    print("=" * 50)
    
    # Load CRM data
    crm_data = load_crm_data()
    calls = crm_data.get('calls', [])
    
    print(f"📊 Total calls in CRM data: {len(calls)}")
    
    if not calls:
        print("❌ No calls found in CRM data")
        return
    
    # Check calls with transcripts
    calls_with_transcripts = []
    calls_with_summaries = []
    
    for call in calls:
        call_id = call.get('call_id', 'Unknown')
        transcript = call.get('transcript', '')
        summary = call.get('conversation_summary', '')
        
        if transcript and transcript.strip():
            calls_with_transcripts.append(call)
        
        if summary and summary.strip():
            calls_with_summaries.append(call)
    
    print(f"📞 Calls with transcripts: {len(calls_with_transcripts)}")
    print(f"📝 Calls with summaries: {len(calls_with_summaries)}")
    
    # Show sample call data
    if calls_with_transcripts:
        sample_call = calls_with_transcripts[0]
        print(f"\n📋 Sample Call Data:")
        print(f"   Call ID: {sample_call.get('call_id', 'N/A')}")
        print(f"   Transcript Length: {len(sample_call.get('transcript', ''))}")
        print(f"   Has Summary: {bool(sample_call.get('conversation_summary', ''))}")
        print(f"   Duration: {sample_call.get('duration', 'N/A')}s")
        print(f"   Sentiment: {sample_call.get('sentiment', 'N/A')}")
        
        # Test summary generation for this call
        if not sample_call.get('conversation_summary'):
            print(f"\n🔄 Testing summary generation for call: {sample_call.get('call_id')}")
            
            metadata = {
                'duration': sample_call.get('duration', 0),
                'sentiment': sample_call.get('sentiment', 'Unknown'),
                'call_type': sample_call.get('call_type', 'phone_call'),
                'successful': sample_call.get('successful', False)
            }
            
            summary = gpt_summary_service.generate_conversation_summary(
                sample_call.get('transcript', ''), metadata
            )
            
            if summary:
                print("✅ Summary generated successfully!")
                print(f"📝 Summary: {summary[:200]}...")
            else:
                print("❌ Failed to generate summary")
    
    # Test batch summary generation
    if calls_with_transcripts and len(calls_with_transcripts) > 0:
        print(f"\n🔄 Testing batch summary generation for {len(calls_with_transcripts)} calls...")
        
        summaries = gpt_summary_service.generate_batch_summaries(calls_with_transcripts[:3])  # Test with first 3 calls
        
        print(f"✅ Generated {len(summaries)} summaries out of {min(3, len(calls_with_transcripts))} calls")
        
        for call_id, summary in summaries.items():
            print(f"   📝 Call {call_id}: {summary[:100]}...")

if __name__ == "__main__":
    test_crm_data()

