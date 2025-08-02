import os
import requests
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from abc import ABC, abstractmethod
from typing import Dict, List, Optional

class EmailServiceProvider(ABC):
    """Abstract base class for email service providers"""
    
    @abstractmethod
    def send_email(self, to_email: str, subject: str, content: str, from_email: str = None) -> Dict:
        """Send a single email"""
        pass
    
    @abstractmethod
    def send_bulk_email(self, recipients: List[str], subject: str, content: str, from_email: str = None) -> Dict:
        """Send bulk emails"""
        pass
    
    @abstractmethod
    def create_contact(self, email: str, name: str = None, custom_fields: Dict = None) -> Dict:
        """Create a contact in the ESP"""
        pass
    
    @abstractmethod
    def get_delivery_stats(self, campaign_id: str = None) -> Dict:
        """Get delivery statistics"""
        pass

class SendGridProvider(EmailServiceProvider):
    """SendGrid email service provider implementation"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = SendGridAPIClient(api_key)
        self.default_from_email = "noreply@yourdomain.com"
    
    def send_email(self, to_email: str, subject: str, content: str, from_email: str = None) -> Dict:
        """Send a single email via SendGrid"""
        try:
            from_email = from_email or self.default_from_email
            message = Mail(
                from_email=from_email,
                to_emails=to_email,
                subject=subject,
                html_content=content
            )
            
            response = self.client.send(message)
            
            return {
                'success': True,
                'message_id': response.headers.get('X-Message-Id'),
                'status_code': response.status_code
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_bulk_email(self, recipients: List[str], subject: str, content: str, from_email: str = None) -> Dict:
        """Send bulk emails via SendGrid"""
        try:
            from_email = from_email or self.default_from_email
            message = Mail(
                from_email=from_email,
                to_emails=recipients,
                subject=subject,
                html_content=content
            )
            
            response = self.client.send(message)
            
            return {
                'success': True,
                'message_id': response.headers.get('X-Message-Id'),
                'status_code': response.status_code,
                'recipients_count': len(recipients)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_contact(self, email: str, name: str = None, custom_fields: Dict = None) -> Dict:
        """Create a contact in SendGrid"""
        try:
            contact_data = {
                'contacts': [{
                    'email': email,
                    'first_name': name.split(' ')[0] if name else '',
                    'last_name': ' '.join(name.split(' ')[1:]) if name and len(name.split(' ')) > 1 else '',
                    'custom_fields': custom_fields or {}
                }]
            }
            
            response = self.client.marketing.contacts.put(request_body=contact_data)
            
            return {
                'success': True,
                'contact_id': response.body.get('job_id'),
                'status_code': response.status_code
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_delivery_stats(self, campaign_id: str = None) -> Dict:
        """Get delivery statistics from SendGrid"""
        try:
            # This would typically fetch real stats from SendGrid API
            # For now, returning mock data
            return {
                'success': True,
                'stats': {
                    'delivered': 1000,
                    'opens': 250,
                    'clicks': 50,
                    'bounces': 10,
                    'unsubscribes': 5
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

class MailgunProvider(EmailServiceProvider):
    """Mailgun email service provider implementation"""
    
    def __init__(self, api_key: str, domain: str):
        self.api_key = api_key
        self.domain = domain
        self.base_url = f"https://api.mailgun.net/v3/{domain}"
        self.default_from_email = f"noreply@{domain}"
    
    def send_email(self, to_email: str, subject: str, content: str, from_email: str = None) -> Dict:
        """Send a single email via Mailgun"""
        try:
            from_email = from_email or self.default_from_email
            
            response = requests.post(
                f"{self.base_url}/messages",
                auth=("api", self.api_key),
                data={
                    "from": from_email,
                    "to": to_email,
                    "subject": subject,
                    "html": content
                }
            )
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'message_id': response.json().get('id'),
                    'status_code': response.status_code
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_bulk_email(self, recipients: List[str], subject: str, content: str, from_email: str = None) -> Dict:
        """Send bulk emails via Mailgun"""
        try:
            from_email = from_email or self.default_from_email
            
            response = requests.post(
                f"{self.base_url}/messages",
                auth=("api", self.api_key),
                data={
                    "from": from_email,
                    "to": recipients,
                    "subject": subject,
                    "html": content
                }
            )
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'message_id': response.json().get('id'),
                    'status_code': response.status_code,
                    'recipients_count': len(recipients)
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_contact(self, email: str, name: str = None, custom_fields: Dict = None) -> Dict:
        """Create a contact in Mailgun mailing list"""
        try:
            # This would typically create a contact in a Mailgun mailing list
            # For now, returning mock success
            return {
                'success': True,
                'contact_id': f"mailgun_{email}",
                'message': 'Contact created successfully'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_delivery_stats(self, campaign_id: str = None) -> Dict:
        """Get delivery statistics from Mailgun"""
        try:
            # This would typically fetch real stats from Mailgun API
            # For now, returning mock data
            return {
                'success': True,
                'stats': {
                    'delivered': 950,
                    'opens': 230,
                    'clicks': 45,
                    'bounces': 15,
                    'unsubscribes': 3
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

class EmailServiceManager:
    """Manager class to handle multiple email service providers"""
    
    def __init__(self):
        self.providers = {}
        self.default_provider = None
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize available email service providers"""
        # Initialize SendGrid if API key is available
        sendgrid_key = os.environ.get('SENDGRID_API_KEY')
        if sendgrid_key:
            self.providers['sendgrid'] = SendGridProvider(sendgrid_key)
            if not self.default_provider:
                self.default_provider = 'sendgrid'
        
        # Initialize Mailgun if API key and domain are available
        mailgun_key = os.environ.get('MAILGUN_API_KEY')
        mailgun_domain = os.environ.get('MAILGUN_DOMAIN')
        if mailgun_key and mailgun_domain:
            self.providers['mailgun'] = MailgunProvider(mailgun_key, mailgun_domain)
            if not self.default_provider:
                self.default_provider = 'mailgun'
    
    def get_provider(self, provider_name: str = None) -> Optional[EmailServiceProvider]:
        """Get a specific email service provider"""
        provider_name = provider_name or self.default_provider
        return self.providers.get(provider_name)
    
    def send_email(self, to_email: str, subject: str, content: str, from_email: str = None, provider: str = None) -> Dict:
        """Send email using specified or default provider"""
        esp = self.get_provider(provider)
        if not esp:
            return {
                'success': False,
                'error': 'No email service provider configured'
            }
        
        return esp.send_email(to_email, subject, content, from_email)
    
    def send_bulk_email(self, recipients: List[str], subject: str, content: str, from_email: str = None, provider: str = None) -> Dict:
        """Send bulk email using specified or default provider"""
        esp = self.get_provider(provider)
        if not esp:
            return {
                'success': False,
                'error': 'No email service provider configured'
            }
        
        return esp.send_bulk_email(recipients, subject, content, from_email)
    
    def get_available_providers(self) -> List[str]:
        """Get list of available email service providers"""
        return list(self.providers.keys())

# Global email service manager instance
email_manager = EmailServiceManager()

