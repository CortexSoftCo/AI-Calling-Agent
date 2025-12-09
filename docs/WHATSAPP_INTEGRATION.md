# WhatsApp Integration Guide

## 🚀 Overview

The AI Calling and Chatting Agent now includes WhatsApp integration powered by Twilio and OpenAI. This allows users to interact with the AI agent through WhatsApp messages in addition to voice calls.

## ✨ Features

### 🤖 WhatsApp AI Agent
- **Intelligent Conversations**: Powered by OpenAI GPT-3.5-turbo
- **Booking Management**: Handles event bookings through chat
- **Context Awareness**: Maintains conversation state per user
- **Multi-step Workflows**: Collects user information step by step
- **Fallback Support**: Falls back to SMS if WhatsApp fails

### 📱 Twilio Integration
- **WhatsApp Business API**: Official WhatsApp messaging
- **SMS Fallback**: Automatic fallback to SMS
- **Webhook Support**: Real-time message processing
- **Account Management**: Twilio account integration

### 🎯 Key Capabilities
- Send WhatsApp messages to any number
- Receive and respond to incoming messages
- Track conversation statistics
- Admin dashboard for WhatsApp management
- Real-time status monitoring

## 🛠️ Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file with the following variables:

```env
# Twilio Configuration (Required)
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_WHATSAPP_NUMBER=+14155238886

# OpenAI Configuration (Required)
OPENAI_API_KEY=your_openai_api_key

# Retell AI Configuration (For calling)
RETELL_API_KEY=your_retell_api_key
RETELL_AGENT_ID=your_retell_agent_id
RETELL_NUMBER=+18567024541

# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True
```

### 3. Get Required Credentials

#### Twilio Setup
1. Sign up at [Twilio Console](https://console.twilio.com/)
2. Get your Account SID and Auth Token
3. Set up WhatsApp Sandbox or Business API
4. Note your WhatsApp number

#### OpenAI Setup
1. Sign up at [OpenAI Platform](https://platform.openai.com/)
2. Create an API key
3. Add billing information

### 4. Test Configuration

```bash
python test_whatsapp_integration.py
```

### 5. Run the Application

```bash
python app.py
```

## 📱 Usage

### Web Interface
- **URL**: `http://localhost:5000/whatsapp`
- **Features**: Send messages, view statistics, manage conversations

### API Endpoints

#### Send WhatsApp Message
```bash
POST /whatsapp/send-message
Content-Type: application/json

{
    "to": "+1234567890",
    "message": "Hello from AI agent!"
}
```

#### Get Conversation History
```bash
GET /whatsapp/conversations/+1234567890
```

#### Get Statistics
```bash
GET /whatsapp/stats
```

#### Check Status
```bash
GET /whatsapp/status
```

### Webhook Configuration

Configure your Twilio webhook to point to:
```
http://your-domain.com/whatsapp/webhook
```

## 🎯 WhatsApp Agent Behavior

### Conversation Flow
1. **Greeting**: Welcomes users and asks how to help
2. **Information Collection**: Gathers user details step by step
3. **Event Booking**: Processes booking requests
4. **Confirmation**: Confirms bookings and provides details

### Supported Commands
- **Booking Requests**: "I want to book an event"
- **Event Information**: "What events are available?"
- **General Help**: "How can you help me?"

### User Information Collected
- First Name
- Last Name
- Phone Number
- Email Address
- Insurance Provider (for events)

## 📊 Admin Features

### Dashboard Integration
- WhatsApp statistics in admin dashboard
- Conversation monitoring
- Message history tracking
- Real-time status updates

### Statistics Available
- Total conversations
- Active conversations
- Completed bookings
- Average messages per conversation

## 🔧 Configuration Options

### WhatsApp Agent Settings
- **Model**: GPT-3.5-turbo (configurable)
- **Temperature**: 0.7 (for balanced responses)
- **Max Tokens**: 500 (response length limit)
- **Context Window**: Last 10 messages

### Twilio Settings
- **WhatsApp Number**: Your Twilio WhatsApp number
- **SMS Fallback**: Automatic fallback enabled
- **Webhook Validation**: Basic validation (production should use signatures)

## 🚨 Troubleshooting

### Common Issues

#### WhatsApp Integration Disabled
- **Cause**: Missing environment variables
- **Solution**: Check `.env` file and ensure all required variables are set

#### Message Sending Failed
- **Cause**: Invalid phone number format or Twilio credentials
- **Solution**: Ensure phone numbers include country code (+1, +44, etc.)

#### OpenAI API Errors
- **Cause**: Invalid API key or quota exceeded
- **Solution**: Check OpenAI dashboard for usage and billing

#### Webhook Not Receiving Messages
- **Cause**: Incorrect webhook URL or Twilio configuration
- **Solution**: Verify webhook URL in Twilio console

### Debug Mode
Enable debug logging by setting `DEBUG=True` in your `.env` file.

## 📈 Monitoring

### Health Check
```bash
GET /health
```

Response includes WhatsApp integration status and statistics.

### Logs
- Application logs show WhatsApp message processing
- Twilio webhook logs show incoming messages
- OpenAI API logs show conversation processing

## 🔒 Security Considerations

### Production Deployment
1. **Environment Variables**: Use secure environment variable management
2. **Webhook Validation**: Implement Twilio signature validation
3. **API Keys**: Rotate API keys regularly
4. **Rate Limiting**: Implement rate limiting for webhook endpoints
5. **HTTPS**: Use HTTPS for webhook URLs

### Data Privacy
- Conversation data is stored in memory (consider database for production)
- User phone numbers are logged (consider anonymization)
- OpenAI API calls include conversation context

## 🚀 Advanced Features

### Custom Prompts
Modify the WhatsApp agent prompt in `whatsapp_agent.py` to customize behavior.

### Database Integration
Consider integrating with the existing database system for persistent conversation storage.

### Multi-language Support
Extend the agent to support multiple languages by modifying the prompt and response handling.

## 📞 Support

For issues related to:
- **Twilio**: Check [Twilio Documentation](https://www.twilio.com/docs)
- **OpenAI**: Check [OpenAI Documentation](https://platform.openai.com/docs)
- **Integration**: Review logs and configuration

## 🎉 Success!

Once configured, your AI Calling and Chatting Agent will support both voice calls and WhatsApp messaging, providing a comprehensive communication solution for your users!
