from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from task_tracker.window import TaskTrackerWindow
from ui.app_theme import AppTheme
from windows.study_plan_window import StudyPlanWindow
from windows.task_plan_window import TaskPlanWindow
from windows.calendar_window import CalendarWindow
from windows.statistics_window import StatisticsWindow


class WindowCoordinator:
    def __init__(self, app):
        self.app = app
        self.exam_management_window = None
        self.task_tracker_window = None
        self.task_plan_window = None

    def open_exam_management(self):
        if self.is_exam_management_open():
            self.app.refresh.update_table()
            self.exam_management_window.raise_()
            self.exam_management_window.activateWindow()
            return

        self.exam_management_window = QWidget(None, Qt.WindowType.Window)
        self.exam_management_window.setWindowTitle("Gestione Esami")
        self.exam_management_window.setMinimumSize(1180, 560)
        self.exam_management_window.closeEvent = lambda event: self.close_exam_management()
        AppTheme.apply_window(self.exam_management_window)

        self.app.exam_management_view.create(self.exam_management_window)
        self.app.window_manager.open_full_size(self.exam_management_window)
        self.app.refresh.update_table()

    def is_exam_management_open(self):
        return bool(
            self.exam_management_window
            and self.app.window_manager.window_exists(self.exam_management_window)
            and self.exam_management_window.isVisible()
        )

    def close_exam_management(self):
        if self.exam_management_window is not None:
            try:
                self.exam_management_window.close()
            except Exception:
                pass
        self.exam_management_window = None
        self.app.exam_management_view.close()

    def ensure_exam_management_input(self):
        self.open_exam_management()
        return self.app.exam_management_view.input_section is not None

    def open_study_plan(self):
        StudyPlanWindow(self.app)

    def open_task_tracker(self):
        if self.task_tracker_window and self.task_tracker_window.is_open():
            self.task_tracker_window.load_week()
            self.task_tracker_window.window.raise_()
            self.task_tracker_window.window.activateWindow()
            return
        self.task_tracker_window = TaskTrackerWindow(self.app)

    def unregister_task_tracker(self, tracker):
        if self.task_tracker_window is tracker:
            self.task_tracker_window = None

    def open_task_plan(self):
        if self.task_plan_window and self.app.window_manager.window_exists(
            self.task_plan_window.window
        ):
            self.task_plan_window.window.raise_()
            self.task_plan_window.window.activateWindow()
            return
        self.task_plan_window = TaskPlanWindow(self.app)

    def open_calendar(self):
        CalendarWindow(self.app)

    def open_statistics(self):
        StatisticsWindow(self.app)
