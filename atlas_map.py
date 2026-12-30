#!/usr/bin/env python3
"""
Word Atlas - the word map as pages
==================================

The word map (folder word_map) finds, in the Hebrew of the Old Testament,
the RUNS of each book (a word family the book uses far more than usual),
its INTERSECTIONS (two families standing close again and again), its
ECHOES of other books, and the CROSSROADS verses where much of the rest of
the Old Testament passes through.  The scripts of word_map build it into
one database, word_map/word_map.db.

This module turns that database into pages of the same kind as every
other page of Word Atlas (a Report with Sections, atlas_report.py), so
that the window shows the map as tables, the Page tab shows it as text,
and Save as text writes it to the report standard.  It only reads.

    import atlas_map
    report = atlas_map.book_page("Ruth", level=4)

From the command line, the same page as text:

    cd ~/projects/word_atlas
    venv/bin/python atlas_map.py Ruth
    venv/bin/python atlas_map.py Ruth --level 3

THE LEVEL.  Every part of the map is rated 5 (key) to 1 (slight) by
word_map/map_rate.py, and your own marks in word_map/map_marks.tsv win
over the rating.  A page shows the parts at the level asked for and
above; a level shown with a star (5*) is your own mark.

A NOTE ON THE COUNTS.  The map counts the Hebrew text (TAHOT) by the
corrected word families of word_map/family_check.py.  The other pages of
Word Atlas count the King James with its Strong's tags by the older
families, so a figure here (redeem in Ruth: 23) can differ a little from
the same word on a book page (21).  Every map page says so in its notes.

Author: Andrew Hopkins (with Claude)
"""

import os
import sqlite3
import sys

from atlas_report import Report

PROGRAM_DIR = os.path.dirname(os.path.abspath(__file__))
MAP_PATH = os.path.join(PROGRAM_DIR, "word_map", "word_map.db")

# The books of the Hebrew Old Testament: TAHOT's code and the name Word Atlas uses
BOOKS = [
    ("Gen", "Genesis"), ("Exo", "Exodus"), ("Lev", "Leviticus"), ("Num", "Numbers"),
    ("Deu", "Deuteronomy"), ("Jos", "Joshua"), ("Jdg", "Judges"), ("Rut", "Ruth"),
    ("1Sa", "1 Samuel"), ("2Sa", "2 Samuel"), ("1Ki", "1 Kings"), ("2Ki", "2 Kings"),
    ("1Ch", "1 Chronicles"), ("2Ch", "2 Chronicles"), ("Ezr", "Ezra"), ("Neh", "Nehemiah"),
    ("Est", "Esther"), ("Job", "Job"), ("Psa", "Psalms"), ("Pro", "Proverbs"),
    ("Ecc", "Ecclesiastes"), ("Sng", "Song of Solomon"), ("Isa", "Isaiah"),
    ("Jer", "Jeremiah"), ("Lam", "Lamentations"), ("Ezk", "Ezekiel"), ("Dan", "Daniel"),
    ("Hos", "Hosea"), ("Jol", "Joel"), ("Amo", "Amos"), ("Oba", "Obadiah"), ("Jon", "Jonah"),
    ("Mic", "Micah"), ("Nam", "Nahum"), ("Hab", "Habakkuk"), ("Zep", "Zephaniah"),
    ("Hag", "Haggai"), ("Zec", "Zechariah"), ("Mal", "Malachi"),
]
CODE_OF = {name: code for code, name in BOOKS}
NAME_OF = dict(BOOKS)
BOOK_NAMES = [name for _, name in BOOKS]

LEVEL_WORDS = {5: "key", 4: "important", 3: "worth seeing", 2: "minor", 1: "slight"}


def available(path=MAP_PATH):
    """True when the word map has been built and rated (word_map/map_build.py)."""
    if not os.path.exists(path):
        return False
    try:
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        has_levels = "level" in {r[1] for r in db.execute("pragma table_info(runs)")}
        db.close()
        return has_levels
    except sqlite3.Error:
        return False


