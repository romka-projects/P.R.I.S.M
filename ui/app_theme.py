from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import QWidget


class AppTheme:
    FONT_FAMILY = "Segoe UI"

    BACKGROUND = "#0d1117"
    CARD = "#161b22"
    CARD_ALT = "#21262d"
    PANEL = "#161b22"
    PANEL_ALT = "#21262d"
    HEADER = "#1f242c"
    HOVER = "#30363d"
    BORDER = "#30363d"
    BORDER_SOFT = "#21262d"
    FOCUS = "#6366f1"

    TEXT = "#f0f6fc"
    TEXT_MUTED = "#8b949e"
    TEXT_DIM = "#6e7681"
    TEXT_ON_DARK = "#ffffff"

    PRIMARY = "#6366f1"
    SUCCESS = "#238636"
    SUCCESS_TEXT = "#3fb950"
    WARNING = "#d29922"
    INFO = "#388bfd"
    DANGER = "#da3633"
    PLANNED = "#e3b341"
    EXTRA = "#db61a2"

    YEAR_1 = "#388bfd"
    YEAR_2 = "#a371f7"
    YEAR_3 = "#2ea043"

    DEADLINE_INVALID = ("#21262d", "#8b949e")
    DEADLINE_PAST = ("#490202", "#ff7b72")
    DEADLINE_URGENT = ("#3e1f00", "#ffa657")
    DEADLINE_SOON = ("#3b2300", "#d29922")
    DEADLINE_MONTH = ("#04260f", "#3fb950")
    DEADLINE_FUTURE = ("#051d4d", "#58a6ff")

    @classmethod
    def colors(cls):
        return {
            "background": cls.BACKGROUND,
            "card": cls.CARD,
            "text_light": cls.TEXT,
        }

    @classmethod
    def font(cls, size, weight=None):
        f = QFont(cls.FONT_FAMILY, size)
        if weight in ("bold", QFont.Weight.Bold, 700):
            f.setWeight(QFont.Weight.Bold)
        elif weight in ("semibold", 600):
            f.setWeight(QFont.Weight.DemiBold)
        return f

    @classmethod
    def apply_window(cls, window: QWidget):
        window.setStyleSheet(cls.stylesheet())

    @classmethod
    def deadline_color(cls, days):
        if days is None:
            return cls.DEADLINE_INVALID
        if days < 0:
            return cls.DEADLINE_PAST
        if days <= 3:
            return cls.DEADLINE_URGENT
        if days <= 7:
            return cls.DEADLINE_SOON
        if days <= 30:
            return cls.DEADLINE_MONTH
        return cls.DEADLINE_FUTURE

    @classmethod
    def stylesheet(cls):
        return f"""
        QMainWindow, QDialog {{
            background-color: {cls.BACKGROUND};
        }}

        QWidget {{
            color: {cls.TEXT};
            font-family: "{cls.FONT_FAMILY}", -apple-system, BlinkMacSystemFont, "Inter", sans-serif;
            font-size: 13px;
            selection-background-color: {cls.PRIMARY};
            selection-color: {cls.TEXT_ON_DARK};
        }}

        QLabel {{
            background: transparent;
            color: {cls.TEXT};
        }}

        /* Scroll Area & Scrollbars */
        QScrollArea {{
            background-color: transparent;
            border: none;
        }}
        QScrollArea > QWidget > QWidget {{
            background-color: transparent;
        }}

        QScrollBar:vertical {{
            background-color: transparent;
            width: 8px;
            margin: 0px;
        }}
        QScrollBar::handle:vertical {{
            background-color: {cls.BORDER};
            min-height: 24px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical:hover {{
            background-color: {cls.HOVER};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
            background: none;
        }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
            background: none;
        }}

        QScrollBar:horizontal {{
            background-color: transparent;
            height: 8px;
            margin: 0px;
        }}
        QScrollBar::handle:horizontal {{
            background-color: {cls.BORDER};
            min-width: 24px;
            border-radius: 4px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background-color: {cls.HOVER};
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0px;
            background: none;
        }}
        QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
            background: none;
        }}

        /* Buttons */
        QPushButton {{
            background-color: {cls.HEADER};
            color: {cls.TEXT_ON_DARK};
            border: 1px solid {cls.BORDER};
            border-radius: 6px;
            padding: 6px 14px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {cls.HOVER};
            border-color: {cls.BORDER};
        }}
        QPushButton:pressed {{
            background-color: {cls.CARD_ALT};
        }}
        QPushButton:disabled {{
            background-color: {cls.CARD};
            color: {cls.TEXT_DIM};
            border-color: {cls.BORDER_SOFT};
        }}

        /* Text Input */
        QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox {{
            background-color: {cls.BACKGROUND};
            color: {cls.TEXT};
            border: 1px solid {cls.BORDER};
            border-radius: 6px;
            padding: 6px 10px;
        }}
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{
            border: 1px solid {cls.PRIMARY};
            background-color: {cls.CARD};
        }}

        /* ComboBox */
        QComboBox {{
            background-color: {cls.BACKGROUND};
            color: {cls.TEXT};
            border: 1px solid {cls.BORDER};
            border-radius: 6px;
            padding: 5px 12px;
            min-height: 22px;
        }}
        QComboBox:hover {{
            border-color: {cls.HOVER};
        }}
        QComboBox:focus {{
            border-color: {cls.PRIMARY};
        }}
        QComboBox::drop-down {{
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 24px;
            border-left: none;
        }}
        QComboBox::down-arrow {{
            image: none;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 5px solid {cls.TEXT_MUTED};
            margin-right: 8px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {cls.CARD};
            color: {cls.TEXT};
            border: 1px solid {cls.BORDER};
            border-radius: 6px;
            selection-background-color: {cls.HOVER};
            selection-color: {cls.TEXT_ON_DARK};
            padding: 4px;
            outline: none;
        }}

        /* Checkbox */
        QCheckBox {{
            background: transparent;
            color: {cls.TEXT};
            spacing: 8px;
        }}
        QCheckBox::indicator {{
            width: 18px;
            height: 18px;
            border-radius: 4px;
            border: 1px solid {cls.BORDER};
            background-color: {cls.BACKGROUND};
        }}
        QCheckBox::indicator:hover {{
            border-color: {cls.PRIMARY};
        }}
        QCheckBox::indicator:checked {{
            background-color: {cls.PRIMARY};
            border-color: {cls.PRIMARY};
        }}

        /* Menu */
        QMenu {{
            background-color: {cls.CARD};
            color: {cls.TEXT};
            border: 1px solid {cls.BORDER};
            border-radius: 8px;
            padding: 6px;
        }}
        QMenu::item {{
            padding: 7px 22px 7px 12px;
            border-radius: 4px;
        }}
        QMenu::item:selected {{
            background-color: {cls.HOVER};
            color: {cls.TEXT_ON_DARK};
        }}
        QMenu::separator {{
            height: 1px;
            background-color: {cls.BORDER};
            margin: 4px 6px;
        }}

        /* Tooltip */
        QToolTip {{
            background-color: {cls.CARD_ALT};
            color: {cls.TEXT};
            border: 1px solid {cls.BORDER};
            border-radius: 4px;
            padding: 4px 8px;
            font-size: 11px;
        }}

        /* Message Box */
        QMessageBox {{
            background-color: {cls.CARD};
        }}
        QMessageBox QLabel {{
            color: {cls.TEXT};
            background-color: transparent;
        }}
        """
