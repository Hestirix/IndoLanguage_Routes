## A window into the history of words

Language Routes is an Engineering in Python course project by **Dennis and Neylan**.
It explores historical relationships between Indo-European languages using the
local word forms, meanings, and cognate groups in the project’s CSV dataset.

### How to explore

1. Choose **Word** for a complete recorded form, such as **Asche**.
2. Choose **Meaning** for a complete concept label, such as **blood**.
3. Explore matching forms, recorded roots, and tables of historically related words.

Capitalization does not matter. Spelling and diacritics do. This is an exact
lookup, so a partial word or a translation not present in the data may return
no matches. You can clear a search or submit another at any time.

### What is a cognate?

Cognates are words with a shared historical origin. Their modern spellings and
meanings can differ. Similarity on its own is not evidence of common ancestry.
This application displays the dataset’s recorded group assignments; it does
not infer new relationships or reconstruct roots.

A leading asterisk conventionally marks a reconstructed form. Other notation,
including brackets, is preserved as recorded. Some records do not provide a root
or root language. These are shown as **Not recorded**, without filling in guesses.

### How the application works

The interface runs the project’s original Python terminal program locally and
displays its printed results. That program reads five CSV files and uses its
existing cleanup functions to organize related records. The interface adds
navigation, pagination, and visual presentation.

The terminal program prints each cognate group only once per search. The matching
forms table therefore shows **newly reported** set IDs, not a complete membership
list for each form. Related-word tables exclude the form that first introduced
the group and show at most **20** related records, even when a larger total is
reported. All matching forms and all printed groups remain accessible through
pagination. The original terminal report is also available to inspect or download.

### Dataset and attribution

The original `main.py` identifies the data as **IE-CoR**, the Indo-European
Cognate Relationships database. The local tables also include Concepticon IDs
and glosses, Glottocodes, source identifiers, and recorded root fields.

The [upstream IE-CoR repository](https://github.com/lexibank/iecor) attributes the
database to **Paul Heggarty, Cormac Anderson, and Matthew Scarborough** and its
contributors. See the [dataset publication](https://doi.org/10.1038/s41597-025-05445-3)
for the research description and full author list.
The upstream repository publishes a
[Creative Commons Attribution 4.0 International license](https://github.com/lexibank/iecor/blob/master/LICENSE).

This project contains CSV extracts without a release identifier, citation file,
or local license file. Their exact upstream version and any earlier modifications
have not been verified. No CSVs were changed for this interface. Before submitting
or redistributing the repository, confirm the source release and retain its
appropriate citation and license information. The dataset’s license does not
establish a license for this project’s application code.

### Project credits

**Dennis & Neylan** — Language Routes, Engineering in Python.

AI assistance was limited to the GUI, its subprocess integration, GUI tests,
and documentation. The assessed `main.py`, `cleanup.py`, and original datasets
remain unchanged.

### Visual credits

The hero uses [World map outline (continents)](https://commons.wikimedia.org/wiki/File:World_map_outline_(continents).png)
by Viemenzes Mapping OFC, with revisions by Iktsokh, dedicated to the public
domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The asset is bundled locally and tinted with CSS. The map and abstract branching
lines are decorative; they do not show verified migration routes or the locations
of individual cognate relationships. The About diagram explains the structure
of the records rather than proposing new linguistic relationships.

Decorative motion respects your device's reduced-motion preference and settles
after a brief introduction. All illustrations work offline; only optional
reference and repository links require an internet connection.
