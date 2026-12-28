from typing import Callable, Dict


class MigrationManager:
    """Applies small, ordered SQLite schema upgrades."""

    def __init__(self, connection):
        self.connection = connection
        self.cursor = connection.cursor()
        self.migrations: Dict[int, Callable[[], None]] = {
            1: self._add_task_completion_date,
            2: self._add_performance_indexes,
        }

    def apply(self) -> None:
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS schema_version "
            "(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        applied = {
            row[0] for row in self.cursor.execute("SELECT version FROM schema_version")
        }
        with self.connection:
            for version, migration in sorted(self.migrations.items()):
                if version in applied:
                    continue
                migration()
                self.cursor.execute(
                    "INSERT INTO schema_version (version) VALUES (?)", (version,)
                )

    def _add_task_completion_date(self) -> None:
        columns = {
            row[1] for row in self.cursor.execute("PRAGMA table_info(tasks)")
        }
        if "completed_at" not in columns:
            self.cursor.execute("ALTER TABLE tasks ADD COLUMN completed_at TEXT DEFAULT ''")

    def _add_performance_indexes(self) -> None:
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(scadenza)"
        )
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_tasks_subject ON tasks(materia)"
        )
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exams_date ON esami(data)"
        )
