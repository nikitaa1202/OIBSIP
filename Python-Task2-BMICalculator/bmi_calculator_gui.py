"""BMI Calculator with a keypad, saved records and a graph (Advanced tier)."""

import sqlite3                  # small database stored in one file
import tkinter as tk
from contextlib import closing
from datetime import datetime
from pathlib import Path

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # graph inside tkinter
from matplotlib.figure import Figure

from bmi_calculator import calculate_bmi, classify_bmi  # reuse the Beginner logic

DATABASE = Path(__file__).with_name("bmi_records.db")

BG, CARD, FIELD = "#0f0f1a", "#1a1a2e", "#2d2d44"
TEXT, MUTED, ACCENT = "#f5f5fa", "#8b8ba7", "#7c5cff"
FONT = "Segoe UI"
COLOURS = {"Underweight": "#60a5fa", "Normal": "#4ade80",
           "Overweight": "#fbbf24", "Obese": "#f87171"}


# ---------- database ----------
def run_query(sql, values=()):
    """Run one SQL command and return any rows it gives back."""
    with closing(sqlite3.connect(DATABASE)) as connection:
        with connection:  # saves the change, or undoes it if something fails
            return connection.execute(sql, values).fetchall()


def create_table():
    run_query("CREATE TABLE IF NOT EXISTS records ("
              "id INTEGER PRIMARY KEY, name TEXT, weight REAL, height REAL, "
              "bmi REAL, created TEXT)")


def save_record(name, weight, height, bmi):
    run_query("INSERT INTO records (name, weight, height, bmi, created) "
              "VALUES (?, ?, ?, ?, ?)",
              (name, weight, height, bmi, datetime.now().strftime("%d %b %H:%M")))


def load_records(name):
    return run_query("SELECT created, weight, height, bmi FROM records "
                     "WHERE name = ? ORDER BY id", (name,))


# ---------- input checks ----------
def read_values(weight_text, height_text):
    """Return (weight, height) or raise ValueError with a helpful message."""
    try:
        weight, height = float(weight_text), float(height_text)
    except ValueError:
        raise ValueError("Enter numbers for weight and height.")
    if not (0 < weight <= 500):
        raise ValueError("Weight must be above 0 and at most 500 kg.")
    if not (0.5 <= height <= 3):
        raise ValueError("Height must be in metres, for example 1.65")
    return weight, height


def make_button(parent, text, command, colour=FIELD, size=14):
    """A flat button that gets lighter when the mouse is over it."""
    button = tk.Button(parent, text=text, command=command, font=(FONT, size, "bold"),
                       bg=colour, fg=TEXT, activebackground=ACCENT,
                       activeforeground=TEXT, relief="flat", bd=0, cursor="hand2")
    hover = "#9b82ff" if colour == ACCENT else "#45456a"
    button.bind("<Enter>", lambda e: button.config(bg=hover))
    button.bind("<Leave>", lambda e: button.config(bg=colour))
    return button


