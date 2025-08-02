import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from flask import current_app, render_template_string
from sqlalchemy import and_, or_, func

class LandingPageManager:
    """Advanced landing page management and builder system"""
    
    def __init__(self, db, LandingPage, LandingPageSubmission, Contact):
        self.db = db
        self.LandingPage = LandingPage
        self.LandingPageSubmission = LandingPageSubmission
        self.Contact = Contact
    
    def create_landing_page(self, user_id: int, name: str, title: str = None,
                           description: str = None, template_type: str = 'blank') -> Dict:
        """Create a new landing page"""
        try:
            # Generate unique slug
            slug = self._generate_slug(name)
            
            # Get default content based on template type
            default_content = self._get_template_content(template_type)
            
            landing_page = self.LandingPage(
                user_id=user_id,
                name=name,
                title=title or name,
                description=description,
                slug=slug,
                content=json.dumps(default_content),
                template_type=template_type,
                status='draft'
            )
            
            self.db.session.add(landing_page)
            self.db.session.commit()
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict(),
                'message': 'Landing page created successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_landing_page(self, user_id: int, page_id: int, updates: Dict) -> Dict:
        """Update a landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            # Update fields
            for field, value in updates.items():
                if field == 'content' and isinstance(value, (dict, list)):
                    landing_page.content = json.dumps(value)
                elif field == 'settings' and isinstance(value, dict):
                    landing_page.settings = json.dumps(value)
                elif hasattr(landing_page, field):
                    setattr(landing_page, field, value)
            
            landing_page.updated_at = datetime.utcnow()
            self.db.session.commit()
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict(),
                'message': 'Landing page updated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def publish_landing_page(self, user_id: int, page_id: int) -> Dict:
        """Publish a landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            landing_page.status = 'published'
            landing_page.published_at = datetime.utcnow()
            self.db.session.commit()
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict(),
                'message': 'Landing page published successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def unpublish_landing_page(self, user_id: int, page_id: int) -> Dict:
        """Unpublish a landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            landing_page.status = 'draft'
            self.db.session.commit()
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict(),
                'message': 'Landing page unpublished successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_landing_page(self, user_id: int, page_id: int) -> Dict:
        """Delete a landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            self.db.session.delete(landing_page)
            self.db.session.commit()
            
            return {
                'success': True,
                'message': 'Landing page deleted successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def duplicate_landing_page(self, user_id: int, page_id: int, new_name: str = None) -> Dict:
        """Duplicate a landing page"""
        try:
            original_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not original_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            # Create duplicate
            duplicate_name = new_name or f"{original_page.name} (Copy)"
            duplicate_slug = self._generate_slug(duplicate_name)
            
            duplicate_page = self.LandingPage(
                user_id=user_id,
                name=duplicate_name,
                title=f"{original_page.title} (Copy)",
                description=original_page.description,
                slug=duplicate_slug,
                content=original_page.content,
                settings=original_page.settings,
                template_type=original_page.template_type,
                status='draft'
            )
            
            self.db.session.add(duplicate_page)
            self.db.session.commit()
            
            return {
                'success': True,
                'landing_page': duplicate_page.to_dict(),
                'message': 'Landing page duplicated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def submit_form(self, page_slug: str, form_data: Dict, visitor_ip: str = None) -> Dict:
        """Handle form submission from a landing page"""
        try:
            # Find the landing page
            landing_page = self.LandingPage.query.filter_by(
                slug=page_slug,
                status='published'
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            # Extract email from form data
            email = form_data.get('email')
            if not email:
                return {
                    'success': False,
                    'error': 'Email is required'
                }
            
            # Create or update contact
            contact = self.Contact.query.filter_by(
                email=email,
                user_id=landing_page.user_id
            ).first()
            
            if not contact:
                contact = self.Contact(
                    user_id=landing_page.user_id,
                    email=email,
                    name=form_data.get('name', ''),
                    status='active',
                    source='landing_page',
                    custom_fields=json.dumps({k: v for k, v in form_data.items() if k not in ['email', 'name']})
                )
                self.db.session.add(contact)
                self.db.session.flush()  # Get the contact ID
            else:
                # Update existing contact with new data
                if form_data.get('name') and not contact.name:
                    contact.name = form_data.get('name')
                
                # Merge custom fields
                existing_fields = json.loads(contact.custom_fields) if contact.custom_fields else {}
                new_fields = {k: v for k, v in form_data.items() if k not in ['email', 'name']}
                existing_fields.update(new_fields)
                contact.custom_fields = json.dumps(existing_fields)
            
            # Record the submission
            submission = self.LandingPageSubmission(
                landing_page_id=landing_page.id,
                contact_id=contact.id,
                form_data=json.dumps(form_data),
                visitor_ip=visitor_ip,
                submitted_at=datetime.utcnow()
            )
            
            self.db.session.add(submission)
            
            # Update landing page stats
            landing_page.total_submissions = (landing_page.total_submissions or 0) + 1
            
            self.db.session.commit()
            
            return {
                'success': True,
                'contact_id': contact.id,
                'submission_id': submission.id,
                'message': 'Form submitted successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_landing_pages(self, user_id: int, page: int = 1, per_page: int = 25,
                         status: str = None, template_type: str = None) -> Dict:
        """Get landing pages with filtering and pagination"""
        try:
            query = self.LandingPage.query.filter_by(user_id=user_id)
            
            # Apply filters
            if status:
                query = query.filter(self.LandingPage.status == status)
            
            if template_type:
                query = query.filter(self.LandingPage.template_type == template_type)
            
            # Order by creation date (newest first)
            query = query.order_by(self.LandingPage.created_at.desc())
            
            # Get paginated results
            pagination = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            landing_pages = []
            for page_obj in pagination.items:
                page_dict = page_obj.to_dict()
                
                # Add submission count
                submissions_count = self.LandingPageSubmission.query.filter_by(
                    landing_page_id=page_obj.id
                ).count()
                page_dict['submissions_count'] = submissions_count
                
                # Add conversion rate (views vs submissions)
                if page_obj.total_views and page_obj.total_views > 0:
                    page_dict['conversion_rate'] = (page_obj.total_submissions or 0) / page_obj.total_views * 100
                else:
                    page_dict['conversion_rate'] = 0
                
                landing_pages.append(page_dict)
            
            return {
                'success': True,
                'landing_pages': landing_pages,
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
    
    def get_landing_page(self, user_id: int, page_id: int) -> Dict:
        """Get a specific landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_landing_page_by_slug(self, slug: str) -> Dict:
        """Get a landing page by slug (for public access)"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                slug=slug,
                status='published'
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            # Increment view count
            landing_page.total_views = (landing_page.total_views or 0) + 1
            self.db.session.commit()
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_landing_page_stats(self, user_id: int, page_id: int) -> Dict:
        """Get statistics for a specific landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            # Get submission statistics
            total_submissions = self.LandingPageSubmission.query.filter_by(
                landing_page_id=page_id
            ).count()
            
            # Get submissions by date (last 30 days)
            from datetime import timedelta
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            
            recent_submissions = self.db.session.query(
                func.date(self.LandingPageSubmission.submitted_at).label('date'),
                func.count(self.LandingPageSubmission.id).label('count')
            ).filter(
                and_(
                    self.LandingPageSubmission.landing_page_id == page_id,
                    self.LandingPageSubmission.submitted_at >= thirty_days_ago
                )
            ).group_by(
                func.date(self.LandingPageSubmission.submitted_at)
            ).all()
            
            # Calculate conversion rate
            total_views = landing_page.total_views or 0
            conversion_rate = (total_submissions / total_views * 100) if total_views > 0 else 0
            
            return {
                'success': True,
                'landing_page': landing_page.to_dict(),
                'stats': {
                    'total_views': total_views,
                    'total_submissions': total_submissions,
                    'conversion_rate': conversion_rate,
                    'submissions_by_date': [
                        {
                            'date': submission.date.isoformat(),
                            'count': submission.count
                        }
                        for submission in recent_submissions
                    ]
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_landing_page_submissions(self, user_id: int, page_id: int,
                                   page: int = 1, per_page: int = 25) -> Dict:
        """Get submissions for a specific landing page"""
        try:
            landing_page = self.LandingPage.query.filter_by(
                id=page_id,
                user_id=user_id
            ).first()
            
            if not landing_page:
                return {
                    'success': False,
                    'error': 'Landing page not found'
                }
            
            # Get paginated submissions
            query = self.LandingPageSubmission.query.filter_by(
                landing_page_id=page_id
            ).order_by(self.LandingPageSubmission.submitted_at.desc())
            
            pagination = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            submissions = []
            for submission in pagination.items:
                submission_dict = submission.to_dict()
                
                # Add contact information
                contact = self.Contact.query.get(submission.contact_id)
                if contact:
                    submission_dict['contact'] = {
                        'id': contact.id,
                        'email': contact.email,
                        'name': contact.name
                    }
                
                submissions.append(submission_dict)
            
            return {
                'success': True,
                'submissions': submissions,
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
    
    def render_landing_page(self, slug: str) -> str:
        """Render a landing page as HTML"""
        try:
            result = self.get_landing_page_by_slug(slug)
            if not result['success']:
                return self._render_404_page()
            
            landing_page = result['landing_page']
            content = json.loads(landing_page['content']) if landing_page['content'] else []
            settings = json.loads(landing_page['settings']) if landing_page['settings'] else {}
            
            # Generate HTML from content blocks
            html = self._generate_html_from_content(content, settings, landing_page)
            
            return html
            
        except Exception as e:
            return self._render_error_page(str(e))
    
    def _generate_slug(self, name: str) -> str:
        """Generate a unique slug for a landing page"""
        import re
        
        # Convert to lowercase and replace spaces/special chars with hyphens
        slug = re.sub(r'[^a-zA-Z0-9\s-]', '', name.lower())
        slug = re.sub(r'\s+', '-', slug)
        slug = slug.strip('-')
        
        # Ensure uniqueness
        base_slug = slug
        counter = 1
        
        while self.LandingPage.query.filter_by(slug=slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        return slug
    
    def _get_template_content(self, template_type: str) -> List[Dict]:
        """Get default content for different template types"""
        templates = {
            'blank': [],
            'lead_capture': [
                {
                    'type': 'hero',
                    'content': {
                        'title': 'Get Your Free Guide',
                        'subtitle': 'Download our comprehensive guide and start growing your business today',
                        'background_color': '#3b82f6',
                        'text_color': '#ffffff'
                    }
                },
                {
                    'type': 'form',
                    'content': {
                        'title': 'Enter Your Details',
                        'fields': [
                            {'name': 'name', 'label': 'Full Name', 'type': 'text', 'required': True},
                            {'name': 'email', 'label': 'Email Address', 'type': 'email', 'required': True}
                        ],
                        'button_text': 'Download Now',
                        'button_color': '#10b981'
                    }
                }
            ],
            'webinar': [
                {
                    'type': 'hero',
                    'content': {
                        'title': 'Join Our Exclusive Webinar',
                        'subtitle': 'Learn the secrets to scaling your business in 2024',
                        'background_color': '#8b5cf6',
                        'text_color': '#ffffff'
                    }
                },
                {
                    'type': 'benefits',
                    'content': {
                        'title': 'What You\'ll Learn',
                        'items': [
                            'Advanced marketing strategies',
                            'Automation techniques',
                            'ROI optimization methods'
                        ]
                    }
                },
                {
                    'type': 'form',
                    'content': {
                        'title': 'Reserve Your Spot',
                        'fields': [
                            {'name': 'name', 'label': 'Full Name', 'type': 'text', 'required': True},
                            {'name': 'email', 'label': 'Email Address', 'type': 'email', 'required': True},
                            {'name': 'company', 'label': 'Company', 'type': 'text', 'required': False}
                        ],
                        'button_text': 'Register Now',
                        'button_color': '#f59e0b'
                    }
                }
            ]
        }
        
        return templates.get(template_type, templates['blank'])
    
    def _generate_html_from_content(self, content: List[Dict], settings: Dict, landing_page: Dict) -> str:
        """Generate HTML from content blocks"""
        html_blocks = []
        
        # Add CSS styles
        css = self._generate_css(settings)
        
        # Generate HTML for each content block
        for block in content:
            block_type = block.get('type')
            block_content = block.get('content', {})
            
            if block_type == 'hero':
                html_blocks.append(self._generate_hero_block(block_content))
            elif block_type == 'form':
                html_blocks.append(self._generate_form_block(block_content, landing_page['slug']))
            elif block_type == 'text':
                html_blocks.append(self._generate_text_block(block_content))
            elif block_type == 'benefits':
                html_blocks.append(self._generate_benefits_block(block_content))
            elif block_type == 'image':
                html_blocks.append(self._generate_image_block(block_content))
        
        # Combine everything
        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{landing_page['title']}</title>
            <style>{css}</style>
        </head>
        <body>
            {''.join(html_blocks)}
            <script>
                // Form submission handling
                document.addEventListener('DOMContentLoaded', function() {{
                    const forms = document.querySelectorAll('.landing-form');
                    forms.forEach(form => {{
                        form.addEventListener('submit', function(e) {{
                            e.preventDefault();
                            const formData = new FormData(form);
                            const data = Object.fromEntries(formData);
                            
                            fetch('/api/landing-pages/{landing_page['slug']}/submit', {{
                                method: 'POST',
                                headers: {{
                                    'Content-Type': 'application/json'
                                }},
                                body: JSON.stringify(data)
                            }})
                            .then(response => response.json())
                            .then(result => {{
                                if (result.success) {{
                                    form.innerHTML = '<div class="success-message">Thank you! Your submission has been received.</div>';
                                }} else {{
                                    alert('Error: ' + result.error);
                                }}
                            }})
                            .catch(error => {{
                                alert('Error: ' + error.message);
                            }});
                        }});
                    }});
                }});
            </script>
        </body>
        </html>
        """
        
        return html
    
    def _generate_css(self, settings: Dict) -> str:
        """Generate CSS styles for the landing page"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
        }
        
        .hero-section {
            padding: 80px 20px;
            text-align: center;
            min-height: 60vh;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-direction: column;
        }
        
        .hero-title {
            font-size: 3rem;
            font-weight: bold;
            margin-bottom: 1rem;
        }
        
        .hero-subtitle {
            font-size: 1.25rem;
            margin-bottom: 2rem;
            opacity: 0.9;
        }
        
        .form-section {
            padding: 60px 20px;
            max-width: 600px;
            margin: 0 auto;
        }
        
        .form-title {
            font-size: 2rem;
            text-align: center;
            margin-bottom: 2rem;
        }
        
        .landing-form {
            background: white;
            padding: 2rem;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .form-group {
            margin-bottom: 1.5rem;
        }
        
        .form-label {
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 600;
        }
        
        .form-input {
            width: 100%;
            padding: 0.75rem;
            border: 1px solid #d1d5db;
            border-radius: 4px;
            font-size: 1rem;
        }
        
        .form-input:focus {
            outline: none;
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }
        
        .form-button {
            width: 100%;
            padding: 0.75rem 1.5rem;
            border: none;
            border-radius: 4px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .form-button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }
        
        .benefits-section {
            padding: 60px 20px;
            background: #f9fafb;
        }
        
        .benefits-title {
            font-size: 2rem;
            text-align: center;
            margin-bottom: 2rem;
        }
        
        .benefits-list {
            max-width: 600px;
            margin: 0 auto;
            list-style: none;
        }
        
        .benefits-item {
            padding: 1rem;
            margin-bottom: 0.5rem;
            background: white;
            border-radius: 4px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }
        
        .success-message {
            background: #10b981;
            color: white;
            padding: 1rem;
            border-radius: 4px;
            text-align: center;
            font-weight: 600;
        }
        
        @media (max-width: 768px) {
            .hero-title {
                font-size: 2rem;
            }
            
            .hero-subtitle {
                font-size: 1rem;
            }
            
            .form-title {
                font-size: 1.5rem;
            }
        }
        """
    
    def _generate_hero_block(self, content: Dict) -> str:
        """Generate HTML for hero block"""
        bg_color = content.get('background_color', '#3b82f6')
        text_color = content.get('text_color', '#ffffff')
        
        return f"""
        <section class="hero-section" style="background-color: {bg_color}; color: {text_color};">
            <h1 class="hero-title">{content.get('title', '')}</h1>
            <p class="hero-subtitle">{content.get('subtitle', '')}</p>
        </section>
        """
    
    def _generate_form_block(self, content: Dict, slug: str) -> str:
        """Generate HTML for form block"""
        fields_html = []
        
        for field in content.get('fields', []):
            required = 'required' if field.get('required') else ''
            fields_html.append(f"""
            <div class="form-group">
                <label class="form-label" for="{field['name']}">{field['label']}</label>
                <input 
                    type="{field['type']}" 
                    id="{field['name']}" 
                    name="{field['name']}" 
                    class="form-input" 
                    {required}
                />
            </div>
            """)
        
        button_color = content.get('button_color', '#3b82f6')
        
        return f"""
        <section class="form-section">
            <h2 class="form-title">{content.get('title', '')}</h2>
            <form class="landing-form">
                {''.join(fields_html)}
                <button 
                    type="submit" 
                    class="form-button" 
                    style="background-color: {button_color}; color: white;"
                >
                    {content.get('button_text', 'Submit')}
                </button>
            </form>
        </section>
        """
    
    def _generate_benefits_block(self, content: Dict) -> str:
        """Generate HTML for benefits block"""
        items_html = []
        
        for item in content.get('items', []):
            items_html.append(f'<li class="benefits-item">{item}</li>')
        
        return f"""
        <section class="benefits-section">
            <h2 class="benefits-title">{content.get('title', '')}</h2>
            <ul class="benefits-list">
                {''.join(items_html)}
            </ul>
        </section>
        """
    
    def _generate_text_block(self, content: Dict) -> str:
        """Generate HTML for text block"""
        return f"""
        <section class="text-section" style="padding: 40px 20px;">
            <div style="max-width: 800px; margin: 0 auto;">
                {content.get('html', '')}
            </div>
        </section>
        """
    
    def _generate_image_block(self, content: Dict) -> str:
        """Generate HTML for image block"""
        return f"""
        <section class="image-section" style="padding: 40px 20px; text-align: center;">
            <img 
                src="{content.get('src', '')}" 
                alt="{content.get('alt', '')}" 
                style="max-width: 100%; height: auto; border-radius: 8px;"
            />
        </section>
        """
    
    def _render_404_page(self) -> str:
        """Render 404 error page"""
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Page Not Found</title>
            <style>
                body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
                h1 { color: #333; }
            </style>
        </head>
        <body>
            <h1>404 - Page Not Found</h1>
            <p>The landing page you're looking for doesn't exist or has been unpublished.</p>
        </body>
        </html>
        """
    
    def _render_error_page(self, error: str) -> str:
        """Render error page"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error</title>
            <style>
                body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; }}
                h1 {{ color: #e53e3e; }}
            </style>
        </head>
        <body>
            <h1>Error</h1>
            <p>An error occurred while loading this page: {error}</p>
        </body>
        </html>
        """

