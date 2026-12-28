from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QCheckBox, QPushButton, QLineEdit, QWidget
)

from ui.app_theme import AppTheme
from ..core.config import RECURRENCE_LABELS


class TaskRow(QFrame):
    def __init__(self, parent, row_index, task, accent, actions):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.row_index = row_index
        self.task = task
        self.accent = accent
        self.actions = actions

        self.body_widget = None
        self.title_label = None

        self.render()

    def render(self):
        status_color = AppTheme.SUCCESS_TEXT if self.task.completed else self.accent

        self.setObjectName("TaskRowCard")
        self.setStyleSheet(
            AppTheme.card_stylesheet(
                "TaskRowCard",
                bg=AppTheme.CARD_ALT,
                border=AppTheme.BORDER_SOFT,
                hover_border=AppTheme.BORDER,
                radius=6,
            )
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 6, 0)
        layout.setSpacing(6)

        # Left status strip
        strip = QFrame()
        strip.setFixedWidth(4)
        strip.setStyleSheet(AppTheme.status_strip_stylesheet(status_color))
        layout.addWidget(strip)

        # Checkbox
        cb = QCheckBox()
        cb.setChecked(self.task.completed)
        cb.setCursor(Qt.CursorShape.PointingHandCursor)
        cb.stateChanged.connect(
            lambda state: self.actions.toggle_task(self.task.id, 1 if state == Qt.CheckState.Checked else 0)
        )
        layout.addWidget(cb)

        # Body widget
        self.body_widget = QWidget()
        self.body_widget.setStyleSheet("background: transparent;")
        b_layout = QVBoxLayout(self.body_widget)
        b_layout.setContentsMargins(0, 6, 0, 6)
        b_layout.setSpacing(4)

        # Title
        self.title_label = QLabel(self.task.title)
        f = AppTheme.font(9, "bold")
        if self.task.completed:
            f.setStrikeOut(True)
            self.title_label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        else:
            self.title_label.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent;")
        self.title_label.setFont(f)
        self.title_label.setWordWrap(True)
        b_layout.addWidget(self.title_label)

        # Badges
        badges = self.get_badges()
        if badges:
            badge_box = QWidget()
            badge_box.setStyleSheet("background: transparent;")
            badge_layout = QHBoxLayout(badge_box)
            badge_layout.setContentsMargins(0, 0, 0, 0)
            badge_layout.setSpacing(4)
            for text, color in badges:
                b_lbl = QLabel(text)
                b_lbl.setFont(AppTheme.font(7, "bold"))
                b_lbl.setStyleSheet(AppTheme.badge_stylesheet(color))
                badge_layout.addWidget(b_lbl)
            badge_layout.addStretch()
            b_layout.addWidget(badge_box)

        layout.addWidget(self.body_widget, stretch=1)

        # Actions buttons (Edit, Delete)
        edit_btn = QPushButton("✎")
        edit_btn.setFixedSize(22, 22)
        edit_btn.setFont(AppTheme.font(8, "bold"))
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setStyleSheet(AppTheme.icon_button_stylesheet(AppTheme.INFO))
        edit_btn.clicked.connect(self.start_edit)
        layout.addWidget(edit_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(22, 22)
        del_btn.setFont(AppTheme.font(8, "bold"))
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet(
            AppTheme.icon_button_stylesheet(
                AppTheme.TEXT_DIM,
                hover_color=AppTheme.WARNING,
            )
        )
        del_btn.clicked.connect(lambda: self.actions.delete_task(self.task.id))
        layout.addWidget(del_btn)

    def get_badges(self):
        badges = []
        if self.task.subject:
            badges.append((self.task.subject, self.accent))
        if self.task.is_recurring:
            badges.append((RECURRENCE_LABELS.get(self.task.recurrence, "Ricorrente"), AppTheme.INFO))
        return badges

    def start_edit(self):
        while self.body_widget.layout().count():
            item = self.body_widget.layout().takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        e_title = QLineEdit(self.task.title)
        e_title.setFont(AppTheme.font(8))
        self.body_widget.layout().addWidget(e_title)

        e_subj = QLineEdit(self.task.subject)
        e_subj.setFont(AppTheme.font(8))
        self.body_widget.layout().addWidget(e_subj)

        e_date = QLineEdit(self.task.due_date)
        e_date.setFont(AppTheme.font(8))
        self.body_widget.layout().addWidget(e_date)

        def save():
            self.actions.edit_task(
                self.task.id,
                e_title.text().strip(),
                e_subj.text().strip(),
                e_date.text().strip(),
            )

        e_title.returnPressed.connect(save)
        e_subj.returnPressed.connect(save)
        e_date.returnPressed.connect(save)

        save_btn = QPushButton("Salva")
        save_btn.setFont(AppTheme.font(8, "bold"))
        save_btn.setStyleSheet(
            AppTheme.button_stylesheet(
                bg=AppTheme.SUCCESS,
                radius=4,
                padding="3px 8px",
            )
        )
        save_btn.clicked.connect(save)
        self.body_widget.layout().addWidget(save_btn)
        e_title.setFocus()


class ExamRow(QFrame):
    def __init__(self, parent, row_index, task):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.row_index = row_index
        self.task = task
        self.render()

    def render(self):
        self.setObjectName("ExamRowCard")
        self.setStyleSheet(
            AppTheme.card_stylesheet(
                "ExamRowCard",
                bg=AppTheme.CARD_ALT,
                border=AppTheme.BORDER_SOFT,
                radius=6,
            )
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(6)

        strip = QFrame()
        strip.setFixedWidth(4)
        strip.setStyleSheet(AppTheme.status_strip_stylesheet(AppTheme.WARNING))
        layout.addWidget(strip)

        badge = QLabel("E")
        badge.setFont(AppTheme.font(8, "bold"))
        badge.setStyleSheet(AppTheme.badge_stylesheet(AppTheme.WARNING, padding="1px 5px"))
        layout.addWidget(badge)

        title = QLabel(self.task.title)
        title.setFont(AppTheme.font(9, "bold"))
        title.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent; padding: 6px 0px;")
        title.setWordWrap(True)
        layout.addWidget(title, stretch=1)
