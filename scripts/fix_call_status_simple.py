#!/usr/bin/env python3
"""
Simple script to fix call status issues in the database
"""

import sqlite3
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_call_statuses_simple():
    """Fix call statuses using direct SQLite connection"""
    db_path = os.path.join('instance', 'ai_calling_agent.db')
    
    if not os.path.exists(db_path):
        logger.error(f"Database file not found: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all calls
        cursor.execute("SELECT id, call_id, status, duration, picked_up, disconnection_reason FROM call_details")
        calls = cursor.fetchall()
        
        logger.info(f"Found {len(calls)} calls to process")
        
        updated_count = 0
        
        for call_id, call_id_str, status, duration, picked_up, disconnection_reason in calls:
            original_status = status
            
            # Determine new status based on duration and other factors
            if duration > 0:
                if status in ['Unknown', 'started', 'pending']:
                    new_status = 'ended'
                    cursor.execute(
                        "UPDATE call_details SET status = ? WHERE id = ?",
                        (new_status, call_id)
                    )
                    updated_count += 1
                    logger.info(f"Updated call {call_id_str} status from '{original_status}' to '{new_status}'")
            elif duration == 0 and status not in ['failed', 'no_answer']:
                if disconnection_reason in ['no_answer', 'busy', 'rejected']:
                    new_status = 'no_answer'
                else:
                    new_status = 'failed'
                cursor.execute(
                    "UPDATE call_details SET status = ? WHERE id = ?",
                    (new_status, call_id)
                )
                updated_count += 1
                logger.info(f"Updated call {call_id_str} status from '{original_status}' to '{new_status}'")
        
        # Commit changes
        conn.commit()
        logger.info(f"Successfully updated {updated_count} call statuses")
        
        # Show statistics
        cursor.execute("SELECT COUNT(*) FROM call_details")
        total_calls = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM call_details 
            WHERE duration > 0 AND (
                status IN ('Successful', 'ended', 'analyzed', 'completed') OR
                (picked_up = 1 AND disconnection_reason NOT IN ('no_answer', 'busy', 'rejected'))
            )
        """)
        successful_calls = cursor.fetchone()[0]
        
        failed_calls = total_calls - successful_calls
        
        cursor.execute("SELECT SUM(cost) FROM call_details")
        total_cost = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT AVG(duration) FROM call_details WHERE duration > 0")
        avg_duration = cursor.fetchone()[0] or 0
        
        logger.info("Updated call statistics:")
        logger.info(f"  Total calls: {total_calls}")
        logger.info(f"  Successful calls: {successful_calls}")
        logger.info(f"  Failed calls: {failed_calls}")
        logger.info(f"  Total cost: ${total_cost:.3f}")
        logger.info(f"  Average duration: {avg_duration:.1f} seconds")
        
        conn.close()
        
    except Exception as e:
        logger.error(f"Error fixing call statuses: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        raise

if __name__ == "__main__":
    fix_call_statuses_simple()
