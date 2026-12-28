from datetime import timedelta
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QMessageBox
)

from core.date_utils import DateUtils
from ui.app_theme import AppTheme
from .core.config import DAY_ACCENTS, DAY_NAMES, RECURRENCE_OPTIONS
from .core.data import TaskTrackerData
from .ui.dashboard import TaskTrackerDashboard
from .ui.day_column import TaskDayActions, TaskDayColumn
from .ui.filter_bar import TaskFilterBar

RECURRENCE_BY_LABEL = dict(RECURRENCE_OPTIONS)


class TaskTrackerWindow(QWidget):
    def __init__(self, app):
        super().__init__(None, Qt.WindowType.Window)
        self.app = app
        self.data = TaskTrackerData(app.db)
        self.window = self

        self.setWindowTitle("Task Tracker Settimanale")
        self.resize(1340, 800)
        self.setMinimumSize(1160, 640)
        AppTheme.apply_window(self)

        self.week_start = self.data.get_current_week_start()
        self.week_label = None
        self.dashboard = None
        self.week_frame = None
        self.week_layout = None
        self.day_actions = TaskDayActions(
            self.add_task, self.toggle_task, self.delete_task, self.edit_task
        )
        self.filter_bar = None

        self.create_widgets()
        self.load_week()
        self.show()

    def is_open(self):
        try:
            return self.isVisible()
        except RuntimeError:
            return False

    def closeEvent(self, event):
        self.app.windows.unregister_task_tracker(self)
        super().closeEvent(event)

    def close(self):
        self.app.windows.unregister_task_tracker(self)
        super().close()

    def create_widgets(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header Bar
        header = QWidget()
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(24, 16, 24, 12)
        h_layout.setSpacing(12)

        title_box = QVBoxLayout()
        title_box.setSpacing(1)

        t_lbl = QLabel("Task Tracker Settimanale")
        t_lbl.setFont(AppTheme.font(15, "bold"))
        t_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; letter-spacing: -0.3px;")
        title_box.addWidget(t_lbl)

        sub_lbl = QLabel("Pianificazione e monitoraggio studio")
        sub_lbl.setFont(AppTheme.font(8))
        sub_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED};")
        title_box.addWidget(sub_lbl)
        h_layout.addLayout(title_box)

        # Week label
        self.week_label = QLabel("")
        self.week_label.setFont(AppTheme.font(11, "bold"))
        self.week_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.week_label.setStyleSheet(f"color: {AppTheme.TEXT};")
        h_layout.addWidget(self.week_label, stretch=1)

        # Nav buttons
        btn_prev = self.create_nav_button("<", self.show_previous_week)
        h_layout.addWidget(btn_prev)

        btn_today = self.create_nav_button("Oggi", self.show_current_week)
        h_layout.addWidget(btn_today)

        btn_next = self.create_nav_button(">", self.show_next_week)
        h_layout.addWidget(btn_next)

        btn_plan = self.create_nav_button("Piano", self.app.windows.open_task_plan)
        btn_plan.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.PRIMARY};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 6px;
                padding: 5px 14px;
                font-weight: bold;
            }}
        """)
        h_layout.addWidget(btn_plan)

        main_layout.addWidget(header)

        # Filter bar
        self.filter_bar = TaskFilterBar(self, self.load_week)
        main_layout.addWidget(self.filter_bar)

        # Dashboard (KPIs, Bars, Trend)
        self.dashboard = TaskTrackerDashboard(self, self.load_week)
        main_layout.addWidget(self.dashboard)

        # 7 Day Columns Area
        self.week_frame = QWidget()
        self.week_layout = QHBoxLayout(self.week_frame)
        self.week_layout.setContentsMargins(24, 0, 24, 20)
        self.week_layout.setSpacing(10)

        main_layout.addWidget(self.week_frame, stretch=1)

    def create_nav_button(self, text, command):
        btn = QPushButton(text)
        btn.setFont(AppTheme.font(9, "bold"))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.HEADER};
                color: {AppTheme.TEXT_ON_DARK};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 6px;
                padding: 5px 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {AppTheme.HOVER};
                border-color: {AppTheme.PRIMARY};
            }}
        """)
        btn.clicked.connect(command)
        return btn

    def load_week(self):
        self.clear_week()
        self.update_week_label()

        tasks_by_day = self.data.get_tasks_by_day(self.week_start)
        tasks_by_day = self.filter_bar.apply(tasks_by_day)
        week_stats = self.data.get_week_stats(self.week_start, tasks_by_day)
        month_stats = self.data.get_month_stats(self.week_start.year, self.week_start.month)
        self.dashboard.update(self.week_start, week_stats, month_stats)

        for index in range(7):
            day_date = self.week_start + timedelta(days=index)
            col_tasks = tasks_by_day.get(day_date, [])
            col = TaskDayColumn(
                self.week_frame,
                index,
                day_date,
                DAY_NAMES[index],
                DAY_ACCENTS[index],
                col_tasks,
                self.day_actions,
            )
            self.week_layout.addWidget(col, stretch=1)

    def clear_week(self):
        while self.week_layout.count():
            item = self.week_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def update_week_label(self):
        week_end = self.week_start + timedelta(days=6)
        self.week_label.setText(
            f"{DateUtils.format(self.week_start)}   —   {DateUtils.format(week_end)}"
        )

    def add_task(self, day_date, title_entry, subject_entry=None, recurrence_var=None):
        title = title_entry.get().strip()
        subject = self.get_subject_from_entry(subject_entry)
        if not title or title == "Nuova task":
            QMessageBox.warning(self, "Task vuota", "Inserisci il nome della task.")
            return

        due_date = DateUtils.format(day_date)
        recurrence = self.get_recurrence_from_var(recurrence_var)
        if recurrence:
            self.app.db.tasks.add_recurring(title, subject, due_date, recurrence)
        else:
            self.app.db.tasks.add(title, subject, due_date)

        title_entry.delete(0)
        title_entry.focus_set()
        if subject_entry is not None:
            subject_entry.delete(0)
        if recurrence_var is not None:
            recurrence_var.set(RECURRENCE_OPTIONS[0][0])
        self.app.refresh.refresh_progress()
        self.load_week()

    def get_subject_from_entry(self, subject_entry):
        if subject_entry is None:
            return ""
        subject = subject_entry.get().strip()
        return "" if subject == "Materia" else subject

    def get_recurrence_from_var(self, recurrence_var):
        if recurrence_var is None:
            return ""
        return RECURRENCE_BY_LABEL.get(recurrence_var.get(), "")

    def toggle_task(self, task_id, completed):
        self.app.db.tasks.set_completed(task_id, completed)
        self.app.refresh.refresh_progress()
        self.load_week()

    def edit_task(self, task_id, title, subject, due_date):
        title = title.strip()
        subject = subject.strip()
        due_date = due_date.strip()
        if not title:
            QMessageBox.warning(self, "Task vuota", "Inserisci il nome della task.")
            return
        if not DateUtils.is_valid(due_date):
            QMessageBox.critical(self, "Data non valida", "Usa il formato GG-MM-AAAA.")
            return
        self.app.db.tasks.update(task_id, title, subject, due_date)
        self.app.refresh.refresh_progress()
        self.load_week()

    def delete_task(self, task_id):
        recurring_info = self.app.db.tasks.get_recurring_info(task_id)
        if recurring_info and recurring_info[0]:
            reply = QMessageBox.question(
                self,
                "Task ricorrente",
                "Questa task fa parte di una ricorrenza.\n\n"
                "Sì: ferma tutta la ricorrenza ed elimina le occorrenze non completate.\n"
                "No: elimina solo questa singola giornata.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if reply == QMessageBox.StandardButton.Cancel:
                return
            if reply == QMessageBox.StandardButton.Yes:
                self.app.db.tasks.delete_recurring_series(recurring_info[0])
            else:
                self.app.db.tasks.delete(task_id)
        else:
            self.app.db.tasks.delete(task_id)
        self.app.refresh.refresh_progress()
        self.load_week()

    def show_previous_week(self):
        self.week_start -= timedelta(days=7)
        self.load_week()

    def show_current_week(self):
        self.week_start = self.data.get_current_week_start()
        self.load_week()

    def show_next_week(self):
        self.week_start += timedelta(days=7)
        self.load_week()
