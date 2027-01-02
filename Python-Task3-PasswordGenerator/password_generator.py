"""Random Password Generator (Beginner tier)."""

import secrets  # secure random choices, meant for passwords
import string   # ready-made sets of letters, digits and symbols


def ask_yes_no(question):
    """Keep asking until the user types y or n."""
    while True:
        answer = input(question + " (y/n): ").strip().lower()
        if answer in ("y", "n"):
            return answer == "y"
        print("Please type y or n.")


def ask_length():
    """Keep asking until the length is a whole number from 8 to 128."""
    while True:
        try:
            length = int(input("Password length (8 to 128): "))
        except ValueError:
            print("Please enter a whole number.")
            continue
        if 8 <= length <= 128:
            return length
        print("Length must be from 8 to 128.")


def ask_character_types():
    """Return the chosen character sets. At least 2 are required."""
    options = [
        ("uppercase letters", string.ascii_uppercase),
        ("lowercase letters", string.ascii_lowercase),
        ("numbers", string.digits),
        ("symbols", string.punctuation),
    ]
    while True:
        chosen = []
        for name, characters in options:
            if ask_yes_no(f"Include {name}?"):
                chosen.append(characters)
        if len(chosen) >= 2:
            return chosen
        print("Select at least 2 types.\n")


def generate_password(length, chosen):
    """Build a password with at least one character from each chosen set."""
    # Step 1: one character from every chosen type
    password = [secrets.choice(characters) for characters in chosen]

    # Step 2: fill the remaining places from all chosen types together
    everything = "".join(chosen)
    while len(password) < length:
        password.append(secrets.choice(everything))

    # Step 3: shuffle, so the guaranteed characters are not always first
    secrets.SystemRandom().shuffle(password)
    return "".join(password)


def main():
    print("--- Password Generator ---")
    while True:
        length = ask_length()
        chosen = ask_character_types()
        print("Your password:", generate_password(length, chosen))
        if not ask_yes_no("Generate another?"):
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
