import sqlite3
from PySide6.QtCore import QPoint
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QMessageBox

from core.exam_service import ExamResult
from core.models import ExamDateSelection, ExamSelection


def _show_msg(kind, title, text):
    if kind == "warning":
        QMessageBox.warning(None, title, text)
    elif kind == "error":
        QMessageBox.critical(None, title, text)
    elif kind == "info":
        QMessageBox.information(None, title, text)


def _ask_yes_no(title, text):
    reply = QMessageBox.question(
        None,
        title,
        text,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    return reply == QMessageBox.StandardButton.Yes


class ExamController:
    def __init__(self, app, service=None, refresh=None, view=None, window_manager=None):
        self.app = app
        self.service = service or app.exam_service
        self.refresh = refresh or app.refresh
        self._view = view or app.exam_management_view
        self.window_manager = window_manager or app.window_manager

    @property
    def view(self):
        return self._view

    def select_table_row(self, subject, exam_ids):
        self.view.selected_table_row = ExamSelection(subject, tuple(exam_ids))
        self.view.selected_exam_date = None
        if self.view.input_section:
            self.view.input_section.set_name(subject)
            if hasattr(self.view.input_section, "set_subject_selected"):
                self.view.input_section.set_subject_selected(subject)

    def show_table_menu(self, event, subject, exam_ids):
        self.select_table_row(subject, exam_ids)
        pos = QCursor.pos()
        x = getattr(event, "x_root", pos.x())
        y = getattr(event, "y_root", pos.y())
        self.app.menus.table_menu.post(x, y)

    def select_exam_date(self, subject, exam_id, exam_date):
        self.view.selected_exam_date = ExamDateSelection(
            subject,
            exam_id,
            exam_date,
        )
        self.view.selected_table_row = None
        if self.view.input_section:
            self.view.input_section.set_name(subject)
            self.view.input_section.set_date(exam_date)
            self.view.input_section.focus_date()
            if hasattr(self.view.input_section, "set_date_selected"):
                self.view.input_section.set_date_selected(subject, exam_date)

    def show_exam_date_menu(self, event, subject, exam_id, exam_date):
        self.select_exam_date(subject, exam_id, exam_date)
        pos = QCursor.pos()
        x = getattr(event, "x_root", pos.x())
        y = getattr(event, "y_root", pos.y())
        self.app.menus.exam_date_menu.post(x, y)

    def get_selected_subject(self):
        if self.view.selected_table_row:
            return self.view.selected_table_row.subject
        if self.view.selected_exam_date:
            return self.view.selected_exam_date.subject
        return None

    def add_selected_to_forecast(self):
        subject = self.get_selected_subject()
        if not subject:
            _show_msg("warning", "Nessuna Selezione", "Seleziona una materia dalla tabella.")
            return
        self.service.add_to_forecast(subject)
        self.refresh.refresh_progress()

    def remove_selected_from_forecast(self):
        subject = self.get_selected_subject()
        if not subject:
            _show_msg("warning", "Nessuna Selezione", "Seleziona una materia dalla tabella.")
            return
        self.service.remove_from_forecast(subject)
        self.refresh.refresh_progress()

    def clear_all_forecast(self, *args, confirm=True):
        count = self.app.db.exams.count_forecast()
        all_records = self.app.db.exams.count_all_forecast_records()
        if count == 0 and all_records == 0:
            _show_msg("info", "Previsione Esami", "Non ci sono esami in previsione da rimuovere.")
            return
        if confirm and not _ask_yes_no(
            "Conferma Rimozione Previsione",
            "Vuoi davvero rimuovere tutti gli esami dalla previsione?",
        ):
            return
        self.service.clear_all_forecast()
        self.refresh.refresh_progress()

    def remove_all_from_forecast(self, *args, confirm=True):
        return self.clear_all_forecast(*args, confirm=confirm)

    def add_exam(self):
        name = self.view.input_section.get_name()
        exam_date = self.view.input_section.get_date()
        try:
            result = self.service.add(name, exam_date)
        except sqlite3.Error as error:
            _show_msg("error", "Errore", f"Errore DB: {error}")
            return
        self.handle_add_result(result)

    def handle_add_result(self, result):
        if result is ExamResult.OK:
            self.refresh.update_table()
            self.view.input_section.clear()
        elif result is ExamResult.EMPTY:
            _show_msg("warning", "Materia mancante", "Per favore, inserisci il nome dell'esame.")
        elif result is ExamResult.INVALID_DATE:
            _show_msg("error", "Errore Data", "Formato data non valido! Usa GG-MM-AAAA")
        elif result is ExamResult.LIMIT:
            _show_msg("warning", "Limite Raggiunto", "Hai gia inserito il limite massimo di 4 date d'appello per questo esame!")
        elif result is ExamResult.DUPLICATE:
            _show_msg("warning", "Duplicato", "Questa data di appello e gia presente per questa materia!")

    def mark_selected_done(self):
        selection = self.view.selected_table_row
        if not selection:
            _show_msg("warning", "Nessuna Selezione", "Clicca su un esame nella tabella per selezionarlo.")
            return
        if selection.exam_ids:
            self.mark_done(selection.subject, selection.exam_ids)
        self.clear_selection()

    def mark_done(self, subject, exam_ids):
        try:
            self.service.mark_done_by_ids(subject, exam_ids)
            self.refresh.update_table()
            _show_msg("info", "Congratulazioni!", f"{subject} contrassegnato come superato con successo!")
        except sqlite3.Error as error:
            _show_msg("error", "Errore", f"Errore DB: {error}")

    def delete_selected_exams(self):
        selection = self.view.selected_table_row
        if not selection:
            _show_msg("warning", "Nessuna Selezione", "Seleziona una materia da eliminare.")
            return
        self.service.delete_many(selection.exam_ids)
        self.service.remove_from_forecast(selection.subject)
        self.refresh.update_table()
        self.clear_selection()

    def prepare_date_edit(self):
        if not self.view.selected_exam_date:
            _show_msg("warning", "Nessuna Data", "Seleziona una data nella tabella.")
            return
        self.view.input_section.focus_date()

    def save_direct_date_edit(self, exam_id, subject, old_date, new_date):
        try:
            result = self.service.update_date(
                exam_id,
                subject,
                old_date,
                new_date,
            )
        except sqlite3.Error as error:
            _show_msg("error", "Errore", f"Errore DB: {error}")
            return False
        if self.show_date_edit_error(result):
            return False

        self.refresh.update_table()
        if self.view.input_section:
            self.view.input_section.set_name(subject)
            self.view.input_section.set_date(new_date)
            if hasattr(self.view.input_section, "set_date_selected"):
                self.view.input_section.set_date_selected(subject, new_date)
        self.view.selected_exam_date = ExamDateSelection(
            subject,
            exam_id,
            new_date,
        )
        if self.view.exam_table and hasattr(self.view.exam_table, "select_date_cell"):
            self.view.exam_table.select_date_cell(subject, exam_id, new_date, notify=False)
        return True

    def save_date_edit(self):
        selection = self.view.selected_exam_date
        if not selection:
            _show_msg("warning", "Nessuna Data", "Seleziona prima una data nella tabella da modificare.")
            return
        new_date = self.view.input_section.get_date()
        self.save_direct_date_edit(
            selection.exam_id,
            selection.subject,
            selection.date_text,
            new_date,
        )

    @staticmethod
    def show_date_edit_error(result):
        messages = {
            ExamResult.EMPTY: ("warning", "Campo Vuoto", "Inserisci la nuova data nel campo Data Appello."),
            ExamResult.INVALID_DATE: ("error", "Errore Data", "Formato data non valido! Usa GG-MM-AAAA"),
            ExamResult.UNCHANGED: ("info", "Nessuna Modifica", "La data selezionata e gia uguale a quella inserita."),
            ExamResult.DUPLICATE: ("warning", "Duplicato", "Questa data di appello e gia presente per questa materia!"),
        }
        message = messages.get(result)
        if not message:
            return False
        kind, title, text = message
        _show_msg(kind, title, text)
        return True

    def delete_direct_date(self, exam_id, subject, date_text):
        date_str = date_text if date_text else "non definita"
        confirmed = _ask_yes_no(
            "Conferma Cancellazione",
            f"Vuoi cancellare la data '{date_str}' per l'esame '{subject}'?",
        )
        if not confirmed:
            return False
        try:
            self.service.delete(exam_id)
            if not self.app.db.exams.has_pending_dates_for_subject(subject):
                self.service.remove_from_forecast(subject)
            self.refresh.update_table()
            self.clear_selection()
            return True
        except sqlite3.Error as error:
            _show_msg("error", "Errore", f"Errore DB: {error}")
            return False

    def delete_selected_date(self):
        selection = self.view.selected_exam_date
        if not selection:
            if self.view.selected_table_row:
                subject = self.view.selected_table_row.subject
                confirmed = _ask_yes_no(
                    "Conferma Cancellazione",
                    f"Hai selezionato l'intera materia '{subject}'. Vuoi rimuovere tutti i suoi appelli?",
                )
                if confirmed:
                    self.delete_selected_exams()
                return
            _show_msg(
                "warning",
                "Nessuna Data Selezionata",
                "Clicca su una data nella tabella per selezionarla, poi premi 'Cancella Data'.",
            )
            return
        self.delete_direct_date(selection.exam_id, selection.subject, selection.date_text)

    def open_date_edit_dialog(self, subject, exam_id, date_text):
        self.select_exam_date(subject, exam_id, date_text)
        from ui.exam_table import DateEditDialog
        parent_widget = self.view.content_frame if self.view else None
        dialog = DateEditDialog(
            parent_widget,
            subject,
            exam_id,
            date_text,
            self.save_direct_date_edit,
            self.delete_direct_date,
        )
        dialog.exec()

    def clear_selection(self):
        if self.view.input_section and self.window_manager.window_exists(
            self.view.input_section.entry_name
        ):
            self.view.input_section.clear()
            if hasattr(self.view.input_section, "clear_selection_info"):
                self.view.input_section.clear_selection_info()
        self.view.selected_table_row = None
        self.view.selected_exam_date = None
        if self.view.exam_table and hasattr(self.view.exam_table, "clear_selection_highlight"):
            self.view.exam_table.clear_selection_highlight()
