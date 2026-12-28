import os
import tempfile
import unittest
from datetime import date, timedelta

from core.database_manager import DatabaseManager
from core.date_utils import DateUtils
from core.exam_service import ExamResult, ExamService
from core.progress_service import ProgressService
from task_tracker.core.study_plan import StudyPlanGenerator
from windows.task_plan_settings import TaskPlanSettings


class DateUtilsTests(unittest.TestCase):
    def test_parse_format_and_validation_share_the_same_format(self):
        parsed = DateUtils.parse("22-07-2026")

        self.assertEqual(parsed, date(2026, 7, 22))
        self.assertEqual(DateUtils.format(parsed), "22-07-2026")
        self.assertTrue(DateUtils.is_valid("22-07-2026"))
        self.assertFalse(DateUtils.is_valid("31-02-2026"))


class InMemorySettingsRepository:
    def __init__(self, value=""):
        self.value = value

    def get(self, key, default=""):
        return self.value or default

    def set(self, key, value):
        self.value = value


class TaskPlanSettingsTests(unittest.TestCase):
    HORIZONS = {"Esami futuri": 0, "Prossimi 90 giorni": 90}
    MODES = {"Completo": (21, 14, 7, 3, 1), "Compatto": (14, 7, 1)}

    def test_invalid_saved_values_fall_back_to_safe_defaults(self):
        repository = InMemorySettingsRepository(
            '{"horizon_label":"Sbagliato","mode":"Altro",'
            '"step_offsets":[14,"x",999],"selected_exam_ids":[1,"2","x"]}'
        )
        settings = TaskPlanSettings(repository, self.HORIZONS, self.MODES)

        self.assertEqual(settings.horizon_label(), "Prossimi 90 giorni")
        self.assertEqual(settings.mode(), "Completo")
        self.assertEqual(settings.step_offsets(), {14})
        self.assertEqual(settings.exam_ids(), {1, 2})

    def test_intelligent_plan_values_are_validated(self):
        repository = InMemorySettingsRepository(
            '{"difficulty":"Sbagliata","max_tasks_per_day":99,'
            '"excluded_weekdays":[0,6,9,"x"]}'
        )
        settings = TaskPlanSettings(repository, self.HORIZONS, self.MODES)

        self.assertEqual(settings.difficulty(), "Normale")
        self.assertEqual(settings.max_tasks_per_day(), 10)
        self.assertEqual(settings.excluded_weekdays(), {0, 6})


