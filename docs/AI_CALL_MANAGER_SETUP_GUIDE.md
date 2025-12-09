# AI Call Manager Setup Guide

## Overview
This guide will help you fix common issues with the AI Call Manager and ensure it's properly configured.

## Common Issues and Solutions

### 1. "Retell AI API key not configured" Error

**Problem**: The system is using default/placeholder API keys.

**Solution**:
1. Create a `.env` file in your project root
2. Add your actual Retell AI credentials:

```env
# Retell AI Configuration
RETELL_API_KEY=your_actual_retell_api_key_here
RETELL_AGENT_ID=your_actual_retell_agent_id_here
RETELL_BASE_URL=https://api.retellai.com/v2
RETELL_NUMBER=+18567024541
```

### 2. "Agent not found" Error

**Problem**: The Agent ID doesn't exist or is incorrect.

**Solution**:
1. Log into your Retell AI dashboard
2. Copy the correct Agent ID from your agent settings
3. Update the `.env` file with the correct Agent ID

### 3. "Authentication failed" Error

**Problem**: Invalid API key or expired credentials.

**Solution**:
1. Verify your API key in the Retell AI dashboard
2. Generate a new API key if needed
3. Update the `.env` file with the new key

### 4. Phone Number Format Issues

**Problem**: Calls fail due to incorrect phone number formatting.

**Solution**:
- Use international format: `+1234567890`
- Include country code (e.g., `+92` for Pakistan, `+1` for US)
- Remove spaces, dashes, and parentheses

### 5. Call Status Not Updating

**Problem**: Call status remains "Unknown" or doesn't update.

**Solution**:
1. Ensure webhook endpoint is configured in Retell AI dashboard
2. Set webhook URL to: `https://yourdomain.com/webhook`
3. Test webhook connectivity

## Step-by-Step Setup

### Step 1: Get Retell AI Credentials

1. Sign up at [Retell AI](https://retellai.com)
2. Create a new agent
3. Get your API key and Agent ID from the dashboard
4. Note your Retell phone number

### Step 2: Configure Environment Variables

Create a `.env` file with:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True

# Retell AI Configuration
RETELL_API_KEY=your_retell_api_key_here
RETELL_AGENT_ID=your_retell_agent_id_here
RETELL_BASE_URL=https://api.retellai.com/v2
RETELL_NUMBER=+18567024541

# Optional: WhatsApp Configuration
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_WHATSAPP_NUMBER=+14155238886
OPENAI_API_KEY=your_openai_api_key_here
```

### Step 3: Test Configuration

1. Start the application: `python app.py`
2. Go to the Call Interface
3. Click "Check Config" button
4. Verify all components show "✅ Configuration OK!"

### Step 4: Configure Webhook (Optional)

For call status updates:

1. In Retell AI dashboard, go to Webhooks
2. Add webhook URL: `https://yourdomain.com/webhook`
3. Enable events: `call_started`, `call_ended`, `call_failed`

### Step 5: Test a Call

1. Enter a valid phone number (e.g., `+1234567890`)
2. Click "Initiate AI Call"
3. Check call status using the "Check Status" button

## Troubleshooting

### Check Configuration Status
Visit: `http://localhost:5000/api/config-check`

### View Application Logs
Check console output for detailed error messages.

### Test API Connection
```bash
curl -X GET "https://api.retellai.com/v2/get-agent/YOUR_AGENT_ID" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

### Common Error Codes

- **401**: Authentication failed - check API key
- **404**: Agent not found - check Agent ID
- **400**: Invalid request - check phone number format
- **429**: Rate limit exceeded - wait and retry

## Features Added in This Fix

1. **Enhanced Error Handling**: Better error messages and validation
2. **Configuration Check**: Built-in configuration validation
3. **Phone Number Validation**: Improved phone number formatting
4. **Call Status Tracking**: Better call status monitoring
5. **Timeout Handling**: Proper timeout management for API calls
6. **Logging**: Enhanced logging for debugging

## Support

If you continue to experience issues:

1. Check the application logs for detailed error messages
2. Verify your Retell AI account is active and has credits
3. Test with a simple phone number first
4. Contact Retell AI support for API-related issues

## Quick Test Commands

```bash
# Test configuration
curl http://localhost:5000/api/config-check

# Test health
curl http://localhost:5000/health

# Test call (replace with actual values)
curl -X POST http://localhost:5000/make_call \
  -d "phone_number=+1234567890"
```
