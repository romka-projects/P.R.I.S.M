from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (
    QPainter, QColor, QFont, QPen, QPainterPath, QLinearGradient
)
from PySide6.QtWidgets import QWidget

from ui.app_theme import AppTheme


class DailyDonut(QWidget):
    def __init__(self, parent=None, size=74, bg=None, pady=None):
        super().__init__(parent)
        self.size_val = size
        self.bg_color = bg or AppTheme.CARD
        self.setFixedSize(size, size)
        self.completed = 0
        self.total = 0

    def draw(self, completed, total):
        self.completed = max(0, completed)
        self.total = max(0, total)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w = self.width()
        h = self.height()
        outer_pad = 5.0
        inner_pad = 18.0

        outer_rect = QRectF(outer_pad, outer_pad, w - 2 * outer_pad, h - 2 * outer_pad)
        inner_rect = QRectF(inner_pad, inner_pad, w - 2 * inner_pad, h - 2 * inner_pad)

        # Background Track
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(AppTheme.HEADER))
        painter.drawPie(outer_rect, 0, 360 * 16)

        pct = (self.completed / self.total) if self.total else 0
        if pct > 0:
            painter.setBrush(QColor(AppTheme.SUCCESS))
            span = int(-360 * 16 * pct)
            painter.drawPie(outer_rect, 90 * 16, span)

        # Cutout center
        painter.setBrush(QColor(self.bg_color))
        painter.drawEllipse(inner_rect)

        # Text
        painter.setPen(QColor(AppTheme.TEXT))
        painter.setFont(AppTheme.font(9, "bold"))
        painter.drawText(inner_rect, Qt.AlignmentFlag.AlignCenter, f"{int(pct * 100)}%")
        painter.end()


class OverallBarsChart(QWidget):
    def __init__(self, canvas_or_parent=None):
        super().__init__(canvas_or_parent if isinstance(canvas_or_parent, QWidget) else None)
        self.day_stats = []
        self.setMinimumHeight(86)

    def draw(self, day_stats):
        self.day_stats = list(day_stats)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w = self.width()
        h = self.height()
        chart_bottom = h - 20.0
        chart_top = 10.0
        bar_area = max(10.0, chart_bottom - chart_top)

        max_total = max((total for _, _, total in self.day_stats), default=1) or 1
        num_bars = max(len(self.day_stats), 7)
        gap = 8.0
        bar_width = max(10.0, (w - gap * (num_bars + 1)) / num_bars)

        for index, (label, completed, total) in enumerate(self.day_stats):
            x = gap + index * (bar_width + gap)
            tot_h = bar_area * (total / max_total) if total else 4.0
            comp_h = bar_area * (completed / max_total) if completed else 0.0

            # Draw background/total bar
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(AppTheme.HEADER))
            tot_rect = QRectF(x, chart_bottom - tot_h, bar_width, tot_h)
            painter.drawRoundedRect(tot_rect, 3, 3)

            # Draw completed progress bar
            if comp_h > 0:
                painter.setBrush(QColor(AppTheme.SUCCESS))
                comp_rect = QRectF(x, chart_bottom - comp_h, bar_width, comp_h)
                painter.drawRoundedRect(comp_rect, 3, 3)

            # Draw day label
            painter.setPen(QColor(AppTheme.TEXT_MUTED))
            painter.setFont(AppTheme.font(7, "bold"))
            lbl_rect = QRectF(x - 2, chart_bottom + 3, bar_width + 4, 16)
            painter.drawText(lbl_rect, Qt.AlignmentFlag.AlignCenter, label)

        painter.end()


class TrendLineChart(QWidget):
    def __init__(self, canvas_or_parent=None):
        super().__init__(canvas_or_parent if isinstance(canvas_or_parent, QWidget) else None)
        self.stats = []
        self.chart_title = ""
        self.setMinimumHeight(96)

    def draw(self, stats, title=""):
        self.stats = list(stats)
        self.chart_title = title
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w = self.width()
        h = self.height()
        left = 28.0
        right = w - 16.0
        top = 20.0
        bottom = h - 22.0

        if self.chart_title:
            painter.setPen(QColor(AppTheme.TEXT_DIM))
            painter.setFont(AppTheme.font(8, "bold"))
            painter.drawText(QRectF(left, 2, right - left, 16), Qt.AlignmentFlag.AlignRight, self.chart_title)

        # Horizontal guidelines (0, 50, 100)
        grid_pen = QPen(QColor(AppTheme.HEADER), 1, Qt.PenStyle.DashLine)
        for marker in (0, 50, 100):
            y = bottom - ((bottom - top) * (marker / 100.0))
            painter.setPen(grid_pen)
            painter.drawLine(QPointF(left, y), QPointF(right, y))

            painter.setPen(QColor(AppTheme.TEXT_DIM))
            painter.setFont(AppTheme.font(7))
            painter.drawText(QRectF(2, y - 6, 22, 12), Qt.AlignmentFlag.AlignRight, str(marker))

        if not self.stats:
            painter.end()
            return

        step = (right - left) / max(len(self.stats) - 1, 1)
        points = []

        for index, (label, completed, total) in enumerate(self.stats):
            pct = (completed / total * 100.0) if total else 0.0
            x = left + index * step
            y = bottom - ((bottom - top) * (pct / 100.0))
            points.append((QPointF(x, y), label))

            # Draw x axis label
            painter.setPen(QColor(AppTheme.TEXT_MUTED))
            painter.setFont(AppTheme.font(7, "bold"))
            painter.drawText(QRectF(x - 18, bottom + 4, 36, 14), Qt.AlignmentFlag.AlignCenter, label)

        if len(points) > 1:
            # Build smooth curved path
            path = QPainterPath()
            path.moveTo(points[0][0])
            for i in range(len(points) - 1):
                p0 = points[i][0]
                p1 = points[i + 1][0]
                ctrl1 = QPointF(p0.x() + (p1.x() - p0.x()) / 2.0, p0.y())
                ctrl2 = QPointF(p0.x() + (p1.x() - p0.x()) / 2.0, p1.y())
                path.cubicTo(ctrl1, ctrl2, p1)

            # Gradient under the curve
            fill_path = QPainterPath(path)
            fill_path.lineTo(points[-1][0].x(), bottom)
            fill_path.lineTo(points[0][0].x(), bottom)
            fill_path.closeSubpath()

            grad = QLinearGradient(0, top, 0, bottom)
            grad.setColorAt(0, AppTheme.color_with_alpha(AppTheme.CHART_AREA, 80))
            grad.setColorAt(1, AppTheme.color_with_alpha(AppTheme.CHART_AREA, 5))
            painter.fillPath(fill_path, grad)

            # Line stroke
            line_pen = QPen(QColor(AppTheme.INFO), 2.5)
            line_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.strokePath(path, line_pen)

            # Points dots
            for pt, _ in points:
                painter.setPen(QColor(AppTheme.CARD))
                painter.setBrush(QColor(AppTheme.INFO))
                painter.drawEllipse(pt, 3.5, 3.5)

        painter.end()
