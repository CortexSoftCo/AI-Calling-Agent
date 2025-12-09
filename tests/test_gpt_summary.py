#!/usr/bin/env python3
"""
Test script for GPT Summary Service
"""

import os
import sys
from gpt_summary_service import gpt_summary_service

def test_gpt_summary():
    """Test the GPT summary service"""
    print("🧪 Testing GPT Summary Service")
    print("=" * 50)
    
    # Test connection
    print("1. Testing GPT connection...")
    result = gpt_summary_service.test_connection()
    
    if result["enabled"]:
        if result["connection"] == "successful":
            print(f"✅ GPT connection successful!")
            print(f"   Model: {result['model']}")
            print(f"   Response: {result['response']}")
        else:
            print(f"❌ GPT connection failed: {result['error']}")
            return False
    else:
        print(f"❌ GPT service disabled: {result['error']}")
        return False
    
    # Test summary generation
    print("\n2. Testing summary generation...")
    sample_transcript = """
    Agent: Hello! Thank you for calling our dental practice. How can I help you today?
    User: Hi, I want to book an appointment.
    Agent: Great! I can help you book a dental appointment. Can I please have your first name?
    User: John.
    Agent: Thanks, John. And your last name, please?
    User: Smith.
    Agent: Thank you, John Smith. What's your preferred contact number?
    User: 555-123-4567.
    Agent: Perfect! What type of appointment would you like to schedule?
    User: I need a cleaning and checkup.
    Agent: Excellent! I have availability next Tuesday at 2:00 PM. Does that work for you?
    User: Yes, that's perfect.
    Agent: Great! Your appointment is confirmed for next Tuesday at 2:00 PM. You'll receive a confirmation email shortly.
    User: Thank you!
    Agent: You're welcome! Have a great day!
    """
    
    metadata = {
        'duration': 120,
        'sentiment': 'Positive',
        'call_type': 'phone_call',
        'successful': True
    }
    
    summary = gpt_summary_service.generate_conversation_summary(sample_transcript, metadata)
    
    if summary:
        print("✅ Summary generated successfully!")
        print(f"   Summary: {summary}")
        return True
    else:
        print("❌ Failed to generate summary")
        return False

if __name__ == "__main__":
    success = test_gpt_summary()
    if success:
        print("\n🎉 All tests passed!")
    else:
        print("\n💥 Tests failed!")
        sys.exit(1)

