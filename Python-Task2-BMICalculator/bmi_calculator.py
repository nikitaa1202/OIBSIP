"""BMI Calculator (Beginner tier)."""


def get_positive_number(message):
    """Keep asking until the user types a number greater than zero."""
    while True:
        text = input(message)
        try:
            number = float(text)  # turn the typed text into a decimal number
        except ValueError:
            print("That is not a number. Please try again.")
            continue

        # float() also accepts "nan" and "inf", so reject those too
        if 0 < number < float("inf"):
            return number
        print("Please enter a number greater than zero.")


def calculate_bmi(weight_kg, height_m):
    """BMI = weight / height squared."""
    return weight_kg / (height_m ** 2)


def classify_bmi(bmi):
    """Return the category for a BMI value."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def main():
    print("--- BMI Calculator ---")
    weight = get_positive_number("Enter your weight in kg: ")

    height = get_positive_number("Enter your height in metres (e.g. 1.65): ")
    while height > 3:  # probably typed in centimetres
        print("That looks too tall. Use metres, not centimetres.")
        height = get_positive_number("Enter your height in metres (e.g. 1.65): ")

    # round first, so the number shown always matches the category
    bmi = round(calculate_bmi(weight, height), 2)

    print(f"Your BMI is {bmi:.2f}")
    print(f"Category: {classify_bmi(bmi)}")


if __name__ == "__main__":
    main()
