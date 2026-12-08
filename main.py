
"""
Language Routes
Developed by Dennis & Neylan
Engineering in Python

Searches IE-CoR CSV files for words, meanings, and related cognate sets.
"""

import csv
from pathlib import Path
from cleanup import remove_duplicates, sort_results, limit_results

# Locate the CSV files next to this script.
data_folder = Path(__file__).parent / "data"
forms_file = data_folder / "forms.csv"
languages_file = data_folder / "languages.csv"
parameters_file = data_folder / "parameters.csv"
cognates_file = data_folder / "cognates.csv"
cognatesets_file = data_folder / "cognatesets.csv"

# Match language IDs to language names.
languages = {}
with open(languages_file, "r", encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        languages[row["ID"]] = row["Name"]

# Match concept IDs to their meanings.
concepts = {}
with open(parameters_file, "r", encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        concepts[row["ID"]] = row["Name"]

# Store each word record by its unique form ID.
forms = {}
with open(forms_file, "r", encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        forms[row["ID"]] = row

# Build both directions of the cognate relationships.
cognate_links = {}  # form ID -> list of cognate-set IDs
set_members = {}    # cognate-set ID -> list of form IDs

with open(cognates_file, "r", encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        form_id = row["Form_ID"]
        cognate_id = row["Cognateset_ID"]
        cognate_links.setdefault(form_id, []).append(cognate_id)
        set_members.setdefault(cognate_id, []).append(form_id)

# Store root information for each cognate set.
cognate_sets = {}
with open(cognatesets_file, "r", encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        cognate_sets[row["ID"]] = row

# Keep the program running until the user chooses Exit.
while True:
    print("\nLANGUAGE ROUTES")
    print("------------------------------")
    print("1. Search by word")
    print("2. Search by meaning")
    print("3. Exit")

    choice = input("\nChoose an option (1, 2, or 3): ").strip()

    if choice == "3":
        print("\nThank you for using Language Routes!")
        break

    if choice not in ("1", "2"):
        print("\nInvalid option. Please enter 1, 2, or 3.")
        continue

    search_term = input("Enter your search: ").strip().casefold()
    matches = 0
    displayed_sets = set()  # Prevent repeated cognate groups.

    for form_id, row in forms.items():
        word = row["Form"]
        language_name = languages.get(row["Language_ID"], "Unknown")
        meaning = concepts.get(row["Parameter_ID"], "Unknown")

        if choice == "1":
            is_match = word.strip().casefold() == search_term
        else:
            is_match = meaning.strip().casefold() == search_term

        if not search_term or not is_match:
            continue

        matches += 1

        print(f"\nRESULT {matches}")
        print("------------------------------")
        print(f"Word: {word}")
        print(f"Language: {language_name}")
        print(f"Meaning: {meaning}")

        related_sets = cognate_links.get(form_id, [])

        if not related_sets:
            print("Cognate Set: Not available")
            continue

        for cognate_id in related_sets:
            # Avoid showing the same group more than once.
            if cognate_id in displayed_sets:
                continue

            displayed_sets.add(cognate_id)

            print(f"\nCognate Set ID: {cognate_id}")

            set_info = cognate_sets.get(cognate_id, {})
            root_form = set_info.get("Root_Form", "")
            root_language = set_info.get("Root_Language", "")

            if root_form:
                print(f"Recorded Root: {root_form}")

            if root_language:
                print(f"Root Language: {root_language}")

            # Collect related words from the same cognate set.
            related_results = []

            for related_id in set_members.get(cognate_id, []):
                if related_id == form_id:
                    continue

                related_row = forms.get(related_id)

                if related_row is None:
                    continue

                related_results.append({
                    "id": related_id,
                    "word": related_row["Form"],
                    "language": languages.get(
                        related_row["Language_ID"], "Unknown"
                    ),
                })

            # Use cleanup.py to organize the results.
            unique_results = remove_duplicates(related_results)
            sorted_results = sort_results(unique_results)
            visible_results = limit_results(sorted_results, 20)

            print("\nHISTORICALLY RELATED WORDS")
            print("------------------------------")

            if not visible_results:
                print("No other related words found.")

            for number, item in enumerate(visible_results, start=1):
                print(f"{number}. {item['word']} — {item['language']}")

            print(f"\nRelated words found: {len(unique_results)}")
            print(f"Showing: {len(visible_results)}")

    if matches == 0:
        print("\nNo matching records were found.")

    print(f"\nTotal search matches: {matches}")