class DatabaseServiceTests(unittest.TestCase):
    def setUp(self):
        handle, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        self.db = DatabaseManager(self.db_path)
        self.exams = ExamService(self.db)

    def tearDown(self):
        self.db.close()
        os.unlink(self.db_path)

    def test_exam_service_validates_and_reports_repository_results(self):
        self.assertIs(self.exams.add("", ""), ExamResult.EMPTY)
        self.assertIs(self.exams.add("Biologia", ""), ExamResult.OK)
        undated_exam = self.db.exams.get_pending()[0]
        self.assertEqual(undated_exam.subject, "Biologia")
        self.assertIsNone(undated_exam.date)
        self.assertIs(self.exams.add("Biologia", "30-12-2099"), ExamResult.OK)
        self.assertEqual(len(self.db.exams.get_pending()), 1)
        self.assertEqual(self.db.exams.get_pending()[0].date, date(2099, 12, 30))
        self.assertIs(
            self.exams.add("Analisi", "31-02-2099"),
            ExamResult.INVALID_DATE,
        )
        self.assertIs(
            self.exams.add("Analisi", "31-12-2099"),
            ExamResult.OK,
        )
        self.assertIs(
            self.exams.add("Analisi", "31-12-2099"),
            ExamResult.DUPLICATE,
        )

        exam = next(
            exam for exam in self.db.exams.get_pending()
            if exam.subject == "Analisi"
        )
        self.assertEqual(exam.subject, "Analisi")
        self.assertEqual(exam.date, date(2099, 12, 31))
        self.assertIs(
            self.exams.update_date(
                exam.id,
                exam.subject,
                exam.date_text,
                exam.date_text,
            ),
            ExamResult.UNCHANGED,
        )

    def test_database_migrations_are_versioned(self):
        versions = {
            row[0]
            for row in self.db.conn.execute("SELECT version FROM schema_version")
        }
        columns = {
            row[1] for row in self.db.conn.execute("PRAGMA table_info(tasks)")
        }

        self.assertEqual(versions, {1, 2})
        self.assertIn("completed_at", columns)

    def test_task_can_be_edited_inline_through_repository(self):
        self.db.tasks.add("Titolo", "Materia", "22-07-2026")
        task = self.db.tasks.get_all()[0]

        self.db.tasks.update(task.id, "Nuovo titolo", "Biologia", "23-07-2026")
        updated = self.db.tasks.get_all()[0]

        self.assertEqual(updated.title, "Nuovo titolo")
        self.assertEqual(updated.subject, "Biologia")
        self.assertEqual(updated.due_date, "23-07-2026")

    def test_progress_snapshot_is_the_single_statistics_source(self):
        self.exams.add("Analisi", "31-12-2099")
        self.db.exams.add_forecast("Analisi")
        self.db.tasks.add("Leggi capitolo", "Analisi", DateUtils.today_text())

        snapshot = ProgressService(self.db).get_snapshot()

        self.assertEqual(snapshot.total_exams, 25)
        self.assertEqual(snapshot.planned_exams, 1)
        self.assertEqual(len(snapshot.today_tasks), 1)
        self.assertEqual(snapshot.pending_exams[0].subject, "Analisi")

    def test_progress_snapshot_includes_forecast_cfu(self):
        self.db.study_plans.update_subject_cfu("Triennale", 1, "Fisica", 8)
        self.exams.add("Fisica", "")

        snapshot = ProgressService(self.db).get_snapshot()

        self.assertEqual(snapshot.completed_cfu, 0)
        self.assertEqual(snapshot.planned_cfu, 8)

    def test_adding_exam_automatically_syncs_to_forecast(self):
        self.exams.add("Chimica", "15-08-2099")
        self.assertEqual(self.db.exams.count_forecast(), 1)
        self.assertTrue(self.db.exams.has_pending_dates_for_subject("Chimica"))

    def test_forecast_cfu_case_insensitive(self):
        self.db.study_plans.update_subject_cfu("Triennale", 1, "Matematica", 9)
        self.exams.add("matematica", "20-09-2099")
        self.assertEqual(self.db.study_plans.get_forecast_cfu("Triennale"), 9)

    def test_clear_all_forecast_removes_all_subjects_from_forecast(self):
        self.exams.add("Chimica", "15-08-2099")
        self.exams.add("Fisica", "18-09-2099")
        self.assertEqual(self.db.exams.count_forecast(), 2)
        self.exams.clear_all_forecast()
        self.assertEqual(self.db.exams.count_forecast(), 0)
        self.assertEqual(self.db.exams.count_all_forecast_records(), 0)

    def test_clear_all_forecast_updates_progress_snapshot(self):
        self.db.study_plans.update_subject_cfu("Triennale", 1, "Fisica", 8)
        self.exams.add("Fisica", "18-09-2099")
        snapshot_before = ProgressService(self.db).get_snapshot()
        self.assertEqual(snapshot_before.planned_cfu, 8)
        self.assertEqual(snapshot_before.planned_exams, 1)

        self.exams.clear_all_forecast()
        snapshot_after = ProgressService(self.db).get_snapshot()
        self.assertEqual(snapshot_after.planned_cfu, 0)
        self.assertEqual(snapshot_after.planned_exams, 0)

    def test_database_preserves_cleared_forecast_after_reconnect(self):
        self.exams.add("Chimica", "15-08-2099")
        self.exams.clear_all_forecast()
        self.assertEqual(self.db.exams.count_forecast(), 0)
        # Re-open db connection on the same file
        reconnected_db = DatabaseManager(self.db_path)
        self.assertEqual(reconnected_db.exams.count_forecast(), 0)
        reconnected_db.close()

    def test_study_plan_uses_exam_and_task_repositories(self):
        self.exams.add("Analisi", "31-12-2099")
        exam_id = self.db.exams.get_pending()[0].id

        created, skipped = StudyPlanGenerator(self.db).generate(
            {"selected_exam_ids": [exam_id]}
        )

        self.assertGreater(created, 0)
        self.assertEqual(skipped, 0)
        self.assertTrue(self.db.tasks.get_all())

    def test_recurring_tasks_are_created_through_task_repository(self):
        recurring_id, created = self.db.tasks.add_recurring(
            "Ripasso",
            "Analisi",
            DateUtils.today_text(),
            "weekly",
        )

        self.assertGreater(recurring_id, 0)
        self.assertGreater(created, 0)
        self.assertTrue(any(task.recurring_id == recurring_id for task in self.db.tasks.get_for_tracker()))

    def test_monthly_recurrence_preserves_end_of_month_intent(self):
        occurrences = list(
            self.db.tasks.iter_recurring_dates(
                date(2028, 1, 31), "monthly", date(2028, 3, 31)
            )
        )

        self.assertEqual(
            occurrences,
            [date(2028, 1, 31), date(2028, 2, 29), date(2028, 3, 31)],
        )

    def test_deleted_recurring_occurrence_is_not_generated_again(self):
        start = date.today()
        recurring_id, _ = self.db.tasks.add_recurring(
            "Ripasso", "Analisi", DateUtils.format(start), "daily"
        )
        occurrence = next(
            task
            for task in self.db.tasks.get_for_tracker()
            if task.recurring_id == recurring_id and task.date == start
        )

        self.db.tasks.delete(occurrence.id)
        self.db.tasks.ensure_recurring_until(start + timedelta(days=1))

        remaining_dates = {
            task.date
            for task in self.db.tasks.get_for_tracker(ensure_recurring=False)
            if task.recurring_id == recurring_id
        }
        self.assertNotIn(start, remaining_dates)
        self.assertIn(start + timedelta(days=1), remaining_dates)

    def test_deleting_series_keeps_completed_history_only(self):
        start = date.today()
        recurring_id, _ = self.db.tasks.add_recurring(
            "Ripasso", "Analisi", DateUtils.format(start), "daily"
        )
        tasks = [
            task
            for task in self.db.tasks.get_for_tracker()
            if task.recurring_id == recurring_id
        ]
        self.db.tasks.set_completed(tasks[0].id)

        self.db.tasks.delete_recurring_series(recurring_id)
        remaining = [
            task
            for task in self.db.tasks.get_for_tracker(ensure_recurring=False)
            if task.recurring_id == recurring_id
        ]

        self.assertEqual(len(remaining), 1)
        self.assertTrue(remaining[0].completed)


if __name__ == "__main__":
    unittest.main()
