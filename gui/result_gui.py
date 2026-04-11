import tkinter as tk
import ast
from model.infer import fix_code


# ✅ Detect syntax error
def detect_error(code):
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return {
            "msg": e.msg,
            "line": e.lineno,
            "text": e.text
        }


# ✅ Fix logic
def smart_fix(code, error):
    code = code.strip()

    if "for" in code and "range" in code and "print" in code:
        try:
            before = code.split("print")[0]
            after = "print" + code.split("print")[1]

            if before.count("(") > before.count(")"):
                before += ")"

            if ":" not in before:
                before = before.strip() + ": "

            return before + after, "Fixed for-loop syntax"
        except:
            pass

    if error and "expected ':'" in error["msg"]:
        if ")" in code:
            idx = code.find(")")
            code = code[:idx+1] + ":" + code[idx+1:]
        return code, "Added missing ':'"

    if error and "was never closed" in error["msg"]:
        code += ")"
        return code, "Added missing bracket"

    if "Print" in code:
        code = code.replace("Print", "print")

    if code.count('"') % 2 != 0:
        code += '"'

    if code.count("(") > code.count(")"):
        code += ")"

    return code, "Auto syntax correction"


def highlight_error(text_widget, line_no):
    # Remove old highlights
    text_widget.tag_remove("error", "1.0", tk.END)

    if line_no:
        start = f"{line_no}.0"
        end = f"{line_no}.end"

        text_widget.tag_add("error", start, end)
        text_widget.tag_config(
            "error",
            background="#ff4d4d",   # red highlight
            foreground="white"
        )


def open_result_window(language, code):
    win = tk.Toplevel()
    win.title("Result")
    win.geometry("950x700")
    win.configure(bg="#121212")

    error = detect_error(code)
    corrected, explanation = smart_fix(code, error)

    if corrected.strip() == code.strip():
        try:
            corrected = fix_code(code)
            explanation = "Model-based correction"
        except:
            explanation = "No fix available"

    # Error message
    error_text = "No syntax error detected"
    error_line = None

    if error:
        error_text = f"{error['msg']} (Line {error['line']})"
        error_line = error["line"]

    tk.Label(
        win,
        text=f"Detected Error: {error_text}",
        fg="red",
        bg="#121212",
        font=("Segoe UI", 12, "bold")
    ).pack(pady=10)

    # Original Code Box
    tk.Label(win, text="Original Code", fg="white", bg="#121212").pack()
    orig = tk.Text(win, height=10, width=110, bg="#1e1e1e", fg="white", font=("Consolas", 11))
    orig.pack(pady=5)
    orig.insert(tk.END, code)

    # Highlight error line
    highlight_error(orig, error_line)

    # Fixed Code Box
    tk.Label(win, text="Fixed Code", fg="white", bg="#121212").pack()
    fixed = tk.Text(win, height=10, width=110, bg="#1e1e1e", fg="#00ff9c", font=("Consolas", 11))
    fixed.pack(pady=5)
    fixed.insert(tk.END, corrected)

    # Copy button
    def copy():
        win.clipboard_clear()
        win.clipboard_append(corrected.strip())

    tk.Button(
        win,
        text="Copy Fixed Code",
        command=copy,
        bg="#00c853",
        fg="white",
        font=("Segoe UI", 11),
        cursor="hand2"
    ).pack(pady=10)

    # Explanation
    tk.Label(
        win,
        text=f"Explanation: {explanation}",
        fg="white",
        bg="#121212",
        font=("Segoe UI", 11)
    ).pack(pady=10)