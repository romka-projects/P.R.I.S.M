from datetime import date
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QCheckBox
)

from ui.app_theme import AppTheme


class TaskFilterBar(QWidget):
    SEARCH_PLACEHOLDER = "Cerca titolo..."
    SUBJECT_PLACEHOLDER = "Filtra materia..."

    def __init__(self, parent, on_change):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.on_change = on_change

        self.search_entry = None
        self.subject_entry = None
        self.incomplete_cb = None
        self.overdue_cb = None
        self.recurring_cb = None

        self.create_widgets()

    def create_widgets(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 10)
        layout.setSpacing(10)

        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText(self.SEARCH_PLACEHOLDER)
        self.search_entry.setFont(AppTheme.font(9))
        self.search_entry.textChanged.connect(lambda _: self.on_change())
        layout.addWidget(self.search_entry, stretch=3)

        self.subject_entry = QLineEdit()
        self.subject_entry.setPlaceholderText(self.SUBJECT_PLACEHOLDER)
        self.subject_entry.setFont(AppTheme.font(9))
        self.subject_entry.textChanged.connect(lambda _: self.on_change())
        layout.addWidget(self.subject_entry, stretch=2)

        self.incomplete_cb = QCheckBox("Solo incomplete")
        self.incomplete_cb.setFont(AppTheme.font(8, "bold"))
        self.incomplete_cb.stateChanged.connect(lambda _: self.on_change())
        layout.addWidget(self.incomplete_cb)

        self.overdue_cb = QCheckBox("Scadute")
        self.overdue_cb.setFont(AppTheme.font(8, "bold"))
        self.overdue_cb.stateChanged.connect(lambda _: self.on_change())
        layout.addWidget(self.overdue_cb)

        self.recurring_cb = QCheckBox("Ricorrenti")
        self.recurring_cb.setFont(AppTheme.font(8, "bold"))
        self.recurring_cb.stateChanged.connect(lambda _: self.on_change())
        layout.addWidget(self.recurring_cb)

    def apply(self, tasks_by_day):
        search = self.search_entry.text().strip().casefold()
        subject = self.subject_entry.text().strip().casefold()
        inc_only = self.incomplete_cb.isChecked()
        overdue_only = self.overdue_cb.isChecked()
        rec_only = self.recurring_cb.isChecked()

        today = date.today()
        filtered = {}
        filters_active = bool(search or subject or inc_only or overdue_only or rec_only)

        for day_date, items in tasks_by_day.items():
            selected = []
            for item in items:
                if item.is_exam:
                    if not filters_active:
                        selected.append(item)
                    continue
                if search and search not in item.title.casefold():
                    continue
                if subject and subject not in item.subject.casefold():
                    continue
                if inc_only and item.completed:
                    continue
                if overdue_only and (item.completed or day_date >= today):
                    continue
                if rec_only and not item.is_recurring:
                    continue
                selected.append(item)
            if selected:
                filtered[day_date] = selected
        return filtered
