# The Word Atlas report standard

Set by Andrew on 15 December 2026. Every report file that Word Atlas
writes follows five rules.

1. **The name.** The file name holds the word `report`:
   `runs_report.txt`, `family_review_report.txt`.
2. **Where it came from and what it is.** The head names the program
   file that wrote the report, the version of Word Atlas, and the date
   and time, and explains in plain words what the file holds.
3. **A glossary.** The head lists the special terms the report uses,
   each with its meaning in one short line.
4. **How to run it.** The head lists examples of the command that makes
   the report, and its switches if it has any.
5. **One screen.** The head is compact: each part is run together and
   folded to the width, and the whole head takes 32 lines at most, so
   it shows without scrolling. Where the glossary would not fit, it is
   cut short and points to `documentation/GLOSSARY.md`, which gives
   every term in full.

A report is a file written to be read. A table written to be sorted or
loaded (a `.tsv`, a `.db`, a `.json`) is data, not a report, and keeps
its plain name.

## What a head looks like

    ==================================================================
    THE RUNS OF EVERY BOOK
    Report file: runs_report.txt   Written by: runs_scan.py   Word Atlas 0.10.118   Written on: 2026-12-15 16:30
    Built from: lxx.db (TAHOT, the Hebrew text); word families from families.tsv
    WHAT THIS REPORT HOLDS: For each book of the Hebrew Old Testament, the
      word families the book uses far more than ...
    GLOSSARY: family = Related Strong's numbers counted as one word ...;
      run = A family that one book uses far more than ...; lift = ...
    HOW TO RUN IT: cd ~/projects/word_atlas/word_map | ../venv/bin/python
      runs_scan.py (all 39 books) | ... --books Rut Jol (only these books)
    Switches: --books CODE ... = the books to scan ...; --show N = ...
    ==================================================================

## How a program follows it

No program writes its own head. `atlas_report_head.py`, in the main
folder, holds the standard in one place:

- `ReportHead(title, script, holds, terms, more_terms, examples,
  switches, built_from)` makes the head; `.lines(path)` gives its lines
  and refuses a file name without `report` in it.
- `report_path(folder, stem)` makes the standard file name.
- `TERMS` is the shared glossary. A report names the terms it uses, so
  "lift" is worded the same in every report and is corrected in one
  place. A term only one report uses is given in `more_terms`.
- `check(path)` says what a file lacks, a head longer than one screen included.
- `write_glossary(path)` writes `documentation/GLOSSARY.md`; `document_databases.py` calls it.

To check files:

    cd ~/projects/word_atlas
    venv/bin/python atlas_report_head.py word_map/*report*.txt
    venv/bin/python atlas_report_head.py --rules

`word_map/map_build.py` ends every build by checking the word map's
reports and saying how many conform.

## One reports folder

Decided by Andrew on 15 December 2026: every report lies under
`reports/` in the program folder, in a subfolder by its kind. The kind
is the first word of the report's name.

    reports/book/book_ruth_report.txt
    reports/dossier/dossier_ruth_brief_report.txt
    reports/word/word_h1350_report.txt
    reports/word_map/runs_report.txt

Data kept beside the reports (`results.db`, the `.wadb` packs) stays in
`reports/` itself. `atlas_report_head.report_file(stem)` makes the path
and the subfolder. A dossier carries one full head at the top and none
on the pages inside it.

## Where the standard is in force (15 December 2026)

**In force:**

| Reports | Written by | Where |
|---|---|---|
| Pages: book, chapter, word, kin, testament, compare, section, passage, theme | `atlas_query.py`, and Save as text in the window | `reports/<kind>/` |
| Dossiers | `atlas_query.py dossier`, `make_dossier.py`, and Save dossier in the window | `reports/dossier/` |
| The word map: runs, intersections, echoes, family review, family impact, switches, word repeat, saved lookups | the scripts of `word_map/` | `reports/word_map/` |

For a page the glossary is made from the page itself: the terms every
page uses, then the meaning of every column heading on it, taken from
the pointer help of `atlas_help.py`, so the window and the reports
speak with one wording.

**Not yet (their files keep their old names and places for now):**

| Reports | Written by | Files in reports/ |
|---|---|---|
| Heat | `atlas_heat.py`, `run_heat.py` | 403 text files, 272 pictures |
| Renderings | `atlas_renderings.py` | 19 |
| Constellations | `atlas_sets.py` | 3 |
| Results questions | `atlas_results.py` | as asked |
| Briefs | `atlas_brief.py` | 11 |
| The Reader's saved pages and answers | the Reader (its own folder) | as saved |

Each needs its own explanation, glossary and examples written, which is
why they were not done in one sweep.

`reports_tidy.py` clears away the files written under the old names,
only for the kinds already in force; it lists first and deletes only
with `--delete`.

Checked on a copy of the program: a book page and a brief dossier were
written and read back, the dossier's page list points at the right
lines, and the quick tests gave the same results before and after the
change. The full tests could not be run on the copy (it lacks
`atlas_source.db` and `results.db`), so `test_atlas.py` should be run
on the real program.
