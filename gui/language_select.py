import tkinter as tk

from gui.common import BG, BLUE, FG, clear
from gui.input_gui import show_input_screen

# Only languages the model was trained on are enabled.
LANGUAGES = {"Python": True, "Java": False, "C++": False}


def show_language_screen(root):
    clear(root)
    frame = tk.Frame(root, bg=BG)
    frame.pack(expand=True)

    tk.Label(frame, text="Select Language", font=("Segoe UI", 20, "bold"),
             fg=FG, bg=BG).pack(pady=30)

    for lang, enabled in LANGUAGES.items():
        text = lang if enabled else f"{lang} (coming soon)"
        tk.Button(
            frame, text=text, font=("Segoe UI", 14), width=22, height=2,
            bg=BLUE if enabled else "#444444", fg=FG, bd=0,
            cursor="hand2" if enabled else "arrow",
            state="normal" if enabled else "disabled",
            command=lambda l=lang: show_input_screen(
                root, l, on_back=lambda: show_language_screen(root)),
        ).pack(pady=10)
