from core.models import ProgressSnapshot


class ProgressService:
    def __init__(self, db, plan_name="Triennale"):
        self.db = db
        self.plan_name = plan_name

    def get_snapshot(self):
        completed_exams = self.db.exams.count_completed()
        total_exams = self.db.study_plans.count_subjects(self.plan_name)
        planned_exams = min(
            completed_exams + self.db.exams.count_forecast(),
            total_exams,
        )
        completed_cfu, total_cfu = self.db.study_plans.get_cfu_summary(self.plan_name)
        planned_cfu = min(
            completed_cfu + self.db.study_plans.get_forecast_cfu(self.plan_name),
            total_cfu,
        )
        return ProgressSnapshot(
            completed_exams=completed_exams,
            planned_exams=planned_exams,
            total_exams=total_exams,
            completed_cfu=completed_cfu,
            total_cfu=total_cfu,
            planned_cfu=planned_cfu,
            cfu_by_year=self.db.study_plans.get_completed_cfu_by_year(self.plan_name),
            extra_cfu=self.db.study_plans.get_completed_extra_cfu(self.plan_name),
            tasks=self.db.tasks.get_all(),
            pending_exams=self.db.exams.get_pending(),
        )
