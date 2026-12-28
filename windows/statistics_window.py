from datetime import date, timedelta
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QScrollArea, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QProgressBar
)

from ui.app_theme import AppTheme
from core.task_statistics_service import TaskStatisticsService


class StatisticsWindow(QWidget):
    WEEKDAYS = {"0": "Dom", "1": "Lun", "2": "Mar", "3": "Mer", "4": "Gio", "5": "Ven", "6": "Sab"}

    def __init__(self, app):
        super().__init__(None, Qt.WindowType.Window)
        self.app = app
        self.window = self

        self.setWindowTitle("Statistiche di Studio & Produttività")
        self.resize(920, 680)
        self.setMinimumSize(780, 540)
        AppTheme.apply_window(self)

        self.create_widgets()
        self.show()

    def create_widgets(self):
        stats = TaskStatisticsService(self.app.db).get_statistics()

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        shell = QWidget()
        shell.setObjectName("StatsShell")
        shell.setStyleSheet(f"QWidget#StatsShell {{ background-color: {AppTheme.BACKGROUND}; }}")

        layout = QVBoxLayout(shell)
        layout.setContentsMargins(32, 24, 32, 32)
        layout.setSpacing(18)

        # Header Title
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        title = QLabel("Statistiche di Studio & Produttività")
        title.setFont(AppTheme.font(16, "bold"))
        title.setStyleSheet(f"color: {AppTheme.TEXT}; letter-spacing: -0.3px; background: transparent;")
        title_box.addWidget(title)

        sub = QLabel("Panoramica dettagliata sulle abitudini di studio e sul completamento delle task")
        sub.setFont(AppTheme.font(9))
        sub.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        title_box.addWidget(sub)
        layout.addLayout(title_box)

        # Top KPI Cards
        total, completed = stats["total"], stats["completed"]
        percentage = completed / total * 100 if total else 0
        layout.addWidget(self.card("Completamento Generale", f"{completed}/{total} task  ({percentage:.1f}%)", AppTheme.SUCCESS_TEXT))

        best_day = max(stats["weekdays"], key=lambda row: row[2] or 0, default=None)
        best_day_text = self.WEEKDAYS.get(best_day[0], "-") if best_day else "Nessun dato"
        layout.addWidget(self.card("Giorno Più Produttivo", best_day_text, AppTheme.INFO))

        streak = self.calculate_streak(stats["completed_dates"])
        layout.addWidget(self.card("Serie Attuale (Streak)", f"{streak} giorni consecutivi", AppTheme.WARNING))

        # Subjects breakdown section
        sec_lbl = QLabel("Materie Più Studiate")
        sec_lbl.setFont(AppTheme.font(12, "bold"))
        sec_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; margin-top: 10px; background: transparent;")
        layout.addWidget(sec_lbl)

        subjects_card = QFrame()
        subjects_card.setObjectName("SubjCard")
        subjects_card.setStyleSheet(f"""
            QFrame#SubjCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)
        s_layout = QVBoxLayout(subjects_card)
        s_layout.setContentsMargins(16, 14, 16, 14)
        s_layout.setSpacing(10)

        top_subjects = stats["subjects"][:8]
        if not top_subjects:
            no_sub = QLabel("Nessuna attività registrata per le materie.")
            no_sub.setFont(AppTheme.font(9))
            no_sub.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
            s_layout.addWidget(no_sub)
        else:
            for subject, subject_total, subject_done in top_subjects:
                row = QWidget()
                row.setStyleSheet("background: transparent;")
                r_layout = QHBoxLayout(row)
                r_layout.setContentsMargins(0, 0, 0, 0)
                r_layout.setSpacing(12)

                s_name = QLabel(subject)
                s_name.setFont(AppTheme.font(9, "bold"))
                s_name.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent;")
                r_layout.addWidget(s_name, stretch=3)

                done_val = subject_done or 0
                pct = int((done_val / subject_total) * 100) if subject_total else 0
                pbar = QProgressBar()
                pbar.setRange(0, 100)
                pbar.setValue(pct)
                pbar.setFixedHeight(8)
                pbar.setTextVisible(False)
                pbar.setStyleSheet(f"""
                    QProgressBar {{
                        background-color: {AppTheme.CARD_ALT};
                        border: none;
                        border-radius: 4px;
                    }}
                    QProgressBar::chunk {{
                        background-color: {AppTheme.PRIMARY};
                        border-radius: 4px;
                    }}
                """)
                r_layout.addWidget(pbar, stretch=4)

                s_count = QLabel(f"{done_val}/{subject_total} ({pct}%)")
                s_count.setFont(AppTheme.font(9))
                s_count.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
                r_layout.addWidget(s_count, stretch=2, alignment=Qt.AlignmentFlag.AlignRight)

                s_layout.addWidget(row)

        layout.addWidget(subjects_card)

        # Monthly trend
        if stats["months"]:
            trend = "   •   ".join(
                f"{month}: {count} task" for month, count in reversed(stats["months"])
            )
            layout.addWidget(self.card("Task Completate per Mese", trend, AppTheme.EXTRA))

        scroll.setWidget(shell)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    @staticmethod
    def calculate_streak(raw_dates):
        completed_dates = {date.fromisoformat(value) for value in raw_dates}
        current = date.today()
        if current not in completed_dates:
            current -= timedelta(days=1)
        streak = 0
        while current in completed_dates:
            streak += 1
            current -= timedelta(days=1)
        return streak

    @staticmethod
    def card(title, value, accent):
        card = QFrame()
        card.setObjectName("StatCard")
        card.setStyleSheet(f"""
            QFrame#StatCard {{
                background-color: {AppTheme.CARD};
                border: 1px solid {AppTheme.BORDER};
                border-radius: 10px;
            }}
        """)
        c_layout = QHBoxLayout(card)
        c_layout.setContentsMargins(0, 0, 18, 0)
        c_layout.setSpacing(14)

        strip = QFrame()
        strip.setFixedWidth(5)
        strip.setStyleSheet(f"""
            background-color: {accent};
            border-top-left-radius: 9px;
            border-bottom-left-radius: 9px;
            border: none;
        """)
        c_layout.addWidget(strip)

        t_lbl = QLabel(title)
        t_lbl.setFont(AppTheme.font(10, "bold"))
        t_lbl.setStyleSheet("color: #f0f6fc; padding: 14px 0px; background: transparent;")
        c_layout.addWidget(t_lbl)
        c_layout.addStretch()

        v_lbl = QLabel(value)
        v_lbl.setFont(AppTheme.font(10, "bold"))
        v_lbl.setStyleSheet(f"color: {accent}; background: transparent;")
        c_layout.addWidget(v_lbl)

        return card
