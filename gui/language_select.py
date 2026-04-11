import tkinter as tk
from gui.input_gui import open_input_window

def open_language_window(root):
    root.title("AI Code Fixer")
    root.geometry("500x400")
    root.configure(bg="#121212")

    frame = tk.Frame(root, bg="#121212")
    frame.pack(expand=True)

    tk.Label(
        frame,
        text="Select Language",
        font=("Segoe UI", 20, "bold"),
        fg="white",
        bg="#121212"
    ).pack(pady=30)

    def select(lang):
        root.destroy()  # ✅ close first GUI only
        open_input_window(lang)

    def btn(text):
        return tk.Button(
            frame,
            text=text,
            font=("Segoe UI", 14),
            width=20,
            height=2,
            bg="#2962ff",
            fg="white",
            bd=0,
            cursor="hand2",
            command=lambda: select(text)
        )

    btn("Python").pack(pady=10)
    btn("Java").pack(pady=10)
    btn("C++").pack(pady=10)