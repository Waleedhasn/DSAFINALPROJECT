# gui/head_dashboard.py - RESPONSIVE Head/Admin Dashboard

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor
import config
import time
from gui.components import *

class HeadDashboard(QMainWindow):
    """Responsive Head/Admin dashboard"""
    logout_requested = pyqtSignal()
    
    def __init__(self, user, database, auth_manager):
        super().__init__()
        self.user = user
        self.database = database
        self.auth_manager = auth_manager
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"{config.APP_NAME} - Admin Dashboard")
        
        # Responsive window size
        screen = QApplication.desktop().screenGeometry()
        width = min(int(screen.width() * 0.9), 1600)
        height = min(int(screen.height() * 0.9), 1000)
        x = (screen.width() - width) // 2
        y = (screen.height() - height) // 2
        self.setGeometry(x, y, width, height)
        
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        central.setLayout(main_layout)
        
        main_layout.addWidget(self.create_top_bar())
        
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        self.nav_panel = self.create_navigation()
        content_layout.addWidget(self.nav_panel)
        
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet(f"background-color: {config.COLORS['background']};")
        
        self.content_stack.addWidget(self.create_home_page())
        self.content_stack.addWidget(self.create_users_page())
        self.content_stack.addWidget(self.create_classes_page())
        self.content_stack.addWidget(self.create_complaints_page())
        self.content_stack.addWidget(self.create_analytics_page())
        
        content_layout.addWidget(self.content_stack, 1)
        
        main_layout.addLayout(content_layout)
        
        self.setStyleSheet(f"QMainWindow {{ background-color: {config.COLORS['background']}; }}")
    
    def create_top_bar(self):
        """Create responsive top bar"""
        bar = QFrame()
        bar.setFixedHeight(64)
        bar.setStyleSheet(f"QFrame {{ background-color: white; border-bottom: 1px solid {config.COLORS['border']}; }}")
        
        layout = QHBoxLayout()
        layout.setContentsMargins(24, 0, 24, 0)
        bar.setLayout(layout)
        
        logo = QLabel("🎓")
        logo.setStyleSheet("font-size: 32px;")
        layout.addWidget(logo)
        
        title = QLabel(config.APP_NAME)
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 20px; font-weight: 600;")
        layout.addWidget(title)
        
        layout.addStretch()
        
        role_badge = QLabel("ADMIN")
        role_badge.setStyleSheet(f"background-color: {config.COLORS['accent']}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;")
        layout.addWidget(role_badge)
        
        user_label = QLabel(self.user['name'])
        user_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 14px; font-weight: 500; margin-left: 12px;")
        layout.addWidget(user_label)
        
        avatar = Avatar(self.user['name'], 40)
        layout.addWidget(avatar)
        
        logout_btn = ModernButton("Logout", 'secondary')
        logout_btn.clicked.connect(self.handle_logout)
        layout.addWidget(logout_btn)
        
        return bar
    
    def create_navigation(self):
        """Create responsive navigation"""
        nav = QFrame()
        nav.setMinimumWidth(200)
        nav.setMaximumWidth(280)
        nav.setStyleSheet(f"QFrame {{ background-color: white; border-right: 1px solid {config.COLORS['border']}; }}")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 24, 0, 24)
        layout.setSpacing(4)
        nav.setLayout(layout)
        
        nav_items = [
            ("🏠", "Dashboard", 0),
            ("👥", "Users", 1),
            ("📚", "All Classes", 2),
            ("💬", "Complaints", 3),
            ("📊", "Analytics", 4),
        ]
        
        self.nav_buttons = []
        
        for icon, text, index in nav_items:
            btn = self.create_nav_button(icon, text, index)
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        layout.addStretch()
        
        self.nav_buttons[0].setProperty('active', True)
        self.nav_buttons[0].style().polish(self.nav_buttons[0])
        
        return nav
    
    def create_nav_button(self, icon, text, index):
        """Create nav button"""
        btn = QPushButton(f"{icon}  {text}")
        btn.setFixedHeight(48)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.switch_page(index))
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {config.COLORS['text_secondary']};
                border: none;
                padding: 12px 24px;
                text-align: left;
                font-size: 14px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {config.COLORS['hover']};
            }}
            QPushButton[active="true"] {{
                background-color: {config.COLORS['primary_light']}22;
                color: {config.COLORS['primary']};
                border-left: 3px solid {config.COLORS['primary']};
            }}
        """)
        
        return btn
    
    def switch_page(self, index):
        """Switch page"""
        self.content_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty('active', i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        
        if index == 1:
            self.refresh_users()
        elif index == 2:
            self.refresh_classes()
        elif index == 3:
            self.refresh_complaints()
    
    def create_home_page(self):
        """Create responsive home page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        welcome = QLabel("Admin Dashboard 🛠️")
        welcome.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 28px; font-weight: 600;")
        layout.addWidget(welcome)
        
        # Responsive stats grid
        stats_widget = QWidget()
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        stats_widget.setLayout(stats_layout)
        
        students = self.database.get_users_by_role(config.ROLE_STUDENT)
        teachers = self.database.get_users_by_role(config.ROLE_TEACHER)
        complaints = self.database.get_complaints()
        pending_complaints = [c for c in complaints if c['status'] == 'pending']
        all_classes = list(self.database.classes.values())
        
        stats = [
            ("👥", "Total Users", str(len(students) + len(teachers)), config.COLORS['primary']),
            ("🎓", "Students", str(len(students)), config.COLORS['secondary']),
            ("👨‍🏫", "Teachers", str(len(teachers)), config.COLORS['warning']),
            ("📚", "Classes", str(len(all_classes)), config.COLORS['primary']),
            ("💬", "Pending Complaints", str(len(pending_complaints)), config.COLORS['accent']),
        ]
        
        # Calculate responsive columns
        columns = 3
        for i, (icon, label, value, color) in enumerate(stats):
            row = i // columns
            col = i % columns
            card = self.create_stat_card(icon, label, value, color)
            stats_layout.addWidget(card, row, col)
        
        layout.addWidget(stats_widget)
        
        # System info
        info_frame = QFrame()
        info_frame.setStyleSheet(f"""
            QFrame {{
                background: {config.COLORS['primary_light']}22;
                border-left: 4px solid {config.COLORS['primary']};
                border-radius: 4px;
                padding: 16px;
            }}
        """)
        
        info_layout = QVBoxLayout()
        info_frame.setLayout(info_layout)
        
        info_title = QLabel("ℹ️ System Information")
        info_title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-weight: 600;")
        info_layout.addWidget(info_title)
        
        info_text = QLabel(f"Version: {config.APP_VERSION} | Organization: {config.ORGANIZATION}")
        info_text.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        info_layout.addWidget(info_text)
        
        layout.addWidget(info_frame)
        
        # Quick actions
        actions_label = QLabel("⚡ Quick Actions")
        actions_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 18px; font-weight: 600;")
        layout.addWidget(actions_label)
        
        actions_layout = QHBoxLayout()
        
        view_users_btn = ModernButton("👥 View Users", 'primary')
        view_users_btn.clicked.connect(lambda: self.switch_page(1))
        actions_layout.addWidget(view_users_btn)
        
        view_complaints_btn = ModernButton("💬 View Complaints", 'primary')
        view_complaints_btn.clicked.connect(lambda: self.switch_page(3))
        actions_layout.addWidget(view_complaints_btn)
        
        actions_layout.addStretch()
        
        layout.addLayout(actions_layout)
        
        layout.addStretch()
        
        return page
    
    def create_stat_card(self, icon, label, value, color):
        """Create responsive stat card"""
        card = QFrame()
        card.setMinimumHeight(120)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
                border-left: 4px solid {color};
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 16, 20, 16)
        card.setLayout(layout)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px;")
        layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 28px; font-weight: 600;")
        layout.addWidget(value_label)
        
        label_label = QLabel(label)
        label_label.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-size: 13px;")
        layout.addWidget(label_label)
        
        return card
    
    def create_users_page(self):
        """Create responsive users page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("User Management")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Role filter
        header_layout.addWidget(QLabel("Filter:"))
        
        self.role_filter = QComboBox()
        self.role_filter.setMinimumHeight(40)
        self.role_filter.addItem("All Users", None)
        self.role_filter.addItem("Students", config.ROLE_STUDENT)
        self.role_filter.addItem("Teachers", config.ROLE_TEACHER)
        self.role_filter.currentIndexChanged.connect(self.refresh_users)
        header_layout.addWidget(self.role_filter)
        
        layout.addLayout(header_layout)
        
        # Users table
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels(["Name", "Username", "Email", "Role", "Department", "Actions"])
        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.setStyleSheet(f"""
            QTableWidget {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
            }}
            QHeaderView::section {{
                background-color: {config.COLORS['background']};
                padding: 12px;
                font-weight: 600;
            }}
        """)
        
        scroll.setWidget(self.users_table)
        layout.addWidget(scroll)
        
        self.refresh_users()
        
        return page
    
    def refresh_users(self):
        """Refresh users table"""
        role = self.role_filter.currentData() if hasattr(self, 'role_filter') else None
        
        if role:
            users = self.database.get_users_by_role(role)
        else:
            users = []
            for r in [config.ROLE_STUDENT, config.ROLE_TEACHER, config.ROLE_HEAD]:
                users.extend(self.database.get_users_by_role(r))
        
        self.users_table.setRowCount(len(users))
        
        for i, user in enumerate(users):
            self.users_table.setItem(i, 0, QTableWidgetItem(user['name']))
            self.users_table.setItem(i, 1, QTableWidgetItem(user['username']))
            self.users_table.setItem(i, 2, QTableWidgetItem(user['email']))
            
            role_item = QTableWidgetItem(user['role'].upper())
            role_colors = {
                config.ROLE_STUDENT: config.COLORS['primary'],
                config.ROLE_TEACHER: config.COLORS['secondary'],
                config.ROLE_HEAD: config.COLORS['accent']
            }
            role_item.setForeground(QColor(role_colors.get(user['role'], config.COLORS['text_primary'])))
            self.users_table.setItem(i, 3, role_item)
            
            self.users_table.setItem(i, 4, QTableWidgetItem(user.get('department', '-')))
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(4, 4, 4, 4)
            actions_layout.setSpacing(8)
            actions_widget.setLayout(actions_layout)
            
            view_btn = ModernButton("View", 'secondary')
            view_btn.clicked.connect(lambda checked, u=user: self.view_user(u))
            actions_layout.addWidget(view_btn)
            
            self.users_table.setCellWidget(i, 5, actions_widget)
    
    def create_classes_page(self):
        """Create responsive all classes page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("All Classes")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        self.classes_container = QWidget()
        self.classes_grid = QGridLayout()
        self.classes_grid.setSpacing(20)
        self.classes_container.setLayout(self.classes_grid)
        
        scroll.setWidget(self.classes_container)
        layout.addWidget(scroll)
        
        self.refresh_classes()
        
        return page
    
    def refresh_classes(self):
        """Refresh classes with responsive grid"""
        while self.classes_grid.count():
            item = self.classes_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        all_classes = list(self.database.classes.values())
        
        if all_classes:
            # Responsive columns
            window_width = self.width()
            columns = max(1, min(3, window_width // 350))
            
            row, col = 0, 0
            for cls in all_classes:
                card = ClassCard(cls['name'], cls['teacher_name'], cls['class_code'])
                card.clicked.connect(lambda c=cls: self.view_class(c))
                self.classes_grid.addWidget(card, row, col)
                
                col += 1
                if col >= columns:
                    col = 0
                    row += 1
        else:
            empty = EmptyState("No classes in the system yet", "📚")
            self.classes_grid.addWidget(empty, 0, 0, 1, 3)
    
    def create_complaints_page(self):
        """Create responsive complaints page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("Complaints Management")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        # Complaints table
        self.complaints_table = QTableWidget()
        self.complaints_table.setColumnCount(6)
        self.complaints_table.setHorizontalHeaderLabels(["User", "Role", "Subject", "Status", "Date", "Actions"])
        self.complaints_table.horizontalHeader().setStretchLastSection(True)
        self.complaints_table.setStyleSheet(f"""
            QTableWidget {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
            }}
            QHeaderView::section {{
                background-color: {config.COLORS['background']};
                padding: 12px;
                font-weight: 600;
            }}
        """)
        
        layout.addWidget(self.complaints_table)
        
        self.refresh_complaints()
        
        return page
    
    def refresh_complaints(self):
        """Refresh complaints"""
        complaints = self.database.get_complaints()
        
        self.complaints_table.setRowCount(len(complaints))
        
        for i, complaint in enumerate(complaints):
            user = self.database.get_user(complaint['user_id'])
            user_name = user['name'] if user else complaint['user_id']
            
            self.complaints_table.setItem(i, 0, QTableWidgetItem(user_name))
            self.complaints_table.setItem(i, 1, QTableWidgetItem(complaint['user_role'].upper()))
            self.complaints_table.setItem(i, 2, QTableWidgetItem(complaint['subject']))
            
            status_item = QTableWidgetItem(complaint['status'].upper())
            status_item.setForeground(QColor(config.COLORS['secondary'] if complaint['status'] == 'resolved' else config.COLORS['warning']))
            self.complaints_table.setItem(i, 3, status_item)
            
            self.complaints_table.setItem(i, 4, QTableWidgetItem(time.strftime('%Y-%m-%d', time.localtime(complaint['created_at']))))
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(4, 4, 4, 4)
            actions_layout.setSpacing(8)
            actions_widget.setLayout(actions_layout)
            
            view_btn = ModernButton("View", 'secondary')
            view_btn.clicked.connect(lambda checked, c=complaint: self.view_complaint(c))
            actions_layout.addWidget(view_btn)
            
            if complaint['status'] == 'pending':
                resolve_btn = ModernButton("Resolve", 'primary')
                resolve_btn.clicked.connect(lambda checked, c=complaint: self.resolve_complaint(c))
                actions_layout.addWidget(resolve_btn)
            
            self.complaints_table.setCellWidget(i, 5, actions_widget)
    
    def create_analytics_page(self):
        """Create analytics page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("System Analytics")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        # Analytics grid
        analytics_widget = QWidget()
        analytics_layout = QGridLayout()
        analytics_layout.setSpacing(20)
        analytics_widget.setLayout(analytics_layout)
        
        # Calculate statistics
        all_classes = list(self.database.classes.values())
        all_assignments = list(self.database.assignments.values())
        all_submissions = list(self.database.submissions.values())
        graded_submissions = [s for s in all_submissions if s.get('grade') is not None]
        
        analytics = [
            ("📚", "Total Classes", str(len(all_classes)), config.COLORS['primary']),
            ("📝", "Total Assignments", str(len(all_assignments)), config.COLORS['secondary']),
            ("📤", "Total Submissions", str(len(all_submissions)), config.COLORS['warning']),
            ("✅", "Graded Submissions", str(len(graded_submissions)), config.COLORS['secondary']),
        ]
        
        columns = 2
        for i, (icon, label, value, color) in enumerate(analytics):
            row = i // columns
            col = i % columns
            card = self.create_stat_card(icon, label, value, color)
            analytics_layout.addWidget(card, row, col)
        
        layout.addWidget(analytics_widget)
        
        layout.addStretch()
        
        return page
    
    def view_user(self, user):
        """View user details"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"User: {user['name']}")
        dialog.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        info = [
            ("Name", user['name']),
            ("Username", user['username']),
            ("Email", user['email']),
            ("Role", user['role'].upper()),
            ("Department", user.get('department', '-')),
            ("Student ID", user.get('student_id', '-')),
            ("Created", time.strftime('%Y-%m-%d', time.localtime(user['created_at']))),
            ("Status", "Active" if user.get('is_active', True) else "Inactive"),
        ]
        
        for label, value in info:
            row = QHBoxLayout()
            
            label_widget = QLabel(f"{label}:")
            label_widget.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-weight: 500;")
            label_widget.setFixedWidth(120)
            row.addWidget(label_widget)
            
            value_widget = QLabel(value)
            value_widget.setStyleSheet(f"color: {config.COLORS['text_primary']};")
            row.addWidget(value_widget)
            
            row.addStretch()
            
            layout.addLayout(row)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def view_class(self, cls):
        """View class details"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Class: {cls['name']}")
        dialog.setMinimumSize(600, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        info_label = QLabel(f"Teacher: {cls['teacher_name']}\nCode: {cls['class_code']}")
        info_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(info_label)
        
        if cls.get('description'):
            desc = QLabel(cls['description'])
            desc.setWordWrap(True)
            layout.addWidget(desc)
        
        students = self.database.get_class_students(cls['class_id'])
        students_label = QLabel(f"Enrolled Students: {len(students)}")
        students_label.setStyleSheet("font-weight: 600;")
        layout.addWidget(students_label)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def view_complaint(self, complaint):
        """View complaint details"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Complaint Details")
        dialog.setMinimumSize(600, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        user = self.database.get_user(complaint['user_id'])
        user_label = QLabel(f"From: {user['name'] if user else complaint['user_id']} ({complaint['user_role'].upper()})")
        user_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-weight: 600;")
        layout.addWidget(user_label)
        
        subject_label = QLabel(f"Subject: {complaint['subject']}")
        subject_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 16px;")
        layout.addWidget(subject_label)
        
        desc_label = QLabel("Description:")
        desc_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(desc_label)
        
        desc_text = QTextEdit()
        desc_text.setReadOnly(True)
        desc_text.setText(complaint['description'])
        layout.addWidget(desc_text)
        
        if complaint.get('response'):
            response_label = QLabel("Response:")
            response_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
            layout.addWidget(response_label)
            
            response_text = QTextEdit()
            response_text.setReadOnly(True)
            response_text.setText(complaint['response'])
            layout.addWidget(response_text)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def resolve_complaint(self, complaint):
        """Resolve complaint"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Resolve Complaint")
        dialog.setMinimumSize(500, 300)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Response:"))
        
        response_input = ModernTextEdit("Enter your response...")
        layout.addWidget(response_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = ModernButton("Cancel", 'secondary')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        resolve_btn = ModernButton("Resolve", 'primary')
        resolve_btn.clicked.connect(lambda: self.do_resolve_complaint(complaint, response_input.toPlainText(), dialog))
        btn_layout.addWidget(resolve_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def do_resolve_complaint(self, complaint, response, dialog):
        """Actually resolve complaint"""
        if not response:
            QMessageBox.warning(dialog, "Error", "Please enter a response")
            return
        
        updates = {
            'status': 'resolved',
            'response': response,
            'resolved_at': time.time()
        }
        
        self.database.update_complaint(complaint['complaint_id'], updates)
        
        QMessageBox.information(dialog, "Success", "Complaint resolved!")
        dialog.accept()
        self.refresh_complaints()
    
    def handle_logout(self):
        """Handle logout"""
        reply = QMessageBox.question(self, 'Logout', 'Are you sure?', 
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.auth_manager.logout()
            self.logout_requested.emit()
            self.close()
    
    def resizeEvent(self, event):
        """Handle window resize for responsive layout"""
        super().resizeEvent(event)
        if hasattr(self, 'classes_container'):
            self.refresh_classes()