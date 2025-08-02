import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from flask import current_app
from sqlalchemy import and_, or_, func
from email_service import email_manager

class AutomationManager:
    """Advanced automation and funnel management system"""
    
    def __init__(self, db, Automation, AutomationStep, AutomationTrigger, Contact, Campaign, CampaignSend):
        self.db = db
        self.Automation = Automation
        self.AutomationStep = AutomationStep
        self.AutomationTrigger = AutomationTrigger
        self.Contact = Contact
        self.Campaign = Campaign
        self.CampaignSend = CampaignSend
    
    def create_automation(self, user_id: int, name: str, description: str = None,
                         trigger_type: str = 'contact_added', trigger_config: Dict = None) -> Dict:
        """Create a new automation funnel"""
        try:
            automation = self.Automation(
                user_id=user_id,
                name=name,
                description=description,
                trigger_type=trigger_type,
                trigger_config=json.dumps(trigger_config) if trigger_config else None,
                status='draft'
            )
            
            self.db.session.add(automation)
            self.db.session.commit()
            
            return {
                'success': True,
                'automation': automation.to_dict(),
                'message': 'Automation created successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_automation_step(self, user_id: int, automation_id: int, 
                           step_type: str, step_config: Dict, 
                           delay_days: int = 0, delay_hours: int = 0,
                           order_index: int = None) -> Dict:
        """Add a step to an automation funnel"""
        try:
            automation = self.Automation.query.filter_by(
                id=automation_id,
                user_id=user_id
            ).first()
            
            if not automation:
                return {
                    'success': False,
                    'error': 'Automation not found'
                }
            
            # Get next order index if not provided
            if order_index is None:
                max_order = self.db.session.query(func.max(self.AutomationStep.order_index)).filter_by(
                    automation_id=automation_id
                ).scalar() or 0
                order_index = max_order + 1
            
            step = self.AutomationStep(
                automation_id=automation_id,
                step_type=step_type,
                step_config=json.dumps(step_config),
                delay_days=delay_days,
                delay_hours=delay_hours,
                order_index=order_index
            )
            
            self.db.session.add(step)
            self.db.session.commit()
            
            return {
                'success': True,
                'step': step.to_dict(),
                'message': 'Automation step added successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_automation_step(self, user_id: int, step_id: int, updates: Dict) -> Dict:
        """Update an automation step"""
        try:
            step = self.AutomationStep.query.join(self.Automation).filter(
                and_(
                    self.AutomationStep.id == step_id,
                    self.Automation.user_id == user_id
                )
            ).first()
            
            if not step:
                return {
                    'success': False,
                    'error': 'Automation step not found'
                }
            
            # Update fields
            for field, value in updates.items():
                if field == 'step_config' and isinstance(value, dict):
                    step.step_config = json.dumps(value)
                elif hasattr(step, field):
                    setattr(step, field, value)
            
            self.db.session.commit()
            
            return {
                'success': True,
                'step': step.to_dict(),
                'message': 'Automation step updated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_automation_step(self, user_id: int, step_id: int) -> Dict:
        """Delete an automation step"""
        try:
            step = self.AutomationStep.query.join(self.Automation).filter(
                and_(
                    self.AutomationStep.id == step_id,
                    self.Automation.user_id == user_id
                )
            ).first()
            
            if not step:
                return {
                    'success': False,
                    'error': 'Automation step not found'
                }
            
            automation_id = step.automation_id
            order_index = step.order_index
            
            self.db.session.delete(step)
            
            # Reorder remaining steps
            remaining_steps = self.AutomationStep.query.filter(
                and_(
                    self.AutomationStep.automation_id == automation_id,
                    self.AutomationStep.order_index > order_index
                )
            ).all()
            
            for remaining_step in remaining_steps:
                remaining_step.order_index -= 1
            
            self.db.session.commit()
            
            return {
                'success': True,
                'message': 'Automation step deleted successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def activate_automation(self, user_id: int, automation_id: int) -> Dict:
        """Activate an automation funnel"""
        try:
            automation = self.Automation.query.filter_by(
                id=automation_id,
                user_id=user_id
            ).first()
            
            if not automation:
                return {
                    'success': False,
                    'error': 'Automation not found'
                }
            
            # Validate automation has steps
            steps_count = self.AutomationStep.query.filter_by(
                automation_id=automation_id
            ).count()
            
            if steps_count == 0:
                return {
                    'success': False,
                    'error': 'Cannot activate automation without steps'
                }
            
            automation.status = 'active'
            automation.activated_at = datetime.utcnow()
            self.db.session.commit()
            
            return {
                'success': True,
                'automation': automation.to_dict(),
                'message': 'Automation activated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def deactivate_automation(self, user_id: int, automation_id: int) -> Dict:
        """Deactivate an automation funnel"""
        try:
            automation = self.Automation.query.filter_by(
                id=automation_id,
                user_id=user_id
            ).first()
            
            if not automation:
                return {
                    'success': False,
                    'error': 'Automation not found'
                }
            
            automation.status = 'inactive'
            self.db.session.commit()
            
            return {
                'success': True,
                'automation': automation.to_dict(),
                'message': 'Automation deactivated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def trigger_automation(self, user_id: int, contact_id: int, 
                          trigger_type: str, trigger_data: Dict = None) -> Dict:
        """Trigger automations for a contact based on trigger type"""
        try:
            # Find active automations with matching trigger
            automations = self.Automation.query.filter_by(
                user_id=user_id,
                trigger_type=trigger_type,
                status='active'
            ).all()
            
            triggered_count = 0
            
            for automation in automations:
                # Check if contact already has active triggers for this automation
                existing_trigger = self.AutomationTrigger.query.filter_by(
                    automation_id=automation.id,
                    contact_id=contact_id,
                    status='active'
                ).first()
                
                if existing_trigger:
                    continue  # Skip if already triggered
                
                # Create automation trigger
                automation_trigger = self.AutomationTrigger(
                    automation_id=automation.id,
                    contact_id=contact_id,
                    trigger_data=json.dumps(trigger_data) if trigger_data else None,
                    status='active',
                    triggered_at=datetime.utcnow()
                )
                
                self.db.session.add(automation_trigger)
                triggered_count += 1
            
            self.db.session.commit()
            
            return {
                'success': True,
                'triggered_count': triggered_count,
                'message': f'Triggered {triggered_count} automations'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_automation_steps(self) -> Dict:
        """Process pending automation steps (called by scheduler)"""
        try:
            current_time = datetime.utcnow()
            processed_count = 0
            
            # Find active automation triggers
            active_triggers = self.AutomationTrigger.query.filter_by(
                status='active'
            ).all()
            
            for trigger in active_triggers:
                automation = trigger.automation
                if automation.status != 'active':
                    continue
                
                # Get automation steps in order
                steps = self.AutomationStep.query.filter_by(
                    automation_id=automation.id
                ).order_by(self.AutomationStep.order_index).all()
                
                # Find next step to execute
                next_step = None
                for step in steps:
                    if step.order_index > trigger.current_step:
                        next_step = step
                        break
                
                if not next_step:
                    # Automation completed
                    trigger.status = 'completed'
                    trigger.completed_at = current_time
                    continue
                
                # Check if it's time to execute the step
                execution_time = trigger.triggered_at
                if trigger.current_step > 0:
                    # Add delay from previous steps
                    for step in steps:
                        if step.order_index <= trigger.current_step:
                            execution_time += timedelta(
                                days=step.delay_days,
                                hours=step.delay_hours
                            )
                
                execution_time += timedelta(
                    days=next_step.delay_days,
                    hours=next_step.delay_hours
                )
                
                if current_time >= execution_time:
                    # Execute the step
                    result = self._execute_automation_step(trigger, next_step)
                    if result['success']:
                        trigger.current_step = next_step.order_index
                        trigger.last_executed_at = current_time
                        processed_count += 1
            
            self.db.session.commit()
            
            return {
                'success': True,
                'processed_count': processed_count,
                'message': f'Processed {processed_count} automation steps'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_automation_step(self, trigger, step) -> Dict:
        """Execute a specific automation step"""
        try:
            step_config = json.loads(step.step_config) if step.step_config else {}
            
            if step.step_type == 'send_email':
                return self._execute_send_email_step(trigger, step_config)
            elif step.step_type == 'add_tag':
                return self._execute_add_tag_step(trigger, step_config)
            elif step.step_type == 'remove_tag':
                return self._execute_remove_tag_step(trigger, step_config)
            elif step.step_type == 'wait':
                return {'success': True, 'message': 'Wait step executed'}
            elif step.step_type == 'condition':
                return self._execute_condition_step(trigger, step_config)
            else:
                return {
                    'success': False,
                    'error': f'Unknown step type: {step.step_type}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_send_email_step(self, trigger, step_config) -> Dict:
        """Execute send email automation step"""
        try:
            contact = self.Contact.query.get(trigger.contact_id)
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            # Get email content from step config
            subject = step_config.get('subject', 'Automated Email')
            content = step_config.get('content', '')
            
            # Personalize content
            personalized_content = self._personalize_content(content, contact)
            personalized_subject = self._personalize_content(subject, contact)
            
            # Send email
            result = email_manager.send_email(
                to_email=contact.email,
                subject=personalized_subject,
                content=personalized_content
            )
            
            # Track the send
            if result['success']:
                campaign_send = self.CampaignSend(
                    campaign_id=None,  # This is an automation, not a campaign
                    contact_id=contact.id,
                    status='sent',
                    sent_at=datetime.utcnow()
                )
                self.db.session.add(campaign_send)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_add_tag_step(self, trigger, step_config) -> Dict:
        """Execute add tag automation step"""
        try:
            contact = self.Contact.query.get(trigger.contact_id)
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            tags_to_add = step_config.get('tags', [])
            existing_tags = json.loads(contact.tags) if contact.tags else []
            
            # Add new tags
            updated_tags = list(set(existing_tags + tags_to_add))
            contact.tags = json.dumps(updated_tags)
            
            return {
                'success': True,
                'message': f'Added tags: {", ".join(tags_to_add)}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_remove_tag_step(self, trigger, step_config) -> Dict:
        """Execute remove tag automation step"""
        try:
            contact = self.Contact.query.get(trigger.contact_id)
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            tags_to_remove = step_config.get('tags', [])
            existing_tags = json.loads(contact.tags) if contact.tags else []
            
            # Remove tags
            updated_tags = [tag for tag in existing_tags if tag not in tags_to_remove]
            contact.tags = json.dumps(updated_tags)
            
            return {
                'success': True,
                'message': f'Removed tags: {", ".join(tags_to_remove)}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_condition_step(self, trigger, step_config) -> Dict:
        """Execute condition automation step"""
        try:
            contact = self.Contact.query.get(trigger.contact_id)
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            condition_type = step_config.get('condition_type')
            condition_value = step_config.get('condition_value')
            
            # Simple condition checking (can be extended)
            if condition_type == 'has_tag':
                existing_tags = json.loads(contact.tags) if contact.tags else []
                condition_met = condition_value in existing_tags
            elif condition_type == 'email_domain':
                condition_met = contact.email.endswith(f'@{condition_value}')
            else:
                condition_met = True
            
            return {
                'success': True,
                'condition_met': condition_met,
                'message': f'Condition {condition_type} evaluated'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _personalize_content(self, content: str, contact) -> str:
        """Personalize content for a specific contact"""
        # Basic personalization - replace placeholders
        personalized = content
        
        if contact.name:
            personalized = personalized.replace('{{name}}', contact.name)
            personalized = personalized.replace('{{first_name}}', contact.name.split(' ')[0])
        else:
            personalized = personalized.replace('{{name}}', 'there')
            personalized = personalized.replace('{{first_name}}', 'there')
        
        personalized = personalized.replace('{{email}}', contact.email)
        
        # Add custom fields if available
        if contact.custom_fields:
            try:
                custom_fields = json.loads(contact.custom_fields)
                for field, value in custom_fields.items():
                    personalized = personalized.replace(f'{{{{{field}}}}}', str(value))
            except:
                pass
        
        return personalized
    
    def get_automations(self, user_id: int, page: int = 1, per_page: int = 25,
                       status: str = None) -> Dict:
        """Get automations with filtering and pagination"""
        try:
            query = self.Automation.query.filter_by(user_id=user_id)
            
            # Apply filters
            if status:
                query = query.filter(self.Automation.status == status)
            
            # Order by creation date (newest first)
            query = query.order_by(self.Automation.created_at.desc())
            
            # Get paginated results
            pagination = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            automations = []
            for automation in pagination.items:
                automation_dict = automation.to_dict()
                
                # Add steps count
                steps_count = self.AutomationStep.query.filter_by(
                    automation_id=automation.id
                ).count()
                automation_dict['steps_count'] = steps_count
                
                # Add active triggers count
                active_triggers = self.AutomationTrigger.query.filter_by(
                    automation_id=automation.id,
                    status='active'
                ).count()
                automation_dict['active_triggers'] = active_triggers
                
                automations.append(automation_dict)
            
            return {
                'success': True,
                'automations': automations,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': pagination.total,
                    'pages': pagination.pages,
                    'has_next': pagination.has_next,
                    'has_prev': pagination.has_prev
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_automation_steps(self, user_id: int, automation_id: int) -> Dict:
        """Get steps for a specific automation"""
        try:
            automation = self.Automation.query.filter_by(
                id=automation_id,
                user_id=user_id
            ).first()
            
            if not automation:
                return {
                    'success': False,
                    'error': 'Automation not found'
                }
            
            steps = self.AutomationStep.query.filter_by(
                automation_id=automation_id
            ).order_by(self.AutomationStep.order_index).all()
            
            return {
                'success': True,
                'automation': automation.to_dict(),
                'steps': [step.to_dict() for step in steps]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_automation_stats(self, user_id: int, automation_id: int) -> Dict:
        """Get statistics for a specific automation"""
        try:
            automation = self.Automation.query.filter_by(
                id=automation_id,
                user_id=user_id
            ).first()
            
            if not automation:
                return {
                    'success': False,
                    'error': 'Automation not found'
                }
            
            # Get trigger statistics
            total_triggers = self.AutomationTrigger.query.filter_by(
                automation_id=automation_id
            ).count()
            
            active_triggers = self.AutomationTrigger.query.filter_by(
                automation_id=automation_id,
                status='active'
            ).count()
            
            completed_triggers = self.AutomationTrigger.query.filter_by(
                automation_id=automation_id,
                status='completed'
            ).count()
            
            return {
                'success': True,
                'automation': automation.to_dict(),
                'stats': {
                    'total_triggers': total_triggers,
                    'active_triggers': active_triggers,
                    'completed_triggers': completed_triggers,
                    'completion_rate': (completed_triggers / total_triggers * 100) if total_triggers > 0 else 0
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

