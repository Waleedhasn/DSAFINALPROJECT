# backend/auth.py - Fixed Authentication System

import hashlib
import secrets
import time
from typing import Optional, Dict, Any, Tuple
import config

class User:
    """User model"""
    def __init__(self, user_data: dict):
        self.user_id = user_data['user_id']
        self.username = user_data['username']
        self.password_hash = user_data['password_hash']
        self.name = user_data['name']
        self.email = user_data['email']
        self.role = user_data['role']
        self.department = user_data.get('department', '')
        self.student_id = user_data.get('student_id', None)
        self.created_at = user_data.get('created_at', time.time())
        self.last_login = user_data.get('last_login', None)
        self.is_active = user_data.get('is_active', True)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'department': self.department,
            'student_id': self.student_id,
            'created_at': self.created_at,
            'last_login': self.last_login,
            'is_active': self.is_active
        }
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission"""
        permissions = config.PERMISSIONS.get(self.role, {})
        return permissions.get(permission, False)
    
    def __getitem__(self, key):
        """Allow dictionary-style access"""
        return getattr(self, key, None)


class PasswordHasher:
    """Secure password hashing utility"""
    
    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """Hash a password with salt"""
        if salt is None:
            salt = secrets.token_hex(16)
        
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        )
        
        return password_hash.hex(), salt
    
    @staticmethod
    def verify_password(password: str, password_hash: str, salt: str) -> bool:
        """Verify a password against its hash"""
        new_hash, _ = PasswordHasher.hash_password(password, salt)
        return new_hash == password_hash


class Session:
    """User session management"""
    def __init__(self, user: User):
        self.user = user
        self.session_id = secrets.token_urlsafe(32)
        self.created_at = time.time()
        self.last_activity = time.time()
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        return (time.time() - self.last_activity) > config.SESSION_TIMEOUT
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = time.time()


class AuthenticationManager:
    """Main authentication manager"""
    
    def __init__(self, user_database):
        self.user_database = user_database
        self.current_session: Optional[Session] = None
        self.password_hasher = PasswordHasher()
    
    def login(self, username: str, password: str) -> Tuple[bool, str, Optional[Dict]]:
        """
        Authenticate user and create session
        Returns: (success: bool, message: str, user_dict: dict or None)
        """
        if not username or not password:
            return False, "Username and password are required", None
        
        user_data = self.user_database.get_user_by_username(username)
        if not user_data:
            return False, "Invalid username or password", None
        
        if not user_data.get('is_active', True):
            return False, "Account is disabled", None
        
        password_hash = user_data['password_hash']
        salt = user_data['salt']
        
        if not self.password_hasher.verify_password(password, password_hash, salt):
            return False, "Invalid username or password", None
        
        user = User(user_data)
        self.current_session = Session(user)
        
        self.user_database.update_last_login(user.user_id)
        
        return True, f"Welcome, {user.name}!", user.to_dict()
    
    def register(self, username: str, password: str, name: str, 
                email: str, role: str, **kwargs) -> Tuple[bool, str]:
        """Register a new user"""
        if len(password) < config.PASSWORD_MIN_LENGTH:
            return False, f"Password must be at least {config.PASSWORD_MIN_LENGTH} characters"
        
        if role not in config.ROLES:
            return False, f"Invalid role. Must be one of: {', '.join(config.ROLES)}"
        
        if self.user_database.get_user_by_username(username):
            return False, "Username already exists"
        
        password_hash, salt = self.password_hasher.hash_password(password)
        
        user_id = self.user_database.create_user(
            username=username,
            password_hash=password_hash,
            salt=salt,
            name=name,
            email=email,
            role=role,
            **kwargs
        )
        
        if user_id:
            return True, "User created successfully"
        else:
            return False, "Failed to create user"
    
    def logout(self):
        """End current session"""
        self.current_session = None
    
    def is_authenticated(self) -> bool:
        """Check if there's an active session"""
        if not self.current_session:
            return False
        
        if self.current_session.is_expired():
            self.current_session = None
            return False
        
        self.current_session.update_activity()
        return True
    
    def get_current_user(self) -> Optional[User]:
        """Get currently logged in user"""
        if self.is_authenticated():
            return self.current_session.user
        return None