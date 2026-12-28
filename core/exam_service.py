from enum import Enum

from core.date_utils import DateUtils


class ExamResult(Enum):
    OK = "ok"
    EMPTY = "empty"
    INVALID_DATE = "invalid_date"
    LIMIT = "limit"
    DUPLICATE = "duplicate"
    UNCHANGED = "unchanged"


class ExamService:
    def __init__(self, db):
        self.exams = db.exams

    def add(self, subject, exam_date):
        if not subject:
            return ExamResult.EMPTY
        if exam_date and not DateUtils.is_valid(exam_date):
            return ExamResult.INVALID_DATE
        result = ExamResult(self.exams.add(subject, exam_date))
        if result is ExamResult.OK:
            self.exams.add_forecast(subject)
        return result

    def update_date(self, exam_id, subject, old_date, new_date):
        if not new_date:
            return ExamResult.EMPTY
        if not DateUtils.is_valid(new_date):
            return ExamResult.INVALID_DATE
        if new_date == old_date:
            return ExamResult.UNCHANGED
        return ExamResult(self.exams.update_date(exam_id, subject, new_date))

    def mark_done_by_ids(self, subject, exam_ids):
        self.exams.mark_done_by_ids(exam_ids)
        self.exams.remove_forecast(subject)

    def mark_done_by_subject(self, subject):
        self.exams.mark_done_by_subject(subject)
        self.exams.remove_forecast(subject)

    def delete_many(self, exam_ids, subject=None):
        self.exams.delete_many(exam_ids)
        if subject:
            self.exams.remove_forecast(subject)

    def delete(self, exam_id, subject=None):
        self.exams.delete(exam_id)
        if subject and not self.exams.has_pending_dates_for_subject(subject):
            self.exams.remove_forecast(subject)

    def has_any_forecast(self):
        return (
            self.exams.count_forecast() > 0
            or self.exams.count_all_forecast_records() > 0
        )

    def add_to_forecast(self, subject):
        self.exams.add_forecast(subject)

    def remove_from_forecast(self, subject):
        self.exams.remove_forecast(subject)

    def clear_all_forecast(self):
        self.exams.clear_all_forecast()
