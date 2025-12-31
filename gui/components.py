# gui/components.py - Reusable UI Components

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPainter, QPixmap, QPen, QBrush
import config

class ModernButton(QPushButton):
    """Modern styled button"""
    def __init__(self, text, button_type='primary'):
        super().__init__(text)
        self.button_type = button_type
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        self._apply_style()
    
    def _apply_style(self):
        if self.button_type == 'primary':
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {config.COLORS['primary']};
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 10px 24px;
                    font-size: 14px;
                    font-weight: 500;
                }}
                QPushButton:hover {{
                    background-color: {config.COLORS['primary_dark']};
                }}
            """)
        elif self.button_type == 'secondary':
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: white;
                    color: {config.COLORS['primary']};
                    border: 1px solid {config.COLORS['border']};
                    border-radius: 4px;
                    padding: 10px 24px;
                    font-size: 14px;
                    font-weight: 500;
                }}
                QPushButton:hover {{
                    background-color: {config.COLORS['hover']};
                }}
            """)
        elif self.button_type == 'danger':
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {config.COLORS['accent']};
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 10px 24px;
                    font-size: 14px;
                    font-weight: 500;
                }}
                QPushButton:hover {{
                    background-color: #D33B29;
                }}
            """)


class ModernLineEdit(QLineEdit):
    """Modern text input"""
    def __init__(self, placeholder=""):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(48)
        self.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid {config.COLORS['border']};
                border-radius: 4px;
                padding: 12px 16px;
                font-size: 14px;
                background: white;
            }}
            QLineEdit:focus {{
                border: 2px solid {config.COLORS['primary']};
                padding: 11px 15px;
            }}
        """)


class ModernTextEdit(QTextEdit):
    """Modern text area"""
    def __init__(self, placeholder=""):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(120)
        self.setStyleSheet(f"""
            QTextEdit {{
                border: 1px solid {config.COLORS['border']};
                border-radius: 4px;
                padding: 12px 16px;
                font-size: 14px;
                background: white;
            }}
            QTextEdit:focus {{
                border: 2px solid {config.COLORS['primary']};
            }}
        """)


class ClassCard(QFrame):
    """Card for displaying a class"""
    clicked = pyqtSignal()
    
    def __init__(self, class_name, teacher_name, class_code, color=None):
        super().__init__()
        self.setFixedSize(300, 280)
        self.setCursor(Qt.PointingHandCursor)
        
        if color is None:
            import random
            colors = [config.COLORS['primary'], config.COLORS['secondary'], '#E67C73', '#F4B400']
            color = random.choice(colors)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)
        
        # Header
        header = QFrame()
        header.setFixedHeight(120)
        header.setStyleSheet(f"background-color: {color}; border-top-left-radius: 8px; border-top-right-radius: 8px;")
        
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(16, 16, 16, 16)
        header.setLayout(header_layout)
        
        name_label = QLabel(class_name)
        name_label.setWordWrap(True)
        name_label.setStyleSheet("color: white; font-size: 18px; font-weight: 500;")
        header_layout.addWidget(name_label)
        
        header_layout.addStretch()
        
        code_label = QLabel(f"Code: {class_code}")
        code_label.setStyleSheet("color: white; font-size: 13px;")
        header_layout.addWidget(code_label)
        
        layout.addWidget(header)
        
        # Content
        content = QFrame()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(16, 16, 16, 16)
        content.setLayout(content_layout)
        
        teacher_label = QLabel(f"Teacher: {teacher_name}")
        teacher_label.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-size: 14px;")
        content_layout.addWidget(teacher_label)
        
        content_layout.addStretch()
        
        view_btn = ModernButton("View Class", 'secondary')
        view_btn.clicked.connect(self.clicked.emit)
        content_layout.addWidget(view_btn)
        
        layout.addWidget(content)
        
        self.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
            }}
        """)
    
    def mousePressEvent(self, event):
        self.clicked.emit()


class AssignmentCard(QFrame):
    """Card for displaying an assignment"""
    clicked = pyqtSignal()
    
    def __init__(self, title, due_date, status="pending"):
        super().__init__()
        self.setFixedHeight(100)
        self.setCursor(Qt.PointingHandCursor)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 12, 16, 12)
        self.setLayout(layout)
        
        # Header
        header_row = QHBoxLayout()
        
        icon = QLabel("📄")
        icon.setStyleSheet("font-size: 24px;")
        header_row.addWidget(icon)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {config.COLORS['text_primary']}; font-size: 14px; font-weight: 500;")
        header_row.addWidget(title_label, 1)
        
        status_colors = {
            'pending': config.COLORS['warning'],
            'submitted': config.COLORS['secondary'],
            'graded': config.COLORS['primary']
        }
        
        status_badge = QLabel(status.upper())
        status_badge.setStyleSheet(f"""
            background-color: {status_colors.get(status, config.COLORS['primary'])};
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
        """)
        status_badge.setFixedHeight(24)
        header_row.addWidget(status_badge)
        
        layout.addLayout(header_row)
        
        # Due date
        due_label = QLabel(f"Due: {due_date}")
        due_label.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-size: 13px; margin-left: 32px;")
        layout.addWidget(due_label)
        
        self.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
            }}
        """)
    
    def mousePressEvent(self, event):
        self.clicked.emit()


class Avatar(QLabel):
    """User avatar with initials"""
    def __init__(self, name, size=40):
        super().__init__()
        self.setFixedSize(size, size)
        
        words = name.split()
        if len(words) >= 2:
            initials = words[0][0].upper() + words[-1][0].upper()
        else:
            initials = words[0][0].upper() if words else "U"
        
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.setBrush(QBrush(QColor(config.COLORS['primary'])))
        painter.setPen(QPen(Qt.NoPen))
        painter.drawEllipse(0, 0, size, size)
        
        painter.setPen(QPen(QColor('white')))
        font = QFont()
        font.setPointSize(int(size / 3))
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(0, 0, size, size, Qt.AlignCenter, initials)
        
        painter.end()
        self.setPixmap(pixmap)


class EmptyState(QFrame):
    """Empty state placeholder"""
    def __init__(self, message="No items", icon="🔭"):
        super().__init__()
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        self.setLayout(layout)
        
        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 64px;")
        layout.addWidget(icon_label)
        
        msg_label = QLabel(message)
        msg_label.setAlignment(Qt.AlignCenter)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet(f"color: {config.COLORS['text_secondary']}; font-size: 16px;")
        layout.addWidget(msg_label)
        
        self.setMinimumHeight(300)
