import tkinter as tk
from gui.language_select import open_language_window

if __name__ == "__main__":
    root = tk.Tk()
    open_language_window(root)
    root.mainloop()