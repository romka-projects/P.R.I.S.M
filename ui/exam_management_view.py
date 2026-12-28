from collections import defaultdict
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QScrollArea, QVBoxLayout, QHBoxLayout, QLabel, QFrame
)

from core.date_utils import DateUtils
from ui.app_theme import AppTheme
from ui.exam_table import ExamTable
from ui.input_section import InputSection
from ui.progress_section import ProgressSection


class ExamManagementView:
    def __init__(self, app):
        self.app = app
        self.counter_label = None
        self.input_section = None
        self.exam_table = None
        self.progress_section = None
        self.scroll_area = None
        self.content_frame = None
        self.selected_table_row = None
        self.selected_exam_date = None

    def create(self, parent):
        app = self.app

        outer_layout = QVBoxLayout(parent)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        self.scroll_area = QScrollArea(parent)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.content_frame = QWidget()
        self.content_frame.setObjectName("ExamManagementShell")
        self.content_frame.setStyleSheet(f"QWidget#ExamManagementShell {{ background-color: {AppTheme.BACKGROUND}; }}")

        layout = QVBoxLayout(self.content_frame)
        layout.setContentsMargins(28, 20, 28, 28)
        layout.setSpacing(16)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Header bar
        header_frame = QWidget()
        header_frame.setStyleSheet("background: transparent;")
        h_layout = QVBoxLayout(header_frame)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(4)

        title = QLabel("Gestione Esami & Appelli")
        title.setFont(AppTheme.font(16, "bold"))
        title.setStyleSheet(f"color: {AppTheme.TEXT}; letter-spacing: -0.3px; background: transparent;")
        h_layout.addWidget(title)

        self.counter_label = QLabel("Materie in Lista: 0  |  Da Sostenere: 0  |  Superate: 0")
        self.counter_label.setFont(AppTheme.font(10, "bold"))
        self.counter_label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        h_layout.addWidget(self.counter_label)

        layout.addWidget(header_frame)

        # Input Form Section
        self.input_section = InputSection(
            self.content_frame,
            app.colors,
            app.windows.open_study_plan,
            app.windows.open_task_tracker,
            app.exam_controller.add_exam,
            app.exam_controller.save_date_edit,
            app.exam_controller.clear_all_forecast,
            app.exam_controller.delete_selected_date,
        )
        layout.addWidget(self.input_section)

        # Exam Table Section
        self.exam_table = ExamTable(
            self.content_frame,
            app.colors,
            app.exam_controller.select_table_row,
            app.exam_controller.show_table_menu,
            app.exam_controller.select_exam_date,
            app.exam_controller.show_exam_date_menu,
            on_edit_dialog=app.exam_controller.open_date_edit_dialog,
            on_delete_date=app.exam_controller.delete_selected_date,
        )
        layout.addWidget(self.exam_table)

        # Progress Section
        self.progress_section = ProgressSection(self.content_frame, app.colors)
        layout.addWidget(self.progress_section)

        self.scroll_area.setWidget(self.content_frame)
        outer_layout.addWidget(self.scroll_area)
        self.refresh()

    def close(self):
        self.counter_label = None
        self.input_section = None
        self.exam_table = None
        self.progress_section = None
        self.scroll_area = None
        self.content_frame = None
        self.selected_table_row = None
        self.selected_exam_date = None

    def refresh(self):
        if not self.exam_table or not self.app.window_manager.window_exists(self.exam_table):
            return
        done, todo = self.app.db.exams.get_summary()
        total = done + todo
        if self.counter_label:
            self.counter_label.setText(
                f"Materie in Lista: {total}  |  Da Sostenere: {todo}  |  Superate: {done}"
            )
        self.exam_table.update(self.get_grouped_pending_exams())

    def get_grouped_pending_exams(self):
        grouped_exams = defaultdict(list)
        for exam in self.app.db.exams.get_pending():
            grouped_exams[exam.subject].append(exam)
        return dict(sorted(grouped_exams.items(), key=self.pending_exam_sort_key))

    @staticmethod
    def pending_exam_sort_key(grouped_item):
        subject_name, exam_dates = grouped_item
        valid_days = [
            exam.days_from(DateUtils.today())
            for exam in exam_dates
            if exam.date is not None
        ]
        upcoming_days = [days for days in valid_days if days >= 0]

        if upcoming_days:
            return 0, min(upcoming_days), subject_name.casefold()
        if valid_days:
            return 1, min(valid_days), subject_name.casefold()
        return 2, 9999, subject_name.casefold()
