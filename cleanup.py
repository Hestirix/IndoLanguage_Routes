
"""
Language Routes — Cleanup Practice
Dennis & Neylan | Engineering in Python

Practice functions for organizing search results.
"""


def sort_results(results):
    """Sort results alphabetically by language."""
    return sorted(results, key=lambda item: item["language"])


def limit_results(results, limit=20):
    """Return at most the requested number of results."""
    return results[:limit]


def remove_duplicates(results):
    """Keep only the first occurrence of each record ID."""
    unique = []
    seen = set()

    for item in results:
        record_id = item["id"]

        if record_id not in seen:
            seen.add(record_id)
            unique.append(item)

    return unique
