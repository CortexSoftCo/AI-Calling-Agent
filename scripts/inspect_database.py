#!/usr/bin/env python3
"""
Database Inspection Script for AI Calling and Chatting Agent
This script helps you check what's stored in your MySQL database
"""

import os
import sys
from dotenv import load_dotenv
from datetime import datetime, timedelta
from config import Config
from database_models import db, CallDetail, CallAnalytics
from database_service import CallDataService
from flask import Flask

def init_app():
    """Initialize Flask app for database operations"""
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

def show_database_overview():
    """Show overall database statistics"""
    print("=" * 60)
    print("📊 DATABASE OVERVIEW")
    print("=" * 60)
    
    try:
        stats = CallDataService.get_call_statistics()
        
        print(f"📞 Total Calls: {stats['total_calls']}")
        print(f"✅ Successful Calls: {stats['successful_calls']}")
        print(f"❌ Failed Calls: {stats['failed_calls']}")
        print(f"💰 Total Cost: ${stats['total_cost']:.4f}")
        print(f"⏱️  Average Duration: {stats['avg_duration']:.2f} seconds")
        
        print("\n📈 Sentiment Distribution:")
        for sentiment, count in stats['sentiment_distribution'].items():
            print(f"   {sentiment}: {count}")
            
    except Exception as e:
        print(f"❌ Error getting database overview: {e}")

def show_recent_calls(limit=10):
    """Show recent calls"""
    print(f"\n📋 RECENT {limit} CALLS")
    print("=" * 60)
    
    try:
        calls = CallDataService.get_all_calls(limit=limit)
        
        if not calls:
            print("No calls found in database")
            return
        
        print(f"{'Call ID':<30} {'Timestamp':<20} {'Status':<10} {'Duration':<8} {'Cost':<8}")
        print("-" * 80)
        
        for call in calls:
            timestamp = call['timestamp'][:19] if call['timestamp'] else 'N/A'
            duration = f"{call['duration']:.1f}s" if call['duration'] else '0.0s'
            cost = f"${call['cost']:.4f}" if call['cost'] else '$0.0000'
            
            print(f"{call['call_id']:<30} {timestamp:<20} {call['status']:<10} {duration:<8} {cost:<8}")
            
    except Exception as e:
        print(f"❌ Error getting recent calls: {e}")

def show_call_details(call_id=None):
    """Show detailed information for a specific call or latest call"""
    print(f"\n🔍 CALL DETAILS")
    print("=" * 60)
    
    try:
        if not call_id:
            # Get the most recent call
            calls = CallDataService.get_all_calls(limit=1)
            if not calls:
                print("No calls found in database")
                return
            call = calls[0]
            call_id = call['call_id']
        else:
            call = CallDataService.get_call_by_id(call_id)
            if not call:
                print(f"Call {call_id} not found")
                return
        
        print(f"📞 Call ID: {call['call_id']}")
        print(f"🕐 Timestamp: {call['timestamp']}")
        print(f"⏱️  Duration: {call['duration']} seconds")
        print(f"📊 Status: {call['status']}")
        print(f"📱 From: {call['from_number']}")
        print(f"📱 To: {call['to_number']}")
        print(f"💰 Cost: ${call['cost']:.4f}")
        print(f"😊 Sentiment: {call['sentiment']}")
        print(f"📝 Summary: {call['summary'][:100] + '...' if call['summary'] and len(call['summary']) > 100 else call['summary']}")
        print(f"📄 Transcript: {call['transcript'][:100] + '...' if call['transcript'] and len(call['transcript']) > 100 else call['transcript']}")
        print(f"🔄 Direction: {call['direction']}")
        print(f"📞 Picked Up: {'Yes' if call['picked_up'] else 'No'}")
        print(f"🔚 Disconnection Reason: {call['disconnection_reason']}")
        print(f"⚡ Latency: {call['latency']} ms" if call['latency'] else "⚡ Latency: N/A")
        print(f"🤖 Agent ID: {call['agent_id']}")
        print(f"📅 Created: {call['created_at']}")
        print(f"🔄 Updated: {call['updated_at']}")
        
    except Exception as e:
        print(f"❌ Error getting call details: {e}")

def search_calls(search_term):
    """Search calls by various fields"""
    print(f"\n🔍 SEARCH RESULTS FOR: '{search_term}'")
    print("=" * 60)
    
    try:
        calls = CallDataService.search_calls(search_term)
        
        if not calls:
            print("No calls found matching your search")
            return
        
        print(f"Found {len(calls)} matching calls:")
        print(f"{'Call ID':<30} {'From':<15} {'To':<15} {'Status':<10}")
        print("-" * 70)
        
        for call in calls:
            print(f"{call['call_id']:<30} {call['from_number']:<15} {call['to_number']:<15} {call['status']:<10}")
            
    except Exception as e:
        print(f"❌ Error searching calls: {e}")

