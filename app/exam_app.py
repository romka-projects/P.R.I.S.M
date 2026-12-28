import sys
import logging
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMainWindow

from app.exam_controller import ExamController
from app.refresh_coordinator import RefreshCoordinator
from app.study_plan_controller import StudyPlanController
from app.window_coordinator import WindowCoordinator
from core.database_manager import DatabaseManager
from core.logging_config import configure_logging
from core.exam_service import ExamService
from core.progress_service import ProgressService
from ui.app_menus import AppMenus
from ui.app_theme import AppTheme
from ui.exam_management_view import ExamManagementView
from ui.home_screen import HomeScreen
from ui.window_utils import WindowManager


class ExamApp:
    DEFAULT_PLAN_NAME = "Triennale"

    def __init__(self):
        self.logger = configure_logging()
        self.qt_app = QApplication.instance() or QApplication(sys.argv)
        self.qt_app.setStyle("Fusion")
        AppTheme.apply_window(self.qt_app)

        self.root = QMainWindow()
        self.colors = AppTheme.colors()
        self.db = DatabaseManager()
        self.window_manager = WindowManager(self.root)
        self.exam_service = ExamService(self.db)
        self.progress_service = ProgressService(self.db, self.DEFAULT_PLAN_NAME)

        self.home_screen = HomeScreen(self)
        self.exam_management_view = ExamManagementView(self)
        self.refresh = RefreshCoordinator(self)
        self.exam_controller = ExamController(self)
        self.study_plan_controller = StudyPlanController(self)
        self.windows = WindowCoordinator(self)
        self.menus = AppMenus(
            self.root,
            self.exam_controller,
            self.study_plan_controller,
        )

        self.configure_home_window()
        self.home_screen.create()
        self.refresh.refresh_progress()
        self.root.closeEvent = lambda event: self.on_closing()

    def configure_home_window(self):
        self.root.setWindowTitle("Gestore Esami")
        self.root.resize(1040, 760)
        self.root.setMinimumSize(920, 660)
        AppTheme.apply_window(self.root)
        self.window_manager.center_window(self.root, 1040, 760)

    def run(self):
        self.root.show()
        if QApplication.instance():
            self.qt_app.exec()

    def on_closing(self):
        self.windows.close_exam_management()
        self.db.close()
        logging.shutdown()
