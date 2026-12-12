import ast
import queue
import threading
import tkinter as tk
from difflib import SequenceMatcher

from gui.common import BG, FG, GREEN, ORANGE, PANEL, RED


def detect_error(code):
    """Return details of the first Python syntax error, or None if the code parses."""
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return {"msg": e.msg, "line": e.lineno}
    except ValueError as e:
        return {"msg": str(e), "line": None}


def changed_lines(old, new):
    """1-based line numbers in `new` that differ from `old`."""
    a, b = old.splitlines(), new.splitlines()
    lines = []
    for tag, _, _, j1, j2 in SequenceMatcher(None, a, b).get_opcodes():
        if tag != "equal":
            lines.extend(range(j1 + 1, j2 + 1))
    return lines


def _highlight(box, lines, color, tag):
    box.tag_config(tag, background=color, foreground="white")
    for n in lines:
        box.tag_add(tag, f"{n}.0", f"{n}.end")


def _text_box(parent, content, fg=FG, height=8):
    frame = tk.Frame(parent, bg=BG)
    frame.pack(fill="both", expand=True, padx=15, pady=4)
    scroll = tk.Scrollbar(frame)
    scroll.pack(side="right", fill="y")
    box = tk.Text(frame, height=height, bg=PANEL, fg=fg, font=("Consolas", 11),
                  yscrollcommand=scroll.set)
    box.pack(side="left", fill="both", expand=True)
    scroll.config(command=box.yview)
    box.insert("1.0", content)
    return box


def open_result_window(root, language, code):
    win = tk.Toplevel(root)
    win.title("Result")
    win.geometry("950x720")
    win.configure(bg=BG)

    error = detect_error(code) if language == "Python" else None
    if error:
        where = f" (line {error['line']})" if error["line"] else ""
        header, color = f"Detected error: {error['msg']}{where}", RED
    else:
        header, color = "No syntax error detected (the model will still check for typos)", FG
    tk.Label(win, text=header, fg=color, bg=BG,
             font=("Segoe UI", 12, "bold")).pack(pady=10)

    tk.Label(win, text="Original Code", fg=FG, bg=BG).pack()
    orig = _text_box(win, code)
    if error and error["line"]:
        _highlight(orig, [error["line"]], "#b71c1c", "error")

    status = tk.Label(win, text="Fixing with the model, please wait...",
                      fg=ORANGE, bg=BG, font=("Segoe UI", 11))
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
        fixed = payload
        tk.Label(result_area, text="Fixed Code", fg=FG, bg=BG).pack()
        box = _text_box(result_area, fixed, fg="#00ff9c")
        diff = changed_lines(code, fixed)
        _highlight(box, diff, "#1b5e20", "changed")

        if language == "Python" and detect_error(fixed) is not None:
            status.config(text="Warning: the model output still has a syntax error. "
                               "Review it before using.", fg=ORANGE)
        elif language == "Python":
            status.config(text=f"Fixed code is valid Python ({len(diff)} line(s) changed)",
                          fg=GREEN)
        else:
            status.config(text=f"{len(diff)} line(s) changed", fg=GREEN)

        def copy():
            win.clipboard_clear()
            win.clipboard_append(fixed.strip())

        tk.Button(result_area, text="Copy Fixed Code", command=copy, bg=GREEN,
                  fg=FG, font=("Segoe UI", 11), cursor="hand2").pack(pady=10)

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
