# main.py - Fixed Main Application Entry Point

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt

import config
from backend.database import UserDatabase
from backend.auth import AuthenticationManager
from backend.core import AssignmentPortal

from gui.login_window import LoginWindow
from gui.student_dashboard import StudentDashboard
from gui.teacher_dashboard import TeacherDashboard
from gui.head_dashboard import HeadDashboard


class Application:
    """Main application controller"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setStyle('Fusion')
        
        # Suppress Qt warnings
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
        os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
        
        # Initialize backend
        self.user_database = UserDatabase()
        self.auth_manager = AuthenticationManager(self.user_database)
        self.portal = AssignmentPortal()
        
        # Current window
        self.current_window = None
        
        # Show login window
        self.show_login()
    
    def show_login(self):
        """Show login window"""
        self.current_window = LoginWindow(self.auth_manager)
        self.current_window.login_successful.connect(self.on_login_success)
        self.current_window.show()
    
    def on_login_success(self, user_dict):
        """Handle successful login"""
        role = user_dict.get('role')
        
        # Route to appropriate dashboard based on role
        if role == config.ROLE_STUDENT:
            self.show_student_dashboard(user_dict)
        elif role == config.ROLE_TEACHER:
            self.show_teacher_dashboard(user_dict)
        elif role == config.ROLE_HEAD:
            self.show_head_dashboard(user_dict)
        else:
            QMessageBox.critical(
                None,
                "Error",
                f"Unknown user role: {role}"
            )
            self.show_login()
    
    def show_student_dashboard(self, user_dict):
        """Show student dashboard"""
        self.current_window = StudentDashboard(
            user_dict, 
            self.user_database, 
            self.auth_manager
        )
        self.current_window.logout_requested.connect(self.on_logout)
        self.current_window.show()
    
    def show_teacher_dashboard(self, user_dict):
        """Show teacher dashboard"""
        self.current_window = TeacherDashboard(
            user_dict, 
            self.user_database, 
            self.auth_manager
        )
        self.current_window.logout_requested.connect(self.on_logout)
        self.current_window.show()
    
    def show_head_dashboard(self, user_dict):
        """Show head/admin dashboard"""
        self.current_window = HeadDashboard(
            user_dict, 
            self.user_database,
            self.auth_manager
        )
        self.current_window.logout_requested.connect(self.on_logout)
        self.current_window.show()
    
    def on_logout(self):
        """Handle logout"""
        if self.current_window:
            self.current_window.close()
        self.auth_manager.logout()
        self.show_login()
    
    def run(self):
        """Run the application"""
        return self.app.exec_()


def main():
    """Main entry point"""
    try:
        app = Application()
        sys.exit(app.run())
    except Exception as e:
        print(f"Critical error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()