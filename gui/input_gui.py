import tkinter as tk
from tkinter import messagebox

from gui.common import BG, FG, GREEN, PANEL, clear
from gui.result_gui import open_result_window


def show_input_screen(root, language, on_back):
    clear(root)

    tk.Label(root, text=f"{language} Code Input", font=("Segoe UI", 18, "bold"),
             fg=FG, bg=BG).pack(pady=10)

    frame = tk.Frame(root, bg=BG)
    frame.pack(fill="both", expand=True, padx=20, pady=5)
    scroll = tk.Scrollbar(frame)
    scroll.pack(side="right", fill="y")
    input_box = tk.Text(frame, bg=PANEL, fg=FG, insertbackground=FG,
                        font=("Consolas", 12), yscrollcommand=scroll.set)
    input_box.pack(side="left", fill="both", expand=True)
    scroll.config(command=input_box.yview)

    def process():
        code = input_box.get("1.0", "end-1c")
        if not code.strip():
            messagebox.showwarning("Empty input", "Please paste some code first.")
            return
        open_result_window(root, language, code)

    buttons = tk.Frame(root, bg=BG)
    buttons.pack(pady=15)
    tk.Button(buttons, text="Back", command=on_back, bg="#444444", fg=FG,
              font=("Segoe UI", 12), width=10).pack(side="left", padx=10)
    tk.Button(buttons, text="Fix Error", command=process, bg=GREEN, fg=FG,
              font=("Segoe UI", 12), width=15).pack(side="left", padx=10)
