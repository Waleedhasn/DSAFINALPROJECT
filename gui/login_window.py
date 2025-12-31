# gui/login_window.py - Fixed imports

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
import config
from gui.components import ModernButton, ModernLineEdit

class LoginWindow(QWidget):
    """Login window"""
    login_successful = pyqtSignal(dict)
    
    def __init__(self, auth_manager):
        super().__init__()
        self.auth_manager = auth_manager
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"{config.APP_NAME} - Login")
        self.setFixedSize(900, 600)
        
        # Center window
        screen = QApplication.desktop().screenGeometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)
        
        # Left panel
        left = self.create_branding_panel()
        main_layout.addWidget(left)
        
        # Right panel
        right = self.create_login_panel()
        main_layout.addWidget(right)
    
    def create_branding_panel(self):
        """Create branding panel"""
        panel = QFrame()
        panel.setFixedWidth(450)
        panel.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {config.COLORS['primary']},
                    stop:1 {config.COLORS['primary_dark']}
                );
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 50, 50, 50)
        panel.setLayout(layout)
        
        layout.addStretch()
        
        logo = QLabel("🎓")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("font-size: 80px;")
        layout.addWidget(logo)
        
        title = QLabel(config.APP_NAME)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: white; font-size: 32px; font-weight: bold;")
        layout.addWidget(title)
        
        subtitle = QLabel(config.ORGANIZATION)
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9); font-size: 18px;")
        layout.addWidget(subtitle)
        
        layout.addStretch()
        
        version = QLabel(f"Version {config.APP_VERSION}")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("color: rgba(255, 255, 255, 0.6); font-size: 12px;")
        layout.addWidget(version)
        
        return panel
    
    def create_login_panel(self):
        """Create login panel"""
        panel = QFrame()
        panel.setStyleSheet(f"background-color: {config.COLORS['surface']};")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setSpacing(24)
        panel.setLayout(layout)
        
        layout.addStretch()
        
        welcome = QLabel("Welcome Back!")
        welcome.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 28px; font-weight: 600;")
        layout.addWidget(welcome)
        
        instruction = QLabel("Sign in to continue")
        instruction.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-size: 14px;")
        layout.addWidget(instruction)
        
        layout.addSpacing(20)
        
        # Username
        username_label = QLabel("Username")
        username_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 13px; font-weight: 500;")
        layout.addWidget(username_label)
        
        self.username_input = ModernLineEdit("Enter your username")
        self.username_input.returnPressed.connect(self.handle_login)
        layout.addWidget(self.username_input)
        
        # Password
        password_label = QLabel("Password")
        password_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 13px; font-weight: 500;")
        layout.addWidget(password_label)
        
        self.password_input = ModernLineEdit("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.handle_login)
        layout.addWidget(self.password_input)
        
        layout.addSpacing(10)
        
        # Login button
        self.login_btn = ModernButton("Sign In", 'primary')
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)
        
        # Signup link
        signup_layout = QHBoxLayout()
        signup_layout.addStretch()
        
        signup_label = QLabel("Don't have an account?")
        signup_label.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-size: 13px;")
        signup_layout.addWidget(signup_label)
        
        signup_btn = QPushButton("Sign Up")
        signup_btn.setCursor(Qt.PointingHandCursor)
        signup_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {config.COLORS['primary']};
                border: none;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                text-decoration: underline;
            }}
        """)
        signup_btn.clicked.connect(self.show_signup)
        signup_layout.addWidget(signup_btn)
        
        signup_layout.addStretch()
        layout.addLayout(signup_layout)
        
        layout.addStretch()
        
        return panel
    
    def handle_login(self):
        """Handle login"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password")
            return
        
        self.login_btn.setEnabled(False)
        self.login_btn.setText("Signing in...")
        QApplication.processEvents()
        
        success, message, user_dict = self.auth_manager.login(username, password)
        
        if success:
            self.login_successful.emit(user_dict)
            self.close()
        else:
            QMessageBox.warning(self, "Login Failed", message)
            self.login_btn.setEnabled(True)
            self.login_btn.setText("Sign In")
            self.password_input.clear()
    
    def show_signup(self):
        """Show signup window"""
        signup = SignupWindow(self.auth_manager)
        signup.signup_successful.connect(self.on_signup_success)
        signup.exec_()
    
    def on_signup_success(self):
        """Handle successful signup"""
        QMessageBox.information(self, "Success", "Account created! Please login.")


class SignupWindow(QDialog):
    """Signup window"""
    signup_successful = pyqtSignal()
    
    def __init__(self, auth_manager):
        super().__init__()
        self.auth_manager = auth_manager
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Sign Up - Create Account")
        self.setFixedSize(600, 700)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        self.setLayout(layout)
        
        # Title
        title = QLabel("Create Account")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        # Role selection
        role_label = QLabel("Select Role *")
        role_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 13px; font-weight: 500;")
        layout.addWidget(role_label)
        
        self.role_combo = QComboBox()
        self.role_combo.setMinimumHeight(48)
        self.role_combo.addItem("Student", config.ROLE_STUDENT)
        self.role_combo.addItem("Teacher", config.ROLE_TEACHER)
        self.role_combo.addItem("Head/Admin", config.ROLE_HEAD)
        self.role_combo.setStyleSheet(f"""
            QComboBox {{
                border: 1px solid {config.COLORS['border']};
                border-radius: 4px;
                padding: 12px 16px;
                font-size: 14px;
                background: white;
            }}
        """)
        layout.addWidget(self.role_combo)
        
        # Full Name
        layout.addWidget(QLabel("Full Name *"))
        self.name_input = ModernLineEdit("e.g., John Doe")
        layout.addWidget(self.name_input)
        
        # Username
        layout.addWidget(QLabel("Username *"))
        self.username_input = ModernLineEdit("Choose a unique username")
        layout.addWidget(self.username_input)
        
        # Email
        layout.addWidget(QLabel("Email *"))
        self.email_input = ModernLineEdit("your.email@uet.edu.pk")
        layout.addWidget(self.email_input)
        
        # Password
        layout.addWidget(QLabel("Password *"))
        self.password_input = ModernLineEdit("Minimum 6 characters")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        # Department
        layout.addWidget(QLabel("Department"))
        self.dept_input = ModernLineEdit("e.g., Computer Science")
        layout.addWidget(self.dept_input)
        
        # Student ID (conditional)
        self.student_id_label = QLabel("Student ID (for students)")
        layout.addWidget(self.student_id_label)
        self.student_id_input = ModernLineEdit("e.g., 2024-CS-51")
        layout.addWidget(self.student_id_input)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = ModernButton("Cancel", 'secondary')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        signup_btn = ModernButton("Create Account", 'primary')
        signup_btn.clicked.connect(self.handle_signup)
        btn_layout.addWidget(signup_btn)
        
        layout.addLayout(btn_layout)
    
    def handle_signup(self):
        """Handle signup"""
        role = self.role_combo.currentData()
        name = self.name_input.text().strip()
        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        department = self.dept_input.text().strip()
        student_id = self.student_id_input.text().strip() if role == config.ROLE_STUDENT else None
        
        if not all([name, username, email, password]):
            QMessageBox.warning(self, "Error", "Please fill all required fields")
            return
        
        success, message = self.auth_manager.register(
            username=username,
            password=password,
            name=name,
            email=email,
            role=role,
            department=department,
            student_id=student_id
        )
        
        if success:
            self.signup_successful.emit()
            self.accept()
        else:
            QMessageBox.warning(self, "Signup Failed", message)