from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QComboBox, QWidget
)

from ui.app_theme import AppTheme
from ..core.config import RECURRENCE_OPTIONS


class EntryCompat(QLineEdit):
    """QLineEdit with helper methods for Tkinter compatibility."""
    def get(self):
        return self.text()

    def delete(self, start, end=None):
        self.clear()

    def insert(self, pos, text):
        self.setText(text)

    def focus_set(self):
        self.setFocus()

    def config(self, **kwargs):
        pass


class ComboCompat(QComboBox):
    """QComboBox with .get() and .set() for Tkinter StringVar compatibility."""
    def get(self):
        return self.currentText()

    def set(self, text):
        self.setCurrentText(text)


class TaskInputForm(QWidget):
    SUBJECT_PLACEHOLDER = "Materia"
    TITLE_PLACEHOLDER = "Nuova task"

    def __init__(self, parent, day_date, accent, add_task):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.day_date = day_date
        self.accent = accent
        self.add_task = add_task
        self.is_open = False

        self.toggle_button = None
        self.body = None
        self.title_entry = None
        self.subject_entry = None
        self.recurrence_var = None

        self.create_widgets()

    def create_widgets(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.toggle_button = QPushButton("+ Task")
        self.toggle_button.setFont(AppTheme.font(8, "bold"))
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.accent};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 5px;
                padding: 4px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.accent}dd;
            }}
        """)
        self.toggle_button.clicked.connect(self.toggle)
        layout.addWidget(self.toggle_button)

        self.body = QWidget()
        b_layout = QVBoxLayout(self.body)
        b_layout.setContentsMargins(0, 4, 0, 0)
        b_layout.setSpacing(4)

        self.title_entry = EntryCompat()
        self.title_entry.setPlaceholderText(self.TITLE_PLACEHOLDER)
        self.title_entry.setFont(AppTheme.font(8))
        self.title_entry.returnPressed.connect(self.submit)
        b_layout.addWidget(self.title_entry)

        self.subject_entry = EntryCompat()
        self.subject_entry.setPlaceholderText(self.SUBJECT_PLACEHOLDER)
        self.subject_entry.setFont(AppTheme.font(8))
        self.subject_entry.returnPressed.connect(self.submit)
        b_layout.addWidget(self.subject_entry)

        row = QHBoxLayout()
        row.setSpacing(4)

        self.recurrence_var = ComboCompat()
        for label, _ in RECURRENCE_OPTIONS:
            self.recurrence_var.addItem(label)
        self.recurrence_var.setFont(AppTheme.font(8))
        row.addWidget(self.recurrence_var, stretch=1)

        add_btn = QPushButton("+")
        add_btn.setFixedSize(26, 26)
        add_btn.setFont(AppTheme.font(9, "bold"))
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.accent};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }}
        """)
        add_btn.clicked.connect(self.submit)
        row.addWidget(add_btn)

        b_layout.addLayout(row)

        self.body.setVisible(False)
        layout.addWidget(self.body)

    def toggle(self):
        self.is_open = not self.is_open
        self.body.setVisible(self.is_open)
        if self.is_open:
            self.toggle_button.setText("- Chiudi")
            self.title_entry.setFocus()
        else:
            self.toggle_button.setText("+ Task")

    def submit(self):
        self.add_task(
            self.day_date,
            self.title_entry,
            self.subject_entry,
            self.recurrence_var,
        )
