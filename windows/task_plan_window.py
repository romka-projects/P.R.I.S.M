from datetime import date, timedelta
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMessageBox, QVBoxLayout, QWidget

from task_tracker.core.study_plan import StudyPlanGenerator
from ui.app_theme import AppTheme
from windows.task_plan_controls import TaskPlanControls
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

        self.controls = None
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

        title = QLabel("Generatore Automatico Piano Task")
        title.setFont(AppTheme.font(15, "bold"))
        title.setStyleSheet(
            f"color: {AppTheme.TEXT}; letter-spacing: -0.3px; background: transparent;"
        )
        main_layout.addWidget(title)

        split_layout = QHBoxLayout()
        split_layout.setSpacing(16)

        self.controls = TaskPlanControls(
            settings=self.settings,
            horizon_options=self.HORIZON_OPTIONS,
            mode_steps=self.MODE_STEPS,
            step_labels=self.STEP_LABELS,
            on_mode_change=self.apply_mode,
            on_options_changed=self.on_options_changed,
            on_refresh=self.refresh_preview,
            on_generate=self.generate_tasks,
        )
        self.mode_combo = self.controls.mode_combo
        self.horizon_combo = self.controls.horizon_combo
        self.include_short_plan_cb = self.controls.include_short_plan_cb
        self.difficulty_combo = self.controls.difficulty_combo
        self.max_daily_combo = self.controls.max_daily_combo
        self.excluded_day_cbs = self.controls.excluded_day_cbs
        self.step_cbs = self.controls.step_cbs
        split_layout.addWidget(self.controls, stretch=5)

        right_card = QFrame()
        right_card.setObjectName("PlanPreviewCard")
        right_card.setStyleSheet(AppTheme.card_stylesheet("PlanPreviewCard"))
        self.preview = TaskPlanPreview(right_card, self.on_exam_selection_changed)
        split_layout.addWidget(right_card, stretch=6)

        main_layout.addLayout(split_layout)

    def create_section_label(self, text):
        return TaskPlanControls.create_section_label(text)

    def selected_step_offsets(self):
        return self.controls.selected_step_offsets()

    def apply_mode(self):
        self.controls.apply_mode_selection()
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
        values = self.controls.read_values()
        return {
            "horizon_days": values["horizon_days"],
            "step_offsets": values["step_offsets"],
            "include_short_plan": values["include_short_plan"],
            "selected_exam_ids": self.get_selected_exam_ids(),
            "difficulty": values["difficulty"],
            "max_tasks_per_day": values["max_tasks_per_day"],
            "excluded_weekdays": values["excluded_weekdays"],
        }

    def save_settings(self):
        values = self.controls.read_values()
        self.settings.save(
            {
                "horizon_label": values["horizon_label"],
                "mode": values["mode"],
                "include_short_plan": values["include_short_plan"],
                "step_offsets": values["step_offsets"],
                "selected_exam_ids": self.get_selected_exam_ids(),
                "difficulty": values["difficulty"],
                "max_tasks_per_day": values["max_tasks_per_day"],
                "excluded_weekdays": values["excluded_weekdays"],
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
