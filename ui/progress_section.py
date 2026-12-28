from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QFont, QPen
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame
)

from ui.app_theme import AppTheme


class DonutCanvas(QWidget):
    def __init__(self, chart, size=160):
        super().__init__()
        self.chart = chart
        self.size_val = size
        self.setFixedSize(size, size)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

    def enterEvent(self, event):
        self.chart.show_hover_data()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.chart.show_default_data()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w = float(self.width())
        h = float(self.height())
        stroke_width = 16.0
        pad = stroke_width / 2.0 + 4.0

        ring_rect = QRectF(pad, pad, w - 2 * pad, h - 2 * pad)

        # 1. Background ring track (subtle dark slate)
        bg_pen = QPen(QColor(AppTheme.CARD_ALT), stroke_width)
        bg_pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(bg_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(ring_rect, 0, 360 * 16)

        # 2. Segments
        start_angle = 90 * 16
        used = 0
        total = max(1, self.chart.total)

        for value, color in self.chart.segments:
            remaining = max(total - used, 0)
            draw_val = min(value, remaining)
            if draw_val <= 0:
                continue
            span = int(-360 * 16 * (draw_val / total))
            seg_pen = QPen(QColor(color), stroke_width)
            seg_pen.setCapStyle(Qt.PenCapStyle.FlatCap)
            painter.setPen(seg_pen)
            painter.drawArc(ring_rect, start_angle, span)
            start_angle += span
            used += draw_val

        # 3. Center percentage & detail
        painter.setPen(QColor(AppTheme.TEXT))
        painter.setFont(AppTheme.font(15, "bold"))
        text_w = w - 2 * (pad + stroke_width)
        center_rect = QRectF((w - text_w) / 2, h * 0.32, text_w, 26)
        painter.drawText(center_rect, Qt.AlignmentFlag.AlignCenter, self.chart.center_text)

        painter.setPen(QColor(AppTheme.TEXT_MUTED))
        painter.setFont(AppTheme.font(8))
        detail_rect = QRectF((w - text_w) / 2, center_rect.bottom(), text_w, 20)
        painter.drawText(detail_rect, Qt.AlignmentFlag.AlignCenter, self.chart.detail_text)

        painter.end()


class DonutChart(QWidget):
    DEFAULT_SIZE = 160

    def __init__(self, parent=None, title="", colors=None, size=None, bg=None):
        super().__init__(parent)
        self.colors = colors or AppTheme.colors()
        self.bg_color = bg or AppTheme.CARD
        self.size = size or self.DEFAULT_SIZE
        self.title_text = title

        self.segments = []
        self.total = 1
        self.center_text = "0%"
        self.detail_text = ""
        self.default_data = None
        self.hover_data = None
        self.is_hovered = False
        self.legend_visible = True
        self.current_legend_items = ()

        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("background: transparent;")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(4, 2, 4, 4)
        self.main_layout.setSpacing(6)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if self.title_text:
            self.title_label = QLabel(self.title_text)
            self.title_label.setFont(AppTheme.font(10, "bold"))
            self.title_label.setStyleSheet("color: #f0f6fc; background: transparent;")
            self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.main_layout.addWidget(self.title_label)

        self.canvas = DonutCanvas(self, size=self.size)
        self.main_layout.addWidget(self.canvas, alignment=Qt.AlignmentFlag.AlignCenter)

        self.legend_frame = QWidget()
        self.legend_frame.setStyleSheet("background: transparent;")
        self.legend_layout = QGridLayout(self.legend_frame)
        self.legend_layout.setContentsMargins(0, 2, 0, 0)
        self.legend_layout.setSpacing(6)
        self.legend_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.legend_frame)

    @property
    def frame(self):
        return self

    def set_data(self, segments, total, center_text, detail_text, legend_items):
        self.default_data = (segments, total, center_text, detail_text, legend_items)
        if self.is_hovered and self.hover_data:
            self.apply_data(*self.hover_data)
        else:
            self.apply_data(*self.default_data)

    def set_hover_data(self, segments, total, center_text, detail_text, legend_items):
        self.hover_data = (segments, total, center_text, detail_text, legend_items)
        if self.is_hovered:
            self.apply_data(*self.hover_data)

    def show_hover_data(self, event=None):
        self.is_hovered = True
        if self.hover_data:
            self.apply_data(*self.hover_data)

    def show_default_data(self, event=None):
        self.is_hovered = False
        if self.default_data:
            self.apply_data(*self.default_data)

    def apply_data(self, segments, total, center_text, detail_text, legend_items):
        self.segments = [(max(0, val), col) for val, col in segments if val > 0]
        self.total = max(1, total)
        self.center_text = center_text
        self.detail_text = detail_text
        self.canvas.update()
        self.update_legend(legend_items)

    def update_legend(self, legend_items):
        self.current_legend_items = legend_items
        while self.legend_layout.count():
            item = self.legend_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        num_items = len(legend_items)
        max_cols = 3 if num_items > 3 else num_items

        for idx, (text, color) in enumerate(legend_items):
            row = idx // max_cols
            col = idx % max_cols

            pill = QWidget()
            pill.setStyleSheet("background: transparent;")
            pill_layout = QHBoxLayout(pill)
            pill_layout.setContentsMargins(2, 0, 2, 0)
            pill_layout.setSpacing(4)

            dot = QFrame()
            dot.setFixedSize(7, 7)
            dot.setStyleSheet(f"background-color: {color}; border-radius: 3px; border: none;")
            pill_layout.addWidget(dot)

            lbl = QLabel(text)
            lbl.setFont(AppTheme.font(8))
            lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
            pill_layout.addWidget(lbl)

            self.legend_layout.addWidget(pill, row, col, Qt.AlignmentFlag.AlignCenter)

        self.refresh_legend_visibility()

    def refresh_legend_visibility(self):
        self.legend_frame.setVisible(self.legend_visible)