def show_calls_by_date_range(days=7):
    """Show calls from the last N days"""
    print(f"\n📅 CALLS FROM LAST {days} DAYS")
    print("=" * 60)
    
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        calls = CallDataService.get_calls_by_date_range(start_date, end_date)
        
        if not calls:
            print(f"No calls found in the last {days} days")
            return
        
        print(f"Found {len(calls)} calls:")
        print(f"{'Call ID':<30} {'Date':<12} {'Status':<10} {'Duration':<8}")
        print("-" * 60)
        
        for call in calls:
            date_str = call['timestamp'][:10] if call['timestamp'] else 'N/A'
            duration = f"{call['duration']:.1f}s" if call['duration'] else '0.0s'
            print(f"{call['call_id']:<30} {date_str:<12} {call['status']:<10} {duration:<8}")
            
    except Exception as e:
        print(f"❌ Error getting calls by date range: {e}")

def show_database_tables():
    """Show database table information"""
    print(f"\n🗄️  DATABASE TABLES")
    print("=" * 60)
    
    try:
        app = init_app()
        with app.app_context():
            # Get table information
            result = db.session.execute("SHOW TABLES")
            tables = [row[0] for row in result]
            
            print(f"Tables in database '{Config.MYSQL_DATABASE}':")
            for table in tables:
                print(f"  📋 {table}")
                
                # Get table structure
                result = db.session.execute(f"DESCRIBE {table}")
                columns = result.fetchall()
                
                print(f"    Columns:")
                for col in columns:
                    print(f"      - {col[0]} ({col[1]})")
                print()
                
    except Exception as e:
        print(f"❌ Error getting table information: {e}")

def export_calls_to_csv():
    """Export calls to CSV file"""
    print(f"\n📤 EXPORTING CALLS TO CSV")
    print("=" * 60)
    
    try:
        calls = CallDataService.get_all_calls()
        
        if not calls:
            print("No calls to export")
            return
        
        import csv
        filename = f"calls_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['call_id', 'timestamp', 'duration', 'status', 'from_number', 
                         'to_number', 'cost', 'sentiment', 'summary', 'direction', 
                         'picked_up', 'disconnection_reason', 'latency', 'agent_id']
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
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
                    'direction': call['direction'],
                    'picked_up': call['picked_up'],
                    'disconnection_reason': call['disconnection_reason'],
                    'latency': call['latency'],
                    'agent_id': call['agent_id']
                })
        
        print(f"✅ Exported {len(calls)} calls to {filename}")
        
    except Exception as e:
        print(f"❌ Error exporting calls: {e}")

def interactive_mode():
    """Interactive database inspection mode"""
    print("\n🎮 INTERACTIVE DATABASE INSPECTION")
    print("=" * 60)
    
    while True:
        print("\nChoose an option:")
        print("1. Show database overview")
        print("2. Show recent calls")
        print("3. Show call details")
        print("4. Search calls")
        print("5. Show calls by date range")
        print("6. Show database tables")
        print("7. Export calls to CSV")
        print("8. Exit")
        
        choice = input("\nEnter your choice (1-8): ").strip()
        
        if choice == '1':
            show_database_overview()
        elif choice == '2':
            limit = input("How many recent calls? (default 10): ").strip()
            limit = int(limit) if limit.isdigit() else 10
            show_recent_calls(limit)
        elif choice == '3':
            call_id = input("Enter call ID (or press Enter for latest): ").strip()
            call_id = call_id if call_id else None
            show_call_details(call_id)
        elif choice == '4':
            search_term = input("Enter search term: ").strip()
            if search_term:
                search_calls(search_term)
        elif choice == '5':
            days = input("How many days back? (default 7): ").strip()
            days = int(days) if days.isdigit() else 7
            show_calls_by_date_range(days)
        elif choice == '6':
            show_database_tables()
        elif choice == '7':
            export_calls_to_csv()
        elif choice == '8':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

def main():
    """Main function"""
    print("🔍 AI Calling Agent - Database Inspector")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Check if we're in interactive mode or command line mode
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "overview":
            show_database_overview()
        elif command == "recent":
            limit = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 10
            show_recent_calls(limit)
        elif command == "details":
            call_id = sys.argv[2] if len(sys.argv) > 2 else None
            show_call_details(call_id)
        elif command == "search":
            if len(sys.argv) > 2:
                search_calls(sys.argv[2])
            else:
                print("❌ Please provide a search term")
        elif command == "date":
            days = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 7
            show_calls_by_date_range(days)
        elif command == "tables":
            show_database_tables()
        elif command == "export":
            export_calls_to_csv()
        elif command == "help":
            print("Available commands:")
            print("  python inspect_database.py overview")
            print("  python inspect_database.py recent [limit]")
            print("  python inspect_database.py details [call_id]")
            print("  python inspect_database.py search <term>")
            print("  python inspect_database.py date [days]")
            print("  python inspect_database.py tables")
            print("  python inspect_database.py export")
            print("  python inspect_database.py interactive")
        else:
            print(f"❌ Unknown command: {command}")
            print("Use 'python inspect_database.py help' for available commands")
    else:
        # Default to interactive mode
        interactive_mode()

if __name__ == "__main__":
    main()