class BMIApp:
    def __init__(self, window):
        self.window = window
        window.title("BMI Calculator")
        window.configure(bg=BG)
        window.resizable(False, False)

        bar = tk.Frame(window, bg=BG)
        bar.pack(fill="x", padx=14, pady=(12, 0))
        self.tab_buttons = []
        for index, title in enumerate(["Calculator", "History", "Graph"]):
            button = tk.Button(bar, text=title, font=(FONT, 11, "bold"), bg=BG,
                               relief="flat", bd=0, activebackground=CARD,
                               activeforeground=TEXT, cursor="hand2",
                               command=lambda i=index: self.show_tab(i))
            button.pack(side="left", expand=True, fill="x")
            self.tab_buttons.append(button)

        area = tk.Frame(window, bg=BG, width=420, height=530)
        area.pack(padx=14, pady=12)
        area.pack_propagate(False)
        self.tabs = [tk.Frame(area, bg=CARD, padx=18, pady=14) for _ in range(3)]

        self.name = tk.StringVar()
        self.weight = tk.StringVar()
        self.height = tk.StringVar()
        self.build_calculator(self.tabs[0])
        self.build_history(self.tabs[1])
        self.build_graph(self.tabs[2])
        self.show_tab(0)
        window.bind("<Return>", lambda e: self.calculate())

        try:
            create_table()
        except sqlite3.Error:
            self.message.config(text="Database error. Records cannot be saved.")

    # ---------- layout ----------
    def build_calculator(self, tab):
        # the calculator "screen"
        screen = tk.Frame(tab, bg=BG, pady=6)
        screen.pack(fill="x")
        self.bmi_label = tk.Label(screen, text="0.00", font=("Consolas", 34, "bold"),
                                  fg=TEXT, bg=BG)
        self.bmi_label.pack()
        self.category_label = tk.Label(screen, text="Enter your details",
                                       font=(FONT, 11), fg=MUTED, bg=BG)
        self.category_label.pack()

        form = tk.Frame(tab, bg=CARD)
        form.pack(fill="x", pady=(10, 0))
        form.columnconfigure(1, weight=1)
        self.entries = []
        fields = [("Name", self.name), ("Weight (kg)", self.weight),
                  ("Height (m)", self.height)]
        for row, (text, variable) in enumerate(fields):
            tk.Label(form, text=text, font=(FONT, 10), fg=MUTED,
                     bg=CARD).grid(row=row, column=0, sticky="w", padx=(0, 12))
            entry = tk.Entry(form, textvariable=variable, font=(FONT, 12), bg=FIELD,
                             fg=TEXT, insertbackground=TEXT, relief="flat",
                             highlightthickness=2, highlightbackground=CARD,
                             highlightcolor=ACCENT)
            entry.grid(row=row, column=1, sticky="ew", pady=3, ipady=3)
            self.entries.append(entry)
        self.active = self.entries[1]  # the field the keypad types into
        for entry in self.entries[1:]:
            entry.bind("<FocusIn>", lambda e: setattr(self, "active", e.widget))

        self.message = tk.Label(tab, text="", font=(FONT, 9), fg="#f87171", bg=CARD)
        self.message.pack()

        pad = tk.Frame(tab, bg=CARD)
        pad.pack(fill="x")
        keys = ["7", "8", "9", "4", "5", "6", "1", "2", "3", ".", "0", "⌫"]
        for i, key in enumerate(keys):
            button = make_button(pad, key, lambda k=key: self.press(k))
            button.grid(row=i // 3, column=i % 3, sticky="ew", padx=3, pady=3)
        for column in range(3):
            pad.columnconfigure(column, weight=1, uniform="key")

        actions = tk.Frame(tab, bg=CARD)
        actions.pack(fill="x", pady=(8, 0))
        make_button(actions, "Clear", self.clear, size=12).pack(
            side="left", fill="x", expand=True, padx=3)
        make_button(actions, "Calculate", self.calculate, ACCENT, 12).pack(
            side="left", fill="x", expand=True, padx=3)

    def build_history(self, tab):
        self.history_title = tk.Label(tab, font=(FONT, 11, "bold"), fg=TEXT, bg=CARD)
        self.history_title.pack(anchor="w")
        self.history_box = tk.Listbox(tab, font=("Consolas", 10), bg=CARD, fg=TEXT,
                                      relief="flat", bd=0, highlightthickness=0)
        self.history_box.pack(fill="both", expand=True, pady=10)

    def build_graph(self, tab):
        self.figure = Figure(figsize=(3.8, 4.5), dpi=100, facecolor=CARD)
        self.graph = FigureCanvasTkAgg(self.figure, master=tab)
        self.graph.get_tk_widget().pack(fill="both", expand=True)

    # ---------- actions ----------
    def show_tab(self, index):
        for i, (tab, button) in enumerate(zip(self.tabs, self.tab_buttons)):
            button.config(fg=TEXT if i == index else MUTED,
                          bg=CARD if i == index else BG)
            if i == index:
                tab.pack(fill="both", expand=True)
            else:
                tab.pack_forget()
        if index == 1:
            self.refresh_history()
        elif index == 2:
            self.refresh_graph()

    def press(self, key):
        if key == "⌫":
            position = self.active.index(tk.INSERT)
            if position > 0:
                self.active.delete(position - 1)
        elif not (key == "." and "." in self.active.get()):
            self.active.insert(tk.INSERT, key)
        self.active.focus_set()

    def clear(self):
        self.weight.set("")
        self.height.set("")
        self.bmi_label.config(text="0.00", fg=TEXT)
        self.category_label.config(text="Enter your details", fg=MUTED)
        self.message.config(text="")
        self.entries[1].focus_set()

    def calculate(self):
        name = self.name.get().strip().title()
        try:
            if not name:
                raise ValueError("Please type your name.")
            weight, height = read_values(self.weight.get(), self.height.get())
        except ValueError as error:
            self.message.config(text=str(error))
            return

        bmi = round(calculate_bmi(weight, height), 2)
        category = classify_bmi(bmi)
        self.bmi_label.config(text=f"{bmi:.2f}", fg=COLOURS[category])
        self.category_label.config(text=category, fg=COLOURS[category])
        try:
            save_record(name, weight, height, bmi)
            self.message.config(text="")
        except sqlite3.Error:
            self.message.config(text="Could not save this record.")

    def get_records(self):
        """Records for the name typed on the Calculator tab."""
        name = self.name.get().strip().title()
        if not name:
            return name, []
        try:
            return name, load_records(name)
        except sqlite3.Error:
            return "Database error", []

    def refresh_history(self):
        name, records = self.get_records()
        self.history_title.config(text=f"History: {name}" if name
                                  else "Type a name on the Calculator tab")
        self.history_box.delete(0, tk.END)
        for created, weight, height, bmi in reversed(records):
            self.history_box.insert(
                tk.END, f"{created}  {weight:g} kg  BMI {bmi:.2f}")
            self.history_box.itemconfig(tk.END, fg=COLOURS[classify_bmi(bmi)])

    def refresh_graph(self):
        name, records = self.get_records()
        self.figure.clear()
        axes = self.figure.add_subplot(111)
        axes.set_facecolor(CARD)
        axes.tick_params(colors=MUTED, labelsize=8)
        for spine in axes.spines.values():
            spine.set_color(FIELD)
        if records:
            numbers = range(1, len(records) + 1)
            axes.plot(numbers, [r[3] for r in records], marker="o", color=ACCENT)
            axes.xaxis.get_major_locator().set_params(integer=True)
            axes.set_xlabel("Record number", color=MUTED)
            axes.set_title(f"BMI trend: {name}", color=TEXT)
        else:
            axes.set_title("No records yet for this name", color=TEXT)
        self.figure.tight_layout()
        self.graph.draw()


if __name__ == "__main__":
    root = tk.Tk()
    BMIApp(root)
    root.mainloop()
