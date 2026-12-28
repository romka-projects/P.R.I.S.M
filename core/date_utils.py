from datetime import date, datetime


class DateUtils:
    DATE_FORMAT = "%d-%m-%Y"

    @classmethod
    def parse(cls, value):
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        try:
            return datetime.strptime(value, cls.DATE_FORMAT).date()
        except (TypeError, ValueError):
            return None

    @classmethod
    def format(cls, value):
        if value is None:
            return ""
        if isinstance(value, str):
            parsed = cls.parse(value)
            return parsed.strftime(cls.DATE_FORMAT) if parsed else value
        return value.strftime(cls.DATE_FORMAT)

    @classmethod
    def is_valid(cls, value):
        return cls.parse(value) is not None

    @staticmethod
    def today():
        return date.today()

    @classmethod
    def today_text(cls):
        return cls.format(cls.today())
