import tkinter as tk
from gui.result_gui import open_result_window

def open_input_window(language):
    win = tk.Tk()
    win.title(f"{language} Input")
    win.geometry("700x500")
    win.configure(bg="#121212")

    tk.Label(
        win,
        text=f"{language} Code Input",
        font=("Segoe UI", 18, "bold"),
        fg="white",
        bg="#121212"
    ).pack(pady=10)

    input_box = tk.Text(win, height=15, width=80, font=("Consolas", 12))
    input_box.pack(pady=10)

    def process():
        code = input_box.get("1.0", tk.END)
        open_result_window(language, code)

    tk.Button(
        win,
        text="Fix Error",
        command=process,
        bg="#00c853",
        fg="white",
        font=("Segoe UI", 12),
        width=15
    ).pack(pady=20)

    win.mainloop()