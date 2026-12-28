from datetime import datetime
from pathlib import Path
from PySide6.QtWidgets import QFileDialog, QMessageBox


class DataController:
    """Coordinates user-facing database backup, export, and import workflows."""

    def __init__(self, app):
        self.app = app

    def create_quick_backup(self):
        try:
            backup_path = self.app.db.create_backup()
        except Exception as exc:
            self.app.logger.exception("Backup manuale fallito")
            QMessageBox.critical(
                self.app.root,
                "Errore backup",
                f"Impossibile creare il backup del database:\n{exc}",
            )
            return None

        QMessageBox.information(
            self.app.root,
            "Backup creato",
            f"Backup salvato con successo in:\n{backup_path}",
        )
        return backup_path

    def export_database(self):
        default_name = f"prism_backup_{datetime.now().strftime('%Y-%m-%d')}.db"
        default_dir = str(Path(self.app.db.db_path).parent / default_name)
        file_path, _ = QFileDialog.getSaveFileName(
            self.app.root,
            "Esporta database P.R.I.S.M.",
            default_dir,
            "Database SQLite (*.db);;Export JSON (*.json)",
        )
        if not file_path:
            return None

        try:
            exported = self.app.db.export_database(file_path)
        except Exception as exc:
            self.app.logger.exception("Export database fallito")
            QMessageBox.critical(
                self.app.root,
                "Errore export",
                f"Impossibile esportare il database:\n{exc}",
            )
            return None

        QMessageBox.information(
            self.app.root,
            "Export completato",
            f"Dati esportati correttamente in:\n{exported}",
        )
        return exported

    def import_database(self):
        start_dir = str(self.app.db.backups.default_backup_dir())
        if not Path(start_dir).exists():
            start_dir = str(Path(self.app.db.db_path).parent)

        file_path, _ = QFileDialog.getOpenFileName(
            self.app.root,
            "Importa backup P.R.I.S.M.",
            start_dir,
            "Backup P.R.I.S.M. (*.db *.json);;Database SQLite (*.db);;Export JSON (*.json)",
        )
        if not file_path:
            return False

        reply = QMessageBox.question(
            self.app.root,
            "Conferma importazione",
            "L'importazione sostituirà tutti i dati attuali con quelli del file selezionato:\n"
            f"{Path(file_path).name}\n\n"
            "Prima di procedere verrà comunque creato automaticamente un backup di sicurezza.\n"
            "Vuoi continuare?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return False

        try:
            safety_backup = self.app.db.import_database(file_path)
        except Exception as exc:
            self.app.logger.exception("Import database fallito")
            QMessageBox.critical(
                self.app.root,
                "Errore importazione",
                f"Impossibile importare il file selezionato:\n{exc}",
            )
            return False

        self.app.refresh.update_table()
        QMessageBox.information(
            self.app.root,
            "Importazione completata",
            "Database importato con successo.\n"
            f"Backup di sicurezza salvato in:\n{safety_backup}",
        )
        return True
