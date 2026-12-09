# Language Routes

A local Python course project by **Dennis and Neylan** for exploring historical
relationships between Indo-European languages. The Streamlit interface presents
the results of the existing terminal application in a dark navy design with teal
accents, recorded-root cards, and related-word tables.

## What you can do

- Search for a complete **word** or **meaning**, case-insensitively.
- View matching forms, language names, meanings, and total match counts.
- Explore the cognate-set IDs, recorded roots, and root languages printed by the program.
- Browse related words, sorted and deduplicated by the original backend.
- Page through all matching forms (25 per page) and printed cognate groups (6 per page).
- Clear, change, and repeat searches; try the **Asche** and **blood** example buttons.
- Inspect or download the original terminal report and read the About section.

Searches use the five real CSV files in `data/`. No online service, account,
database, hosting setup, or API key is needed. Internet access is needed only
to install dependencies or follow optional reference links.

## Requirements

- **Python 3.11–3.14**. Python 3.14.7 on Windows is the tested environment;
  the other versions are within the supported dependency range but were not
  executed here. Streamlit 1.68.0 requires Python 3.11 or newer.
- A modern browser and a terminal, such as VS Code's integrated terminal.
- The original `main.py`, `cleanup.py`, and all five CSVs must stay together
  with the GUI files in this repository.

The only direct third-party dependency is **Streamlit 1.68.0**, pinned in
`requirements.txt`; pip installs its dependencies automatically. The terminal
version uses only the Python standard library.

## Install and run locally

Clone or download the repository, then open a terminal **in the repository folder**.
Create a virtual environment and install the requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

In VS Code, choose `.venv` with **Python: Select Interpreter**, then open a new
terminal, or activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

If PowerShell does not allow activation scripts, activation is optional. Use:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open **http://127.0.0.1:8501** in your browser. The checked-in Streamlit
configuration keeps the server local, disables usage telemetry, and provides
the dark theme. Stop the server with **Ctrl+C**. If port 8501 is in use, add
`--server.port 8502` and use the corresponding browser address.

If Windows opens the Microsoft Store or cannot run `python`, select an installed
Python interpreter in VS Code, use `py` if available, or use the full path to
your installed `python.exe` to create `.venv`. Once created, the explicit `.venv`
commands above avoid that Windows alias. No global Python settings need changing.

Paths used by the GUI and subprocess are resolved relative to their source files.
Launch from the repository folder so Streamlit also finds `.streamlit/config.toml`.

## Run the original terminal version

```powershell
python main.py
```

Or use `.\.venv\Scripts\python.exe main.py`. Choose **1** for word, **2** for
meaning, and **3** to exit. On terminals that cannot display the dataset's Unicode
characters, run `python -X utf8 main.py` in a UTF-8-capable terminal.

## Academic boundary and integration limitations

**`main.py`, `cleanup.py`, and the CSV datasets were not edited.** No backend
search, cognate traversal, sorting, deduplication, or limit algorithm was recreated
for the GUI. `gui_adapter.py` starts the original `main.py` with the same Python
interpreter running Streamlit, supplies a menu choice, one query, and an exit
choice through stdin, and parses stdout. Each submitted search uses a fresh
subprocess; the Streamlit session retains the most recent report for pagination.

The adapter uses an argument list with `shell=False`, rejects input line breaks
and control characters, enforces a 200-character input limit and a 30-second
timeout, and uses UTF-8 for Unicode text on Windows. It runs Python with `-B`
to avoid rewriting the repository's existing tracked backend bytecode.

The terminal output is a **text interface, not a stable data API**:

- `main.py` shows at most **20 related words per cognate group**, even if the
  reported total is larger. The GUI cannot expose the omitted records without
  a student-authored backend interface change. Downloading the terminal report
  preserves the same limit.
- Once a group has been printed, `main.py` suppresses that group's ID and details
  on subsequent matching forms. The table explicitly labels its column
  **Newly reported set IDs**; it does not claim complete memberships per match.
- A related-word total excludes the form that first introduced that group.
  Counts from different groups should not be added into a unique-word total.
- Missing root fields are displayed as **Not recorded**. Root labels and any
  bracketed or reconstructed notation are reproduced without interpretation.
- The parser checks the expected menus, field order, result numbering, unique
  printed groups, and displayed counts. If the report structure changes, it
  raises a visible integration error and preserves diagnostic output instead
  of silently displaying a partial report. Newline-containing display values
  or changes to delimiter conventions can require an adapter update.

### Smallest future backend interface change — for the student developers

If a stable integration or all related records are required, Dennis and Neylan
can add an **optional JSON output mode** around the existing search loop. Keep
the existing matching and cleanup logic, and emit structured matching records
with their form IDs and full set IDs, plus each group's recorded fields, total,
and full related records **before the display-only limit**. Preserve the current
interactive output as the default. The GUI could then decode that JSON instead
of parsing text. This is a recommendation only: no such assessed-backend change
has been made.

