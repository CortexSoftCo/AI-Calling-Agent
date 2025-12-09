#!/usr/bin/env python3
"""
Test script for GPT Summary Generation
"""

from gpt_summary_service import gpt_summary_service

def test_summary_generation():
    """Test the summary generation with a sample transcript"""
    
    sample_transcript = """
Agent: Hello, thank you for calling our customer service. How can I help you today?
Customer: Hi, I have an issue with my recent order. The package arrived damaged.
Agent: I'm sorry to hear that. Can you provide me with your order number?
Customer: Yes, it's ORD-12345.
Agent: Thank you. I can see your order here. What kind of damage did the package sustain?
Customer: The box was crushed and some items inside are broken.
Agent: I understand. We'll send you a replacement order right away. Is the shipping address the same?
Customer: Yes, please send it to the same address.
Agent: Perfect. Your replacement order will be processed within 24 hours and you'll receive tracking information via email.
Customer: Thank you so much for your help!
Agent: You're welcome! Is there anything else I can assist you with today?
Customer: No, that's all. Have a great day!
Agent: You too! Thank you for calling.
"""
    
    metadata = {
        'duration': 180,
        'sentiment': 'Positive',
        'call_type': 'inbound',
        'successful': True
    }
    
    print("🧪 Testing GPT Summary Generation")
    print("=" * 50)
    print(f"📞 Sample Transcript Length: {len(sample_transcript)} characters")
    print(f"📊 Call Metadata: {metadata}")
    print("\n🔄 Generating summary...")
    
    summary = gpt_summary_service.generate_conversation_summary(sample_transcript, metadata)
    
    if summary:
        print("✅ Summary Generated Successfully!")
        print("=" * 50)
        print("📝 Generated Summary:")
        print(summary)
        print("=" * 50)
        print(f"📏 Summary Length: {len(summary)} characters")
    else:
        print("❌ Failed to generate summary")
    
    return summary

if __name__ == "__main__":
    test_summary_generation()

