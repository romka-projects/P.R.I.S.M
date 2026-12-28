from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget, QGridLayout
)

from core.date_utils import DateUtils
from ui.app_theme import AppTheme


class TodayDashboard(QFrame):
    ROW_BG = AppTheme.CARD
    HEADER_BG = AppTheme.HEADER
    ROW_BORDER = AppTheme.BORDER

    def __init__(self, root=None, colors=None):
        super().__init__(root)
        self.colors = colors or AppTheme.colors()
        self.is_open = True

        self.body = None
        self.toggle_button = None
        self.task_value = None
        self.task_detail = None
        self.exam_value = None
        self.exam_detail = None
        self.next_value = None
        self.next_detail = None

        self.create_widgets()

    def create_widgets(self):
        self.setObjectName("TodayCard")
        self.setStyleSheet(f"""
            QFrame#TodayCard {{
                background-color: {self.ROW_BG};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 10px;
            }}
        """)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        # Header bar with toggle
        header = QFrame()
        header.setStyleSheet(f"""
            background-color: {self.HEADER_BG};
            border-top-left-radius: 9px;
            border-top-right-radius: 9px;
            border-bottom: 1px solid {self.ROW_BORDER};
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(14, 8, 14, 8)

        self.toggle_button = QPushButton("PANORAMICA DI OGGI  ▼")
        self.toggle_button.setFont(AppTheme.font(10, "bold"))
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                text-align: left;
                padding: 2px 0px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                color: {AppTheme.INFO};
            }}
        """)
        self.toggle_button.clicked.connect(self.toggle)
        h_layout.addWidget(self.toggle_button)
        outer_layout.addWidget(header)

        # Body container
        self.body = QWidget()
        self.body.setStyleSheet("background: transparent;")
        b_layout = QGridLayout(self.body)
        b_layout.setContentsMargins(14, 14, 14, 14)
        b_layout.setSpacing(12)

        self.task_value, self.task_detail = self.create_info_block("Task Oggi", 0, b_layout)
        self.exam_value, self.exam_detail = self.create_info_block("Esami", 1, b_layout)
        self.next_value, self.next_detail = self.create_info_block("Prossima Scadenza", 2, b_layout)

        outer_layout.addWidget(self.body)

    def create_info_block(self, title, column, parent_layout):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {AppTheme.CARD_ALT};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 8px;
            }}
        """)
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(14, 12, 14, 12)
        c_layout.setSpacing(4)

        t_lbl = QLabel(title.upper())
        t_lbl.setFont(AppTheme.font(8, "bold"))
        t_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; border: none; background: transparent;")
        c_layout.addWidget(t_lbl)

        v_lbl = QLabel("-")
        v_lbl.setFont(AppTheme.font(13, "bold"))
        v_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; border: none; background: transparent;")
        c_layout.addWidget(v_lbl)

        d_lbl = QLabel("-")
        d_lbl.setFont(AppTheme.font(8))
        d_lbl.setStyleSheet(f"color: {AppTheme.TEXT_DIM}; border: none; background: transparent;")
        d_lbl.setWordWrap(True)
        c_layout.addWidget(d_lbl)

        parent_layout.addWidget(card, 0, column)
        return v_lbl, d_lbl

    def toggle(self):
        self.is_open = not self.is_open
        self.body.setVisible(self.is_open)
        if self.is_open:
            self.toggle_button.setText("PANORAMICA DI OGGI  ▼")
        else:
            self.toggle_button.setText("PANORAMICA DI OGGI  ►")

    def refresh(self, snapshot):
        today = snapshot.today
        today_tasks = snapshot.today_tasks
        pending_exams = self.get_future_exams(snapshot.pending_exams, today)

        self.update_task_block(today_tasks, snapshot.completed_today_tasks)
        self.update_exam_block(pending_exams, today)
        self.update_next_block(snapshot.tasks, pending_exams, today)

    def update_task_block(self, today_tasks, completed):
        self.task_value.setText(f"{completed}/{len(today_tasks)} completate")

        pending = [task for task in today_tasks if not task.completed]
        if pending:
            self.task_detail.setText(self.join_items(self.format_task(task) for task in pending[:3]))
        else:
            self.task_detail.setText("Nessuna task in sospeso")

    def update_exam_block(self, pending_exams, today):
        today_exams = [exam for exam in pending_exams if exam.date == today]
        if today_exams:
            self.exam_value.setText(f"{len(today_exams)} oggi!")
            self.exam_detail.setText(self.join_items(exam.subject for exam in today_exams[:3]))
            return

        if pending_exams:
            next_exam = pending_exams[0]
            days = next_exam.days_from(today)
            self.exam_value.setText(f"{days} giorni" if days != 1 else "1 giorno")
            self.exam_detail.setText(f"{next_exam.subject} ({next_exam.date_text})")
        else:
            self.exam_value.setText("Nessun esame")
            self.exam_detail.setText("Non ci sono appelli futuri")

    def update_next_block(self, tasks, pending_exams, today):
        deadlines = []
        for task in tasks:
            parsed_date = task.date
            if task.completed or parsed_date is None or parsed_date < today:
                continue
            deadlines.append((parsed_date, task.title, task.subject, "Task"))

        for exam in pending_exams:
            deadlines.append((exam.date, exam.subject, "", "Esame"))

        if not deadlines:
            self.next_value.setText("Libero")
            self.next_detail.setText("Nessuna scadenza in arrivo")
            return

        next_date, title, subject, kind = sorted(deadlines, key=lambda item: item[0])[0]
        days = (next_date - today).days
        self.next_value.setText("Oggi" if days == 0 else (f"{days} giorni" if days != 1 else "1 giorno"))
        detail = f"{kind}: {title}"
        if subject:
            detail += f" - {subject}"
        self.next_detail.setText(f"{detail} ({DateUtils.format(next_date)})")

    def get_future_exams(self, exams, today):
        future = [e for e in exams if e.date is not None and e.date >= today]
        return sorted(future, key=lambda exam: (exam.date, exam.subject.casefold()))

    def format_task(self, task):
        return f"{task.title} - {task.subject}" if task.subject else task.title

    def join_items(self, items):
        return "\n".join(f"• {item}" for item in items)
