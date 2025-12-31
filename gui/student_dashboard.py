# gui/student_dashboard.py - ENHANCED WITH FILE UPLOAD

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon
import config
import time
import os
import shutil
from gui.components import *

class StudentDashboard(QMainWindow):
    """Enhanced Student dashboard with file upload support"""
    logout_requested = pyqtSignal()
    
    def __init__(self, user, database, auth_manager):
        super().__init__()
        self.user = user
        self.database = database
        self.auth_manager = auth_manager
        
        # Create uploads directory
        self.uploads_dir = os.path.join(os.path.dirname(__file__), '..', 'uploads', 'students', self.user['user_id'])
        os.makedirs(self.uploads_dir, exist_ok=True)
        
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"{config.APP_NAME} - Student Dashboard")
        
        # Make window responsive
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
        self.content_stack.addWidget(self.create_classes_page())
        self.content_stack.addWidget(self.create_assignments_page())
        self.content_stack.addWidget(self.create_grades_page())
        self.content_stack.addWidget(self.create_profile_page())
        self.content_stack.addWidget(self.create_complaints_page())
        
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
        
        user_label = QLabel(self.user['name'])
        user_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 14px; font-weight: 500;")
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
            ("🏠", "Home", 0),
            ("📚", "My Classes", 1),
            ("📝", "Assignments", 2),
            ("🎯", "Grades", 3),
            ("👤", "Profile", 4),
            ("💬", "Complaints", 5),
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
            self.refresh_classes()
        elif index == 2:
            self.refresh_assignments()
        elif index == 3:
            self.refresh_grades()
    
    def create_home_page(self):
        """Create responsive home page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        welcome = QLabel(f"Welcome, {self.user['name'].split()[0]}! 👋")
        welcome.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 28px; font-weight: 600;")
        layout.addWidget(welcome)
        
        # Responsive stats grid
        stats_widget = QWidget()
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        stats_widget.setLayout(stats_layout)
        
        classes = self.database.get_student_classes(self.user['user_id'])
        submissions = self.database.get_student_submissions(self.user['user_id'])
        graded = [s for s in submissions if s.get('grade') is not None]
        
        stats = [
            ("📚", "Enrolled Classes", str(len(classes)), config.COLORS['primary']),
            ("📝", "Submissions", str(len(submissions)), config.COLORS['secondary']),
            ("✅", "Graded", str(len(graded)), config.COLORS['warning']),
        ]
        
        for i, (icon, label, value, color) in enumerate(stats):
            card = self.create_stat_card(icon, label, value, color)
            stats_layout.addWidget(card, 0, i)
        
        layout.addWidget(stats_widget)
        
        join_btn = ModernButton("+ Join Class with Code", 'primary')
        join_btn.clicked.connect(self.join_class_dialog)
        layout.addWidget(join_btn)
        
        layout.addStretch()
        
        return page
    
    def create_stat_card(self, icon, label, value, color):
        """Create stat card"""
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
    
    def create_classes_page(self):
        """Create classes page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        header_layout = QHBoxLayout()
        
        title = QLabel("My Classes")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        join_btn = ModernButton("+ Join Class", 'primary')
        join_btn.clicked.connect(self.join_class_dialog)
        header_layout.addWidget(join_btn)
        
        layout.addLayout(header_layout)
        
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
        
        classes = self.database.get_student_classes(self.user['user_id'])
        
        if classes:
            # Calculate columns based on window width
            window_width = self.width()
            columns = max(1, min(3, window_width // 350))
            
            row, col = 0, 0
            for cls in classes:
                card = ClassCard(cls['name'], cls['teacher_name'], cls['class_code'])
                card.clicked.connect(lambda c=cls: self.view_class(c))
                self.classes_grid.addWidget(card, row, col)
                
                col += 1
                if col >= columns:
                    col = 0
                    row += 1
        else:
            empty = EmptyState("No classes yet. Join a class using the class code!", "📚")
            self.classes_grid.addWidget(empty, 0, 0, 1, 3)
    
    def create_assignments_page(self):
        """Create assignments page with file upload support"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("My Assignments")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        self.assignments_container = QWidget()
        self.assignments_layout = QVBoxLayout()
        self.assignments_layout.setSpacing(12)
        self.assignments_container.setLayout(self.assignments_layout)
        
        scroll.setWidget(self.assignments_container)
        layout.addWidget(scroll)
        
        self.refresh_assignments()
        
        return page
    
    def refresh_assignments(self):
        """Refresh assignments"""
        while self.assignments_layout.count():
            item = self.assignments_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        classes = self.database.get_student_classes(self.user['user_id'])
        assignments = []
        
        for cls in classes:
            class_assignments = self.database.get_class_assignments(cls['class_id'])
            for assign in class_assignments:
                assign['class_name'] = cls['name']
                assignments.append(assign)
        
        if assignments:
            for assign in assignments:
                submissions = self.database.get_assignment_submissions(assign['assignment_id'])
                my_submission = next((s for s in submissions if s['student_id'] == self.user['user_id']), None)
                
                status = 'pending'
                if my_submission:
                    status = 'graded' if my_submission.get('grade') is not None else 'submitted'
                
                card = AssignmentCard(f"{assign['title']} - {assign['class_name']}", assign['due_date'], status)
                card.clicked.connect(lambda a=assign: self.view_assignment(a))
                self.assignments_layout.addWidget(card)
            
            self.assignments_layout.addStretch()
        else:
            empty = EmptyState("No assignments yet", "📝")
            self.assignments_layout.addWidget(empty)
    
    def create_grades_page(self):
        """Create grades page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("My Grades")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        self.grades_table = QTableWidget()
        self.grades_table.setColumnCount(5)
        self.grades_table.setHorizontalHeaderLabels(["Assignment", "Class", "Grade", "Max Score", "Feedback"])
        self.grades_table.horizontalHeader().setStretchLastSection(True)
        self.grades_table.setStyleSheet(f"""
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
        
        layout.addWidget(self.grades_table)
        
        self.refresh_grades()
        
        return page
    
    def refresh_grades(self):
        """Refresh grades"""
        submissions = self.database.get_student_submissions(self.user['user_id'])
        graded = [s for s in submissions if s.get('grade') is not None]
        
        self.grades_table.setRowCount(len(graded))
        
        for i, sub in enumerate(graded):
            assignment = self.database.get_assignment(sub['assignment_id'])
            if assignment:
                cls = self.database.get_class(assignment['class_id'])
                
                self.grades_table.setItem(i, 0, QTableWidgetItem(assignment['title']))
                self.grades_table.setItem(i, 1, QTableWidgetItem(cls['name'] if cls else '-'))
                self.grades_table.setItem(i, 2, QTableWidgetItem(str(sub['grade'])))
                self.grades_table.setItem(i, 3, QTableWidgetItem(str(assignment['max_score'])))
                self.grades_table.setItem(i, 4, QTableWidgetItem(sub.get('feedback', '')))
    
    def create_profile_page(self):
        """Create profile page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("My Profile")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
                padding: 24px;
            }}
        """)
        
        card_layout = QVBoxLayout()
        card.setLayout(card_layout)
        
        avatar = Avatar(self.user['name'], 80)
        card_layout.addWidget(avatar, 0, Qt.AlignCenter)
        
        info = [
            ("Name", self.user['name']),
            ("Username", self.user['username']),
            ("Email", self.user['email']),
            ("Student ID", self.user.get('student_id', '-')),
            ("Department", self.user.get('department', '-')),
            ("Role", self.user['role'].upper()),
        ]
        
        for label, value in info:
            row = QHBoxLayout()
            
            label_widget = QLabel(f"{label}:")
            label_widget.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-weight: 500;")
            row.addWidget(label_widget)
            
            value_widget = QLabel(value)
            value_widget.setStyleSheet(f"color: {config.COLORS['text_primary']};")
            row.addWidget(value_widget)
            
            row.addStretch()
            
            card_layout.addLayout(row)
        
        layout.addWidget(card)
        layout.addStretch()
        
        return page
    
    def create_complaints_page(self):
        """Create complaints page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        header_layout = QHBoxLayout()
        
        title = QLabel("My Complaints")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        new_btn = ModernButton("+ New Complaint", 'primary')
        new_btn.clicked.connect(self.new_complaint_dialog)
        header_layout.addWidget(new_btn)
        
        layout.addLayout(header_layout)
        
        self.complaints_list = QListWidget()
        self.complaints_list.setStyleSheet(f"""
            QListWidget {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
            }}
        """)
        
        layout.addWidget(self.complaints_list)
        
        self.refresh_complaints()
        
        return page
    
    def refresh_complaints(self):
        """Refresh complaints"""
        self.complaints_list.clear()
        complaints = self.database.get_complaints(self.user['user_id'])
        
        for complaint in complaints:
            item = QListWidgetItem(f"{complaint['subject']} - {complaint['status'].upper()}")
            self.complaints_list.addItem(item)
    
    def join_class_dialog(self):
        """Show join class dialog"""
        code, ok = QInputDialog.getText(self, "Join Class", "Enter class code:")
        
        if ok and code:
            cls = self.database.get_class_by_code(code.upper())
            
            if cls:
                success = self.database.enroll_student(cls['class_id'], self.user['user_id'])
                if success:
                    QMessageBox.information(self, "Success", f"Joined class: {cls['name']}")
                    self.refresh_classes()
                else:
                    QMessageBox.warning(self, "Error", "Already enrolled or error occurred")
            else:
                QMessageBox.warning(self, "Error", "Invalid class code")
    
    def view_class(self, cls):
        """View class details"""
        QMessageBox.information(self, cls['name'], 
                               f"Class: {cls['name']}\n"
                               f"Teacher: {cls['teacher_name']}\n"
                               f"Code: {cls['class_code']}\n"
                               f"Description: {cls.get('description', 'No description')}")
    
    def view_assignment(self, assignment):
        """View and submit assignment with FILE UPLOAD support"""
        dialog = QDialog(self)
        dialog.setWindowTitle(assignment['title'])
        dialog.setMinimumSize(700, 600)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        # Assignment info
        info = QLabel(f"Due: {assignment['due_date']} | Max Score: {assignment['max_score']}")
        info.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(info)
        
        # Description
        desc = QLabel(assignment['description'])
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        # Check if already submitted
        submissions = self.database.get_assignment_submissions(assignment['assignment_id'])
        my_submission = next((s for s in submissions if s['student_id'] == self.user['user_id']), None)
        
        if my_submission:
            status = QLabel(f"✅ Submitted on {time.strftime('%Y-%m-%d', time.localtime(my_submission['submitted_at']))}")
            status.setStyleSheet(f"color: {config.COLORS['secondary']}; font-weight: 600;")
            layout.addWidget(status)
            
            # Show submitted content
            if my_submission.get('content'):
                content_label = QLabel("Submitted Text:")
                content_label.setStyleSheet("font-weight: 600;")
                layout.addWidget(content_label)
                
                content_display = QTextEdit()
                content_display.setReadOnly(True)
                content_display.setMaximumHeight(150)
                content_display.setText(my_submission['content'])
                layout.addWidget(content_display)
            
            # Show submitted files
            if my_submission.get('files'):
                files_label = QLabel("Submitted Files:")
                files_label.setStyleSheet("font-weight: 600;")
                layout.addWidget(files_label)
                
                files_list = QListWidget()
                files_list.setMaximumHeight(100)
                for file_name in my_submission['files'].split(','):
                    if file_name.strip():
                        files_list.addItem(f"📄 {file_name.strip()}")
                layout.addWidget(files_list)
            
            if my_submission.get('grade') is not None:
                grade = QLabel(f"Grade: {my_submission['grade']}/{assignment['max_score']}")
                grade.setStyleSheet(f"color: {config.COLORS['primary']}; font-size: 18px; font-weight: 600;")
                layout.addWidget(grade)
                
                if my_submission.get('feedback'):
                    feedback = QLabel(f"Feedback: {my_submission['feedback']}")
                    feedback.setWordWrap(True)
                    layout.addWidget(feedback)
        else:
            # NEW ENHANCED SUBMISSION FORM WITH FILE UPLOAD
            layout.addWidget(QLabel("Your Submission:"))
            
            # Text content
            content_input = ModernTextEdit("Enter your assignment content (optional if uploading files)...")
            content_input.setMaximumHeight(150)
            layout.addWidget(content_input)
            
            # FILE UPLOAD SECTION
            file_section = QGroupBox("📎 Attach Files (PDF/TXT)")
            file_layout = QVBoxLayout()
            file_section.setLayout(file_layout)
            
            file_buttons_layout = QHBoxLayout()
            
            add_files_btn = ModernButton("📁 Add Files", 'secondary')
            uploaded_files = []
            
            def add_files():
                files, _ = QFileDialog.getOpenFileNames(
                    dialog,
                    "Select Files",
                    "",
                    "Documents (*.pdf *.txt);;PDF Files (*.pdf);;Text Files (*.txt);;All Files (*.*)"
                )
                if files:
                    for file_path in files:
                        if file_path not in uploaded_files:
                            uploaded_files.append(file_path)
                            file_name = os.path.basename(file_path)
                            file_list.addItem(f"📄 {file_name}")
            
            add_files_btn.clicked.connect(add_files)
            file_buttons_layout.addWidget(add_files_btn)
            
            clear_files_btn = ModernButton("🗑️ Clear", 'secondary')
            clear_files_btn.clicked.connect(lambda: (uploaded_files.clear(), file_list.clear()))
            file_buttons_layout.addWidget(clear_files_btn)
            
            file_buttons_layout.addStretch()
            
            file_layout.addLayout(file_buttons_layout)
            
            file_list = QListWidget()
            file_list.setMaximumHeight(120)
            file_list.setStyleSheet(f"""
                QListWidget {{
                    border: 1px solid {config.COLORS['border']};
                    border-radius: 4px;
                    padding: 8px;
                }}
            """)
            file_layout.addWidget(file_list)
            
            layout.addWidget(file_section)
            
            submit_btn = ModernButton("📤 Submit Assignment", 'primary')
            submit_btn.clicked.connect(lambda: self.submit_assignment_with_files(
                assignment, 
                content_input.toPlainText(), 
                uploaded_files, 
                dialog
            ))
            layout.addWidget(submit_btn)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def submit_assignment_with_files(self, assignment, content, file_paths, dialog):
        """Submit assignment with text content AND files"""
        # Validate submission
        if not content.strip() and not file_paths:
            QMessageBox.warning(dialog, "Error", "Please enter content or upload at least one file")
            return
        
        # Create assignment-specific directory
        assignment_dir = os.path.join(self.uploads_dir, assignment['assignment_id'])
        os.makedirs(assignment_dir, exist_ok=True)
        
        # Copy files to uploads directory
        saved_files = []
        for file_path in file_paths:
            try:
                file_name = os.path.basename(file_path)
                # Add timestamp to avoid conflicts
                timestamp = str(int(time.time()))
                unique_name = f"{timestamp}_{file_name}"
                dest_path = os.path.join(assignment_dir, unique_name)
                shutil.copy2(file_path, dest_path)
                saved_files.append(unique_name)
            except Exception as e:
                QMessageBox.warning(dialog, "Error", f"Failed to upload {file_name}: {str(e)}")
                return
        
        # Create submission data
        submission_data = {
            'assignment_id': assignment['assignment_id'],
            'student_id': self.user['user_id'],
            'content': content,
            'files': ','.join(saved_files) if saved_files else None,
            'submitted_at': time.time()
        }
        
        self.database.create_submission(submission_data)
        
        files_info = f"\n{len(saved_files)} file(s) uploaded" if saved_files else ""
        QMessageBox.information(dialog, "Success", f"Assignment submitted!{files_info}")
        dialog.accept()
        self.refresh_assignments()
    
    def new_complaint_dialog(self):
        """Show new complaint dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Submit Complaint")
        dialog.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Subject:"))
        subject_input = ModernLineEdit("Enter subject")
        layout.addWidget(subject_input)
        
        layout.addWidget(QLabel("Description:"))
        desc_input = ModernTextEdit("Describe your complaint...")
        layout.addWidget(desc_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = ModernButton("Cancel", 'secondary')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        submit_btn = ModernButton("Submit", 'primary')
        submit_btn.clicked.connect(lambda: self.submit_complaint(subject_input.text(), desc_input.toPlainText(), dialog))
        btn_layout.addWidget(submit_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def submit_complaint(self, subject, description, dialog):
        """Submit complaint"""
        if not subject or not description:
            QMessageBox.warning(dialog, "Error", "Please fill all fields")
            return
        
        complaint_data = {
            'user_id': self.user['user_id'],
            'user_role': self.user['role'],
            'subject': subject,
            'description': description,
            'status': 'pending',
            'created_at': time.time()
        }
        
        self.database.create_complaint(complaint_data)
        
        QMessageBox.information(dialog, "Success", "Complaint submitted!")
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
        # Refresh classes grid on resize
        if hasattr(self, 'classes_container'):
            self.refresh_classes()