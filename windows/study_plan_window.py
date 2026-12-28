from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QScrollArea, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QPushButton, QLineEdit, QFrame, QMessageBox
)

from ui.app_theme import AppTheme


class StudyPlanWindow(QWidget):
    HEADER_BG = AppTheme.HEADER
    ROW_BG = AppTheme.CARD
    ROW_HOVER = AppTheme.HOVER
    ROW_BORDER = AppTheme.BORDER
    EMPTY_STATUS = AppTheme.TEXT_DIM
    DONE_STATUS = AppTheme.SUCCESS_TEXT
    PENDING_STATUS = AppTheme.INFO
    EXTRA_STATUS = AppTheme.EXTRA

    def __init__(self, app):
        super().__init__(None, Qt.WindowType.Window)
        self.app = app
        self.plan_type = "Triennale"
        self.window = self

        self.setWindowTitle("Piano di Studi - Triennale")
        self.resize(1240, 680)
        self.setMinimumSize(960, 520)
        AppTheme.apply_window(self)

        self.container_layout = None
        self.create_widgets()
        self.load_layout(self.plan_type)
        self.show()

    def create_widgets(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 24)
        main_layout.setSpacing(14)

        # Header Title
        header_row = QHBoxLayout()
        title = QLabel("Piano di Studi — Corso di Laurea Triennale")
        title.setFont(AppTheme.font(15, "bold"))
        title.setStyleSheet(f"color: {AppTheme.TEXT}; letter-spacing: -0.3px; background: transparent;")
        header_row.addWidget(title)
        header_row.addStretch()

        help_lbl = QLabel("Clicca con il tasto destro su un esame per le opzioni rapide")
        help_lbl.setFont(AppTheme.font(9))
        help_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        header_row.addWidget(help_lbl)
        main_layout.addLayout(header_row)

        # Scroll Area for Columns
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        shell = QWidget()
        shell.setObjectName("StudyPlanShell")
        shell.setStyleSheet(f"QWidget#StudyPlanShell {{ background-color: {AppTheme.BACKGROUND}; }}")

        self.container_layout = QHBoxLayout(shell)
        self.container_layout.setContentsMargins(0, 0, 0, 0)
        self.container_layout.setSpacing(14)

        scroll.setWidget(shell)
        main_layout.addWidget(scroll)

    def load_layout(self, plan_type):
        while self.container_layout.count():
            item = self.container_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        exam_states = self.app.db.exams.get_states()
        years = self.app.db.study_plans.load_items().get(plan_type, [])

        for index, year_exams in enumerate(years):
            column = self.create_column(f"ANNO {index + 1}")
            for item in year_exams:
                self.create_subject_row(column, item, exam_states.get(item["subject"]))

        extra_column = self.create_column("TESI E TIROCINIO")
        for item in self.app.db.study_plans.get_extra_credit_items(plan_type):
            self.create_extra_credit_row(extra_column, item)

    def create_column(self, title):
        col_frame = QFrame()
        col_frame.setObjectName("PlanCol")
        col_frame.setStyleSheet(f"""
            QFrame#PlanCol {{
                background-color: {self.ROW_BG};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 10px;
            }}
        """)
        c_layout = QVBoxLayout(col_frame)
        c_layout.setContentsMargins(0, 0, 0, 0)
        c_layout.setSpacing(0)

        # Header Bar
        header = QFrame()
        header.setStyleSheet(f"""
            background-color: {self.HEADER_BG};
            border-top-left-radius: 9px;
            border-top-right-radius: 9px;
            border-bottom: 1px solid {self.ROW_BORDER};
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(14, 8, 14, 8)

        t_lbl = QLabel(title)
        t_lbl.setFont(AppTheme.font(10, "bold"))
        t_lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        h_layout.addWidget(t_lbl)

        cfu_lbl = QLabel("CFU")
        cfu_lbl.setFont(AppTheme.font(9, "bold"))
        cfu_lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        h_layout.addWidget(cfu_lbl, alignment=Qt.AlignmentFlag.AlignRight)

        c_layout.addWidget(header)

        # Body Scroll / List
        body_scroll = QScrollArea()
        body_scroll.setWidgetResizable(True)
        body_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        body_widget = QWidget()
        body_widget.setStyleSheet("background: transparent;")
        body_layout = QVBoxLayout(body_widget)
        body_layout.setContentsMargins(8, 8, 8, 8)
        body_layout.setSpacing(6)
        body_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        body_scroll.setWidget(body_widget)
        c_layout.addWidget(body_scroll)

        self.container_layout.addWidget(col_frame, stretch=1)
        return body_layout

    def create_subject_row(self, parent_layout, item, state):
        subject_name = item["subject"]
        status_color = self.get_status_color(state)

        row_frame = QFrame()
        row_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {AppTheme.CARD_ALT};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 6px;
            }}
            QFrame:hover {{
                border-color: {AppTheme.HOVER};
            }}
        """)
        r_layout = QHBoxLayout(row_frame)
        r_layout.setContentsMargins(0, 0, 8, 0)
        r_layout.setSpacing(6)

        # Status strip
        status_strip = QFrame()
        status_strip.setFixedWidth(5)
        status_strip.setStyleSheet(f"""
            background-color: {status_color};
            border-top-left-radius: 5px;
            border-bottom-left-radius: 5px;
            border: none;
        """)
        r_layout.addWidget(status_strip)

        # Subject button
        btn = QPushButton(subject_name)
        btn.setFont(AppTheme.font(9))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {AppTheme.TEXT};
                border: none;
                text-align: left;
                padding: 6px 4px;
            }}
            QPushButton:hover {{
                color: {AppTheme.INFO};
            }}
        """)
        btn.clicked.connect(
            lambda: self.app.study_plan_controller.insert_in_input(subject_name, self)
        )
        btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        btn.customContextMenuRequested.connect(
            lambda pos, name=subject_name, b=btn: self.app.study_plan_controller.show_menu(
                pos, name, b, self
            )
        )
        r_layout.addWidget(btn, stretch=1)

        # CFU entry
        entry = self.create_cfu_entry(item["cfu"])
        entry.editingFinished.connect(
            lambda year=item["year"], s=subject_name, e=entry: self.save_subject_cfu(year, s, e)
        )
        r_layout.addWidget(entry)

        parent_layout.addWidget(row_frame)

    def create_extra_credit_row(self, parent_layout, item):
        row_frame = QFrame()
        row_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {AppTheme.CARD_ALT};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 6px;
            }}
        """)
        r_layout = QHBoxLayout(row_frame)
        r_layout.setContentsMargins(0, 0, 8, 0)
        r_layout.setSpacing(6)

        status_strip = QFrame()
        status_strip.setFixedWidth(5)
        status_strip.setStyleSheet(f"""
            background-color: {self.EXTRA_STATUS};
            border-top-left-radius: 5px;
            border-bottom-left-radius: 5px;
            border: none;
        """)
        r_layout.addWidget(status_strip)

        lbl = QLabel(item["name"])
        lbl.setFont(AppTheme.font(9))
        lbl.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent; padding: 6px 4px;")
        r_layout.addWidget(lbl, stretch=1)

        entry = self.create_cfu_entry(item["cfu"])
        entry.editingFinished.connect(
            lambda name=item["name"], e=entry: self.save_extra_cfu(name, e)
        )
        r_layout.addWidget(entry)

        parent_layout.addWidget(row_frame)

    def create_cfu_entry(self, cfu):
        entry = QLineEdit()
        entry.setFixedWidth(40)
        entry.setAlignment(Qt.AlignmentFlag.AlignCenter)
        entry.setFont(AppTheme.font(9))
        entry.setText("" if cfu == 0 else str(cfu))
        entry.setStyleSheet(f"""
            QLineEdit {{
                background-color: {self.ROW_BG};
                color: {AppTheme.TEXT};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 4px;
                padding: 3px;
            }}
            QLineEdit:focus {{
                border-color: {AppTheme.PRIMARY};
            }}
        """)
        return entry

    def get_status_color(self, state):
        if state == 1:
            return self.DONE_STATUS
        if state == 0:
            return self.PENDING_STATUS
        return self.EMPTY_STATUS

    def save_subject_cfu(self, year, subject_name, entry):
        cfu = self.get_valid_cfu(entry)
        if cfu is None:
            return
        self.app.db.study_plans.update_subject_cfu(self.plan_type, year, subject_name, cfu)
        self.app.refresh.refresh_progress()

    def save_extra_cfu(self, item_name, entry):
        cfu = self.get_valid_cfu(entry)
        if cfu is None:
            return
        self.app.db.study_plans.update_extra_cfu(self.plan_type, item_name, cfu)
        self.app.refresh.refresh_progress()

    def get_valid_cfu(self, entry):
        value = entry.text().strip()
        if value == "":
            return 0
        if not value.isdigit():
            QMessageBox.warning(self, "CFU non validi", "Inserisci un numero intero positivo per i CFU.")
            entry.setFocus()
            return None
        return int(value)
