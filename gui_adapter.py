"""GUI transport only: run the untouched CLI and parse its printed report.

This module never reads CSVs, matches words, follows cognate links, or sorts
linguistic results. Those operations remain in main.py and cleanup.py.
"""

from dataclasses import dataclass, field
import os
from pathlib import Path
import re
import subprocess
import sys


PROJECT_DIR = Path(__file__).resolve().parent
MENU = (
    "LANGUAGE ROUTES\n------------------------------\n"
    "1. Search by word\n2. Search by meaning\n3. Exit\n\n"
    "Choose an option (1, 2, or 3): "
)
SEPARATOR = "------------------------------"


class IntegrationError(RuntimeError):
    """The terminal program failed or its report no longer matches the format."""

    def __init__(self, message: str, transcript: str = ""):
        super().__init__(message)
        self.transcript = transcript


@dataclass
class Match:
    word: str
    language: str
    meaning: str
    reported_sets: list[str] = field(default_factory=list)
    no_cognates: bool = False


@dataclass
class CognateGroup:
    identifier: str
    first_match: int
    root: str = ""
    root_language: str = ""
    related: list[dict[str, str]] = field(default_factory=list)
    total_related: int = 0


@dataclass
class SearchReport:
    query: str
    mode: str
    matches: list[Match]
    groups: list[CognateGroup]
    total: int
    transcript: str


def validate_query(query: str) -> str:
    # A newline would become another CLI response. Never allow stdin commands
    # to be smuggled through a search field, even though no shell is involved.
    if any(ord(char) < 32 or ord(char) == 127 for char in query):
        raise ValueError("Use one line of text without tabs or control characters.")
    query = query.strip()
    if not query:
        raise ValueError("Enter a word or meaning to start your search.")
    if len(query) > 200:
        raise ValueError("Please keep your search to 200 characters or fewer.")
    return query


def parse_report(output: str, query: str, mode: str) -> SearchReport:
    """Validate the CLI's report structure; fail visibly rather than guess."""
    prefix = "\n" + MENU + "Enter your search: \n"
    suffix = "\n\n" + MENU + "\nThank you for using Language Routes!\n"
    try:
        if not output.startswith(prefix) or not output.endswith(suffix):
            raise ValueError("Terminal menu or completion marker changed")
        body = output[len(prefix):-len(suffix)]
        lines = [line for line in body.split("\n") if line != ""]
        cursor = 0

        def peek() -> str:
            return lines[cursor] if cursor < len(lines) else ""

        def take(expected: str | None = None) -> str:
            nonlocal cursor
            if cursor >= len(lines):
                raise ValueError("Incomplete report")
            value = lines[cursor]
            cursor += 1
            if expected is not None and value != expected:
                raise ValueError(f"Expected {expected!r}")
            return value

        def value(label: str) -> str:
            line = take()
            if not line.startswith(label):
                raise ValueError(f"Missing {label}")
            return line[len(label):]

        matches: list[Match] = []
        groups: list[CognateGroup] = []
        seen_groups: set[str] = set()
        while peek().startswith("RESULT "):
            take(f"RESULT {len(matches) + 1}")
            take(SEPARATOR)
            match = Match(value("Word: "), value("Language: "), value("Meaning: "))
            matches.append(match)
            if peek() == "Cognate Set: Not available":
                take()
                match.no_cognates = True
            while peek().startswith("Cognate Set ID: "):
                identifier = value("Cognate Set ID: ")
                if not identifier or identifier in seen_groups or match.no_cognates:
                    raise ValueError("Invalid or repeated cognate group")
                seen_groups.add(identifier)
                match.reported_sets.append(identifier)
                group = CognateGroup(identifier, len(matches))
                if peek().startswith("Recorded Root: "):
                    group.root = value("Recorded Root: ")
                if peek().startswith("Root Language: "):
                    group.root_language = value("Root Language: ")
                take("HISTORICALLY RELATED WORDS")
                take(SEPARATOR)
                if peek() == "No other related words found.":
                    take()
                else:
                    while re.match(r"^\d+\. ", peek()):
                        row = value(f"{len(group.related) + 1}. ")
                        word, delimiter, language = row.rpartition(" — ")
                        if not delimiter:
                            raise ValueError("Related-word delimiter changed")
                        group.related.append({"Word": word, "Language": language})
                group.total_related = int(value("Related words found: "))
                shown = int(value("Showing: "))
                if shown != len(group.related) or not 0 <= shown <= group.total_related:
                    raise ValueError("Related-word counts disagree")
                groups.append(group)
        if not matches:
            take("No matching records were found.")
        total = int(value("Total search matches: "))
        if total != len(matches) or cursor != len(lines):
            raise ValueError("Match count or report structure changed")
        return SearchReport(query, mode, matches, groups, total, output)
    except (ValueError, IndexError) as exc:
        raise IntegrationError(
            "The terminal report could not be read safely. Its output format may "
            "have changed. View the original output below and see README.md for "
            "the proposed student-authored interface.", output
        ) from exc


def run_search(query: str, mode: str = "word", *, timeout: float = 30) -> SearchReport:
    query = validate_query(query)
    if mode not in ("word", "meaning"):
        raise ValueError("Choose Word or Meaning.")
    env = os.environ.copy()
    env.update(PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(PROJECT_DIR / "main.py")],
            input=f"{'1' if mode == 'word' else '2'}\n{query}\n3\n",
            cwd=PROJECT_DIR,
            env=env,
            encoding="utf-8",
            errors="strict",
            capture_output=True,
            timeout=timeout,
            shell=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.TimeoutExpired as exc:
        raise IntegrationError("The search took longer than 30 seconds. Please try again.") from exc
    except (OSError, UnicodeError) as exc:
        raise IntegrationError(
            "Could not run the terminal application. Check your Python environment "
            "and that main.py is beside app.py."
        ) from exc
    if result.returncode:
        raise IntegrationError(
            "The terminal application stopped with an error. Check that cleanup.py "
            "and all five original CSV files are present. Details are available below.",
            result.stdout + "\n" + result.stderr,
        )
    return parse_report(result.stdout, query, mode)

