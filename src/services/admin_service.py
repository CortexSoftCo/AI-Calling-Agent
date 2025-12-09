#!/usr/bin/env python3
"""
Admin service for prompt management and admin operations
"""

from database_models import db, AdminPromptHistory, AdminActivityLog, AdminSettings
from datetime import datetime
import logging
import uuid
import json

logger = logging.getLogger(__name__)

class AdminService:
    """Service class for admin operations"""
    
    @staticmethod
    def create_prompt(prompt_data, admin_username, ip_address=None, user_agent=None):
        """Create a new prompt"""
        try:
            prompt_id = prompt_data.get('prompt_id') or str(uuid.uuid4())
            
            # Check if prompt_id already exists
            existing_prompt = AdminPromptHistory.query.filter_by(prompt_id=prompt_id).first()
            if existing_prompt:
                raise ValueError(f"Prompt ID '{prompt_id}' already exists")
            
            prompt = AdminPromptHistory(
                prompt_id=prompt_id,
                prompt_name=prompt_data.get('prompt_name', ''),
                prompt_content=prompt_data.get('prompt_content', ''),
                prompt_type=prompt_data.get('prompt_type', 'custom'),
                category=prompt_data.get('category'),
                version=prompt_data.get('version', 1),
                is_active=prompt_data.get('is_active', True),
                created_by=admin_username,
                description=prompt_data.get('description'),
                tags=','.join(prompt_data.get('tags', [])) if prompt_data.get('tags') else None
            )
            
            db.session.add(prompt)
            db.session.commit()
            
            # Log activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='prompt_create',
                activity_description=f"Created prompt '{prompt.prompt_name}'",
                target_resource=prompt_id,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            logger.info(f"Created prompt '{prompt.prompt_name}' by {admin_username}")
            return prompt.to_dict()
            
        except Exception as e:
            logger.error(f"Error creating prompt: {e}")
            db.session.rollback()
            
            # Log failed activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='prompt_create',
                activity_description=f"Failed to create prompt: {str(e)}",
                target_resource=prompt_data.get('prompt_id'),
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                error_message=str(e)
            )
            raise
    
    @staticmethod
    def update_prompt(prompt_id, prompt_data, admin_username, ip_address=None, user_agent=None):
        """Update an existing prompt"""
        try:
            prompt = AdminPromptHistory.query.filter_by(prompt_id=prompt_id).first()
            if not prompt:
                raise ValueError(f"Prompt '{prompt_id}' not found")
            
            # Store old values for logging
            old_name = prompt.prompt_name
            old_version = prompt.version
            
            # Update fields
            if 'prompt_name' in prompt_data:
                prompt.prompt_name = prompt_data['prompt_name']
            if 'prompt_content' in prompt_data:
                prompt.prompt_content = prompt_data['prompt_content']
            if 'prompt_type' in prompt_data:
                prompt.prompt_type = prompt_data['prompt_type']
            if 'category' in prompt_data:
                prompt.category = prompt_data['category']
            if 'is_active' in prompt_data:
                prompt.is_active = prompt_data['is_active']
            if 'description' in prompt_data:
                prompt.description = prompt_data['description']
            if 'tags' in prompt_data:
                prompt.tags = ','.join(prompt_data['tags']) if prompt_data['tags'] else None
            
            # Increment version if content changed
            if 'prompt_content' in prompt_data and prompt_data['prompt_content'] != prompt.prompt_content:
                prompt.version += 1
            
            prompt.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            # Log activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='prompt_update',
                activity_description=f"Updated prompt '{old_name}' from v{old_version} to v{prompt.version}",
                target_resource=prompt_id,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            logger.info(f"Updated prompt '{prompt.prompt_name}' by {admin_username}")
            return prompt.to_dict()
            
        except Exception as e:
            logger.error(f"Error updating prompt: {e}")
            db.session.rollback()
            
            # Log failed activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='prompt_update',
                activity_description=f"Failed to update prompt: {str(e)}",
                target_resource=prompt_id,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                error_message=str(e)
            )
            raise
    
    @staticmethod
    def delete_prompt(prompt_id, admin_username, ip_address=None, user_agent=None):
        """Delete a prompt"""
        try:
            prompt = AdminPromptHistory.query.filter_by(prompt_id=prompt_id).first()
            if not prompt:
                raise ValueError(f"Prompt '{prompt_id}' not found")
            
            prompt_name = prompt.prompt_name
            
            db.session.delete(prompt)
            db.session.commit()
            
            # Log activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='prompt_delete',
                activity_description=f"Deleted prompt '{prompt_name}'",
                target_resource=prompt_id,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            logger.info(f"Deleted prompt '{prompt_name}' by {admin_username}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting prompt: {e}")
            db.session.rollback()
            
            # Log failed activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='prompt_delete',
                activity_description=f"Failed to delete prompt: {str(e)}",
                target_resource=prompt_id,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                error_message=str(e)
            )
            raise
    
    @staticmethod
    def get_prompt(prompt_id):
        """Get a specific prompt by ID"""
        try:
            prompt = AdminPromptHistory.query.filter_by(prompt_id=prompt_id).first()
            return prompt.to_dict() if prompt else None
        except Exception as e:
            logger.error(f"Error getting prompt {prompt_id}: {e}")
            return None
    
    @staticmethod
    def get_all_prompts(limit=None, offset=0, active_only=True):
        """Get all prompts with optional filtering"""
        try:
            query = AdminPromptHistory.query
            
            if active_only:
                query = query.filter_by(is_active=True)
            
            query = query.order_by(AdminPromptHistory.created_at.desc())
            
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            prompts = query.all()
            return [prompt.to_dict() for prompt in prompts]
        except Exception as e:
            logger.error(f"Error getting prompts: {e}")
            return []
    
    @staticmethod
    def search_prompts(search_term, limit=None):
        """Search prompts by name, content, or tags"""
        try:
            query = AdminPromptHistory.query.filter(
                db.or_(
                    AdminPromptHistory.prompt_name.contains(search_term),
                    AdminPromptHistory.prompt_content.contains(search_term),
                    AdminPromptHistory.tags.contains(search_term),
                    AdminPromptHistory.description.contains(search_term)
                )
            ).order_by(AdminPromptHistory.created_at.desc())
            
            if limit:
                query = query.limit(limit)
            
            prompts = query.all()
            return [prompt.to_dict() for prompt in prompts]
        except Exception as e:
            logger.error(f"Error searching prompts: {e}")
            return []
    
    @staticmethod
    def increment_prompt_usage(prompt_id):
        """Increment usage count and update last used timestamp"""
        try:
            prompt = AdminPromptHistory.query.filter_by(prompt_id=prompt_id).first()
            if prompt:
                prompt.usage_count += 1
                prompt.last_used = datetime.utcnow()
                db.session.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error incrementing prompt usage: {e}")
            db.session.rollback()
            return False
    
    @staticmethod
    def log_activity(admin_username, activity_type, activity_description, 
                    target_resource=None, ip_address=None, user_agent=None, 
                    success=True, error_message=None):
        """Log admin activity"""
        try:
            activity_log = AdminActivityLog(
                admin_username=admin_username,
                activity_type=activity_type,
                activity_description=activity_description,
                target_resource=target_resource,
                ip_address=ip_address,
                user_agent=user_agent,
                success=success,
                error_message=error_message
            )
            
            db.session.add(activity_log)
            db.session.commit()
            
        except Exception as e:
            logger.error(f"Error logging activity: {e}")
            db.session.rollback()
    
    @staticmethod
    def get_activity_logs(admin_username=None, limit=100, offset=0):
        """Get admin activity logs"""
        try:
            query = AdminActivityLog.query
            
            if admin_username:
                query = query.filter_by(admin_username=admin_username)
            
            query = query.order_by(AdminActivityLog.timestamp.desc())
            
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            logs = query.all()
            return [log.to_dict() for log in logs]
        except Exception as e:
            logger.error(f"Error getting activity logs: {e}")
            return []
    
    @staticmethod
    def set_setting(setting_key, setting_value, setting_type, category, 
                   admin_username, description=None, is_encrypted=False):
        """Set or update an admin setting"""
        try:
            setting = AdminSettings.query.filter_by(setting_key=setting_key).first()
            
            if setting:
                # Update existing setting
                setting.setting_value = setting_value
                setting.setting_type = setting_type
                setting.category = category
                setting.description = description
                setting.is_encrypted = is_encrypted
                setting.updated_at = datetime.utcnow()
                setting.updated_by = admin_username
            else:
                # Create new setting
                setting = AdminSettings(
                    setting_key=setting_key,
                    setting_value=setting_value,
                    setting_type=setting_type,
                    category=category,
                    description=description,
                    is_encrypted=is_encrypted,
                    created_by=admin_username
                )
                db.session.add(setting)
            
            db.session.commit()
            
            # Log activity
            AdminService.log_activity(
                admin_username=admin_username,
                activity_type='settings_change',
                activity_description=f"Updated setting '{setting_key}'",
                target_resource=setting_key
            )
            
            return setting.to_dict()
            
        except Exception as e:
            logger.error(f"Error setting configuration: {e}")
            db.session.rollback()
            raise
    
    @staticmethod
    def get_setting(setting_key):
        """Get a specific admin setting"""
        try:
            setting = AdminSettings.query.filter_by(setting_key=setting_key).first()
            return setting.to_dict() if setting else None
        except Exception as e:
            logger.error(f"Error getting setting {setting_key}: {e}")
            return None
    
    @staticmethod
    def get_all_settings(category=None):
        """Get all admin settings"""
        try:
            query = AdminSettings.query
            
            if category:
                query = query.filter_by(category=category)
            
            settings = query.all()
            return [setting.to_dict() for setting in settings]
        except Exception as e:
            logger.error(f"Error getting settings: {e}")
            return []
    
    @staticmethod
    def get_prompt_statistics():
        """Get prompt usage statistics"""
        try:
            total_prompts = AdminPromptHistory.query.count()
            active_prompts = AdminPromptHistory.query.filter_by(is_active=True).count()
            
            # Get most used prompts
            most_used = AdminPromptHistory.query.filter(
                AdminPromptHistory.usage_count > 0
            ).order_by(AdminPromptHistory.usage_count.desc()).limit(10).all()
            
            # Get recent activity
            recent_prompts = AdminPromptHistory.query.order_by(
                AdminPromptHistory.last_used.desc()
            ).limit(10).all()
            
            return {
                'total_prompts': total_prompts,
                'active_prompts': active_prompts,
                'most_used_prompts': [prompt.to_dict() for prompt in most_used],
                'recent_prompts': [prompt.to_dict() for prompt in recent_prompts]
            }
        except Exception as e:
            logger.error(f"Error getting prompt statistics: {e}")
            return {
                'total_prompts': 0,
                'active_prompts': 0,
                'most_used_prompts': [],
                'recent_prompts': []
            }
