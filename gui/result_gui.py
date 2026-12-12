import queue
import threading
import tkinter as tk

from core.analysis import detect_error
from gui.common import BG, FG, GREEN, ORANGE, PANEL, RED


def _highlight(box, lines, color, tag):
    box.tag_config(tag, background=color, foreground="white")
    for n in lines:
        box.tag_add(tag, f"{n}.0", f"{n}.end")


def _text_box(parent, content, fg=FG, height=8):
    frame = tk.Frame(parent, bg=BG)
    frame.pack(fill="both", expand=True, padx=15, pady=4)
    scroll = tk.Scrollbar(frame)
    scroll.pack(side="right", fill="y")
    box = tk.Text(
        frame,
        height=height,
        bg=PANEL,
        fg=fg,
        font=("Consolas", 11),
        yscrollcommand=scroll.set,
    )
    box.pack(side="left", fill="both", expand=True)
    scroll.config(command=box.yview)
    box.insert("1.0", content)
    return box


def open_result_window(root, language, code):
    win = tk.Toplevel(root)
    win.title("Result")
    win.geometry("950x740")
    win.configure(bg=BG)

    error = detect_error(code)
    if error:
        where = f" (line {error['line']})" if error["line"] else ""
        header, color = f"Detected error: {error['msg']}{where}", RED
    else:
        header, color = "No syntax error detected (the model will still check for typos)", FG
    tk.Label(win, text=header, fg=color, bg=BG, font=("Segoe UI", 12, "bold")).pack(pady=10)

    tk.Label(win, text="Original Code", fg=FG, bg=BG).pack()
    orig = _text_box(win, code)
    if error and error["line"]:
        _highlight(orig, [error["line"]], "#b71c1c", "error")

    status = tk.Label(
        win,
        text="Fixing with the model, please wait...",
        fg=ORANGE,
        bg=BG,
        font=("Segoe UI", 11),
    )
    status.pack(pady=10)
    result_area = tk.Frame(win, bg=BG)
    result_area.pack(fill="both", expand=True)

    results = queue.Queue()

    def worker():
        try:
            from model.infer import fix_code  # imported lazily so the GUI opens fast

            results.put(("ok", fix_code(code)))
        except Exception as e:
            results.put(("error", str(e)))

    def show(kind, payload):
        if kind == "error":
            status.config(text=f"Could not run the model: {payload}", fg=RED)
            return
        fixed = payload["fixed_code"]
        diff = payload["changed_lines"]
        is_valid = payload["is_valid_python"]
        explanation = payload["explanation"]

        tk.Label(result_area, text="Fixed Code", fg=FG, bg=BG).pack()
        box = _text_box(result_area, fixed, fg="#00ff9c")
        _highlight(box, diff, "#1b5e20", "changed")

        if not is_valid:
            status.config(
                text="Warning: the model output still has a syntax error. Review it before using.",
                fg=ORANGE,
            )
        else:
            status.config(
                text=f"Fixed code is valid Python ({len(diff)} line(s) changed) — {explanation}",
                fg=GREEN,
            )

        def copy():
            win.clipboard_clear()
            win.clipboard_append(fixed.strip())

        tk.Button(
            result_area,
            text="Copy Fixed Code",
            command=copy,
            bg=GREEN,
            fg=FG,
            font=("Segoe UI", 11),
            cursor="hand2",
        ).pack(pady=10)

    def poll():
        if not win.winfo_exists():
            return
        try:
            kind, payload = results.get_nowait()
        except queue.Empty:
            win.after(100, poll)
            return
        show(kind, payload)

    threading.Thread(target=worker, daemon=True).start()
    poll()
