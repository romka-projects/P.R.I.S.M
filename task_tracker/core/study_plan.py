from datetime import date, timedelta

from core.date_utils import DateUtils


class StudyPlanGenerator:
    STEPS = (
        (21, "Organizza programma di studio"),
        (14, "Studia argomenti principali"),
        (7, "Ripasso guidato"),
        (3, "Esercizi e domande"),
        (1, "Ripasso finale"),
    )

    def __init__(self, db):
        self.db = db

    def generate(self, config=None):
        config = config or {}
        today = date.today()
        created = 0
        skipped = 0
        horizon_days = self.get_horizon_days(config)
        selected_exam_ids = self.get_selected_exam_ids(config)
        steps = self.get_steps(config)
        include_short_plan = config.get("include_short_plan", True)
        excluded_weekdays = self.get_excluded_weekdays(config)
        max_tasks_per_day = self.get_max_tasks_per_day(config)
        planned_counts = {}

        for exam in self.db.exams.get_pending():
            if selected_exam_ids is not None and exam.id not in selected_exam_ids:
                continue
            parsed_date = exam.date
            if parsed_date is None or parsed_date < today:
                continue
            if horizon_days and parsed_date > today + timedelta(days=horizon_days):
                continue

            cfu = self.db.study_plans.get_subject_cfu(exam.subject)
            tasks = self.build_tasks_for_exam(
                parsed_date,
                today,
                steps,
                include_short_plan,
                config.get("difficulty", "Normale"),
                cfu,
            )
            for title, due_date in tasks:
                due_date = self.find_available_date(
                    due_date,
                    today,
                    excluded_weekdays,
                    max_tasks_per_day,
                    planned_counts,
                )
                due_text = DateUtils.format(due_date)
                if self.db.tasks.add_if_missing(title, exam.subject, due_text):
                    created += 1
                    planned_counts[due_text] = planned_counts.get(due_text, 0) + 1
                else:
                    skipped += 1

        return created, skipped

    def get_horizon_days(self, config):
        try:
            return max(0, int(config.get("horizon_days", 0)))
        except (TypeError, ValueError):
            return 0

    def get_selected_exam_ids(self, config):
        selected_exam_ids = config.get("selected_exam_ids")
        if selected_exam_ids is None:
            return None
        return {int(exam_id) for exam_id in selected_exam_ids}

    def get_steps(self, config):
        selected_offsets = config.get("step_offsets")
        if selected_offsets is None:
            return self.STEPS

        selected_offsets = {int(offset) for offset in selected_offsets}
        return tuple((offset, title) for offset, title in self.STEPS if offset in selected_offsets)

    def build_tasks_for_exam(
        self, exam_date, today, steps=None, include_short_plan=True,
        difficulty="Normale", cfu=0
    ):
        tasks = []
        days_until_exam = (exam_date - today).days

        for offset, title in (self.STEPS if steps is None else steps):
            if days_until_exam < offset:
                continue
            due_date = exam_date - timedelta(days=offset)
            if due_date >= today:
                tasks.append((title, due_date))

        if include_short_plan and days_until_exam <= 6:
            self.add_short_plan_tasks(tasks, exam_date, today)

        if days_until_exam == 0:
            tasks.append(("Ripasso leggero prima dell'esame", today))

        if difficulty == "Intensa" or cfu >= 9:
            for offset, title in ((10, "Approfondimento mirato"), (5, "Simulazione d'esame")):
                due_date = exam_date - timedelta(days=offset)
                if due_date >= today:
                    tasks.append((title, due_date))
        elif difficulty == "Leggera" and len(tasks) > 3:
            tasks = tasks[::2]

        return self.remove_duplicate_steps(tasks)

    @staticmethod
    def get_excluded_weekdays(config):
        return {int(day) for day in config.get("excluded_weekdays", ()) if str(day).isdigit()}

    @staticmethod
    def get_max_tasks_per_day(config):
        try:
            return min(10, max(1, int(config.get("max_tasks_per_day", 4))))
        except (TypeError, ValueError):
            return 4

    def find_available_date(
        self, candidate, today, excluded_weekdays, max_tasks, planned_counts
    ):
        current = candidate
        while current > today:
            due_text = DateUtils.format(current)
            existing = self.db.tasks.count_for_date(due_text)
            if current.weekday() not in excluded_weekdays and existing + planned_counts.get(due_text, 0) < max_tasks:
                return current
            current -= timedelta(days=1)
        return today

    def add_short_plan_tasks(self, tasks, exam_date, today):
        midpoint = today + timedelta(days=max((exam_date - today).days // 2, 0))
        for title, due_date in (
            ("Studia argomenti principali", today),
            ("Esercizi e domande", midpoint),
            ("Ripasso finale", max(today, exam_date - timedelta(days=1))),
        ):
            tasks.append((title, due_date))

    def remove_duplicate_steps(self, tasks):
        seen = set()
        unique_tasks = []
        for title, due_date in tasks:
            key = (title, due_date)
            if key in seen:
                continue
            seen.add(key)
            unique_tasks.append((title, due_date))
        return unique_tasks
