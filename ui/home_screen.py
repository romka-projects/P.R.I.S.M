from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QScrollArea, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame
)

from ui.app_theme import AppTheme
from ui.progress_section import DonutChart
from ui.today_dashboard import TodayDashboard
from ui.reminder_panel import ReminderPanel
from ui.home_action_card import HomeActionCard


class HomeScreen:
    def __init__(self, app):
        self.app = app
        self.charts = {}
        self.today_dashboard = None
        self.reminders = None
        self.action_cards = []

    def create(self):
        app = self.app
        scroll = QScrollArea(app.root)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        shell = QWidget()
        shell.setObjectName("HomeScreenShell")
        shell.setStyleSheet(f"QWidget#HomeScreenShell {{ background-color: {AppTheme.BACKGROUND}; }}")

        layout = QVBoxLayout(shell)
        layout.setContentsMargins(36, 28, 36, 36)
        layout.setSpacing(22)

        # Header with App Title & Subtitle Badge
        header_widget = QWidget()
        header_widget.setStyleSheet("background: transparent;")
        h_layout = QHBoxLayout(header_widget)
        h_layout.setContentsMargins(0, 0, 0, 0)

        title_box = QWidget()
        title_box.setStyleSheet("background: transparent;")
        tb_layout = QVBoxLayout(title_box)
        tb_layout.setContentsMargins(0, 0, 0, 0)
        tb_layout.setSpacing(2)

        title_lbl = QLabel("P.R.I.S.M.")
        title_lbl.setFont(AppTheme.font(20, "bold"))
        title_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; letter-spacing: -0.5px; background: transparent;")
        title_lbl.setAlignment(Qt.AlignCenter)
        tb_layout.addWidget(title_lbl)

        sub_lbl = QLabel("Personal Recorder & Information Study Manager")
        sub_lbl.setFont(AppTheme.font(9))
        sub_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        sub_lbl.setAlignment(Qt.AlignCenter)
        tb_layout.addWidget(sub_lbl)

        h_layout.addStretch()
        h_layout.addWidget(title_box)
        h_layout.addStretch()

        layout.addWidget(header_widget)

        # 3 KPI Donut Charts Cards Row
        stats_frame = QWidget()
        stats_frame.setStyleSheet("background: transparent;")
        stats_layout = QGridLayout(stats_frame)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(16)

        self.charts["exams"] = self.create_chart(stats_frame, "Percorso Esami", stats_layout, 0)
        self.charts["tasks"] = self.create_chart(stats_frame, "Task Oggi", stats_layout, 1)
        self.charts["cfu"] = self.create_chart(stats_frame, "Progresso CFU", stats_layout, 2)

        layout.addWidget(stats_frame)

        # Action Cards Row (2 rows of 3)
        actions_frame = QWidget()
        actions_frame.setStyleSheet("background: transparent;")
        actions_layout = QGridLayout(actions_frame)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(14)

        action_specs = (
            (0, 0, "Gestione Esami", "Apri", app.windows.open_exam_management, AppTheme.SUCCESS_TEXT),
            (0, 1, "Task Tracker", "Apri", app.windows.open_task_tracker, AppTheme.INFO),
            (0, 2, "Piano di Studi", "Apri", app.windows.open_study_plan, AppTheme.PRIMARY),
            (1, 0, "Piano Task", "Apri", app.windows.open_task_plan, AppTheme.WARNING),
            (1, 1, "Calendario", "Apri", app.windows.open_calendar, AppTheme.INFO),
            (1, 2, "Statistiche", "Apri", app.windows.open_statistics, AppTheme.EXTRA),
        )
        self.action_cards = []
        for row, column, title, button_text, command, accent in action_specs:
            card = HomeActionCard(
                actions_frame,
                title,
                button_text,
                command,
                accent,
            )
            actions_layout.addWidget(card, row, column)
            self.action_cards.append(card)

        layout.addWidget(actions_frame)

        # Reminder Panel
        self.reminders = ReminderPanel(shell)
        layout.addWidget(self.reminders)

        # Today Dashboard Panel
        self.today_dashboard = TodayDashboard(shell, app.colors)
        layout.addWidget(self.today_dashboard)

        scroll.setWidget(shell)
        app.root.setCentralWidget(scroll)

    def create_chart(self, parent, title, layout, column):
        card = QFrame(parent)
        card.setObjectName("DonutCard")
        card.setStyleSheet(f"""
            QFrame#DonutCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(12, 12, 12, 12)
        c_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        chart = DonutChart(card, title, self.app.colors, bg=AppTheme.CARD)
        c_layout.addWidget(chart)

        layout.addWidget(card, 0, column)
        return chart

    def refresh(self, snapshot):
        if not self.charts:
            return

        completed_exams = snapshot.completed_exams
        planned_exams = snapshot.planned_exams
        total_exams = snapshot.total_exams
        real_exam_percentage = (completed_exams / total_exams) * 100 if total_exams else 0
        forecast_percentage = (planned_exams / total_exams) * 100 if total_exams else 0
        planned_only = max(0, planned_exams - completed_exams)

        exam_segments = [(completed_exams, AppTheme.SUCCESS_TEXT)]
        if planned_only > 0:
            exam_segments.append((planned_only, AppTheme.PLANNED))

        display_exam_percentage = forecast_percentage if planned_only > 0 else real_exam_percentage
        display_exam_detail = f"Totale {planned_exams}/{total_exams}" if planned_only > 0 else f"Superati {completed_exams}/{total_exams}"

        self.charts["exams"].set_data(
            exam_segments,
            total_exams,
            f"{display_exam_percentage:.1f}%",
            display_exam_detail,
            (("Superati", AppTheme.SUCCESS_TEXT), ("Pianificati", AppTheme.PLANNED)),
        )
        self.charts["exams"].set_hover_data(
            [(completed_exams, AppTheme.SUCCESS_TEXT)],
            total_exams,
            f"{real_exam_percentage:.1f}%",
            f"Superati {completed_exams}/{total_exams}",
            (("Superati", AppTheme.SUCCESS_TEXT), ("Pianificati", AppTheme.PLANNED)),
        )

        today_tasks = snapshot.today_tasks
        completed_tasks = snapshot.completed_today_tasks
        task_percentage = (completed_tasks / len(today_tasks)) * 100 if today_tasks else 0
        self.charts["tasks"].set_data(
            [(completed_tasks, AppTheme.SUCCESS_TEXT)],
            len(today_tasks),
            f"{task_percentage:.1f}%",
            f"Oggi {completed_tasks}/{len(today_tasks)}",
            (("Completate", AppTheme.SUCCESS_TEXT),),
        )

        completed_cfu = snapshot.completed_cfu
        planned_cfu = snapshot.planned_cfu
        total_cfu = snapshot.total_cfu
        cfu_by_year = snapshot.cfu_by_year
        extra_cfu = snapshot.extra_cfu
        cfu_percentage = (completed_cfu / total_cfu) * 100 if total_cfu else 0
        forecast_cfu_percentage = (planned_cfu / total_cfu) * 100 if total_cfu else 0
        planned_cfu_only = max(0, planned_cfu - completed_cfu)

        completed_cfu_segments = [
            (cfu_by_year.get(1, 0), AppTheme.YEAR_1),
            (cfu_by_year.get(2, 0), AppTheme.YEAR_2),
            (cfu_by_year.get(3, 0), AppTheme.YEAR_3),
            (extra_cfu, AppTheme.EXTRA),
        ]
        cfu_legend = (
            ("Anno 1", AppTheme.YEAR_1),
            ("Anno 2", AppTheme.YEAR_2),
            ("Anno 3", AppTheme.YEAR_3),
            ("Tesi/Tirocinio", AppTheme.EXTRA),
            ("Previsti", AppTheme.PLANNED),
        )

        cfu_segments = [*completed_cfu_segments]
        if planned_cfu_only > 0:
            cfu_segments.append((planned_cfu_only, AppTheme.PLANNED))

        display_cfu_percentage = forecast_cfu_percentage if planned_cfu_only > 0 else cfu_percentage
        display_cfu_detail = f"Totale {planned_cfu}/{total_cfu} CFU" if planned_cfu_only > 0 else f"{completed_cfu}/{total_cfu} CFU"

        self.charts["cfu"].set_data(
            cfu_segments,
            total_cfu,
            f"{display_cfu_percentage:.1f}%",
            display_cfu_detail,
            cfu_legend,
        )
        self.charts["cfu"].set_hover_data(
            completed_cfu_segments,
            total_cfu,
            f"{cfu_percentage:.1f}%",
            f"Superati {completed_cfu}/{total_cfu} CFU",
            cfu_legend,
        )

        if self.today_dashboard:
            self.today_dashboard.refresh(snapshot)
        if self.reminders:
            self.reminders.refresh(snapshot)
