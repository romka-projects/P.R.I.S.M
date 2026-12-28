from datetime import date, datetime
import json
from pathlib import Path
import sqlite3
from typing import List, Optional, Union

from core.migrations import MigrationManager

EXPORT_FORMAT_VERSION = 1
REQUIRED_DB_TABLES = ("esami", "piani_studi", "tasks")
JSON_EXPORT_TABLES = (
    "esami",
    "piani_studi",
    "esami_previsione",
    "attivita_extra",
    "tasks",
    "recurring_tasks",
    "recurring_task_skips",
    "app_settings",
)


class DatabaseBackupManager:
    """Handles atomic SQLite backups, retention rotation, and DB/JSON export & import."""

    DEFAULT_MAX_BACKUPS = 10

    def __init__(self, db_manager):
        self.db_manager = db_manager

    @property
    def db_path(self) -> Path:
        return Path(self.db_manager.db_path)

    def default_backup_dir(self) -> Path:
        return self.db_path.parent / "backups"

    def create_backup(
        self,
        backup_dir: Optional[Union[str, Path]] = None,
        max_backups: int = DEFAULT_MAX_BACKUPS,
        timestamp: Optional[datetime] = None,
    ) -> Path:
        target_dir = Path(backup_dir) if backup_dir is not None else self.default_backup_dir()
        target_dir.mkdir(parents=True, exist_ok=True)

        now = timestamp or datetime.now()
        stem = self.db_path.stem or "esami"
        stamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        target_path = self._unique_backup_path(target_dir, stem, stamp)

        self._backup_sqlite_to_file(target_path)
        self.prune_backups(target_dir, max_backups=max_backups, prefix=stem)
        return target_path

    def create_daily_backup(
        self,
        backup_dir: Optional[Union[str, Path]] = None,
        max_backups: int = DEFAULT_MAX_BACKUPS,
        today: Optional[date] = None,
    ) -> Optional[Path]:
        target_dir = Path(backup_dir) if backup_dir is not None else self.default_backup_dir()
        stem = self.db_path.stem or "esami"
        day_str = (today or date.today()).strftime("%Y-%m-%d")

        if target_dir.exists() and any(target_dir.glob(f"{stem}_{day_str}_*.db")):
            return None

        return self.create_backup(backup_dir=target_dir, max_backups=max_backups)

    def list_backups(
        self,
        backup_dir: Optional[Union[str, Path]] = None,
        prefix: Optional[str] = None,
    ) -> List[Path]:
        target_dir = Path(backup_dir) if backup_dir is not None else self.default_backup_dir()
        if not target_dir.exists():
            return []
        stem = prefix or self.db_path.stem or "esami"
        files = [path for path in target_dir.glob(f"{stem}_*.db") if path.is_file()]
        files.sort(key=lambda path: (path.stat().st_mtime, path.name), reverse=True)
        return files

    def prune_backups(
        self,
        backup_dir: Optional[Union[str, Path]] = None,
        max_backups: int = DEFAULT_MAX_BACKUPS,
        prefix: Optional[str] = None,
    ) -> List[Path]:
        if max_backups is None or max_backups <= 0:
            return []
        backups = self.list_backups(backup_dir=backup_dir, prefix=prefix)
        removed = []
        for old_file in backups[max_backups:]:
            try:
                old_file.unlink()
                removed.append(old_file)
            except OSError:
                continue
        return removed

    def export_database(self, destination_path: Union[str, Path]) -> Path:
        target_path = Path(destination_path)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        if target_path.suffix.lower() == ".json":
            self._export_json(target_path)
        else:
            self._backup_sqlite_to_file(target_path)
        return target_path

    def import_database(
        self,
        source_path: Union[str, Path],
        backup_dir: Optional[Union[str, Path]] = None,
        max_backups: int = DEFAULT_MAX_BACKUPS,
    ) -> Path:
        src = Path(source_path)
        if not src.is_file():
            raise FileNotFoundError(f"File di backup non trovato: {src}")

        is_json = src.suffix.lower() == ".json"
        if is_json:
            payload = self._load_and_validate_json(src)
        else:
            self._validate_sqlite_file(src)

        safety_backup = self.create_backup(backup_dir=backup_dir, max_backups=max_backups)

        if is_json:
            self._import_json_payload(payload)
        else:
            self._restore_sqlite_file(src)

        self.db_manager.setup_database()
        MigrationManager(self.db_manager.conn).apply()
        return safety_backup

    @staticmethod
    def _unique_backup_path(target_dir: Path, stem: str, stamp: str) -> Path:
        candidate = target_dir / f"{stem}_{stamp}.db"
        counter = 1
        while candidate.exists():
            candidate = target_dir / f"{stem}_{stamp}_{counter:02d}.db"
            counter += 1
        return candidate

    def _backup_sqlite_to_file(self, target_path: Path) -> None:
        self.db_manager.conn.commit()
        temp_path = target_path.with_suffix(target_path.suffix + ".tmp")
        dest_conn = sqlite3.connect(str(temp_path))
        try:
            self.db_manager.conn.backup(dest_conn)
            dest_conn.commit()
        except Exception:
            dest_conn.close()
            if temp_path.exists():
                temp_path.unlink()
            raise
        else:
            dest_conn.close()
            temp_path.replace(target_path)

    def _validate_sqlite_file(self, source_path: Path) -> None:
        try:
            src_conn = sqlite3.connect(str(source_path))
            try:
                cursor = src_conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
                tables = {row[0] for row in cursor.fetchall()}
            finally:
                src_conn.close()
        except sqlite3.DatabaseError as exc:
            raise ValueError("Il file selezionato non è un database SQLite valido.") from exc

        missing = [name for name in REQUIRED_DB_TABLES if name not in tables]
        if missing:
            raise ValueError(
                f"Il database selezionato non è compatibile con P.R.I.S.M. "
                f"(tabelle mancanti: {', '.join(missing)})."
            )

    def _restore_sqlite_file(self, source_path: Path) -> None:
        src_conn = sqlite3.connect(str(source_path))
        try:
            src_conn.backup(self.db_manager.conn)
            self.db_manager.conn.commit()
        finally:
            src_conn.close()

    def _export_json(self, target_path: Path) -> None:
        tables_data = {}
        for table in JSON_EXPORT_TABLES:
            cursor = self.db_manager.conn.execute(f"SELECT * FROM {table}")
            columns = [col[0] for col in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
            tables_data[table] = rows

        payload = {
            "app": "P.R.I.S.M.",
            "format_version": EXPORT_FORMAT_VERSION,
            "exported_at": datetime.now().isoformat(timespec="seconds"),
            "tables": tables_data,
        }
        temp_path = target_path.with_suffix(target_path.suffix + ".tmp")
        temp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temp_path.replace(target_path)

    def _load_and_validate_json(self, source_path: Path) -> dict:
        try:
            payload = json.loads(source_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("Il file JSON selezionato non è leggibile o non è valido.") from exc

        if not isinstance(payload, dict) or not isinstance(payload.get("tables"), dict):
            raise ValueError("Il file JSON non contiene un export P.R.I.S.M. valido.")

        tables = payload["tables"]
        missing = [name for name in REQUIRED_DB_TABLES if name not in tables]
        if missing:
            raise ValueError(
                f"Export JSON incompleto (tabelle mancanti: {', '.join(missing)})."
            )
        return payload

    def _import_json_payload(self, payload: dict) -> None:
        tables = payload["tables"]
        with self.db_manager.conn:
            for table in JSON_EXPORT_TABLES:
                if table not in tables:
                    continue
                valid_columns = {
                    row[1]
                    for row in self.db_manager.conn.execute(f"PRAGMA table_info({table})")
                }
                self.db_manager.conn.execute(f"DELETE FROM {table}")
                for record in tables[table]:
                    if not isinstance(record, dict):
                        continue
                    cols = [col for col in record.keys() if col in valid_columns]
                    if not cols:
                        continue
                    placeholders = ", ".join("?" for _ in cols)
                    col_list = ", ".join(cols)
                    values = [record[col] for col in cols]
                    self.db_manager.conn.execute(
                        f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})",
                        values,
                    )
