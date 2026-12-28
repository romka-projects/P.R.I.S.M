from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from ui.app_theme import AppTheme
from ui.components.donut_chart import (
    DEFAULT_CFU_YEAR_COLORS,
    DEFAULT_EXAM_COLORS,
    DonutCanvas,
    DonutChart,
    build_cfu_chart_data,
    build_exam_chart_data,
)
from ui.components.section_card import create_section_header


class ProgressSection(QFrame):
    HEADER_BG = AppTheme.HEADER
    ROW_BG = AppTheme.CARD
    ROW_BORDER = AppTheme.BORDER
    EXAM_COLORS = DEFAULT_EXAM_COLORS
    CFU_YEAR_COLORS = DEFAULT_CFU_YEAR_COLORS

    def __init__(self, root, colors):
        super().__init__(root)
        self.colors = colors
        self.exam_chart = None
        self.cfu_chart = None
        self.create_widgets()

    def create_widgets(self):
        self.setObjectName("ProgressCard")
        self.setStyleSheet(
            AppTheme.card_stylesheet("ProgressCard", bg=self.ROW_BG, border=self.ROW_BORDER)
        )

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        outer_layout.addWidget(
            create_section_header(
                "PROGRESSO DEL PERCORSO",
                bg=self.HEADER_BG,
                border=self.ROW_BORDER,
                margins=(14, 8, 14, 8),
            )
        )

        charts_row = QWidget()
        charts_row.setStyleSheet("background: transparent;")
        c_layout = QHBoxLayout(charts_row)
        c_layout.setContentsMargins(16, 16, 16, 16)
        c_layout.setSpacing(24)

        self.exam_chart = DonutChart(charts_row, "Percorso esami", self.colors, bg=self.ROW_BG)
        c_layout.addWidget(self.exam_chart)

        self.cfu_chart = DonutChart(charts_row, "Progresso CFU", self.colors, bg=self.ROW_BG)
        c_layout.addWidget(self.cfu_chart)

        outer_layout.addWidget(charts_row)

    def update(self, snapshot):
        self.update_exam_chart(
            snapshot.completed_exams,
            snapshot.planned_exams,
            snapshot.total_exams,
        )
        self.update_cfu_chart(
            snapshot.completed_cfu,
            snapshot.planned_cfu,
            snapshot.total_cfu,
            snapshot.cfu_by_year,
            snapshot.extra_cfu,
        )

    def set_legends_visible(self, visible):
        self.exam_chart.legend_visible = visible
        self.cfu_chart.legend_visible = visible
        self.exam_chart.refresh_legend_visibility()
        self.cfu_chart.refresh_legend_visibility()

    def update_exam_chart(self, completed, forecast, total):
        default_data, hover_data = build_exam_chart_data(
            completed,
            forecast,
            total,
            colors=self.EXAM_COLORS,
        )
        self.exam_chart.set_data(*default_data)
        self.exam_chart.set_hover_data(*hover_data)

    def update_cfu_chart(self, completed_cfu, planned_cfu, total_cfu, cfu_by_year, extra_cfu):
        default_data, hover_data = build_cfu_chart_data(
            completed_cfu,
            planned_cfu,
            total_cfu,
            cfu_by_year,
            extra_cfu,
            colors=self.CFU_YEAR_COLORS,
        )
        self.cfu_chart.set_data(*default_data)
        self.cfu_chart.set_hover_data(*hover_data)


__all__ = ["DonutCanvas", "DonutChart", "ProgressSection"]
