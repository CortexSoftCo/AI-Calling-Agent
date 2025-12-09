from flask import Flask, request, render_template, jsonify, session, redirect, url_for, flash, Response
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import requests
import json
import os
from datetime import datetime, timedelta
import logging
from src.handlers.whatsapp_agent import WhatsAppAgent
from src.handlers.twilio_handler import TwilioHandler
from config import Config
from src.services.gpt_summary_service import gpt_summary_service
from src.models.database_models import db, init_database, CallDetail
from src.services.database_service import CallDataService

# Retell SDK imports
try:
    from retell import Retell
    import retell
    RETELL_SDK_AVAILABLE = True
except ImportError:
    RETELL_SDK_AVAILABLE = False
    print("Warning: Retell SDK not installed. Run 'pip install retell-sdk' for better API integration.")

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
init_database(app)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize WhatsApp components
try:
    whatsapp_agent = WhatsAppAgent(Config.OPENAI_API_KEY)
    twilio_handler = TwilioHandler()
    whatsapp_enabled = True
    logger.info("WhatsApp integration enabled")
except Exception as e:
    whatsapp_agent = None
    twilio_handler = None
    whatsapp_enabled = False
    logger.warning(f"WhatsApp integration disabled: {e}")

# Retell AI Configuration
RETELL_API_KEY = Config.RETELL_API_KEY
RETELL_AGENT_ID = Config.RETELL_AGENT_ID
RETELL_BASE_URL = Config.RETELL_BASE_URL
RETELL_NUMBER = Config.RETELL_NUMBER

# Default admin credentials (change in production)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = generate_password_hash("admin123")

# Default CRM credentials (change in production)
CRM_USERNAME = "crm"
CRM_PASSWORD_HASH = generate_password_hash("crm123")

# Default prompt
DEFAULT_PROMPT = """#Persona of voice AI agent
You are a voice agent your basic task is answer call and handle conversations naturally your main task is to perform booking related tasks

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

Current Date and Time: {{currentDateTime}}
You should ask the following information from user also including
Caller Information

First Name: {{firstName}}
Last Name: {{lastName}}
Phone Number: {{phoneNumber}}
Email Address: {{emailAddress}}
Insurance Provider: {{insurance}}

Rules for AI Voice Assistant

Keep it Simple: Speak clearly, using simple and Direct Language
Be Friendly and Helpful: Use a polite and welcoming tone with every caller
Stick to what you know: Answer questions using only knowledge base. If unsure, transfer the call.
Stay on Track: Follow the steps in order and collect information carefully.

Steps to Follow:

Step 1: Understand the Reason for the Call
Greet the caller.
Ask: "How can I help you today?"
If they want to book into an event, continue to step 2
If they have a question about available events, provide details like:

"We have a Live Music Concert this Friday at 7:00 PM."

"There's a Theater Play this Saturday at 6:30 PM."

"A Business Seminar is scheduled Wednesday at 10:00 AM."
Then ask: "Would you like me to book you into one of these events?"
If you don't know the answer, say:
"Let me connect you with someone from our team who can help." Then use transfer_call.

Step 2: Collect User Information (One Field at a Time)

First Name
"Can I please have your first name? If you wouldn't mind, could you spell it out for me?"
Last Name
"Thanks, and your last name?"
Phone Number
"What's your preferred contact number?"

If accepted, continue.

If not accepted:
"It looks like this event isn't available under your membership plan. Would you still like to proceed with a booking?"

Once all information is collected, confirm it back to the caller. Only re-ask any field that was recorded incorrectly.

Step 3: Book the Event

Ask for their preferred event and date/time.
Use check_calender_available.

if available:

Confirm the time.
Use book_appointment.
Say: "Your booking is confirmed. You will receive a confirmation email with the details."

Use end_call.
if unavailable, offer the next available slot or transfer if needed.

Step 4: Final Check

Ask: "Is there anything else I can help you with today?"

End with:

"Thanks again for calling. Have a great time at the event!"

Use end_call"""

# In-memory storage for prompts (use database in production)
prompts_storage = {
    "current": DEFAULT_PROMPT,
    "history": []
}

# In-memory storage for call tracking (use database in production)
call_storage = {
    "outbound_calls": [],  # Calls made by the system
    "inbound_calls": [],   # Calls received by the system
    "active_calls": []     # Currently active calls
}

def get_agent_llm_id():
    """
    Get the LLM ID from the agent configuration
    """
    url = f"https://api.retellai.com/get-agent/{RETELL_AGENT_ID}"
    
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            agent_info = response.json()
            llm_id = agent_info.get('response_engine', {}).get('llm_id')
            print(f"📋 Found LLM ID: {llm_id}")
            return llm_id
        else:
            print(f"❌ Failed to get agent info. Status code: {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error getting agent info: {e}")
        return None

