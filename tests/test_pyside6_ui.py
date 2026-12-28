import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import QRect, QSettings, Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QApplication, QWidget

from app.exam_app import ExamApp
from app.window_coordinator import WindowCoordinator
from windows.calendar_window import CalendarWindow
from windows.statistics_window import StatisticsWindow
from windows.study_plan_window import StudyPlanWindow
from windows.task_plan_window import TaskPlanWindow
from task_tracker.window import TaskTrackerWindow


class PySide6UITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt_app = QApplication.instance() or QApplication([])

    def setUp(self):
        self._settings_dir = tempfile.TemporaryDirectory()
        self.app = ExamApp()
        ini_path = Path(self._settings_dir.name) / "prism_test_settings.ini"
        self.app.windows.settings = QSettings(str(ini_path), QSettings.Format.IniFormat)

    def tearDown(self):
        self.app.on_closing()
        self._settings_dir.cleanup()

    def test_exam_app_initialization(self):
        self.assertIsNotNone(self.app.root)
        self.assertEqual(self.app.root.windowTitle(), "Gestore Esami")
        self.assertIsNotNone(self.app.home_screen)
        self.assertIn("exams", self.app.home_screen.charts)
        self.assertIn("tasks", self.app.home_screen.charts)
        self.assertIn("cfu", self.app.home_screen.charts)

    def test_exam_management_view(self):
        self.app.windows.open_exam_management()
        self.assertTrue(self.app.windows.is_exam_management_open())
        self.assertIsNotNone(self.app.exam_management_view.exam_table)
        self.assertIsNotNone(self.app.exam_management_view.input_section)
        self.assertIsNotNone(self.app.exam_management_view.input_section.btn_clear_forecast)
        self.assertEqual(
            self.app.exam_management_view.input_section.btn_clear_forecast.text(),
            "Rimuovi Previsioni",
        )
        self.assertGreater(len(self.app.exam_management_view.exam_table.widgets), 0)
        self.app.windows.close_exam_management()
        self.assertFalse(self.app.windows.is_exam_management_open())

    def test_exam_controller_clear_all_forecast(self):
        self.app.db.exams.add_forecast("MateriaTestForecast")
        self.assertGreater(self.app.db.exams.count_forecast(), 0)
        self.app.exam_controller.clear_all_forecast(confirm=False)
        self.assertEqual(self.app.db.exams.count_forecast(), 0)
        self.assertEqual(self.app.db.exams.count_all_forecast_records(), 0)

    @patch("app.exam_controller._ask_yes_no", return_value=True)
    def test_click_clear_forecast_button_clears_forecast_when_confirmed(self, mock_ask):
        self.app.db.exams.add_forecast("MateriaTestForecast")
        self.app.windows.open_exam_management()
        btn = self.app.exam_management_view.input_section.btn_clear_forecast
        self.assertIsNotNone(btn)
        self.assertGreater(self.app.db.exams.count_forecast(), 0)

        btn.click()
        mock_ask.assert_called_once()
        self.assertEqual(self.app.db.exams.count_forecast(), 0)
        self.app.windows.close_exam_management()

    @patch("app.exam_controller._ask_yes_no", return_value=False)
    def test_click_clear_forecast_button_preserves_forecast_when_cancelled(self, mock_ask):
        self.app.db.exams.add_forecast("MateriaTestForecast")
        self.app.windows.open_exam_management()
        btn = self.app.exam_management_view.input_section.btn_clear_forecast
        self.assertIsNotNone(btn)
        initial_count = self.app.db.exams.count_forecast()
        self.assertGreater(initial_count, 0)

        btn.click()
        mock_ask.assert_called_once()
        self.assertEqual(self.app.db.exams.count_forecast(), initial_count)
        self.app.windows.close_exam_management()
        self.app.db.exams.clear_all_forecast()

    def test_select_single_date_highlights_cell_and_populates_inputs(self):
        subject = "MateriaPerSelezione"
        self.app.exam_service.add(subject, "15-10-2028")
        try:
            self.app.windows.open_exam_management()
            table = self.app.exam_management_view.exam_table
            input_sec = self.app.exam_management_view.input_section

            # Find the exam id for the added exam
            exam_record = next(e for e in self.app.db.exams.get_pending() if e.subject == subject)
            self.assertIn(exam_record.id, table.date_cell_pairs)

            d_cell, days_cell = table.date_cell_pairs[exam_record.id]
            self.assertFalse(d_cell.is_selected)

            # Click the date cell
            d_cell.on_click()

            self.assertTrue(d_cell.is_selected)
            self.assertTrue(days_cell.is_selected)
            self.assertEqual(input_sec.entry_name.text(), subject)
            self.assertEqual(input_sec.entry_date.text(), "15-10-2028")
            self.assertIn(subject, input_sec.status_label.text())

            self.app.windows.close_exam_management()
        finally:
            self.app.db.cursor.execute("DELETE FROM esami WHERE nome = ?", (subject,))
            self.app.db.cursor.execute("DELETE FROM esami_previsione WHERE nome = ?", (subject,))
            self.app.db.conn.commit()

    def test_modify_selected_date_updates_database_and_table(self):
        subject = "MateriaPerModifica"
        self.app.exam_service.add(subject, "10-10-2028")
        try:
            self.app.windows.open_exam_management()
            table = self.app.exam_management_view.exam_table
            input_sec = self.app.exam_management_view.input_section

            exam_record = next(e for e in self.app.db.exams.get_pending() if e.subject == subject)
            d_cell, _ = table.date_cell_pairs[exam_record.id]
            d_cell.on_click()

            # Modify the date text and save
            input_sec.entry_date.setText("20-10-2028")
            input_sec.btn_save.click()

            # Verify in DB
            updated_record = next(e for e in self.app.db.exams.get_pending() if e.subject == subject)
            self.assertEqual(updated_record.date_text, "20-10-2028")

            # Verify table has updated cell and remains selected
            self.assertIn(exam_record.id, table.date_cell_pairs)
            new_d_cell, _ = table.date_cell_pairs[exam_record.id]
            self.assertEqual(new_d_cell.label.text(), "20-10-2028")
            self.assertTrue(new_d_cell.is_selected)

            self.app.windows.close_exam_management()
        finally:
            self.app.db.cursor.execute("DELETE FROM esami WHERE nome = ?", (subject,))
            self.app.db.cursor.execute("DELETE FROM esami_previsione WHERE nome = ?", (subject,))
            self.app.db.conn.commit()

    @patch("app.exam_controller._ask_yes_no", return_value=True)
    def test_delete_selected_date_button_removes_single_date(self, mock_ask):
        subject = "MateriaPerCancellazione"
        self.app.exam_service.add(subject, "05-11-2028")
        self.app.exam_service.add(subject, "15-11-2028")
        try:
            self.app.windows.open_exam_management()
            table = self.app.exam_management_view.exam_table
            input_sec = self.app.exam_management_view.input_section

            records = [e for e in self.app.db.exams.get_pending() if e.subject == subject]
            self.assertEqual(len(records), 2)
            first_record = records[0]

            # Select first date
            d_cell, _ = table.date_cell_pairs[first_record.id]
            d_cell.on_click()

            # Click delete date button
            input_sec.btn_delete_date.click()
            mock_ask.assert_called_once()

            # Verify only first date was removed, second date remains
            remaining = [e for e in self.app.db.exams.get_pending() if e.subject == subject]
            self.assertEqual(len(remaining), 1)
            self.assertNotEqual(remaining[0].id, first_record.id)

            self.app.windows.close_exam_management()
        finally:
            self.app.db.cursor.execute("DELETE FROM esami WHERE nome = ?", (subject,))
            self.app.db.cursor.execute("DELETE FROM esami_previsione WHERE nome = ?", (subject,))
            self.app.db.conn.commit()

    def test_study_plan_window(self):
        study_win = StudyPlanWindow(self.app)
        self.assertTrue(study_win.isVisible() or os.environ.get("QT_QPA_PLATFORM") == "offscreen")
        self.assertIsNotNone(study_win.container_layout)
        study_win.close()

    def test_calendar_window(self):
        cal_win = CalendarWindow(self.app)
        self.assertIsNotNone(cal_win.grid_layout)
        cal_win.next_month()
        cal_win.previous_month()
        cal_win.close()

    def test_statistics_window(self):
        stat_win = StatisticsWindow(self.app)
        self.assertIsNotNone(stat_win)
        stat_win.close()

    def test_task_plan_window(self):
        plan_win = TaskPlanWindow(self.app)
        self.assertIsNotNone(plan_win.preview)
        plan_win.close()

    def test_task_tracker_window(self):
        tracker_win = TaskTrackerWindow(self.app)
        self.assertTrue(tracker_win.is_open() or os.environ.get("QT_QPA_PLATFORM") == "offscreen")
        self.assertIsNotNone(tracker_win.dashboard)
        self.assertIsNotNone(tracker_win.filter_bar)
        tracker_win.show_next_week()
        tracker_win.show_current_week()
        tracker_win.close()

    def test_window_state_persistence_saves_and_restores_geometry_and_state(self):
        ini_path = Path(self._settings_dir.name) / "window_state.ini"
        settings = QSettings(str(ini_path), QSettings.Format.IniFormat)
        coordinator = WindowCoordinator(self.app, settings=settings)
        screens = [QRect(0, 0, 1920, 1080)]

        source_win = QWidget()
        source_win.setGeometry(140, 110, 980, 680)
        self.assertTrue(coordinator.save_window_state("calendar", source_win, force=True))
        source_win.close()

        restored_win = QWidget()
        self.assertTrue(
            coordinator.restore_window_state("calendar", restored_win, screens=screens)
        )
        self.assertEqual(restored_win.geometry(), QRect(140, 110, 980, 680))
        self.assertFalse(bool(restored_win.windowState() & Qt.WindowState.WindowMaximized))
        restored_win.close()

        # Verify maximized state flag persistence
        max_win = QWidget()
        max_win.setGeometry(100, 80, 900, 600)
        max_win.setWindowState(Qt.WindowState.WindowMaximized)
        self.assertTrue(coordinator.save_window_state("statistics", max_win, force=True))
        max_win.close()

        restored_max = QWidget()
        self.assertTrue(
            coordinator.restore_window_state("statistics", restored_max, screens=screens)
        )
        self.assertTrue(bool(restored_max.windowState() & Qt.WindowState.WindowMaximized))
        restored_max.close()

    def test_window_state_persistence_brings_offscreen_window_back_into_view(self):
        ini_path = Path(self._settings_dir.name) / "offscreen_state.ini"
        settings = QSettings(str(ini_path), QSettings.Format.IniFormat)
        coordinator = WindowCoordinator(self.app, settings=settings)

        # Simulate a window previously placed on a disconnected second monitor
        settings.beginGroup("windows/study_plan")
        settings.setValue("x", 3600)
        settings.setValue("y", 2100)
        settings.setValue("width", 1100)
        settings.setValue("height", 700)
        settings.setValue("maximized", False)
        settings.endGroup()
        settings.sync()

        available_screen = QRect(0, 0, 1366, 768)
        win = QWidget()
        self.assertTrue(
            coordinator.restore_window_state(
                "study_plan",
                win,
                screens=[available_screen],
            )
        )
        restored = win.geometry()
        self.assertTrue(available_screen.contains(restored))
        win.close()

    def test_menu_bar_and_shortcuts_are_registered(self):
        self.assertIsNotNone(self.app.menus.menu_bar)
        expected_shortcuts = {
            "backup": "Ctrl+B",
            "export_db": "Ctrl+E",
            "import_db": "Ctrl+I",
            "refresh": "F5",
            "new_exam": "Ctrl+N",
            "task_tracker": "Ctrl+T",
            "study_plan": "Ctrl+P",
            "task_plan": "Ctrl+Shift+P",
            "calendar": "Ctrl+K",
            "statistics": "Ctrl+Shift+S",
        }
        for key, shortcut in expected_shortcuts.items():
            self.assertIn(key, self.app.menus.actions)
            action = self.app.menus.actions[key]
            self.assertEqual(action.shortcut(), QKeySequence(shortcut))


if __name__ == "__main__":
    unittest.main()
