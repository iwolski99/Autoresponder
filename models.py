from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    """User model for account management"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    contacts = db.relationship('Contact', backref='user', lazy=True, cascade='all, delete-orphan')
    campaigns = db.relationship('Campaign', backref='user', lazy=True, cascade='all, delete-orphan')
    templates = db.relationship('EmailTemplate', backref='user', lazy=True, cascade='all, delete-orphan')
    automations = db.relationship('Automation', backref='user', lazy=True, cascade='all, delete-orphan')
    landing_pages = db.relationship('LandingPage', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'company': self.company,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Contact(db.Model):
    """Contact model for managing email subscribers"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    name = db.Column(db.String(100))
    status = db.Column(db.String(20), default='active')  # active, inactive, unsubscribed
    tags = db.Column(db.Text)  # JSON string of tags
    custom_fields = db.Column(db.Text)  # JSON string of custom fields
    subscribed_at = db.Column(db.DateTime, default=datetime.utcnow)
    unsubscribed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    campaign_sends = db.relationship('CampaignSend', backref='contact', lazy=True)
    
    def get_tags(self):
        """Get tags as a list"""
        if self.tags:
            try:
                return json.loads(self.tags)
            except:
                return []
        return []
    
    def set_tags(self, tags_list):
        """Set tags from a list"""
        self.tags = json.dumps(tags_list) if tags_list else None
    
    def get_custom_fields(self):
        """Get custom fields as a dictionary"""
        if self.custom_fields:
            try:
                return json.loads(self.custom_fields)
            except:
                return {}
        return {}
    
    def set_custom_fields(self, fields_dict):
        """Set custom fields from a dictionary"""
        self.custom_fields = json.dumps(fields_dict) if fields_dict else None
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'status': self.status,
            'tags': self.get_tags(),
            'custom_fields': self.get_custom_fields(),
            'subscribed_at': self.subscribed_at.isoformat() if self.subscribed_at else None,
            'unsubscribed_at': self.unsubscribed_at.isoformat() if self.unsubscribed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_id': self.user_id
        }

class Campaign(db.Model):
    """Campaign model for email campaigns"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='draft')  # draft, scheduled, sending, sent, paused
    campaign_type = db.Column(db.String(50), default='regular')  # regular, automation, a_b_test
    scheduled_at = db.Column(db.DateTime)
    sent_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    template_id = db.Column(db.Integer, db.ForeignKey('email_template.id'))
    
    # Relationships
    sends = db.relationship('CampaignSend', backref='campaign', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'subject': self.subject,
            'content': self.content,
            'status': self.status,
            'campaign_type': self.campaign_type,
            'scheduled_at': self.scheduled_at.isoformat() if self.scheduled_at else None,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_id': self.user_id,
            'template_id': self.template_id
        }

class EmailTemplate(db.Model):
    """Email template model"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')  # welcome, newsletter, promo, etc.
    thumbnail = db.Column(db.String(500))  # URL to template thumbnail
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    campaigns = db.relationship('Campaign', backref='template', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'content': self.content,
            'category': self.category,
            'thumbnail': self.thumbnail,
            'is_public': self.is_public,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_id': self.user_id
        }

