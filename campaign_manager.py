import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from flask import current_app
from sqlalchemy import and_, or_, func
from email_service import email_manager

class CampaignManager:
    """Advanced campaign management system"""
    
    def __init__(self, db, Campaign, Contact, CampaignSend, EmailTemplate):
        self.db = db
        self.Campaign = Campaign
        self.Contact = Contact
        self.CampaignSend = CampaignSend
        self.EmailTemplate = EmailTemplate
    
    def create_campaign(self, user_id: int, name: str, subject: str, 
                       content: str, campaign_type: str = 'regular',
                       template_id: int = None) -> Dict:
        """Create a new email campaign"""
        try:
            campaign = self.Campaign(
                user_id=user_id,
                name=name,
                subject=subject,
                content=content,
                campaign_type=campaign_type,
                template_id=template_id,
                status='draft'
            )
            
            self.db.session.add(campaign)
            self.db.session.commit()
            
            return {
                'success': True,
                'campaign': campaign.to_dict(),
                'message': 'Campaign created successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_campaign(self, user_id: int, campaign_id: int, 
                       updates: Dict) -> Dict:
        """Update an existing campaign"""
        try:
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            # Don't allow updates to sent campaigns
            if campaign.status == 'sent':
                return {
                    'success': False,
                    'error': 'Cannot update sent campaigns'
                }
            
            # Update fields
            for field, value in updates.items():
                if hasattr(campaign, field):
                    setattr(campaign, field, value)
            
            campaign.updated_at = datetime.utcnow()
            self.db.session.commit()
            
            return {
                'success': True,
                'campaign': campaign.to_dict(),
                'message': 'Campaign updated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_campaign(self, user_id: int, campaign_id: int) -> Dict:
        """Delete a campaign"""
        try:
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            # Don't allow deletion of sent campaigns
            if campaign.status == 'sent':
                return {
                    'success': False,
                    'error': 'Cannot delete sent campaigns'
                }
            
            self.db.session.delete(campaign)
            self.db.session.commit()
            
            return {
                'success': True,
                'message': 'Campaign deleted successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def schedule_campaign(self, user_id: int, campaign_id: int, 
                         scheduled_at: datetime, contact_ids: List[int] = None) -> Dict:
        """Schedule a campaign for future sending"""
        try:
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            if campaign.status not in ['draft', 'scheduled']:
                return {
                    'success': False,
                    'error': 'Campaign cannot be scheduled in current status'
                }
            
            # Validate scheduled time is in the future
            if scheduled_at <= datetime.utcnow():
                return {
                    'success': False,
                    'error': 'Scheduled time must be in the future'
                }
            
            # Get contacts to send to
            if contact_ids:
                contacts = self.Contact.query.filter(
                    and_(
                        self.Contact.user_id == user_id,
                        self.Contact.id.in_(contact_ids),
                        self.Contact.status == 'active'
                    )
                ).all()
            else:
                # Send to all active contacts if no specific list provided
                contacts = self.Contact.query.filter_by(
                    user_id=user_id,
                    status='active'
                ).all()
            
            if not contacts:
                return {
                    'success': False,
                    'error': 'No active contacts found to send to'
                }
            
            # Update campaign
            campaign.scheduled_at = scheduled_at
            campaign.status = 'scheduled'
            
            # Create campaign send records
            for contact in contacts:
                campaign_send = self.CampaignSend(
                    campaign_id=campaign.id,
                    contact_id=contact.id,
                    status='scheduled'
                )
                self.db.session.add(campaign_send)
            
            self.db.session.commit()
            
            return {
                'success': True,
                'campaign': campaign.to_dict(),
                'recipient_count': len(contacts),
                'message': f'Campaign scheduled for {scheduled_at} to {len(contacts)} contacts'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_campaign_now(self, user_id: int, campaign_id: int, 
                         contact_ids: List[int] = None) -> Dict:
        """Send a campaign immediately"""
        try:
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            if campaign.status not in ['draft', 'scheduled']:
                return {
                    'success': False,
                    'error': 'Campaign cannot be sent in current status'
                }
            
            # Get contacts to send to
            if contact_ids:
                contacts = self.Contact.query.filter(
                    and_(
                        self.Contact.user_id == user_id,
                        self.Contact.id.in_(contact_ids),
                        self.Contact.status == 'active'
                    )
                ).all()
            else:
                contacts = self.Contact.query.filter_by(
                    user_id=user_id,
                    status='active'
                ).all()
            
            if not contacts:
                return {
                    'success': False,
                    'error': 'No active contacts found to send to'
                }
            
            # Update campaign status
            campaign.status = 'sending'
            campaign.sent_at = datetime.utcnow()
            
            # Send emails and track results
            sent_count = 0
            failed_count = 0
            
            for contact in contacts:
                try:
                    # Personalize content (basic implementation)
                    personalized_content = self._personalize_content(
                        campaign.content, 
                        contact
                    )
                    
                    # Send email
                    result = email_manager.send_email(
                        to_email=contact.email,
                        subject=campaign.subject,
                        content=personalized_content
                    )
                    
                    # Create campaign send record
                    campaign_send = self.CampaignSend(
                        campaign_id=campaign.id,
                        contact_id=contact.id,
                        status='sent' if result['success'] else 'failed',
                        sent_at=datetime.utcnow()
                    )
                    self.db.session.add(campaign_send)
                    
                    if result['success']:
                        sent_count += 1
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    # Log error and continue with next contact
                    campaign_send = self.CampaignSend(
                        campaign_id=campaign.id,
                        contact_id=contact.id,
                        status='failed',
                        sent_at=datetime.utcnow()
                    )
                    self.db.session.add(campaign_send)
                    failed_count += 1
            
            # Update campaign status
            campaign.status = 'sent'
            self.db.session.commit()
            
            return {
                'success': True,
                'campaign': campaign.to_dict(),
                'sent_count': sent_count,
                'failed_count': failed_count,
                'total_recipients': len(contacts),
                'message': f'Campaign sent to {sent_count} contacts with {failed_count} failures'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_campaign_stats(self, user_id: int, campaign_id: int) -> Dict:
        """Get detailed campaign statistics"""
        try:
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            # Get send statistics
            sends = self.CampaignSend.query.filter_by(campaign_id=campaign_id).all()
            
            stats = {
                'total_sent': len([s for s in sends if s.status == 'sent']),
                'total_delivered': len([s for s in sends if s.delivered_at]),
                'total_opened': len([s for s in sends if s.opened_at]),
                'total_clicked': len([s for s in sends if s.clicked_at]),
                'total_unsubscribed': len([s for s in sends if s.unsubscribed_at]),
                'total_failed': len([s for s in sends if s.status == 'failed']),
                'total_bounced': len([s for s in sends if s.status == 'bounced'])
            }
            
            # Calculate rates
            if stats['total_sent'] > 0:
                stats['delivery_rate'] = (stats['total_delivered'] / stats['total_sent']) * 100
                stats['open_rate'] = (stats['total_opened'] / stats['total_sent']) * 100
                stats['click_rate'] = (stats['total_clicked'] / stats['total_sent']) * 100
                stats['unsubscribe_rate'] = (stats['total_unsubscribed'] / stats['total_sent']) * 100
            else:
                stats.update({
                    'delivery_rate': 0,
                    'open_rate': 0,
                    'click_rate': 0,
                    'unsubscribe_rate': 0
                })
            
            return {
                'success': True,
                'campaign': campaign.to_dict(),
                'stats': stats
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_campaigns(self, user_id: int, page: int = 1, per_page: int = 25,
                     status: str = None, campaign_type: str = None) -> Dict:
        """Get campaigns with filtering and pagination"""
        try:
            query = self.Campaign.query.filter_by(user_id=user_id)
            
            # Apply filters
            if status:
                query = query.filter(self.Campaign.status == status)
            
            if campaign_type:
                query = query.filter(self.Campaign.campaign_type == campaign_type)
            
            # Order by creation date (newest first)
            query = query.order_by(self.Campaign.created_at.desc())
            
            # Get paginated results
            pagination = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            campaigns = []
            for campaign in pagination.items:
                campaign_dict = campaign.to_dict()
                
                # Add basic stats
                sends_count = self.CampaignSend.query.filter_by(
                    campaign_id=campaign.id
                ).count()
                campaign_dict['recipient_count'] = sends_count
                
                campaigns.append(campaign_dict)
            
            return {
                'success': True,
                'campaigns': campaigns,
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
    
    def duplicate_campaign(self, user_id: int, campaign_id: int, 
                          new_name: str = None) -> Dict:
        """Duplicate an existing campaign"""
        try:
            original = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not original:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            # Create duplicate
            duplicate_name = new_name or f"{original.name} (Copy)"
            
            duplicate = self.Campaign(
                user_id=user_id,
                name=duplicate_name,
                subject=original.subject,
                content=original.content,
                campaign_type=original.campaign_type,
                template_id=original.template_id,
                status='draft'
            )
            
            self.db.session.add(duplicate)
            self.db.session.commit()
            
            return {
                'success': True,
                'campaign': duplicate.to_dict(),
                'message': 'Campaign duplicated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def _personalize_content(self, content: str, contact) -> str:
        """Personalize email content for a specific contact"""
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
    
    def test_send_campaign(self, user_id: int, campaign_id: int, 
                          test_email: str) -> Dict:
        """Send a test email for a campaign"""
        try:
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            # Create a mock contact for testing
            class MockContact:
                def __init__(self, email):
                    self.email = email
                    self.name = 'Test User'
                    self.custom_fields = None
            
            mock_contact = MockContact(test_email)
            
            # Personalize content
            personalized_content = self._personalize_content(
                campaign.content, 
                mock_contact
            )
            
            # Send test email
            result = email_manager.send_email(
                to_email=test_email,
                subject=f"[TEST] {campaign.subject}",
                content=personalized_content
            )
            
            if result['success']:
                return {
                    'success': True,
                    'message': f'Test email sent to {test_email}'
                }
            else:
                return {
                    'success': False,
                    'error': f'Failed to send test email: {result.get("error", "Unknown error")}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

