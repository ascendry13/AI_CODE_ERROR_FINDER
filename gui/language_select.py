import tkinter as tk

from gui.common import BG, BLUE, FG, clear
from gui.input_gui import show_input_screen


def show_language_screen(root):
    clear(root)
    frame = tk.Frame(root, bg=BG)
    frame.pack(expand=True)

    tk.Label(
        frame,
        text="AI Code Error Finder",
        font=("Segoe UI", 20, "bold"),
        fg=FG,
        bg=BG,
    ).pack(pady=(20, 8))

    tk.Label(
        frame,
        text="Python Syntax & Typo Repair (CodeT5-small)",
        font=("Segoe UI", 11),
        fg="#aaaaaa",
        bg=BG,
    ).pack(pady=(0, 25))

    tk.Button(
        frame,
        text="Start with Python",
        font=("Segoe UI", 14),
        width=22,
        height=2,
        bg=BLUE,
        fg=FG,
        bd=0,
        cursor="hand2",
        command=lambda: show_input_screen(
            root, "Python", on_back=lambda: show_language_screen(root)
        ),
    ).pack(pady=10)
