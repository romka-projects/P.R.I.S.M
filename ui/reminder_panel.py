from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QWidget
)

from ui.app_theme import AppTheme


class ReminderPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.frame = self

        self.setObjectName("ReminderCard")
        self.setStyleSheet(f"""
            QFrame#ReminderCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(6)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        bell_icon = QLabel("🔔")
        bell_icon.setStyleSheet("font-size: 14px; background: transparent;")
        header_layout.addWidget(bell_icon)

        title_lbl = QLabel("Promemoria & Urgenze")
        title_lbl.setFont(AppTheme.font(10, "bold"))
        title_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent;")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        self.label = QLabel("Nessuna urgenza: sei in pari.")
        self.label.setFont(AppTheme.font(9))
        self.label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        self.label.setWordWrap(True)
        layout.addWidget(self.label)

    def refresh(self, snapshot):
        today = snapshot.today
        upcoming = []
        for exam in snapshot.pending_exams:
            days = exam.days_from(today)
            if days is not None and 0 <= days <= 7:
                upcoming.append(f"{exam.subject} ({days} gg)")

        overdue = sum(
            1
            for task in snapshot.tasks
            if not task.completed and task.date is not None and task.date < today
        )

        messages = []
        if upcoming:
            messages.append("⚠️  Esami vicini: " + "  •  ".join(upcoming[:3]))
        if overdue:
            messages.append(f"⏰  Hai {overdue} task scadute da recuperare")

        if messages:
            self.label.setText("\n".join(messages))
            self.label.setStyleSheet(f"color: {AppTheme.WARNING}; background: transparent; font-weight: 500;")
        else:
            self.label.setText("✓  Nessuna urgenza: sei perfettamente in pari.")
            self.label.setStyleSheet(f"color: {AppTheme.SUCCESS_TEXT}; background: transparent; font-weight: 500;")
