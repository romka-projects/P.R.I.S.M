from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta

from .config import DAY_NAMES
from .models import EXAM_KIND, TASK_KIND, TaskItem


class TaskTrackerData:
    def __init__(self, db):
        self.db = db

    def get_tasks_by_day(self, week_start):
        tasks_by_day = defaultdict(list)
        week_end = week_start + timedelta(days=6)
        today = date.today()
        self.db.tasks.ensure_recurring_until(week_end)

        for task in self.db.tasks.get_for_tracker(ensure_recurring=False):
            parsed_date = task.date
            if parsed_date is None and week_start <= today <= week_end:
                parsed_date = today
            if parsed_date is None or not (week_start <= parsed_date <= week_end):
                continue

            tasks_by_day[parsed_date].append(
                TaskItem(
                    task.id,
                    task.title,
                    task.subject,
                    task.due_date,
                    task.completed,
                    TASK_KIND,
                    task.recurring_id,
                    task.recurrence,
                )
            )

        for exam in self.db.exams.get_pending():
            parsed_date = exam.date
            if parsed_date is None or not (week_start <= parsed_date <= week_end):
                continue

            tasks_by_day[parsed_date].append(
                TaskItem(
                    exam.id,
                    f"Esame: {exam.subject}",
                    exam.subject,
                    exam.date_text,
                    False,
                    EXAM_KIND,
                )
            )

        for day_tasks in tasks_by_day.values():
            day_tasks.sort(key=lambda task: task.sort_key())

        return tasks_by_day

    def get_week_stats(self, week_start, tasks_by_day):
        stats = []
        for index in range(7):
            day_date = week_start + timedelta(days=index)
            tasks = [task for task in tasks_by_day.get(day_date, []) if task.is_task]
            total = len(tasks)
            completed = sum(1 for task in tasks if task.completed)
            stats.append((DAY_NAMES[index], completed, total))
        return stats

    def get_month_stats(self, year, month):
        days_in_month = monthrange(year, month)[1]
        self.db.tasks.ensure_recurring_until(date(year, month, days_in_month))
        ranges = []

        start_day = 1
        while start_day <= days_in_month:
            end_day = min(start_day + 6, days_in_month)
            ranges.append(
                {
                    "start": date(year, month, start_day),
                    "end": date(year, month, end_day),
                    "label": f"{start_day}-{end_day}",
                    "completed": 0,
                    "total": 0,
                }
            )
            start_day = end_day + 1

        for task in self.db.tasks.get_all(ensure_recurring=False):
            parsed_date = task.date
            if parsed_date is None or parsed_date.year != year or parsed_date.month != month:
                continue
            for item in ranges:
                if item["start"] <= parsed_date <= item["end"]:
                    item["total"] += 1
                    item["completed"] += 1 if task.completed else 0
                    break

        return [(item["label"], item["completed"], item["total"]) for item in ranges]

    @staticmethod
    def get_current_week_start():
        today = date.today()
        return today - timedelta(days=today.weekday())
