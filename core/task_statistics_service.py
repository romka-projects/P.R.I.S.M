class TaskStatisticsService:
    """Builds task analytics without mixing reporting logic into persistence APIs."""

    def __init__(self, database):
        self.connection = database.conn

    def get_statistics(self):
        cursor = self.connection.cursor()
        total = cursor.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        completed = cursor.execute(
            "SELECT COUNT(*) FROM tasks WHERE completato = 1"
        ).fetchone()[0]
        by_subject = cursor.execute(
            """
            SELECT CASE WHEN TRIM(materia) = '' THEN 'Senza materia' ELSE materia END,
                   COUNT(*), SUM(completato)
            FROM tasks GROUP BY materia ORDER BY COUNT(*) DESC
            """
        ).fetchall()
        by_weekday = cursor.execute(
            """
            SELECT strftime('%w', substr(scadenza, 7, 4) || '-' ||
                substr(scadenza, 4, 2) || '-' || substr(scadenza, 1, 2)),
                COUNT(*), SUM(completato)
            FROM tasks WHERE scadenza != '' GROUP BY 1
            """
        ).fetchall()
        by_month = cursor.execute(
            """
            SELECT substr(completed_at, 1, 7), COUNT(*)
            FROM tasks WHERE completato = 1 AND completed_at != ''
            GROUP BY 1 ORDER BY 1 DESC LIMIT 6
            """
        ).fetchall()
        completed_dates = [
            row[0]
            for row in cursor.execute(
                """
                SELECT DISTINCT substr(completed_at, 1, 10)
                FROM tasks WHERE completato = 1 AND completed_at != ''
                ORDER BY 1 DESC
                """
            ).fetchall()
        ]
        return {
            "total": total,
            "completed": completed,
            "subjects": by_subject,
            "weekdays": by_weekday,
            "months": by_month,
            "completed_dates": completed_dates,
        }
