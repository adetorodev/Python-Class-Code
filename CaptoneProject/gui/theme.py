"""
Theme and widget styling for BizManager Pro.

A modern, colourful dark theme built on plain tkinter + ttk.
"""

import tkinter as tk
from tkinter import ttk


# ---------- Colour palette ----------
BG        = "#0f172a"
CARD      = "#1e293b"
CARD_ALT  = "#334155"
ENTRY_BG  = "#0b1120"
BORDER    = "#475569"
TEXT      = "#f8fafc"
MUTED     = "#94a3b8"

PRIMARY   = "#6366f1"   # indigo
PRIMARY_D = "#4f46e5"
GREEN     = "#22c55e"
BLUE      = "#3b82f6"
AMBER     = "#f59e0b"
RED       = "#ef4444"
CYAN      = "#06b6d4"
PINK      = "#ec4899"

FONT      = "Segoe UI"
FONT_TITLE = (FONT, 18, "bold")
FONT_HEAD  = (FONT, 13, "bold")
FONT_BODY  = (FONT, 11)
FONT_SMALL = (FONT, 9)
FONT_BTN   = (FONT, 11, "bold")


def configure_ttk(root):
    """Set up ttk styles used by tables and comboboxes."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        "Treeview",
        background=ENTRY_BG,
        fieldbackground=ENTRY_BG,
        foreground=TEXT,
        borderwidth=0,
        rowheight=30,
        font=FONT_BODY,
    )
    style.configure(
        "Treeview.Heading",
        background=CARD_ALT,
        foreground=TEXT,
        font=(FONT, 10, "bold"),
        padding=6,
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", PRIMARY_D)],
        foreground=[("selected", "#ffffff")],
    )
    style.map(
        "Treeview.Heading",
        background=[("active", BORDER)],
    )

    style.configure(
        "TCombobox",
        fieldbackground=ENTRY_BG,
        background=ENTRY_BG,
        foreground=TEXT,
        arrowcolor=TEXT,
        bordercolor=BORDER,
        padding=6,
        font=FONT_BODY,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", ENTRY_BG)],
        selectbackground=[("readonly", ENTRY_BG)],
        selectforeground=[("readonly", TEXT)],
    )

    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", background=CARD, foreground=MUTED, padding=(16, 8), font=(FONT, 10, "bold"))
    style.map("TNotebook.Tab", background=[("selected", CARD_ALT)], foreground=[("selected", TEXT)])

    style.configure("TProgressbar", background=GREEN, troughcolor=ENTRY_BG, borderwidth=0)


def styled_frame(parent, bg=CARD):
    return tk.Frame(parent, bg=bg)


def card(parent, bg=CARD, padx=0, pady=0):
    """A rounded card-like frame."""
    frame = tk.Frame(parent, bg=bg, highlightbackground=BORDER, highlightthickness=1, bd=0)
    return frame


def label(parent, text="", font=FONT_BODY, fg=TEXT, bg=CARD, anchor="w", **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, anchor=anchor, **kw)


def entry(parent, placeholder="", width=28, bg=ENTRY_BG, show=None):
    box = tk.Entry(
        parent,
        font=FONT_BODY,
        bg=bg,
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        bd=0,
        width=width,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=PRIMARY,
        show=show,
    )
    if placeholder:
        box.insert(0, placeholder)
        box.bind("<FocusIn>", lambda e: _clear_ph(e, placeholder))
        box.bind("<FocusOut>", lambda e: _restore_ph(e, placeholder))
    return box


def _clear_ph(event, ph):
    if event.widget.get() == ph:
        event.widget.delete(0, tk.END)


def _restore_ph(event, ph):
    if event.widget.get() == "":
        event.widget.insert(0, ph)


def button(parent, text, command, color=PRIMARY, width=None, padx=14, pady=8, font=FONT_BTN):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=font,
        bg=color,
        fg="#ffffff",
        activebackground=color,
        activeforeground="#ffffff",
        relief="flat",
        bd=0,
        width=width,
        padx=padx,
        pady=pady,
        cursor="hand2",
    )


def ghost_button(parent, text, command, color=PRIMARY, width=None):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=FONT_BTN,
        bg=CARD,
        fg=color,
        activebackground=CARD_ALT,
        activeforeground=color,
        relief="flat",
        bd=1,
        highlightthickness=1,
        highlightbackground=color,
        highlightcolor=color,
        width=width,
        padx=12,
        pady=7,
        cursor="hand2",
    )


def pill(parent, text, color=PRIMARY, font=FONT_HEAD):
    return tk.Label(parent, text=text, font=font, bg=color, fg="#ffffff", padx=14, pady=8)


def stat_card(parent, title, color):
    card = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1, bd=0)
    tk.Label(card, text=title, font=FONT_SMALL, fg=MUTED, bg=CARD).pack(anchor="w", padx=14, pady=(12, 0))
    value = tk.Label(card, text="0", font=(FONT, 26, "bold"), fg=color, bg=CARD)
    value.pack(anchor="w", padx=14, pady=(0, 12))
    card.value_label = value
    return card