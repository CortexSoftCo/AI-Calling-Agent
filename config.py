#!/usr/bin/env python3
"""
Configuration file for AI Calling and Chatting Agent
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the application"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Retell AI Configuration
    RETELL_API_KEY = os.getenv('RETELL_API_KEY', 'key_e44dbce2db3ca103fdc396d82dd2')
    RETELL_AGENT_ID = os.getenv('RETELL_AGENT_ID', 'agent_da7d8bf4a68c35565fd681e196')
    RETELL_BASE_URL = os.getenv('RETELL_BASE_URL', 'https://api.retellai.com/v2')
    RETELL_NUMBER = os.getenv('RETELL_NUMBER', '+18567024541')
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER', '+14155238886')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Admin Configuration
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # Database Configuration
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', '3306'))
    MYSQL_USERNAME = os.getenv('MYSQL_USERNAME', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'ai_calling_agent')
    
    # SQLAlchemy Database URI
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 
        f'sqlite:///instance/ai_calling_agent.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    @staticmethod
    def validate_config():
        """Validate that all required configuration is present"""
        required_vars = {
            'TWILIO_ACCOUNT_SID': Config.TWILIO_ACCOUNT_SID,
            'TWILIO_AUTH_TOKEN': Config.TWILIO_AUTH_TOKEN,
            'OPENAI_API_KEY': Config.OPENAI_API_KEY
        }
        
        missing_vars = [var for var, value in required_vars.items() if not value]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
