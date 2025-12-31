# gui/teacher_dashboard.py - COMPLETE FIXED VERSION

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, pyqtSignal, QThread, QUrl
from PyQt5.QtGui import QColor, QDesktopServices
import config
import time
import os
from gui.components import *


class TeacherDashboard(QMainWindow):
    """Teacher dashboard - FULLY FIXED with plagiarism detection and file viewing"""
    logout_requested = pyqtSignal()
    
    def __init__(self, user, database, auth_manager):
        super().__init__()
        self.user = user
        self.database = database
        self.auth_manager = auth_manager
        self.uploaded_files = []
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"{config.APP_NAME} - Teacher Dashboard")
        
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
        self.content_stack.addWidget(self.create_classes_page())
        self.content_stack.addWidget(self.create_assignments_page())
        self.content_stack.addWidget(self.create_grading_page())
        self.content_stack.addWidget(self.create_plagiarism_page())
        self.content_stack.addWidget(self.create_complaints_page())
        
        content_layout.addWidget(self.content_stack, 1)
        
        main_layout.addLayout(content_layout)
        
        self.setStyleSheet(f"QMainWindow {{ background-color: {config.COLORS['background']}; }}")
    
    def create_top_bar(self):
        """Create top bar"""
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
        
        role_badge = QLabel("TEACHER")
        role_badge.setStyleSheet(f"background-color: {config.COLORS['secondary']}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;")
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
            ("🏠", "Home", 0),
            ("📚", "My Classes", 1),
            ("📝", "Assignments", 2),
            ("✏️", "Grading", 3),
            ("🔍", "Plagiarism", 4),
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
            self.refresh_grading()
        elif index == 4:
            self.refresh_plagiarism_assignments()
    
    def create_home_page(self):
        """Create home page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        welcome = QLabel(f"Welcome, Prof. {self.user['name'].split()[-1]}! 👋")
        welcome.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 28px; font-weight: 600;")
        layout.addWidget(welcome)
        
        # Stats - responsive grid
        stats_widget = QWidget()
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        stats_widget.setLayout(stats_layout)
        
        classes = self.database.get_teacher_classes(self.user['user_id'])
        
        total_assignments = 0
        pending_grading = 0
        
        for cls in classes:
            assignments = self.database.get_class_assignments(cls['class_id'])
            total_assignments += len(assignments)
            
            for assign in assignments:
                submissions = self.database.get_assignment_submissions(assign['assignment_id'])
                pending_grading += len([s for s in submissions if s.get('grade') is None])
        
        stats = [
            ("📚", "Classes", str(len(classes)), config.COLORS['primary']),
            ("📝", "Assignments", str(total_assignments), config.COLORS['secondary']),
            ("⏳", "Pending Grading", str(pending_grading), config.COLORS['warning']),
        ]
        
        for i, (icon, label, value, color) in enumerate(stats):
            card = self.create_stat_card(icon, label, value, color)
            stats_layout.addWidget(card, 0, i)
        
        layout.addWidget(stats_widget)
        
        # Quick actions
        actions_label = QLabel("⚡ Quick Actions")
        actions_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 18px; font-weight: 600;")
        layout.addWidget(actions_label)
        
        actions_layout = QHBoxLayout()
        
        create_class_btn = ModernButton("+ Create Class", 'primary')
        create_class_btn.clicked.connect(self.create_class_dialog)
        actions_layout.addWidget(create_class_btn)
        
        create_assign_btn = ModernButton("+ Create Assignment", 'primary')
        create_assign_btn.clicked.connect(self.create_assignment_dialog)
        actions_layout.addWidget(create_assign_btn)
        
        actions_layout.addStretch()
        
        layout.addLayout(actions_layout)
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
        
        create_btn = ModernButton("+ Create Class", 'primary')
        create_btn.clicked.connect(self.create_class_dialog)
        header_layout.addWidget(create_btn)
        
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
        
        classes = self.database.get_teacher_classes(self.user['user_id'])
        
        if classes:
            # Responsive columns
            window_width = self.width()
            columns = max(1, min(3, window_width // 350))
            
            row, col = 0, 0
            for cls in classes:
                card = ClassCard(cls['name'], cls['teacher_name'], cls['class_code'])
                card.clicked.connect(lambda c=cls: self.manage_class(c))
                self.classes_grid.addWidget(card, row, col)
                
                col += 1
                if col >= columns:
                    col = 0
                    row += 1
        else:
            empty = EmptyState("No classes yet. Create your first class!", "📚")
            self.classes_grid.addWidget(empty, 0, 0, 1, 3)
    
    def create_assignments_page(self):
        """Create assignments page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        header_layout = QHBoxLayout()
        
        title = QLabel("Assignments")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        create_btn = ModernButton("+ Create Assignment", 'primary')
        create_btn.clicked.connect(self.create_assignment_dialog)
        header_layout.addWidget(create_btn)
        
        layout.addLayout(header_layout)
        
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
        
        classes = self.database.get_teacher_classes(self.user['user_id'])
        assignments = []
        
        for cls in classes:
            class_assignments = self.database.get_class_assignments(cls['class_id'])
            for assign in class_assignments:
                assign['class_name'] = cls['name']
                assignments.append(assign)
        
        if assignments:
            for assign in assignments:
                submissions = self.database.get_assignment_submissions(assign['assignment_id'])
                
                card = AssignmentCard(
                    f"{assign['title']} - {assign['class_name']} ({len(submissions)} submissions)",
                    assign['due_date'],
                    'submitted' if submissions else 'pending'
                )
                card.clicked.connect(lambda a=assign: self.view_assignment_details(a))
                self.assignments_layout.addWidget(card)
            
            self.assignments_layout.addStretch()
        else:
            empty = EmptyState("No assignments yet", "📝")
            self.assignments_layout.addWidget(empty)
    
    def create_grading_page(self):
        """Create grading page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("Grading")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        self.grading_table = QTableWidget()
        self.grading_table.setColumnCount(6)
        self.grading_table.setHorizontalHeaderLabels(["Student", "Assignment", "Submitted", "Grade", "View", "Grade"])
        self.grading_table.horizontalHeader().setStretchLastSection(True)
        self.grading_table.setStyleSheet(f"""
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
        
        layout.addWidget(self.grading_table)
        
        self.refresh_grading()
        
        return page
    
    def refresh_grading(self):
        """Refresh grading table"""
        classes = self.database.get_teacher_classes(self.user['user_id'])
        all_submissions = []
        
        for cls in classes:
            assignments = self.database.get_class_assignments(cls['class_id'])
            for assign in assignments:
                submissions = self.database.get_assignment_submissions(assign['assignment_id'])
                for sub in submissions:
                    sub['assignment_title'] = assign['title']
                    sub['assignment_obj'] = assign
                    all_submissions.append(sub)
        
        self.grading_table.setRowCount(len(all_submissions))
        
        for i, sub in enumerate(all_submissions):
            user = self.database.get_user(sub['student_id'])
            student_name = user['name'] if user else sub['student_id']
            
            self.grading_table.setItem(i, 0, QTableWidgetItem(student_name))
            self.grading_table.setItem(i, 1, QTableWidgetItem(sub['assignment_title']))
            self.grading_table.setItem(i, 2, QTableWidgetItem(time.strftime('%Y-%m-%d', time.localtime(sub['submitted_at']))))
            self.grading_table.setItem(i, 3, QTableWidgetItem(str(sub['grade']) if sub.get('grade') is not None else 'Not graded'))
            
            # View button
            view_btn = ModernButton("View", 'secondary')
            view_btn.clicked.connect(lambda checked, s=sub: self.view_submission(s))
            self.grading_table.setCellWidget(i, 4, view_btn)
            
            # Grade button
            grade_btn = ModernButton("Grade", 'primary')
            grade_btn.clicked.connect(lambda checked, s=sub: self.grade_submission(s))
            self.grading_table.setCellWidget(i, 5, grade_btn)
    
    def create_plagiarism_page(self):
        """FIXED plagiarism page - Shows ALL assignments"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("Plagiarism Detection 🔍")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        # Tab widget
        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {config.COLORS['border']};
                background: white;
                border-radius: 4px;
            }}
            QTabBar::tab {{
                background: {config.COLORS['background']};
                padding: 10px 20px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background: white;
                border-bottom: 2px solid {config.COLORS['primary']};
            }}
        """)
        
        # Tab 1: Check submissions
        tab1 = self.create_assignment_plagiarism_tab()
        tabs.addTab(tab1, "📝 Check Assignment Submissions")
        
        # Tab 2: Upload files
        tab2 = self.create_file_upload_plagiarism_tab()
        tabs.addTab(tab2, "📁 Upload Files (PDF/TXT)")
        
        layout.addWidget(tabs)
        
        return page
    
    def create_assignment_plagiarism_tab(self):
        """FIXED Tab for checking assignment submissions - Shows ALL assignments"""
        tab = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        tab.setLayout(layout)
        
        # Info banner
        info = QLabel("ℹ️ Select an assignment to check plagiarism. Note: Only assignments with 2+ submissions can be analyzed.")
        info.setWordWrap(True)
        info.setStyleSheet(f"""
            background: {config.COLORS['primary_light']}22;
            border-left: 4px solid {config.COLORS['primary']};
            padding: 12px;
            border-radius: 4px;
            color: {config.COLORS['text_secondary']};
        """)
        layout.addWidget(info)
        
        # Assignment selector
        selector_layout = QHBoxLayout()
        
        selector_layout.addWidget(QLabel("Select Assignment:"))
        
        self.plag_assignment_combo = QComboBox()
        self.plag_assignment_combo.setMinimumHeight(48)
        selector_layout.addWidget(self.plag_assignment_combo, 1)
        
        check_btn = ModernButton("🔍 Check Plagiarism", 'primary')
        check_btn.clicked.connect(self.check_assignment_plagiarism)
        selector_layout.addWidget(check_btn)
        
        layout.addLayout(selector_layout)
        
        # Threshold
        threshold_layout = QHBoxLayout()
        threshold_layout.addWidget(QLabel("Sensitivity:"))
        
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setMinimum(10)
        self.threshold_slider.setMaximum(90)
        self.threshold_slider.setValue(30)
        self.threshold_slider.setTickPosition(QSlider.TicksBelow)
        self.threshold_slider.setTickInterval(10)
        threshold_layout.addWidget(self.threshold_slider, 1)
        
        self.threshold_label = QLabel("30%")
        self.threshold_label.setStyleSheet("font-weight: 600; min-width: 50px;")
        self.threshold_slider.valueChanged.connect(
            lambda v: self.threshold_label.setText(f"{v}%")
        )
        threshold_layout.addWidget(self.threshold_label)
        
        layout.addLayout(threshold_layout)
        
        # Results table
        self.plag_results_table = QTableWidget()
        self.plag_results_table.setColumnCount(5)
        self.plag_results_table.setHorizontalHeaderLabels([
            "Student 1", "Student 2", "Similarity", "Severity", "Details"
        ])
        self.plag_results_table.horizontalHeader().setStretchLastSection(True)
        self.plag_results_table.setStyleSheet(f"""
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
        
        layout.addWidget(self.plag_results_table)
        
        # Summary
        self.plag_summary = QLabel("")
        self.plag_summary.setStyleSheet(f"color: {config.COLORS['text_secondary']}; padding: 10px;")
        layout.addWidget(self.plag_summary)
        
        self.refresh_plagiarism_assignments()
        
        return tab
    
    def refresh_plagiarism_assignments(self):
        """FIXED - Show ALL assignments in combo, not just those with 2+ submissions"""
        if not hasattr(self, 'plag_assignment_combo'):
            return
            
        self.plag_assignment_combo.clear()
        classes = self.database.get_teacher_classes(self.user['user_id'])
        
        assignment_count = 0
        for cls in classes:
            assignments = self.database.get_class_assignments(cls['class_id'])
            for assign in assignments:
                submissions = self.database.get_assignment_submissions(assign['assignment_id'])
                
                # FIXED: Show ALL assignments, indicate if they have enough submissions
                submission_count = len(submissions)
                if submission_count >= 2:
                    display_text = f"✓ {assign['title']} - {cls['name']} ({submission_count} submissions)"
                else:
                    display_text = f"⚠️ {assign['title']} - {cls['name']} ({submission_count} submission{'s' if submission_count != 1 else ''} - Need 2+)"
                
                self.plag_assignment_combo.addItem(display_text, {
                    'assignment_id': assign['assignment_id'],
                    'submission_count': submission_count
                })
                assignment_count += 1
        
        if assignment_count == 0:
            self.plag_assignment_combo.addItem("No assignments found", None)
            self.plag_assignment_combo.setEnabled(False)
        else:
            self.plag_assignment_combo.setEnabled(True)
    
    def create_file_upload_plagiarism_tab(self):
        """Tab for uploading files"""
        tab = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        tab.setLayout(layout)
        
        # Instructions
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
        
        info_title = QLabel("ℹ️ How to use:")
        info_title.setStyleSheet("font-weight: 600;")
        info_layout.addWidget(info_title)
        
        info_text = QLabel(
            "1. Click 'Add Files' to select PDF or TXT files\n"
            "2. Add multiple files to compare\n"
            "3. Click 'Check Plagiarism' to analyze\n"
            "4. Supported formats: .pdf, .txt"
        )
        info_text.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        info_layout.addWidget(info_text)
        
        layout.addWidget(info_frame)
        
        # File selection
        file_layout = QHBoxLayout()
        
        add_files_btn = ModernButton("📁 Add Files", 'secondary')
        add_files_btn.clicked.connect(self.add_plagiarism_files)
        file_layout.addWidget(add_files_btn)
        
        clear_files_btn = ModernButton("🗑️ Clear All", 'secondary')
        clear_files_btn.clicked.connect(self.clear_plagiarism_files)
        file_layout.addWidget(clear_files_btn)
        
        file_layout.addStretch()
        
        check_files_btn = ModernButton("🔍 Check Plagiarism", 'primary')
        check_files_btn.clicked.connect(self.check_files_plagiarism)
        file_layout.addWidget(check_files_btn)
        
        layout.addLayout(file_layout)
        
        # File list
        self.file_list_widget = QListWidget()
        self.file_list_widget.setStyleSheet(f"""
            QListWidget {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
                padding: 10px;
            }}
        """)
        self.file_list_widget.setMaximumHeight(150)
        layout.addWidget(self.file_list_widget)
        
        # Threshold
        threshold_layout = QHBoxLayout()
        threshold_layout.addWidget(QLabel("Sensitivity:"))
        
        self.file_threshold_slider = QSlider(Qt.Horizontal)
        self.file_threshold_slider.setMinimum(10)
        self.file_threshold_slider.setMaximum(90)
        self.file_threshold_slider.setValue(30)
        self.file_threshold_slider.setTickPosition(QSlider.TicksBelow)
        self.file_threshold_slider.setTickInterval(10)
        threshold_layout.addWidget
        # CONTINUATION OF teacher_dashboard.py
    # Add this after the file_threshold_slider setup in create_file_upload_plagiarism_tab
    
        (self.file_threshold_slider, 1)
        
        self.file_threshold_label = QLabel("30%")
        self.file_threshold_label.setStyleSheet("font-weight: 600; min-width: 50px;")
        self.file_threshold_slider.valueChanged.connect(
            lambda v: self.file_threshold_label.setText(f"{v}%")
        )
        threshold_layout.addWidget(self.file_threshold_label)
        
        layout.addLayout(threshold_layout)
        
        # Results table
        self.file_plag_table = QTableWidget()
        self.file_plag_table.setColumnCount(5)
        self.file_plag_table.setHorizontalHeaderLabels([
            "File 1", "File 2", "Similarity", "Severity", "Details"
        ])
        self.file_plag_table.horizontalHeader().setStretchLastSection(True)
        self.file_plag_table.setStyleSheet(f"""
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
        
        layout.addWidget(self.file_plag_table)
        
        # Summary
        self.file_plag_summary = QLabel("")
        self.file_plag_summary.setStyleSheet(f"color: {config.COLORS['text_secondary']}; padding: 10px;")
        layout.addWidget(self.file_plag_summary)
        
        return tab
    
    def add_plagiarism_files(self):
        """Add files for plagiarism checking"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Files to Check",
            "",
            "Documents (*.pdf *.txt);;PDF Files (*.pdf);;Text Files (*.txt);;All Files (*.*)"
        )
        
        if files:
            for file_path in files:
                if file_path not in self.uploaded_files:
                    self.uploaded_files.append(file_path)
                    file_name = os.path.basename(file_path)
                    self.file_list_widget.addItem(f"📄 {file_name}")
    
    def clear_plagiarism_files(self):
        """Clear all uploaded files"""
        self.uploaded_files = []
        self.file_list_widget.clear()
        self.file_plag_table.setRowCount(0)
        self.file_plag_summary.setText("")
    
    def check_assignment_plagiarism(self):
        """Check plagiarism for selected assignment"""
        assignment_data = self.plag_assignment_combo.currentData()
        
        if not assignment_data:
            QMessageBox.warning(self, "Error", "Please select an assignment")
            return
        
        assignment_id = assignment_data['assignment_id']
        submission_count = assignment_data['submission_count']
        
        # Check if enough submissions
        if submission_count < 2:
            QMessageBox.warning(
                self,
                "Insufficient Submissions",
                f"This assignment has only {submission_count} submission(s).\n\n"
                "At least 2 submissions are required for plagiarism detection.\n\n"
                "Please wait for more students to submit, or select a different assignment."
            )
            return
        
        submissions = self.database.get_assignment_submissions(assignment_id)
        
        # Show progress
        progress = QProgressDialog("Analyzing submissions for plagiarism...", "Cancel", 0, 100, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)
        progress.setValue(10)
        QApplication.processEvents()
        
        try:
            from backend.plagiarism_enhanced import EnhancedPlagiarismDetector
            from backend.file_readers import DocumentProcessor
            
            threshold = self.threshold_slider.value() / 100.0
            detector = EnhancedPlagiarismDetector(threshold=threshold)
            processor = DocumentProcessor()
            
            progress.setValue(30)
            QApplication.processEvents()
            
            documents = processor.process_submissions(submissions)
            
            progress.setValue(50)
            QApplication.processEvents()
            
            report = detector.generate_report(documents)
            
            progress.setValue(90)
            QApplication.processEvents()
            
            self.display_plagiarism_results(report, self.plag_results_table, self.plag_summary)
            
            progress.setValue(100)
            progress.close()
            
            if report['plagiarism_cases'] > 0:
                QMessageBox.warning(
                    self,
                    "Plagiarism Detected!",
                    f"Found {report['plagiarism_cases']} suspicious similarity case(s)!\n\n"
                    f"Critical: {report['cases_by_severity']['critical']}\n"
                    f"High: {report['cases_by_severity']['high']}\n"
                    f"Moderate: {report['cases_by_severity']['moderate']}\n"
                    f"Low: {report['cases_by_severity']['low']}"
                )
            else:
                QMessageBox.information(
                    self,
                    "No Plagiarism Detected",
                    "No suspicious similarities found in the submissions."
                )
                
        except ImportError as e:
            progress.close()
            QMessageBox.critical(
                self,
                "Missing Libraries",
                f"Required library not found: {e}\n\n"
                "Please install required libraries:\n"
                "pip install PyPDF2"
            )
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "Error", f"Error during plagiarism check: {str(e)}")
    
    def check_files_plagiarism(self):
        """Check plagiarism for uploaded files"""
        if len(self.uploaded_files) < 2:
            QMessageBox.warning(self, "Error", "Please add at least 2 files to compare")
            return
        
        progress = QProgressDialog("Reading and analyzing files...", "Cancel", 0, 100, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)
        progress.setValue(10)
        QApplication.processEvents()
        
        try:
            from backend.plagiarism_enhanced import EnhancedPlagiarismDetector
            from backend.file_readers import DocumentProcessor
            
            threshold = self.file_threshold_slider.value() / 100.0
            detector = EnhancedPlagiarismDetector(threshold=threshold)
            processor = DocumentProcessor()
            
            progress.setValue(30)
            QApplication.processEvents()
            
            documents = processor.process_multiple_files(self.uploaded_files)
            
            if len(documents) < 2:
                progress.close()
                QMessageBox.warning(
                    self,
                    "Error",
                    f"Could only read {len(documents)} file(s).\n"
                    "Please ensure files are valid PDF or TXT files."
                )
                return
            
            progress.setValue(50)
            QApplication.processEvents()
            
            report = detector.generate_report(documents)
            
            progress.setValue(90)
            QApplication.processEvents()
            
            self.display_plagiarism_results(report, self.file_plag_table, self.file_plag_summary)
            
            progress.setValue(100)
            progress.close()
            
            if report['plagiarism_cases'] > 0:
                QMessageBox.warning(
                    self,
                    "Plagiarism Detected!",
                    f"Found {report['plagiarism_cases']} suspicious similarity case(s)!\n\n"
                    f"Critical: {report['cases_by_severity']['critical']}\n"
                    f"High: {report['cases_by_severity']['high']}\n"
                    f"Moderate: {report['cases_by_severity']['moderate']}\n"
                    f"Low: {report['cases_by_severity']['low']}"
                )
            else:
                QMessageBox.information(
                    self,
                    "No Plagiarism Detected",
                    "No suspicious similarities found in the files."
                )
                
        except ImportError as e:
            progress.close()
            QMessageBox.critical(
                self,
                "Missing Libraries",
                f"Required library not found: {e}\n\n"
                "Please install:\n"
                "pip install PyPDF2"
            )
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "Error", f"Error: {str(e)}")
    
    def display_plagiarism_results(self, report, table, summary_label):
        """Display plagiarism results in table"""
        results = report['results']
        
        table.setRowCount(len(results))
        
        for i, result in enumerate(results):
            table.setItem(i, 0, QTableWidgetItem(result['doc1_name']))
            table.setItem(i, 1, QTableWidgetItem(result['doc2_name']))
            
            similarity_text = f"{result['similarity_percent']}%"
            similarity_item = QTableWidgetItem(similarity_text)
            similarity_item.setBackground(QColor(result['color']))
            similarity_item.setForeground(QColor('#FFFFFF') if result['similarity'] > 0.7 else QColor('#000000'))
            table.setItem(i, 2, similarity_item)
            
            severity_item = QTableWidgetItem(result['severity'])
            severity_item.setForeground(QColor(result['color']))
            table.setItem(i, 3, severity_item)
            
            details_btn = ModernButton("View Details", 'secondary')
            details_btn.clicked.connect(lambda checked, r=result: self.show_plagiarism_details(r))
            table.setCellWidget(i, 4, details_btn)
        
        summary = (
            f"📊 Results: {report['total_documents']} documents analyzed | "
            f"{report['total_comparisons']} comparisons made | "
            f"🚨 {report['plagiarism_cases']} suspicious case(s) found"
        )
        
        if report['clusters']:
            summary += f" | 👥 {len(report['clusters'])} cluster(s) detected"
        
        summary_label.setText(summary)
    
    def show_plagiarism_details(self, result):
        """Show detailed plagiarism information"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Plagiarism Details")
        dialog.setMinimumSize(600, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        header = QLabel(f"Similarity Analysis: {result['similarity_percent']}%")
        header.setStyleSheet(f"font-size: 18px; font-weight: 600; color: {result['color']};")
        layout.addWidget(header)
        
        doc_info = QLabel(f"📄 {result['doc1_name']}\n📄 {result['doc2_name']}")
        doc_info.setStyleSheet(f"color: {config.COLORS['text_secondary']}; padding: 10px;")
        layout.addWidget(doc_info)
        
        severity_frame = QFrame()
        severity_frame.setStyleSheet(f"""
            QFrame {{
                background: {result['color']}22;
                border-left: 4px solid {result['color']};
                border-radius: 4px;
                padding: 12px;
            }}
        """)
        severity_layout = QVBoxLayout()
        severity_frame.setLayout(severity_layout)
        
        severity_label = QLabel(f"🚨 Severity: {result['severity']}")
        severity_label.setStyleSheet(f"font-weight: 600; color: {result['color']};")
        severity_layout.addWidget(severity_label)
        
        layout.addWidget(severity_frame)
        
        details_group = QGroupBox("Similarity Metrics")
        details_layout = QVBoxLayout()
        details_group.setLayout(details_layout)
        
        metrics = [
            ("Jaccard Similarity (N-grams)", result['details']['jaccard'] * 100),
            ("Cosine Similarity", result['details']['cosine'] * 100),
            ("Fingerprint Matching", result['details']['fingerprint'] * 100),
            ("Longest Common Subsequence", result['details']['lcs'] * 100),
            ("Final Score", result['details']['final_score'] * 100)
        ]
        
        for metric_name, value in metrics:
            metric_row = QHBoxLayout()
            
            name_label = QLabel(metric_name + ":")
            name_label.setMinimumWidth(250)
            metric_row.addWidget(name_label)
            
            value_label = QLabel(f"{value:.2f}%")
            value_label.setStyleSheet("font-weight: 600;")
            metric_row.addWidget(value_label)
            
            progress = QProgressBar()
            progress.setMaximum(100)
            progress.setValue(int(value))
            progress.setTextVisible(False)
            progress.setMaximumHeight(10)
            metric_row.addWidget(progress)
            
            details_layout.addLayout(metric_row)
        
        layout.addWidget(details_group)
        
        layout.addStretch()
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def create_complaints_page(self):
        """Create complaints page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        page.setLayout(layout)
        
        title = QLabel("Student Complaints")
        title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 24px; font-weight: 600;")
        layout.addWidget(title)
        
        empty = EmptyState("View student complaints here", "💬")
        layout.addWidget(empty)
        
        return page
    
    def create_class_dialog(self):
        """Create class dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Class")
        dialog.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Class Name:"))
        name_input = ModernLineEdit("e.g., Data Structures")
        layout.addWidget(name_input)
        
        layout.addWidget(QLabel("Description:"))
        desc_input = ModernTextEdit("Class description...")
        layout.addWidget(desc_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = ModernButton("Cancel", 'secondary')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        create_btn = ModernButton("Create", 'primary')
        create_btn.clicked.connect(lambda: self.do_create_class(name_input.text(), desc_input.toPlainText(), dialog))
        btn_layout.addWidget(create_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def do_create_class(self, name, description, dialog):
        """Actually create class"""
        if not name:
            QMessageBox.warning(dialog, "Error", "Please enter class name")
            return
        
        class_data = {
            'name': name,
            'description': description,
            'teacher_id': self.user['user_id'],
            'teacher_name': self.user['name'],
            'created_at': time.time()
        }
        
        class_id = self.database.create_class(class_data)
        cls = self.database.get_class(class_id)
        
        QMessageBox.information(dialog, "Success", 
                               f"Class created!\n\nClass Code: {cls['class_code']}\n\nShare this code with students to join.")
        dialog.accept()
        self.refresh_classes()
    
    def create_assignment_dialog(self):
        """Create assignment dialog"""
        classes = self.database.get_teacher_classes(self.user['user_id'])
        
        if not classes:
            QMessageBox.warning(self, "Error", "Create a class first")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Assignment")
        dialog.setMinimumSize(600, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Select Class:"))
        class_combo = QComboBox()
        class_combo.setMinimumHeight(48)
        for cls in classes:
            class_combo.addItem(cls['name'], cls['class_id'])
        layout.addWidget(class_combo)
        
        layout.addWidget(QLabel("Title:"))
        title_input = ModernLineEdit("Assignment title")
        layout.addWidget(title_input)
        
        layout.addWidget(QLabel("Description:"))
        desc_input = ModernTextEdit("Assignment instructions...")
        layout.addWidget(desc_input)
        
        layout.addWidget(QLabel("Due Date (YYYY-MM-DD):"))
        due_input = ModernLineEdit("2025-01-31")
        layout.addWidget(due_input)
        
        layout.addWidget(QLabel("Max Score:"))
        score_input = QSpinBox()
        score_input.setRange(1, 1000)
        score_input.setValue(100)
        score_input.setMinimumHeight(48)
        layout.addWidget(score_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = ModernButton("Cancel", 'secondary')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        create_btn = ModernButton("Create", 'primary')
        create_btn.clicked.connect(lambda: self.do_create_assignment(
            class_combo.currentData(),
            title_input.text(),
            desc_input.toPlainText(),
            due_input.text(),
            score_input.value(),
            dialog
        ))
        btn_layout.addWidget(create_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def do_create_assignment(self, class_id, title, description, due_date, max_score, dialog):
        """Actually create assignment"""
        if not all([title, description, due_date]):
            QMessageBox.warning(dialog, "Error", "Please fill all fields")
            return
        
        assignment_data = {
            'class_id': class_id,
            'title': title,
            'description': description,
            'due_date': due_date,
            'max_score': max_score,
            'created_at': time.time()
        }
        
        self.database.create_assignment(assignment_data)
        
        QMessageBox.information(dialog, "Success", "Assignment created!")
        dialog.accept()
        self.refresh_assignments()
    
    def manage_class(self, cls):
        """Manage class"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Manage: {cls['name']}")
        dialog.setMinimumSize(700, 600)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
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
        
        class_title = QLabel(f"📚 {cls['name']}")
        class_title.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 18px; font-weight: 600;")
        info_layout.addWidget(class_title)
        
        class_code = QLabel(f"Class Code: {cls['class_code']}")
        class_code.setStyleSheet(f"color: {config.COLORS['primary']}; font-size: 14px; font-weight: 600;")
        info_layout.addWidget(class_code)
        
        if cls.get('description'):
            desc = QLabel(cls['description'])
            desc.setWordWrap(True)
            desc.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
            info_layout.addWidget(desc)
        
        layout.addWidget(info_frame)
        
        students_label = QLabel("👥 Enrolled Students")
        students_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 16px; font-weight: 600;")
        layout.addWidget(students_label)
        
        students_table = QTableWidget()
        students_table.setColumnCount(4)
        students_table.setHorizontalHeaderLabels(["Name", "Student ID", "Email", "Department"])
        students_table.horizontalHeader().setStretchLastSection(True)
        
        student_ids = self.database.get_class_students(cls['class_id'])
        students_table.setRowCount(len(student_ids))
        
        for i, student_id in enumerate(student_ids):
            user = self.database.get_user(student_id)
            if user:
                students_table.setItem(i, 0, QTableWidgetItem(user['name']))
                students_table.setItem(i, 1, QTableWidgetItem(user.get('student_id', '-')))
                students_table.setItem(i, 2, QTableWidgetItem(user['email']))
                students_table.setItem(i, 3, QTableWidgetItem(user.get('department', '-')))
        
        layout.addWidget(students_table)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
 
    def view_assignment_details(self, assignment):
        """View assignment details"""
        dialog = QDialog(self)
        dialog.setWindowTitle(assignment['title'])
        dialog.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        info_label = QLabel(f"Due: {assignment['due_date']} | Max Score: {assignment['max_score']} | Class: {assignment.get('class_name', '')}")
        info_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(info_label)
        
        desc_label = QLabel("Description:")
        desc_label.setStyleSheet(f"font-weight: 600;")
        layout.addWidget(desc_label)
        
        desc = QLabel(assignment['description'])
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        submissions_label = QLabel("📝 Submissions")
        submissions_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 16px; font-weight: 600;")
        layout.addWidget(submissions_label)
        
        submissions_table = QTableWidget()
        submissions_table.setColumnCount(4)
        submissions_table.setHorizontalHeaderLabels(["Student", "Submitted", "Grade", "Actions"])
        submissions_table.horizontalHeader().setStretchLastSection(True)
        
        submissions = self.database.get_assignment_submissions(assignment['assignment_id'])
        submissions_table.setRowCount(len(submissions))
        
        for i, sub in enumerate(submissions):
            user = self.database.get_user(sub['student_id'])
            student_name = user['name'] if user else sub['student_id']
            
            submissions_table.setItem(i, 0, QTableWidgetItem(student_name))
            submissions_table.setItem(i, 1, QTableWidgetItem(time.strftime('%Y-%m-%d %H:%M', time.localtime(sub['submitted_at']))))
            submissions_table.setItem(i, 2, QTableWidgetItem(str(sub['grade']) if sub.get('grade') is not None else 'Not graded'))
            
            view_btn = ModernButton("View", 'secondary')
            view_btn.clicked.connect(lambda checked, s=sub: self.view_submission(s))
            submissions_table.setCellWidget(i, 3, view_btn)
        
        layout.addWidget(submissions_table)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def view_submission(self, submission):
        """View submission"""
        dialog = QDialog(self)
        dialog.setWindowTitle("View Submission")
        dialog.setMinimumSize(600, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        user = self.database.get_user(submission['student_id'])
        student_name = user['name'] if user else submission['student_id']
        
        student_label = QLabel(f"Student: {student_name}")
        student_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-weight: 600;")
        layout.addWidget(student_label)
        
        time_label = QLabel(f"Submitted: {time.strftime('%Y-%m-%d %H:%M', time.localtime(submission['submitted_at']))}")
        time_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(time_label)
        
        content_label = QLabel("Submission Content:")
        content_label.setStyleSheet(f"font-weight: 600;")
        layout.addWidget(content_label)
        
        content_text = QTextEdit()
        content_text.setReadOnly(True)
        content_text.setText(submission['content'])
        layout.addWidget(content_text)
        
        if submission.get('grade') is not None:
            grade_label = QLabel(f"Grade: {submission['grade']}")
            grade_label.setStyleSheet(f"color: {config.COLORS['primary']}; font-size: 16px; font-weight: 600;")
            layout.addWidget(grade_label)
            
            if submission.get('feedback'):
                feedback_label = QLabel(f"Feedback: {submission['feedback']}")
                feedback_label.setWordWrap(True)
                layout.addWidget(feedback_label)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        if submission.get('grade') is None:
            grade_btn = ModernButton("Grade This", 'primary')
            grade_btn.clicked.connect(lambda: [dialog.accept(), self.grade_submission(submission)])
            btn_layout.addWidget(grade_btn)
        
        close_btn = ModernButton("Close", 'secondary')
        close_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def grade_submission(self, submission):
        """Grade submission"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Grade Submission")
        dialog.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        dialog.setLayout(layout)
        
        user = self.database.get_user(submission['student_id'])
        student_name = user['name'] if user else submission['student_id']
        
        student_label = QLabel(f"Grading: {student_name}")
        student_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 16px; font-weight: 600;")
        layout.addWidget(student_label)
        
        assignment = self.database.get_assignment(submission['assignment_id'])
        if assignment:
            max_score_label = QLabel(f"Max Score: {assignment['max_score']}")
            max_score_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
            layout.addWidget(max_score_label)
        
        layout.addWidget(QLabel("Grade:"))
        
        grade_input = QSpinBox()
        grade_input.setRange(0, assignment['max_score'] if assignment else 100)
        grade_input.setValue(int(submission['grade']) if submission.get('grade') is not None else 0)
        grade_input.setMinimumHeight(48)
        layout.addWidget(grade_input)
        
        layout.addWidget(QLabel("Feedback:"))
        
        feedback_input = ModernTextEdit("Enter feedback for the student...")
        if submission.get('feedback'):
            feedback_input.setText(submission['feedback'])
        layout.addWidget(feedback_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = ModernButton("Cancel", 'secondary')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = ModernButton("Save Grade", 'primary')
        save_btn.clicked.connect(lambda: self.do_grade_submission(
            submission['submission_id'],
            grade_input.value(),
            feedback_input.toPlainText(),
            dialog
        ))
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def do_grade_submission(self, submission_id, grade, feedback, dialog):
        """Save grade"""
        updates = {
            'grade': grade,
            'feedback': feedback,
            'graded_at': time.time()
        }
        
        success = self.database.update_submission(submission_id, updates)
        
        if success:
            QMessageBox.information(dialog, "Success", "Grade saved!")
            dialog.accept()
            self.refresh_grading()
        else:
            QMessageBox.warning(dialog, "Error", "Failed to save grade")
    
    def handle_logout(self):
        """Handle logout"""
        reply = QMessageBox.question(
            self, 
            'Logout', 
            'Are you sure you want to logout?', 
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.auth_manager.logout()
            self.logout_requested.emit()
            self.close()