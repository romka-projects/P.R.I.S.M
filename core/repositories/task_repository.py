from calendar import monthrange
from datetime import date, datetime, timedelta

from core.date_utils import DateUtils
from core.models import TaskRecord
from core.repositories.base import BaseRepository


class TaskRepository(BaseRepository):
    VALID_RECURRENCES = ("daily", "weekly", "monthly")

    def add(self, title, subject="", due_date="", recurring_id=0):
        self._insert(title, subject, due_date, recurring_id)
        self.conn.commit()

    def _insert(self, title, subject="", due_date="", recurring_id=0):
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute(
            """
            INSERT INTO tasks (titolo, materia, scadenza, completato, created_at, ricorrente_id)
            VALUES (?, ?, ?, 0, ?, ?)
            """,
            (title, subject, due_date, created_at, recurring_id or 0),
        )

    def add_recurring(self, title, subject, start_date, frequency):
        if frequency not in self.VALID_RECURRENCES:
            self.add(title, subject, start_date)
            return 0, 1
        parsed_start = DateUtils.parse(start_date)
        if parsed_start is None:
            return 0, 0
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.conn:
            self.cursor.execute(
                """
                INSERT INTO recurring_tasks
                    (titolo, materia, data_inizio, frequenza, attiva, created_at)
                VALUES (?, ?, ?, ?, 1, ?)
                """,
                (title, subject, start_date, frequency, created_at),
            )
            recurring_id = self.cursor.lastrowid
            created = self.create_recurring_occurrences(
                recurring_id,
                title,
                subject,
                parsed_start,
                frequency,
                parsed_start + timedelta(days=90),
            )
        return recurring_id, created

    def exists(self, title, subject="", due_date=""):
        self.cursor.execute(
            "SELECT COUNT(*) FROM tasks WHERE titolo = ? AND materia = ? AND scadenza = ?",
            (title, subject, due_date),
        )
        return self.cursor.fetchone()[0] != 0

    def count_for_date(self, due_date):
        self.cursor.execute("SELECT COUNT(*) FROM tasks WHERE scadenza = ?", (due_date,))
        return self.cursor.fetchone()[0]

    def add_if_missing(self, title, subject="", due_date=""):
        if self.exists(title, subject, due_date):
            return False
        self.add(title, subject, due_date)
        return True

    def get_all(self, ensure_recurring=True):
        if ensure_recurring:
            self.ensure_recurring_until(date.today() + timedelta(days=90))
        self.cursor.execute("""
            SELECT id, titolo, materia, scadenza, completato FROM tasks
            ORDER BY completato, created_at
        """)
        return [TaskRecord(row[0], row[1], row[2], row[3], bool(row[4])) for row in self.cursor.fetchall()]

    def get_for_tracker(self, ensure_recurring=True):
        if ensure_recurring:
            self.ensure_recurring_until(date.today() + timedelta(days=90))
        self.cursor.execute("""
            SELECT tasks.id, tasks.titolo, tasks.materia, tasks.scadenza, tasks.completato,
                   COALESCE(tasks.ricorrente_id, 0), COALESCE(recurring_tasks.frequenza, '')
            FROM tasks LEFT JOIN recurring_tasks ON recurring_tasks.id = tasks.ricorrente_id
            ORDER BY tasks.completato, tasks.created_at
        """)
        return [
            TaskRecord(row[0], row[1], row[2], row[3], bool(row[4]), row[5], row[6])
            for row in self.cursor.fetchall()
        ]

    def ensure_recurring_until(self, until_date):
        parsed_until = DateUtils.parse(until_date)
        if parsed_until is None:
            return 0
        self.cursor.execute("""
            SELECT id, titolo, materia, data_inizio, frequenza
            FROM recurring_tasks WHERE attiva = 1
        """)
        recurring_tasks = self.cursor.fetchall()
        created = 0
        with self.conn:
            for recurring_id, title, subject, start_date, frequency in recurring_tasks:
                parsed_start = DateUtils.parse(start_date)
                if parsed_start is not None:
                    created += self.create_recurring_occurrences(
                        recurring_id,
                        title,
                        subject,
                        parsed_start,
                        frequency,
                        parsed_until,
                    )
        return created

    def create_recurring_occurrences(self, recurring_id, title, subject, start_date, frequency, until_date):
        self.cursor.execute(
            "SELECT scadenza FROM recurring_task_skips WHERE ricorrente_id = ?",
            (recurring_id,),
        )
        skips = {row[0] for row in self.cursor.fetchall()}

        self.cursor.execute(
            "SELECT scadenza FROM tasks WHERE ricorrente_id = ?",
            (recurring_id,),
        )
        existing_recurring = {row[0] for row in self.cursor.fetchall()}

        self.cursor.execute(
            "SELECT scadenza FROM tasks WHERE titolo = ? AND materia = ?",
            (title, subject),
        )
        existing_titled = {row[0] for row in self.cursor.fetchall()}

        created = 0
        for occurrence_date in self.iter_recurring_dates(start_date, frequency, until_date):
            due_date = DateUtils.format(occurrence_date)
            if due_date in skips or due_date in existing_recurring or due_date in existing_titled:
                continue
            self._insert(title, subject, due_date, recurring_id)
            existing_recurring.add(due_date)
            existing_titled.add(due_date)
            created += 1
        return created

    @staticmethod
    def iter_recurring_dates(start_date, frequency, until_date):
        index = 0
        current_date = start_date
        while current_date <= until_date:
            yield current_date
            index += 1
            if frequency == "daily":
                current_date = start_date + timedelta(days=index)
            elif frequency == "weekly":
                current_date = start_date + timedelta(days=index * 7)
            elif frequency == "monthly":
                current_date = TaskRepository.add_months(start_date, index)
            else:
                break

    @staticmethod
    def add_months(value, months):
        month_index = value.month - 1 + months
        year = value.year + month_index // 12
        month = month_index % 12 + 1
        day = min(value.day, monthrange(year, month)[1])
        return date(year, month, day)

    def recurring_occurrence_exists(self, recurring_id, due_date):
        self.cursor.execute(
            "SELECT COUNT(*) FROM tasks WHERE ricorrente_id = ? AND scadenza = ?",
            (recurring_id, due_date),
        )
        return self.cursor.fetchone()[0] != 0

    def skip_exists(self, recurring_id, due_date):
        self.cursor.execute(
            "SELECT COUNT(*) FROM recurring_task_skips WHERE ricorrente_id = ? AND scadenza = ?",
            (recurring_id, due_date),
        )
        return self.cursor.fetchone()[0] != 0

    def set_completed(self, task_id, completed=True):
        completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if completed else ""
        self.cursor.execute(
            "UPDATE tasks SET completato = ?, completed_at = ? WHERE id = ?",
            (int(completed), completed_at, task_id),
        )
        self.conn.commit()

    def update(self, task_id, title, subject, due_date):
        self.cursor.execute(
            "UPDATE tasks SET titolo = ?, materia = ?, scadenza = ? WHERE id = ?",
            (title, subject, due_date, task_id),
        )
        self.conn.commit()

    def get_recurring_info(self, task_id):
        self.cursor.execute(
            "SELECT COALESCE(ricorrente_id, 0), scadenza FROM tasks WHERE id = ?",
            (task_id,),
        )
        return self.cursor.fetchone()

    def delete(self, task_id):
        recurring_info = self.get_recurring_info(task_id)
        with self.conn:
            if recurring_info and recurring_info[0]:
                self.cursor.execute(
                    """
                    INSERT OR IGNORE INTO recurring_task_skips
                        (ricorrente_id, scadenza) VALUES (?, ?)
                    """,
                    (recurring_info[0], recurring_info[1]),
                )
            self.cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    def delete_recurring_series(self, recurring_id):
        self.cursor.execute("UPDATE recurring_tasks SET attiva = 0 WHERE id = ?", (recurring_id,))
        self.cursor.execute(
            "DELETE FROM tasks WHERE ricorrente_id = ? AND completato = 0", (recurring_id,)
        )
        self.conn.commit()
