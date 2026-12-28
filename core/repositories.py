from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime, timedelta

from core.date_utils import DateUtils
from core.models import ExamRecord, TaskRecord


class BaseRepository:
    def __init__(self, connection):
        self.conn = connection
        self.cursor = connection.cursor()


class ExamRepository(BaseRepository):
    def get_states(self):
        self.cursor.execute("SELECT nome, MAX(fatto) FROM esami GROUP BY nome")
        return {row[0]: row[1] for row in self.cursor.fetchall()}

    def get_summary(self):
        done = self.count_completed()
        self.cursor.execute("""
            SELECT COUNT(DISTINCT nome)
            FROM esami
            WHERE fatto = 0 AND nome NOT IN (SELECT nome FROM esami WHERE fatto = 1)
        """)
        return done, self.cursor.fetchone()[0]

    def get_pending(self):
        self.cursor.execute("""
            SELECT id, nome, data FROM esami
            WHERE fatto = 0 AND nome NOT IN (SELECT nome FROM esami WHERE fatto = 1)
            ORDER BY id
        """)
        return [ExamRecord(*row) for row in self.cursor.fetchall()]

    def add(self, subject, exam_date):
        if exam_date:
            self.cursor.execute(
                "SELECT id FROM esami WHERE nome = ? AND data = '' AND fatto = 0",
                (subject,),
            )
            undated_exam = self.cursor.fetchone()
            if undated_exam:
                if self.has_pending_date(subject, exam_date):
                    return "duplicate"
                self.cursor.execute(
                    "UPDATE esami SET data = ? WHERE id = ?",
                    (exam_date, undated_exam[0]),
                )
                self.conn.commit()
                return "ok"
        self.cursor.execute("SELECT COUNT(*) FROM esami WHERE nome = ? AND fatto = 0", (subject,))
        if self.cursor.fetchone()[0] >= 4:
            return "limit"
        if self.has_pending_date(subject, exam_date):
            return "duplicate"
        self.cursor.execute(
            "INSERT INTO esami (nome, data, fatto) VALUES (?, ?, 0)",
            (subject, exam_date),
        )
        self.conn.commit()
        return "ok"

    def has_pending_date(self, subject, exam_date, excluded_id=None):
        query = "SELECT COUNT(*) FROM esami WHERE nome = ? AND data = ? AND fatto = 0"
        params = [subject, exam_date]
        if excluded_id is not None:
            query += " AND id != ?"
            params.append(excluded_id)
        self.cursor.execute(query, params)
        return self.cursor.fetchone()[0] != 0

    def mark_done_by_ids(self, exam_ids):
        self.cursor.executemany(
            "UPDATE esami SET fatto = 1 WHERE id = ?",
            ((exam_id,) for exam_id in exam_ids),
        )
        self.conn.commit()

    def mark_done_by_subject(self, subject):
        self.cursor.execute("SELECT id FROM esami WHERE nome = ? AND fatto = 0", (subject,))
        row = self.cursor.fetchone()
        if row:
            self.cursor.execute("UPDATE esami SET fatto = 1 WHERE id = ?", (row[0],))
        else:
            self.cursor.execute(
                "INSERT INTO esami (nome, data, fatto) VALUES (?, ?, 1)",
                (subject, DateUtils.today_text()),
            )
        self.conn.commit()

    def delete_many(self, exam_ids):
        self.cursor.executemany(
            "DELETE FROM esami WHERE id = ?",
            ((exam_id,) for exam_id in exam_ids),
        )
        self.conn.commit()

    def update_date(self, exam_id, subject, new_date):
        if self.has_pending_date(subject, new_date, excluded_id=exam_id):
            return "duplicate"
        self.cursor.execute("UPDATE esami SET data = ? WHERE id = ?", (new_date, exam_id))
        self.conn.commit()
        return "ok"

    def delete(self, exam_id):
        self.cursor.execute("DELETE FROM esami WHERE id = ?", (exam_id,))
        self.conn.commit()

    def count_completed(self):
        self.cursor.execute("SELECT COUNT(DISTINCT nome) FROM esami WHERE fatto = 1")
        return self.cursor.fetchone()[0]

    def add_forecast(self, subject):
        self.cursor.execute("INSERT OR IGNORE INTO esami_previsione (nome) VALUES (?)", (subject,))
        self.conn.commit()

    def remove_forecast(self, subject):
        self.cursor.execute("DELETE FROM esami_previsione WHERE nome = ?", (subject,))
        self.conn.commit()

    def has_pending_dates_for_subject(self, subject):
        self.cursor.execute(
            "SELECT COUNT(*) FROM esami WHERE nome = ? AND fatto = 0",
            (subject,),
        )
        return self.cursor.fetchone()[0] > 0

    def count_forecast(self):
        self.cursor.execute("""
            SELECT COUNT(*) FROM esami_previsione
            WHERE nome COLLATE NOCASE NOT IN (SELECT DISTINCT nome COLLATE NOCASE FROM esami WHERE fatto = 1)
        """)
        return self.cursor.fetchone()[0]

    def clear_all_forecast(self):
        self.cursor.execute("DELETE FROM esami_previsione")
        self.conn.commit()

    def count_all_forecast_records(self):
        self.cursor.execute("SELECT COUNT(*) FROM esami_previsione")
        return self.cursor.fetchone()[0]


