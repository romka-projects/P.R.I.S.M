from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QFrame
)

from core.date_utils import DateUtils
from ui.app_theme import AppTheme
from .widgets import DailyDonut, OverallBarsChart, TrendLineChart


class TaskTrackerDashboard(QWidget):
    def __init__(self, parent, on_mode_change):
        super().__init__(parent if isinstance(parent, QWidget) else None)
        self.on_mode_change = on_mode_change

        self.start_date_label = None
        self.overall_bars_chart = None
        self.overall_donut = None
        self.overall_summary_label = None
        self.trend_chart = None
        self.trend_mode = "week"
        self.trend_week_button = None
        self.trend_month_button = None

        self.create_widgets()

    def create_widgets(self):
        self.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 12)
        layout.setSpacing(14)

        # Card 1: Inizio Settimana
        start_card = self.create_dashboard_card("Inizio Settimana")
        s_layout = QVBoxLayout(start_card)
        s_layout.setContentsMargins(14, 12, 14, 14)
        s_layout.setSpacing(8)

        s_title = QLabel("INIZIO SETTIMANA")
        s_title.setFont(AppTheme.font(8, "bold"))
        s_title.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        s_layout.addWidget(s_title)

        self.start_date_label = QLabel("-")
        self.start_date_label.setFont(AppTheme.font(13, "bold"))
        self.start_date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.start_date_label.setStyleSheet(f"""
            background-color: {AppTheme.SUCCESS_TEXT};
            color: {AppTheme.TEXT_ON_DARK};
            border-radius: 8px;
            padding: 12px 6px;
        """)
        s_layout.addWidget(self.start_date_label)
        s_layout.addStretch()
        layout.addWidget(start_card, stretch=2)

        # Card 2: Overall Progress
        overall_card = self.create_dashboard_card("Overall Progress")
        o_layout = QVBoxLayout(overall_card)
        o_layout.setContentsMargins(14, 12, 14, 12)
        o_layout.setSpacing(6)

        o_title = QLabel("OVERALL PROGRESS")
        o_title.setFont(AppTheme.font(8, "bold"))
        o_title.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        o_layout.addWidget(o_title)

        o_body = QHBoxLayout()
        o_body.setSpacing(10)

        self.overall_bars_chart = OverallBarsChart(overall_card)
        o_body.addWidget(self.overall_bars_chart, stretch=1)

        self.overall_donut = DailyDonut(overall_card, size=70, bg=AppTheme.CARD)
        o_body.addWidget(self.overall_donut)
        o_layout.addLayout(o_body)

        self.overall_summary_label = QLabel("Completate 0/0 task")
        self.overall_summary_label.setFont(AppTheme.font(8, "bold"))
        self.overall_summary_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.overall_summary_label.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        o_layout.addWidget(self.overall_summary_label)

        layout.addWidget(overall_card, stretch=5)

        # Card 3: Trend & Progressi
        trend_card = self.create_dashboard_card("Progressi")
        t_layout = QVBoxLayout(trend_card)
        t_layout.setContentsMargins(14, 12, 14, 12)
        t_layout.setSpacing(4)

        t_header = QHBoxLayout()
        t_title = QLabel("PROGRESSI & TREND")
        t_title.setFont(AppTheme.font(8, "bold"))
        t_title.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        t_header.addWidget(t_title)
        t_header.addStretch()

        self.trend_week_button = self.create_trend_mode_button("Sett.", "week")
        t_header.addWidget(self.trend_week_button)

        self.trend_month_button = self.create_trend_mode_button("Mese", "month")
        t_header.addWidget(self.trend_month_button)
        t_layout.addLayout(t_header)

        self.trend_chart = TrendLineChart(trend_card)
        t_layout.addWidget(self.trend_chart)

        layout.addWidget(trend_card, stretch=6)

    def create_dashboard_card(self, title):
        card = QFrame()
        card.setObjectName("DashCard")
        card.setStyleSheet(f"""
            QFrame#DashCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)
        return card

    def create_trend_mode_button(self, text, mode):
        btn = QPushButton(text)
        btn.setFont(AppTheme.font(8, "bold"))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.HEADER};
                color: {AppTheme.TEXT_ON_DARK};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 4px;
                padding: 3px 8px;
            }}
        """)
        btn.clicked.connect(lambda: self.set_trend_mode(mode))
        return btn

    def set_trend_mode(self, mode):
        self.trend_mode = mode
        self.on_mode_change()

    def update(self, week_start, day_stats, month_stats):
        total_tasks = sum(total for _, _, total in day_stats)
        completed_tasks = sum(completed for _, completed, _ in day_stats)

        self.start_date_label.setText(DateUtils.format(week_start))
        self.overall_donut.draw(completed_tasks, total_tasks)
        self.overall_summary_label.setText(f"Completate {completed_tasks}/{total_tasks} task ({int((completed_tasks/total_tasks)*100) if total_tasks else 0}%)")
        self.overall_bars_chart.draw(day_stats)
        self.update_trend_buttons()

        if self.trend_mode == "month":
            self.trend_chart.draw(month_stats, f"{week_start.strftime('%m-%Y')}")
        else:
            self.trend_chart.draw(day_stats)

    def update_trend_buttons(self):
        for mode, btn in (("week", self.trend_week_button), ("month", self.trend_month_button)):
            if not btn:
                continue
            is_active = (self.trend_mode == mode)
            bg = AppTheme.PRIMARY if is_active else AppTheme.HEADER
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {bg};
                    color: {AppTheme.TEXT_ON_DARK};
                    border: 1px solid {AppTheme.BORDER};
                    border-radius: 4px;
                    padding: 3px 8px;
                    font-weight: bold;
                }}
            """)
