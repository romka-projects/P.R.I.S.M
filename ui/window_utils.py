from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget


class WindowManager:
    SWP_NOZORDER = 0x0004

    def __init__(self, root=None):
        self.root = root

    def center_window(self, window: QWidget, width: int, height: int):
        window.resize(width, height)
        screen = window.screen() or QGuiApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            x = max(geom.x(), geom.x() + (geom.width() - width) // 2)
            y = max(geom.y(), geom.y() + (geom.height() - height) // 3)
            window.move(x, y)

    def open_full_size(self, window: QWidget):
        screen = window.screen() or QGuiApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            safe_w = max(1180, geom.width() - 40)
            safe_h = max(600, geom.height() - 60)
            x = geom.x() + (geom.width() - safe_w) // 2
            y = geom.y() + (geom.height() - safe_h) // 2
            window.setGeometry(x, y, safe_w, safe_h)
            window.show()
        else:
            window.showMaximized()

    def window_exists(self, window):
        if window is None:
            return False
        try:
            import shiboken6
            return shiboken6.isValid(window)
        except Exception:
            try:
                _ = window.objectName()
                return True
            except RuntimeError:
                return False

    def get_screen_work_area(self):
        screen = QGuiApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            return geom.x(), geom.y(), geom.width(), geom.height()
        return 0, 0, 1920, 1080
