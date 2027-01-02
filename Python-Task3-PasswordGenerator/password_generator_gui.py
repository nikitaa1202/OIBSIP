"""Random Password Generator with tabs and animations (Advanced tier)."""

import secrets
import string
import tkinter as tk           # Python's built-in window toolkit
from tkinter import messagebox

import pyperclip               # copies text to the clipboard

from password_generator import generate_password  # reuse the Beginner logic

AMBIGUOUS = "0O1lI|"           # characters that look alike
TYPES = [
    ("Uppercase letters", string.ascii_uppercase),
    ("Lowercase letters", string.ascii_lowercase),
    ("Numbers", string.digits),
    ("Symbols", string.punctuation),
]

# Colours, font and window width
BG, CARD, FIELD = "#0f0f1a", "#1a1a2e", "#2d2d44"
TEXT, MUTED = "#f5f5fa", "#8b8ba7"
ACCENT, HOVER = "#7c5cff", "#9b82ff"
FONT = "Segoe UI"
WIDTH = 420


def remove_ambiguous(characters):
    return "".join(c for c in characters if c not in AMBIGUOUS)


def rate_strength(length, type_count):
    """A simple rule of thumb based on length and variety."""
    if length >= 14 and type_count >= 3:
        return "Strong", 1.0, "#4ade80"
    if length >= 10 and type_count >= 2:
        return "Medium", 0.66, "#fbbf24"
    return "Weak", 0.33, "#f87171"


def rounded_box(canvas, x1, y1, x2, y2, radius, colour, tag):
    """Tkinter has no rounded rectangle, so we build one from a smooth polygon."""
    r = radius
    points = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    canvas.create_polygon(points, smooth=True, fill=colour, tags=tag)


