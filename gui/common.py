BG = "#121212"
PANEL = "#1e1e1e"
FG = "white"
BLUE = "#2962ff"
GREEN = "#00c853"
RED = "#ff4d4d"
ORANGE = "#ffab00"


def clear(root):
    """Remove everything from the main window so a new screen can be drawn."""
    for widget in root.winfo_children():
        widget.destroy()