class WordMap:
    """The word map database, opened read only, and the pages made from it."""

    def __init__(self, path=MAP_PATH):
        if not available(path):
            raise ValueError("The word map is not built yet.  Run  venv/bin/python word_map/map_build.py  "
                             "in the program folder.")
        self.db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        # how each family is read: the transliteration, Hebrew and English of its most-used member
        self.names = {}
        best = {}
        for root, family, word, hebrew, english, uses in self.db.execute(
                "select root, family, word, hebrew, english, ot_uses from members"):
            if family not in best or uses > best[family]:
                best[family] = uses
                self.names[family] = (word, hebrew, english)
        self.built = dict(self.db.execute("select item, value from about")).get("built", "")

    # ---- small helpers ------------------------------------------------------

    def label(self, family):
        """'ga'al H1350 גָּאַל (redeem)': the family as a page prints it."""
        word, hebrew, english = self.names.get(family, ("", "", ""))
        return " ".join(part for part in (word, family, hebrew) if part) + (f" ({english})" if english else "")

    @staticmethod
    def shown_level(level, mark):
        """The level as a cell: 5, or 5* when it is your own mark."""
        return f"{level}*" if mark is not None else str(level)

    @staticmethod
    def ref(code, chapter, verse):
        """A verse as Word Atlas names it: Ruth 4:6."""
        return f"{NAME_OF.get(code, code)} {chapter}:{verse}"

    def verses_of(self, sql, args):
        """Verse references from a query giving (book code, chapter, verse) rows, each once, in order."""
        seen, out = set(), []
        for code, chapter, verse in self.db.execute(sql, args):
            r = self.ref(code, chapter, verse)
            if r not in seen:
                seen.add(r)
                out.append(r)
        return out

    # ---- the page of one book -------------------------------------------------

    def book_page(self, book, level=4):
        """The word map of one book at a level: its runs, intersections, crossroads and echoes."""
        if book not in CODE_OF:
            raise ValueError(f"The word map covers the Hebrew Old Testament; it has no page for {book}.")
        code = CODE_OF[book]
        level = max(1, min(5, int(level)))
        report = Report(f"map_{book.lower().replace(' ', '_')}_level{level}",
                        f"Word map [{book}], level {level} and up")
        report.kind = "Map"          # filed as a Map page in results.db, not a Word page
        report.notes.append(
            f"The word map of {book}: what the book repeats, what stands together in it, and where it meets "
            f"the rest of the Old Testament.  Shown: parts rated {level} ({LEVEL_WORDS[level]}) or higher; "
            "5 is key, 1 is slight, and a level with a star (5*) is your own mark from word_map/map_marks.tsv.")
        report.notes.append(
            "Counted on the Hebrew text (TAHOT) by the corrected word families of word_map/family_check.py.  "
            "The other pages count the King James by the older families, so a figure here can differ a little "
            f"from the same word on a book page.  Map built {self.built}.")
        self.runs_section(report, book, code, level)
        self.intersections_section(report, book, code, level)
        self.crossroads_section(report, book, code, level)
        self.echoes_section(report, book, code, level)
        return report

    def runs_section(self, report, book, code, level):
        sec = report.section(
            f"M1. Runs [{book}]",
            ["level", "word family", "uses", "expected", "lift", "half of the uses in", "of the book", "of all its uses"],
            "A run is a word family the book uses far more than the Old Testament rate.  'expected' is what that "
            "rate would give in a book this long, and 'lift' is uses over expected.  'half of the uses in' is the "
            "shortest stretch of the book holding half of them, with the share of the book it covers: a small "
            "share means the word rises in one place.  Names of persons and places are left out.  Click a row "
            "for the verses.")
        rows = self.db.execute(
            "select family, uses, expected, lift, core_from, core_to, core_share, share_of_ot, level, mark "
            "from runs where book = ? and strong = 1 and name_kind = '' and level >= ? "
            "order by level desc, g2 desc", (code, level)).fetchall()
        for family, uses, expected, lift, core_from, core_to, share, of_ot, lv, mark in rows:
            refs = self.verses_of("select book, chapter, verse from map_words where book = ? and family = ? "
                                  "order by word_no", (code, family))
            sec.add([self.shown_level(lv, mark), self.label(family), uses, round(expected, 1), round(lift, 1),
                     f"{core_from} to {core_to}", f"{share * 100:.0f}%", f"{of_ot * 100:.0f}%"], refs=refs)
        sec.footer.append(f"{len(rows)} runs at level {level} and up.")

    def intersections_section(self, report, book, code, level):
        sec = report.section(
            f"M2. Intersections [{book}]",
            ["level", "run", "meets", "meetings", "verses", "seen in", "closest in other books"],
            "An intersection is two word families that stand within 10 Hebrew words of each other again and "
            "again in the book.  The first is a run of the book; the second may be any word.  'seen in' says "
            "where the pair stands out: book (more than chance inside the book), OT (across the Old Testament), "
            "or both.  Click a row for the verses where they meet here, then the closest elsewhere.")
        rows = self.db.execute(
            "select pair_id, family_a, family_b, meetings, verses, seen_in, closest_elsewhere, level, mark "
            "from intersections where book = ? and level >= ? order by level desc, g2 desc, ot_g2 desc",
            (code, level)).fetchall()
        for pair, fa, fb, meetings, verses, seen_in, elsewhere, lv, mark in rows:
            here = self.verses_of("select book, chapter, verse from meetings where pair_id = ? and book = ? "
                                  "order by chapter, verse", (pair, code))
            there = self.verses_of("select book, chapter, verse from meetings where pair_id = ? and book != ? "
                                   "order by apart, book_no, chapter, verse limit 12", (pair, code))
            sec.add([self.shown_level(lv, mark), self.label(fa), self.label(fb), meetings, verses, seen_in,
                     elsewhere or ""], refs=here + there)
        sec.footer.append(f"{len(rows)} intersections at level {level} and up.")

    def crossroads_section(self, report, book, code, level):
        sec = report.section(
            f"M3. Crossroads verses [{book}]",
            ["level", "verse", "score", "pairs meeting", "echo links", "strongest link", "its wording"],
            "A crossroads is a verse through which much of the rest of the Old Testament passes: pairs that "
            "belong to other books meet in it, and it echoes verses of other books.  The score adds the two.  "
            "It is a rough guide: a verse can score on echoes of common words, so mark the verses that matter "
            "in word_map/map_marks.tsv.  Click a row for the verse and the verses it is linked to.")
        rows = self.db.execute(
            "select chapter, verse, crossroads, meetings, links, level, mark from verse_map "
            "where book = ? and level >= ? order by level desc, crossroads desc", (code, level)).fetchall()
        for chapter, verse, score, meetings, links, lv, mark in rows:
            linked = self.db.execute(
                "select book_a, chapter_a, verse_a, book_b, chapter_b, verse_b, english from echo_links "
                "where (book_a = ? and chapter_a = ? and verse_a = ?) or (book_b = ? and chapter_b = ? "
                "and verse_b = ?) order by weight desc limit 8",
                (code, chapter, verse, code, chapter, verse)).fetchall()
            refs = [self.ref(code, chapter, verse)]
            strongest, wording = "", ""
            for i, (ba, ca, va, bb, cb, vb, english) in enumerate(linked):
                other = (bb, cb, vb) if (ba, ca, va) == (code, chapter, verse) else (ba, ca, va)
                refs.append(self.ref(*other))
                if i == 0:
                    strongest, wording = self.ref(*other), english
            sec.add([self.shown_level(lv, mark), f"{chapter}:{verse}", score, meetings, links, strongest, wording],
                    refs=refs)
        sec.footer.append(f"{len(rows)} verses at level {level} and up.")

    def echoes_section(self, report, book, code, level):
        sec = report.section(
            f"M4. Echoes [{book}] -> other books",
            ["level", "verse here", "verse there", "words shared", "echoes", "longest", "its wording"],
            "Two verses of different books joined by an echo: a rare phrase or word, found in no more than 6 "
            "verses of the Old Testament, counted by word family in Hebrew word order.  'its wording' is the "
            "longest echo between the two, word by word.  Click a row for both verses.")
        rows = self.db.execute(
            "select book_a, chapter_a, verse_a, book_b, chapter_b, verse_b, shared, echoes, longest, english, "
            "level, mark from echo_links where (book_a = ? or book_b = ?) and level >= ? "
            "order by level desc, weight desc", (code, code, level)).fetchall()
        for ba, ca, va, bb, cb, vb, shared, echoes, longest, english, lv, mark in rows:
            mine, other = ((ba, ca, va), (bb, cb, vb)) if ba == code else ((bb, cb, vb), (ba, ca, va))
            sec.add([self.shown_level(lv, mark), f"{mine[1]}:{mine[2]}", self.ref(*other), shared, echoes,
                     longest, english], refs=[self.ref(*mine), self.ref(*other)])
        sec.footer.append(f"{len(rows)} links at level {level} and up.")


_MAP = None


def the_map():
    """The word map, opened once and kept (opened again if the file was rebuilt since)."""
    global _MAP
    stamp = os.path.getmtime(MAP_PATH) if os.path.exists(MAP_PATH) else None
    if _MAP is None or _MAP[0] != stamp:
        _MAP = (stamp, WordMap())
    return _MAP[1]


def book_page(book, level=4):
    """The word map page of one book (a Report), for the window and the command line."""
    return the_map().book_page(book, level)


def main(argv):
    import atlas_report
    if len(argv) < 2:
        print(__doc__)
        return 1
    level = 4
    if "--level" in argv:
        i = argv.index("--level")
        level = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    book = " ".join(argv[1:])
    try:
        report = book_page(book, level)
    except ValueError as problem:
        raise SystemExit(str(problem))
    text = atlas_report.render(report)
    print(text)
    print(f"(saved to {atlas_report.save(report, text)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
