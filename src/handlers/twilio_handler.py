#!/usr/bin/env python3
"""
Twilio Handler for WhatsApp integration
Handles WhatsApp messaging through Twilio API
"""

from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
import logging
import os

class TwilioHandler:
    def __init__(self):
        """Initialize Twilio handler with credentials"""
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.whatsapp_number = os.getenv('TWILIO_WHATSAPP_NUMBER', '+14155238886')
        
        if not self.account_sid or not self.auth_token:
            raise ValueError("Twilio credentials not found. Please set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN environment variables.")
        
        self.client = Client(self.account_sid, self.auth_token)
        self.logger = logging.getLogger(__name__)
        
        self.logger.info(f"Twilio handler initialized with WhatsApp number: {self.whatsapp_number}")

    def send_whatsapp_message(self, to_number: str, message: str) -> bool:
        """Send WhatsApp message using Twilio"""
        try:
            # First try WhatsApp
            whatsapp_success = self._try_whatsapp_message(to_number, message)
            if whatsapp_success:
                return True
            
            # If WhatsApp fails, try SMS as fallback
            self.logger.warning("WhatsApp failed, trying SMS as fallback")
            return self._try_sms_message(to_number, message)
            
        except Exception as e:
            self.logger.error(f"Error sending message: {e}")
            return False

    def _try_whatsapp_message(self, to_number: str, message: str) -> bool:
        """Try to send WhatsApp message"""
        try:
            # Format the number for WhatsApp
            if not to_number.startswith('whatsapp:'):
                to_number = f"whatsapp:{to_number}"
            
            if not self.whatsapp_number.startswith('whatsapp:'):
                from_number = f"whatsapp:{self.whatsapp_number}"
            else:
                from_number = self.whatsapp_number

            message_obj = self.client.messages.create(
                body=message,
                from_=from_number,
                to=to_number
            )
            
            self.logger.info(f"WhatsApp message sent successfully: {message_obj.sid}")
            return True
            
        except Exception as e:
            self.logger.warning(f"WhatsApp message failed: {e}")
            return False

    def _try_sms_message(self, to_number: str, message: str) -> bool:
        """Send SMS message as fallback"""
        try:
            # Remove whatsapp: prefix if present
            clean_number = to_number.replace('whatsapp:', '')
            
            # Use regular phone number for SMS
            from_number = self.whatsapp_number.replace('whatsapp:', '')
            
            message_obj = self.client.messages.create(
                body=f"[WhatsApp Agent] {message}",
                from_=from_number,
                to=clean_number
            )
            
            self.logger.info(f"SMS message sent successfully: {message_obj.sid}")
            return True
            
        except Exception as e:
            self.logger.error(f"SMS message failed: {e}")
            return False

    def create_twiml_response(self, message: str) -> str:
        """Create TwiML response for webhook"""
        response = MessagingResponse()
        response.message(message)
        return str(response)

    def validate_webhook_request(self, request) -> bool:
        """Validate incoming webhook request"""
        # In production, you should validate the Twilio signature
        # For now, we'll do basic validation
        return request.method == 'POST' and request.form.get('From') is not None

    def extract_message_data(self, request) -> dict:
        """Extract message data from webhook request"""
        return {
            'from': request.form.get('From', '').replace('whatsapp:', ''),
            'to': request.form.get('To', '').replace('whatsapp:', ''),
            'body': request.form.get('Body', ''),
            'message_sid': request.form.get('MessageSid', ''),
            'account_sid': request.form.get('AccountSid', '')
        }

    def get_account_info(self) -> dict:
        """Get Twilio account information"""
        try:
            account = self.client.api.accounts(self.account_sid).fetch()
            return {
                'account_sid': account.sid,
                'friendly_name': account.friendly_name,
                'status': account.status,
                'whatsapp_number': self.whatsapp_number
            }
        except Exception as e:
            self.logger.error(f"Error fetching account info: {e}")
            return {
                'account_sid': self.account_sid,
                'friendly_name': 'Unknown',
                'status': 'Unknown',
                'whatsapp_number': self.whatsapp_number,
                'error': str(e)
            }
