"""Aydinlik ve karanlik tema tanimlari ile ttk stil uygulayicisi."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

LIGHT = {
    "name": "light",
    "bg": "#f5f6fa",
    "fg": "#1e272e",
    "panel": "#ffffff",
    "border": "#d2d6de",
    "accent": "#2563eb",
    "accent_fg": "#ffffff",
    "tree_bg": "#ffffff",
    "tree_fg": "#1e272e",
    "tree_stripe": "#eef2f7",
    "tree_sel_bg": "#2563eb",
    "tree_sel_fg": "#ffffff",
    "head_bg": "#e4e8ee",
    "head_fg": "#1e272e",
    "head_active": "#d0d7e2",
    "entry_bg": "#ffffff",
    "entry_fg": "#1e272e",
    "status_bg": "#e4e8ee",
    "status_fg": "#404a55",
}

DARK = {
    "name": "dark",
    "bg": "#1e1e2e",
    "fg": "#e2e8f0",
    "panel": "#27273a",
    "border": "#3b3b52",
    "accent": "#7aa2f7",
    "accent_fg": "#0f0f17",
    "tree_bg": "#232334",
    "tree_fg": "#e2e8f0",
    "tree_stripe": "#2a2a3e",
    "tree_sel_bg": "#7aa2f7",
    "tree_sel_fg": "#0f0f17",
    "head_bg": "#32324a",
    "head_fg": "#e2e8f0",
    "head_active": "#3d3d5c",
    "entry_bg": "#2e2e44",
    "entry_fg": "#e2e8f0",
    "status_bg": "#181825",
    "status_fg": "#a6adc8",
}

THEMES = {"light": LIGHT, "dark": DARK}


def apply_theme(root: tk.Tk, theme: dict) -> None:
    """Verilen temayi pencereye ve tum ttk bilesenlerine uygular."""
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=theme["bg"])

    style.configure(".", background=theme["bg"], foreground=theme["fg"],
                    fieldbackground=theme["entry_bg"], bordercolor=theme["border"],
                    lightcolor=theme["panel"], darkcolor=theme["bg"])

    style.configure("TFrame", background=theme["bg"])
    style.configure("Panel.TFrame", background=theme["panel"])
    style.configure("TLabel", background=theme["bg"], foreground=theme["fg"])
    style.configure("Status.TLabel", background=theme["status_bg"],
                    foreground=theme["status_fg"], padding=(8, 4))

    style.configure("TButton", background=theme["panel"], foreground=theme["fg"],
                    bordercolor=theme["border"], focuscolor=theme["accent"],
                    padding=(10, 5))
    style.map("TButton",
              background=[("active", theme["head_active"]), ("pressed", theme["head_bg"])])

    style.configure("Accent.TButton", background=theme["accent"],
                    foreground=theme["accent_fg"], bordercolor=theme["accent"])
    style.map("Accent.TButton",
              background=[("active", theme["accent"]), ("pressed", theme["accent"])])

    style.configure("TEntry", fieldbackground=theme["entry_bg"],
                    foreground=theme["entry_fg"], insertcolor=theme["entry_fg"],
                    bordercolor=theme["border"])
    style.configure("TCombobox", fieldbackground=theme["entry_bg"],
                    foreground=theme["entry_fg"], background=theme["panel"],
                    arrowcolor=theme["fg"], bordercolor=theme["border"])
    style.map("TCombobox",
              fieldbackground=[("readonly", theme["entry_bg"])],
              foreground=[("readonly", theme["entry_fg"])])

    style.configure("Treeview", background=theme["tree_bg"],
                    foreground=theme["tree_fg"], fieldbackground=theme["tree_bg"],
                    bordercolor=theme["border"], rowheight=26)
    style.map("Treeview",
              background=[("selected", theme["tree_sel_bg"])],
              foreground=[("selected", theme["tree_sel_fg"])])

    style.configure("Treeview.Heading", background=theme["head_bg"],
                    foreground=theme["head_fg"], bordercolor=theme["border"],
                    padding=(8, 6), relief="flat")
    style.map("Treeview.Heading",
              background=[("active", theme["head_active"])])

    style.configure("Vertical.TScrollbar", background=theme["panel"],
                    troughcolor=theme["bg"], bordercolor=theme["border"],
                    arrowcolor=theme["fg"])
    style.configure("Horizontal.TScrollbar", background=theme["panel"],
                    troughcolor=theme["bg"], bordercolor=theme["border"],
                    arrowcolor=theme["fg"])

    # Combobox acilir listesi ttk ile stillenemez, option db kullanilir
    root.option_add("*TCombobox*Listbox.background", theme["entry_bg"])
    root.option_add("*TCombobox*Listbox.foreground", theme["entry_fg"])
    root.option_add("*TCombobox*Listbox.selectBackground", theme["accent"])
    root.option_add("*TCombobox*Listbox.selectForeground", theme["accent_fg"])
