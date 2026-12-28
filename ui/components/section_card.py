from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

from ui.app_theme import AppTheme


def create_section_header(
    title,
    hint=None,
    bg=None,
    border=None,
    margins=(16, 8, 16, 8),
):
    header = QFrame()
    header.setStyleSheet(f"""
        background-color: {bg or AppTheme.HEADER};
        border-top-left-radius: 9px;
        border-top-right-radius: 9px;
        border-bottom: 1px solid {border or AppTheme.BORDER};
    """)
    layout = QHBoxLayout(header)
    layout.setContentsMargins(*margins)

    title_lbl = QLabel(title)
    title_lbl.setFont(AppTheme.font(10, "bold"))
    title_lbl.setStyleSheet(f"color: {AppTheme.TEXT}; background: transparent;")
    layout.addWidget(title_lbl)

    if hint:
        layout.addStretch()
        hint_lbl = QLabel(hint)
        hint_lbl.setFont(AppTheme.font(8))
        hint_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; background: transparent;")
        layout.addWidget(hint_lbl)

    return header
