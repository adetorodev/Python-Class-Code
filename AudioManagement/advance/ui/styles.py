"""Qt Style Sheets (QSS) themes."""


def _palette(bg, card, accent, text, muted, border, input_bg):
    return {
        "bg": bg,
        "card": card,
        "accent": accent,
        "text": text,
        "muted": muted,
        "border": border,
        "input": input_bg,
    }


THEMES = {
    "Dark": _palette(
        bg="#0f172a", card="#1e293b", accent="#6366f1",
        text="#f1f5f9", muted="#94a3b8", border="#334155", input_bg="#0b1120",
    ),
    "Light": _palette(
        bg="#f1f5f9", card="#ffffff", accent="#4f46e5",
        text="#0f172a", muted="#64748b", border="#e2e8f0", input_bg="#ffffff",
    ),
    "Midnight": _palette(
        bg="#0a0a12", card="#16162a", accent="#8b5cf6",
        text="#e5e7eb", muted="#6b7280", border="#24243f", input_bg="#0d0d1a",
    ),
    "Blue": _palette(
        bg="#0b1b33", card="#132a4a", accent="#3b82f6",
        text="#e0f2fe", muted="#7aa2cc", border="#1d3a63", input_bg="#081a30",
    ),
    "AMOLED": _palette(
        bg="#000000", card="#0a0a0a", accent="#22c55e",
        text="#fafafa", muted="#525252", border="#1a1a1a", input_bg="#000000",
    ),
}


def build_qss(pal):
    return f"""
    * {{
        font-family: 'Segoe UI', 'Arial';
        font-size: 13px;
        color: {pal['text']};
    }}
    QMainWindow, QDialog, QWidget {{
        background-color: {pal['bg']};
    }}
    QLabel {{
        background: transparent;
        color: {pal['text']};
    }}
    QLabel#title {{
        font-size: 22px;
        font-weight: 700;
        color: {pal['text']};
    }}
    QLabel#section {{
        font-size: 14px;
        font-weight: 600;
        color: {pal['accent']};
        padding: 4px 0;
    }}
    QLabel#muted {{ color: {pal['muted']}; }}
    QFrame#card {{
        background-color: {pal['card']};
        border: 1px solid {pal['border']};
        border-radius: 10px;
    }}
    QLineEdit, QComboBox, QSpinBox {{
        background-color: {pal['input']};
        border: 1px solid {pal['border']};
        border-radius: 6px;
        padding: 7px 10px;
        selection-background-color: {pal['accent']};
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {pal['accent']};
    }}
    QPushButton {{
        background-color: {pal['accent']};
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {pal['accent']}e6;
    }}
    QPushButton:pressed {{
        background-color: {pal['accent']}cc;
    }}
    QPushButton:disabled {{
        background-color: {pal['border']};
        color: {pal['muted']};
    }}
    QPushButton#ghost {{
        background-color: transparent;
        color: {pal['accent']};
        border: 1px solid {pal['accent']};
    }}
    QPushButton#ghost:hover {{
        background-color: {pal['accent']}22;
    }}
    QPushButton#danger {{
        background-color: #ef4444;
    }}
    QPushButton#side {{
        background-color: transparent;
        color: {pal['muted']};
        text-align: left;
        padding: 10px 14px;
        border-radius: 6px;
    }}
    QPushButton#side:checked, QPushButton#side:hover {{
        background-color: {pal['card']};
        color: {pal['accent']};
    }}
    QListWidget, QTableWidget, QTreeWidget {{
        background-color: {pal['input']};
        border: 1px solid {pal['border']};
        border-radius: 8px;
        padding: 4px;
        outline: none;
    }}
    QListWidget::item {{
        padding: 8px 10px;
        border-radius: 6px;
    }}
    QListWidget::item:hover {{
        background-color: {pal['card']};
    }}
    QListWidget::item:selected {{
        background-color: {pal['accent']}33;
        color: {pal['accent']};
    }}
    QHeaderView::section {{
        background-color: {pal['card']};
        color: {pal['muted']};
        border: none;
        border-bottom: 1px solid {pal['border']};
        padding: 6px;
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {pal['border']};
        border-radius: 3px;
    }}
    QSlider::sub-page:horizontal {{
        background: {pal['accent']};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {pal['text']};
        width: 14px;
        height: 14px;
        margin: -4px 0;
        border-radius: 7px;
    }}
    QSlider::groove:vertical {{
        width: 6px;
        background: {pal['border']};
        border-radius: 3px;
    }}
    QSlider::sub-page:vertical {{
        background: {pal['accent']};
        border-radius: 3px;
    }}
    QSlider::handle:vertical {{
        background: {pal['text']};
        width: 14px;
        height: 14px;
        margin: 0 -4px;
        border-radius: 7px;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {pal['border']};
        border-radius: 5px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{ background: {pal['muted']}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QTabWidget::pane {{ border: none; }}
    QTabBar::tab {{
        background: transparent;
        color: {pal['muted']};
        padding: 10px 20px;
        border-bottom: 2px solid transparent;
    }}
    QTabBar::tab:selected {{
        color: {pal['accent']};
        border-bottom: 2px solid {pal['accent']};
    }}
    QMenuBar {{
        background-color: {pal['bg']};
        color: {pal['text']};
    }}
    QMenuBar::item:selected {{ background-color: {pal['card']}; }}
    QMenu {{
        background-color: {pal['card']};
        border: 1px solid {pal['border']};
        border-radius: 8px;
        padding: 6px;
    }}
    QMenu::item:selected {{ background-color: {pal['accent']}33; }}
    QMessageBox {{ background-color: {pal['bg']}; }}
    QCheckBox::indicator {{
        width: 16px; height: 16px;
        border: 1px solid {pal['border']};
        border-radius: 4px;
        background: {pal['input']};
    }}
    QCheckBox::indicator:checked {{
        background: {pal['accent']};
        border-color: {pal['accent']};
    }}
    """


def apply_theme(app, theme_name):
    pal = THEMES.get(theme_name, THEMES["Dark"])
    app.setStyleSheet(build_qss(pal))
    return pal