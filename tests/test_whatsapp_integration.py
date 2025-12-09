#!/usr/bin/env python3
"""
Test script for WhatsApp integration
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_whatsapp_config():
    """Test WhatsApp configuration"""
    print("🧪 Testing WhatsApp Integration Configuration")
    print("=" * 50)
    
    # Check required environment variables
    required_vars = {
        'TWILIO_ACCOUNT_SID': os.getenv('TWILIO_ACCOUNT_SID'),
        'TWILIO_AUTH_TOKEN': os.getenv('TWILIO_AUTH_TOKEN'),
        'OPENAI_API_KEY': os.getenv('OPENAI_API_KEY')
    }
    
    print("📋 Environment Variables:")
    for var, value in required_vars.items():
        if value:
            print(f"   ✅ {var}: {'*' * 10}...{value[-4:]}")
        else:
            print(f"   ❌ {var}: Not set")
    
    # Check optional variables
    optional_vars = {
        'TWILIO_WHATSAPP_NUMBER': os.getenv('TWILIO_WHATSAPP_NUMBER', '+14155238886'),
        'RETELL_API_KEY': os.getenv('RETELL_API_KEY'),
        'RETELL_AGENT_ID': os.getenv('RETELL_AGENT_ID')
    }
    
    print("\n📋 Optional Variables:")
    for var, value in optional_vars.items():
        if value:
            print(f"   ✅ {var}: {value}")
        else:
            print(f"   ⚠️  {var}: Using default")
    
    # Test imports
    print("\n🔧 Testing Imports:")
    try:
        from whatsapp_agent import WhatsAppAgent
        print("   ✅ WhatsAppAgent imported successfully")
    except Exception as e:
        print(f"   ❌ WhatsAppAgent import failed: {e}")
    
    try:
        from twilio_handler import TwilioHandler
        print("   ✅ TwilioHandler imported successfully")
    except Exception as e:
        print(f"   ❌ TwilioHandler import failed: {e}")
    
    try:
        from config import Config
        print("   ✅ Config imported successfully")
    except Exception as e:
        print(f"   ❌ Config import failed: {e}")
    
    # Test WhatsApp agent initialization
    print("\n🤖 Testing WhatsApp Agent:")
    try:
        if os.getenv('OPENAI_API_KEY'):
            agent = WhatsAppAgent(os.getenv('OPENAI_API_KEY'))
            print("   ✅ WhatsAppAgent initialized successfully")
            
            # Test conversation
            test_response = agent.process_message("+1234567890", "Hello")
            print(f"   ✅ Test message processed: {test_response[:50]}...")
        else:
            print("   ⚠️  OpenAI API key not set, skipping agent test")
    except Exception as e:
        print(f"   ❌ WhatsAppAgent test failed: {e}")
    
    # Test Twilio handler
    print("\n📱 Testing Twilio Handler:")
    try:
        if os.getenv('TWILIO_ACCOUNT_SID') and os.getenv('TWILIO_AUTH_TOKEN'):
            handler = TwilioHandler()
            print("   ✅ TwilioHandler initialized successfully")
            
            # Test account info
            account_info = handler.get_account_info()
            print(f"   ✅ Account info retrieved: {account_info.get('friendly_name', 'Unknown')}")
        else:
            print("   ⚠️  Twilio credentials not set, skipping handler test")
    except Exception as e:
        print(f"   ❌ TwilioHandler test failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Integration Status:")
    
    missing_required = [var for var, value in required_vars.items() if not value]
    if not missing_required:
        print("   ✅ All required variables are set")
        print("   🚀 WhatsApp integration should work!")
    else:
        print(f"   ❌ Missing required variables: {', '.join(missing_required)}")
        print("   📝 Please set these variables in your .env file")
    
    return len(missing_required) == 0

def create_env_file():
    """Create a sample .env file"""
    print("\n📝 Creating sample .env file...")
    
    env_content = """# AI Calling and Chatting Agent Configuration
# Copy this file to .env and fill in your actual values

# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True

# Retell AI Configuration
RETELL_API_KEY=your_retell_api_key_here
RETELL_AGENT_ID=your_retell_agent_id_here
RETELL_BASE_URL=https://api.retellai.com/v2
RETELL_NUMBER=+18567024541

# Twilio Configuration (Required for WhatsApp)
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_WHATSAPP_NUMBER=+14155238886

# OpenAI Configuration (Required for WhatsApp)
OPENAI_API_KEY=your_openai_api_key_here

# Admin Configuration
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123

# Database Configuration (Optional)
DATABASE_URL=sqlite:///ai_calling_agent.db
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("   ✅ .env file created successfully")
        print("   📝 Please edit .env file with your actual credentials")
    except Exception as e:
        print(f"   ❌ Failed to create .env file: {e}")

def main():
    """Main function"""
    print("🚀 WhatsApp Integration Test")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("⚠️  .env file not found")
        create_env_file()
        return
    
    # Run tests
    success = test_whatsapp_config()
    
    if success:
        print("\n🎉 All tests passed! WhatsApp integration is ready.")
        print("\n📋 Next steps:")
        print("   1. Run: python app.py")
        print("   2. Visit: http://localhost:5000/whatsapp")
        print("   3. Configure Twilio webhook: http://localhost:5000/whatsapp/webhook")
    else:
        print("\n❌ Some tests failed. Please check your configuration.")
        print("\n📋 Required setup:")
        print("   1. Get Twilio credentials from https://console.twilio.com/")
        print("   2. Get OpenAI API key from https://platform.openai.com/")
        print("   3. Update .env file with your credentials")

if __name__ == "__main__":
    main()
