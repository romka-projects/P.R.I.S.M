from dataclasses import dataclass


TASK_KIND = "task"
EXAM_KIND = "exam"


@dataclass
class TaskItem:
    id: int
    title: str
    subject: str = ""
    due_date: str = ""
    completed: bool = False
    kind: str = TASK_KIND
    recurring_id: int = 0
    recurrence: str = ""

    @property
    def is_task(self):
        return self.kind == TASK_KIND

    @property
    def is_exam(self):
        return self.kind == EXAM_KIND

    @property
    def is_recurring(self):
        return bool(self.recurring_id and self.recurrence)

    def sort_key(self):
        return (
            0 if self.is_exam else 1,
            self.completed,
            self.title.casefold(),
        )