class StudyPlanRepository(BaseRepository):
    def load(self):
        self.cursor.execute("SELECT nome_piano, anno, materia FROM piani_studi ORDER BY anno, materia")
        plans = defaultdict(list)
        for name, year, subject in self.cursor.fetchall():
            while len(plans[name]) < year:
                plans[name].append([])
            plans[name][year - 1].append(subject)
        return plans

    def load_items(self):
        self.cursor.execute("SELECT nome_piano, anno, materia, cfu FROM piani_studi ORDER BY anno, materia")
        plans = defaultdict(list)
        for name, year, subject, cfu in self.cursor.fetchall():
            while len(plans[name]) < year:
                plans[name].append([])
            plans[name][year - 1].append({"year": year, "subject": subject, "cfu": cfu or 0})
        return plans

    def get_extra_credit_items(self, plan_name="Triennale"):
        self.cursor.execute(
            """
            SELECT nome, cfu FROM attivita_extra
            WHERE nome_piano = ?
            ORDER BY CASE nome WHEN 'Tirocinio' THEN 1 WHEN 'Tesi' THEN 2 ELSE 3 END, nome
            """,
            (plan_name,),
        )
        return [{"name": row[0], "cfu": row[1] or 0} for row in self.cursor.fetchall()]

    def count_subjects(self, plan_name="Triennale"):
        self.cursor.execute(
            "SELECT COUNT(DISTINCT materia) FROM piani_studi WHERE nome_piano = ?",
            (plan_name,),
        )
        return self.cursor.fetchone()[0]

    def get_subject_cfu(self, subject, plan_name="Triennale"):
        self.cursor.execute(
            "SELECT COALESCE(MAX(cfu), 0) FROM piani_studi WHERE nome_piano = ? AND materia = ?",
            (plan_name, subject),
        )
        return self.cursor.fetchone()[0]

    def update_subject_cfu(self, plan_name, year, subject, cfu):
        self.cursor.execute(
            "UPDATE piani_studi SET cfu = ? WHERE nome_piano = ? AND anno = ? AND materia = ?",
            (cfu, plan_name, year, subject),
        )
        self.conn.commit()

    def update_extra_cfu(self, plan_name, name, cfu):
        self.cursor.execute(
            "INSERT OR IGNORE INTO attivita_extra (nome_piano, nome, cfu) VALUES (?, ?, 0)",
            (plan_name, name),
        )
        self.cursor.execute(
            "UPDATE attivita_extra SET cfu = ? WHERE nome_piano = ? AND nome = ?",
            (cfu, plan_name, name),
        )
        self.conn.commit()

    def get_cfu_summary(self, plan_name="Triennale"):
        self.cursor.execute(
            "SELECT COALESCE(SUM(cfu), 0) FROM piani_studi WHERE nome_piano = ?",
            (plan_name,),
        )
        subject_total = self.cursor.fetchone()[0]
        self.cursor.execute(
            "SELECT COALESCE(SUM(cfu), 0) FROM attivita_extra WHERE nome_piano = ?",
            (plan_name,),
        )
        extra_total = self.cursor.fetchone()[0]
        self.cursor.execute(
            """
            SELECT COALESCE(SUM(cfu), 0) FROM piani_studi
            WHERE nome_piano = ? AND materia IN (SELECT DISTINCT nome FROM esami WHERE fatto = 1)
            """,
            (plan_name,),
        )
        subject_completed = self.cursor.fetchone()[0]
        self.cursor.execute(
            """
            SELECT COALESCE(SUM(cfu), 0) FROM attivita_extra
            WHERE nome_piano = ? AND nome IN (SELECT DISTINCT nome FROM esami WHERE fatto = 1)
            """,
            (plan_name,),
        )
        extra_completed = self.cursor.fetchone()[0]
        return subject_completed + extra_completed, subject_total + extra_total

    def get_completed_cfu_by_year(self, plan_name="Triennale"):
        self.cursor.execute(
            """
            SELECT anno, COALESCE(SUM(cfu), 0) FROM piani_studi
            WHERE nome_piano = ? AND materia IN (SELECT DISTINCT nome FROM esami WHERE fatto = 1)
            GROUP BY anno ORDER BY anno
            """,
            (plan_name,),
        )
        return {row[0]: row[1] for row in self.cursor.fetchall()}

    def get_completed_extra_cfu(self, plan_name="Triennale"):
        self.cursor.execute(
            """
            SELECT COALESCE(SUM(cfu), 0) FROM attivita_extra
            WHERE nome_piano = ? AND nome IN (SELECT DISTINCT nome FROM esami WHERE fatto = 1)
            """,
            (plan_name,),
        )
        return self.cursor.fetchone()[0]

    def get_forecast_cfu(self, plan_name="Triennale"):
        forecast_subjects = """
            SELECT nome COLLATE NOCASE FROM esami_previsione
            WHERE nome COLLATE NOCASE NOT IN (SELECT DISTINCT nome COLLATE NOCASE FROM esami WHERE fatto = 1)
        """
        self.cursor.execute(
            f"""
            SELECT COALESCE(SUM(cfu), 0) FROM piani_studi
            WHERE nome_piano = ? AND materia COLLATE NOCASE IN ({forecast_subjects})
            """,
            (plan_name,),
        )
        subject_forecast = self.cursor.fetchone()[0]
        self.cursor.execute(
            f"""
            SELECT COALESCE(SUM(cfu), 0) FROM attivita_extra
            WHERE nome_piano = ? AND nome COLLATE NOCASE IN ({forecast_subjects})
            """,
            (plan_name,),
        )
        extra_forecast = self.cursor.fetchone()[0]
        return subject_forecast + extra_forecast


class SettingsRepository(BaseRepository):
    def get(self, key, default=""):
        self.cursor.execute("SELECT value FROM app_settings WHERE key = ?", (key,))
        row = self.cursor.fetchone()
        return row[0] if row else default

    def set(self, key, value):
        self.cursor.execute(
            """
            INSERT OR REPLACE INTO app_settings (key, value)
            VALUES (?, ?)
            """,
            (key, value),
        )
        self.conn.commit()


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
