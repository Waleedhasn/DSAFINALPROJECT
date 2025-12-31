# config.py - Configuration Settings

import os

# Application Settings
APP_NAME = "UET Assignment Portal"
APP_VERSION = "2.0"
ORGANIZATION = "UET Lahore"

# Security Settings
PASSWORD_MIN_LENGTH = 6
SESSION_TIMEOUT = 3600  # 1 hour in seconds

# User Roles
ROLE_STUDENT = "student"
ROLE_TEACHER = "teacher"
ROLE_HEAD = "head"

ROLES = [ROLE_STUDENT, ROLE_TEACHER, ROLE_HEAD]

# Role Permissions
PERMISSIONS = {
    ROLE_STUDENT: {
        'view_courses': True,
        'submit_assignments': True,
        'view_grades': True,
        'join_classes': True,
        'view_profile': True,
    },
    ROLE_TEACHER: {
        'create_classes': True,
        'create_assignments': True,
        'grade_submissions': True,
        'check_plagiarism': True,
        'manage_class_students': True,
        'generate_class_code': True,
        'view_complaints': True,
    },
    ROLE_HEAD: {
        'manage_all_users': True,
        'view_all_classes': True,
        'view_all_complaints': True,
        'manage_registrations': True,
        'view_analytics': True,
        'manage_system': True,
    }
}

# UI Colors (Google Classroom inspired)
COLORS = {
    'primary': '#1967D2',
    'primary_dark': '#1557B0',
    'primary_light': '#4285F4',
    'secondary': '#34A853',
    'accent': '#EA4335',
    'warning': '#FBBC04',
    'background': '#F8F9FA',
    'surface': '#FFFFFF',
    'text_primary': '#202124',
    'text_secondary': '#5F6368',
    'border': '#DADCE0',
    'hover': '#F1F3F4',
}

# Database file path
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'data', 'portal.db')

# Default users for initial setup
DEFAULT_USERS = {
    'admin': {
        'username': 'admin',
        'password': 'admin123',
        'name': 'System Admin',
        'email': 'admin@uet.edu.pk',
        'role': ROLE_HEAD,
        'department': 'Administration'
    },
    'teacher1': {
        'username': 'teacher',
        'password': 'teacher123',
        'name': 'Dr. Ahmad Khan',
        'email': 'ahmad@uet.edu.pk',
        'role': ROLE_TEACHER,
        'department': 'Computer Science'
    },
    'student1': {
        'username': 'student',
        'password': 'student123',
        'name': 'Ali Hassan',
        'email': 'ali@uet.edu.pk',
        'role': ROLE_STUDENT,
        'department': 'Computer Science',
        'student_id': '2024-CS-001'
    }
}