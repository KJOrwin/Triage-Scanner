"""Launch the calendar availability app."""

import tkinter as tk

from gui import ICSImporter


def main() -> None:
    root = tk.Tk()
    app = ICSImporter(root)
    app.root.mainloop()


if __name__ == "__main__":
    main()
