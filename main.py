import tkinter as tk

from gui.language_select import show_language_screen


def main():
    root = tk.Tk()
    root.title("AI Code Fixer")
    root.geometry("800x600")
    root.configure(bg="#121212")
    show_language_screen(root)
    root.mainloop()


if __name__ == "__main__":
    main()
