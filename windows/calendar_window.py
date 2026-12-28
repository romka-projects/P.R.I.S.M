import calendar
from datetime import date
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QFrame, QScrollArea
)

from ui.app_theme import AppTheme


class CalendarWindow(QWidget):
    MONTHS = (
        "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
        "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre",
    )

    def __init__(self, app):
        super().__init__(None, Qt.WindowType.Window)
        self.app = app
        today = date.today()
        self.year, self.month = today.year, today.month
        self.window = self

        self.setWindowTitle("Calendario Appelli & Task")
        self.resize(1120, 740)
        self.setMinimumSize(920, 600)
        AppTheme.apply_window(self)

        self.title_lbl = None
        self.grid_widget = None
        self.grid_layout = None

        self.create_widgets()
        self.render()
        self.show()

    def create_widgets(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 20, 28, 24)
        main_layout.setSpacing(16)

        # Header with navigation
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)

        prev_btn = self.create_nav_button("<", self.previous_month)
        header.addWidget(prev_btn)

        self.title_lbl = QLabel("")
        self.title_lbl.setFont(AppTheme.font(16, "bold"))
        self.title_lbl.setStyleSheet("color: #f0f6fc; letter-spacing: -0.3px; background: transparent;")
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(self.title_lbl, stretch=1)

        today_btn = self.create_nav_button("Oggi", self.goto_today)
        header.addWidget(today_btn)

        next_btn = self.create_nav_button(">", self.next_month)
        header.addWidget(next_btn)

        main_layout.addLayout(header)

        # Days of Week Header
        dow_row = QHBoxLayout()
        dow_row.setSpacing(6)
        for name in ("Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"):
            lbl = QLabel(name)
            lbl.setFont(AppTheme.font(9, "bold"))
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(f"""
                background-color: {AppTheme.HEADER};
                color: {AppTheme.TEXT_ON_DARK};
                border-radius: 4px;
                padding: 6px 0px;
            """)
            dow_row.addWidget(lbl, stretch=1)
        main_layout.addLayout(dow_row)

        # Calendar Grid
        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(6)

        main_layout.addWidget(self.grid_widget, stretch=1)

    def create_nav_button(self, text, command):
        btn = QPushButton(text)
        btn.setFont(AppTheme.font(9, "bold"))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(32)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.HEADER};
                color: {AppTheme.TEXT_ON_DARK};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 6px;
                padding: 4px 14px;
            }}
            QPushButton:hover {{
                background-color: {AppTheme.HOVER};
                border-color: {AppTheme.PRIMARY};
            }}
        """)
        btn.clicked.connect(command)
        return btn

    def render(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        self.title_lbl.setText(f"{self.MONTHS[self.month - 1]} {self.year}")
        events = self.get_events()
        today = date.today()

        weeks = calendar.monthcalendar(self.year, self.month)
        for row, week in enumerate(weeks):
            self.grid_layout.setRowStretch(row, 1)
            for col, day in enumerate(week):
                self.grid_layout.setColumnStretch(col, 1)
                card = QFrame()
                card.setObjectName("CalDayCard")

                if day:
                    current_date = date(self.year, self.month, day)
                    is_today = (current_date == today)
                    card_border = AppTheme.SUCCESS if is_today else AppTheme.BORDER_SOFT
                    card.setStyleSheet(f"""
                        QFrame#CalDayCard {{
                            background-color: {AppTheme.CARD};
                            border: 1px solid {card_border};
                            border-radius: 8px;
                        }}
                    """)

                    c_layout = QVBoxLayout(card)
                    c_layout.setContentsMargins(6, 6, 6, 6)
                    c_layout.setSpacing(4)
                    c_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

                    # Top row with day number
                    top_bar = QHBoxLayout()
                    top_bar.setContentsMargins(0, 0, 0, 0)
                    day_lbl = QLabel(str(day))
                    day_lbl.setFont(AppTheme.font(9, "bold"))

                    if is_today:
                        day_lbl.setStyleSheet(f"""
                            background-color: {AppTheme.SUCCESS};
                            color: white;
                            border-radius: 8px;
                            padding: 1px 6px;
                        """)
                    else:
                        day_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent;")

                    top_bar.addWidget(day_lbl)
                    top_bar.addStretch()
                    c_layout.addLayout(top_bar)

                    # Events pills
                    day_events = events.get(current_date, [])
                    for text, color in day_events[:4]:
                        chip = QLabel(text)
                        chip.setFont(AppTheme.font(7, "bold"))
                        chip.setStyleSheet(f"""
                            background-color: {color};
                            color: {AppTheme.TEXT_ON_DARK};
                            border-radius: 3px;
                            padding: 2px 5px;
                            border: none;
                        """)
                        chip.setWordWrap(False)
                        c_layout.addWidget(chip)

                    if len(day_events) > 4:
                        more_lbl = QLabel(f"+{len(day_events) - 4} altri")
                        more_lbl.setFont(AppTheme.font(7))
                        more_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
                        c_layout.addWidget(more_lbl)
                else:
                    card.setStyleSheet(f"""
                        QFrame#CalDayCard {{
                            background-color: transparent;
                            border: 1px dashed {AppTheme.BORDER_SOFT};
                            border-radius: 8px;
                        }}
                    """)

                self.grid_layout.addWidget(card, row, col)

    def get_events(self):
        events = {}
        for task in self.app.db.tasks.get_all(ensure_recurring=False):
            if task.date and task.date.year == self.year and task.date.month == self.month:
                color = AppTheme.SUCCESS if task.completed else AppTheme.INFO
                events.setdefault(task.date, []).append((task.title, color))
        for exam in self.app.db.exams.get_pending():
            if exam.date and exam.date.year == self.year and exam.date.month == self.month:
                events.setdefault(exam.date, []).insert(0, (f"ESAME · {exam.subject}", AppTheme.WARNING))
        return events

    def previous_month(self):
        self.month -= 1
        if self.month == 0:
            self.month, self.year = 12, self.year - 1
        self.render()

    def next_month(self):
        self.month += 1
        if self.month == 13:
            self.month, self.year = 1, self.year + 1
        self.render()

    def goto_today(self):
        today = date.today()
        self.year, self.month = today.year, today.month
        self.render()
