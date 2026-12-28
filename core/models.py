from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional, Tuple

from core.date_utils import DateUtils

TASK_KIND = "task"
EXAM_KIND = "exam"

RECURRENCE_NONE = ""
RECURRENCE_DAILY = "daily"
RECURRENCE_WEEKLY = "weekly"
RECURRENCE_MONTHLY = "monthly"
VALID_RECURRENCES = (
    RECURRENCE_DAILY,
    RECURRENCE_WEEKLY,
    RECURRENCE_MONTHLY,
)


@dataclass(frozen=True)
class ExamRecord:
    id: int
    subject: str
    date_text: str

    @property
    def date(self) -> Optional[date]:
        return DateUtils.parse(self.date_text)

    def days_from(self, reference_date: date) -> Optional[int]:
        parsed_date = self.date
        if parsed_date is None:
            return None
        return (parsed_date - reference_date).days


@dataclass(frozen=True)
class ExamSelection:
    subject: str
    exam_ids: Tuple[int, ...]


@dataclass(frozen=True)
class ExamDateSelection:
    subject: str
    exam_id: int
    date_text: str


@dataclass(frozen=True)
class TaskRecord:
    id: int
    title: str
    subject: str
    due_date: str
    completed: bool
    recurring_id: int = 0
    recurrence: str = ""

    @property
    def date(self) -> Optional[date]:
        return DateUtils.parse(self.due_date)

    @property
    def is_recurring(self) -> bool:
        return bool(self.recurring_id and self.recurrence)


@dataclass(frozen=True)
class TaskItem:
    id: int
    title: str
    subject: str = ""
    due_date: str = ""
    completed: bool = False
    kind: str = TASK_KIND
    recurring_id: int = 0
    recurrence: str = ""

    @classmethod
    def from_task(cls, task: TaskRecord) -> "TaskItem":
        return cls(
            id=task.id,
            title=task.title,
            subject=task.subject,
            due_date=task.due_date,
            completed=task.completed,
            kind=TASK_KIND,
            recurring_id=task.recurring_id,
            recurrence=task.recurrence,
        )

    @classmethod
    def from_exam(cls, exam: ExamRecord) -> "TaskItem":
        return cls(
            id=exam.id,
            title=f"Esame: {exam.subject}",
            subject=exam.subject,
            due_date=exam.date_text,
            completed=False,
            kind=EXAM_KIND,
        )

    @property
    def date(self) -> Optional[date]:
        return DateUtils.parse(self.due_date)

    @property
    def is_task(self) -> bool:
        return self.kind == TASK_KIND

    @property
    def is_exam(self) -> bool:
        return self.kind == EXAM_KIND

    @property
    def is_recurring(self) -> bool:
        return bool(self.recurring_id and self.recurrence)

    def sort_key(self) -> Tuple[int, bool, str]:
        return (
            0 if self.is_exam else 1,
            self.completed,
            self.title.casefold(),
        )


@dataclass(frozen=True)
class ProgressSnapshot:
    completed_exams: int
    planned_exams: int
    total_exams: int
    completed_cfu: int
    total_cfu: int
    planned_cfu: int = 0
    cfu_by_year: Dict[int, int] = field(default_factory=dict)
    extra_cfu: int = 0
    tasks: List[TaskRecord] = field(default_factory=list)
    pending_exams: List[ExamRecord] = field(default_factory=list)
    today: date = field(default_factory=date.today)

    @property
    def today_tasks(self) -> List[TaskRecord]:
        today_text = DateUtils.format(self.today)
        return [task for task in self.tasks if task.due_date == today_text]

    @property
    def completed_today_tasks(self) -> int:
        return sum(1 for task in self.today_tasks if task.completed)