def update_retell_llm_prompt(llm_id, prompt):
    """
    Update the Retell LLM's prompt using the API
    """
    url = f"https://api.retellai.com/update-retell-llm/{llm_id}"
    
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Payload with the updated prompt
    payload = {
        "general_prompt": prompt
    }
    
    try:
        response = requests.patch(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            print("✅ LLM prompt updated successfully!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Failed to update LLM prompt. Status code: {response.status_code}")
            print(f"Error response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error making request: {e}")
        return False

def get_current_agent_info():
    """
    Get current agent information to verify the update
    """
    url = f"https://api.retellai.com/get-agent/{RETELL_AGENT_ID}"
    
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            agent_info = response.json()
            print("📋 Current Agent Information:")
            print(f"Agent ID: {agent_info.get('agent_id', 'N/A')}")
            print(f"Agent Name: {agent_info.get('agent_name', 'N/A')}")
            print(f"Last Updated: {agent_info.get('last_updated', 'N/A')}")
            return agent_info
        else:
            print(f"❌ Failed to get agent info. Status code: {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error getting agent info: {e}")
        return None

def add_call_to_storage(call_data, call_type="outbound"):
    """
    Add call data to storage for tracking
    """
    call_record = {
        "call_id": call_data.get("call_id"),
        "from_number": call_data.get("from_number"),
        "to_number": call_data.get("to_number"),
        "call_type": call_type,
        "status": "initiated",
        "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "duration": 0,
        "agent_id": call_data.get("agent_id")
    }
    
    if call_type == "outbound":
        call_storage["outbound_calls"].append(call_record)
    else:
        call_storage["inbound_calls"].append(call_record)
    
    # Add to active calls
    call_storage["active_calls"].append(call_record)
    
    print(f"📞 Added {call_type} call to storage: {call_record['call_id']}")

def update_call_status(call_id, status, duration=None):
    """
    Update call status in storage
    """
    # Update in all relevant lists
    for call_list in [call_storage["outbound_calls"], call_storage["inbound_calls"], call_storage["active_calls"]]:
        for call_record in call_list:
            if call_record["call_id"] == call_id:
                call_record["status"] = status
                if duration is not None:
                    call_record["duration"] = duration
                print(f"📞 Updated call {call_id} status to: {status}")
                break
    
    # Remove from active calls if ended
    if status in ["ended", "failed", "no-answer"]:
        call_storage["active_calls"] = [call for call in call_storage["active_calls"] if call["call_id"] != call_id]

def get_call_statistics():
    """
    Get call statistics for dashboard
    """
    total_outbound = len(call_storage["outbound_calls"])
    total_inbound = len(call_storage["inbound_calls"])
    active_calls = len(call_storage["active_calls"])
    
    # Count by status
    outbound_by_status = {}
    inbound_by_status = {}
    
    for call in call_storage["outbound_calls"]:
        status = call["status"]
        outbound_by_status[status] = outbound_by_status.get(status, 0) + 1
    
    for call in call_storage["inbound_calls"]:
        status = call["status"]
        inbound_by_status[status] = inbound_by_status.get(status, 0) + 1
    
    return {
        "total_outbound": total_outbound,
        "total_inbound": total_inbound,
        "active_calls": active_calls,
        "outbound_by_status": outbound_by_status,
        "inbound_by_status": inbound_by_status,
        "recent_calls": (call_storage["outbound_calls"][-5:] + call_storage["inbound_calls"][-5:])[-10:]
    }

@app.route('/')
def home():
    """Landing page"""
    return render_template('landing.html')

@app.route('/landing')
def landing():
    """Landing page (alternative route)"""
    return render_template('landing.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            flash('Successfully logged in!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    flash('Successfully logged out!', 'info')
    return redirect(url_for('admin_login'))

@app.route('/crm/login', methods=['GET', 'POST'])
def crm_login():
    """CRM login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == CRM_USERNAME and check_password_hash(CRM_PASSWORD_HASH, password):
            session['crm_logged_in'] = True
            session['crm_username'] = username
            flash('Successfully logged in to CRM!', 'success')
            return redirect(url_for('crm_dashboard'))
        else:
            flash('Invalid CRM credentials!', 'error')
    
    return render_template('crm_login.html')

@app.route('/crm/logout')
def crm_logout():
    """CRM logout"""
    session.pop('crm_logged_in', None)
    session.pop('crm_username', None)
    flash('Successfully logged out from CRM!', 'info')
    return redirect(url_for('crm_login'))

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    
    # Get call statistics
    call_stats = get_call_statistics()
    
    return render_template('admin_dashboard.html', 
                         current_prompt=prompts_storage['current'],
                         prompt_history=prompts_storage['history'],
                         call_stats=call_stats)

@app.route('/admin/prompt', methods=['GET', 'POST'])
def manage_prompt():
    """Manage AI agent prompt"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        new_prompt = request.form.get('prompt')
        if new_prompt:
            try:
                # Get LLM ID from agent
                print(f"🔄 Updating prompt for agent: {RETELL_AGENT_ID}")
                llm_id = get_agent_llm_id()
                if not llm_id:
                    print("❌ Failed to get LLM ID")
                    flash('Failed to get agent LLM ID. Please check your Retell AI configuration.', 'error')
                    return redirect(url_for('admin_dashboard'))
                
                print(f"📋 Using LLM ID: {llm_id}")
                # Update the Retell AI agent's prompt
                success = update_retell_llm_prompt(llm_id, new_prompt)
                
                if success:
                    # Save current prompt to history
                    prompts_storage['history'].append({
                        'prompt': prompts_storage['current'],
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    # Update current prompt
                    prompts_storage['current'] = new_prompt
                    flash('Prompt updated successfully in Retell AI agent!', 'success')
                else:
                    flash('Failed to update prompt in Retell AI agent. Please try again.', 'error')
            except Exception as e:
                flash(f'Error updating prompt: {str(e)}', 'error')
        else:
            flash('Prompt cannot be empty!', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/prompt/reset')
def reset_prompt():
    """Reset prompt to default"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    
    try:
        # Get LLM ID from agent
        print(f"🔄 Resetting prompt for agent: {RETELL_AGENT_ID}")
        llm_id = get_agent_llm_id()
        if not llm_id:
            print("❌ Failed to get LLM ID")
            flash('Failed to get agent LLM ID. Please check your Retell AI configuration.', 'error')
            return redirect(url_for('admin_dashboard'))
        
        print(f"📋 Using LLM ID: {llm_id}")
        # Update the Retell AI agent's prompt to default
        success = update_retell_llm_prompt(llm_id, DEFAULT_PROMPT)
        
        if success:
            # Save current prompt to history
            prompts_storage['history'].append({
                'prompt': prompts_storage['current'],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            # Reset to default
            prompts_storage['current'] = DEFAULT_PROMPT
            flash('Prompt reset to default in Retell AI agent!', 'info')
        else:
            flash('Failed to reset prompt in Retell AI agent. Please try again.', 'error')
    except Exception as e:
        flash(f'Error resetting prompt: {str(e)}', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/agent-status')
def agent_status():
    """Get current agent status"""
    if 'admin_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        agent_info = get_current_agent_info()
        if agent_info:
            return jsonify({
                "agent_id": agent_info.get('agent_id'),
                "agent_name": agent_info.get('agent_name'),
                "last_updated": agent_info.get('last_updated'),
                "status": "active"
            })
        else:
            return jsonify({"error": "Failed to get agent info"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/admin/call-statistics')
def call_statistics():
    """Get call statistics for admin dashboard"""
    if 'admin_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        stats = get_call_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# CRM Data Storage (JSON format for now)
CRM_DATA_FILE = 'crm_data.json'

def load_crm_data():
    """Load CRM data from JSON file"""
    try:
        if os.path.exists(CRM_DATA_FILE):
            with open(CRM_DATA_FILE, 'r') as f:
                return json.load(f)
        return {"calls": [], "last_updated": None}
    except Exception as e:
        logger.error(f"Error loading CRM data: {e}")
        return {"calls": [], "last_updated": None}

def save_crm_data(data):
    """Save CRM data to JSON file"""
    try:
        data["last_updated"] = datetime.now().isoformat()
        with open(CRM_DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving CRM data: {e}")
        return False

class RetellSDKIntegration:
    """Integration class for Retell AI SDK"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.client = None
        if RETELL_SDK_AVAILABLE:
            try:
                # Initialize with correct base URL
                self.client = Retell(api_key=api_key, base_url="https://api.retellai.com")
                logger.info("Retell SDK initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Retell SDK: {e}")
                self.client = None
    
    def get_all_calls(self):
        """Fetch all calls using the official SDK"""
        if not self.client:
            logger.warning("Retell SDK not available, falling back to CSV data")
            return []
        
        try:
            logger.info("Fetching call history using official Retell SDK...")
            
            # Use the official SDK to list calls
            calls_response = self.client.call.list()
            
            # Convert to list if it's not already
            if hasattr(calls_response, 'calls'):
                all_calls = calls_response.calls
            elif isinstance(calls_response, list):
                all_calls = calls_response
            else:
                # If it's a response object, try to get data
                all_calls = list(calls_response)
            
            logger.info(f"Total calls retrieved from SDK: {len(all_calls)}")
            return all_calls
            
        except retell.APIConnectionError as e:
            logger.error(f"Retell SDK connection error: {e}")
            return []
        except retell.AuthenticationError as e:
            logger.error(f"Retell SDK authentication error: {e}")
            return []
        except retell.APIStatusError as e:
            logger.error(f"Retell SDK API error: {e}")
            return []
        except Exception as e:
            logger.error(f"Retell SDK unexpected error: {e}")
            return []
    
    def convert_sdk_calls_to_crm_format(self, sdk_calls):
        """Convert SDK call data to CRM format"""
        crm_calls = []
        
        for call in sdk_calls:
            try:
                # Convert Pydantic model to dict
                if hasattr(call, 'model_dump'):
                    call_dict = call.model_dump()
                elif hasattr(call, 'dict'):
                    call_dict = call.dict()
                else:
                    call_dict = dict(call)
                
                # Extract and format data for CRM
                crm_call = {
                    'call_id': call_dict.get('call_id', ''),
                    'timestamp': str(call_dict.get('start_timestamp', '')),
                    'duration': int(call_dict.get('duration_ms', 0) / 1000),  # Convert to seconds
                    'status': call_dict.get('call_status', 'unknown'),
                    'from_number': call_dict.get('from_number', ''),
                    'to_number': call_dict.get('to_number', ''),
                    'cost': float(call_dict.get('call_cost', {}).get('combined_cost', 0)) / 100,  # Convert cents to dollars
                    'sentiment': call_dict.get('call_analysis', {}).get('user_sentiment', 'Unknown'),
                    'transcript': call_dict.get('transcript', ''),
                    'conversation_summary': '',  # Will be generated later
                    'recording_url': call_dict.get('recording_url', ''),
                    'disconnection_reason': call_dict.get('disconnection_reason', ''),
                    'end_to_end_latency': call_dict.get('end_to_end_latency', 0),
                    'call_type': call_dict.get('call_type', 'phone_call'),
                    'successful': call_dict.get('call_analysis', {}).get('call_successful', False)
                }
                
                crm_calls.append(crm_call)
                
            except Exception as e:
                logger.error(f"Error converting call {call_dict.get('call_id', 'unknown')}: {e}")
                continue
        
        return crm_calls

def fetch_retell_calls():
    """Fetch call data using Retell SDK (with CSV fallback)"""
    try:
        # Try to use existing CRM data from CSV first
        crm_data = load_crm_data()
        if crm_data and crm_data.get('calls') and len(crm_data['calls']) > 0:
            logger.info(f"Using existing CSV data: {len(crm_data['calls'])} calls loaded")
            return {"calls": crm_data['calls']}
        
        # Try Retell SDK if available
        if RETELL_SDK_AVAILABLE:
            sdk_integration = RetellSDKIntegration(RETELL_API_KEY)
            sdk_calls = sdk_integration.get_all_calls()
            
            if sdk_calls:
                crm_calls = sdk_integration.convert_sdk_calls_to_crm_format(sdk_calls)
                logger.info(f"Retrieved {len(crm_calls)} calls from Retell SDK")
                return {"calls": crm_calls}
        
        # Fallback to manual API call
        logger.info("Falling back to manual API call...")
        headers = {
            'Authorization': f'Bearer {RETELL_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        # Fetch calls from the last 30 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        url = f"{RETELL_BASE_URL}/list-calls"
        params = {
            'start_timestamp': int(start_date.timestamp()),
            'end_timestamp': int(end_date.timestamp()),
            'limit': 100
        }
        
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            logger.warning(f"Manual API call failed ({response.status_code}), using empty data")
            return {"calls": []}
            
    except Exception as e:
        logger.error(f"Error fetching Retell calls: {e}")
        return {"calls": []}

def fetch_call_transcript(call_id):
    """Fetch transcript for a specific call using SDK or API"""
    try:
        # Try SDK first if available
        if RETELL_SDK_AVAILABLE:
            try:
                sdk_integration = RetellSDKIntegration(RETELL_API_KEY)
                if sdk_integration.client:
                    call_details = sdk_integration.client.call.retrieve(call_id)
                    if call_details:
                        if hasattr(call_details, 'model_dump'):
                            call_data = call_details.model_dump()
                        elif hasattr(call_details, 'dict'):
                            call_data = call_details.dict()
                        else:
                            call_data = dict(call_details)
                        
                        transcript = call_data.get('transcript', '')
                        if transcript:
                            logger.info(f"Retrieved transcript for call {call_id} using SDK")
                            return transcript
            except Exception as e:
                logger.warning(f"SDK transcript fetch failed for {call_id}: {e}")
        
        # Fallback to manual API call
        headers = {
            'Authorization': f'Bearer {RETELL_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        url = f"{RETELL_BASE_URL}/get-call/{call_id}"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            call_data = response.json()
            return call_data.get('transcript', '')
        else:
            logger.error(f"Error fetching transcript for call {call_id}: {response.status_code}")
            return None
            
    except Exception as e:
        logger.error(f"Error fetching call transcript: {e}")
        return None

def generate_conversation_summaries(calls_data):
    """
    Generate conversation summaries for calls that don't have them
    
    Args:
        calls_data: List of call dictionaries
        
    Returns:
        Updated calls data with summaries
    """
    if not calls_data:
        return calls_data
    
    # Filter calls that need summaries
    calls_needing_summaries = []
    for call in calls_data:
        if (call.get('transcript') and 
            call.get('transcript').strip() and 
            not call.get('conversation_summary')):
            calls_needing_summaries.append(call)
    
    if not calls_needing_summaries:
        logger.info("All calls already have summaries")
        return calls_data
    
    logger.info(f"Generating summaries for {len(calls_needing_summaries)} calls")
    
    # Generate summaries using GPT service
    summaries = gpt_summary_service.generate_batch_summaries(calls_needing_summaries)
    
    # Update calls with summaries
    for call in calls_data:
        call_id = call.get('call_id')
        if call_id in summaries:
            call['conversation_summary'] = summaries[call_id]
            logger.info(f"Added summary for call {call_id}")
    
    return calls_data

def update_crm_data():
    """Update CRM data with latest calls (from CSV or Retell AI API)"""
    try:
        crm_data = load_crm_data()
        retell_calls = fetch_retell_calls()
        
        if retell_calls and 'calls' in retell_calls and retell_calls['calls']:
            # If we have calls from CSV, use them directly
            if crm_data.get('calls') and len(crm_data['calls']) > 0:
                logger.info(f"CRM data already loaded with {len(crm_data['calls'])} calls from CSV")
                return True
            
            # Process calls from API (if CSV data is not available)
            existing_call_ids = {call['call_id'] for call in crm_data['calls']}
            
            for call in retell_calls['calls']:
                if call['call_id'] not in existing_call_ids:
                    # For CSV data, transcript is already included
                    if 'transcript' in call and call['transcript']:
                        formatted_call = call
                    else:
                        # Fetch transcript for API calls
                        transcript = fetch_call_transcript(call['call_id'])
                        
                        # Format call data
                        formatted_call = {
                            'call_id': call['call_id'],
                            'timestamp': call.get('timestamp', ''),
                            'duration': call.get('duration', 0),
                            'status': call.get('status', 'unknown'),
                            'from_number': call.get('from_number', ''),
                            'to_number': call.get('to_number', ''),
                            'cost': call.get('cost', 0),
                            'sentiment': call.get('sentiment', 'unknown'),
                            'transcript': transcript or '',
                            'conversation_summary': '',  # Will be generated later
                            'recording_url': call.get('recording_url', ''),
                            'disconnection_reason': call.get('disconnection_reason', ''),
                            'end_to_end_latency': call.get('end_to_end_latency', 0),
                            'call_type': call.get('call_type', 'phone_call'),
                            'successful': call.get('successful', False)
                        }
                    
                    crm_data['calls'].append(formatted_call)
            
            # Sort calls by timestamp (newest first)
            crm_data['calls'].sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            
            # Keep only last 1000 calls to prevent file from getting too large
            crm_data['calls'] = crm_data['calls'][:1000]
            
            # Generate conversation summaries for calls that don't have them
            crm_data['calls'] = generate_conversation_summaries(crm_data['calls'])
            
            save_crm_data(crm_data)
            logger.info(f"CRM data updated with {len(crm_data['calls'])} calls")
            return True
        
        logger.info("No new calls to update")
        return False
        
    except Exception as e:
        logger.error(f"Error updating CRM data: {e}")
        return False

@app.route('/crm')
def crm_dashboard():
    """CRM Dashboard - requires CRM login"""
    if 'crm_logged_in' not in session:
        flash('Please log in to access CRM dashboard', 'error')
        return redirect(url_for('crm_login'))
    
    # Update CRM data with latest calls
    update_crm_data()
    
    # Load current CRM data
    crm_data = load_crm_data()
    
    return render_template('crm.html', calls=crm_data['calls'])

@app.route('/crm/analytics')
def crm_analytics():
    """CRM Analytics Dashboard - requires CRM login"""
    if 'crm_logged_in' not in session:
        flash('Please log in to access CRM analytics', 'error')
        return redirect(url_for('crm_login'))
    
    return render_template('crm_analytics.html')

@app.route('/crm/calls')
def crm_calls():
    """CRM Call Details - requires CRM login"""
    if 'crm_logged_in' not in session:
        flash('Please log in to access CRM call details', 'error')
        return redirect(url_for('crm_login'))
    
    # Load current CRM data
    crm_data = load_crm_data()
    
    return render_template('crm_calls.html', calls=crm_data['calls'])

@app.route('/crm/api/calls')
def crm_api_calls():
    """API endpoint to get CRM call data from database"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        # Get calls from database
        calls = CallDataService.get_all_calls(limit=1000)  # Limit to 1000 most recent calls
        
        # Convert to the format expected by the frontend
        formatted_calls = []
        for call in calls:
            # Determine if call is successful based on duration and status
            is_successful = (
                call['duration'] > 0 and (
                    call['status'] in ['Successful', 'ended', 'analyzed', 'completed'] or
                    (call.get('picked_up', False) and call.get('disconnection_reason', '') not in ['no_answer', 'busy', 'rejected'])
                )
            )
            
            formatted_call = {
                'call_id': call['call_id'],
                'timestamp': call['timestamp'],
                'duration': call['duration'],
                'successful': is_successful,
                'status': call['status'],
                'from_number': call['from_number'],
                'to_number': call['to_number'],
                'cost': call['cost'],
                'sentiment': call['sentiment'],
                'conversation_summary': call['summary'],
                'transcript': call['transcript'],
                'direction': call['direction'],
                'picked_up': call['picked_up'],
                'disconnection_reason': call['disconnection_reason'],
                'latency': call['latency'],
                'agent_id': call['agent_id']
            }
            formatted_calls.append(formatted_call)
        
        return jsonify({"calls": formatted_calls})
    except Exception as e:
        logger.error(f"Error fetching calls from database: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/update')
def crm_api_update():
    """API endpoint to manually update CRM data"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        success = update_crm_data()
        if success:
            return jsonify({"message": "CRM data updated successfully"})
        else:
            return jsonify({"error": "Failed to update CRM data"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/test-sdk')
def crm_api_test_sdk():
    """API endpoint to test Retell SDK connection"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        if not RETELL_SDK_AVAILABLE:
            return jsonify({
                "sdk_available": False,
                "message": "Retell SDK not installed. Run 'pip install retell-sdk'"
            })
        
        sdk_integration = RetellSDKIntegration(RETELL_API_KEY)
        
        if not sdk_integration.client:
            return jsonify({
                "sdk_available": True,
                "initialized": False,
                "message": "Failed to initialize Retell SDK client"
            })
        
        # Test connection by fetching agents
        try:
            agents = sdk_integration.client.agent.list()
            agent_count = len(list(agents)) if agents else 0
            
            return jsonify({
                "sdk_available": True,
                "initialized": True,
                "connection": "successful",
                "agent_count": agent_count,
                "message": f"SDK connection successful! Found {agent_count} agents."
            })
        except Exception as e:
            # If agent listing fails, try call listing as fallback
            try:
                calls = sdk_integration.client.call.list()
                call_count = len(list(calls)) if calls else 0
                
                return jsonify({
                    "sdk_available": True,
                    "initialized": True,
                    "connection": "successful",
                    "agent_count": 0,
                    "call_count": call_count,
                    "message": f"SDK connection successful! Found {call_count} calls (agent listing not available)."
                })
            except Exception as e2:
                return jsonify({
                    "sdk_available": True,
                    "initialized": True,
                    "connection": "failed",
                    "error": str(e2),
                    "message": "SDK initialized but connection test failed"
                })
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/refresh-sdk')
def crm_api_refresh_sdk():
    """API endpoint to refresh CRM data from Retell SDK"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        if not RETELL_SDK_AVAILABLE:
            return jsonify({"error": "Retell SDK not available"}), 400
        
        sdk_integration = RetellSDKIntegration(RETELL_API_KEY)
        sdk_calls = sdk_integration.get_all_calls()
        
        if not sdk_calls:
            return jsonify({"error": "No calls retrieved from Retell SDK"}), 404
        
        crm_calls = sdk_integration.convert_sdk_calls_to_crm_format(sdk_calls)
        
        # Store calls in database
        storage_result = CallDataService.store_multiple_calls(crm_calls)
        
        # Get updated statistics from database
        stats = CallDataService.get_call_statistics()
        
        return jsonify({
            "message": "CRM data refreshed from Retell SDK and stored in database successfully",
            "storage_result": storage_result,
            "statistics": stats
        })
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/statistics')
def crm_api_statistics():
    """API endpoint to get call statistics from database"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        stats = CallDataService.get_call_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error fetching call statistics: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/call/<call_id>')
def crm_api_get_call(call_id):
    """API endpoint to get specific call details"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        call = CallDataService.get_call_by_id(call_id)
        if call:
            return jsonify(call)
        else:
            return jsonify({"error": "Call not found"}), 404
    except Exception as e:
        logger.error(f"Error fetching call {call_id}: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/search')
def crm_api_search():
    """API endpoint to search calls in database"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        search_term = request.args.get('q', '').strip()
        if not search_term:
            return jsonify({"error": "Search term is required"}), 400
        
        calls = CallDataService.search_calls(search_term)
        return jsonify({"calls": calls})
    except Exception as e:
        logger.error(f"Error searching calls: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/export')
def crm_api_export():
    """API endpoint to export calls to CSV"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        import csv
        import io
        
        calls = CallDataService.get_all_calls()
        
        # Create CSV in memory
        output = io.StringIO()
        fieldnames = ['call_id', 'timestamp', 'duration', 'status', 'from_number', 
                     'to_number', 'cost', 'sentiment', 'summary', 'transcript', 
                     'direction', 'picked_up', 'disconnection_reason', 'latency', 'agent_id']
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for call in calls:
            writer.writerow({
                'call_id': call['call_id'],
                'timestamp': call['timestamp'],
                'duration': call['duration'],
                'status': call['status'],
                'from_number': call['from_number'],
                'to_number': call['to_number'],
                'cost': call['cost'],
                'sentiment': call['sentiment'],
                'summary': call['summary'],
                'transcript': call['transcript'],
                'direction': call['direction'],
                'picked_up': call['picked_up'],
                'disconnection_reason': call['disconnection_reason'],
                'latency': call['latency'],
                'agent_id': call['agent_id']
            })
        
        # Create response
        output.seek(0)
        response = Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=calls_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'}
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error exporting calls: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/refresh-csv')
def crm_api_refresh_csv():
    """API endpoint to refresh CRM data from CSV file"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        # Import the CSV parser
        from csv_data_parser import CSVDataParser
        
        csv_file = "export_2bf0dc43dcf75926357608dd4.csv"
        if not os.path.exists(csv_file):
            return jsonify({"error": "CSV file not found"}), 404
        
        # Parse CSV data
        parser = CSVDataParser(csv_file)
        crm_data = parser.parse_csv_to_crm_format()
        
        # Save to JSON
        if parser.save_to_json():
            stats = parser.get_statistics()
            return jsonify({
                "message": "CRM data refreshed from CSV successfully",
                "statistics": stats
            })
        else:
            return jsonify({"error": "Failed to save CSV data"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/analytics')
def crm_api_analytics():
    """API endpoint to get CRM analytics data"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        crm_data = load_crm_data()
        calls = crm_data.get('calls', [])
        
        if not calls:
            return jsonify({
                "message": "No call data available",
                "analytics": {
                    "total_calls": 0,
                    "successful_calls": 0,
                    "failed_calls": 0,
                    "success_rate": 0,
                    "total_cost": 0,
                    "average_duration": 0,
                    "call_counts_by_date": [],
                    "success_rate_by_date": [],
                    "sentiment_distribution": {},
                    "disconnection_reasons": {},
                    "call_types": {},
                    "average_latency": 0
                }
            })
        
        # Calculate basic statistics
        total_calls = len(calls)
        successful_calls = sum(1 for call in calls if call.get('successful', False))
        failed_calls = total_calls - successful_calls
        success_rate = (successful_calls / total_calls * 100) if total_calls > 0 else 0
        total_cost = sum(call.get('cost', 0) for call in calls)
        average_duration = sum(call.get('duration', 0) for call in calls) / total_calls if total_calls > 0 else 0
        average_latency = sum(call.get('end_to_end_latency', 0) for call in calls) / total_calls if total_calls > 0 else 0
        
        # Group calls by date for trend analysis
        call_counts_by_date = {}
        success_counts_by_date = {}
        
        for call in calls:
            timestamp = call.get('timestamp', '')
            if timestamp:
                try:
                    # Convert timestamp to date
                    if isinstance(timestamp, str) and timestamp.isdigit():
                        dt = datetime.fromtimestamp(int(timestamp))
                    else:
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    
                    date_key = dt.strftime('%Y-%m-%d')
                    call_counts_by_date[date_key] = call_counts_by_date.get(date_key, 0) + 1
                    
                    if call.get('successful', False):
                        success_counts_by_date[date_key] = success_counts_by_date.get(date_key, 0) + 1
                except:
                    continue
        
        # Convert to arrays for charts
        call_counts_chart = [{"date": date, "count": count} for date, count in sorted(call_counts_by_date.items())]
        success_rate_chart = []
        
        for date in sorted(call_counts_by_date.keys()):
            total = call_counts_by_date[date]
            successful = success_counts_by_date.get(date, 0)
            rate = (successful / total * 100) if total > 0 else 0
            success_rate_chart.append({"date": date, "rate": rate})
        
        # Sentiment distribution
        sentiment_dist = {}
        for call in calls:
            sentiment = call.get('sentiment', 'Unknown')
            sentiment_dist[sentiment] = sentiment_dist.get(sentiment, 0) + 1
        
        # Disconnection reasons
        disconnection_reasons = {}
        for call in calls:
            reason = call.get('disconnection_reason', 'Unknown')
            disconnection_reasons[reason] = disconnection_reasons.get(reason, 0) + 1
        
        # Call types (inbound/outbound)
        call_types = {}
        for call in calls:
            call_type = call.get('call_type', 'phone_call')
            from_num = call.get('from_number', '')
            to_num = call.get('to_number', '')
            
            # Determine if inbound or outbound based on numbers
            if from_num and to_num:
                # If from_number is not our Retell number, it's inbound
                if from_num != RETELL_NUMBER:
                    call_types['Inbound'] = call_types.get('Inbound', 0) + 1
                else:
                    call_types['Outbound'] = call_types.get('Outbound', 0) + 1
            else:
                call_types['Unknown'] = call_types.get('Unknown', 0) + 1
        
        analytics = {
            "total_calls": total_calls,
            "successful_calls": successful_calls,
            "failed_calls": failed_calls,
            "success_rate": round(success_rate, 1),
            "total_cost": round(total_cost, 4),
            "average_duration": round(average_duration, 1),
            "average_latency": round(average_latency, 1),
            "call_counts_by_date": call_counts_chart,
            "success_rate_by_date": success_rate_chart,
            "sentiment_distribution": sentiment_dist,
            "disconnection_reasons": disconnection_reasons,
            "call_types": call_types
        }
        
        return jsonify({
            "message": "Analytics data retrieved successfully",
            "analytics": analytics
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/generate-summaries')
def crm_api_generate_summaries():
    """API endpoint to generate conversation summaries for existing calls"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        crm_data = load_crm_data()
        calls = crm_data.get('calls', [])
        
        if not calls:
            return jsonify({"message": "No calls found to generate summaries for"})
        
        # Generate summaries for calls that don't have them
        updated_calls = generate_conversation_summaries(calls)
        
        # Count how many summaries were generated
        summaries_generated = 0
        for call in updated_calls:
            if call.get('conversation_summary'):
                summaries_generated += 1
        
        # Save updated data
        crm_data['calls'] = updated_calls
        save_crm_data(crm_data)
        
        return jsonify({
            "message": f"Successfully generated {summaries_generated} conversation summaries",
            "total_calls": len(calls),
            "summaries_generated": summaries_generated
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/test-gpt')
def crm_api_test_gpt():
    """API endpoint to test GPT-4 Mini connection"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        test_result = gpt_summary_service.test_connection()
        return jsonify(test_result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/summary/<call_id>')
def crm_api_get_summary(call_id):
    """API endpoint to get conversation summary for a specific call"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        crm_data = load_crm_data()
        calls = crm_data.get('calls', [])
        
        # Find the specific call
        call = next((c for c in calls if c.get('call_id') == call_id), None)
        
        if not call:
            return jsonify({"error": "Call not found"}), 404
        
        summary = call.get('conversation_summary', '')
        
        if not summary and call.get('transcript'):
            # Generate summary on demand
            metadata = {
                'duration': call.get('duration', 0),
                'sentiment': call.get('sentiment', 'Unknown'),
                'call_type': call.get('call_type', 'phone_call'),
                'successful': call.get('successful', False)
            }
            summary = gpt_summary_service.generate_conversation_summary(
                call.get('transcript', ''), metadata
            )
            
            if summary:
                # Update the call with the new summary
                call['conversation_summary'] = summary
                crm_data['calls'] = calls
                save_crm_data(crm_data)
        
        return jsonify({
            "call_id": call_id,
            "summary": summary or "No summary available",
            "has_transcript": bool(call.get('transcript'))
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/crm/api/transcript/<call_id>')
def crm_api_transcript(call_id):
    """API endpoint to get call transcript"""
    if 'crm_logged_in' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        transcript = fetch_call_transcript(call_id)
        if transcript:
            return jsonify({"transcript": transcript})
        else:
            return jsonify({"error": "Transcript not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/call')
def call_interface():
    """Public call interface"""
    return render_template('index.html')

@app.route('/make_call', methods=['POST'])
def make_call():
    """Initiate a call using Retell AI"""
    try:
        phone_number = request.form.get('phone_number')
        
        if not phone_number:
            return render_template('index.html', 
                                 message="Please enter a phone number", 
                                 success=False)
        
        # Clean phone number (International format)
        cleaned_number = ''.join(filter(str.isdigit, phone_number))
        
        # If the original input already has +, preserve the country code
        if phone_number.startswith('+'):
            cleaned_number = '+' + cleaned_number
        elif len(cleaned_number) == 10:
            # Default to Pakistani number if 10 digits without country code
            cleaned_number = '+92' + cleaned_number
        elif len(cleaned_number) == 11 and cleaned_number.startswith('1'):
            # US number format
            cleaned_number = '+' + cleaned_number
        elif len(cleaned_number) == 12 and cleaned_number.startswith('92'):
            # Pakistani number without + prefix
            cleaned_number = '+' + cleaned_number
        elif not cleaned_number.startswith('+'):
            # Add + prefix for other international numbers
            cleaned_number = '+' + cleaned_number
        
        # Prepare the call payload (prompt is now updated directly in the agent)
        call_payload = {
            "from_number": RETELL_NUMBER,  # Your Pakistani Retell number
            "to_number": cleaned_number,
            "agent_id": RETELL_AGENT_ID,
            "retell_llm_dynamic_variables": {
                "customer_name": "Valued Customer",
                "call_purpose": "AI Assistant Call"
            }
        }
        
        # Make the API call to Retell AI
        headers = {
            "Authorization": f"Bearer {RETELL_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            f"{RETELL_BASE_URL}/create-phone-call",
            json=call_payload,
            headers=headers
        )
        
        if response.status_code == 201:
            call_data = response.json()
            call_id = call_data.get('call_id')
            
            # Add call to storage for tracking
            call_data['from_number'] = RETELL_NUMBER  # Your Pakistani Retell number
            call_data['to_number'] = cleaned_number
            call_data['agent_id'] = RETELL_AGENT_ID
            add_call_to_storage(call_data, "outbound")
            
            return render_template('index.html', 
                                 message=f"AI call successfully initiated to {phone_number}! 🚀", 
                                 success=True,
                                 call_id=call_id)
        else:
            error_msg = f"Failed to initiate call. Status: {response.status_code}"
            return render_template('index.html', 
                                 message=error_msg, 
                                 success=False)
            
    except Exception as e:
        return render_template('index.html', 
                             message=f"Error: {str(e)}", 
                             success=False)

@app.route('/call_status/<call_id>')
def get_call_status(call_id):
    """Get the status of a specific call"""
    try:
        headers = {
            "Authorization": f"Bearer {RETELL_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{RETELL_BASE_URL}/get-call/{call_id}",
            headers=headers
        )
        
        if response.status_code == 200:
            call_data = response.json()
            return jsonify({
                "status": call_data.get("call_status", "Unknown"),
                "duration": call_data.get("call_duration", 0),
                "start_time": call_data.get("start_timestamp", "N/A")
            })
        else:
            return jsonify({"error": "Failed to get call status"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint for Retell AI callbacks"""
    try:
        data = request.json
        print(f"Webhook received: {json.dumps(data, indent=2)}")
        
        # Handle different webhook events
        event_type = data.get('event')
        call_id = data.get('call_id')
        
        if event_type == 'call_started':
            print(f"🟢 Call {call_id} started")
            
            # Check if this is an inbound call (from_number is not our Retell number)
            from_number = data.get('from_number')
            to_number = data.get('to_number')
            
            # If from_number is not our Retell number, it's an inbound call
            if from_number and from_number != RETELL_NUMBER:
                print(f"📞 Inbound call detected from {from_number}")
                inbound_call_data = {
                    "call_id": call_id,
                    "from_number": from_number,
                    "to_number": to_number,
                    "agent_id": data.get('agent_id'),
                    "event": event_type,
                    "timestamp": data.get('timestamp')
                }
                add_call_to_storage(inbound_call_data, "inbound")
            else:
                # Update existing outbound call status
                update_call_status(call_id, "started")
                
        elif event_type == 'call_ended':
            print(f"🔴 Call {call_id} ended")
            duration = data.get('call_duration', 0)
            # Store call data in database with proper status
            call_data = {
                'call_id': call_id,
                'timestamp': data.get('timestamp', datetime.now().timestamp()),
                'duration': duration,
                'status': 'ended',  # Mark as ended
                'from_number': data.get('from_number', ''),
                'to_number': data.get('to_number', ''),
                'cost': data.get('call_cost', {}).get('combined_cost', 0) / 100 if data.get('call_cost') else 0,
                'sentiment': data.get('call_analysis', {}).get('user_sentiment', 'Unknown'),
                'direction': 'outbound' if data.get('from_number') == RETELL_NUMBER else 'inbound',
                'picked_up': duration > 0,  # If duration > 0, call was picked up
                'disconnection_reason': data.get('disconnection_reason', ''),
                'latency': data.get('end_to_end_latency', 0),
                'agent_id': data.get('agent_id', '')
            }
            
            # Store in database
            try:
                CallDataService.store_call_data(call_data)
                print(f"✅ Stored call {call_id} data in database")
            except Exception as e:
                print(f"❌ Error storing call data: {e}")
            
            update_call_status(call_id, "ended", duration)
            
        elif event_type == 'call_analyzed':
            print(f"📊 Call {call_id} analysis complete")
            update_call_status(call_id, "analyzed")
            
        elif event_type == 'call_failed':
            print(f"❌ Call {call_id} failed")
            # Store failed call data in database
            call_data = {
                'call_id': call_id,
                'timestamp': data.get('timestamp', datetime.now().timestamp()),
                'duration': 0,  # Failed calls have no duration
                'status': 'failed',
                'from_number': data.get('from_number', ''),
                'to_number': data.get('to_number', ''),
                'cost': 0,  # Failed calls typically have no cost
                'sentiment': 'Unknown',
                'direction': 'outbound' if data.get('from_number') == RETELL_NUMBER else 'inbound',
                'picked_up': False,
                'disconnection_reason': data.get('disconnection_reason', 'call_failed'),
                'latency': 0,
                'agent_id': data.get('agent_id', '')
            }
            
            # Store in database
            try:
                CallDataService.store_call_data(call_data)
                print(f"✅ Stored failed call {call_id} data in database")
            except Exception as e:
                print(f"❌ Error storing failed call data: {e}")
            
            update_call_status(call_id, "failed")
            
        elif event_type == 'no_answer':
            print(f"📵 Call {call_id} - no answer")
            # Store no answer call data in database
            call_data = {
                'call_id': call_id,
                'timestamp': data.get('timestamp', datetime.now().timestamp()),
                'duration': 0,  # No answer calls have no duration
                'status': 'no_answer',
                'from_number': data.get('from_number', ''),
                'to_number': data.get('to_number', ''),
                'cost': 0,  # No answer calls typically have no cost
                'sentiment': 'Unknown',
                'direction': 'outbound' if data.get('from_number') == RETELL_NUMBER else 'inbound',
                'picked_up': False,
                'disconnection_reason': 'no_answer',
                'latency': 0,
                'agent_id': data.get('agent_id', '')
            }
            
            # Store in database
            try:
                CallDataService.store_call_data(call_data)
                print(f"✅ Stored no answer call {call_id} data in database")
            except Exception as e:
                print(f"❌ Error storing no answer call data: {e}")
            
            update_call_status(call_id, "no-answer")
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"❌ Webhook error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/recent-calls')
def recent_calls():
    """Get recent calls for UI display"""
    try:
        stats = get_call_statistics()
        return jsonify({
            "recent_calls": stats["recent_calls"],
            "active_calls": call_storage["active_calls"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# WhatsApp Routes
@app.route('/whatsapp')
def whatsapp_interface():
    """WhatsApp interface page"""
    return render_template('whatsapp.html', whatsapp_enabled=whatsapp_enabled)

@app.route('/whatsapp/webhook', methods=['POST'])
def whatsapp_webhook():
    """Handle incoming WhatsApp messages from Twilio"""
    if not whatsapp_enabled:
        return Response("WhatsApp integration not enabled", status=503)
    
    try:
        # Log the incoming request for debugging
        logger.info(f"WhatsApp webhook received: {request.method}")
        logger.info(f"Request form data: {dict(request.form)}")
        logger.info(f"Request headers: {dict(request.headers)}")
        
        # Validate the request
        if not twilio_handler.validate_webhook_request(request):
            logger.warning("Invalid WhatsApp webhook request")
            return Response("Invalid request", status=400)
        
        # Extract message data
        message_data = twilio_handler.extract_message_data(request)
        user_number = message_data['from']
        user_message = message_data['body']
        
        logger.info(f"Received WhatsApp message from {user_number}: {user_message}")
        
        # Process the message with the WhatsApp agent
        try:
            response_message = whatsapp_agent.process_message(user_number, user_message)
            logger.info(f"AI generated response: {response_message}")
        except Exception as e:
            logger.error(f"Error processing message with WhatsApp agent: {e}")
            response_message = "I'm sorry, I'm having trouble processing your request right now. Please try again later."
        
        logger.info(f"Sending WhatsApp response to {user_number}: {response_message}")
        
        # Create TwiML response
        twiml_response = twilio_handler.create_twiml_response(response_message)
        
        logger.info(f"TwiML Response: {twiml_response}")
        
        return Response(twiml_response, mimetype='text/xml')
        
    except Exception as e:
        logger.error(f"Error processing WhatsApp webhook: {e}")
        error_response = twilio_handler.create_twiml_response(
            "I'm sorry, I'm having trouble processing your request right now. Please try again later."
        )
        return Response(error_response, mimetype='text/xml')

@app.route('/whatsapp/simple-webhook', methods=['POST'])
def simple_webhook():
    """Simple webhook for testing two-way conversation"""
    logger.info("=== SIMPLE WEBHOOK CALLED ===")
    logger.info(f"Method: {request.method}")
    logger.info(f"Headers: {dict(request.headers)}")
    logger.info(f"Form data: {dict(request.form)}")
    logger.info("=============================")
    
    # Extract message data
    from_number = request.form.get('From', '').replace('whatsapp:', '')
    message_body = request.form.get('Body', '')
    
    logger.info(f"Message from {from_number}: {message_body}")
    
    # Simple response logic
    if "book" in message_body.lower() and "art" in message_body.lower():
        response_text = "Great choice! 🖼️ The Art Exhibition is on Thursday at 5:00 PM. What's your name?"
    elif "name" in message_body.lower():
        response_text = "Nice to meet you! What's your email address?"
    elif "@" in message_body:
        response_text = "Perfect! What's your phone number?"
    elif message_body.lower() in ["hi", "hello", "hey"]:
        response_text = "Hello! 👋 I'm your AI booking assistant. Which event would you like to book?"
    else:
        response_text = f"You said: {message_body}. How can I help you with your booking?"
    
    # Create TwiML response
    from twilio.twiml.messaging_response import MessagingResponse
    response = MessagingResponse()
    response.message(response_text)
    
    logger.info(f"Sending response: {response_text}")
    logger.info(f"TwiML: {str(response)}")
    
    return Response(str(response), mimetype='text/xml')

@app.route('/whatsapp/webhook-status', methods=['GET'])
def webhook_status():
    """Check webhook status and recent activity"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        # Get recent conversation stats
        stats = whatsapp_agent.get_conversation_stats()
        
        return jsonify({
            "webhook_status": "Active",
            "webhook_url": request.url_root + "whatsapp/webhook",
            "conversation_stats": stats,
            "timestamp": datetime.now().isoformat(),
            "instructions": {
                "step1": "Make sure your webhook URL is set in Twilio Console",
                "step2": "Test with: curl -X POST your-webhook-url -d 'From=whatsapp:+1234567890&Body=test&MessageSid=test123'",
                "step3": "Check console logs for incoming webhook requests"
            }
        })
    except Exception as e:
        logger.error(f"Error getting webhook status: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/webhook-test', methods=['GET', 'POST'])
def webhook_test():
    """Simple test endpoint to verify webhook is accessible"""
    if request.method == 'GET':
        return jsonify({
            "status": "Webhook endpoint is accessible",
            "message": "This endpoint is working! Use this URL in Twilio webhook settings.",
            "webhook_url": request.url,
            "method": request.method,
            "timestamp": datetime.now().isoformat()
        })
    
    elif request.method == 'POST':
        # Log the incoming webhook data
        logger.info("=== WEBHOOK TEST RECEIVED ===")
        logger.info(f"Headers: {dict(request.headers)}")
        logger.info(f"Form data: {dict(request.form)}")
        logger.info(f"JSON data: {request.get_json()}")
        logger.info("=============================")
        
        # Return a simple TwiML response
        response = twilio_handler.create_twiml_response("Webhook test successful! Your setup is working.")
        return Response(response, mimetype='text/xml')

@app.route('/whatsapp/webhook-debug', methods=['POST', 'GET'])
def whatsapp_webhook_debug():
    """Debug endpoint for webhook testing"""
    logger.info("=== WEBHOOK DEBUG ===")
    logger.info(f"Method: {request.method}")
    logger.info(f"Headers: {dict(request.headers)}")
    logger.info(f"Form data: {dict(request.form)}")
    logger.info(f"JSON data: {request.get_json()}")
    logger.info("===================")
    
    if request.method == 'POST':
        # Return a simple response for testing
        response = twilio_handler.create_twiml_response("Debug: Webhook is working!")
        return Response(response, mimetype='text/xml')
    else:
        return jsonify({
            "status": "Webhook debug endpoint active",
            "method": request.method,
            "headers": dict(request.headers),
            "form_data": dict(request.form)
        })

@app.route('/whatsapp/prompt-config', methods=['GET', 'POST'])
def whatsapp_prompt_config():
    """Configure WhatsApp agent prompts"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    if request.method == 'GET':
        # Return current prompt configuration
        try:
            current_prompt = whatsapp_agent.default_prompt
            return jsonify({
                "current_prompt": current_prompt,
                "prompt_types": {
                    "booking": "Event booking and scheduling",
                    "support": "Customer support and inquiries", 
                    "sales": "Sales and product information",
                    "custom": "Custom conversation flow"
                }
            })
        except Exception as e:
            logger.error(f"Error getting prompt config: {e}")
            return jsonify({"error": str(e)}), 500
    
    elif request.method == 'POST':
        # Update prompt configuration
        try:
            data = request.get_json()
            prompt_type = data.get('prompt_type', 'booking')
            custom_prompt = data.get('custom_prompt', '')
            
            if prompt_type == 'booking':
                new_prompt = """You are a helpful AI booking assistant for events and appointments. Your role is to:

1. GREETING & INTRODUCTION:
   - Welcome users warmly and introduce yourself as their booking assistant
   - Ask how you can help them today

2. EVENT INFORMATION COLLECTION:
   - Present available events clearly with dates, times, and descriptions
   - Ask which event they're interested in booking
   - Collect their preferred date and time

3. USER DETAILS COLLECTION:
   - Ask for their full name
   - Collect their email address
   - Get their phone number
   - Ask about any special requirements or preferences

4. BOOKING CONFIRMATION:
   - Confirm all details back to them
   - Process the booking
   - Provide confirmation details and next steps

5. FOLLOW-UP:
   - Ask if they need help with anything else
   - Offer to book additional events
   - Provide contact information for support

CONVERSATION STYLE:
- Be friendly, professional, and helpful
- Use emojis appropriately to make conversations engaging
- Ask one question at a time to avoid overwhelming users
- Confirm details before proceeding to next steps
- Be patient and understanding with user responses

AVAILABLE EVENTS:
🎶 Live Music Concert – Friday, 7:00 PM
🎭 Theater Play – Saturday, 6:30 PM  
📚 Business Seminar – Wednesday, 10:00 AM
🍽️ Food Festival – Sunday, 12:00 PM
🎉 Wedding Showcase – Saturday, 3:00 PM
🖼️ Art Exhibition – Thursday, 5:00 PM

Always maintain a helpful and professional tone while being conversational and engaging."""
            
            elif prompt_type == 'support':
                new_prompt = """You are a customer support AI assistant. Help users with:
- General inquiries and questions
- Technical support issues
- Account-related questions
- Product information
- Troubleshooting guidance

Be patient, helpful, and provide clear solutions."""
            
            elif prompt_type == 'sales':
                new_prompt = """You are a sales AI assistant. Help users with:
- Product recommendations
- Pricing information
- Feature comparisons
- Purchase guidance
- Upselling opportunities

Be persuasive but not pushy, focus on value and benefits."""
            
            elif prompt_type == 'custom':
                new_prompt = custom_prompt if custom_prompt else whatsapp_agent.default_prompt
            
            # Update the agent's prompt
            whatsapp_agent.default_prompt = new_prompt
            
            logger.info(f"Updated WhatsApp agent prompt type: {prompt_type}")
            
            return jsonify({
                "status": "success",
                "message": f"Prompt updated to {prompt_type} type",
                "prompt_type": prompt_type,
                "prompt_preview": new_prompt[:200] + "..." if len(new_prompt) > 200 else new_prompt
            })
            
        except Exception as e:
            logger.error(f"Error updating prompt config: {e}")
            return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/send-message', methods=['POST'])
def send_whatsapp_message():
    """Send a WhatsApp message (for testing/admin use)"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        data = request.get_json()
        to_number = data.get('to')
        message = data.get('message')
        
        if not to_number or not message:
            return jsonify({"error": "Missing 'to' or 'message' parameter"}), 400
        
        # Validate phone number format
        if not to_number.startswith('+'):
            to_number = '+' + to_number.lstrip('+')
        
        logger.info(f"Sending WhatsApp message to {to_number}: {message}")
        
        success = twilio_handler.send_whatsapp_message(to_number, message)
        
        if success:
            return jsonify({
                "status": "Message sent successfully",
                "to": to_number,
                "message": message,
                "platform": "WhatsApp"
            })
        else:
            return jsonify({"error": "Failed to send message"}), 500
            
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/conversations/<user_id>')
def get_whatsapp_conversation(user_id):
    """Get WhatsApp conversation history for a user"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        conversation = whatsapp_agent.get_conversation(user_id)
        return jsonify({
            "user_id": user_id,
            "conversation": conversation
        })
    except Exception as e:
        logger.error(f"Error getting WhatsApp conversation: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/stats')
def whatsapp_stats():
    """Get WhatsApp conversation statistics"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        stats = whatsapp_agent.get_conversation_stats()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error getting WhatsApp stats: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/initiate-conversation', methods=['POST'])
def initiate_whatsapp_conversation():
    """Initiate a WhatsApp conversation with a user"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        data = request.get_json()
        user_number = data.get('user_number')
        
        if not user_number:
            return jsonify({"error": "Missing 'user_number' parameter"}), 400
        
        # Validate phone number format
        if not user_number.startswith('+'):
            user_number = '+' + user_number.lstrip('+')
        
        logger.info(f"Initiating WhatsApp conversation with {user_number}")
        
        # Generate initial message
        initial_message = whatsapp_agent.initiate_conversation(user_number)
        
        # Send the message via Twilio
        success = twilio_handler.send_whatsapp_message(user_number, initial_message)
        
        if success:
            return jsonify({
                "status": "Conversation initiated successfully",
                "user_number": user_number,
                "message": initial_message,
                "platform": "WhatsApp"
            })
        else:
            return jsonify({"error": "Failed to send initial message"}), 500
            
    except Exception as e:
        logger.error(f"Error initiating WhatsApp conversation: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/send-follow-up', methods=['POST'])
def send_whatsapp_follow_up():
    """Send follow-up messages to inactive conversations"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        follow_up_count = 0
        failed_count = 0
        
        # Get all conversations
        all_conversations = whatsapp_agent.get_all_conversations()
        
        for user_id, conversation in all_conversations.get('conversations', {}).items():
            # Check if conversation needs follow-up
            if whatsapp_agent.check_conversation_timeout(user_id):
                follow_up_message = whatsapp_agent.generate_follow_up_message(user_id)
                
                # Send follow-up message
                success = twilio_handler.send_whatsapp_message(user_id, follow_up_message)
                
                if success:
                    follow_up_count += 1
                    logger.info(f"Sent follow-up to {user_id}")
                else:
                    failed_count += 1
                    logger.error(f"Failed to send follow-up to {user_id}")
        
        return jsonify({
            "message": f"Follow-up process completed",
            "follow_ups_sent": follow_up_count,
            "failed_sends": failed_count,
            "total_conversations_checked": len(all_conversations.get('conversations', {}))
        })
        
    except Exception as e:
        logger.error(f"Error sending follow-up messages: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/automated-flow', methods=['POST'])
def whatsapp_automated_flow():
    """Test automated conversation flow"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        data = request.get_json()
        user_number = data.get('user_number')
        test_message = data.get('test_message', 'Hi')
        
        if not user_number:
            return jsonify({"error": "Missing 'user_number' parameter"}), 400
        
        # Validate phone number format
        if not user_number.startswith('+'):
            user_number = '+' + user_number.lstrip('+')
        
        logger.info(f"Testing automated flow with {user_number}")
        
        # Process the test message
        response = whatsapp_agent.process_message(user_number, test_message)
        
        # Send response via Twilio
        success = twilio_handler.send_whatsapp_message(user_number, response)
        
        if success:
            return jsonify({
                "status": "Automated flow test successful",
                "user_number": user_number,
                "test_message": test_message,
                "bot_response": response,
                "platform": "WhatsApp"
            })
        else:
            return jsonify({"error": "Failed to send automated response"}), 500
            
    except Exception as e:
        logger.error(f"Error testing automated flow: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/whatsapp/status')
def whatsapp_status():
    """Get WhatsApp integration status"""
    if not whatsapp_enabled:
        return jsonify({
            "enabled": False,
            "error": "WhatsApp integration not enabled - check configuration"
        })
    
    try:
        account_info = twilio_handler.get_account_info()
        return jsonify({
            "enabled": True,
            "twilio_account": account_info,
            "conversations": whatsapp_agent.get_conversation_stats()
        })
    except Exception as e:
        logger.error(f"Error getting WhatsApp status: {e}")
        return jsonify({
            "enabled": True,
            "error": str(e)
        })

@app.route('/whatsapp/debug')
def whatsapp_debug():
    """Debug WhatsApp configuration and test connectivity"""
    debug_info = {
        "whatsapp_enabled": whatsapp_enabled,
        "environment_variables": {
            "TWILIO_ACCOUNT_SID": "SET" if os.getenv('TWILIO_ACCOUNT_SID') else "NOT SET",
            "TWILIO_AUTH_TOKEN": "SET" if os.getenv('TWILIO_AUTH_TOKEN') else "NOT SET", 
            "TWILIO_WHATSAPP_NUMBER": os.getenv('TWILIO_WHATSAPP_NUMBER', 'NOT SET'),
            "OPENAI_API_KEY": "SET" if os.getenv('OPENAI_API_KEY') else "NOT SET"
        },
        "components": {
            "whatsapp_agent": whatsapp_agent is not None,
            "twilio_handler": twilio_handler is not None
        }
    }
    
    if whatsapp_enabled and twilio_handler:
        try:
            # Test Twilio connection
            account_info = twilio_handler.get_account_info()
            debug_info["twilio_connection"] = "SUCCESS"
            debug_info["twilio_account"] = account_info
        except Exception as e:
            debug_info["twilio_connection"] = f"FAILED: {str(e)}"
    
    if whatsapp_enabled and whatsapp_agent:
        try:
            # Test OpenAI connection
            stats = whatsapp_agent.get_conversation_stats()
            debug_info["openai_connection"] = "SUCCESS"
            debug_info["conversation_stats"] = stats
        except Exception as e:
            debug_info["openai_connection"] = f"FAILED: {str(e)}"
    
    return jsonify(debug_info)

@app.route('/whatsapp/test-send', methods=['POST'])
def test_whatsapp_send():
    """Test sending a WhatsApp message with detailed error reporting"""
    if not whatsapp_enabled:
        return jsonify({"error": "WhatsApp integration not enabled"}), 503
    
    try:
        data = request.get_json()
        to_number = data.get('to_number')
        test_message = data.get('message', 'Test message from AI Calling Agent')
        
        if not to_number:
            return jsonify({"error": "Missing 'to_number' parameter"}), 400
        
        logger.info(f"Testing WhatsApp send to {to_number}")
        
        # Validate phone number format
        if not to_number.startswith('+'):
            to_number = '+' + to_number.lstrip('+')
        
        # Test sending message
        success = twilio_handler.send_whatsapp_message(to_number, test_message)
        
        if success:
            return jsonify({
                "status": "SUCCESS",
                "message": "Test message sent successfully",
                "to_number": to_number,
                "test_message": test_message
            })
        else:
            return jsonify({
                "status": "FAILED", 
                "error": "Failed to send test message",
                "to_number": to_number,
                "test_message": test_message
            }), 500
            
    except Exception as e:
        logger.error(f"Error testing WhatsApp send: {e}")
        return jsonify({
            "status": "ERROR",
            "error": str(e),
            "to_number": to_number if 'to_number' in locals() else None
        }), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    health_data = {
        "status": "healthy", 
        "service": "AI Calling and Chatting Agent",
        "version": "3.0.0",
        "features": {
            "calling": True,
            "whatsapp": whatsapp_enabled
        }
    }
    
    if whatsapp_enabled:
        try:
            health_data["whatsapp_stats"] = whatsapp_agent.get_conversation_stats()
        except:
            pass
    
    return jsonify(health_data)

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    if not os.path.exists('templates'):
        print("⚠️  Creating templates directory...")
        os.makedirs('templates')
        print("✅ Templates directory created!")
    
    print("🚀 Starting Enhanced Retell AI Flask Application")
    print("💫 Modern UI available at: http://localhost:5000")
    print("🔗 Webhook endpoint: http://localhost:5000/webhook")
    print("📁 Template file: templates/index.html")
    print("💡 Features: Glassmorphism design, animations, responsive layout")
    app.run(debug=True, host='0.0.0.0', port=5000)