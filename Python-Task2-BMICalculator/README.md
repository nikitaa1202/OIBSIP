# BMI Calculator

Oasis Infobyte internship, Python Programming track, Task 2 (Beginner tier).

## What it does
Asks for your weight (kg) and height (m), calculates your Body Mass Index (BMI), and shows the value and category.

## Formula
BMI = weight / (height x height)

| BMI | Category |
|---|---|
| Below 18.5 | Underweight |
| 18.5 to below 25 | Normal |
| 25 to below 30 | Overweight |
| 30 and above | Obese |

## How to run
Python 3 is needed. No extra libraries.

    python bmi_calculator.py

## Input checks
- Rejects text, zero and negative numbers
- Asks again if the height is above 3 (likely typed in centimetres)

## Note
BMI is a rough screening number, not a medical diagnosis.
