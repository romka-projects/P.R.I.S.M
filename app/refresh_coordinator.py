from pathlib import Path
from PySide6.QtCore import QTimer


class RefreshCoordinator:
    def __init__(self, app):
        self.app = app
        db_file = Path(self.app.db.db_path)
        self._last_db_mtime = db_file.stat().st_mtime if db_file.exists() else 0
        self._sync_timer = QTimer(self.app.root)
        self._sync_timer.setInterval(1500)
        self._sync_timer.timeout.connect(self.check_external_updates)
        self._sync_timer.start()

    def check_external_updates(self):
        db_file = Path(self.app.db.db_path)
        if not db_file.exists():
            return
        try:
            mtime = db_file.stat().st_mtime
            if mtime != self._last_db_mtime:
                self._last_db_mtime = mtime
                self.update_table()
        except Exception:
            pass

    def update_table(self):
        db_file = Path(self.app.db.db_path)
        if db_file.exists():
            self._last_db_mtime = db_file.stat().st_mtime
        self.app.exam_management_view.refresh()
        self.refresh_progress()
        self.refresh_task_tracker()

    def refresh_progress(self):
        snapshot = self.app.progress_service.get_snapshot()
        progress_section = self.app.exam_management_view.progress_section
        if progress_section:
            try:
                progress_section.update(snapshot)
            except Exception:
                self.app.exam_management_view.progress_section = None
        self.app.home_screen.refresh(snapshot)

    def refresh_task_tracker(self):
        task_tracker = self.app.windows.task_tracker_window
        if task_tracker and task_tracker.is_open():
            task_tracker.load_week()
        else:
            self.app.windows.task_tracker_window = None
