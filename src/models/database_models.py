#!/usr/bin/env python3
"""
Database models for AI Calling and Chatting Agent
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

db = SQLAlchemy()

class CallDetail(db.Model):
    """Model for storing call details"""
    __tablename__ = 'call_details'
    
    id = db.Column(db.Integer, primary_key=True)
    call_id = db.Column(db.String(255), unique=True, nullable=False, index=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    duration = db.Column(db.Float, nullable=False, default=0.0)
    status = db.Column(db.String(50), nullable=False, index=True)
    from_number = db.Column(db.String(20), nullable=False)
    to_number = db.Column(db.String(20), nullable=False)
    cost = db.Column(db.Float, nullable=False, default=0.0)
    sentiment = db.Column(db.String(50), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    transcript = db.Column(db.Text, nullable=True)
    direction = db.Column(db.String(20), nullable=True)  # inbound/outbound
    picked_up = db.Column(db.Boolean, default=False)
    disconnection_reason = db.Column(db.String(100), nullable=True)
    latency = db.Column(db.Float, nullable=True)
    agent_id = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<CallDetail {self.call_id}>'
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'call_id': self.call_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'duration': self.duration,
            'status': self.status,
            'from_number': self.from_number,
            'to_number': self.to_number,
            'cost': self.cost,
            'sentiment': self.sentiment,
            'summary': self.summary,
            'transcript': self.transcript,
            'direction': self.direction,
            'picked_up': self.picked_up,
            'disconnection_reason': self.disconnection_reason,
            'latency': self.latency,
            'agent_id': self.agent_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_retell_data(cls, call_data):
        """Create CallDetail from Retell API data"""
        # Parse timestamp
        timestamp = None
        if call_data.get('timestamp'):
            try:
                if isinstance(call_data['timestamp'], (int, float)):
                    # Handle Unix timestamp (seconds)
                    timestamp = datetime.fromtimestamp(call_data['timestamp'])
                elif isinstance(call_data['timestamp'], str):
                    # Try to parse as Unix timestamp first (milliseconds or seconds)
                    try:
                        ts_value = float(call_data['timestamp'])
                        # If timestamp is in milliseconds (13 digits), convert to seconds
                        if ts_value > 1e12:  # Millisecond timestamp
                            timestamp = datetime.fromtimestamp(ts_value / 1000)
                        else:  # Second timestamp
                            timestamp = datetime.fromtimestamp(ts_value)
                    except ValueError:
                        # If not a number, try ISO format
                        timestamp = datetime.fromisoformat(call_data['timestamp'].replace('Z', '+00:00'))
                else:
                    timestamp = datetime.utcnow()
            except (ValueError, TypeError):
                logger.warning(f"Invalid timestamp value: {call_data['timestamp']}, using current time")
                timestamp = datetime.utcnow()
        else:
            timestamp = datetime.utcnow()
        
        # Determine status
        status = 'Unknown'
        if call_data.get('status'):
            status = call_data['status']
        elif call_data.get('successful'):
            status = 'Successful' if call_data['successful'] else 'Failed'
        
        # Extract numbers
        from_number = call_data.get('from_number', 'Unknown')
        to_number = call_data.get('to_number', 'Unknown')
        
        # Extract cost
        cost = 0.0
        if call_data.get('cost'):
            try:
                cost = float(call_data['cost'])
            except (ValueError, TypeError):
                cost = 0.0
        
        # Extract duration
        duration = 0.0
        if call_data.get('duration'):
            try:
                duration = float(call_data['duration'])
            except (ValueError, TypeError):
                logger.warning(f"Invalid duration value: {call_data['duration']}, using 0.0")
                duration = 0.0
        
        return cls(
            call_id=call_data.get('call_id', ''),
            timestamp=timestamp,
            duration=duration,
            status=status,
            from_number=from_number,
            to_number=to_number,
            cost=cost,
            sentiment=call_data.get('sentiment', 'Unknown'),
            summary=call_data.get('conversation_summary', ''),
            transcript=call_data.get('transcript', ''),
            direction=call_data.get('direction', 'unknown'),
            picked_up=call_data.get('picked_up', False),
            disconnection_reason=call_data.get('disconnection_reason', ''),
            latency=call_data.get('latency'),
            agent_id=call_data.get('agent_id', '')
        )

class AdminPromptHistory(db.Model):
    """Model for storing admin prompt history and management"""
    __tablename__ = 'admin_prompt_history'
    
    id = db.Column(db.Integer, primary_key=True)
    prompt_id = db.Column(db.String(255), unique=True, nullable=False, index=True)
    prompt_name = db.Column(db.String(255), nullable=False)
    prompt_content = db.Column(db.Text, nullable=False)
    prompt_type = db.Column(db.String(50), nullable=False)  # 'system', 'user', 'assistant', 'custom'
    category = db.Column(db.String(100), nullable=True)  # 'greeting', 'follow_up', 'closing', etc.
    version = db.Column(db.Integer, default=1)
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.String(100), nullable=False)  # admin username
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_used = db.Column(db.DateTime, nullable=True)
    usage_count = db.Column(db.Integer, default=0)
    description = db.Column(db.Text, nullable=True)
    tags = db.Column(db.String(500), nullable=True)  # comma-separated tags
    
    def __repr__(self):
        return f'<AdminPromptHistory {self.prompt_name} v{self.version}>'
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'prompt_id': self.prompt_id,
            'prompt_name': self.prompt_name,
            'prompt_content': self.prompt_content,
            'prompt_type': self.prompt_type,
            'category': self.category,
            'version': self.version,
            'is_active': self.is_active,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_used': self.last_used.isoformat() if self.last_used else None,
            'usage_count': self.usage_count,
            'description': self.description,
            'tags': self.tags.split(',') if self.tags else []
        }

class AdminActivityLog(db.Model):
    """Model for storing admin activity logs"""
    __tablename__ = 'admin_activity_log'
    
    id = db.Column(db.Integer, primary_key=True)
    admin_username = db.Column(db.String(100), nullable=False, index=True)
    activity_type = db.Column(db.String(50), nullable=False)  # 'login', 'logout', 'prompt_create', 'prompt_update', 'prompt_delete', 'settings_change'
    activity_description = db.Column(db.Text, nullable=False)
    target_resource = db.Column(db.String(255), nullable=True)  # prompt_id, setting_name, etc.
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    success = db.Column(db.Boolean, default=True)
    error_message = db.Column(db.Text, nullable=True)
    
    def __repr__(self):
        return f'<AdminActivityLog {self.admin_username}:{self.activity_type}>'
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'admin_username': self.admin_username,
            'activity_type': self.activity_type,
            'activity_description': self.activity_description,
            'target_resource': self.target_resource,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'success': self.success,
            'error_message': self.error_message
        }

class AdminSettings(db.Model):
    """Model for storing admin panel settings"""
    __tablename__ = 'admin_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(255), unique=True, nullable=False, index=True)
    setting_value = db.Column(db.Text, nullable=False)
    setting_type = db.Column(db.String(50), nullable=False)  # 'string', 'integer', 'float', 'boolean', 'json'
    category = db.Column(db.String(100), nullable=False)  # 'system', 'ai', 'ui', 'security'
    description = db.Column(db.Text, nullable=True)
    is_encrypted = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.String(100), nullable=True)
    
    def __repr__(self):
        return f'<AdminSettings {self.setting_key}>'
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'setting_key': self.setting_key,
            'setting_value': self.setting_value,
            'setting_type': self.setting_type,
            'category': self.category,
            'description': self.description,
            'is_encrypted': self.is_encrypted,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'updated_by': self.updated_by
        }

class CallAnalytics(db.Model):
    """Model for storing call analytics"""
    __tablename__ = 'call_analytics'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, index=True)
    total_calls = db.Column(db.Integer, default=0)
    successful_calls = db.Column(db.Integer, default=0)
    failed_calls = db.Column(db.Integer, default=0)
    total_duration = db.Column(db.Float, default=0.0)
    total_cost = db.Column(db.Float, default=0.0)
    avg_duration = db.Column(db.Float, default=0.0)
    success_rate = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<CallAnalytics {self.date}>'

def init_database(app):
    """Initialize database with Flask app"""
    db.init_app(app)
    
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created successfully")
            
            # Initialize default admin settings if they don't exist
            init_default_admin_settings()
            
        except Exception as e:
            print(f"Error creating database tables: {e}")
            raise

def init_default_admin_settings():
    """Initialize default admin settings"""
    try:
        default_settings = [
            {
                'setting_key': 'admin_session_timeout',
                'setting_value': '3600',  # 1 hour
                'setting_type': 'integer',
                'category': 'security',
                'description': 'Admin session timeout in seconds'
            },
            {
                'setting_key': 'max_prompt_length',
                'setting_value': '10000',
                'setting_type': 'integer',
                'category': 'ai',
                'description': 'Maximum length for prompt content'
            },
            {
                'setting_key': 'enable_prompt_versioning',
                'setting_value': 'true',
                'setting_type': 'boolean',
                'category': 'system',
                'description': 'Enable automatic versioning for prompt updates'
            },
            {
                'setting_key': 'default_prompt_category',
                'setting_value': 'general',
                'setting_type': 'string',
                'category': 'ai',
                'description': 'Default category for new prompts'
            }
        ]
        
        for setting_data in default_settings:
            existing_setting = AdminSettings.query.filter_by(
                setting_key=setting_data['setting_key']
            ).first()
            
            if not existing_setting:
                # Create setting directly without using AdminService to avoid circular import
                setting = AdminSettings(
                    setting_key=setting_data['setting_key'],
                    setting_value=setting_data['setting_value'],
                    setting_type=setting_data['setting_type'],
                    category=setting_data['category'],
                    description=setting_data['description'],
                    created_by='system'
                )
                db.session.add(setting)
                print(f"Initialized default setting: {setting_data['setting_key']}")
        
        db.session.commit()
                
    except Exception as e:
        print(f"Error initializing default admin settings: {e}")
        db.session.rollback()
