import json
import csv
import io
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from flask import current_app
from sqlalchemy import and_, or_, func
from sqlalchemy.exc import IntegrityError

class ContactManager:
    """Advanced contact management system"""
    
    def __init__(self, db, Contact, User):
        self.db = db
        self.Contact = Contact
        self.User = User
    
    def create_contact(self, user_id: int, email: str, name: str = None, 
                      tags: List[str] = None, custom_fields: Dict = None,
                      status: str = 'active') -> Dict:
        """Create a new contact"""
        try:
            # Check if contact already exists for this user
            existing = self.Contact.query.filter_by(
                user_id=user_id, 
                email=email
            ).first()
            
            if existing:
                return {
                    'success': False,
                    'error': 'Contact with this email already exists',
                    'contact_id': existing.id
                }
            
            contact = self.Contact(
                user_id=user_id,
                email=email,
                name=name,
                status=status,
                tags=json.dumps(tags) if tags else None,
                custom_fields=json.dumps(custom_fields) if custom_fields else None
            )
            
            self.db.session.add(contact)
            self.db.session.commit()
            
            return {
                'success': True,
                'contact': contact.to_dict(),
                'message': 'Contact created successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_contact(self, user_id: int, contact_id: int, 
                      updates: Dict) -> Dict:
        """Update an existing contact"""
        try:
            contact = self.Contact.query.filter_by(
                id=contact_id,
                user_id=user_id
            ).first()
            
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            # Update fields
            for field, value in updates.items():
                if field == 'tags' and isinstance(value, list):
                    contact.tags = json.dumps(value)
                elif field == 'custom_fields' and isinstance(value, dict):
                    contact.custom_fields = json.dumps(value)
                elif hasattr(contact, field):
                    setattr(contact, field, value)
            
            contact.updated_at = datetime.utcnow()
            self.db.session.commit()
            
            return {
                'success': True,
                'contact': contact.to_dict(),
                'message': 'Contact updated successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_contact(self, user_id: int, contact_id: int) -> Dict:
        """Delete a contact"""
        try:
            contact = self.Contact.query.filter_by(
                id=contact_id,
                user_id=user_id
            ).first()
            
            if not contact:
                return {
                    'success': False,
                    'error': 'Contact not found'
                }
            
            self.db.session.delete(contact)
            self.db.session.commit()
            
            return {
                'success': True,
                'message': 'Contact deleted successfully'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_contacts(self, user_id: int, page: int = 1, per_page: int = 25,
                    search: str = None, status: str = None, 
                    tags: List[str] = None) -> Dict:
        """Get contacts with filtering and pagination"""
        try:
            query = self.Contact.query.filter_by(user_id=user_id)
            
            # Apply filters
            if search:
                search_filter = or_(
                    self.Contact.email.ilike(f'%{search}%'),
                    self.Contact.name.ilike(f'%{search}%')
                )
                query = query.filter(search_filter)
            
            if status:
                query = query.filter(self.Contact.status == status)
            
            if tags:
                # Filter by tags (this is a simplified approach)
                for tag in tags:
                    query = query.filter(self.Contact.tags.ilike(f'%{tag}%'))
            
            # Get paginated results
            pagination = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            contacts = [contact.to_dict() for contact in pagination.items]
            
            return {
                'success': True,
                'contacts': contacts,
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
    
    def get_contact_stats(self, user_id: int) -> Dict:
        """Get contact statistics"""
        try:
            total_contacts = self.Contact.query.filter_by(user_id=user_id).count()
            active_contacts = self.Contact.query.filter_by(
                user_id=user_id, 
                status='active'
            ).count()
            inactive_contacts = self.Contact.query.filter_by(
                user_id=user_id, 
                status='inactive'
            ).count()
            unsubscribed_contacts = self.Contact.query.filter_by(
                user_id=user_id, 
                status='unsubscribed'
            ).count()
            
            # Get growth stats (contacts added in last 30 days)
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            recent_contacts = self.Contact.query.filter(
                and_(
                    self.Contact.user_id == user_id,
                    self.Contact.created_at >= thirty_days_ago
                )
            ).count()
            
            return {
                'success': True,
                'stats': {
                    'total_contacts': total_contacts,
                    'active_contacts': active_contacts,
                    'inactive_contacts': inactive_contacts,
                    'unsubscribed_contacts': unsubscribed_contacts,
                    'recent_contacts': recent_contacts,
                    'active_percentage': (active_contacts / total_contacts * 100) if total_contacts > 0 else 0
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def import_contacts_csv(self, user_id: int, csv_content: str, 
                           mapping: Dict = None) -> Dict:
        """Import contacts from CSV content"""
        try:
            # Default field mapping
            default_mapping = {
                'email': 'email',
                'name': 'name',
                'status': 'status'
            }
            field_mapping = mapping or default_mapping
            
            # Parse CSV
            csv_file = io.StringIO(csv_content)
            reader = csv.DictReader(csv_file)
            
            imported_count = 0
            error_count = 0
            errors = []
            
            for row_num, row in enumerate(reader, start=2):  # Start at 2 for header
                try:
                    # Extract fields based on mapping
                    email = row.get(field_mapping.get('email', 'email'), '').strip()
                    name = row.get(field_mapping.get('name', 'name'), '').strip()
                    status = row.get(field_mapping.get('status', 'status'), 'active').strip()
                    
                    if not email:
                        errors.append(f"Row {row_num}: Email is required")
                        error_count += 1
                        continue
                    
                    # Create contact
                    result = self.create_contact(
                        user_id=user_id,
                        email=email,
                        name=name if name else None,
                        status=status
                    )
                    
                    if result['success']:
                        imported_count += 1
                    else:
                        errors.append(f"Row {row_num}: {result['error']}")
                        error_count += 1
                        
                except Exception as e:
                    errors.append(f"Row {row_num}: {str(e)}")
                    error_count += 1
            
            return {
                'success': True,
                'imported_count': imported_count,
                'error_count': error_count,
                'errors': errors[:10],  # Limit to first 10 errors
                'message': f'Imported {imported_count} contacts with {error_count} errors'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def export_contacts_csv(self, user_id: int, filters: Dict = None) -> Dict:
        """Export contacts to CSV format"""
        try:
            # Get contacts based on filters
            contacts_result = self.get_contacts(
                user_id=user_id,
                page=1,
                per_page=10000,  # Large number to get all contacts
                **filters if filters else {}
            )
            
            if not contacts_result['success']:
                return contacts_result
            
            contacts = contacts_result['contacts']
            
            # Create CSV content
            output = io.StringIO()
            fieldnames = ['email', 'name', 'status', 'tags', 'subscribed_at', 'created_at']
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            
            writer.writeheader()
            for contact in contacts:
                writer.writerow({
                    'email': contact['email'],
                    'name': contact['name'] or '',
                    'status': contact['status'],
                    'tags': ', '.join(contact.get('tags', [])) if contact.get('tags') else '',
                    'subscribed_at': contact['subscribed_at'] or '',
                    'created_at': contact['created_at'] or ''
                })
            
            csv_content = output.getvalue()
            output.close()
            
            return {
                'success': True,
                'csv_content': csv_content,
                'contact_count': len(contacts)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_segment(self, user_id: int, name: str, conditions: Dict) -> Dict:
        """Create a contact segment based on conditions"""
        try:
            # This is a simplified implementation
            # In a full system, you'd store segments in a separate table
            
            query = self.Contact.query.filter_by(user_id=user_id)
            
            # Apply segment conditions
            if 'status' in conditions:
                query = query.filter(self.Contact.status == conditions['status'])
            
            if 'tags' in conditions:
                for tag in conditions['tags']:
                    query = query.filter(self.Contact.tags.ilike(f'%{tag}%'))
            
            if 'created_after' in conditions:
                query = query.filter(self.Contact.created_at >= conditions['created_after'])
            
            contacts = query.all()
            contact_ids = [c.id for c in contacts]
            
            return {
                'success': True,
                'segment': {
                    'name': name,
                    'conditions': conditions,
                    'contact_count': len(contact_ids),
                    'contact_ids': contact_ids
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def bulk_update_contacts(self, user_id: int, contact_ids: List[int], 
                           updates: Dict) -> Dict:
        """Bulk update multiple contacts"""
        try:
            contacts = self.Contact.query.filter(
                and_(
                    self.Contact.user_id == user_id,
                    self.Contact.id.in_(contact_ids)
                )
            ).all()
            
            if not contacts:
                return {
                    'success': False,
                    'error': 'No contacts found'
                }
            
            updated_count = 0
            for contact in contacts:
                for field, value in updates.items():
                    if field == 'tags' and isinstance(value, list):
                        # Merge with existing tags
                        existing_tags = json.loads(contact.tags) if contact.tags else []
                        merged_tags = list(set(existing_tags + value))
                        contact.tags = json.dumps(merged_tags)
                    elif field == 'custom_fields' and isinstance(value, dict):
                        # Merge with existing custom fields
                        existing_fields = json.loads(contact.custom_fields) if contact.custom_fields else {}
                        existing_fields.update(value)
                        contact.custom_fields = json.dumps(existing_fields)
                    elif hasattr(contact, field):
                        setattr(contact, field, value)
                
                contact.updated_at = datetime.utcnow()
                updated_count += 1
            
            self.db.session.commit()
            
            return {
                'success': True,
                'updated_count': updated_count,
                'message': f'Updated {updated_count} contacts'
            }
            
        except Exception as e:
            self.db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }

