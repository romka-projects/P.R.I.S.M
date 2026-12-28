from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

from ui.app_theme import AppTheme


class ClickableCell(QFrame):
    def __init__(
        self,
        text,
        bg=None,
        fg=None,
        is_pill=False,
        on_click=None,
        on_right_click=None,
        on_double_click=None,
        base_bg=None,
    ):
        super().__init__()
        self.on_click = on_click
        self.on_right_click = on_right_click
        self.on_double_click = on_double_click
        self.base_bg = base_bg or "transparent"
        self.is_selected = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label = QLabel(text)
        self.label.setFont(AppTheme.font(9, "bold" if is_pill else None))
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        if is_pill and bg:
            self.label.setStyleSheet(
                AppTheme.badge_stylesheet(
                    bg=bg,
                    fg=fg or AppTheme.TEXT,
                    radius=5,
                    padding="3px 8px",
                )
            )
        else:
            self.label.setStyleSheet(f"color: {fg or AppTheme.TEXT}; background: transparent;")

        layout.addWidget(self.label)
        self.update_style()

    def update_style(self):
        if self.is_selected:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {AppTheme.CELL_SELECTED};
                    border: 2px solid {AppTheme.PRIMARY};
                    border-radius: 5px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {self.base_bg};
                    border: 1px solid transparent;
                    border-radius: 4px;
                }}
                QFrame:hover {{
                    background-color: {AppTheme.CELL_HOVER};
                    border: 1px solid {AppTheme.BORDER};
                }}
            """)

    def set_selected(self, selected: bool):
        self.is_selected = selected
        self.update_style()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.on_click:
            self.on_click()
        elif event.button() == Qt.MouseButton.RightButton and self.on_right_click:
            self.on_right_click(event)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.on_double_click:
            self.on_double_click()
        super().mouseDoubleClickEvent(event)
