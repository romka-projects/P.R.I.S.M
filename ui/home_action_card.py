from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget, QGridLayout
)

from ui.app_theme import AppTheme


class HomeActionCard(QFrame):
    """Modern elevated action card for the application's home screen."""

    def __init__(self, parent, title, button_text, command, accent):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.parent_ref = parent
        self.accent = accent
        self.title = title
        self.command = command

        self.setObjectName("ActionCard")
        self.setStyleSheet(f"""
            QFrame#ActionCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
            QFrame#ActionCard:hover {{
                border-color: {accent};
                background-color: {AppTheme.CARD_ALT};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 16, 0)
        layout.setSpacing(12)

        # Left accent strip
        accent_strip = QFrame()
        accent_strip.setFixedWidth(5)
        accent_strip.setStyleSheet(f"""
            background-color: {accent};
            border-top-left-radius: 9px;
            border-bottom-left-radius: 9px;
            border: none;
        """)
        layout.addWidget(accent_strip)

        # Content stack
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        c_layout = QVBoxLayout(content)
        c_layout.setContentsMargins(6, 14, 6, 14)
        c_layout.setSpacing(10)

        title_lbl = QLabel(title)
        title_lbl.setFont(AppTheme.font(11, "bold"))
        title_lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        title_lbl.setWordWrap(True)
        c_layout.addWidget(title_lbl)

        btn = QPushButton(button_text)
        btn.setFont(AppTheme.font(9, "bold"))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {accent};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {accent}dd;
            }}
            QPushButton:pressed {{
                background-color: {accent}aa;
            }}
        """)
        btn.clicked.connect(command)
        c_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(content, stretch=1)

    def grid(self, row, column):
        if hasattr(self.parent_ref, "layout") and isinstance(self.parent_ref.layout(), QGridLayout):
            self.parent_ref.layout().addWidget(self, row, column)
        elif isinstance(self.parent_ref, QGridLayout):
            self.parent_ref.addWidget(self, row, column)
