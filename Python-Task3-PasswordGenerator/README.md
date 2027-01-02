# Random Password Generator

Oasis Infobyte internship, Python Programming track, Task 3.

## Two versions
- `password_generator.py`: command-line version (Beginner)
- `password_generator_gui.py`: window version (Advanced)

## Features of the window version
- Three tabs: Generate, Settings and History
- Length slider (8 to 32) and character type switches (at least 2)
- Animated button, tab underline, password reveal and strength bar
- At least one character from each selected type, using the `secrets` module
- Strength label and bar (a simple rule based on length and variety)
- Copies to the clipboard automatically
- Option to exclude look-alike characters
- Shows the last 5 passwords, never saved to a file

## How to run
    pip install -r requirements.txt
    python password_generator_gui.py
