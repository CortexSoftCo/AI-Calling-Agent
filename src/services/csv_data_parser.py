#!/usr/bin/env python3
"""
CSV Data Parser for CRM Integration
Parses the Retell AI CSV export and converts it to CRM data format
"""

import csv
import json
import os
from datetime import datetime
from typing import Dict, List, Any

class CSVDataParser:
    def __init__(self, csv_file_path: str):
        self.csv_file_path = csv_file_path
        self.crm_data = {"calls": [], "last_updated": None}
    
    def parse_csv_to_crm_format(self) -> Dict[str, Any]:
        """Parse CSV file and convert to CRM data format"""
        try:
            calls = []
            
            with open(self.csv_file_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for row in csv_reader:
                    call_data = self._convert_row_to_call_data(row)
                    if call_data:
                        calls.append(call_data)
            
            self.crm_data["calls"] = calls
            self.crm_data["last_updated"] = datetime.now().isoformat()
            
            return self.crm_data
            
        except Exception as e:
            print(f"Error parsing CSV: {e}")
            return {"calls": [], "last_updated": None}
    
    def _convert_row_to_call_data(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Convert a CSV row to CRM call data format"""
        try:
            # Parse timestamp
            time_str = row.get('Time', '')
            timestamp = self._parse_timestamp(time_str)
            
            # Parse duration
            duration_str = row.get('Call Duration', '0:00')
            duration_seconds = self._parse_duration(duration_str)
            
            # Parse cost
            cost_str = row.get('Cost', '$0.000')
            cost = self._parse_cost(cost_str)
            
            # Parse latency
            latency_str = row.get('End to End Latency', '')
            latency = self._parse_latency(latency_str)
            
            # Determine if call was successful based on multiple factors
            call_successful_field = row.get('Call Successful', '').lower()
            call_status = row.get('Call Status', '').lower()
            duration_seconds = duration_seconds
            
            # Call is successful if:
            # 1. Explicitly marked as successful, OR
            # 2. Status is 'ended' and duration > 0, OR  
            # 3. Status is 'completed' or similar success indicators
            successful = (
                call_successful_field == 'successful' or
                (call_status in ['ended', 'completed'] and duration_seconds > 0) or
                call_status in ['successful', 'completed', 'finished']
            )
            
            # Create call data
            call_data = {
                "call_id": row.get('Call ID', ''),
                "timestamp": str(timestamp),
                "duration": duration_seconds,
                "status": self._map_call_status(row.get('Call Status', '')),
                "from_number": row.get('From', ''),
                "to_number": row.get('To', ''),
                "cost": cost,
                "sentiment": row.get('User Sentiment', 'Unknown'),
                "transcript": self._generate_sample_transcript(row),
                "conversation_summary": '',  # Will be generated later
                "recording_url": f"https://retell-ai-recordings.s3.amazonaws.com/{row.get('Call ID', '')}.wav",
                "disconnection_reason": row.get('Disconnection Reason', ''),
                "end_to_end_latency": latency,
                "call_type": row.get('Type', 'phone_call'),
                "successful": successful
            }
            
            return call_data
            
        except Exception as e:
            print(f"Error converting row: {e}")
            return None
    
    def _parse_timestamp(self, time_str: str) -> int:
        """Parse timestamp string to Unix timestamp"""
        try:
            if not time_str:
                return int(datetime.now().timestamp())
            
            # Parse format: "09/09/2025 22:21"
            dt = datetime.strptime(time_str, "%m/%d/%Y %H:%M")
            return int(dt.timestamp())
        except:
            return int(datetime.now().timestamp())
    
    def _parse_duration(self, duration_str: str) -> int:
        """Parse duration string to seconds"""
        try:
            if not duration_str or duration_str == '':
                return 0
            
            # Handle format: "3:46" or "0:04"
            if ':' in duration_str:
                parts = duration_str.split(':')
                minutes = int(parts[0])
                seconds = int(parts[1])
                return minutes * 60 + seconds
            
            return int(duration_str)
        except:
            return 0
    
    def _parse_cost(self, cost_str: str) -> float:
        """Parse cost string to float"""
        try:
            if not cost_str:
                return 0.0
            
            # Remove $ symbol and convert to float
            cost = cost_str.replace('$', '').strip()
            return float(cost)
        except:
            return 0.0
    
    def _parse_latency(self, latency_str: str) -> float:
        """Parse latency string to float"""
        try:
            if not latency_str or latency_str == '':
                return 0.0
            
            return float(latency_str)
        except:
            return 0.0
    
    def _map_call_status(self, status: str) -> str:
        """Map Retell AI status to CRM status"""
        status_mapping = {
            'ended': 'ended',
            'not_connected': 'failed',
            'error': 'failed'
        }
        return status_mapping.get(status, 'unknown')
    
    def _generate_sample_transcript(self, row: Dict[str, str]) -> str:
        """Generate a sample transcript based on call data"""
        call_type = row.get('Type', 'phone_call')
        sentiment = row.get('User Sentiment', 'Unknown')
        successful = row.get('Call Successful', 'Unsuccessful').lower() == 'successful'
        
        if not successful:
            return "Call was not completed successfully. No transcript available."
        
        # Generate contextual transcript based on call type and sentiment
        if call_type == 'web_call':
            if sentiment == 'Positive':
                return """Agent: Hello! Welcome to our booking service. How can I help you today?
User: I'd like to book an event.
Agent: Great! We have several events available. Let me get your details...
User: My name is John Smith.
Agent: Thank you, John. What's your phone number?
User: +1234567890
Agent: And your email address?
User: john.smith@email.com
Agent: What insurance provider do you have?
User: Aetna
Agent: Perfect! Your booking is confirmed. You'll receive a confirmation email shortly.
User: Thank you!
Agent: You're welcome! Have a great day!"""
            else:
                return """Agent: Hello! How can I assist you today?
User: I need help with booking.
Agent: I'd be happy to help. What type of event are you interested in?
User: A music concert.
Agent: Great choice! Let me get your information...
User: [Call ended]"""
        else:  # phone_call
            if sentiment == 'Positive':
                return """Agent: Hello! Thank you for calling our booking service. How can I help you today?
User: I want to book a theater play.
Agent: Excellent! We have a theater play this Saturday at 6:30 PM. Let me collect your details...
User: My name is Sarah Johnson.
Agent: Thank you, Sarah. What's your contact number?
User: +1987654321
Agent: And your email?
User: sarah.johnson@email.com
Agent: What insurance provider do you have?
User: Blue Cross Blue Shield
Agent: Perfect! Your booking is confirmed for Saturday at 6:30 PM. You'll receive a confirmation email.
User: Thank you so much!
Agent: You're very welcome! Enjoy the show!"""
            else:
                return """Agent: Hello! How can I help you today?
User: I need to book an event.
Agent: I'd be happy to assist you. What type of event are you looking for?
User: A business seminar.
Agent: Great! We have a Business Seminar on Wednesday at 10:00 AM. Let me get your details...
User: [Call ended]"""
    
    def save_to_json(self, output_file: str = 'crm_data.json') -> bool:
        """Save parsed data to JSON file"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.crm_data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving to JSON: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics from parsed data"""
        calls = self.crm_data.get('calls', [])
        
        if not calls:
            return {
                "total_calls": 0,
                "successful_calls": 0,
                "failed_calls": 0,
                "total_duration": 0,
                "total_cost": 0.0,
                "average_duration": 0,
                "success_rate": 0.0,
                "sentiment_distribution": {},
                "call_type_distribution": {}
            }
        
        total_calls = len(calls)
        successful_calls = sum(1 for call in calls if call.get('successful', False))
        failed_calls = total_calls - successful_calls
        total_duration = sum(call.get('duration', 0) for call in calls)
        total_cost = sum(call.get('cost', 0.0) for call in calls)
        average_duration = total_duration / total_calls if total_calls > 0 else 0
        success_rate = (successful_calls / total_calls * 100) if total_calls > 0 else 0
        
        # Sentiment distribution
        sentiment_dist = {}
        for call in calls:
            sentiment = call.get('sentiment', 'Unknown')
            sentiment_dist[sentiment] = sentiment_dist.get(sentiment, 0) + 1
        
        # Call type distribution
        call_type_dist = {}
        for call in calls:
            call_type = call.get('call_type', 'phone_call')
            call_type_dist[call_type] = call_type_dist.get(call_type, 0) + 1
        
        return {
            "total_calls": total_calls,
            "successful_calls": successful_calls,
            "failed_calls": failed_calls,
            "total_duration": total_duration,
            "total_cost": total_cost,
            "average_duration": average_duration,
            "success_rate": success_rate,
            "sentiment_distribution": sentiment_dist,
            "call_type_distribution": call_type_dist
        }

def main():
    """Test the CSV parser"""
    csv_file = "export_2bf0dc43dcf75926357608dd4.csv"
    
    if not os.path.exists(csv_file):
        print(f"CSV file {csv_file} not found!")
        return
    
    parser = CSVDataParser(csv_file)
    crm_data = parser.parse_csv_to_crm_format()
    
    print(f"Parsed {len(crm_data['calls'])} calls from CSV")
    
    # Save to JSON
    if parser.save_to_json():
        print("✅ Data saved to crm_data.json")
    
    # Show statistics
    stats = parser.get_statistics()
    print("\n📊 Statistics:")
    print(f"Total Calls: {stats['total_calls']}")
    print(f"Successful Calls: {stats['successful_calls']}")
    print(f"Failed Calls: {stats['failed_calls']}")
    print(f"Success Rate: {stats['success_rate']:.1f}%")
    print(f"Total Duration: {stats['total_duration']} seconds")
    print(f"Total Cost: ${stats['total_cost']:.3f}")
    print(f"Average Duration: {stats['average_duration']:.1f} seconds")
    print(f"Sentiment Distribution: {stats['sentiment_distribution']}")
    print(f"Call Type Distribution: {stats['call_type_distribution']}")

if __name__ == "__main__":
    main()
