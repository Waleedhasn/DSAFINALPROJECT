# backend/database.py - Complete User Database Management

import json
import os
import time
import secrets
from typing import Optional, Dict, List, Any
import config
from backend.auth import PasswordHasher

class UserDatabase:
    """Complete JSON-based database for the portal"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = config.DATABASE_PATH
        
        self.db_path = db_path
        self.users: Dict[str, Dict[str, Any]] = {}
        self.username_index: Dict[str, str] = {}
        self.classes: Dict[str, Dict[str, Any]] = {}
        self.assignments: Dict[str, Dict[str, Any]] = {}
        self.submissions: Dict[str, Dict[str, Any]] = {}
        self.complaints: Dict[str, Dict[str, Any]] = {}
        self.enrollments: Dict[str, List[str]] = {}  # class_id -> [student_ids]
        
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._load_database()
    
    def _load_database(self):
        """Load database from file"""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'r') as f:
                    data = json.load(f)
                    self.users = data.get('users', {})
                    self.classes = data.get('classes', {})
                    self.assignments = data.get('assignments', {})
                    self.submissions = data.get('submissions', {})
                    self.complaints = data.get('complaints', {})
                    self.enrollments = data.get('enrollments', {})
                    self._rebuild_indexes()
            except Exception as e:
                print(f"Error loading database: {e}")
                self._initialize_default_users()
        else:
            self._initialize_default_users()
    
    def _save_database(self):
        """Save database to file"""
        try:
            data = {
                'users': self.users,
                'classes': self.classes,
                'assignments': self.assignments,
                'submissions': self.submissions,
                'complaints': self.complaints,
                'enrollments': self.enrollments,
                'last_updated': time.time()
            }
            with open(self.db_path, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving database: {e}")
            return False
    
    def _rebuild_indexes(self):
        """Rebuild indexes"""
        self.username_index = {
            user['username']: user_id 
            for user_id, user in self.users.items()
        }
    
    def _initialize_default_users(self):
        """Create default users"""
        hasher = PasswordHasher()
        
        for key, user_info in config.DEFAULT_USERS.items():
            password_hash, salt = hasher.hash_password(user_info['password'])
            user_id = f"user_{secrets.token_hex(8)}"
            
            self.users[user_id] = {
                'user_id': user_id,
                'username': user_info['username'],
                'password_hash': password_hash,
                'salt': salt,
                'name': user_info['name'],
                'email': user_info['email'],
                'role': user_info['role'],
                'department': user_info.get('department', ''),
                'student_id': user_info.get('student_id', None),
                'created_at': time.time(),
                'last_login': None,
                'is_active': True
            }
        
        self._rebuild_indexes()
        self._save_database()
    
    # ==================== User Management ====================
    
    def create_user(self, username: str, password_hash: str, salt: str,
                   name: str, email: str, role: str, **kwargs) -> Optional[str]:
        """Create a new user"""
        if username in self.username_index:
            return None
        
        user_id = f"user_{secrets.token_hex(8)}"
        
        self.users[user_id] = {
            'user_id': user_id,
            'username': username,
            'password_hash': password_hash,
            'salt': salt,
            'name': name,
            'email': email,
            'role': role,
            'department': kwargs.get('department', ''),
            'student_id': kwargs.get('student_id', None),
            'created_at': time.time(),
            'last_login': None,
            'is_active': True
        }
        
        self.username_index[username] = user_id
        self._save_database()
        return user_id
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        user_id = self.username_index.get(username)
        return self.users.get(user_id) if user_id else None
    
    def get_users_by_role(self, role: str) -> List[Dict[str, Any]]:
        """Get all users with a specific role"""
        return [user for user in self.users.values() 
                if user['role'] == role and user.get('is_active', True)]
    
    def update_last_login(self, user_id: str) -> bool:
        """Update user's last login"""
        if user_id in self.users:
            self.users[user_id]['last_login'] = time.time()
            self._save_database()
            return True
        return False
    
    # ==================== Class Management ====================
    
    def create_class(self, class_data: dict) -> str:
        """Create a new class"""
        class_id = f"class_{secrets.token_hex(8)}"
        class_code = ''.join(secrets.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(6))
        
        self.classes[class_id] = {
            'class_id': class_id,
            'class_code': class_code,
            'name': class_data['name'],
            'description': class_data.get('description', ''),
            'teacher_id': class_data['teacher_id'],
            'teacher_name': class_data['teacher_name'],
            'created_at': class_data.get('created_at', time.time())
        }
        
        self.enrollments[class_id] = []
        self._save_database()
        return class_id
    
    def get_class(self, class_id: str) -> Optional[Dict]:
        """Get class by ID"""
        return self.classes.get(class_id)
    
    def get_class_by_code(self, class_code: str) -> Optional[Dict]:
        """Get class by code"""
        for cls in self.classes.values():
            if cls['class_code'] == class_code.upper():
                return cls
        return None
    
    def get_teacher_classes(self, teacher_id: str) -> List[Dict]:
        """Get all classes taught by a teacher"""
        return [cls for cls in self.classes.values() 
                if cls['teacher_id'] == teacher_id]
    
    def get_student_classes(self, student_id: str) -> List[Dict]:
        """Get all classes a student is enrolled in"""
        enrolled_classes = []
        for class_id, students in self.enrollments.items():
            if student_id in students:
                cls = self.classes.get(class_id)
                if cls:
                    enrolled_classes.append(cls)
        return enrolled_classes
    
    def enroll_student(self, class_id: str, student_id: str) -> bool:
        """Enroll a student in a class"""
        if class_id not in self.classes:
            return False
        
        if class_id not in self.enrollments:
            self.enrollments[class_id] = []
        
        if student_id not in self.enrollments[class_id]:
            self.enrollments[class_id].append(student_id)
            self._save_database()
            return True
        
        return False
    
    def get_class_students(self, class_id: str) -> List[str]:
        """Get all students enrolled in a class"""
        return self.enrollments.get(class_id, [])
    
    # ==================== Assignment Management ====================
    
    def create_assignment(self, assignment_data: dict) -> str:
        """Create a new assignment"""
        assignment_id = f"assign_{secrets.token_hex(8)}"
        
        self.assignments[assignment_id] = {
            'assignment_id': assignment_id,
            'class_id': assignment_data['class_id'],
            'title': assignment_data['title'],
            'description': assignment_data['description'],
            'due_date': assignment_data['due_date'],
            'max_score': assignment_data['max_score'],
            'created_at': assignment_data.get('created_at', time.time())
        }
        
        self._save_database()
        return assignment_id
    
    def get_assignment(self, assignment_id: str) -> Optional[Dict]:
        """Get assignment by ID"""
        return self.assignments.get(assignment_id)
    
    def get_class_assignments(self, class_id: str) -> List[Dict]:
        """Get all assignments for a class"""
        return [assign for assign in self.assignments.values() 
                if assign['class_id'] == class_id]
    
    # ==================== Submission Management ====================
    
    def create_submission(self, submission_data: dict) -> str:
        """Create a new submission"""
        submission_id = f"sub_{secrets.token_hex(8)}"
        
        self.submissions[submission_id] = {
            'submission_id': submission_id,
            'assignment_id': submission_data['assignment_id'],
            'student_id': submission_data['student_id'],
            'content': submission_data['content'],
            'submitted_at': submission_data.get('submitted_at', time.time()),
            'grade': None,
            'feedback': '',
            'graded_at': None
        }
        
        self._save_database()
        return submission_id
    
    def get_submission(self, submission_id: str) -> Optional[Dict]:
        """Get submission by ID"""
        return self.submissions.get(submission_id)
    
    def get_assignment_submissions(self, assignment_id: str) -> List[Dict]:
        """Get all submissions for an assignment"""
        return [sub for sub in self.submissions.values() 
                if sub['assignment_id'] == assignment_id]
    
    def get_student_submissions(self, student_id: str) -> List[Dict]:
        """Get all submissions by a student"""
        return [sub for sub in self.submissions.values() 
                if sub['student_id'] == student_id]
    
    def update_submission(self, submission_id: str, updates: dict) -> bool:
        """Update a submission (for grading)"""
        if submission_id not in self.submissions:
            return False
        
        submission = self.submissions[submission_id]
        
        if 'grade' in updates:
            submission['grade'] = updates['grade']
        if 'feedback' in updates:
            submission['feedback'] = updates['feedback']
        if 'graded_at' in updates:
            submission['graded_at'] = updates['graded_at']
        
        self._save_database()
        return True
    
    # ==================== Complaint Management ====================
    
    def create_complaint(self, complaint_data: dict) -> str:
        """Create a new complaint"""
        complaint_id = f"complaint_{secrets.token_hex(8)}"
        
        self.complaints[complaint_id] = {
            'complaint_id': complaint_id,
            'user_id': complaint_data['user_id'],
            'user_role': complaint_data['user_role'],
            'subject': complaint_data['subject'],
            'description': complaint_data['description'],
            'status': complaint_data.get('status', 'pending'),
            'created_at': complaint_data.get('created_at', time.time()),
            'response': '',
            'resolved_at': None
        }
        
        self._save_database()
        return complaint_id
    
    def get_complaint(self, complaint_id: str) -> Optional[Dict]:
        """Get complaint by ID"""
        return self.complaints.get(complaint_id)
    
    def get_complaints(self, user_id: Optional[str] = None) -> List[Dict]:
        """Get complaints, optionally filtered by user"""
        if user_id:
            return [comp for comp in self.complaints.values() 
                   if comp['user_id'] == user_id]
        return list(self.complaints.values())
    
    def update_complaint(self, complaint_id: str, updates: dict) -> bool:
        """Update a complaint"""
        if complaint_id not in self.complaints:
            return False
        
        complaint = self.complaints[complaint_id]
        
        if 'status' in updates:
            complaint['status'] = updates['status']
        if 'response' in updates:
            complaint['response'] = updates['response']
        if 'resolved_at' in updates:
            complaint['resolved_at'] = updates['resolved_at']
        
        self._save_database()
        return True