## Dataset attribution

The original program identifies the data as **IE-CoR** (Indo-European Cognate
Relationships). Its CSV headers include Concepticon IDs/glosses, language
Glottocodes, source identifiers, and recorded root fields. The supplied files
contain 25,731 forms, 160 language records, 170 concepts, 25,741 cognate links,
and 4,981 cognate sets.

The [upstream repository](https://github.com/lexibank/iecor) credits Paul Heggarty,
Cormac Anderson, Matthew Scarborough, and other contributors. Its recommended
source citation is:

> Heggarty, Paul; Anderson, Cormac; Scarborough, Matthew (2024).
> *Indo-European Cognate Relationships database (IE-CoR version 1.1).* Leipzig:
> Max Planck Institute for Evolutionary Anthropology.

Upstream also asks users to cite the DOI of the particular
[released derived dataset](https://github.com/lexibank/iecor/releases) used.
The [dataset publication](https://doi.org/10.1038/s41597-025-05445-3) provides the
research description and full author list. The upstream data license is
[CC BY 4.0](https://github.com/lexibank/iecor/blob/master/LICENSE), verified from
the upstream repository on December 9, 2026.

**Local provenance limitation:** these CSV extracts do not include a release
identifier, citation file, or local license. Their exact release and any prior
modifications have not been verified. The source citation above is upstream's
recommendation, not proof of this checkout's exact version. No CSV was altered
for the GUI. Confirm the downloaded release and retain its citation/license
information before submission or redistribution. No application-code license
was supplied; the upstream data license does not automatically license this code.

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit layout, controls, result tables, pagination, and session state |
| `gui_adapter.py` | GUI-only subprocess transport and validated terminal-report parsing |
| `assets/style.css` | Responsive navy, teal, and gold visual styling |
| `.streamlit/config.toml` | Local server settings, theme, and disabled usage telemetry |
| `ABOUT.md` | About content displayed inside the application |
| `requirements.txt` | Pinned direct GUI dependency |
| `tests/test_gui.py` | Real-data integration and Streamlit AppTest checks |
| `main.py`, `cleanup.py`, `data/*.csv` | Original assessed program and datasets, unchanged |

## Run the GUI checks

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

The tests exercise real-data Asche and blood searches, German and Middle High
German matches, set 178 and its recorded root, related-word display, empty and
unknown queries, repeated searches, clear controls, pagination, changed terminal
output, diagnostic errors, timeout handling, and running the adapter from another
working directory. They also invoke the original terminal program for repeated
searches and exit. AppTest checks Streamlit behavior without requiring a browser;
it does not replace a visual browser check.

### Verification performed on December 9, 2026

- **11 automated tests passed** on Windows with Python 3.14.7 and Streamlit 1.68.0.
- **Asche:** two matches, German and Middle High German; one printed group,
  set **178**, with recorded root **\*h₂eh₁s-** and root language
  **Proto-Indo-European**. Its table displays the backend's 20 of 31 related records.
- **blood (Meaning):** 152 matching forms and 15 printed cognate groups;
  the last match page and last group page were exercised successfully.
- A separate compatibility sweep executed the original application through the
  adapter for **all 170 meaning labels**. All reports parsed successfully,
  returning **25,731 matching records** in total. This validates report parsing
  against the supplied dataset, not the accuracy of its linguistic analysis.
- The live Streamlit server launched at `127.0.0.1:8501`. Browser inspection
  verified the search form, Asche results, recorded-root and related-word display,
  About navigation, and responsive layouts at desktop and 390-pixel widths.
- `pip check` reported no broken requirements; `git diff --check` passed.
- The original terminal application completed repeated Asche, blood, empty,
  and unknown-word searches and exited normally. Original source/data files
  remain unchanged.

## Before submitting to GitHub

1. Run the install and launch commands in a fresh virtual environment and demonstrate
   **Asche** (Word) and **blood** (Meaning).
2. Confirm the CSV source release and include its required citation and license
   information. Review the documented terminal-output limitations with the professor.
3. Review the GUI files and AI-assistance disclosure for your course requirements.
4. Review `git diff` and `git status`, then commit/push the desired files yourself.
   `.venv` and new bytecode caches are ignored; do not upload the virtual environment.
   The pre-existing tracked `__pycache__/cleanup.cpython-314.pyc` was left untouched;
   `.gitignore` does not untrack files already in Git.

**Credits:** Dennis & Neylan — Engineering in Python. AI assistance was used for
the GUI, its integration adapter, GUI tests, and documentation only. The assessed
backend and original data were preserved.
