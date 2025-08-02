import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from flask import current_app
from sqlalchemy import and_, or_, func, desc

class AnalyticsManager:
    """Advanced analytics and reporting system for email marketing"""
    
    def __init__(self, db, EmailEvent, Campaign, Contact, EmailTemplate, LandingPage, LandingPageSubmission):
        self.db = db
        self.EmailEvent = EmailEvent
        self.Campaign = Campaign
        self.Contact = Contact
        self.EmailTemplate = EmailTemplate
        self.LandingPage = LandingPage
        self.LandingPageSubmission = LandingPageSubmission
    
    def track_email_event(self, campaign_id: int, contact_id: int, event_type: str,
                         event_data: Dict = None, user_agent: str = None,
                         ip_address: str = None) -> Dict:
        """Track an email event (sent, opened, clicked, bounced, etc.)"""
        try:
            event = self.EmailEvent(
                campaign_id=campaign_id,
                contact_id=contact_id,
                event_type=event_type,
                event_data=json.dumps(event_data) if event_data else None,
                user_agent=user_agent,
                ip_address=ip_address,
                timestamp=datetime.utcnow()
            )
            
            self.db.session.add(event)
            self.db.session.commit()
            
            return {
                'success': True,
                'event_id': event.id,
                'message': 'Email event tracked successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_campaign_analytics(self, user_id: int, campaign_id: int,
                              date_range: int = 30) -> Dict:
        """Get comprehensive analytics for a specific campaign"""
        try:
            # Verify campaign ownership
            campaign = self.Campaign.query.filter_by(
                id=campaign_id,
                user_id=user_id
            ).first()
            
            if not campaign:
                return {
                    'success': False,
                    'error': 'Campaign not found'
                }
            
            # Date range filter
            start_date = datetime.utcnow() - timedelta(days=date_range)
            
            # Basic metrics
            total_sent = self.EmailEvent.query.filter_by(
                campaign_id=campaign_id,
                event_type='sent'
            ).count()
            
            total_delivered = self.EmailEvent.query.filter_by(
                campaign_id=campaign_id,
                event_type='delivered'
            ).count()
            
            total_opened = self.EmailEvent.query.filter_by(
                campaign_id=campaign_id,
                event_type='opened'
            ).count()
            
            unique_opens = self.db.session.query(
                func.count(func.distinct(self.EmailEvent.contact_id))
            ).filter_by(
                campaign_id=campaign_id,
                event_type='opened'
            ).scalar()
            
            total_clicked = self.EmailEvent.query.filter_by(
                campaign_id=campaign_id,
                event_type='clicked'
            ).count()
            
            unique_clicks = self.db.session.query(
                func.count(func.distinct(self.EmailEvent.contact_id))
            ).filter_by(
                campaign_id=campaign_id,
                event_type='clicked'
            ).scalar()
            
            total_bounced = self.EmailEvent.query.filter_by(
                campaign_id=campaign_id,
                event_type='bounced'
            ).count()
            
            total_unsubscribed = self.EmailEvent.query.filter_by(
                campaign_id=campaign_id,
                event_type='unsubscribed'
            ).count()
            
            # Calculate rates
            delivery_rate = (total_delivered / total_sent * 100) if total_sent > 0 else 0
            open_rate = (unique_opens / total_delivered * 100) if total_delivered > 0 else 0
            click_rate = (unique_clicks / total_delivered * 100) if total_delivered > 0 else 0
            bounce_rate = (total_bounced / total_sent * 100) if total_sent > 0 else 0
            unsubscribe_rate = (total_unsubscribed / total_delivered * 100) if total_delivered > 0 else 0
            
            # Click-to-open rate
            click_to_open_rate = (unique_clicks / unique_opens * 100) if unique_opens > 0 else 0
            
            # Events over time (daily breakdown)
            events_over_time = self.db.session.query(
                func.date(self.EmailEvent.timestamp).label('date'),
                self.EmailEvent.event_type,
                func.count(self.EmailEvent.id).label('count')
            ).filter(
                and_(
                    self.EmailEvent.campaign_id == campaign_id,
                    self.EmailEvent.timestamp >= start_date
                )
            ).group_by(
                func.date(self.EmailEvent.timestamp),
                self.EmailEvent.event_type
            ).order_by(
                func.date(self.EmailEvent.timestamp)
            ).all()
            
            # Top clicked links
            clicked_links = self.db.session.query(
                self.EmailEvent.event_data,
                func.count(self.EmailEvent.id).label('clicks')
            ).filter_by(
                campaign_id=campaign_id,
                event_type='clicked'
            ).group_by(
                self.EmailEvent.event_data
            ).order_by(
                desc(func.count(self.EmailEvent.id))
            ).limit(10).all()
            
            # Device and client analytics
            device_stats = self.db.session.query(
                func.json_extract(self.EmailEvent.event_data, '$.device').label('device'),
                func.count(self.EmailEvent.id).label('count')
            ).filter_by(
                campaign_id=campaign_id,
                event_type='opened'
            ).group_by(
                func.json_extract(self.EmailEvent.event_data, '$.device')
            ).all()
            
            # Geographic data
            geographic_stats = self.db.session.query(
                func.json_extract(self.EmailEvent.event_data, '$.country').label('country'),
                func.count(self.EmailEvent.id).label('count')
            ).filter_by(
                campaign_id=campaign_id,
                event_type='opened'
            ).group_by(
                func.json_extract(self.EmailEvent.event_data, '$.country')
            ).limit(10).all()
            
            return {
                'success': True,
                'campaign': campaign.to_dict(),
                'analytics': {
                    'overview': {
                        'total_sent': total_sent,
                        'total_delivered': total_delivered,
                        'total_opened': total_opened,
                        'unique_opens': unique_opens,
                        'total_clicked': total_clicked,
                        'unique_clicks': unique_clicks,
                        'total_bounced': total_bounced,
                        'total_unsubscribed': total_unsubscribed
                    },
                    'rates': {
                        'delivery_rate': round(delivery_rate, 2),
                        'open_rate': round(open_rate, 2),
                        'click_rate': round(click_rate, 2),
                        'bounce_rate': round(bounce_rate, 2),
                        'unsubscribe_rate': round(unsubscribe_rate, 2),
                        'click_to_open_rate': round(click_to_open_rate, 2)
                    },
                    'events_over_time': [
                        {
                            'date': event.date.isoformat(),
                            'event_type': event.event_type,
                            'count': event.count
                        }
                        for event in events_over_time
                    ],
                    'top_links': [
                        {
                            'url': json.loads(link.event_data).get('url', 'Unknown') if link.event_data else 'Unknown',
                            'clicks': link.clicks
                        }
                        for link in clicked_links
                    ],
                    'device_breakdown': [
                        {
                            'device': device.device or 'Unknown',
                            'count': device.count
                        }
                        for device in device_stats
                    ],
                    'geographic_breakdown': [
                        {
                            'country': geo.country or 'Unknown',
                            'count': geo.count
                        }
                        for geo in geographic_stats
                    ]
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_user_dashboard_analytics(self, user_id: int, date_range: int = 30) -> Dict:
        """Get overall analytics for user dashboard"""
        try:
            start_date = datetime.utcnow() - timedelta(days=date_range)
            
            # Get user's campaigns
            campaign_ids = [c.id for c in self.Campaign.query.filter_by(user_id=user_id).all()]
            
            if not campaign_ids:
                return {
                    'success': True,
                    'analytics': {
                        'overview': {
                            'total_campaigns': 0,
                            'total_contacts': 0,
                            'total_sent': 0,
                            'total_opened': 0,
                            'total_clicked': 0,
                            'avg_open_rate': 0,
                            'avg_click_rate': 0
                        },
                        'recent_activity': [],
                        'top_campaigns': [],
                        'contact_growth': [],
                        'engagement_trends': []
                    }
                }
            
            # Overall metrics
            total_campaigns = len(campaign_ids)
            total_contacts = self.Contact.query.filter_by(user_id=user_id).count()
            
            total_sent = self.EmailEvent.query.filter(
                and_(
                    self.EmailEvent.campaign_id.in_(campaign_ids),
                    self.EmailEvent.event_type == 'sent'
                )
            ).count()
            
            total_delivered = self.EmailEvent.query.filter(
                and_(
                    self.EmailEvent.campaign_id.in_(campaign_ids),
                    self.EmailEvent.event_type == 'delivered'
                )
            ).count()
            
            total_opened = self.EmailEvent.query.filter(
                and_(
                    self.EmailEvent.campaign_id.in_(campaign_ids),
                    self.EmailEvent.event_type == 'opened'
                )
            ).count()
            
            total_clicked = self.EmailEvent.query.filter(
                and_(
                    self.EmailEvent.campaign_id.in_(campaign_ids),
                    self.EmailEvent.event_type == 'clicked'
                )
            ).count()
            
            # Calculate average rates
            avg_open_rate = (total_opened / total_delivered * 100) if total_delivered > 0 else 0
            avg_click_rate = (total_clicked / total_delivered * 100) if total_delivered > 0 else 0
            
            # Recent activity (last 10 events)
            recent_events = self.db.session.query(
                self.EmailEvent,
                self.Campaign.name.label('campaign_name'),
                self.Contact.email.label('contact_email')
            ).join(
                self.Campaign, self.EmailEvent.campaign_id == self.Campaign.id
            ).join(
                self.Contact, self.EmailEvent.contact_id == self.Contact.id
            ).filter(
                self.Campaign.user_id == user_id
            ).order_by(
                desc(self.EmailEvent.timestamp)
            ).limit(10).all()
            
            # Top performing campaigns
            top_campaigns = self.db.session.query(
                self.Campaign.id,
                self.Campaign.name,
                func.count(func.distinct(
                    func.case(
                        [(self.EmailEvent.event_type == 'opened', self.EmailEvent.contact_id)],
                        else_=None
                    )
                )).label('unique_opens'),
                func.count(func.distinct(
                    func.case(
                        [(self.EmailEvent.event_type == 'delivered', self.EmailEvent.contact_id)],
                        else_=None
                    )
                )).label('delivered')
            ).join(
                self.EmailEvent, self.Campaign.id == self.EmailEvent.campaign_id
            ).filter(
                self.Campaign.user_id == user_id
            ).group_by(
                self.Campaign.id, self.Campaign.name
            ).order_by(
                desc('unique_opens')
            ).limit(5).all()
            
            # Contact growth over time
            contact_growth = self.db.session.query(
                func.date(self.Contact.created_at).label('date'),
                func.count(self.Contact.id).label('new_contacts')
            ).filter(
                and_(
                    self.Contact.user_id == user_id,
                    self.Contact.created_at >= start_date
                )
            ).group_by(
                func.date(self.Contact.created_at)
            ).order_by(
                func.date(self.Contact.created_at)
            ).all()
            
            # Engagement trends (opens and clicks over time)
            engagement_trends = self.db.session.query(
                func.date(self.EmailEvent.timestamp).label('date'),
                func.sum(
                    func.case(
                        [(self.EmailEvent.event_type == 'opened', 1)],
                        else_=0
                    )
                ).label('opens'),
                func.sum(
                    func.case(
                        [(self.EmailEvent.event_type == 'clicked', 1)],
                        else_=0
                    )
                ).label('clicks')
            ).filter(
                and_(
                    self.EmailEvent.campaign_id.in_(campaign_ids),
                    self.EmailEvent.timestamp >= start_date
                )
            ).group_by(
                func.date(self.EmailEvent.timestamp)
            ).order_by(
                func.date(self.EmailEvent.timestamp)
            ).all()
            
            # Landing page analytics
            landing_page_stats = self.db.session.query(
                self.LandingPage.name,
                self.LandingPage.total_views,
                self.LandingPage.total_submissions
            ).filter_by(
                user_id=user_id
            ).order_by(
                desc(self.LandingPage.total_views)
            ).limit(5).all()
            
            return {
                'success': True,
                'analytics': {
                    'overview': {
                        'total_campaigns': total_campaigns,
                        'total_contacts': total_contacts,
                        'total_sent': total_sent,
                        'total_opened': total_opened,
                        'total_clicked': total_clicked,
                        'avg_open_rate': round(avg_open_rate, 2),
                        'avg_click_rate': round(avg_click_rate, 2)
                    },
                    'recent_activity': [
                        {
                            'event_type': event.EmailEvent.event_type,
                            'campaign_name': event.campaign_name,
                            'contact_email': event.contact_email,
                            'timestamp': event.EmailEvent.timestamp.isoformat()
                        }
                        for event in recent_events
                    ],
                    'top_campaigns': [
                        {
                            'id': campaign.id,
                            'name': campaign.name,
                            'unique_opens': campaign.unique_opens,
                            'delivered': campaign.delivered,
                            'open_rate': round((campaign.unique_opens / campaign.delivered * 100) if campaign.delivered > 0 else 0, 2)
                        }
                        for campaign in top_campaigns
                    ],
                    'contact_growth': [
                        {
                            'date': growth.date.isoformat(),
                            'new_contacts': growth.new_contacts
                        }
                        for growth in contact_growth
                    ],
                    'engagement_trends': [
                        {
                            'date': trend.date.isoformat(),
                            'opens': trend.opens,
                            'clicks': trend.clicks
                        }
                        for trend in engagement_trends
                    ],
                    'landing_pages': [
                        {
                            'name': page.name,
                            'views': page.total_views or 0,
                            'submissions': page.total_submissions or 0,
                            'conversion_rate': round((page.total_submissions / page.total_views * 100) if page.total_views and page.total_views > 0 else 0, 2)
                        }
                        for page in landing_page_stats
                    ]
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_contact_analytics(self, user_id: int, contact_id: int) -> Dict:
        """Get analytics for a specific contact"""
        try:
            # Verify contact ownership
            contact = self.Contact.query.filter_by(
                id=contact_id,
                user_id=user_id
            ).first()
            
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            # Get all events for this contact
            events = self.db.session.query(
                self.EmailEvent,
                self.Campaign.name.label('campaign_name')
            ).join(
                self.Campaign, self.EmailEvent.campaign_id == self.Campaign.id
            ).filter(
                and_(
                    self.EmailEvent.contact_id == contact_id,
                    self.Campaign.user_id == user_id
                )
            ).order_by(
                desc(self.EmailEvent.timestamp)
            ).all()
            
            # Calculate engagement metrics
            total_emails_received = len([e for e in events if e.EmailEvent.event_type == 'delivered'])
            total_opens = len([e for e in events if e.EmailEvent.event_type == 'opened'])
            total_clicks = len([e for e in events if e.EmailEvent.event_type == 'clicked'])
            
            engagement_score = 0
            if total_emails_received > 0:
                open_rate = total_opens / total_emails_received
                click_rate = total_clicks / total_emails_received
                engagement_score = (open_rate * 0.6 + click_rate * 0.4) * 100
            
            # Get campaign participation
            campaigns_participated = self.db.session.query(
                self.Campaign.name,
                func.count(self.EmailEvent.id).label('event_count')
            ).join(
                self.EmailEvent, self.Campaign.id == self.EmailEvent.campaign_id
            ).filter(
                and_(
                    self.EmailEvent.contact_id == contact_id,
                    self.Campaign.user_id == user_id
                )
            ).group_by(
                self.Campaign.id, self.Campaign.name
            ).all()
            
            return {
                'success': True,
                'contact': contact.to_dict(),
                'analytics': {
                    'engagement_summary': {
                        'total_emails_received': total_emails_received,
                        'total_opens': total_opens,
                        'total_clicks': total_clicks,
                        'engagement_score': round(engagement_score, 2)
                    },
                    'event_history': [
                        {
                            'event_type': event.EmailEvent.event_type,
                            'campaign_name': event.campaign_name,
                            'timestamp': event.EmailEvent.timestamp.isoformat(),
                            'event_data': json.loads(event.EmailEvent.event_data) if event.EmailEvent.event_data else None
                        }
                        for event in events
                    ],
                    'campaign_participation': [
                        {
                            'campaign_name': campaign.name,
                            'event_count': campaign.event_count
                        }
                        for campaign in campaigns_participated
                    ]
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_comparative_analytics(self, user_id: int, campaign_ids: List[int],
                                 date_range: int = 30) -> Dict:
        """Compare analytics across multiple campaigns"""
        try:
            # Verify campaign ownership
            campaigns = self.Campaign.query.filter(
                and_(
                    self.Campaign.id.in_(campaign_ids),
                    self.Campaign.user_id == user_id
                )
            ).all()
            
            if not campaigns:
                return {
                    'success': False,
                    'error': 'No valid campaigns found'
                }
            
            comparison_data = []
            
            for campaign in campaigns:
                # Get basic metrics for each campaign
                sent = self.EmailEvent.query.filter_by(
                    campaign_id=campaign.id,
                    event_type='sent'
                ).count()
                
                delivered = self.EmailEvent.query.filter_by(
                    campaign_id=campaign.id,
                    event_type='delivered'
                ).count()
                
                opened = self.db.session.query(
                    func.count(func.distinct(self.EmailEvent.contact_id))
                ).filter_by(
                    campaign_id=campaign.id,
                    event_type='opened'
                ).scalar()
                
                clicked = self.db.session.query(
                    func.count(func.distinct(self.EmailEvent.contact_id))
                ).filter_by(
                    campaign_id=campaign.id,
                    event_type='clicked'
                ).scalar()
                
                bounced = self.EmailEvent.query.filter_by(
                    campaign_id=campaign.id,
                    event_type='bounced'
                ).count()
                
                # Calculate rates
                delivery_rate = (delivered / sent * 100) if sent > 0 else 0
                open_rate = (opened / delivered * 100) if delivered > 0 else 0
                click_rate = (clicked / delivered * 100) if delivered > 0 else 0
                bounce_rate = (bounced / sent * 100) if sent > 0 else 0
                
                comparison_data.append({
                    'campaign_id': campaign.id,
                    'campaign_name': campaign.name,
                    'sent': sent,
                    'delivered': delivered,
                    'opened': opened,
                    'clicked': clicked,
                    'bounced': bounced,
                    'delivery_rate': round(delivery_rate, 2),
                    'open_rate': round(open_rate, 2),
                    'click_rate': round(click_rate, 2),
                    'bounce_rate': round(bounce_rate, 2)
                })
            
            return {
                'success': True,
                'comparison': comparison_data
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def export_analytics_report(self, user_id: int, report_type: str = 'overview',
                               date_range: int = 30, format: str = 'json') -> Dict:
        """Export analytics data in various formats"""
        try:
            if report_type == 'overview':
                data = self.get_user_dashboard_analytics(user_id, date_range)
            elif report_type == 'campaigns':
                # Get all campaigns for user
                campaigns = self.Campaign.query.filter_by(user_id=user_id).all()
                campaign_data = []
                
                for campaign in campaigns:
                    campaign_analytics = self.get_campaign_analytics(user_id, campaign.id, date_range)
                    if campaign_analytics['success']:
                        campaign_data.append(campaign_analytics['analytics'])
                
                data = {
                    'success': True,
                    'campaigns': campaign_data
                }
            else:
                return {
                    'success': False,
                    'error': 'Invalid report type'
                }
            
            if not data['success']:
                return data
            
            # For now, return JSON format
            # In a real implementation, you might generate CSV, PDF, etc.
            return {
                'success': True,
                'report_data': data,
                'format': format,
                'generated_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