class Automation(db.Model):
    """Automation/Funnel model"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    trigger_type = db.Column(db.String(50), nullable=False)  # signup, purchase, click, date, tag
    trigger_config = db.Column(db.Text)  # JSON configuration for trigger
    workflow = db.Column(db.Text, nullable=False)  # JSON workflow definition
    status = db.Column(db.String(20), default='inactive')  # active, inactive, paused
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    executions = db.relationship('AutomationExecution', backref='automation', lazy=True, cascade='all, delete-orphan')
    
    def get_trigger_config(self):
        """Get trigger configuration as a dictionary"""
        if self.trigger_config:
            try:
                return json.loads(self.trigger_config)
            except:
                return {}
        return {}
    
    def set_trigger_config(self, config_dict):
        """Set trigger configuration from a dictionary"""
        self.trigger_config = json.dumps(config_dict) if config_dict else None
    
    def get_workflow(self):
        """Get workflow as a dictionary"""
        if self.workflow:
            try:
                return json.loads(self.workflow)
            except:
                return {}
        return {}
    
    def set_workflow(self, workflow_dict):
        """Set workflow from a dictionary"""
        self.workflow = json.dumps(workflow_dict) if workflow_dict else None
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'trigger_type': self.trigger_type,
            'trigger_config': self.get_trigger_config(),
            'workflow': self.get_workflow(),
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_id': self.user_id
        }

class LandingPage(db.Model):
    """Landing page model"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)  # HTML content
    url_slug = db.Column(db.String(100), unique=True, nullable=False)
    status = db.Column(db.String(20), default='draft')  # draft, published, archived
    seo_title = db.Column(db.String(200))
    seo_description = db.Column(db.Text)
    custom_css = db.Column(db.Text)
    custom_js = db.Column(db.Text)
    form_config = db.Column(db.Text)  # JSON configuration for forms
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    submissions = db.relationship('FormSubmission', backref='landing_page', lazy=True, cascade='all, delete-orphan')
    
    def get_form_config(self):
        """Get form configuration as a dictionary"""
        if self.form_config:
            try:
                return json.loads(self.form_config)
            except:
                return {}
        return {}
    
    def set_form_config(self, config_dict):
        """Set form configuration from a dictionary"""
        self.form_config = json.dumps(config_dict) if config_dict else None
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'content': self.content,
            'url_slug': self.url_slug,
            'status': self.status,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description,
            'custom_css': self.custom_css,
            'custom_js': self.custom_js,
            'form_config': self.get_form_config(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_id': self.user_id
        }

class CampaignSend(db.Model):
    """Track individual email sends"""
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(20), default='sent')  # sent, delivered, bounced, failed
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    delivered_at = db.Column(db.DateTime)
    opened_at = db.Column(db.DateTime)
    clicked_at = db.Column(db.DateTime)
    unsubscribed_at = db.Column(db.DateTime)
    
    # Foreign keys
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaign.id'), nullable=False)
    contact_id = db.Column(db.Integer, db.ForeignKey('contact.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'status': self.status,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None,
            'opened_at': self.opened_at.isoformat() if self.opened_at else None,
            'clicked_at': self.clicked_at.isoformat() if self.clicked_at else None,
            'unsubscribed_at': self.unsubscribed_at.isoformat() if self.unsubscribed_at else None,
            'campaign_id': self.campaign_id,
            'contact_id': self.contact_id
        }

class AutomationExecution(db.Model):
    """Track automation executions for contacts"""
    id = db.Column(db.Integer, primary_key=True)
    contact_id = db.Column(db.Integer, db.ForeignKey('contact.id'), nullable=False)
    current_step = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='active')  # active, completed, paused, failed
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Foreign key
    automation_id = db.Column(db.Integer, db.ForeignKey('automation.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'contact_id': self.contact_id,
            'current_step': self.current_step,
            'status': self.status,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'automation_id': self.automation_id
        }

class FormSubmission(db.Model):
    """Track form submissions from landing pages"""
    id = db.Column(db.Integer, primary_key=True)
    form_data = db.Column(db.Text, nullable=False)  # JSON form data
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign key
    landing_page_id = db.Column(db.Integer, db.ForeignKey('landing_page.id'), nullable=False)
    
    def get_form_data(self):
        """Get form data as a dictionary"""
        if self.form_data:
            try:
                return json.loads(self.form_data)
            except:
                return {}
        return {}
    
    def set_form_data(self, data_dict):
        """Set form data from a dictionary"""
        self.form_data = json.dumps(data_dict) if data_dict else None
    
    def to_dict(self):
        return {
            'id': self.id,
            'form_data': self.get_form_data(),
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'landing_page_id': self.landing_page_id
        }

class Analytics(db.Model):
    """Store analytics data"""
    id = db.Column(db.Integer, primary_key=True)
    metric_name = db.Column(db.String(100), nullable=False)
    metric_value = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'date': self.date.isoformat() if self.date else None,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

