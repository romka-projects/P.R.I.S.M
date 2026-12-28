import sqlite3
from pathlib import Path

from core.database_backup import DatabaseBackupManager
from core.repositories import (
    ExamRepository,
    SettingsRepository,
    StudyPlanRepository,
    TaskRepository,
)
from core.migrations import MigrationManager


class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            self.db_path = str((Path(__file__).resolve().parent.parent / "esami.db").resolve())
        else:
            self.db_path = str(Path(db_path).resolve())
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.setup_database()
        MigrationManager(self.conn).apply()
        self.exams = ExamRepository(self.conn)
        self.study_plans = StudyPlanRepository(self.conn)
        self.settings = SettingsRepository(self.conn)
        self.tasks = TaskRepository(self.conn)
        self.backups = DatabaseBackupManager(self)

    def setup_database(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS esami (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            data TEXT NOT NULL,
            fatto INTEGER DEFAULT 0
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS piani_studi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_piano TEXT NOT NULL,
            anno INTEGER NOT NULL,
            materia TEXT NOT NULL,
            cfu INTEGER DEFAULT 0,
            UNIQUE(nome_piano, anno, materia)
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS esami_previsione (
            nome TEXT PRIMARY KEY
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS attivita_extra (
            nome_piano TEXT NOT NULL,
            nome TEXT NOT NULL,
            cfu INTEGER DEFAULT 0,
            UNIQUE(nome_piano, nome)
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titolo TEXT NOT NULL,
            materia TEXT DEFAULT '',
            scadenza TEXT DEFAULT '',
            completato INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            ricorrente_id INTEGER DEFAULT 0
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS recurring_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titolo TEXT NOT NULL,
            materia TEXT DEFAULT '',
            data_inizio TEXT NOT NULL,
            frequenza TEXT NOT NULL,
            attiva INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS recurring_task_skips (
            ricorrente_id INTEGER NOT NULL,
            scadenza TEXT NOT NULL,
            PRIMARY KEY (ricorrente_id, scadenza)
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """)
        self.ensure_piani_studi_columns()
        self.ensure_task_columns()
        self.remove_duplicate_exams()
        self.seed_default_study_plan()
        self.seed_extra_credit_items()
        self.sync_pending_exams_to_forecast()

    def sync_pending_exams_to_forecast(self):
        self.cursor.execute("SELECT value FROM app_settings WHERE key = 'forecast_initialized'")
        if self.cursor.fetchone():
            return
        self.cursor.execute("""
            INSERT OR IGNORE INTO esami_previsione (nome)
            SELECT DISTINCT nome FROM esami
            WHERE fatto = 0 AND nome NOT IN (SELECT DISTINCT nome FROM esami WHERE fatto = 1)
        """)
        self.cursor.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES ('forecast_initialized', '1')")
        self.conn.commit()

    def ensure_piani_studi_columns(self):
        self.cursor.execute("PRAGMA table_info(piani_studi)")
        columns = {row[1] for row in self.cursor.fetchall()}
        if "cfu" not in columns:
            self.cursor.execute("ALTER TABLE piani_studi ADD COLUMN cfu INTEGER DEFAULT 0")
            self.conn.commit()

    def ensure_task_columns(self):
        self.cursor.execute("PRAGMA table_info(tasks)")
        columns = {row[1] for row in self.cursor.fetchall()}
        if "ricorrente_id" not in columns:
            self.cursor.execute("ALTER TABLE tasks ADD COLUMN ricorrente_id INTEGER DEFAULT 0")
            self.conn.commit()

    def remove_duplicate_exams(self):
        self.cursor.execute("""
        DELETE FROM esami
        WHERE id NOT IN (
            SELECT MIN(id)
            FROM esami
            GROUP BY nome, data, fatto
        )
        """)
        self.conn.commit()

    def seed_default_study_plan(self):
        self.cursor.execute("SELECT COUNT(*) FROM piani_studi WHERE nome_piano = 'Triennale'")
        if self.cursor.fetchone()[0] != 0:
            return

        subjects = [
            (1, "Botanica ed elementi di botanica sistematica"), (1, "Chimica generale"),
            (1, "Citologia e istologia"), (1, "Fisica"), (1, "Informatica"), (1, "Matematica"),
            (1, "Zoologia"), (2, "Antropologia"), (2, "Biochimica"), (2, "Bioetica"),
            (2, "Biologia molecolare"), (2, "Chimica organica"), (2, "Ecologia"),
            (2, "Genetica"), (2, "Inglese"), (2, "Microbiologia"), (2, "Nanotecnologia"),
            (3, "Anatomia umana"), (3, "Bioinformatica"), (3, "Geomorfologia"),
            (3, "Fisiologia generale"), (3, "Fisiologia vegetale"), (3, "Igiene"),
            (3, "Immunologia con fondamenti di patologia generale"),
            (3, "Metodologie chimico-fisiche applicate alla biologia"),
        ]

        for year, subject in subjects:
            self.cursor.execute(
                "INSERT INTO piani_studi (nome_piano, anno, materia) VALUES (?, ?, ?)",
                ("Triennale", year, subject),
            )
        self.conn.commit()

    def seed_extra_credit_items(self):
        for item_name in ("Tirocinio", "Tesi"):
            self.cursor.execute(
                "INSERT OR IGNORE INTO attivita_extra (nome_piano, nome, cfu) VALUES (?, ?, 0)",
                ("Triennale", item_name),
            )
        self.conn.commit()

    def create_backup(self, backup_dir=None, max_backups=DatabaseBackupManager.DEFAULT_MAX_BACKUPS):
        return self.backups.create_backup(backup_dir=backup_dir, max_backups=max_backups)

    def create_daily_backup(
        self,
        backup_dir=None,
        max_backups=DatabaseBackupManager.DEFAULT_MAX_BACKUPS,
    ):
        return self.backups.create_daily_backup(
            backup_dir=backup_dir,
            max_backups=max_backups,
        )

    def list_backups(self, backup_dir=None):
        return self.backups.list_backups(backup_dir=backup_dir)

    def export_database(self, destination_path):
        return self.backups.export_database(destination_path)

    def import_database(
        self,
        source_path,
        backup_dir=None,
        max_backups=DatabaseBackupManager.DEFAULT_MAX_BACKUPS,
    ):
        return self.backups.import_database(
            source_path,
            backup_dir=backup_dir,
            max_backups=max_backups,
        )

    def close(self):
        self.conn.close()