class GlowButton(tk.Canvas):
    """A rounded button that lights up, presses in and ripples when clicked."""

    def __init__(self, parent, text, command):
        super().__init__(parent, width=360, height=70, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2")
        self.text, self.command = text, command
        self.colour = ACCENT
        self.inset = 0        # how far the button is pressed in
        self.ripple = None    # (x, y, radius) while a ripple is running
        self.job = None
        self.draw()
        self.bind("<Enter>", lambda e: self.set_colour(HOVER))
        self.bind("<Leave>", lambda e: self.set_colour(ACCENT))
        self.bind("<ButtonPress-1>", self.press)
        self.bind("<ButtonRelease-1>", self.release)

    def set_colour(self, colour):
        self.colour = colour
        self.draw()

    def draw(self):
        self.delete("all")
        i = self.inset
        rounded_box(self, 10 + i, 8 + i, 350 - i, 62 - i, 22, self.colour, "body")
        if self.ripple:
            x, y, r = self.ripple
            self.create_oval(x - r, y - r, x + r, y + r, outline="white", width=2)
        self.create_text(180, 35, text=self.text, fill="white",
                         font=(FONT, 13 if i == 0 else 12, "bold"))

    def press(self, event):
        self.inset = 4
        self.draw()

    def release(self, event):
        self.inset = 0
        # run the action only if the mouse is still over the button
        if 0 <= event.x <= 360 and 0 <= event.y <= 70:
            self.animate_ripple(event.x, event.y, 5)
            self.command()
        self.draw()

    def animate_ripple(self, x, y, radius):
        if self.job:
            self.after_cancel(self.job)
            self.job = None
        if radius > 60:
            self.ripple = None
        else:
            self.ripple = (x, y, radius)
            # after() runs the next frame 15 milliseconds later
            self.job = self.after(15, self.animate_ripple, x, y, radius + 6)
        self.draw()


class Switch(tk.Frame):
    """A label with a sliding on/off switch."""

    def __init__(self, parent, text, variable):
        super().__init__(parent, bg=parent["bg"])
        self.variable = variable
        self.position = 1.0 if variable.get() else 0.0
        tk.Label(self, text=text, font=(FONT, 11), fg=TEXT,
                 bg=parent["bg"]).pack(side="left")
        self.canvas = tk.Canvas(self, width=46, height=24, bg=parent["bg"],
                                highlightthickness=0, cursor="hand2")
        self.canvas.pack(side="right")
        self.canvas.bind("<Button-1>", self.toggle)
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        colour = ACCENT if self.variable.get() else FIELD
        rounded_box(self.canvas, 1, 2, 45, 22, 10, colour, "track")
        x = 5 + 22 * self.position
        self.canvas.create_oval(x, 4, x + 16, 20, fill="white", width=0)

    def toggle(self, event=None):
        self.variable.set(not self.variable.get())
        self.slide()

    def slide(self):
        target = 1.0 if self.variable.get() else 0.0
        if abs(target - self.position) > 0.01:
            step = 0.2 if target > self.position else -0.2
            self.position = min(1.0, max(0.0, self.position + step))
            self.draw()
            self.after(15, self.slide)


class PasswordApp:
    def __init__(self, window):
        self.window = window
        self.history = []  # kept in memory only, never saved to a file
        self.password = ""
        self.scramble_job = None
        self.bar_job = None
        self.bar_width = 0

        window.title("Password Generator")
        window.configure(bg=BG)
        window.resizable(False, False)

        tk.Label(window, text="Password Generator", font=(FONT, 20, "bold"),
                 fg=TEXT, bg=BG).pack(pady=(20, 12))

        # Tab bar with a sliding underline
        bar = tk.Frame(window, bg=BG)
        bar.pack()
        self.tab_width = WIDTH // 3
        self.tab_labels = []
        for index, name in enumerate(["Generate", "Settings", "History"]):
            holder = tk.Frame(bar, width=self.tab_width, height=34, bg=BG)
            holder.pack(side="left")
            holder.pack_propagate(False)
            label = tk.Label(holder, text=name, font=(FONT, 11, "bold"),
                             fg=MUTED, bg=BG, cursor="hand2")
            label.pack(expand=True, fill="both")
            label.bind("<Button-1>", lambda e, i=index: self.show_tab(i))
            self.tab_labels.append(label)
        self.line = tk.Canvas(window, width=WIDTH, height=3, bg=FIELD,
                              highlightthickness=0)
        self.line.pack()
        self.marker = self.line.create_rectangle(0, 0, self.tab_width, 3,
                                                 fill=ACCENT, width=0)
        self.line_job = None

        area = tk.Frame(window, bg=BG, width=WIDTH, height=390)
        area.pack(padx=16, pady=16)
        area.pack_propagate(False)
        self.tabs = [tk.Frame(area, bg=CARD, padx=24, pady=20) for _ in range(3)]
        self.build_generate(self.tabs[0])
        self.build_settings(self.tabs[1])
        self.build_history(self.tabs[2])
        self.show_tab(0)

    # ---------- the three tabs ----------
    def build_generate(self, tab):
        tk.Label(tab, text="YOUR PASSWORD", font=(FONT, 9, "bold"), fg=MUTED,
                 bg=CARD).pack(anchor="w")
        self.result = tk.StringVar(value="Click the button")
        self.entry = tk.Entry(tab, textvariable=self.result, state="readonly",
                              justify="center", font=("Consolas", 14),
                              relief="flat", readonlybackground=FIELD, fg=TEXT,
                              highlightthickness=0)
        self.entry.pack(fill="x", ipady=18, pady=(8, 18))
        self.strength = tk.Label(tab, text="Strength: -", font=(FONT, 10),
                                 fg=MUTED, bg=CARD)
        self.strength.pack(anchor="w", pady=(0, 6))
        self.bar = tk.Canvas(tab, width=360, height=8, bg=FIELD,
                             highlightthickness=0)
        self.bar.pack()
        GlowButton(tab, "Generate password", self.generate).pack(pady=(40, 6))
        self.status = tk.Label(tab, text="", font=(FONT, 10), fg="#4ade80", bg=CARD)
        self.status.pack()

    def build_settings(self, tab):
        self.length = tk.IntVar(value=14)
        top = tk.Frame(tab, bg=CARD)
        top.pack(fill="x")
        tk.Label(top, text="Password length", font=(FONT, 11), fg=TEXT,
                 bg=CARD).pack(side="left")
        tk.Label(top, textvariable=self.length, font=(FONT, 18, "bold"),
                 fg=ACCENT, bg=CARD).pack(side="right")
        tk.Scale(tab, from_=8, to=32, orient="horizontal", variable=self.length,
                 showvalue=False, bg=ACCENT, activebackground=HOVER,
                 troughcolor=FIELD, highlightthickness=0, bd=0,
                 sliderrelief="flat", cursor="hand2").pack(fill="x", pady=(6, 18))

        self.choices = []
        for name, characters in TYPES:
            selected = tk.BooleanVar(value=True)
            Switch(tab, name, selected).pack(fill="x", pady=7)
            self.choices.append((selected, characters))
        self.exclude = tk.BooleanVar(value=False)
        Switch(tab, "Exclude look-alikes (0 O 1 l I |)",
               self.exclude).pack(fill="x", pady=7)

    def build_history(self, tab):
        tk.Label(tab, text="Last 5 passwords (cleared when you close the app)",
                 font=(FONT, 9), fg=MUTED, bg=CARD).pack(anchor="w")
        self.history_box = tk.Listbox(tab, font=("Consolas", 10), bg=CARD, fg=TEXT,
                                      relief="flat", bd=0, highlightthickness=0,
                                      selectbackground=ACCENT, height=10)
        self.history_box.pack(fill="x", pady=12)
        self.history_box.bind("<Double-Button-1>", self.copy_from_history)
        tk.Label(tab, text="Double-click a password to copy it", font=(FONT, 9),
                 fg=MUTED, bg=CARD).pack(anchor="w")

    # ---------- tab animation ----------
    def show_tab(self, index):
        for i, (tab, label) in enumerate(zip(self.tabs, self.tab_labels)):
            label.config(fg=TEXT if i == index else MUTED)
            if i == index:
                tab.pack(fill="both", expand=True)
            else:
                tab.pack_forget()
        if self.line_job:
            self.window.after_cancel(self.line_job)
        self.slide_line(index * self.tab_width)

    def slide_line(self, target):
        current = self.line.coords(self.marker)[0]
        step = (target - current) * 0.3          # move 30% of the way each frame
        if abs(target - current) < 1:
            step = target - current
        self.line.move(self.marker, step, 0)
        if current + step != target:
            self.line_job = self.window.after(15, self.slide_line, target)

    # ---------- actions ----------
    def generate(self):
        chosen = [chars for selected, chars in self.choices if selected.get()]
        if len(chosen) < 2:
            messagebox.showerror("Not enough types",
                                 "Turn on at least 2 character types in Settings.")
            return
        if self.exclude.get():
            chosen = [remove_ambiguous(chars) for chars in chosen]

        self.password = generate_password(self.length.get(), chosen)
        self.copy(self.password)

        self.history = [self.password] + self.history[:4]  # newest first, keep 5
        self.history_box.delete(0, tk.END)
        for item in self.history:
            self.history_box.insert(tk.END, item)

        if self.scramble_job:
            self.window.after_cancel(self.scramble_job)
        self.scramble(0)

        label, level, colour = rate_strength(len(self.password), len(chosen))
        self.strength.config(text=f"Strength: {label}", fg=colour)
        if self.bar_job:
            self.window.after_cancel(self.bar_job)
        self.grow_bar(360 * level, colour)

    def scramble(self, shown):
        """Reveal the password letter by letter, with random letters after it."""
        noise = "".join(secrets.choice(string.ascii_letters + string.digits)
                        for _ in self.password[shown:])
        self.result.set(self.password[:shown] + noise)
        if shown < len(self.password):
            self.scramble_job = self.window.after(30, self.scramble, shown + 1)

    def grow_bar(self, target, colour):
        self.bar_width += (target - self.bar_width) * 0.2
        if abs(target - self.bar_width) < 1:
            self.bar_width = target
        self.bar.delete("all")
        self.bar.create_rectangle(0, 0, self.bar_width, 8, fill=colour, width=0)
        if self.bar_width != target:
            self.bar_job = self.window.after(15, self.grow_bar, target, colour)

    def copy(self, text):
        try:
            pyperclip.copy(text)
            self.status.config(text="Copied to clipboard", fg="#4ade80")
        except pyperclip.PyperclipException:
            self.status.config(text="Could not copy. Please copy it by hand.",
                               fg="#f87171")

    def copy_from_history(self, event):
        picked = self.history_box.curselection()
        if picked:
            self.copy(self.history[picked[0]])


if __name__ == "__main__":
    root = tk.Tk()
    PasswordApp(root)
    root.mainloop()
