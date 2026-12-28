from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QWidget,
    QDialog, QLineEdit, QPushButton
)

from core.date_utils import DateUtils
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

        btn_save = QPushButton("Salva Modifica")
        btn_save.setFont(AppTheme.font(9, "bold"))
        btn_save.setMinimumHeight(34)
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.WARNING};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {AppTheme.WARNING}dd; }}
        """)
        btn_save.clicked.connect(self.save)
        btn_row.addWidget(btn_save)

        btn_del = QPushButton("Cancella Data")
        btn_del.setFont(AppTheme.font(9, "bold"))
        btn_del.setMinimumHeight(34)
        btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_del.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.DANGER};
                color: {AppTheme.TEXT_ON_DARK};
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {AppTheme.DANGER}dd; }}
        """)
        btn_del.clicked.connect(self.delete)
        btn_row.addWidget(btn_del)

        btn_cancel = QPushButton("Annulla")
        btn_cancel.setFont(AppTheme.font(9))
        btn_cancel.setMinimumHeight(34)
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.CARD_ALT};
                color: {AppTheme.TEXT_MUTED};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 6px;
                padding: 6px 14px;
            }}
            QPushButton:hover {{ background-color: {AppTheme.HOVER}; color: {AppTheme.TEXT}; }}
        """)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        layout.addLayout(btn_row)

        self.entry_date.setFocus()
        self.entry_date.selectAll()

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
            self.label.setStyleSheet(f"""
                background-color: {bg};
                color: {fg or AppTheme.TEXT};
                border-radius: 5px;
                padding: 3px 8px;
            """)
        else:
            self.label.setStyleSheet(f"color: {fg or AppTheme.TEXT}; background: transparent;")

        layout.addWidget(self.label)
        self.update_style()

    def update_style(self):
        if self.is_selected:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: #21283b;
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
                    background-color: #262c36;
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


class ExamTable(QFrame):
    HEADER_BG = AppTheme.HEADER
    ROW_BG = AppTheme.CARD
    ROW_ALT_BG = AppTheme.CARD_ALT
    ROW_BORDER = AppTheme.BORDER
    EMPTY_TEXT = AppTheme.TEXT_DIM

    HEADERS = [
        "Materia", "Data 1", "Giorni Mancanti", "Data 2", "Giorni Mancanti",
        "Data 3", "Giorni Mancanti", "Data 4", "Giorni Mancanti",
    ]

    def __init__(
        self,
        root,
        colors,
        on_select_row,
        on_open_row_menu,
        on_select_exam_date,
        on_open_exam_date_menu,
        on_edit_dialog=None,
        on_delete_date=None,
    ):
        super().__init__(root if isinstance(root, QWidget) else None)
        self.colors = colors
        self.on_select_row = on_select_row
        self.on_open_row_menu = on_open_row_menu
        self.on_select_exam_date = on_select_exam_date
        self.on_open_exam_date_menu = on_open_exam_date_menu
        self.on_edit_dialog = on_edit_dialog
        self.on_delete_date = on_delete_date

        self.widgets = []
        self.table_frame = self
        self.grid_layout = None
        self.selected_exam_id = None
        self.selected_subject = None
        self.date_cell_pairs = {}
        self.row_widgets = {}

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.create_widgets()

    def create_widgets(self):
        self.setObjectName("ExamTableCard")
        self.setStyleSheet(f"""
            QFrame#ExamTableCard {{
                background-color: {self.ROW_BG};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Section Header
        sec_header = QFrame()
        sec_header.setStyleSheet(f"""
            background-color: {self.HEADER_BG};
            border-top-left-radius: 9px;
            border-top-right-radius: 9px;
            border-bottom: 1px solid {self.ROW_BORDER};
        """)
        sh_layout = QHBoxLayout(sec_header)
        sh_layout.setContentsMargins(16, 8, 16, 8)
        lbl = QLabel("DATE E APPELLI DEGLI ESAMI PIANIFICATI")
        lbl.setFont(AppTheme.font(10, "bold"))
        lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        sh_layout.addWidget(lbl)
        sh_layout.addStretch()

        help_hint = QLabel("Doppio clic su una data per modificarla o cancellarla velocemente")
        help_hint.setFont(AppTheme.font(8))
        help_hint.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        sh_layout.addWidget(help_hint)
        layout.addWidget(sec_header)

        # Content Table Grid
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(content_widget)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.grid_layout.setSpacing(2)

        # Create Header Row
        for index, text in enumerate(self.HEADERS):
            h_cell = QLabel(text)
            h_cell.setFont(AppTheme.font(9, "bold"))
            h_cell.setAlignment(Qt.AlignmentFlag.AlignLeft if index == 0 else Qt.AlignmentFlag.AlignCenter)
            h_cell.setStyleSheet(f"""
                background-color: {self.HEADER_BG};
                color: #f0f6fc;
                padding: 7px 10px;
                border-radius: 4px;
            """)
            self.grid_layout.addWidget(h_cell, 0, index)

        self.grid_layout.setColumnStretch(0, 3)
        for i in range(1, 9):
            self.grid_layout.setColumnStretch(i, 2)

        layout.addWidget(content_widget)

    def clear(self):
        for w in self.widgets:
            w.deleteLater()
        self.widgets.clear()
        self.date_cell_pairs.clear()
        self.row_widgets.clear()

    def select_date_cell(self, subject, exam_id, exam_date, notify=True):
        self.clear_selection_highlight()
        self.selected_exam_id = exam_id
        if exam_id in self.date_cell_pairs:
            for cell in self.date_cell_pairs[exam_id]:
                cell.set_selected(True)
        if notify and self.on_select_exam_date:
            self.on_select_exam_date(subject, exam_id, exam_date)

    def select_subject_cell(self, subject, exam_ids, notify=True):
        self.clear_selection_highlight()
        self.selected_subject = subject
        if subject in self.row_widgets:
            self.row_widgets[subject].set_selected(True)
        if notify and self.on_select_row:
            self.on_select_row(subject, exam_ids)

    def clear_selection_highlight(self):
        if self.selected_exam_id and self.selected_exam_id in self.date_cell_pairs:
            for cell in self.date_cell_pairs[self.selected_exam_id]:
                cell.set_selected(False)
        if self.selected_subject and self.selected_subject in self.row_widgets:
            self.row_widgets[self.selected_subject].set_selected(False)
        self.selected_exam_id = None
        self.selected_subject = None

    def on_double_click_date(self, subject, exam_id, exam_date):
        self.select_date_cell(subject, exam_id, exam_date, notify=True)
        if self.on_edit_dialog:
            self.on_edit_dialog(subject, exam_id, exam_date)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            if self.on_delete_date:
                self.on_delete_date()
                return
        super().keyPressEvent(event)

    def update(self, grouped_exams):
        prev_selected_id = self.selected_exam_id
        prev_selected_subject = self.selected_subject
        self.clear()
        if not grouped_exams:
            empty_lbl = QLabel("Nessun esame programmato nella lista.")
            empty_lbl.setFont(AppTheme.font(10))
            empty_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent; padding: 24px;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.grid_layout.addWidget(empty_lbl, 1, 0, 1, 9)
            self.widgets.append(empty_lbl)
            return

        for row_index, (subject_name, exam_dates) in enumerate(grouped_exams.items(), start=1):
            self.create_exam_row(row_index, subject_name, exam_dates)

        if prev_selected_id and prev_selected_id in self.date_cell_pairs:
            self.select_date_cell(None, prev_selected_id, None, notify=False)
        elif prev_selected_subject and prev_selected_subject in self.row_widgets:
            self.select_subject_cell(prev_selected_subject, None, notify=False)

    def create_exam_row(self, row_index, subject_name, exam_dates):
        today = DateUtils.today()
        exam_dates.sort(
            key=lambda exam: exam.days_from(today)
            if exam.days_from(today) is not None
            else 9999
        )
        limited_exams = exam_dates[:4]
        exam_ids = [exam.id for exam in limited_exams]
        row_bg = self.ROW_ALT_BG if row_index % 2 == 0 else self.ROW_BG

        # Subject cell
        subject_cell = ClickableCell(
            f"  {subject_name}",
            bg=None,
            fg=AppTheme.TEXT,
            base_bg=row_bg,
            on_click=lambda s=subject_name, ids=exam_ids: self.select_subject_cell(s, ids),
            on_right_click=lambda evt, s=subject_name, ids=exam_ids: self.on_open_row_menu(evt, s, ids),
        )
        subject_cell.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.grid_layout.addWidget(subject_cell, row_index, 0)
        self.widgets.append(subject_cell)
        self.row_widgets[subject_name] = subject_cell

        # 4 pairs of Date + Days cells
        for col_idx in range(4):
            date_text, days_text, bg_cell, fg_cell, exam_id, exam_date = self.get_cell_values(
                col_idx, limited_exams, row_bg
            )

            if exam_id is not None:
                d_cell = ClickableCell(
                    date_text,
                    bg=None,
                    fg=AppTheme.TEXT_MUTED if date_text != "-" else self.EMPTY_TEXT,
                    base_bg=row_bg,
                    on_click=lambda s=subject_name, eid=exam_id, ed=exam_date: self.select_date_cell(s, eid, ed),
                    on_right_click=lambda evt, s=subject_name, eid=exam_id, ed=exam_date: self.on_open_exam_date_menu(evt, s, eid, ed),
                    on_double_click=lambda s=subject_name, eid=exam_id, ed=exam_date: self.on_double_click_date(s, eid, ed),
                )
                self.grid_layout.addWidget(d_cell, row_index, 1 + (col_idx * 2))
                self.widgets.append(d_cell)

                is_active_pill = days_text not in ("-", "--")
                days_cell = ClickableCell(
                    days_text,
                    bg=bg_cell if is_active_pill else None,
                    fg=fg_cell if is_active_pill else self.EMPTY_TEXT,
                    is_pill=is_active_pill,
                    base_bg=row_bg,
                    on_click=lambda s=subject_name, eid=exam_id, ed=exam_date: self.select_date_cell(s, eid, ed),
                    on_right_click=lambda evt, s=subject_name, eid=exam_id, ed=exam_date: self.on_open_exam_date_menu(evt, s, eid, ed),
                    on_double_click=lambda s=subject_name, eid=exam_id, ed=exam_date: self.on_double_click_date(s, eid, ed),
                )
                self.grid_layout.addWidget(days_cell, row_index, 2 + (col_idx * 2))
                self.widgets.append(days_cell)

                self.date_cell_pairs[exam_id] = (d_cell, days_cell)
            else:
                d_cell = ClickableCell(
                    date_text,
                    bg=None,
                    fg=self.EMPTY_TEXT,
                    base_bg=row_bg,
                    on_click=lambda s=subject_name: self.select_subject_cell(s, exam_ids),
                )
                self.grid_layout.addWidget(d_cell, row_index, 1 + (col_idx * 2))
                self.widgets.append(d_cell)

                days_cell = ClickableCell(
                    days_text,
                    bg=None,
                    fg=self.EMPTY_TEXT,
                    base_bg=row_bg,
                    on_click=lambda s=subject_name: self.select_subject_cell(s, exam_ids),
                )
                self.grid_layout.addWidget(days_cell, row_index, 2 + (col_idx * 2))
                self.widgets.append(days_cell)

    def get_cell_values(self, column_index, limited_exams, bg_row):
        if column_index >= len(limited_exams):
            return "-", "-", bg_row, self.EMPTY_TEXT, None, None

        exam = limited_exams[column_index]
        if exam.date is None:
            return "Da definire", "--", bg_row, self.EMPTY_TEXT, exam.id, exam.date_text
        days = exam.days_from(DateUtils.today())
        days_text = f"{days} gg" if days is not None and days != 0 else ("Oggi!" if days == 0 else "Invalida")
        bg_cell, fg_cell = AppTheme.deadline_color(days)
        return exam.date_text, days_text, bg_cell, fg_cell, exam.id, exam.date_text

