from datetime import date, timedelta
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox,
    QPushButton, QFrame, QMessageBox, QScrollArea
)

from task_tracker.core.study_plan import StudyPlanGenerator
from ui.app_theme import AppTheme
from windows.task_plan_preview import TaskPlanPreview
from windows.task_plan_settings import TaskPlanSettings


class TaskPlanWindow(QWidget):
    HORIZON_OPTIONS = {
        "Esami futuri": 0,
        "Prossimi 30 giorni": 30,
        "Prossimi 60 giorni": 60,
        "Prossimi 90 giorni": 90,
    }
    ALL_STEP_OFFSETS = tuple(offset for offset, _ in StudyPlanGenerator.STEPS)
    MODE_STEPS = {
        "Completo": ALL_STEP_OFFSETS,
        "Compatto": (14, 7, 1),
        "Intensivo": (7, 3, 1),
    }
    STEP_LABELS = tuple(
        (offset, f"{offset} gg - {title}")
        for offset, title in StudyPlanGenerator.STEPS
    )

    def __init__(self, app):
        super().__init__(None, Qt.WindowType.Window)
        self.app = app
        self.settings = TaskPlanSettings(
            app.db.settings, self.HORIZON_OPTIONS, self.MODE_STEPS
        )
        self.saved_exam_ids = self.settings.exam_ids()
        self.window = self

        self.setWindowTitle("Generatore Piano Task")
        self.resize(960, 720)
        self.setMinimumSize(820, 640)
        AppTheme.apply_window(self)

        self.mode_combo = None
        self.horizon_combo = None
        self.include_short_plan_cb = None
        self.difficulty_combo = None
        self.max_daily_combo = None
        self.excluded_day_cbs = {}
        self.step_cbs = {}
        self.preview = None

        self.create_widgets()
        self.refresh_preview()
        self.show()

    def create_widgets(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 24)
        main_layout.setSpacing(14)

        # Header Title
        title = QLabel("Generatore Automatico Piano Task")
        title.setFont(AppTheme.font(15, "bold"))
        title.setStyleSheet("color: #f0f6fc; letter-spacing: -0.3px; background: transparent;")
        main_layout.addWidget(title)

        # Split Layout: Left Controls, Right Preview
        split_layout = QHBoxLayout()
        split_layout.setSpacing(16)

        # Left Controls Card
        left_card = QFrame()
        left_card.setObjectName("PlanControlsCard")
        left_card.setStyleSheet(f"""
            QFrame#PlanControlsCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        left_content = QWidget()
        left_content.setStyleSheet("background: transparent;")
        ctrl_layout = QVBoxLayout(left_content)
        ctrl_layout.setContentsMargins(18, 16, 18, 18)
        ctrl_layout.setSpacing(14)

        # Mode Selector
        ctrl_layout.addWidget(self.create_section_label("Modalità di Studio"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(list(self.MODE_STEPS.keys()))
        self.mode_combo.setCurrentText(self.settings.mode())
        self.mode_combo.currentTextChanged.connect(lambda _: self.apply_mode())
        ctrl_layout.addWidget(self.mode_combo)

        # Horizon Selector
        ctrl_layout.addWidget(self.create_section_label("Orizzonte Temporale Esami"))
        self.horizon_combo = QComboBox()
        self.horizon_combo.addItems(list(self.HORIZON_OPTIONS.keys()))
        self.horizon_combo.setCurrentText(self.settings.horizon_label())
        self.horizon_combo.currentTextChanged.connect(lambda _: self.on_options_changed())
        ctrl_layout.addWidget(self.horizon_combo)

        # Steps Checkboxes
        ctrl_layout.addWidget(self.create_section_label("Step da Generare"))
        saved_offsets = self.settings.step_offsets()
        for offset, label in self.STEP_LABELS:
            cb = QCheckBox(label)
            cb.setChecked(offset in saved_offsets)
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            cb.stateChanged.connect(lambda _: self.on_options_changed())
            self.step_cbs[offset] = cb
            ctrl_layout.addWidget(cb)

        # Short Plan Checkbox
        self.include_short_plan_cb = QCheckBox("Aggiungi piano rapido per esami entro 6 giorni")
        self.include_short_plan_cb.setChecked(self.settings.include_short_plan())
        self.include_short_plan_cb.setCursor(Qt.CursorShape.PointingHandCursor)
        self.include_short_plan_cb.stateChanged.connect(lambda _: self.on_options_changed())
        ctrl_layout.addWidget(self.include_short_plan_cb)

        # Intelligent Distribution
        ctrl_layout.addWidget(self.create_section_label("Distribuzione Intelligente Carico"))
        dist_row = QHBoxLayout()
        dist_row.setSpacing(10)

        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["Leggera", "Normale", "Intensa"])
        self.difficulty_combo.setCurrentText(self.settings.difficulty())
        self.difficulty_combo.currentTextChanged.connect(lambda _: self.on_options_changed())
        dist_row.addWidget(self.difficulty_combo, stretch=1)

        self.max_daily_combo = QComboBox()
        self.max_daily_combo.addItems([f"Max {v} task/gg" for v in range(1, 11)])
        self.max_daily_combo.setCurrentIndex(self.settings.max_tasks_per_day() - 1)
        self.max_daily_combo.currentIndexChanged.connect(lambda _: self.on_options_changed())
        dist_row.addWidget(self.max_daily_combo, stretch=1)
        ctrl_layout.addLayout(dist_row)

        # Excluded weekdays
        days_box = QWidget()
        days_box.setStyleSheet("background: transparent;")
        days_layout = QHBoxLayout(days_box)
        days_layout.setContentsMargins(0, 4, 0, 0)
        days_layout.setSpacing(4)
        excluded = self.settings.excluded_weekdays()
        for idx, name in enumerate(("L", "M", "M", "G", "V", "S", "D")):
            d_cb = QCheckBox(name)
            d_cb.setChecked(idx in excluded)
            d_cb.setFont(AppTheme.font(8, "bold"))
            d_cb.setCursor(Qt.CursorShape.PointingHandCursor)
            d_cb.stateChanged.connect(lambda _: self.on_options_changed())
            self.excluded_day_cbs[idx] = d_cb
            days_layout.addWidget(d_cb)
        ctrl_layout.addWidget(days_box)

        # Actions Row
        actions_row = QHBoxLayout()
        actions_row.setSpacing(10)

        refresh_btn = QPushButton("Aggiorna")
        refresh_btn.setFont(AppTheme.font(9, "bold"))
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh_preview)
        actions_row.addWidget(refresh_btn)

        generate_btn = QPushButton("Genera Task")
        generate_btn.setFont(AppTheme.font(9, "bold"))
        generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        generate_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.SUCCESS_TEXT};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {AppTheme.SUCCESS_TEXT}dd;
            }}
        """)
        generate_btn.clicked.connect(self.generate_tasks)
        actions_row.addWidget(generate_btn)

        ctrl_layout.addLayout(actions_row)

        left_scroll.setWidget(left_content)
        l_wrap = QVBoxLayout(left_card)
        l_wrap.setContentsMargins(0, 0, 0, 0)
        l_wrap.addWidget(left_scroll)
        split_layout.addWidget(left_card, stretch=5)

        # Right Preview Card
        right_card = QFrame()
        right_card.setObjectName("PlanPreviewCard")
        right_card.setStyleSheet(f"""
            QFrame#PlanPreviewCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)
        self.preview = TaskPlanPreview(right_card, self.on_exam_selection_changed)
        split_layout.addWidget(right_card, stretch=6)

        main_layout.addLayout(split_layout)

    def create_section_label(self, text):
        lbl = QLabel(text)
        lbl.setFont(AppTheme.font(9, "bold"))
        lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        return lbl

    def selected_step_offsets(self):
        return [
            offset
            for offset, cb in self.step_cbs.items()
            if cb.isChecked()
        ]

    def apply_mode(self):
        selected_offsets = self.MODE_STEPS.get(
            self.mode_combo.currentText(), self.MODE_STEPS["Completo"]
        )
        for offset, cb in self.step_cbs.items():
            cb.setChecked(offset in selected_offsets)
        self.on_options_changed()

    def on_options_changed(self):
        self.refresh_preview()
        self.save_settings()

    def on_exam_selection_changed(self):
        self.update_preview_label()
        self.save_settings()

    def get_selected_exam_ids(self):
        return self.preview.selected_ids() if self.preview else []

    def get_config(self):
        return {
            "horizon_days": self.HORIZON_OPTIONS.get(self.horizon_combo.currentText(), 0),
            "step_offsets": self.selected_step_offsets(),
            "include_short_plan": self.include_short_plan_cb.isChecked(),
            "selected_exam_ids": self.get_selected_exam_ids(),
            "difficulty": self.difficulty_combo.currentText(),
            "max_tasks_per_day": self.max_daily_combo.currentIndex() + 1,
            "excluded_weekdays": [
                day for day, cb in self.excluded_day_cbs.items() if cb.isChecked()
            ],
        }

    def save_settings(self):
        self.settings.save(
            {
                "horizon_label": self.horizon_combo.currentText(),
                "mode": self.mode_combo.currentText(),
                "include_short_plan": self.include_short_plan_cb.isChecked(),
                "step_offsets": self.selected_step_offsets(),
                "selected_exam_ids": self.get_selected_exam_ids(),
                "difficulty": self.difficulty_combo.currentText(),
                "max_tasks_per_day": self.max_daily_combo.currentIndex() + 1,
                "excluded_weekdays": [
                    day for day, cb in self.excluded_day_cbs.items() if cb.isChecked()
                ],
            }
        )

    def refresh_preview(self):
        if not self.preview:
            return
        initial_selection = (
            self.saved_exam_ids if self.settings.has_exam_selection else None
        )
        self.preview.render(self.get_preview_exams(), initial_selection)
        self.update_preview_label()

    def update_preview_label(self):
        if self.preview:
            self.preview.update_label(len(self.selected_step_offsets()))

    def get_preview_exams(self):
        today = date.today()
        horizon_days = self.HORIZON_OPTIONS.get(self.horizon_combo.currentText(), 0)
        horizon_date = today + timedelta(days=horizon_days) if horizon_days else None
        exams = [
            exam
            for exam in self.app.db.exams.get_pending()
            if exam.date is not None
            and exam.date >= today
            and (horizon_date is None or exam.date <= horizon_date)
        ]
        return sorted(
            exams, key=lambda exam: (exam.days_from(today), exam.subject.casefold())
        )

    def generate_tasks(self):
        config = self.get_config()
        if not config["step_offsets"] and not config["include_short_plan"]:
            QMessageBox.warning(
                self, "Piano vuoto", "Seleziona almeno uno step da generare."
            )
            return
        if not config["selected_exam_ids"]:
            QMessageBox.warning(
                self, "Nessun esame", "Seleziona almeno un esame dall'anteprima."
            )
            return

        self.save_settings()
        self.app.study_plan_controller.generate_tasks(config)
        self.refresh_preview()
