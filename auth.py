from functools import wraps
from flask import request, jsonify, current_app
import jwt
from datetime import datetime, timedelta
import hashlib
import secrets

class AuthManager:
    """Authentication and authorization manager"""
    
    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize the auth manager with Flask app"""
        app.config.setdefault('JWT_SECRET_KEY', 'your-jwt-secret-key')
        app.config.setdefault('JWT_EXPIRATION_HOURS', 24)
        app.config.setdefault('PASSWORD_SALT_LENGTH', 32)
    
    def hash_password(self, password: str, salt: str = None) -> tuple:
        """Hash a password with salt"""
        if salt is None:
            salt = secrets.token_hex(current_app.config['PASSWORD_SALT_LENGTH'])
        
        # Combine password and salt
        password_salt = f"{password}{salt}"
        
        # Hash with SHA-256
        hashed = hashlib.sha256(password_salt.encode()).hexdigest()
        
        return hashed, salt
    
    def verify_password(self, password: str, hashed_password: str, salt: str) -> bool:
        """Verify a password against its hash"""
        test_hash, _ = self.hash_password(password, salt)
        return test_hash == hashed_password
    
    def generate_token(self, user_id: int, email: str) -> str:
        """Generate JWT token for user"""
        payload = {
            'user_id': user_id,
            'email': email,
            'exp': datetime.utcnow() + timedelta(hours=current_app.config['JWT_EXPIRATION_HOURS']),
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            current_app.config['JWT_SECRET_KEY'],
            algorithm='HS256'
        )
        
        return token
    
    def verify_token(self, token: str) -> dict:
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=['HS256']
            )
            return {'valid': True, 'payload': payload}
        except jwt.ExpiredSignatureError:
            return {'valid': False, 'error': 'Token has expired'}
        except jwt.InvalidTokenError:
            return {'valid': False, 'error': 'Invalid token'}
    
    def get_token_from_request(self) -> str:
        """Extract token from request headers"""
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            return auth_header.split(' ')[1]
        return None

# Global auth manager instance
auth_manager = AuthManager()

def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = auth_manager.get_token_from_request()
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        result = auth_manager.verify_token(token)
        if not result['valid']:
            return jsonify({'error': result['error']}), 401
        
        # Add user info to request context
        request.current_user = result['payload']
        return f(*args, **kwargs)
    
    return decorated

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(request, 'current_user'):
            return jsonify({'error': 'Authentication required'}), 401
        
        # For now, all authenticated users have admin access
        # In production, you'd check user roles/permissions
        return f(*args, **kwargs)
    
    return decorated

def get_current_user_id():
    """Get current user ID from request context"""
    if hasattr(request, 'current_user'):
        return request.current_user.get('user_id')
    return None

def get_current_user_email():
    """Get current user email from request context"""
    if hasattr(request, 'current_user'):
        return request.current_user.get('email')
    return None

