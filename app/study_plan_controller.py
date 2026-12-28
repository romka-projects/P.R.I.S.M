import sqlite3
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QMessageBox

from task_tracker.core.study_plan import StudyPlanGenerator
from ui.app_theme import AppTheme


class StudyPlanController:
    def __init__(self, app):
        self.app = app
        self.selected_subject = ""
        self.selected_button = None
        self.selected_window = None

    def generate_tasks(self, config=None):
        created, skipped = StudyPlanGenerator(self.app.db).generate(config)
        self.app.refresh.refresh_progress()
        self.app.refresh.refresh_task_tracker()
        if created:
            QMessageBox.information(
                None,
                "Piano Studio Creato",
                f"Create {created} task di studio. Gia presenti: {skipped}.",
            )
        else:
            QMessageBox.information(
                None,
                "Piano Studio",
                "Non ci sono nuove task da creare per gli esami futuri.",
            )

    def show_menu(self, event, subject, button, window):
        self.selected_subject = subject
        self.selected_button = button
        self.selected_window = window
        pos = QCursor.pos()
        x = getattr(event, "x_root", pos.x())
        y = getattr(event, "y_root", pos.y())
        self.app.menus.study_menu.post(x, y)

    def add_selected_to_input(self):
        if not self.require_selection():
            return
        if not self.app.windows.ensure_exam_management_input():
            return
        self.app.exam_management_view.input_section.insert_name_at_start(
            self.selected_subject
        )
        if self.selected_window:
            self.selected_window.close()

    def insert_in_input(self, subject, window):
        if not self.app.windows.ensure_exam_management_input():
            return
        self.app.exam_management_view.input_section.set_name(subject)
        window.close()

    def mark_selected_done(self):
        if not self.require_selection():
            return
        try:
            self.app.exam_service.mark_done_by_subject(self.selected_subject)
            self.app.refresh.update_table()
            self.update_selected_button()
        except sqlite3.Error as error:
            QMessageBox.critical(None, "Errore", f"Errore DB: {error}")

    def add_selected_to_forecast(self):
        if not self.require_selection():
            return
        self.app.exam_service.add_to_forecast(self.selected_subject)
        self.app.refresh.refresh_progress()

    def remove_selected_from_forecast(self):
        if not self.require_selection():
            return
        self.app.exam_service.remove_from_forecast(self.selected_subject)
        self.app.refresh.refresh_progress()

    def clear_all_forecast(self):
        self.app.exam_controller.clear_all_forecast()

    def require_selection(self):
        if self.selected_subject:
            return True
        QMessageBox.warning(
            None,
            "Nessuna Selezione",
            "Seleziona una materia dal piano studi.",
        )
        return False

    def update_selected_button(self):
        if not self.selected_button:
            return
        self.selected_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.SUCCESS};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 4px;
                padding: 4px 8px;
                text-align: left;
                font-weight: 500;
            }}
        """)
