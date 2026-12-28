from datetime import date
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QScrollArea, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QFrame
)

from ui.app_theme import AppTheme


class TaskPlanPreview:
    """Owns the exam-selection preview widgets and their local state."""

    def __init__(self, parent, on_selection_changed):
        self.parent = parent
        self.on_selection_changed = on_selection_changed
        self.exams = []
        self.exam_checkboxes = {}

        layout = QVBoxLayout(parent)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # Header Title
        title_lbl = QLabel("Anteprima & Selezione Esami")
        title_lbl.setFont(AppTheme.font(11, "bold"))
        title_lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        layout.addWidget(title_lbl)

        # Scroll Area for exams
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.body = QWidget()
        self.body.setStyleSheet("background: transparent;")
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(6)
        self.body_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.body)
        layout.addWidget(self.scroll, stretch=1)

        # Summary Label
        self.label = QLabel("0/0 esami selezionati | 0 step attivi")
        self.label.setFont(AppTheme.font(9, "bold"))
        self.label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        layout.addWidget(self.label)

    def selected_ids(self):
        return [
            exam_id
            for exam_id, cb in self.exam_checkboxes.items()
            if cb.isChecked()
        ]

    def render(self, exams, initial_selection=None):
        previous_selection = set(self.selected_ids())
        preserve_selection = bool(self.exam_checkboxes)
        self.exams = list(exams)
        self.exam_checkboxes = {}

        while self.body_layout.count():
            item = self.body_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        if not self.exams:
            empty = QLabel("Nessun esame futuro trovato per i filtri attivi.")
            empty.setFont(AppTheme.font(9))
            empty.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent; padding: 16px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.body_layout.addWidget(empty)
            return

        for exam in self.exams:
            selected = exam.id in previous_selection if preserve_selection else (
                True if initial_selection is None else exam.id in initial_selection
            )
            self._create_exam_row(exam, selected)

    def update_label(self, steps_count):
        self.label.setText(
            f"{len(self.selected_ids())}/{len(self.exams)} esami selezionati"
            f"  |  {steps_count} step attivi"
        )

    def _create_exam_row(self, exam, selected):
        days = exam.days_from(date.today())

        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {AppTheme.CARD_ALT};
                border: 1px solid {AppTheme.BORDER_SOFT};
                border-radius: 6px;
            }}
            QFrame:hover {{
                border-color: {AppTheme.BORDER};
            }}
        """)
        c_layout = QHBoxLayout(card)
        c_layout.setContentsMargins(0, 0, 10, 0)
        c_layout.setSpacing(8)

        status_strip = QFrame()
        status_strip.setFixedWidth(4)
        status_strip.setStyleSheet(f"""
            background-color: {self._status_color(days)};
            border-top-left-radius: 5px;
            border-bottom-left-radius: 5px;
            border: none;
        """)
        c_layout.addWidget(status_strip)

        cb = QCheckBox()
        cb.setChecked(selected)
        cb.setCursor(Qt.CursorShape.PointingHandCursor)
        cb.stateChanged.connect(lambda _: self.on_selection_changed())
        self.exam_checkboxes[exam.id] = cb
        c_layout.addWidget(cb)

        text_box = QWidget()
        text_box.setStyleSheet("background: transparent;")
        tb_layout = QVBoxLayout(text_box)
        tb_layout.setContentsMargins(0, 6, 0, 6)
        tb_layout.setSpacing(2)

        s_lbl = QLabel(exam.subject)
        s_lbl.setFont(AppTheme.font(9, "bold"))
        s_lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        tb_layout.addWidget(s_lbl)

        d_lbl = QLabel(f"{exam.date_text}  •  {days} giorni mancanti" if days is not None else exam.date_text)
        d_lbl.setFont(AppTheme.font(8))
        d_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        tb_layout.addWidget(d_lbl)

        c_layout.addWidget(text_box, stretch=1)
        self.body_layout.addWidget(card)

    @staticmethod
    def _status_color(days):
        if days is None:
            return AppTheme.DEADLINE_INVALID[0]
        if days <= 7:
            return AppTheme.WARNING
        if days <= 30:
            return AppTheme.INFO
        return AppTheme.PRIMARY
