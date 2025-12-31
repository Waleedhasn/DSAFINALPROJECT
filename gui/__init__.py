# gui/__init__.py

from .login_window import LoginWindow
from .student_dashboard import StudentDashboard
from .teacher_dashboard import TeacherDashboard
from .head_dashboard import HeadDashboard

__all__ = [
    'LoginWindow',
    'StudentDashboard',
    'TeacherDashboard',
    'HeadDashboard',
]