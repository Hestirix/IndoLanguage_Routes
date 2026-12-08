
"""
Language Routes
Developed by Dennis & Neylan
Engineering in Python

This program searches linguistic datasets to find words,
their meanings, languages, historical roots, and cognates.
"""

import csv
from pathlib import Path


# Locate the CSV files.
data_folder = Path(__file__).parent / "data"

forms_file = data_folder / "forms.csv"
languages_file = data_folder / "languages.csv"
parameters_file = data_folder / "parameters.csv"
cognates_file = data_folder / "cognates.csv"
cognatesets_file = data_folder / "cognatesets.csv"


# Load languages into a dictionary.
languages = {}

with open(languages_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        languages[row["ID"]] = row["Name"]


# Load concepts (meanings).
concepts = {}

with open(parameters_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        concepts[row["ID"]] = row["Name"]


# Load all word records using their unique IDs.
forms = {}

with open(forms_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        forms[row["ID"]] = row


# Connect words to cognate sets and cognate sets to words.
cognate_links = {}
set_members = {}

with open(cognates_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        form_id = row["Form_ID"]
        cognate_id = row["Cognateset_ID"]

        if form_id not in cognate_links:
            cognate_links[form_id] = []

        cognate_links[form_id].append(cognate_id)

        # Store the members belonging to each cognate set.
        if cognate_id not in set_members:
            set_members[cognate_id] = []

        set_members[cognate_id].append(form_id)


# Load reconstructed root information.
cognate_sets = {}

with open(cognatesets_file, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        cognate_sets[row["ID"]] = row


# Display the application title and search menu.
print("LANGUAGE ROUTES")
print("------------------------------")
print("1. Search by word")
print("2. Search by meaning")

choice = input("\nChoose an option (1 or 2): ").strip()


if choice == "1" or choice == "2":

    search_term = input("Enter your search: ").strip().casefold()
    matches = 0

    # Search through all the recorded words.
    for form_id, row in forms.items():
        word = row["Form"]
        language_id = row["Language_ID"]
        concept_id = row["Parameter_ID"]

        language_name = languages.get(language_id, "Unknown")
        meaning = concepts.get(concept_id, "Unknown")

        if choice == "1":
            is_match = word.strip().casefold() == search_term
        else:
            is_match = meaning.strip().casefold() == search_term

        if search_term and is_match:
            matches += 1

            print(f"\nRESULT {matches}")
            print("------------------------------")
            print(f"Word: {word}")
            print(f"Language: {language_name}")
            print(f"Meaning: {meaning}")

            # Find the cognate sets for the matching word.
            related_sets = cognate_links.get(form_id, [])

            if related_sets:

                for cognate_id in related_sets:
                    print(f"\nCognate Set ID: {cognate_id}")

                    set_info = cognate_sets.get(cognate_id, {})
                    root_form = set_info.get("Root_Form", "")
                    root_language = set_info.get("Root_Language", "")

                    if root_form:
                        print(f"Recorded Root: {root_form}")

                    if root_language:
                        print(f"Root Language: {root_language}")

                    # Find all other forms in the same cognate set.
                    related_form_ids = set_members.get(cognate_id, [])

                    print("\nHISTORICALLY RELATED WORDS")
                    print("------------------------------")

                    related_count = 0
                    displayed = set()

                    for related_id in related_form_ids:

                        # Do not display the searched record again.
                        if related_id == form_id:
                            continue

                        related_row = forms.get(related_id)

                        if related_row is None:
                            continue

                        related_word = related_row["Form"]
                        related_language_id = related_row["Language_ID"]

                        related_language = languages.get(
                            related_language_id, "Unknown"
                        )

                        # Avoid displaying duplicate records.
                        if related_id in displayed:
                            continue

                        displayed.add(related_id)
                        related_count += 1

                        print(
                            f"{related_count}. {related_word} "
                            f"— {related_language}"
                        )

                    if related_count == 0:
                        print("No other related words found.")

                    print(f"\nRelated words found: {related_count}")

            else:
                print("Cognate Set: Not available")

    if matches == 0:
        print("\nNo matching records were found.")

    print(f"\nTotal search matches: {matches}")

else:
    print("\nInvalid option. Please enter 1 or 2.")
