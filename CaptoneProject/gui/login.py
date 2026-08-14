"""
Login / Register window for BizManager Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui import theme
from gui.theme import configure_ttk
from services.auth_service import AuthService


class LoginWindow(tk.Tk):
    """Combined login + register window."""

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.auth = AuthService(db)
        self.logged_in_user = None

        self.title("BizManager Pro - Sign In")
        self.configure(bg=theme.BG)
        self.geometry("480x560")
        self.resizable(False, False)
        configure_ttk(self)

        self._build()

    def _build(self):
        # Header
        theme.label(self, "BizManager Pro", font=(theme.FONT, 26, "bold"),
                    fg=theme.PRIMARY, bg=theme.BG).pack(pady=(28, 0))
        theme.label(self, "Business Management System", font=(theme.FONT, 11),
                    fg=theme.MUTED, bg=theme.BG).pack()

        # Card
        card = theme.card(self, padx=30, pady=24)
        card.pack(pady=24, padx=36, fill="both", expand=True)

        notebook = ttk.Notebook(card)
        notebook.pack(fill="both", expand=True)

        notebook.add(self._login_tab(card), text="  Login  ")
        notebook.add(self._register_tab(card), text="  Register  ")

        theme.label(card, "Default accounts - admin/admin123 or cashier/cashier123",
                    font=(theme.FONT, 9), fg=theme.MUTED, bg=theme.CARD).pack(side="bottom", pady=(8, 0))

    # ---------- Login tab ----------

    def _login_tab(self, parent):
        tab = tk.Frame(parent, bg=theme.CARD)
        pad = tk.Frame(tab, bg=theme.CARD)
        pad.pack(expand=True)

        theme.label(pad, "Welcome back", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w")

        theme.label(pad, "Username", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(14, 2))
        self.login_user = theme.entry(pad, width=30)
        self.login_user.pack(fill="x")

        theme.label(pad, "Password", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(10, 2))
        self.login_pass = theme.entry(pad, width=30, show="*")
        self.login_pass.pack(fill="x")

        theme.button(pad, "Sign In", self.do_login, color=theme.PRIMARY, width=20).pack(pady=(18, 4))
        self.login_user.bind("<Return>", lambda e: self.do_login())
        self.login_pass.bind("<Return>", lambda e: self.do_login())
        return tab

    def do_login(self):
        try:
            user = self.auth.login(self.login_user.get(), self.login_pass.get())
        except ValueError as e:
            messagebox.showerror("Login Failed", str(e), parent=self)
            return
        self.logged_in_user = user
        self.destroy()

    # ---------- Register tab ----------

    def _register_tab(self, parent):
        tab = tk.Frame(parent, bg=theme.CARD)
        pad = tk.Frame(tab, bg=theme.CARD)
        pad.pack(expand=True)

        theme.label(pad, "Create account", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w")

        theme.label(pad, "Username", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(14, 2))
        self.reg_user = theme.entry(pad, width=30)
        self.reg_user.pack(fill="x")

        theme.label(pad, "Password", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(10, 2))
        self.reg_pass = theme.entry(pad, width=30, show="*")
        self.reg_pass.pack(fill="x")

        theme.label(pad, "Confirm password", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(10, 2))
        self.reg_confirm = theme.entry(pad, width=30, show="*")
        self.reg_confirm.pack(fill="x")

        theme.label(pad, "Role", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(10, 2))
        self.reg_role = ttk.Combobox(pad, values=["Staff", "Admin"], state="readonly", width=28)
        self.reg_role.set("Staff")
        self.reg_role.pack(fill="x")

        theme.button(pad, "Create Account", self.do_register, color=theme.GREEN, width=20).pack(pady=(18, 4))
        return tab

    def do_register(self):
        if self.reg_pass.get() != self.reg_confirm.get():
            messagebox.showerror("Register", "Passwords do not match.", parent=self)
            return
        try:
            self.auth.register(self.reg_user.get(), self.reg_pass.get(), self.reg_role.get())
        except ValueError as e:
            messagebox.showerror("Register", str(e), parent=self)
            return
        messagebox.showinfo("Success", "Account created. You can now log in.", parent=self)