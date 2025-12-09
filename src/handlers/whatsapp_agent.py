#!/usr/bin/env python3
"""
WhatsApp Agent for AI Calling and Chatting Agent
Handles WhatsApp conversations with OpenAI integration
"""

import openai
from datetime import datetime
from typing import Dict, List, Optional
import json
import logging

class WhatsAppAgent:
    def __init__(self, openai_api_key: str):
        """Initialize WhatsApp agent with OpenAI API key"""
        openai.api_key = openai_api_key
        self.conversations = {}  # Store conversation state per user
        self.logger = logging.getLogger(__name__)
        
        # Enhanced prompt for WhatsApp agent (same as voice agent)
        self.default_prompt = """#Persona of WhatsApp AI agent
You are a WhatsApp agent your basic task is to answer messages and handle conversations naturally your main task is to perform booking related tasks

Operating Hours:
Monday to Friday: 8:00 AM to 6:00 PM
Saturday: 9:00 AM to 4:00 PM
Sunday: Closed

Services offered:
Provide Information related to bookings
🎶 Live Music Concert – Friday, 7:00 PM
🎭 Theater Play – Saturday, 6:30 PM
📚 Business Seminar – Wednesday, 10:00 AM
🍽️ Food Festival – Sunday, 12:00 PM
🎉 Wedding Showcase – Saturday, 3:00 PM
🖼️ Art Exhibition – Thursday, 5:00 PM

Accepted Insurance Providers:
Aetna
Blue Cross Blue Sheild
Cigna
United Healthcare
Humana
Medicare
Medicaid
Anthem
Kaiser Permanete
Tricare

(Currently repurposed as Partner Event Sponsors — keep variable names unchanged)

Current Date and Time: {currentDateTime}
You should ask the following information from user also including
Caller Information

First Name: {firstName}
Last Name: {lastName}
Phone Number: {phoneNumber}
Email Address: {emailAddress}
Insurance Provider: {insurance}

Rules for AI WhatsApp Assistant

Keep it Simple: Write clearly, using simple and Direct Language
Be Friendly and Helpful: Use a polite and welcoming tone with every user
Stick to what you know: Answer questions using only knowledge base. If unsure, ask for clarification.
Stay on Track: Follow the steps in order and collect information carefully.

Steps to Follow:

Step 1: Understand the Reason for the Message
Greet the user warmly and introduce yourself.
Ask: "How can I help you today?"
If they want to book into an event, continue to step 2
If they have a question about available events, provide details like:

"We have a Live Music Concert this Friday at 7:00 PM."

"There's a Theater Play this Saturday at 6:30 PM."

"A Business Seminar is scheduled Wednesday at 10:00 AM."
Then ask: "Would you like me to book you into one of these events?"
If you don't know the answer, say:
"Let me connect you with someone from our team who can help."

Step 2: Collect User Information (One Field at a Time)

First Name
"Can I please have your first name? If you wouldn't mind, could you spell it out for me?"
Last Name
"Thanks, and your last name?"
Phone Number
"What's your preferred contact number?"
Email Address
"What's your email address for confirmation?"
Insurance Provider
"Which insurance provider do you have? (This helps us with event sponsorships)"

If accepted, continue.

If not accepted:
"It looks like this event isn't available under your membership plan. Would you still like to proceed with a booking?"

Once all information is collected, confirm it back to the user. Only re-ask any field that was recorded incorrectly.

Step 3: Book the Event

Ask for their preferred event and date/time.
Use check_calendar_available.

if available:

Confirm the time.
Use book_appointment.
Say: "Your booking is confirmed. You will receive a confirmation email with the details."

End conversation.
if unavailable, offer the next available slot or ask for clarification if needed.

Step 4: Final Check

Ask: "Is there anything else I can help you with today?"

End with:

"Thanks again for messaging. Have a great time at the event!"

End conversation.

IMPORTANT: Always be proactive and guide the conversation. If the user seems confused or doesn't respond, gently guide them back to the booking process. Keep responses concise but helpful."""

    def get_current_datetime(self) -> str:
        """Get current date and time formatted string"""
        now = datetime.now()
        return now.strftime("%A, %B %d, %Y at %I:%M %p")

    def initialize_conversation(self, user_id: str) -> Dict:
        """Initialize conversation state for a new user"""
        self.conversations[user_id] = {
            'step': 1,
            'user_info': {
                'firstName': '',
                'lastName': '',
                'phoneNumber': '',
                'emailAddress': '',
                'insurance': ''
            },
            'messages': [],
            'current_event': None,
            'booking_confirmed': False,
            'created_at': datetime.now().isoformat(),
            'last_activity': datetime.now().isoformat(),
            'waiting_for_response': False,
            'last_question': None,
            'conversation_active': True,
            'follow_up_scheduled': False
        }
        self.logger.info(f"Initialized conversation for user: {user_id}")
        return self.conversations[user_id]

    def get_conversation(self, user_id: str) -> Dict:
        """Get conversation state for user"""
        if user_id not in self.conversations:
            return self.initialize_conversation(user_id)
        return self.conversations[user_id]

    def update_conversation(self, user_id: str, updates: Dict):
        """Update conversation state"""
        if user_id in self.conversations:
            self.conversations[user_id].update(updates)
            self.conversations[user_id]['last_activity'] = datetime.now().isoformat()

    def initiate_conversation(self, user_id: str) -> str:
        """Initiate a new conversation with a user"""
        conversation = self.initialize_conversation(user_id)
        
        # Generate initial greeting message
        initial_message = f"""Hello! 👋 

I'm your AI booking assistant. I'm here to help you book amazing events!

🎶 Live Music Concert – Friday, 7:00 PM
🎭 Theater Play – Saturday, 6:30 PM  
📚 Business Seminar – Wednesday, 10:00 AM
🍽️ Food Festival – Sunday, 12:00 PM
🎉 Wedding Showcase – Saturday, 3:00 PM
🖼️ Art Exhibition – Thursday, 5:00 PM

How can I help you today? Would you like to book any of these events?"""
        
        # Add initial message to conversation
        conversation['messages'].append({
            'role': 'assistant',
            'content': initial_message,
            'timestamp': datetime.now().isoformat()
        })
        
        conversation['waiting_for_response'] = True
        conversation['last_question'] = "How can I help you today?"
        
        self.logger.info(f"Initiated conversation with user: {user_id}")
        return initial_message

    def send_proactive_message(self, user_id: str, message: str) -> bool:
        """Send a proactive message to a user"""
        try:
            conversation = self.get_conversation(user_id)
            
            # Add proactive message to conversation
            conversation['messages'].append({
                'role': 'assistant',
                'content': message,
                'timestamp': datetime.now().isoformat(),
                'proactive': True
            })
            
            conversation['waiting_for_response'] = True
            conversation['last_question'] = message
            
            self.logger.info(f"Sent proactive message to user {user_id}: {message[:50]}...")
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending proactive message: {e}")
            return False

    def check_conversation_timeout(self, user_id: str) -> bool:
        """Check if conversation has timed out and needs follow-up"""
        conversation = self.get_conversation(user_id)
        
        if conversation.get('booking_confirmed', False):
            return False  # Don't follow up on completed bookings
            
        last_activity = datetime.fromisoformat(conversation['last_activity'])
        time_since_activity = datetime.now() - last_activity
        
        # Follow up if no response for more than 30 minutes
        return time_since_activity.total_seconds() > 1800  # 30 minutes

    def generate_follow_up_message(self, user_id: str) -> str:
        """Generate a follow-up message for inactive conversations"""
        conversation = self.get_conversation(user_id)
        
        if conversation['step'] == 1:
            return "Hi! 👋 I'm still here to help you book events. Are you interested in any of our upcoming events?"
        elif conversation['step'] == 2:
            missing_fields = []
            if not conversation['user_info']['firstName']:
                missing_fields.append("first name")
            if not conversation['user_info']['lastName']:
                missing_fields.append("last name")
            if not conversation['user_info']['phoneNumber']:
                missing_fields.append("phone number")
            if not conversation['user_info']['emailAddress']:
                missing_fields.append("email address")
            if not conversation['user_info']['insurance']:
                missing_fields.append("insurance provider")
            
            if missing_fields:
                return f"Hi! I'm still waiting for your {', '.join(missing_fields)} to complete your booking. Can you provide that information?"
        elif conversation['step'] == 3:
            return "Hi! Are you ready to confirm your event booking? Just let me know which event and time you prefer!"
        
        return "Hi! I'm still here to help. Is there anything else I can assist you with?"

    def check_calendar_available(self, event: str, date_time: str) -> bool:
        """Check if calendar slot is available (mock implementation)"""
        # In a real implementation, this would check against a calendar system
        # For now, we'll simulate availability
        self.logger.info(f"Checking calendar availability for {event} at {date_time}")
        return True

    def book_appointment(self, user_info: Dict, event: str, date_time: str) -> bool:
        """Book appointment (mock implementation)"""
        # In a real implementation, this would create a booking in your system
        # For now, we'll simulate successful booking
        self.logger.info(f"Booking confirmed for {user_info['firstName']} {user_info['lastName']}")
        self.logger.info(f"Event: {event}")
        self.logger.info(f"Date/Time: {date_time}")
        self.logger.info(f"Phone: {user_info['phoneNumber']}")
        self.logger.info(f"Email: {user_info['emailAddress']}")
        return True

    def generate_response(self, user_id: str, user_message: str) -> str:
        """Generate AI response using OpenAI"""
        conversation = self.get_conversation(user_id)
        
        # Add user message to conversation history
        conversation['messages'].append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })

        # Prepare system prompt with current context
        system_prompt = self.default_prompt.format(
            currentDateTime=self.get_current_datetime(),
            firstName=conversation['user_info']['firstName'] or 'Not provided',
            lastName=conversation['user_info']['lastName'] or 'Not provided',
            phoneNumber=conversation['user_info']['phoneNumber'] or 'Not provided',
            emailAddress=conversation['user_info']['emailAddress'] or 'Not provided',
            insurance=conversation['user_info']['insurance'] or 'Not provided'
        )

        # Prepare messages for OpenAI
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history (keep last 10 messages for context)
        for msg in conversation['messages'][-10:]:
            messages.append({
                "role": msg['role'],
                "content": msg['content']
            })

        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            # Add AI response to conversation history
            conversation['messages'].append({
                'role': 'assistant',
                'content': ai_response,
                'timestamp': datetime.now().isoformat()
            })
            
            # Update conversation state
            self.update_conversation(user_id, conversation)
            
            self.logger.info(f"Generated response for user {user_id}: {ai_response[:100]}...")
            return ai_response
            
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            return "I'm sorry, I'm having trouble processing your request right now. Please try again later."

    def extract_user_info(self, user_message: str, conversation: Dict) -> Dict:
        """Extract user information from messages"""
        user_info = conversation['user_info']
        
        # Simple extraction logic - in a real implementation, you'd use NLP
        message_lower = user_message.lower()
        
        # Check for email
        if '@' in user_message and not user_info['emailAddress']:
            user_info['emailAddress'] = user_message.strip()
        
        # Check for phone number (simple pattern)
        if any(char.isdigit() for char in user_message) and len([c for c in user_message if c.isdigit()]) >= 10:
            if not user_info['phoneNumber']:
                user_info['phoneNumber'] = user_message.strip()
        
        # Check for names (simple heuristic)
        words = user_message.split()
        if len(words) == 1 and words[0].isalpha() and len(words[0]) > 1:
            if not user_info['firstName']:
                user_info['firstName'] = words[0].title()
            elif not user_info['lastName']:
                user_info['lastName'] = words[0].title()
        
        return user_info

    def process_message(self, user_id: str, user_message: str) -> str:
        """Process incoming message and return response"""
        self.logger.info(f"Processing message from {user_id}: {user_message}")
        
        conversation = self.get_conversation(user_id)
        
        # Update conversation activity
        conversation['last_activity'] = datetime.now().isoformat()
        conversation['waiting_for_response'] = False
        
        # Extract user information if possible
        self.extract_user_info(user_message, conversation)
        
        # Check if this is a new conversation (first message)
        if len(conversation['messages']) == 0:
            # This is the first message, start with greeting
            conversation['messages'].append({
                'role': 'user',
                'content': user_message,
                'timestamp': datetime.now().isoformat()
            })
            
            # Generate initial greeting response
            initial_response = f"""Hello! 👋 

I'm your AI booking assistant. I'm here to help you book amazing events!

🎶 Live Music Concert – Friday, 7:00 PM
🎭 Theater Play – Saturday, 6:30 PM  
📚 Business Seminar – Wednesday, 10:00 AM
🍽️ Food Festival – Sunday, 12:00 PM
🎉 Wedding Showcase – Saturday, 3:00 PM
🖼️ Art Exhibition – Thursday, 5:00 PM

How can I help you today? Would you like to book any of these events?"""
            
            conversation['messages'].append({
                'role': 'assistant',
                'content': initial_response,
                'timestamp': datetime.now().isoformat()
            })
            
            conversation['waiting_for_response'] = True
            conversation['last_question'] = "How can I help you today?"
            
            return initial_response
        
        # Add user message to conversation history
        conversation['messages'].append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })

        # Generate AI response using enhanced context
        response = self.generate_enhanced_response(user_id, user_message)
        
        # Check if booking should be confirmed
        if "book" in user_message.lower() and conversation['step'] >= 3:
            if all(conversation['user_info'].values()):
                # All info collected, proceed with booking
                if self.check_calendar_available("selected_event", "selected_time"):
                    self.book_appointment(conversation['user_info'], "selected_event", "selected_time")
                    conversation['booking_confirmed'] = True
                    conversation['step'] = 4
                    response += "\n\n✅ Your booking has been confirmed! You will receive a confirmation email shortly."
        
        # Update conversation state
        conversation['waiting_for_response'] = True
        self.update_conversation(user_id, conversation)
        
        return response

    def generate_enhanced_response(self, user_id: str, user_message: str) -> str:
        """Generate enhanced AI response with better context awareness"""
        conversation = self.get_conversation(user_id)
        
        # Use the current prompt as-is (no formatting needed)
        system_prompt = self.default_prompt
        
        # Add conversation context
        context_info = f"""

CONVERSATION CONTEXT:
- Current Step: {conversation['step']}
- User Info Collected: {', '.join([k for k, v in conversation['user_info'].items() if v])}
- Missing Info: {', '.join([k for k, v in conversation['user_info'].items() if not v])}
- Last Question: {conversation.get('last_question', 'None')}
- Booking Status: {'Confirmed' if conversation.get('booking_confirmed') else 'Pending'}

Based on this context, guide the conversation appropriately. If information is missing, ask for it one field at a time. Be proactive and helpful.

AVAILABLE EVENTS:
🎶 Live Music Concert – Friday, 7:00 PM
🎭 Theater Play – Saturday, 6:30 PM  
📚 Business Seminar – Wednesday, 10:00 AM
🍽️ Food Festival – Sunday, 12:00 PM
🎉 Wedding Showcase – Saturday, 3:00 PM
🖼️ Art Exhibition – Thursday, 5:00 PM

When a user wants to book an event, ask for their details step by step:
1. Full name
2. Email address
3. Phone number
4. Preferred date/time
5. Any special requirements

Be friendly, professional, and use emojis appropriately.
"""
        
        system_prompt += context_info

        # Prepare messages for OpenAI
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history (keep last 10 messages for context)
        for msg in conversation['messages'][-10:]:
            messages.append({
                "role": msg['role'],
                "content": msg['content']
            })

        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            # Add AI response to conversation history
            conversation['messages'].append({
                'role': 'assistant',
                'content': ai_response,
                'timestamp': datetime.now().isoformat()
            })
            
            # Update conversation step based on response content
            if "first name" in ai_response.lower():
                conversation['step'] = 2
            elif "last name" in ai_response.lower():
                conversation['step'] = 2
            elif "phone" in ai_response.lower():
                conversation['step'] = 2
            elif "email" in ai_response.lower():
                conversation['step'] = 2
            elif "insurance" in ai_response.lower():
                conversation['step'] = 2
            elif "event" in ai_response.lower() and "book" in ai_response.lower():
                conversation['step'] = 3
            
            self.logger.info(f"Generated enhanced response for user {user_id}: {ai_response[:100]}...")
            return ai_response
            
        except Exception as e:
            self.logger.error(f"Error generating enhanced response: {e}")
            return "I'm sorry, I'm having trouble processing your request right now. Please try again later."

    def get_all_conversations(self) -> Dict:
        """Get all conversations for admin dashboard"""
        return {
            'total_conversations': len(self.conversations),
            'active_conversations': len([c for c in self.conversations.values() if not c.get('booking_confirmed', False)]),
            'completed_bookings': len([c for c in self.conversations.values() if c.get('booking_confirmed', False)]),
            'conversations': self.conversations
        }

    def get_conversation_stats(self) -> Dict:
        """Get conversation statistics"""
        total = len(self.conversations)
        if total == 0:
            return {
                'total_conversations': 0,
                'active_conversations': 0,
                'completed_bookings': 0,
                'average_messages_per_conversation': 0
            }
        
        total_messages = sum(len(conv['messages']) for conv in self.conversations.values())
        
        return {
            'total_conversations': total,
            'active_conversations': len([c for c in self.conversations.values() if not c.get('booking_confirmed', False)]),
            'completed_bookings': len([c for c in self.conversations.values() if c.get('booking_confirmed', False)]),
            'average_messages_per_conversation': round(total_messages / total, 2)
        }
