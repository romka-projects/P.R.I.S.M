from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional, Tuple

from core.date_utils import DateUtils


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
