from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget

from core.date_utils import DateUtils
from ui.app_theme import AppTheme
from ui.components.clickable_cell import ClickableCell
from ui.components.date_edit_dialog import DateEditDialog
from ui.components.section_card import create_section_header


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
        self.setStyleSheet(
            AppTheme.card_stylesheet("ExamTableCard", bg=self.ROW_BG, border=self.ROW_BORDER)
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(
            create_section_header(
                "DATE E APPELLI DEGLI ESAMI PIANIFICATI",
                hint="Doppio clic su una data per modificarla o cancellarla velocemente",
                bg=self.HEADER_BG,
                border=self.ROW_BORDER,
            )
        )

        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(content_widget)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.grid_layout.setSpacing(2)

        for index, text in enumerate(self.HEADERS):
            h_cell = QLabel(text)
            h_cell.setFont(AppTheme.font(9, "bold"))
            h_cell.setAlignment(
                Qt.AlignmentFlag.AlignLeft if index == 0 else Qt.AlignmentFlag.AlignCenter
            )
            h_cell.setStyleSheet(
                AppTheme.badge_stylesheet(
                    bg=self.HEADER_BG,
                    fg=AppTheme.TEXT,
                    radius=4,
                    padding="7px 10px",
                )
            )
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
            empty_lbl.setStyleSheet(
                f"color: {AppTheme.TEXT_MUTED}; background: transparent; padding: 24px;"
            )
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

    def _add_cell(self, cell, row_index, column):
        self.grid_layout.addWidget(cell, row_index, column)
        self.widgets.append(cell)
        return cell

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

        subject_cell = self._add_cell(
            ClickableCell(
                f"  {subject_name}",
                bg=None,
                fg=AppTheme.TEXT,
                base_bg=row_bg,
                on_click=lambda s=subject_name, ids=exam_ids: self.select_subject_cell(s, ids),
                on_right_click=lambda evt, s=subject_name, ids=exam_ids: self.on_open_row_menu(evt, s, ids),
            ),
            row_index,
            0,
        )
        subject_cell.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.row_widgets[subject_name] = subject_cell

        for col_idx in range(4):
            date_text, days_text, bg_cell, fg_cell, exam_id, exam_date = self.get_cell_values(
                col_idx, limited_exams, row_bg
            )
            date_col = 1 + (col_idx * 2)
            days_col = date_col + 1

            if exam_id is not None:
                def on_click(s=subject_name, eid=exam_id, ed=exam_date):
                    self.select_date_cell(s, eid, ed)

                def on_right(evt, s=subject_name, eid=exam_id, ed=exam_date):
                    self.on_open_exam_date_menu(evt, s, eid, ed)

                def on_double(s=subject_name, eid=exam_id, ed=exam_date):
                    self.on_double_click_date(s, eid, ed)

                d_cell = self._add_cell(
                    ClickableCell(
                        date_text,
                        fg=AppTheme.TEXT_MUTED if date_text != "-" else self.EMPTY_TEXT,
                        base_bg=row_bg,
                        on_click=on_click,
                        on_right_click=on_right,
                        on_double_click=on_double,
                    ),
                    row_index,
                    date_col,
                )
                is_active_pill = days_text not in ("-", "--")
                days_cell = self._add_cell(
                    ClickableCell(
                        days_text,
                        bg=bg_cell if is_active_pill else None,
                        fg=fg_cell if is_active_pill else self.EMPTY_TEXT,
                        is_pill=is_active_pill,
                        base_bg=row_bg,
                        on_click=on_click,
                        on_right_click=on_right,
                        on_double_click=on_double,
                    ),
                    row_index,
                    days_col,
                )
                self.date_cell_pairs[exam_id] = (d_cell, days_cell)
            else:
                def on_empty_click(s=subject_name, ids=exam_ids):
                    self.select_subject_cell(s, ids)

                self._add_cell(
                    ClickableCell(date_text, fg=self.EMPTY_TEXT, base_bg=row_bg, on_click=on_empty_click),
                    row_index,
                    date_col,
                )
                self._add_cell(
                    ClickableCell(days_text, fg=self.EMPTY_TEXT, base_bg=row_bg, on_click=on_empty_click),
                    row_index,
                    days_col,
                )

    def get_cell_values(self, column_index, limited_exams, bg_row):
        if column_index >= len(limited_exams):
            return "-", "-", bg_row, self.EMPTY_TEXT, None, None

        exam = limited_exams[column_index]
        if exam.date is None:
            return "Da definire", "--", bg_row, self.EMPTY_TEXT, exam.id, exam.date_text
        days = exam.days_from(DateUtils.today())
        days_text = (
            f"{days} gg"
            if days is not None and days != 0
            else ("Oggi!" if days == 0 else "Invalida")
        )
        bg_cell, fg_cell = AppTheme.deadline_color(days)
        return exam.date_text, days_text, bg_cell, fg_cell, exam.id, exam.date_text


__all__ = ["ClickableCell", "DateEditDialog", "ExamTable"]
