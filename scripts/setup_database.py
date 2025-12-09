#!/usr/bin/env python3
"""
Database setup script for AI Calling and Chatting Agent
"""

import os
import sys
from dotenv import load_dotenv
import pymysql
from config import Config

def create_database():
    """Create MySQL database if it doesn't exist"""
    try:
        # Load environment variables
        load_dotenv()
        
        # Get database configuration
        host = Config.MYSQL_HOST
        port = Config.MYSQL_PORT
        username = Config.MYSQL_USERNAME
        password = Config.MYSQL_PASSWORD
        database = Config.MYSQL_DATABASE
        
        print(f"Connecting to MySQL server at {host}:{port}")
        print(f"Username: {username}")
        print(f"Database: {database}")
        
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host=host,
            port=port,
            user=username,
            password=password,
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"Database '{database}' created or already exists")
        
        # Use the database
        cursor.execute(f"USE `{database}`")
        
        # Create tables
        create_tables(cursor)
        
        cursor.close()
        connection.close()
        
        print("Database setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error setting up database: {e}")
        return False

def create_tables(cursor):
    """Create database tables"""
    
    # Create call_details table
    call_details_sql = """
    CREATE TABLE IF NOT EXISTS call_details (
        id INT AUTO_INCREMENT PRIMARY KEY,
        call_id VARCHAR(255) UNIQUE NOT NULL,
        timestamp DATETIME NOT NULL,
        duration FLOAT NOT NULL DEFAULT 0.0,
        status VARCHAR(50) NOT NULL,
        from_number VARCHAR(20) NOT NULL,
        to_number VARCHAR(20) NOT NULL,
        cost FLOAT NOT NULL DEFAULT 0.0,
        sentiment VARCHAR(50),
        summary TEXT,
        transcript TEXT,
        direction VARCHAR(20),
        picked_up BOOLEAN DEFAULT FALSE,
        disconnection_reason VARCHAR(100),
        latency FLOAT,
        agent_id VARCHAR(255),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_call_id (call_id),
        INDEX idx_timestamp (timestamp),
        INDEX idx_status (status)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """
    
    cursor.execute(call_details_sql)
    print("Created call_details table")
    
    # Create call_analytics table
    call_analytics_sql = """
    CREATE TABLE IF NOT EXISTS call_analytics (
        id INT AUTO_INCREMENT PRIMARY KEY,
        date DATE NOT NULL,
        total_calls INT DEFAULT 0,
        successful_calls INT DEFAULT 0,
        failed_calls INT DEFAULT 0,
        total_duration FLOAT DEFAULT 0.0,
        total_cost FLOAT DEFAULT 0.0,
        avg_duration FLOAT DEFAULT 0.0,
        success_rate FLOAT DEFAULT 0.0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        UNIQUE KEY unique_date (date),
        INDEX idx_date (date)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """
    
    cursor.execute(call_analytics_sql)
    print("Created call_analytics table")

def test_connection():
    """Test database connection"""
    try:
        from database_models import db, CallDetail
        from flask import Flask
        
        app = Flask(__name__)
        app.config.from_object(Config)
        
        db.init_app(app)
        
        with app.app_context():
            # Test connection by counting records
            count = CallDetail.query.count()
            print(f"Database connection successful! Found {count} call records.")
            return True
            
    except Exception as e:
        print(f"Database connection test failed: {e}")
        return False

if __name__ == "__main__":
    print("AI Calling Agent - Database Setup")
    print("=" * 40)
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("Testing database connection...")
        test_connection()
    else:
        print("Setting up database...")
        if create_database():
            print("\nTesting connection...")
            test_connection()
        else:
            print("Database setup failed!")
            sys.exit(1)