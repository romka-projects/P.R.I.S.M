from PySide6.QtCore import QEvent, QObject, QRect, QSettings, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget

from task_tracker.window import TaskTrackerWindow
from ui.app_theme import AppTheme
from windows.calendar_window import CalendarWindow
from windows.statistics_window import StatisticsWindow
from windows.study_plan_window import StudyPlanWindow
from windows.task_plan_window import TaskPlanWindow


class _WindowStateFilter(QObject):
    """Saves window geometry/state automatically whenever the window closes."""

    def __init__(self, coordinator, window_key, parent=None):
        super().__init__(parent)
        self._coordinator = coordinator
        self._window_key = window_key

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Close:
            self._coordinator.save_window_state(self._window_key, watched)
        return super().eventFilter(watched, event)


class WindowCoordinator:
    SETTINGS_ORG = "PRISM"
    SETTINGS_APP = "PRISMStudyManager"

    def __init__(self, app, settings=None):
        self.app = app
        self.settings = settings or QSettings(self.SETTINGS_ORG, self.SETTINGS_APP)
        self._state_filters = {}
        self.exam_management_window = None
        self.task_tracker_window = None
        self.task_plan_window = None
        self.study_plan_window = None
        self.calendar_window = None
        self.statistics_window = None

    def attach_state_persistence(self, window_key, window):
        if window is None:
            return
        if window.property("_prism_state_key") == window_key and window_key in self._state_filters:
            return
        window.setProperty("_prism_state_key", window_key)
        state_filter = _WindowStateFilter(self, window_key, parent=window)
        self._state_filters[window_key] = (window, state_filter)
        window.installEventFilter(state_filter)

    def detach_state_persistence(self):
        for window, state_filter in list(self._state_filters.values()):
            if self.app.window_manager.window_exists(window) and self.app.window_manager.window_exists(state_filter):
                try:
                    window.removeEventFilter(state_filter)
                except RuntimeError:
                    pass
        self._state_filters.clear()

    def save_window_state(self, window_key, window, force=False):
        if window is None or not self.app.window_manager.window_exists(window):
            return False
        if not force and not window.isVisible():
            return False

        is_maximized = bool(window.isMaximized())
        normal_rect = window.normalGeometry()
        rect = normal_rect if (is_maximized and normal_rect.isValid()) else window.geometry()
        if rect.width() <= 0 or rect.height() <= 0:
            return False

        self.settings.beginGroup(f"windows/{window_key}")
        self.settings.setValue("x", int(rect.x()))
        self.settings.setValue("y", int(rect.y()))
        self.settings.setValue("width", int(rect.width()))
        self.settings.setValue("height", int(rect.height()))
        self.settings.setValue("maximized", is_maximized)
        self.settings.endGroup()
        self.settings.sync()
        return True

    def restore_window_state(self, window_key, window, screens=None):
        if window is None or not self.app.window_manager.window_exists(window):
            return False

        self.settings.beginGroup(f"windows/{window_key}")
        raw_x = self.settings.value("x")
        raw_y = self.settings.value("y")
        raw_w = self.settings.value("width")
        raw_h = self.settings.value("height")
        raw_max = self.settings.value("maximized", False)
        self.settings.endGroup()

        if None in (raw_x, raw_y, raw_w, raw_h):
            return False

        try:
            rect = QRect(int(raw_x), int(raw_y), int(raw_w), int(raw_h))
        except (TypeError, ValueError):
            return False

        if rect.width() <= 0 or rect.height() <= 0:
            return False

        safe_rect = self.ensure_rect_on_screen(rect, window=window, screens=screens)
        window.setGeometry(safe_rect)

        is_maximized = self._to_bool(raw_max)
        if is_maximized:
            window.setWindowState(window.windowState() | Qt.WindowState.WindowMaximized)
        else:
            window.setWindowState(window.windowState() & ~Qt.WindowState.WindowMaximized)
        return True

    @staticmethod
    def _to_bool(value):
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().lower() in ("1", "true", "yes")
        return bool(value)

    def ensure_rect_on_screen(self, rect: QRect, window=None, screens=None) -> QRect:
        screen_rects = list(screens) if screens is not None else self._available_screen_rects()
        if not screen_rects:
            return rect

        min_w = 0
        min_h = 0
        if window is not None:
            min_size = window.minimumSize()
            min_w = max(0, min_size.width())
            min_h = max(0, min_size.height())

        best_screen = None
        best_area = 0
        min_visible_w = min(80, rect.width())
        min_visible_h = min(40, rect.height())

        for avail in screen_rects:
            intersection = rect.intersected(avail)
            titlebar_reachable = avail.top() <= rect.top() <= avail.bottom() - 32
            if (
                titlebar_reachable
                and intersection.width() >= min_visible_w
                and intersection.height() >= min_visible_h
            ):
                area = intersection.width() * intersection.height()
                if area > best_area:
                    best_area = area
                    best_screen = avail

        if best_screen is not None:
            avail = best_screen
            width = min(max(rect.width(), min_w), avail.width())
            height = min(max(rect.height(), min_h), avail.height())
            x = max(avail.left(), min(rect.x(), avail.right() - width + 1))
            y = max(avail.top(), min(rect.y(), avail.bottom() - height + 1))
            return QRect(x, y, width, height)

        primary = screen_rects[0]
        width = min(max(rect.width(), min_w), primary.width())
        height = min(max(rect.height(), min_h), primary.height())
        x = primary.left() + max(0, (primary.width() - width) // 2)
        y = primary.top() + max(0, (primary.height() - height) // 2)
        return QRect(x, y, width, height)

    @staticmethod
    def _available_screen_rects():
        screens = QGuiApplication.screens()
        if screens:
            return [screen.availableGeometry() for screen in screens]
        primary = QGuiApplication.primaryScreen()
        if primary:
            return [primary.availableGeometry()]
        return [QRect(0, 0, 1920, 1080)]

    def save_all_window_states(self):
        self.save_window_state("main_window", self.app.root)
        tracked = (
            ("exam_management", self.exam_management_window),
            ("task_tracker", self.task_tracker_window),
            ("task_plan", self.task_plan_window),
            ("study_plan", self.study_plan_window),
            ("calendar", self.calendar_window),
            ("statistics", self.statistics_window),
        )
        for key, win in tracked:
            target = getattr(win, "window", win) if win is not None else None
            if target is not None:
                self.save_window_state(key, target)
        self.detach_state_persistence()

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
        self.attach_state_persistence("exam_management", self.exam_management_window)
        if self.restore_window_state("exam_management", self.exam_management_window):
            if self.exam_management_window.windowState() & Qt.WindowState.WindowMaximized:
                self.exam_management_window.showMaximized()
            else:
                self.exam_management_window.show()
        else:
            self.app.window_manager.open_full_size(self.exam_management_window)
        self.app.refresh.update_table()

    def open_new_exam(self):
        self.open_exam_management()
        input_section = self.app.exam_management_view.input_section
        if input_section is not None and getattr(input_section, "entry_name", None) is not None:
            input_section.entry_name.setFocus()

    def is_exam_management_open(self):
        return bool(
            self.exam_management_window
            and self.app.window_manager.window_exists(self.exam_management_window)
            and self.exam_management_window.isVisible()
        )

    def close_exam_management(self):
        if self.exam_management_window is not None:
            self.save_window_state("exam_management", self.exam_management_window)
            try:
                self.exam_management_window.close()
            except Exception:
                pass
        self.exam_management_window = None
        self.app.exam_management_view.close()

    def ensure_exam_management_input(self):
        self.open_exam_management()
        return self.app.exam_management_view.input_section is not None

    def _activate_or_open(self, attr_name, window_key, factory):
        existing = getattr(self, attr_name)
        target = getattr(existing, "window", existing) if existing is not None else None
        if target is not None and self.app.window_manager.window_exists(target) and target.isVisible():
            target.raise_()
            target.activateWindow()
            return existing

        instance = factory()
        win = getattr(instance, "window", instance)
        self.attach_state_persistence(window_key, win)
        if self.restore_window_state(window_key, win):
            if win.windowState() & Qt.WindowState.WindowMaximized:
                win.showMaximized()
        setattr(self, attr_name, instance)
        return instance

    def open_study_plan(self):
        return self._activate_or_open(
            "study_plan_window",
            "study_plan",
            lambda: StudyPlanWindow(self.app),
        )

    def open_task_tracker(self):
        if self.task_tracker_window and self.task_tracker_window.is_open():
            self.task_tracker_window.load_week()
            self.task_tracker_window.window.raise_()
            self.task_tracker_window.window.activateWindow()
            return self.task_tracker_window
        self.task_tracker_window = TaskTrackerWindow(self.app)
        self.attach_state_persistence("task_tracker", self.task_tracker_window.window)
        if self.restore_window_state("task_tracker", self.task_tracker_window.window):
            if self.task_tracker_window.window.windowState() & Qt.WindowState.WindowMaximized:
                self.task_tracker_window.window.showMaximized()
        return self.task_tracker_window

    def unregister_task_tracker(self, tracker):
        if self.task_tracker_window is tracker:
            self.save_window_state("task_tracker", tracker.window)
            self.task_tracker_window = None

    def open_task_plan(self):
        return self._activate_or_open(
            "task_plan_window",
            "task_plan",
            lambda: TaskPlanWindow(self.app),
        )

    def open_calendar(self):
        return self._activate_or_open(
            "calendar_window",
            "calendar",
            lambda: CalendarWindow(self.app),
        )

    def open_statistics(self):
        return self._activate_or_open(
            "statistics_window",
            "statistics",
            lambda: StatisticsWindow(self.app),
        )