class ProgressSection(QFrame):
    HEADER_BG = AppTheme.HEADER
    ROW_BG = AppTheme.CARD
    ROW_BORDER = AppTheme.BORDER
    EXAM_COLORS = {
        "completed": AppTheme.SUCCESS_TEXT,
        "planned": AppTheme.PLANNED,
    }
    CFU_YEAR_COLORS = {
        1: AppTheme.YEAR_1,
        2: AppTheme.YEAR_2,
        3: AppTheme.YEAR_3,
        "extra": AppTheme.EXTRA,
    }

    def __init__(self, root, colors):
        super().__init__(root)
        self.colors = colors
        self.exam_chart = None
        self.cfu_chart = None
        self.create_widgets()

    def create_widgets(self):
        self.setStyleSheet(f"""
            QFrame#ProgressCard {{
                background-color: {self.ROW_BG};
                border: 1px solid {self.ROW_BORDER};
                border-radius: 10px;
            }}
        """)
        self.setObjectName("ProgressCard")

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        header_bar = QFrame()
        header_bar.setStyleSheet(f"""
            background-color: {self.HEADER_BG};
            border-top-left-radius: 9px;
            border-top-right-radius: 9px;
            border-bottom: 1px solid {self.ROW_BORDER};
        """)
        h_layout = QHBoxLayout(header_bar)
        h_layout.setContentsMargins(14, 8, 14, 8)
        lbl = QLabel("PROGRESSO DEL PERCORSO")
        lbl.setFont(AppTheme.font(10, "bold"))
        lbl.setStyleSheet("color: #f0f6fc; background: transparent;")
        h_layout.addWidget(lbl)
        outer_layout.addWidget(header_bar)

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
        planned_only = max(0, forecast - completed)
        real_percentage = (completed / total) * 100 if total else 0
        forecast_percentage = (forecast / total) * 100 if total else 0

        segments = [(completed, self.EXAM_COLORS["completed"])]
        if planned_only > 0:
            segments.append((planned_only, self.EXAM_COLORS["planned"]))

        display_percentage = forecast_percentage if planned_only > 0 else real_percentage
        display_detail = f"Totale {forecast}/{total}" if planned_only > 0 else f"Superati {completed}/{total}"

        self.exam_chart.set_data(
            segments,
            total,
            f"{display_percentage:.1f}%",
            display_detail,
            (
                ("Superati", self.EXAM_COLORS["completed"]),
                ("Pianificati", self.EXAM_COLORS["planned"]),
            ),
        )
        self.exam_chart.set_hover_data(
            [(completed, self.EXAM_COLORS["completed"])],
            total,
            f"{real_percentage:.1f}%",
            f"Superati {completed}/{total}",
            (
                ("Superati", self.EXAM_COLORS["completed"]),
                ("Pianificati", self.EXAM_COLORS["planned"]),
            ),
        )

    def update_cfu_chart(self, completed_cfu, planned_cfu, total_cfu, cfu_by_year, extra_cfu):
        percentage = (completed_cfu / total_cfu) * 100 if total_cfu else 0
        forecast_percentage = (planned_cfu / total_cfu) * 100 if total_cfu else 0
        planned_only = max(0, planned_cfu - completed_cfu)
        completed_segments = [
            (cfu_by_year.get(1, 0), self.CFU_YEAR_COLORS[1]),
            (cfu_by_year.get(2, 0), self.CFU_YEAR_COLORS[2]),
            (cfu_by_year.get(3, 0), self.CFU_YEAR_COLORS[3]),
            (extra_cfu, self.CFU_YEAR_COLORS["extra"]),
        ]
        legend_items = (
            ("Anno 1", self.CFU_YEAR_COLORS[1]),
            ("Anno 2", self.CFU_YEAR_COLORS[2]),
            ("Anno 3", self.CFU_YEAR_COLORS[3]),
            ("Tesi/Tirocinio", self.CFU_YEAR_COLORS["extra"]),
            ("Previsti", AppTheme.PLANNED),
        )

        segments = [*completed_segments]
        if planned_only > 0:
            segments.append((planned_only, AppTheme.PLANNED))

        display_percentage = forecast_percentage if planned_only > 0 else percentage
        display_detail = f"Totale {planned_cfu}/{total_cfu} CFU" if planned_only > 0 else f"{completed_cfu}/{total_cfu} CFU"

        self.cfu_chart.set_data(
            segments,
            total_cfu,
            f"{display_percentage:.1f}%",
            display_detail,
            legend_items,
        )
        self.cfu_chart.set_hover_data(
            completed_segments,
            total_cfu,
            f"{percentage:.1f}%",
            f"Superati {completed_cfu}/{total_cfu} CFU",
            legend_items,
        )
