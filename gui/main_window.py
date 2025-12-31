# gui/main_window.py

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QLineEdit, QTextEdit, QTableWidget,
                             QTableWidgetItem, QTabWidget, QMessageBox, QComboBox,
                             QSpinBox, QGroupBox, QScrollArea, QDialog, QDialogButtonBox,
                             QProgressBar, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon
import sys
import time
import datetime
import random

from backend.core import (AssignmentPortal, Student, Course, Assignment, 
                         Submission, PlagiarismDetector)


# ==================== Worker Thread for Heavy Operations ====================
class PlagiarismWorker(QThread):
    finished = pyqtSignal(dict)
    progress = pyqtSignal(int)
    
    def __init__(self, portal, assignment_id):
        super().__init__()
        self.portal = portal
        self.assignment_id = assignment_id
    
    def run(self):
        self.progress.emit(20)
        time.sleep(0.5)
        
        results = self.portal.check_plagiarism(self.assignment_id)
        
        self.progress.emit(80)
        time.sleep(0.3)
        
        self.progress.emit(100)
        self.finished.emit(results)


# ==================== Custom Styled Widgets ====================
class StyledButton(QPushButton):
    def __init__(self, text, primary=False):
        super().__init__(text)
        self.setMinimumHeight(35)
        
        if primary:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
                QPushButton:pressed {
                    background-color: #0D47A1;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #f0f0f0;
                    color: #333;
                    border: 1px solid #ccc;
                    border-radius: 5px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                }
                QPushButton:pressed {
                    background-color: #d0d0d0;
                }
            """)


class StyledLineEdit(QLineEdit):
    def __init__(self, placeholder=""):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(35)
        self.setStyleSheet("""
            QLineEdit {
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
            }
        """)


class StyledTextEdit(QTextEdit):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(100)
        self.setStyleSheet("""
            QTextEdit {
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                padding: 8px;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 2px solid #2196F3;
            }
        """)


# ==================== Main Window ====================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.portal = AssignmentPortal()
        self.init_sample_data()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Assignment Management Portal - UET Lahore")
        self.setGeometry(100, 100, 1400, 900)
        
        # Apply modern theme
        self.apply_theme()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Tab widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #e0e0e0;
                background: white;
                border-radius: 5px;
            }
            QTabBar::tab {
                background: #f5f5f5;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 3px solid #2196F3;
            }
            QTabBar::tab:hover {
                background: #e8e8e8;
            }
        """)
        
        # Add tabs
        self.tabs.addTab(self.create_dashboard_tab(), "Dashboard")
        self.tabs.addTab(self.create_students_tab(), "Students")
        self.tabs.addTab(self.create_courses_tab(), "Courses")
        self.tabs.addTab(self.create_assignments_tab(), "Assignments")
        self.tabs.addTab(self.create_submissions_tab(), "Submissions")
        self.tabs.addTab(self.create_plagiarism_tab(), "Plagiarism Check")
        self.tabs.addTab(self.create_grading_tab(), "Grading")
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.statusBar().showMessage("Ready")
        self.statusBar().setStyleSheet("QStatusBar { background: #f5f5f5; padding: 5px; }")
    
    def apply_theme(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(250, 250, 250))
        palette.setColor(QPalette.WindowText, QColor(33, 33, 33))
        self.setPalette(palette)
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: #fafafa;
            }
            QLabel {
                color: #333;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def create_header(self):
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1976D2, stop:1 #2196F3);
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        layout = QHBoxLayout()
        header.setLayout(layout)
        
        title = QLabel("🎓 Assignment Management Portal")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
        layout.addWidget(title)
        
        layout.addStretch()
        
        subtitle = QLabel("UET Lahore - CS Department")
        subtitle.setStyleSheet("color: white; font-size: 14px;")
        layout.addWidget(subtitle)
        
        return header
    
    # ==================== Dashboard Tab ====================
    def create_dashboard_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Statistics cards
        stats_layout = QHBoxLayout()
        
        stats = [
            ("👥 Students", len(self.portal.get_all_students()), "#4CAF50"),
            ("📚 Courses", len(self.portal.get_all_courses()), "#2196F3"),
            ("📝 Assignments", len(self.portal.get_all_assignments()), "#FF9800"),
            ("📄 Submissions", len(self.portal.submissions_hash.get_all()), "#9C27B0")
        ]
        
        for title, count, color in stats:
            card = self.create_stat_card(title, count, color)
            stats_layout.addWidget(card)
        
        layout.addLayout(stats_layout)
        
        # Recent activity
        activity_group = QGroupBox("Recent Activity")
        activity_layout = QVBoxLayout()
        activity_group.setLayout(activity_layout)
        
        self.activity_list = QTextEdit()
        self.activity_list.setReadOnly(True)
        self.activity_list.setMaximumHeight(300)
        self.update_activity_log()
        activity_layout.addWidget(self.activity_list)
        
        layout.addWidget(activity_group)
        
        # Quick actions
        actions_group = QGroupBox("Quick Actions")
        actions_layout = QHBoxLayout()
        actions_group.setLayout(actions_layout)
        
        btn_add_student = StyledButton("Add Student", primary=True)
        btn_add_student.clicked.connect(lambda: self.tabs.setCurrentIndex(1))
        actions_layout.addWidget(btn_add_student)
        
        btn_create_assignment = StyledButton("Create Assignment", primary=True)
        btn_create_assignment.clicked.connect(lambda: self.tabs.setCurrentIndex(3))
        actions_layout.addWidget(btn_create_assignment)
        
        btn_check_plagiarism = StyledButton("Check Plagiarism", primary=True)
        btn_check_plagiarism.clicked.connect(lambda: self.tabs.setCurrentIndex(5))
        actions_layout.addWidget(btn_check_plagiarism)
        
        layout.addWidget(actions_group)
        layout.addStretch()
        
        return widget
    
    def create_stat_card(self, title, count, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-left: 5px solid {color};
                border-radius: 8px;
                padding: 20px;
            }}
        """)
        
        layout = QVBoxLayout()
        card.setLayout(layout)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; color: #666;")
        layout.addWidget(title_label)
        
        count_label = QLabel(str(count))
        count_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #333;")
        layout.addWidget(count_label)
        
        return card
    
    def update_activity_log(self):
        activities = [
            f"✅ System initialized with {len(self.portal.get_all_students())} students",
            f"📚 {len(self.portal.get_all_courses())} courses loaded",
            f"📝 {len(self.portal.get_all_assignments())} assignments active",
            "🔍 Plagiarism detector ready",
            "⚡ All systems operational"
        ]
        self.activity_list.setHtml("<br>".join(activities))
    
    # ==================== Students Tab ====================
    def create_students_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Add student form
        form_group = QGroupBox("Add New Student")
        form_layout = QHBoxLayout()
        form_group.setLayout(form_layout)
        
        self.student_id_input = StyledLineEdit("Student ID (e.g., 2024-CS-51)")
        self.student_name_input = StyledLineEdit("Full Name")
        self.student_email_input = StyledLineEdit("Email")
        self.student_dept_input = StyledLineEdit("Department")
        
        form_layout.addWidget(QLabel("ID:"))
        form_layout.addWidget(self.student_id_input)
        form_layout.addWidget(QLabel("Name:"))
        form_layout.addWidget(self.student_name_input)
        form_layout.addWidget(QLabel("Email:"))
        form_layout.addWidget(self.student_email_input)
        form_layout.addWidget(QLabel("Dept:"))
        form_layout.addWidget(self.student_dept_input)
        
        btn_add = StyledButton("Add Student", primary=True)
        btn_add.clicked.connect(self.add_student)
        form_layout.addWidget(btn_add)
        
        layout.addWidget(form_group)
        
        # Students table
        table_group = QGroupBox("All Students")
        table_layout = QVBoxLayout()
        table_group.setLayout(table_layout)
        
        self.students_table = QTableWidget()
        self.students_table.setColumnCount(4)
        self.students_table.setHorizontalHeaderLabels(["Student ID", "Name", "Email", "Department"])
        self.students_table.horizontalHeader().setStretchLastSection(True)
        self.students_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background: white;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        self.refresh_students_table()
        table_layout.addWidget(self.students_table)
        
        layout.addWidget(table_group)
        
        return widget
    
    def add_student(self):
        student_id = self.student_id_input.text().strip()
        name = self.student_name_input.text().strip()
        email = self.student_email_input.text().strip()
        dept = self.student_dept_input.text().strip()
        
        if not all([student_id, name, email, dept]):
            QMessageBox.warning(self, "Error", "All fields are required!")
            return
        
        student = Student(student_id, name, email, dept)
        self.portal.add_student(student)
        
        self.student_id_input.clear()
        self.student_name_input.clear()
        self.student_email_input.clear()
        self.student_dept_input.clear()
        
        self.refresh_students_table()
        QMessageBox.information(self, "Success", f"Student {name} added successfully!")
        self.statusBar().showMessage(f"Added student: {name}", 3000)
    
    def refresh_students_table(self):
        students = self.portal.get_all_students()
        self.students_table.setRowCount(len(students))
        
        for i, student in enumerate(students):
            self.students_table.setItem(i, 0, QTableWidgetItem(student.student_id))
            self.students_table.setItem(i, 1, QTableWidgetItem(student.name))
            self.students_table.setItem(i, 2, QTableWidgetItem(student.email))
            self.students_table.setItem(i, 3, QTableWidgetItem(student.department))
    
    # ==================== Courses Tab ====================
    def create_courses_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Add course form
        form_group = QGroupBox("Add New Course")
        form_layout = QHBoxLayout()
        form_group.setLayout(form_layout)
        
        self.course_id_input = StyledLineEdit("Course ID (e.g., CSC200)")
        self.course_name_input = StyledLineEdit("Course Name")
        self.course_dept_input = StyledLineEdit("Department")
        self.course_instructor_input = StyledLineEdit("Instructor")
        
        form_layout.addWidget(QLabel("ID:"))
        form_layout.addWidget(self.course_id_input)
        form_layout.addWidget(QLabel("Name:"))
        form_layout.addWidget(self.course_name_input)
        form_layout.addWidget(QLabel("Dept:"))
        form_layout.addWidget(self.course_dept_input)
        form_layout.addWidget(QLabel("Instructor:"))
        form_layout.addWidget(self.course_instructor_input)
        
        btn_add = StyledButton("Add Course", primary=True)
        btn_add.clicked.connect(self.add_course)
        form_layout.addWidget(btn_add)
        
        layout.addWidget(form_group)
        
        # Courses table
        table_group = QGroupBox("All Courses")
        table_layout = QVBoxLayout()
        table_group.setLayout(table_layout)
        
        self.courses_table = QTableWidget()
        self.courses_table.setColumnCount(4)
        self.courses_table.setHorizontalHeaderLabels(["Course ID", "Name", "Department", "Instructor"])
        self.courses_table.horizontalHeader().setStretchLastSection(True)
        self.courses_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background: white;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        self.refresh_courses_table()
        table_layout.addWidget(self.courses_table)
        
        layout.addWidget(table_group)
        
        return widget
    def add_course(self):
        course_id = self.course_id_input.text().strip()
        name = self.course_name_input.text().strip()
        dept = self.course_dept_input.text().strip()
        instructor = self.course_instructor_input.text().strip()
        
        if not all([course_id, name, dept, instructor]):
            QMessageBox.warning(self, "Error", "All fields are required!")
            return
        
        course = Course(course_id, name, dept, instructor)
        self.portal.add_course(course)
        
        self.course_id_input.clear()
        self.course_name_input.clear()
        self.course_dept_input.clear()
        self.course_instructor_input.clear()
        
        self.refresh_courses_table()
        QMessageBox.information(self, "Success", f"Course {name} added successfully!")
        self.statusBar().showMessage(f"Added course: {name}", 3000)
    
    def refresh_courses_table(self):
        courses = self.portal.get_all_courses()
        self.courses_table.setRowCount(len(courses))
        
        for i, course in enumerate(courses):
            self.courses_table.setItem(i, 0, QTableWidgetItem(course.course_id))
            self.courses_table.setItem(i, 1, QTableWidgetItem(course.course_name))
            self.courses_table.setItem(i, 2, QTableWidgetItem(course.department))
            self.courses_table.setItem(i, 3, QTableWidgetItem(course.instructor))
    
    # ==================== Assignments Tab ====================
    def create_assignments_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Add assignment form
        form_group = QGroupBox("Create New Assignment")
        form_layout = QVBoxLayout()
        form_group.setLayout(form_layout)
        
        row1 = QHBoxLayout()
        self.assign_id_input = StyledLineEdit("Assignment ID")
        self.assign_title_input = StyledLineEdit("Title")
        row1.addWidget(QLabel("ID:"))
        row1.addWidget(self.assign_id_input)
        row1.addWidget(QLabel("Title:"))
        row1.addWidget(self.assign_title_input)
        form_layout.addLayout(row1)
        
        row2 = QHBoxLayout()
        self.assign_course_combo = QComboBox()
        self.assign_course_combo.setMinimumHeight(35)
        self.refresh_course_combo()
        
        self.assign_score_input = QSpinBox()
        self.assign_score_input.setRange(0, 1000)
        self.assign_score_input.setValue(100)
        self.assign_score_input.setMinimumHeight(35)
        
        self.assign_due_input = StyledLineEdit("Due Date (YYYY-MM-DD)")
        
        row2.addWidget(QLabel("Course:"))
        row2.addWidget(self.assign_course_combo)
        row2.addWidget(QLabel("Max Score:"))
        row2.addWidget(self.assign_score_input)
        row2.addWidget(QLabel("Due Date:"))
        row2.addWidget(self.assign_due_input)
        form_layout.addLayout(row2)
        
        self.assign_desc_input = StyledTextEdit()
        self.assign_desc_input.setPlaceholderText("Assignment Description...")
        self.assign_desc_input.setMaximumHeight(80)
        form_layout.addWidget(QLabel("Description:"))
        form_layout.addWidget(self.assign_desc_input)
        
        btn_create = StyledButton("Create Assignment", primary=True)
        btn_create.clicked.connect(self.create_assignment)
        form_layout.addWidget(btn_create)
        
        layout.addWidget(form_group)
        
        # Assignments table
        table_group = QGroupBox("All Assignments")
        table_layout = QVBoxLayout()
        table_group.setLayout(table_layout)
        
        self.assignments_table = QTableWidget()
        self.assignments_table.setColumnCount(5)
        self.assignments_table.setHorizontalHeaderLabels(
            ["Assignment ID", "Title", "Course", "Due Date", "Max Score"]
        )
        self.assignments_table.horizontalHeader().setStretchLastSection(True)
        self.assignments_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background: white;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        self.refresh_assignments_table()
        table_layout.addWidget(self.assignments_table)
        
        layout.addWidget(table_group)
        
        return widget
    
    def refresh_course_combo(self):
        self.assign_course_combo.clear()
        courses = self.portal.get_all_courses()
        for course in courses:
            self.assign_course_combo.addItem(f"{course.course_id} - {course.course_name}", course.course_id)
    
    def create_assignment(self):
        assign_id = self.assign_id_input.text().strip()
        title = self.assign_title_input.text().strip()
        course_id = self.assign_course_combo.currentData()
        description = self.assign_desc_input.toPlainText().strip()
        due_date = self.assign_due_input.text().strip()
        max_score = self.assign_score_input.value()
        
        if not all([assign_id, title, course_id, due_date]):
            QMessageBox.warning(self, "Error", "Please fill all required fields!")
            return
        
        assignment = Assignment(assign_id, course_id, title, description, due_date, max_score)
        self.portal.add_assignment(assignment)
        
        self.assign_id_input.clear()
        self.assign_title_input.clear()
        self.assign_desc_input.clear()
        self.assign_due_input.clear()
        
        self.refresh_assignments_table()
        QMessageBox.information(self, "Success", f"Assignment '{title}' created successfully!")
        self.statusBar().showMessage(f"Created assignment: {title}", 3000)
    
    def refresh_assignments_table(self):
        assignments = self.portal.get_all_assignments()
        self.assignments_table.setRowCount(len(assignments))
        
        for i, assignment in enumerate(assignments):
            self.assignments_table.setItem(i, 0, QTableWidgetItem(assignment.assignment_id))
            self.assignments_table.setItem(i, 1, QTableWidgetItem(assignment.title))
            self.assignments_table.setItem(i, 2, QTableWidgetItem(assignment.course_id))
            self.assignments_table.setItem(i, 3, QTableWidgetItem(assignment.due_date))
            self.assignments_table.setItem(i, 4, QTableWidgetItem(str(assignment.max_score)))
    
    # ==================== Submissions Tab ====================
    def create_submissions_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Submit form
        form_group = QGroupBox("Submit Assignment")
        form_layout = QVBoxLayout()
        form_group.setLayout(form_layout)
        
        row1 = QHBoxLayout()
        self.sub_id_input = StyledLineEdit("Submission ID")
        
        self.sub_assignment_combo = QComboBox()
        self.sub_assignment_combo.setMinimumHeight(35)
        self.refresh_assignment_combo()
        
        self.sub_student_combo = QComboBox()
        self.sub_student_combo.setMinimumHeight(35)
        self.refresh_student_combo()
        
        row1.addWidget(QLabel("Submission ID:"))
        row1.addWidget(self.sub_id_input)
        row1.addWidget(QLabel("Assignment:"))
        row1.addWidget(self.sub_assignment_combo)
        row1.addWidget(QLabel("Student:"))
        row1.addWidget(self.sub_student_combo)
        form_layout.addLayout(row1)
        
        self.sub_content_input = StyledTextEdit()
        self.sub_content_input.setPlaceholderText("Paste assignment content here...")
        self.sub_content_input.setMinimumHeight(150)
        form_layout.addWidget(QLabel("Content:"))
        form_layout.addWidget(self.sub_content_input)
        
        btn_submit = StyledButton("Submit Assignment", primary=True)
        btn_submit.clicked.connect(self.submit_assignment)
        form_layout.addWidget(btn_submit)
        
        layout.addWidget(form_group)
        
        # Submissions table
        table_group = QGroupBox("All Submissions")
        table_layout = QVBoxLayout()
        table_group.setLayout(table_layout)
        
        self.submissions_table = QTableWidget()
        self.submissions_table.setColumnCount(5)
        self.submissions_table.setHorizontalHeaderLabels(
            ["Submission ID", "Assignment", "Student", "Time", "Grade"]
        )
        self.submissions_table.horizontalHeader().setStretchLastSection(True)
        self.submissions_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background: white;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        self.refresh_submissions_table()
        table_layout.addWidget(self.submissions_table)
        
        layout.addWidget(table_group)
        
        return widget
    
    def refresh_assignment_combo(self):
        self.sub_assignment_combo.clear()
        assignments = self.portal.get_all_assignments()
        for assignment in assignments:
            self.sub_assignment_combo.addItem(
                f"{assignment.assignment_id} - {assignment.title}", 
                assignment.assignment_id
            )
    
    def refresh_student_combo(self):
        self.sub_student_combo.clear()
        students = self.portal.get_all_students()
        for student in students:
            self.sub_student_combo.addItem(
                f"{student.student_id} - {student.name}", 
                student.student_id
            )
    
    def submit_assignment(self):
        sub_id = self.sub_id_input.text().strip()
        assignment_id = self.sub_assignment_combo.currentData()
        student_id = self.sub_student_combo.currentData()
        content = self.sub_content_input.toPlainText().strip()
        
        if not all([sub_id, assignment_id, student_id, content]):
            QMessageBox.warning(self, "Error", "Please fill all fields!")
            return
        
        submission_time = time.time()
        submission = Submission(sub_id, assignment_id, student_id, content, submission_time)
        self.portal.submit_assignment(submission)
        
        self.sub_id_input.clear()
        self.sub_content_input.clear()
        
        self.refresh_submissions_table()
        QMessageBox.information(self, "Success", "Assignment submitted successfully!")
        self.statusBar().showMessage(f"Submission {sub_id} added", 3000)
    
    def refresh_submissions_table(self):
        submissions = self.portal.submissions_hash.get_all()
        self.submissions_table.setRowCount(len(submissions))
        
        for i, (key, submission) in enumerate(submissions):
            self.submissions_table.setItem(i, 0, QTableWidgetItem(submission.submission_id))
            self.submissions_table.setItem(i, 1, QTableWidgetItem(submission.assignment_id))
            self.submissions_table.setItem(i, 2, QTableWidgetItem(submission.student_id))
            
            time_str = datetime.datetime.fromtimestamp(submission.submission_time).strftime('%Y-%m-%d %H:%M')
            self.submissions_table.setItem(i, 3, QTableWidgetItem(time_str))
            
            grade_str = str(submission.grade) if submission.grade is not None else "Not Graded"
            self.submissions_table.setItem(i, 4, QTableWidgetItem(grade_str))
    
    # ==================== Plagiarism Tab ====================
    def create_plagiarism_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Check form
        form_group = QGroupBox("Check Plagiarism")
        form_layout = QHBoxLayout()
        form_group.setLayout(form_layout)
        
        self.plag_assignment_combo = QComboBox()
        self.plag_assignment_combo.setMinimumHeight(35)
        self.refresh_plag_assignment_combo()
        
        form_layout.addWidget(QLabel("Select Assignment:"))
        form_layout.addWidget(self.plag_assignment_combo)
        
        btn_check = StyledButton("Check Plagiarism", primary=True)
        btn_check.clicked.connect(self.check_plagiarism)
        form_layout.addWidget(btn_check)
        
        layout.addWidget(form_group)
        
        # Progress bar
        self.plag_progress = QProgressBar()
        self.plag_progress.setVisible(False)
        self.plag_progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        layout.addWidget(self.plag_progress)
        
        # Results
        results_group = QGroupBox("Plagiarism Results")
        results_layout = QVBoxLayout()
        results_group.setLayout(results_layout)
        
        self.plag_results_table = QTableWidget()
        self.plag_results_table.setColumnCount(3)
        self.plag_results_table.setHorizontalHeaderLabels(["Student 1", "Student 2", "Similarity %"])
        self.plag_results_table.horizontalHeader().setStretchLastSection(True)
        self.plag_results_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background: white;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        results_layout.addWidget(self.plag_results_table)
        
        # Clusters display
        self.plag_clusters_text = QTextEdit()
        self.plag_clusters_text.setReadOnly(True)
        self.plag_clusters_text.setMaximumHeight(150)
        results_layout.addWidget(QLabel("Detected Clusters:"))
        results_layout.addWidget(self.plag_clusters_text)
        
        layout.addWidget(results_group)
        
        return widget
    
    def refresh_plag_assignment_combo(self):
        self.plag_assignment_combo.clear()
        assignments = self.portal.get_all_assignments()
        for assignment in assignments:
            submissions = self.portal.get_submissions_by_assignment(assignment.assignment_id)
            self.plag_assignment_combo.addItem(
                f"{assignment.assignment_id} - {assignment.title} ({len(submissions)} submissions)", 
                assignment.assignment_id
            )
    
    def check_plagiarism(self):
        assignment_id = self.plag_assignment_combo.currentData()
        
        if not assignment_id:
            QMessageBox.warning(self, "Error", "Please select an assignment!")
            return
        
        submissions = self.portal.get_submissions_by_assignment(assignment_id)
        
        if len(submissions) < 2:
            QMessageBox.information(self, "Info", "Need at least 2 submissions to check plagiarism!")
            return
        
        # Show progress
        self.plag_progress.setVisible(True)
        self.plag_progress.setValue(0)
        
        # Start worker thread
        self.worker = PlagiarismWorker(self.portal, assignment_id)
        self.worker.progress.connect(self.plag_progress.setValue)
        self.worker.finished.connect(self.display_plagiarism_results)
        self.worker.start()
        
        self.statusBar().showMessage("Checking plagiarism...", 5000)
    
    def display_plagiarism_results(self, results):
        self.plag_progress.setVisible(False)
        
        # Display similarity pairs
        pairs = results.get('results', [])
        self.plag_results_table.setRowCount(len(pairs))
        
        for i, pair in enumerate(pairs):
            self.plag_results_table.setItem(i, 0, QTableWidgetItem(pair['student1']))
            self.plag_results_table.setItem(i, 1, QTableWidgetItem(pair['student2']))
            
            similarity_pct = f"{pair['similarity']*100:.1f}%"
            item = QTableWidgetItem(similarity_pct)
            
            # Color code by severity
            if pair['similarity'] > 0.8:
                item.setBackground(QColor(255, 200, 200))
            elif pair['similarity'] > 0.7:
                item.setBackground(QColor(255, 240, 200))
            
            self.plag_results_table.setItem(i, 2, item)
        
        # Display clusters
        clusters = results.get('clusters', [])
        if clusters:
            cluster_text = f"Found {len(clusters)} plagiarism cluster(s):\n\n"
            for i, cluster in enumerate(clusters, 1):
                cluster_text += f"Cluster {i}: {', '.join(cluster)}\n"
        else:
            cluster_text = "No plagiarism clusters detected."
        
        self.plag_clusters_text.setPlainText(cluster_text)
        
        self.statusBar().showMessage(f"Found {len(pairs)} similar pairs", 5000)
        
        if pairs:
            QMessageBox.information(
                self, 
                "Plagiarism Check Complete", 
                f"Found {len(pairs)} suspicious similarity pairs!\nSee results below."
            )
    
    # ==================== Grading Tab ====================
    def create_grading_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Manual grading
        manual_group = QGroupBox("Manual Grading")
        manual_layout = QVBoxLayout()
        manual_group.setLayout(manual_layout)
        
        row1 = QHBoxLayout()
        
        self.grade_submission_combo = QComboBox()
        self.grade_submission_combo.setMinimumHeight(35)
        # Don't connect signal yet - wait until widgets are created
        self.refresh_grading_combo()
        
        self.grade_score_input = QSpinBox()
        self.grade_score_input.setRange(0, 1000)
        self.grade_score_input.setMinimumHeight(35)
        
        row1.addWidget(QLabel("Submission:"))
        row1.addWidget(self.grade_submission_combo)
        row1.addWidget(QLabel("Grade:"))
        row1.addWidget(self.grade_score_input)
        manual_layout.addLayout(row1)
        
        # Create grade_content_display BEFORE connecting signals
        self.grade_content_display = QTextEdit()
        self.grade_content_display.setReadOnly(True)
        self.grade_content_display.setMaximumHeight(150)
        manual_layout.addWidget(QLabel("Submission Content:"))
        manual_layout.addWidget(self.grade_content_display)
        
        self.grade_feedback_input = StyledTextEdit()
        self.grade_feedback_input.setPlaceholderText("Enter feedback...")
        self.grade_feedback_input.setMaximumHeight(100)
        manual_layout.addWidget(QLabel("Feedback:"))
        manual_layout.addWidget(self.grade_feedback_input)
        
        # NOW connect the signal after all widgets are created
        self.grade_submission_combo.currentIndexChanged.connect(self.load_submission_content)
        
        btn_grade = StyledButton("Submit Grade", primary=True)
        btn_grade.clicked.connect(self.submit_grade)
        manual_layout.addWidget(btn_grade)
        
        layout.addWidget(manual_group)
        
        # Auto grading
        auto_group = QGroupBox("Auto-Grading (Simple Keyword Matching)")
        auto_layout = QVBoxLayout()
        auto_group.setLayout(auto_layout)
        
        row2 = QHBoxLayout()
        
        self.auto_grade_combo = QComboBox()
        self.auto_grade_combo.setMinimumHeight(35)
        self.refresh_auto_grade_combo()
        
        row2.addWidget(QLabel("Submission:"))
        row2.addWidget(self.auto_grade_combo)
        auto_layout.addLayout(row2)
        
        self.keywords_input = StyledLineEdit("Enter keywords (comma-separated)")
        auto_layout.addWidget(QLabel("Keywords to check:"))
        auto_layout.addWidget(self.keywords_input)
        
        btn_auto_grade = StyledButton("Auto-Grade", primary=True)
        btn_auto_grade.clicked.connect(self.auto_grade)
        auto_layout.addWidget(btn_auto_grade)
        
        layout.addWidget(auto_group)
        
        # Grades table
        grades_group = QGroupBox("All Grades")
        grades_layout = QVBoxLayout()
        grades_group.setLayout(grades_layout)
        
        self.grades_table = QTableWidget()
        self.grades_table.setColumnCount(5)
        self.grades_table.setHorizontalHeaderLabels(
            ["Submission ID", "Student", "Assignment", "Grade", "Feedback"]
        )
        self.grades_table.horizontalHeader().setStretchLastSection(True)
        self.grades_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background: white;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        self.refresh_grades_table()
        grades_layout.addWidget(self.grades_table)
        
        layout.addWidget(grades_group)
        
        return widget
    
    def refresh_grading_combo(self):
        self.grade_submission_combo.clear()
        submissions = self.portal.submissions_hash.get_all()
        for key, submission in submissions:
            self.grade_submission_combo.addItem(
                f"{submission.submission_id} - {submission.student_id}", 
                submission.submission_id
            )
    
    def refresh_auto_grade_combo(self):
        self.auto_grade_combo.clear()
        submissions = self.portal.submissions_hash.get_all()
        for key, submission in submissions:
            self.auto_grade_combo.addItem(
                f"{submission.submission_id} - {submission.student_id}", 
                submission.submission_id
            )
    
    def load_submission_content(self):
        """FIXED: Added proper error handling"""
        # Check if the widget exists (fixes AttributeError)
        if not hasattr(self, 'grade_content_display'):
            return
            
        submission_id = self.grade_submission_combo.currentData()
        if submission_id:
            submission = self.portal.get_submission(submission_id)
            if submission:
                # Display first 500 characters of content
                content_preview = submission.content[:500]
                if len(submission.content) > 500:
                    content_preview += "..."
                self.grade_content_display.setPlainText(content_preview)
                
                # Load existing grade if available
                if submission.grade is not None:
                    self.grade_score_input.setValue(int(submission.grade))
                else:
                    self.grade_score_input.setValue(0)
                    
                # Load existing feedback if available
                if submission.feedback:
                    self.grade_feedback_input.setPlainText(submission.feedback)
                else:
                    self.grade_feedback_input.clear()
    
    def submit_grade(self):
        submission_id = self.grade_submission_combo.currentData()
        grade = self.grade_score_input.value()
        feedback = self.grade_feedback_input.toPlainText().strip()
        
        if not submission_id:
            QMessageBox.warning(self, "Error", "Please select a submission!")
            return
        
        success = self.portal.grade_submission(submission_id, grade, feedback)
        
        if success:
            self.refresh_grades_table()
            self.grade_feedback_input.clear()
            QMessageBox.information(self, "Success", f"Grade {grade} submitted successfully!")
            self.statusBar().showMessage(f"Graded submission {submission_id}", 3000)
        else:
            QMessageBox.warning(self, "Error", "Failed to submit grade!")
    
    def auto_grade(self):
        submission_id = self.auto_grade_combo.currentData()
        keywords_text = self.keywords_input.text().strip()
        
        if not submission_id or not keywords_text:
            QMessageBox.warning(self, "Error", "Please select submission and enter keywords!")
            return
        
        keywords = [k.strip() for k in keywords_text.split(',')]
        
        grade = self.portal.auto_grade_simple(submission_id, keywords)
        
        if grade is not None:
            self.refresh_grades_table()
            QMessageBox.information(
                self, 
                "Auto-Grading Complete", 
                f"Grade: {grade:.1f}\nBased on keyword matching."
            )
            self.statusBar().showMessage(f"Auto-graded: {grade:.1f}", 3000)
        else:
            QMessageBox.warning(self, "Error", "Failed to auto-grade!")
    
    def refresh_grades_table(self):
        submissions = self.portal.submissions_hash.get_all()
        graded = [s for k, s in submissions if s.grade is not None]
        
        self.grades_table.setRowCount(len(graded))
        
        for i, submission in enumerate(graded):
            self.grades_table.setItem(i, 0, QTableWidgetItem(submission.submission_id))
            self.grades_table.setItem(i, 1, QTableWidgetItem(submission.student_id))
            self.grades_table.setItem(i, 2, QTableWidgetItem(submission.assignment_id))
            self.grades_table.setItem(i, 3, QTableWidgetItem(f"{submission.grade:.1f}"))
            
            feedback_preview = submission.feedback[:50]
            if len(submission.feedback) > 50:
                feedback_preview += "..."
            self.grades_table.setItem(i, 4, QTableWidgetItem(feedback_preview))
    
    # ==================== Sample Data ====================
    def init_sample_data(self):
        """Initialize the portal with sample data for testing"""
        # Add sample students
        students_data = [
            ("2024-CS-51", "Waleed Hassan", "waleed@uet.edu.pk", "Computer Science"),
            ("2024-CS-45", "Hammad Khan", "hammad@uet.edu.pk", "Computer Science"),
            ("2024-CS-30", "Ali Ahmed", "ali@uet.edu.pk", "Computer Science"),
            ("2024-CS-22", "Sara Khan", "sara@uet.edu.pk", "Computer Science"),
            ("2024-CS-18", "Fatima Malik", "fatima@uet.edu.pk", "Computer Science"),
        ]
        
        for sid, name, email, dept in students_data:
            student = Student(sid, name, email, dept)
            self.portal.add_student(student)
        
        # Add sample courses
        courses_data = [
            ("CSC200", "Data Structures and Algorithms", "Computer Science", "Sir Nazeef Ul Haq"),
            ("CSC101", "Programming Fundamentals", "Computer Science", "Dr. Ahmad"),
            ("CSC300", "Database Systems", "Computer Science", "Dr. Khan"),
        ]
        
        for cid, name, dept, instructor in courses_data:
            course = Course(cid, name, dept, instructor)
            self.portal.add_course(course)
        
        # Add sample assignments
        assignments_data = [
            ("A1", "CSC200", "AVL Tree Implementation", "Implement a self-balancing AVL tree", "2024-12-31", 100),
            ("A2", "CSC200", "Hash Table with Chaining", "Create hash table with collision resolution", "2025-01-15", 100),
            ("A3", "CSC101", "Calculator Program", "Build a simple calculator", "2025-01-10", 50),
        ]
        
        for aid, cid, title, desc, due, score in assignments_data:
            assignment = Assignment(aid, cid, title, desc, due, score)
            self.portal.add_assignment(assignment)
        
        # Add sample submissions with similar content for plagiarism testing
        base_content = """
        An AVL tree is a self-balancing binary search tree. In an AVL tree, 
        the heights of the two child subtrees of any node differ by at most one. 
        If at any time they differ by more than one, rebalancing is done to restore this property.
        """
        
        submissions_data = [
            ("S1", "A1", "2024-CS-51", base_content + " Implementation uses rotation methods."),
            ("S2", "A1", "2024-CS-45", base_content + " The implementation includes rotation functions."),
            ("S3", "A1", "2024-CS-30", "A completely different approach using recursive methods for tree balancing."),
            ("S4", "A1", "2024-CS-22", base_content + " Rotations are crucial for maintaining balance."),
        ]
        
        for sid, aid, student_id, content in submissions_data:
            submission = Submission(sid, aid, student_id, content, time.time())
            self.portal.submit_assignment(submission)