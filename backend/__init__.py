# backend/__init__.py

from .core import (
    AssignmentPortal,
    Student,
    Course,
    Assignment,
    Submission,
    PlagiarismDetector,
    AVLTree,
    HashTableChaining,
    Graph
)

from .auth import (
    User,
    AuthenticationManager,
    PasswordHasher,
    Session
)

from .database import UserDatabase

__all__ = [
    # Core
    'AssignmentPortal',
    'Student',
    'Course',
    'Assignment',
    'Submission',
    'PlagiarismDetector',
    'AVLTree',
    'HashTableChaining',
    'Graph',
    # Auth
    'User',
    'AuthenticationManager',
    'PasswordHasher',
    'Session',
    # Database
    'UserDatabase',
]