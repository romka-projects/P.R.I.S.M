from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from ui.app_theme import AppTheme


class DateEditDialog(QDialog):
    def __init__(self, parent, subject, exam_id, date_text, on_save, on_delete):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.subject = subject
        self.exam_id = exam_id
        self.date_text = date_text or ""
        self.on_save = on_save
        self.on_delete = on_delete
        self._formatting = False

        self.setWindowTitle(f"Modifica Appello — {subject}")
        self.setMinimumWidth(380)
        AppTheme.apply_window(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        title_lbl = QLabel(f"Materia: {subject}")
        title_lbl.setFont(AppTheme.font(11, "bold"))
        title_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent;")
        layout.addWidget(title_lbl)

        date_lbl = QLabel("Data Appello (GG-MM-AAAA):")
        date_lbl.setFont(AppTheme.font(9))
        date_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        layout.addWidget(date_lbl)

        self.entry_date = QLineEdit()
        self.entry_date.setFont(AppTheme.font(10))
        self.entry_date.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.entry_date.setMinimumHeight(34)
        self.entry_date.setText(self.date_text)
        self.entry_date.textChanged.connect(self.format_date)
        self.entry_date.returnPressed.connect(self.save)
        layout.addWidget(self.entry_date)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_row.addWidget(
            self._create_button(
                "Salva Modifica",
                self.save,
                bg=AppTheme.WARNING,
                hover_bg=f"{AppTheme.WARNING}dd",
                bold=True,
            )
        )
        btn_row.addWidget(
            self._create_button(
                "Cancella Data",
                self.delete,
                bg=AppTheme.DANGER,
                hover_bg=f"{AppTheme.DANGER}dd",
                bold=True,
            )
        )
        btn_row.addWidget(
            self._create_button(
                "Annulla",
                self.reject,
                bg=AppTheme.CARD_ALT,
                fg=AppTheme.TEXT_MUTED,
                border=f"1px solid {AppTheme.BORDER}",
                hover_bg=AppTheme.HOVER,
                hover_fg=AppTheme.TEXT,
                bold=False,
            )
        )
        layout.addLayout(btn_row)

        self.entry_date.setFocus()
        self.entry_date.selectAll()

    @staticmethod
    def _create_button(
        text,
        callback,
        bg,
        fg=None,
        border="none",
        hover_bg=None,
        hover_fg=None,
        bold=True,
    ):
        btn = QPushButton(text)
        btn.setFont(AppTheme.font(9, "bold" if bold else None))
        btn.setMinimumHeight(34)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(
            AppTheme.button_stylesheet(
                bg=bg,
                fg=fg,
                border=border,
                hover_bg=hover_bg,
                hover_fg=hover_fg,
                padding="6px 14px",
                bold=bold,
            )
        )
        btn.clicked.connect(callback)
        return btn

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
            self.entry_date.setText(formatted)
            self._formatting = False

    def save(self):
        new_date = self.entry_date.text().strip()
        if self.on_save and self.on_save(self.exam_id, self.subject, self.date_text, new_date):
            self.accept()

    def delete(self):
        if self.on_delete and self.on_delete(self.exam_id, self.subject, self.date_text):
            self.accept()
