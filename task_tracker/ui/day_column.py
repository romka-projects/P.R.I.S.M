from datetime import date
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QWidget
)

from core.date_utils import DateUtils
from ui.app_theme import AppTheme
from .input_form import TaskInputForm
from .rows import ExamRow, TaskRow
from .widgets import DailyDonut


class TaskDayActions:
    def __init__(self, add_task, toggle_task, delete_task, edit_task):
        self.add_task = add_task
        self.toggle_task = toggle_task
        self.delete_task = delete_task
        self.edit_task = edit_task


class TaskDayColumn(QFrame):
    def __init__(
        self,
        parent,
        column,
        day_date,
        day_name,
        accent,
        tasks,
        actions,
    ):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.column = column
        self.day_date = day_date
        self.day_name = day_name
        self.accent = accent
        self.tasks = tasks
        self.actions = actions

        self.render()

    def render(self):
        is_today = (self.day_date == date.today())
        border_col = self.accent if is_today else AppTheme.BORDER_SOFT

        self.setStyleSheet(f"""
            QFrame#DayColCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {border_col};
                border-radius: 10px;
            }}
        """)
        self.setObjectName("DayColCard")

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(8, 10, 8, 10)
        outer_layout.setSpacing(8)

        # Header with Day Name, Date, Donut & Counter
        regular_tasks = [t for t in self.tasks if t.is_task]
        completed_count = sum(1 for t in regular_tasks if t.completed)
        tot_count = len(regular_tasks)

        header = QWidget()
        header.setStyleSheet("background: transparent;")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(6)

        left_box = QVBoxLayout()
        left_box.setSpacing(2)

        name_lbl = QLabel(self.day_name.upper())
        name_lbl.setFont(AppTheme.font(10, "bold"))
        name_lbl.setStyleSheet(f"color: {self.accent}; background: transparent;")
        left_box.addWidget(name_lbl)

        date_lbl = QLabel(self.day_date.strftime("%d/%m"))
        date_lbl.setFont(AppTheme.font(8))
        date_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        left_box.addWidget(date_lbl)

        cnt_lbl = QLabel(f"{completed_count}/{tot_count} fatte")
        cnt_lbl.setFont(AppTheme.font(7, "bold"))
        cnt_lbl.setStyleSheet(f"color: {AppTheme.TEXT_DIM}; background: transparent;")
        left_box.addWidget(cnt_lbl)

        h_layout.addLayout(left_box, stretch=1)

        donut = DailyDonut(header, size=52, bg=AppTheme.CARD)
        donut.draw(completed_count, tot_count)
        h_layout.addWidget(donut)

        outer_layout.addWidget(header)

        # Scroll area for tasks
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        tasks_widget = QWidget()
        tasks_widget.setStyleSheet("background: transparent;")
        t_layout = QVBoxLayout(tasks_widget)
        t_layout.setContentsMargins(0, 4, 0, 4)
        t_layout.setSpacing(6)
        t_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        if self.tasks:
            for row_idx, item in enumerate(self.tasks):
                if item.is_exam:
                    erow = ExamRow(tasks_widget, row_idx, item)
                    t_layout.addWidget(erow)
                else:
                    trow = TaskRow(tasks_widget, row_idx, item, self.accent, self.actions)
                    t_layout.addWidget(trow)
        else:
            empty = QLabel("Nessuna task")
            empty.setFont(AppTheme.font(8))
            empty.setStyleSheet(f"color: {AppTheme.TEXT_DIM}; background: transparent; padding: 18px 0px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            t_layout.addWidget(empty)

        scroll.setWidget(tasks_widget)
        outer_layout.addWidget(scroll, stretch=1)

        # Inline Input Form at bottom
        form = TaskInputForm(self, self.day_date, self.accent, self.actions.add_task)
        outer_layout.addWidget(form)

        if self.parent() and hasattr(self.parent(), "layout") and self.parent().layout():
            p_layout = self.parent().layout()
            if hasattr(p_layout, "addWidget"):
                p_layout.addWidget(self)
