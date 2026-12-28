from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QPushButton, QWidget
)

from ui.app_theme import AppTheme


class InputSection(QFrame):
    HEADER_BG = AppTheme.HEADER
    ROW_BG = AppTheme.CARD
    ROW_BORDER = AppTheme.BORDER

    def __init__(
        self,
        root,
        colors,
        on_open_study_plan,
        on_open_task_tracker,
        on_add_exam,
        on_save_edit,
        on_clear_forecast=None,
        on_delete_date=None,
    ):
        super().__init__(root if isinstance(root, QWidget) else None)
        self.colors = colors
        self.on_open_study_plan = on_open_study_plan
        self.on_open_task_tracker = on_open_task_tracker
        self.on_add_exam = on_add_exam
        self.on_save_edit = on_save_edit
        self.on_clear_forecast = on_clear_forecast
        self.on_delete_date = on_delete_date

        self.entry_name = None
        self.entry_date = None
        self._formatting = False
        self.btn_add = None
        self.btn_save = None
        self.btn_delete_date = None
        self.btn_plan = None
        self.btn_tasks = None
        self.btn_clear_forecast = None
        self.status_label = None

        self.create_widgets()

    def create_widgets(self):
        self.setObjectName("InputSectionCard")
        self.setStyleSheet(f"""
            QFrame#InputSectionCard {{
                background-color: {self.ROW_BG};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(10)

        # Header Row with selection status
        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        h_lbl = QLabel("INSERIMENTO & MODIFICA APPELLI ESAMI")
        h_lbl.setFont(AppTheme.font(10, "bold"))
        h_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        header_row.addWidget(h_lbl)

        header_row.addStretch()

        self.status_label = QLabel("Clicca su una data nella tabella per selezionarla, modificarla o cancellarla.")
        self.status_label.setFont(AppTheme.font(9))
        self.status_label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        header_row.addWidget(self.status_label)

        layout.addLayout(header_row)

        # Form Controls Grid/Row
        form_row = QHBoxLayout()
        form_row.setSpacing(10)

        # Name input
        self.entry_name = QLineEdit()
        self.entry_name.setPlaceholderText("Materia (es. Analisi Matematica 1)")
        self.entry_name.setFont(AppTheme.font(10))
        self.entry_name.setMinimumHeight(34)
        form_row.addWidget(self.entry_name, stretch=4)

        # Date input
        self.entry_date = QLineEdit()
        self.entry_date.setPlaceholderText("Data (GG-MM-AAAA)")
        self.entry_date.setFont(AppTheme.font(10))
        self.entry_date.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.entry_date.setMinimumHeight(34)
        self.entry_date.textChanged.connect(self.format_date)
        if self.on_save_edit:
            self.entry_date.returnPressed.connect(self.on_save_edit)
        form_row.addWidget(self.entry_date, stretch=2)

        # Action Buttons
        self.btn_add = self.create_button("Aggiungi Esame", self.on_add_exam, AppTheme.SUCCESS_TEXT)
        self.btn_add.setToolTip("Aggiungi un nuovo appello d'esame")
        form_row.addWidget(self.btn_add)

        self.btn_save = self.create_button("Salva Modifica", self.on_save_edit, AppTheme.WARNING)
        self.btn_save.setToolTip("Salva le modifiche alla data selezionata (oppure premi Invio)")
        form_row.addWidget(self.btn_save)

        if self.on_delete_date:
            self.btn_delete_date = self.create_button("Cancella Data", self.on_delete_date, AppTheme.DANGER)
            self.btn_delete_date.setToolTip("Cancella la data dell'appello selezionato nella tabella")
            form_row.addWidget(self.btn_delete_date)

        self.btn_plan = self.create_button("Piano Studi", self.on_open_study_plan, AppTheme.PRIMARY)
        form_row.addWidget(self.btn_plan)

        self.btn_tasks = self.create_button("Task Tracker", self.on_open_task_tracker, AppTheme.INFO)
        form_row.addWidget(self.btn_tasks)

        if self.on_clear_forecast:
            self.btn_clear_forecast = self.create_button(
                "Rimuovi Previsioni", lambda: self.on_clear_forecast(), AppTheme.HEADER
            )
            self.btn_clear_forecast.setToolTip("Rimuove tutti gli esami attualmente inclusi nella previsione")
            form_row.addWidget(self.btn_clear_forecast)

        layout.addLayout(form_row)

    def create_button(self, text, command, bg):
        btn = QPushButton(text)
        btn.setFont(AppTheme.font(9, "bold"))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(34)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {bg}dd;
            }}
            QPushButton:pressed {{
                background-color: {bg}aa;
            }}
        """)
        btn.clicked.connect(command)
        return btn

    def get_name(self):
        return self.entry_name.text().strip()

    def get_date(self):
        return self.entry_date.text().strip()

    def set_name(self, name):
        self.entry_name.setText(name)

    def set_date(self, date_val):
        self.entry_date.setText(date_val or "")

    def focus_date(self):
        self.entry_date.setFocus()
        self.entry_date.selectAll()

    def insert_name_at_start(self, name):
        self.entry_name.setText(name)

    def clear(self):
        self.entry_name.clear()
        self.entry_date.clear()

    def format_date(self, text):
        if self._formatting:
            return
        digits = "".join(ch for ch in text if ch.isdigit())[:8]
        if len(digits) > 4:
            formatted = f"{digits[:2]}-{digits[2:4]}-{digits[4:]}"
        elif len(digits) > 2:
            formatted = f"{digits[:2]}-{digits[2:]}"
        else:
            formatted = digits

        if formatted != text and len(text) < len(formatted):
            self._formatting = True
            cursor_pos = self.entry_date.cursorPosition() + (len(formatted) - len(text))
            self.entry_date.setText(formatted)
            self.entry_date.setCursorPosition(cursor_pos)
            self._formatting = False

    def set_date_selected(self, subject, date_val):
        if self.status_label:
            val_str = date_val if date_val else "non definita"
            self.status_label.setText(f"Appello selezionato: {subject} — {val_str}")
            self.status_label.setStyleSheet(f"color: {AppTheme.PRIMARY}; background: transparent; font-weight: bold;")

    def set_subject_selected(self, subject):
        if self.status_label:
            self.status_label.setText(f"Materia selezionata: {subject}")
            self.status_label.setStyleSheet(f"color: {AppTheme.INFO}; background: transparent; font-weight: bold;")

    def clear_selection_info(self):
        if self.status_label:
            self.status_label.setText("Clicca su una data nella tabella per selezionarla, modificarla o cancellarla.")
            self.status_label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")

