#!/usr/bin/env python3
"""
reports_tidy.py  -  clear away report files written under the old names.

Since 15 December 2026 every report follows REPORT_STANDARD.md: its name
ends in _report and it lies in a subfolder of reports/ by its kind
(reports/dossier/dossier_ruth_report.txt).  The files written before
that still lie loose in reports/ under their old names.  Andrew's
decision was to delete them and build them again.  This script does the
deleting, and only that.

It is careful about what it touches:

  * only kinds of report whose writer already follows the standard:
    the pages (book, chapter, word, kin, testament, compare, section,
    passage, theme) and the dossiers, and the word map's reports that
    used to lie in the word_map folder;
  * only .txt files lying directly in reports/, never a subfolder;
  * never results.db, a .wadb pack, key.txt, the history or heat
    folders, or any file whose name it does not recognise.

Heat, renderings, sets and brief files are left alone until their
writers follow the standard too.

    cd ~/projects/word_atlas
    venv/bin/python reports_tidy.py            list what would be deleted, delete nothing
    venv/bin/python reports_tidy.py --delete   delete them

To build the dossiers again afterwards (about an hour for every book):

    venv/bin/python atlas_query.py dossier all --brief
"""

import argparse
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.join(HERE, "reports")
WORD_MAP = os.path.join(HERE, "word_map")

# kinds of page whose writer follows the standard (atlas_report.save, atlas_query.dossier)
PAGE_KINDS = ("book_", "chapter_", "word_", "kin_", "testament_", "compare_", "section_",
              "passage_", "theme_", "dossier_")
# the word map's reports as they were named when they lay in the word_map folder
WORD_MAP_OLD = ("runs_report.txt", "intersections_report.txt", "echoes_report.txt",
                "word_repeat_report.txt", "family_review.txt", "family_review_report.txt",
                "family_impact.txt", "family_impact_report.txt", "family_switches_report.txt")


def old_files():
    """The files to clear away, as full paths."""
    found = []
    if os.path.isdir(REPORTS):
        for name in sorted(os.listdir(REPORTS)):
            path = os.path.join(REPORTS, name)
            # a page or dossier under its old name: a .txt of a known kind, not yet named _report
            if (os.path.isfile(path) and name.endswith(".txt") and name.startswith(PAGE_KINDS)
                    and not name.endswith("_report.txt") and not name.startswith("word_atlas")):
                found.append(path)
    for name in WORD_MAP_OLD:
        path = os.path.join(WORD_MAP, name)
        if os.path.isfile(path):
            found.append(path)
    for name in sorted(os.listdir(WORD_MAP)) if os.path.isdir(WORD_MAP) else []:
        # answers saved by map_lookup.py --report before they moved to reports/word_map
        if name.startswith("map_") and name.endswith("_report.txt"):
            found.append(os.path.join(WORD_MAP, name))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--delete", action="store_true", help="delete the files (without it they are only listed)")
    args = ap.parse_args()
    files = old_files()
    size = sum(os.path.getsize(p) for p in files)
    for path in files:
        print(("deleted  " if args.delete else "would delete  ") + os.path.relpath(path, HERE))
        if args.delete:
            os.remove(path)
    print(f"\n{len(files)} files, {size // 1000} KB" + ("" if args.delete else "  (nothing deleted: add --delete)"))


if __name__ == "__main__":
    main()
