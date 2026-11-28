
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import timedelta
import os
from pathlib import Path

from availability import AVAILABILITY_SEARCH_DAYS, find_next_availability

class ICSImporter:

    def __init__(self, root):
        self.root = root
        self.root.title("Calendar Availability Finder")
        self.root.geometry("600x700")
        self.root.configure(bg="#20252e")

        self.files = []

        tk.Label(
            root,
            text="Calendar Availability Finder",
            font=("Arial", 20, "bold"),
            bg="#20252e",
            fg="white"
        ).pack(pady=20)

        self.file_list = tk.Listbox(
            root,
            bg="#303946",
            fg="white",
            font=("Arial", 11),
            selectmode=tk.EXTENDED,
            relief="flat",
            height=12
        )
        self.file_list.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        buttons = tk.Frame(root, bg="#20252e")
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="Import ICS Files",
            command=self.import_files,
            bg="#16869a",
            fg="white",
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Remove Selected",
            command=self.remove_selected,
            bg="#b34b50",
            fg="white",
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Clear All",
            command=self.clear_all,
            bg="#555f70",
            fg="white",
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        # Time input

        time_frame = tk.Frame(root, bg="#20252e")
        time_frame.pack(pady=10)

        tk.Label(
            time_frame,
            text="Time (minutes):",
            bg="#20252e",
            fg="white",
            font=("Arial", 11)
        ).pack(side="left", padx=5)

        self.time_entry = tk.Entry(
            time_frame,
            width=15,
            font=("Arial", 11)
        )
        self.time_entry.pack(side="left", padx=5)
        #grab the time input here app.time_entry

        # Submit selected file

        tk.Button(
            root,
            text="Find Next Availability",
            command=self.find_availability,
            bg="#16869a",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(pady=10)

        self.result = tk.Label(
            root,
            text="Your next available time will appear here.",
            bg="#20252e",
            fg="#7ee0c3",
            font=("Arial", 12, "bold"),
            wraplength=550,
            justify="center",
        )
        self.result.pack(fill="x", padx=25, pady=8)
        

    def import_files(self):

        paths = filedialog.askopenfilenames(
            title="Select ICS Files",
            filetypes=[
                ("Calendar files", "*.ics"),
                ("All files", "*.*")
            ]
        )

        for path in paths:
            if path not in self.files:
                self.files.append(path)
                self.file_list.insert(
                    tk.END,
                    os.path.basename(path)
                )

    def remove_selected(self):

        selected = list(
            self.file_list.curselection()
        )

        for index in reversed(selected):
            self.file_list.delete(index)
            self.files.pop(index)

    def clear_all(self):

        self.files.clear()
        self.file_list.delete(0, tk.END)

    def find_availability(self):
        self.result.config(text="")
        if not self.files:
            messagebox.showwarning(
                "No Calendars Imported",
                "Please import at least one ICS file first.",
            )
            return

        try:
            minutes = int(self.time_entry.get().strip())
            if minutes <= 0:
                raise ValueError
            required_duration = timedelta(minutes=minutes)
        except (ValueError, OverflowError):
            messagebox.showwarning(
                "Invalid Time",
                "Enter a positive whole number of minutes.",
            )
            return

        calendar_paths = [Path(path) for path in self.files]
        try:
            available_at = find_next_availability(
                calendar_paths, required_duration
            )
        except FileNotFoundError as error:
            messagebox.showerror("Calendar File Not Found", str(error))
            return
        except (OSError, ValueError) as error:
            messagebox.showerror("Could Not Read Calendar", str(error))
            return

        if available_at is None:
            result = (
                f"No {minutes}-minute opening between 7:00 AM and "
                f"11:00 PM found in the next {AVAILABILITY_SEARCH_DAYS} days."
            )
        else:
            local_time = available_at.astimezone().isoformat(timespec="minutes")
            result = (
                f"Next {minutes}-minute opening between 7:00 AM and "
                f"11:00 PM: {local_time}"
            )
        self.display_result(result)

    def display_result(self, text):
        self.result.config(text=text)
        print(text, flush=True)


if __name__ == "__main__":

    root = tk.Tk()
    app = ICSImporter(root)
    app.time_entry.bind("<Return>", lambda x: app.find_availability())
    root.mainloop()
