from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.app_theme import AppTheme


class TaskPlanControls(QFrame):
    """Left-hand configuration panel for TaskPlanWindow."""

    WEEKDAY_LABELS = ("L", "M", "M", "G", "V", "S", "D")
    DIFFICULTIES = ("Leggera", "Normale", "Intensa")

    def __init__(
        self,
        settings,
        horizon_options,
        mode_steps,
        step_labels,
        on_mode_change,
        on_options_changed,
        on_refresh,
        on_generate,
        parent=None,
    ):
        super().__init__(parent)
        self.settings = settings
        self.horizon_options = horizon_options
        self.mode_steps = mode_steps
        self.step_labels = step_labels
        self.on_mode_change = on_mode_change
        self.on_options_changed = on_options_changed
        self.on_refresh = on_refresh
        self.on_generate = on_generate

        self.mode_combo = None
        self.horizon_combo = None
        self.include_short_plan_cb = None
        self.difficulty_combo = None
        self.max_daily_combo = None
        self.excluded_day_cbs = {}
        self.step_cbs = {}

        self._build_ui()

    def _build_ui(self):
        self.setObjectName("PlanControlsCard")
        self.setStyleSheet(AppTheme.card_stylesheet("PlanControlsCard"))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        ctrl_layout = QVBoxLayout(content)
        ctrl_layout.setContentsMargins(18, 16, 18, 18)
        ctrl_layout.setSpacing(14)

        ctrl_layout.addWidget(self.create_section_label("Modalità di Studio"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(list(self.mode_steps.keys()))
        self.mode_combo.setCurrentText(self.settings.mode())
        self.mode_combo.currentTextChanged.connect(lambda _: self.on_mode_change())
        ctrl_layout.addWidget(self.mode_combo)

        ctrl_layout.addWidget(self.create_section_label("Orizzonte Temporale Esami"))
        self.horizon_combo = QComboBox()
        self.horizon_combo.addItems(list(self.horizon_options.keys()))
        self.horizon_combo.setCurrentText(self.settings.horizon_label())
        self.horizon_combo.currentTextChanged.connect(lambda _: self.on_options_changed())
        ctrl_layout.addWidget(self.horizon_combo)

        ctrl_layout.addWidget(self.create_section_label("Step da Generare"))
        saved_offsets = self.settings.step_offsets()
        for offset, label in self.step_labels:
            cb = self._create_checkbox(label, offset in saved_offsets)
            self.step_cbs[offset] = cb
            ctrl_layout.addWidget(cb)

        self.include_short_plan_cb = self._create_checkbox(
            "Aggiungi piano rapido per esami entro 6 giorni",
            self.settings.include_short_plan(),
        )
        ctrl_layout.addWidget(self.include_short_plan_cb)

        ctrl_layout.addWidget(self.create_section_label("Distribuzione Intelligente Carico"))
        dist_row = QHBoxLayout()
        dist_row.setSpacing(10)

        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(list(self.DIFFICULTIES))
        self.difficulty_combo.setCurrentText(self.settings.difficulty())
        self.difficulty_combo.currentTextChanged.connect(lambda _: self.on_options_changed())
        dist_row.addWidget(self.difficulty_combo, stretch=1)

        self.max_daily_combo = QComboBox()
        self.max_daily_combo.addItems([f"Max {v} task/gg" for v in range(1, 11)])
        self.max_daily_combo.setCurrentIndex(self.settings.max_tasks_per_day() - 1)
        self.max_daily_combo.currentIndexChanged.connect(lambda _: self.on_options_changed())
        dist_row.addWidget(self.max_daily_combo, stretch=1)
        ctrl_layout.addLayout(dist_row)

        days_box = QWidget()
        days_box.setStyleSheet("background: transparent;")
        days_layout = QHBoxLayout(days_box)
        days_layout.setContentsMargins(0, 4, 0, 0)
        days_layout.setSpacing(4)
        excluded = self.settings.excluded_weekdays()
        for idx, name in enumerate(self.WEEKDAY_LABELS):
            d_cb = self._create_checkbox(name, idx in excluded, font_size=8, bold=True)
            self.excluded_day_cbs[idx] = d_cb
            days_layout.addWidget(d_cb)
        ctrl_layout.addWidget(days_box)

        actions_row = QHBoxLayout()
        actions_row.setSpacing(10)

        refresh_btn = QPushButton("Aggiorna")
        refresh_btn.setFont(AppTheme.font(9, "bold"))
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.on_refresh)
        actions_row.addWidget(refresh_btn)

        generate_btn = QPushButton("Genera Task")
        generate_btn.setFont(AppTheme.font(9, "bold"))
        generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        generate_btn.setStyleSheet(
            AppTheme.button_stylesheet(
                bg=AppTheme.SUCCESS_TEXT,
                hover_bg=f"{AppTheme.SUCCESS_TEXT}dd",
                padding="8px 16px",
            )
        )
        generate_btn.clicked.connect(self.on_generate)
        actions_row.addWidget(generate_btn)

        ctrl_layout.addLayout(actions_row)

        scroll.setWidget(content)
        wrapper = QVBoxLayout(self)
        wrapper.setContentsMargins(0, 0, 0, 0)
        wrapper.addWidget(scroll)

    @staticmethod
    def create_section_label(text):
        lbl = QLabel(text)
        lbl.setFont(AppTheme.font(9, "bold"))
        lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        return lbl

    def _create_checkbox(self, label, checked, font_size=None, bold=False):
        cb = QCheckBox(label)
        cb.setChecked(checked)
        if font_size is not None:
            cb.setFont(AppTheme.font(font_size, "bold" if bold else None))
        cb.setCursor(Qt.CursorShape.PointingHandCursor)
        cb.stateChanged.connect(lambda _: self.on_options_changed())
        return cb

    def selected_step_offsets(self):
        return [offset for offset, cb in self.step_cbs.items() if cb.isChecked()]

    def apply_mode_selection(self):
        selected_offsets = self.mode_steps.get(
            self.mode_combo.currentText(), self.mode_steps["Completo"]
        )
        for offset, cb in self.step_cbs.items():
            cb.setChecked(offset in selected_offsets)

    def read_values(self):
        horizon_label = self.horizon_combo.currentText()
        return {
            "horizon_label": horizon_label,
            "horizon_days": self.horizon_options.get(horizon_label, 0),
            "mode": self.mode_combo.currentText(),
            "step_offsets": self.selected_step_offsets(),
            "include_short_plan": self.include_short_plan_cb.isChecked(),
            "difficulty": self.difficulty_combo.currentText(),
            "max_tasks_per_day": self.max_daily_combo.currentIndex() + 1,
            "excluded_weekdays": [
                day for day, cb in self.excluded_day_cbs.items() if cb.isChecked()
            ],
        }
