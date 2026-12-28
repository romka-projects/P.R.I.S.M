from collections import defaultdict

from core.repositories.base import BaseRepository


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
