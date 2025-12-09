#!/usr/bin/env python3
"""
Database service for call data operations
"""

from database_models import db, CallDetail, CallAnalytics
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)

def convert_timestamp(timestamp_value):
    """Convert timestamp to datetime object"""
    if not timestamp_value:
        return datetime.utcnow()
    
    try:
        if isinstance(timestamp_value, (int, float)):
            # Handle Unix timestamp (seconds)
            return datetime.fromtimestamp(timestamp_value)
        elif isinstance(timestamp_value, str):
            # Try to parse as Unix timestamp first (milliseconds or seconds)
            try:
                ts_value = float(timestamp_value)
                # If timestamp is in milliseconds (13 digits), convert to seconds
                if ts_value > 1e12:  # Millisecond timestamp
                    return datetime.fromtimestamp(ts_value / 1000)
                else:  # Second timestamp
                    return datetime.fromtimestamp(ts_value)
            except ValueError:
                # If not a number, try ISO format
                return datetime.fromisoformat(timestamp_value.replace('Z', '+00:00'))
        else:
            return datetime.utcnow()
    except (ValueError, TypeError):
        logger.warning(f"Invalid timestamp value: {timestamp_value}, using current time")
        return datetime.utcnow()

class CallDataService:
    """Service class for call data operations"""
    
    @staticmethod
    def store_call_data(call_data):
        """Store call data in database"""
        try:
            # Check if call already exists
            existing_call = CallDetail.query.filter_by(call_id=call_data.get('call_id')).first()
            
            if existing_call:
                # Update existing call
                existing_call.timestamp = convert_timestamp(call_data.get('timestamp'))
                existing_call.duration = call_data.get('duration', 0.0)
                existing_call.status = call_data.get('status', 'Unknown')
                existing_call.from_number = call_data.get('from_number', 'Unknown')
                existing_call.to_number = call_data.get('to_number', 'Unknown')
                existing_call.cost = call_data.get('cost', 0.0)
                existing_call.sentiment = call_data.get('sentiment', 'Unknown')
                existing_call.summary = call_data.get('conversation_summary', '')
                existing_call.transcript = call_data.get('transcript', '')
                existing_call.direction = call_data.get('direction', 'unknown')
                existing_call.picked_up = call_data.get('picked_up', False)
                existing_call.disconnection_reason = call_data.get('disconnection_reason', '')
                existing_call.latency = call_data.get('latency')
                existing_call.agent_id = call_data.get('agent_id', '')
                existing_call.updated_at = datetime.utcnow()
                
                db.session.commit()
                logger.info(f"Updated call {call_data.get('call_id')} in database")
                return existing_call
            else:
                # Create new call
                call_detail = CallDetail.from_retell_data(call_data)
                db.session.add(call_detail)
                db.session.commit()
                logger.info(f"Stored new call {call_data.get('call_id')} in database")
                return call_detail
                
        except Exception as e:
            logger.error(f"Error storing call data: {e}")
            logger.error(f"Call data: {call_data}")
            db.session.rollback()
            raise
    
    @staticmethod
    def store_multiple_calls(calls_data):
        """Store multiple calls in database"""
        stored_calls = []
        errors = []
        
        for call_data in calls_data:
            try:
                call_detail = CallDataService.store_call_data(call_data)
                stored_calls.append(call_detail)
            except Exception as e:
                logger.error(f"Error storing call {call_data.get('call_id', 'unknown')}: {e}")
                errors.append({'call_id': call_data.get('call_id', 'unknown'), 'error': str(e)})
        
        return {
            'stored_calls': len(stored_calls),
            'errors': errors,
            'total_calls': len(calls_data)
        }
    
    @staticmethod
    def get_all_calls(limit=None, offset=0):
        """Get all calls from database"""
        try:
            query = CallDetail.query.order_by(CallDetail.timestamp.desc())
            
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            calls = query.all()
            return [call.to_dict() for call in calls]
        except Exception as e:
            logger.error(f"Error fetching calls: {e}")
            return []
    
    @staticmethod
    def get_call_by_id(call_id):
        """Get specific call by ID"""
        try:
            call = CallDetail.query.filter_by(call_id=call_id).first()
            return call.to_dict() if call else None
        except Exception as e:
            logger.error(f"Error fetching call {call_id}: {e}")
            return None
    
    @staticmethod
    def get_calls_by_date_range(start_date, end_date):
        """Get calls within date range"""
        try:
            calls = CallDetail.query.filter(
                CallDetail.timestamp >= start_date,
                CallDetail.timestamp <= end_date
            ).order_by(CallDetail.timestamp.desc()).all()
            
            return [call.to_dict() for call in calls]
        except Exception as e:
            logger.error(f"Error fetching calls by date range: {e}")
            return []
    
    @staticmethod
    def get_call_statistics():
        """Get call statistics"""
        try:
            total_calls = CallDetail.query.count()
            
            # Define what constitutes a successful call
            # A call is successful if it has duration > 0 and status indicates completion
            successful_calls = CallDetail.query.filter(
                db.and_(
                    CallDetail.duration > 0,
                    db.or_(
                        CallDetail.status.in_(['Successful', 'ended', 'analyzed', 'completed']),
                        db.and_(
                            CallDetail.picked_up == True,
                            CallDetail.disconnection_reason.notin_(['no_answer', 'busy', 'rejected'])
                        )
                    )
                )
            ).count()
            
            # Failed calls are those that didn't meet success criteria
            failed_calls = total_calls - successful_calls
            
            # Calculate total cost
            total_cost_result = db.session.query(db.func.sum(CallDetail.cost)).scalar()
            total_cost = total_cost_result if total_cost_result else 0.0
            
            # Calculate average duration (only for calls with duration > 0)
            avg_duration_result = db.session.query(db.func.avg(CallDetail.duration)).filter(
                CallDetail.duration > 0
            ).scalar()
            avg_duration = avg_duration_result if avg_duration_result else 0.0
            
            # Count by sentiment
            sentiment_counts = db.session.query(
                CallDetail.sentiment, 
                db.func.count(CallDetail.id)
            ).group_by(CallDetail.sentiment).all()
            
            sentiment_distribution = {sentiment: count for sentiment, count in sentiment_counts}
            
            return {
                'total_calls': total_calls,
                'successful_calls': successful_calls,
                'failed_calls': failed_calls,
                'total_cost': total_cost,
                'avg_duration': avg_duration,
                'sentiment_distribution': sentiment_distribution
            }
        except Exception as e:
            logger.error(f"Error calculating call statistics: {e}")
            return {
                'total_calls': 0,
                'successful_calls': 0,
                'failed_calls': 0,
                'total_cost': 0.0,
                'avg_duration': 0.0,
                'sentiment_distribution': {}
            }
    
    @staticmethod
    def update_call_summary(call_id, summary):
        """Update call summary"""
        try:
            call = CallDetail.query.filter_by(call_id=call_id).first()
            if call:
                call.summary = summary
                call.updated_at = datetime.utcnow()
                db.session.commit()
                logger.info(f"Updated summary for call {call_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error updating call summary: {e}")
            db.session.rollback()
            return False
    
    @staticmethod
    def update_call_transcript(call_id, transcript):
        """Update call transcript"""
        try:
            call = CallDetail.query.filter_by(call_id=call_id).first()
            if call:
                call.transcript = transcript
                call.updated_at = datetime.utcnow()
                db.session.commit()
                logger.info(f"Updated transcript for call {call_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error updating call transcript: {e}")
            db.session.rollback()
            return False
    
    @staticmethod
    def delete_call(call_id):
        """Delete call from database"""
        try:
            call = CallDetail.query.filter_by(call_id=call_id).first()
            if call:
                db.session.delete(call)
                db.session.commit()
                logger.info(f"Deleted call {call_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting call: {e}")
            db.session.rollback()
            return False
    
    @staticmethod
    def search_calls(search_term):
        """Search calls by various fields"""
        try:
            calls = CallDetail.query.filter(
                db.or_(
                    CallDetail.call_id.contains(search_term),
                    CallDetail.from_number.contains(search_term),
                    CallDetail.to_number.contains(search_term),
                    CallDetail.summary.contains(search_term)
                )
            ).order_by(CallDetail.timestamp.desc()).all()
            
            return [call.to_dict() for call in calls]
        except Exception as e:
            logger.error(f"Error searching calls: {e}")
            return []
