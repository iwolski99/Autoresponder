import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from flask import current_app

class TemplateManager:
    """Advanced email template management system"""
    
    def __init__(self, db, EmailTemplate):
        self.db = db
        self.EmailTemplate = EmailTemplate
    
    def create_template(self, user_id: int, name: str, subject: str = None,
                       content: str = None, template_type: str = 'custom',
                       category: str = 'general') -> Dict:
        """Create a new email template"""
        try:
            # Get default content based on template type
            if not content:
                content = self._get_default_template_content(template_type)
            
            template = self.EmailTemplate(
                user_id=user_id,
                name=name,
                subject=subject or f"Subject for {name}",
                content=content,
                template_type=template_type,
                category=category,
                status='draft'
            )
            
            self.db.session.add(template)
            self.db.session.commit()
            
            return {
                'success': True,
                'template': template.to_dict(),
                'message': 'Email template created successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_template(self, user_id: int, template_id: int, updates: Dict) -> Dict:
        """Update an email template"""
        try:
            template = self.EmailTemplate.query.filter_by(
                id=template_id,
                user_id=user_id
            ).first()
            
            if not template:
                return {
                    'success': False,
                    'error': 'Email template not found'
                }
            
            # Update fields
            for field, value in updates.items():
                if hasattr(template, field):
                    setattr(template, field, value)
            
            template.updated_at = datetime.utcnow()
            self.db.session.commit()
            
            return {
                'success': True,
                'template': template.to_dict(),
                'message': 'Email template updated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_template(self, user_id: int, template_id: int) -> Dict:
        """Delete an email template"""
        try:
            template = self.EmailTemplate.query.filter_by(
                id=template_id,
                user_id=user_id
            ).first()
            
            if not template:
                return {
                    'success': False,
                    'error': 'Email template not found'
                }
            
            self.db.session.delete(template)
            self.db.session.commit()
            
            return {
                'success': True,
                'message': 'Email template deleted successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def duplicate_template(self, user_id: int, template_id: int, new_name: str = None) -> Dict:
        """Duplicate an email template"""
        try:
            original_template = self.EmailTemplate.query.filter_by(
                id=template_id,
                user_id=user_id
            ).first()
            
            if not original_template:
                return {
                    'success': False,
                    'error': 'Email template not found'
                }
            
            # Create duplicate
            duplicate_name = new_name or f"{original_template.name} (Copy)"
            
            duplicate_template = self.EmailTemplate(
                user_id=user_id,
                name=duplicate_name,
                subject=f"{original_template.subject} (Copy)",
                content=original_template.content,
                template_type=original_template.template_type,
                category=original_template.category,
                status='draft'
            )
            
            self.db.session.add(duplicate_template)
            self.db.session.commit()
            
            return {
                'success': True,
                'template': duplicate_template.to_dict(),
                'message': 'Email template duplicated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_templates(self, user_id: int, page: int = 1, per_page: int = 25,
                     category: str = None, template_type: str = None,
                     search: str = None) -> Dict:
        """Get email templates with filtering and pagination"""
        try:
            query = self.EmailTemplate.query.filter_by(user_id=user_id)
            
            # Apply filters
            if category:
                query = query.filter(self.EmailTemplate.category == category)
            
            if template_type:
                query = query.filter(self.EmailTemplate.template_type == template_type)
            
            if search:
                search_term = f"%{search}%"
                query = query.filter(
                    self.EmailTemplate.name.ilike(search_term) |
                    self.EmailTemplate.subject.ilike(search_term)
                )
            
            # Order by creation date (newest first)
            query = query.order_by(self.EmailTemplate.created_at.desc())
            
            # Get paginated results
            pagination = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            templates = [template.to_dict() for template in pagination.items]
            
            return {
                'success': True,
                'templates': templates,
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
    
    def get_template(self, user_id: int, template_id: int) -> Dict:
        """Get a specific email template"""
        try:
            template = self.EmailTemplate.query.filter_by(
                id=template_id,
                user_id=user_id
            ).first()
            
            if not template:
                return {
                    'success': False,
                    'error': 'Email template not found'
                }
            
            return {
                'success': True,
                'template': template.to_dict()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_template_categories(self, user_id: int) -> Dict:
        """Get all template categories for a user"""
        try:
            categories = self.db.session.query(
                self.EmailTemplate.category,
                self.db.func.count(self.EmailTemplate.id).label('count')
            ).filter_by(
                user_id=user_id
            ).group_by(
                self.EmailTemplate.category
            ).all()
            
            category_list = [
                {
                    'name': category.category,
                    'count': category.count
                }
                for category in categories
            ]
            
            return {
                'success': True,
                'categories': category_list
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def preview_template(self, user_id: int, template_id: int, 
                        contact_data: Dict = None) -> Dict:
        """Preview a template with personalized content"""
        try:
            template = self.EmailTemplate.query.filter_by(
                id=template_id,
                user_id=user_id
            ).first()
            
            if not template:
                return {
                    'success': False,
                    'error': 'Email template not found'
                }
            
            # Personalize content
            personalized_subject = self._personalize_content(
                template.subject, 
                contact_data or {}
            )
            personalized_content = self._personalize_content(
                template.content, 
                contact_data or {}
            )
            
            return {
                'success': True,
                'preview': {
                    'subject': personalized_subject,
                    'content': personalized_content,
                    'template_name': template.name
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_predefined_templates(self) -> Dict:
        """Get predefined template options"""
        try:
            predefined_templates = [
                {
                    'id': 'welcome',
                    'name': 'Welcome Email',
                    'description': 'Welcome new subscribers to your list',
                    'category': 'onboarding',
                    'preview_image': '/templates/welcome-preview.jpg'
                },
                {
                    'id': 'newsletter',
                    'name': 'Newsletter',
                    'description': 'Regular newsletter template with sections',
                    'category': 'newsletter',
                    'preview_image': '/templates/newsletter-preview.jpg'
                },
                {
                    'id': 'promotion',
                    'name': 'Promotional Email',
                    'description': 'Promote products or special offers',
                    'category': 'marketing',
                    'preview_image': '/templates/promotion-preview.jpg'
                },
                {
                    'id': 'announcement',
                    'name': 'Announcement',
                    'description': 'Share important news or updates',
                    'category': 'communication',
                    'preview_image': '/templates/announcement-preview.jpg'
                },
                {
                    'id': 'event',
                    'name': 'Event Invitation',
                    'description': 'Invite subscribers to events or webinars',
                    'category': 'events',
                    'preview_image': '/templates/event-preview.jpg'
                },
                {
                    'id': 'survey',
                    'name': 'Survey Request',
                    'description': 'Request feedback from your audience',
                    'category': 'feedback',
                    'preview_image': '/templates/survey-preview.jpg'
                }
            ]
            
            return {
                'success': True,
                'templates': predefined_templates
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_from_predefined(self, user_id: int, template_id: str, 
                              name: str, customizations: Dict = None) -> Dict:
        """Create a template from a predefined template"""
        try:
            # Get predefined template content
            content = self._get_predefined_template_content(template_id)
            
            if not content:
                return {
                    'success': False,
                    'error': 'Predefined template not found'
                }
            
            # Apply customizations
            if customizations:
                content = self._apply_customizations(content, customizations)
            
            # Create the template
            result = self.create_template(
                user_id=user_id,
                name=name,
                subject=content['subject'],
                content=content['html'],
                template_type='predefined',
                category=content['category']
            )
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_default_template_content(self, template_type: str) -> str:
        """Get default HTML content for different template types"""
        templates = {
            'blank': '''
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                <h1 style="color: #333; text-align: center;">Your Email Title</h1>
                <p style="color: #666; line-height: 1.6;">
                    Start writing your email content here. You can add images, links, and formatting.
                </p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="#" style="background: #007cba; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px;">
                        Call to Action
                    </a>
                </div>
                <p style="color: #999; font-size: 12px; text-align: center;">
                    You received this email because you subscribed to our newsletter.
                </p>
            </div>
            ''',
            'newsletter': '''
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f8f9fa;">
                <div style="background: #007cba; color: white; padding: 20px; text-align: center;">
                    <h1 style="margin: 0;">{{company_name}} Newsletter</h1>
                    <p style="margin: 5px 0 0 0; opacity: 0.9;">{{current_date}}</p>
                </div>
                <div style="padding: 30px 20px; background: white;">
                    <h2 style="color: #333; border-bottom: 2px solid #007cba; padding-bottom: 10px;">
                        Featured Article
                    </h2>
                    <p style="color: #666; line-height: 1.6;">
                        Your main article content goes here. This is where you can share your most important news or insights.
                    </p>
                    <a href="#" style="color: #007cba; text-decoration: none; font-weight: bold;">
                        Read More →
                    </a>
                </div>
                <div style="padding: 0 20px 30px; background: white;">
                    <h3 style="color: #333;">Quick Updates</h3>
                    <ul style="color: #666; line-height: 1.6;">
                        <li>Update item 1</li>
                        <li>Update item 2</li>
                        <li>Update item 3</li>
                    </ul>
                </div>
                <div style="background: #f8f9fa; padding: 20px; text-align: center; color: #999; font-size: 12px;">
                    <p>© {{current_year}} {{company_name}}. All rights reserved.</p>
                    <p>
                        <a href="#" style="color: #999;">Unsubscribe</a> | 
                        <a href="#" style="color: #999;">Update Preferences</a>
                    </p>
                </div>
            </div>
            '''
        }
        
        return templates.get(template_type, templates['blank'])
    
    def _get_predefined_template_content(self, template_id: str) -> Dict:
        """Get content for predefined templates"""
        templates = {
            'welcome': {
                'subject': 'Welcome to {{company_name}}!',
                'category': 'onboarding',
                'html': '''
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                    <div style="text-align: center; margin-bottom: 30px;">
                        <h1 style="color: #333; font-size: 28px; margin-bottom: 10px;">
                            Welcome to {{company_name}}!
                        </h1>
                        <p style="color: #666; font-size: 18px;">
                            We're excited to have you join our community, {{first_name}}!
                        </p>
                    </div>
                    
                    <div style="background: #f8f9fa; padding: 25px; border-radius: 8px; margin-bottom: 25px;">
                        <h2 style="color: #333; margin-top: 0;">What's Next?</h2>
                        <ul style="color: #666; line-height: 1.8;">
                            <li>Check out our getting started guide</li>
                            <li>Explore our latest features</li>
                            <li>Connect with our community</li>
                        </ul>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="#" style="background: #28a745; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                            Get Started
                        </a>
                    </div>
                    
                    <p style="color: #666; line-height: 1.6;">
                        If you have any questions, feel free to reply to this email or contact our support team.
                    </p>
                    
                    <p style="color: #666; margin-top: 30px;">
                        Best regards,<br>
                        The {{company_name}} Team
                    </p>
                </div>
                '''
            },
            'newsletter': {
                'subject': '{{company_name}} Newsletter - {{current_date}}',
                'category': 'newsletter',
                'html': '''
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px 20px; text-align: center;">
                        <h1 style="margin: 0; font-size: 24px;">{{company_name}} Newsletter</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9;">{{current_date}}</p>
                    </div>
                    
                    <div style="padding: 30px 20px;">
                        <h2 style="color: #333; font-size: 22px; margin-bottom: 15px;">
                            📰 This Week's Highlights
                        </h2>
                        <p style="color: #666; line-height: 1.7; margin-bottom: 20px;">
                            Here are the most important updates and insights from this week.
                        </p>
                        
                        <div style="border-left: 4px solid #667eea; padding-left: 20px; margin: 25px 0;">
                            <h3 style="color: #333; margin-top: 0;">Featured Article</h3>
                            <p style="color: #666; line-height: 1.6;">
                                Your featured content goes here. This could be your latest blog post, product update, or industry insight.
                            </p>
                            <a href="#" style="color: #667eea; text-decoration: none; font-weight: bold;">
                                Read Full Article →
                            </a>
                        </div>
                        
                        <h3 style="color: #333; margin-top: 30px;">🔥 Quick Updates</h3>
                        <ul style="color: #666; line-height: 1.8; padding-left: 20px;">
                            <li>Product feature update #1</li>
                            <li>Community highlight or achievement</li>
                            <li>Upcoming event or webinar</li>
                        </ul>
                        
                        <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 30px 0; text-align: center;">
                            <h3 style="color: #333; margin-top: 0;">💡 Tip of the Week</h3>
                            <p style="color: #666; line-height: 1.6; margin-bottom: 15px;">
                                Share a valuable tip, trick, or insight that your subscribers will find useful.
                            </p>
                        </div>
                    </div>
                    
                    <div style="background: #f8f9fa; padding: 25px 20px; text-align: center;">
                        <p style="color: #999; font-size: 14px; margin: 0 0 10px 0;">
                            © {{current_year}} {{company_name}}. All rights reserved.
                        </p>
                        <p style="color: #999; font-size: 12px; margin: 0;">
                            <a href="#" style="color: #999; text-decoration: none;">Unsubscribe</a> | 
                            <a href="#" style="color: #999; text-decoration: none;">Update Preferences</a>
                        </p>
                    </div>
                </div>
                '''
            },
            'promotion': {
                'subject': '🎉 Special Offer Just for You, {{first_name}}!',
                'category': 'marketing',
                'html': '''
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
                    <div style="background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); color: white; padding: 40px 20px; text-align: center;">
                        <h1 style="margin: 0; font-size: 32px; font-weight: bold;">🎉 Special Offer!</h1>
                        <p style="margin: 15px 0 0 0; font-size: 18px; opacity: 0.95;">
                            Exclusive deal for {{first_name}}
                        </p>
                    </div>
                    
                    <div style="padding: 40px 20px; text-align: center;">
                        <h2 style="color: #333; font-size: 28px; margin-bottom: 20px;">
                            Save 50% on Premium Features
                        </h2>
                        <p style="color: #666; font-size: 18px; line-height: 1.6; margin-bottom: 30px;">
                            For a limited time, get access to all premium features at half the price. 
                            This exclusive offer expires in 48 hours!
                        </p>
                        
                        <div style="background: #fff3cd; border: 2px dashed #ffc107; padding: 25px; border-radius: 10px; margin: 30px 0;">
                            <h3 style="color: #856404; margin-top: 0; font-size: 24px;">
                                Use Code: SAVE50
                            </h3>
                            <p style="color: #856404; margin-bottom: 0; font-size: 16px;">
                                Valid until {{expiry_date}}
                            </p>
                        </div>
                        
                        <div style="margin: 40px 0;">
                            <a href="#" style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 18px 40px; text-decoration: none; border-radius: 50px; font-size: 18px; font-weight: bold; display: inline-block; box-shadow: 0 4px 15px rgba(40, 167, 69, 0.3);">
                                Claim Your Discount Now
                            </a>
                        </div>
                        
                        <p style="color: #999; font-size: 14px; margin-top: 30px;">
                            *Offer valid for existing customers only. Cannot be combined with other offers.
                        </p>
                    </div>
                    
                    <div style="background: #f8f9fa; padding: 20px; text-align: center;">
                        <p style="color: #999; font-size: 12px; margin: 0;">
                            © {{current_year}} {{company_name}} | 
                            <a href="#" style="color: #999;">Unsubscribe</a>
                        </p>
                    </div>
                </div>
                '''
            }
        }
        
        return templates.get(template_id)
    
    def _apply_customizations(self, content: Dict, customizations: Dict) -> Dict:
        """Apply customizations to template content"""
        customized_content = content.copy()
        
        # Apply subject customizations
        if 'subject' in customizations:
            customized_content['subject'] = customizations['subject']
        
        # Apply HTML customizations (color scheme, fonts, etc.)
        if 'colors' in customizations:
            colors = customizations['colors']
            html = customized_content['html']
            
            # Replace color values in the HTML
            for old_color, new_color in colors.items():
                html = html.replace(old_color, new_color)
            
            customized_content['html'] = html
        
        return customized_content
    
    def _personalize_content(self, content: str, contact_data: Dict) -> str:
        """Personalize content with contact data"""
        personalized = content
        
        # Default values
        defaults = {
            'first_name': contact_data.get('name', 'there').split(' ')[0] if contact_data.get('name') else 'there',
            'name': contact_data.get('name', 'there'),
            'email': contact_data.get('email', ''),
            'company_name': 'Your Company',
            'current_date': datetime.now().strftime('%B %d, %Y'),
            'current_year': str(datetime.now().year),
            'expiry_date': (datetime.now()).strftime('%B %d, %Y')  # Could be calculated based on offer
        }
        
        # Merge with provided contact data
        defaults.update(contact_data)
        
        # Replace placeholders
        for key, value in defaults.items():
            personalized = personalized.replace(f'{{{{{key}}}}}', str(value))
        
        return personalized

