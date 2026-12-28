from core.date_utils import DateUtils
from core.models import ExamRecord
from core.repositories.base import BaseRepository

PENDING_UNCOMPLETED_WHERE_SQL = (
    "fatto = 0 AND nome NOT IN (SELECT nome FROM esami WHERE fatto = 1)"
)
ACTIVE_FORECAST_WHERE_SQL = (
    "nome COLLATE NOCASE NOT IN "
    "(SELECT DISTINCT nome COLLATE NOCASE FROM esami WHERE fatto = 1)"
)


class ExamRepository(BaseRepository):
    def get_states(self):
        self.cursor.execute("SELECT nome, MAX(fatto) FROM esami GROUP BY nome")
        return {row[0]: row[1] for row in self.cursor.fetchall()}

    def get_summary(self):
        done = self.count_completed()
        self.cursor.execute(f"""
            SELECT COUNT(DISTINCT nome)
            FROM esami
            WHERE {PENDING_UNCOMPLETED_WHERE_SQL}
        """)
        return done, self.cursor.fetchone()[0]

    def get_pending(self):
        self.cursor.execute(f"""
            SELECT id, nome, data FROM esami
            WHERE {PENDING_UNCOMPLETED_WHERE_SQL}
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
        self.cursor.execute(f"""
            SELECT COUNT(*) FROM esami_previsione
            WHERE {ACTIVE_FORECAST_WHERE_SQL}
        """)
        return self.cursor.fetchone()[0]

    def clear_all_forecast(self):
        self.cursor.execute("DELETE FROM esami_previsione")
        self.conn.commit()

    def count_all_forecast_records(self):
        self.cursor.execute("SELECT COUNT(*) FROM esami_previsione")
        return self.cursor.fetchone()[0]
