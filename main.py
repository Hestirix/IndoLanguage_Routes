
"""
Language Routes
Developed by Dennis & Neylan
Engineering in Python

Reads words from word database and displays their
language names and meanings using related CSV files.
"""

import csv
from pathlib import Path

# Locate the CSV files.
data_folder = Path(__file__).parent / "data"

forms_file = data_folder / "forms.csv"
languages_file = data_folder / "languages.csv"
parameters_file = data_folder / "parameters.csv"


# Load language names into a dictionary.
languages = {}

with open(languages_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        languages[row["ID"]] = row["Name"]


# Load concept names into another dictionary.
concepts = {}

with open(parameters_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        concepts[row["ID"]] = row["Name"]

# Display the application title.
print("LANGUAGE ROUTES")
print("------------------------------")

# Let the user choose how to search.
print("1. Search by word")
print("2. Search by meaning")

choice = input("\nChoose an option (1 or 2): ").strip()

if choice == "1" or choice == "2":
    search_term = input("Enter your search: ").strip().casefold()
    matches = 0

    with open(forms_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            word = row["Form"]
            language_id = row["Language_ID"]
            concept_id = row["Parameter_ID"]

            language_name = languages.get(language_id, "Unknown")
            meaning = concepts.get(concept_id, "Unknown")

            # Compare either the word or the meaning.
            if choice == "1":
                is_match = word.strip().casefold() == search_term
            else:
                is_match = meaning.strip().casefold() == search_term

            if search_term and is_match:
                matches += 1

                print(f"\nResult {matches}")
                print(f"Word: {word}")
                print(f"Language: {language_name}")
                print(f"Meaning: {meaning}")

    if matches == 0:
        print("\nNo matching records were found.")

    print(f"\nTotal matches: {matches}")

else:
    print("\nInvalid option. Please enter 1 or 2.")



