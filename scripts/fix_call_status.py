#!/usr/bin/env python3
"""
Script to fix call status issues in the database
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from database_service import CallDataService
from database_models import db, CallDetail
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_call_statuses():
    """Fix call statuses in the database"""
    with app.app_context():
        try:
            # Get all calls
            calls = CallDetail.query.all()
            logger.info(f"Found {len(calls)} calls to process")
            
            updated_count = 0
            
            for call in calls:
                original_status = call.status
                original_successful = call.duration > 0 and (
                    call.status in ['Successful', 'ended', 'analyzed', 'completed'] or
                    (call.picked_up and call.disconnection_reason not in ['no_answer', 'busy', 'rejected'])
                )
                
                # Update status based on duration and other factors
                if call.duration > 0:
                    if call.status in ['Unknown', 'started', 'pending']:
                        call.status = 'ended'
                        updated_count += 1
                        logger.info(f"Updated call {call.call_id} status from '{original_status}' to 'ended'")
                elif call.duration == 0 and call.status not in ['failed', 'no_answer']:
                    if call.disconnection_reason in ['no_answer', 'busy', 'rejected']:
                        call.status = 'no_answer'
                    else:
                        call.status = 'failed'
                    updated_count += 1
                    logger.info(f"Updated call {call.call_id} status from '{original_status}' to '{call.status}'")
            
            # Commit changes
            db.session.commit()
            logger.info(f"Successfully updated {updated_count} call statuses")
            
            # Show statistics
            stats = CallDataService.get_call_statistics()
            logger.info("Updated call statistics:")
            logger.info(f"  Total calls: {stats['total_calls']}")
            logger.info(f"  Successful calls: {stats['successful_calls']}")
            logger.info(f"  Failed calls: {stats['failed_calls']}")
            logger.info(f"  Total cost: ${stats['total_cost']:.3f}")
            logger.info(f"  Average duration: {stats['avg_duration']:.1f} seconds")
            
        except Exception as e:
            logger.error(f"Error fixing call statuses: {e}")
            db.session.rollback()
            raise

if __name__ == "__main__":
    fix_call_statuses()
