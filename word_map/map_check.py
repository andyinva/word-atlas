#!/usr/bin/env python3
"""
map_check.py  -  check that the word map still finds what it should.

The word families will go on changing (a switch turned, a cut undone, a
new correction).  Each change can quietly move something that was
right.  This script reads a hand-kept list of known cases,
map_checks.tsv, and tests each one against word_map.db, so that after
every rebuild one command says whether anything was lost.

It only reads.  Run it after map_build.py:

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python map_check.py

    ../venv/bin/python map_check.py --quiet     print only the cases that fail

Each line of the answer begins with
    ok      the case holds
    FAIL    it does not; what the map has instead follows in brackets

A FAIL is not always a fault.  If you turned a switch on purpose (ish
and isha apart, say), a case that named the old state will fail, and
the right thing is to change that line of map_checks.tsv.  What the
script gives is the certainty that nothing changed without your seeing it.

The kinds of check, and the columns each takes, are listed at the top
of map_checks.tsv.  To add a case, add a line there.
"""

import argparse
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


class Checker:
    """One method for each kind of check.  Each returns (holds, what was found)."""

    def __init__(self, path):
        if not os.path.exists(path):
            sys.exit("word_map.db is missing: run map_build.py first")
        self.db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)

    # ---- helpers ------------------------------------------------------------

    def family(self, number):
        """The family of a Strong's number, or None when the map has no such word."""
        row = self.db.execute("select family from members where root = ?", (number.upper(),)).fetchone()
        return row[0] if row else None

    @staticmethod
    def verse(text):
        """'Hos 13:14' -> ('Hos', 13, 14)"""
        book, cv = text.split()
        ch, vs = cv.split(":")
        return book, int(ch), int(vs)

    def pair_id(self, a, b):
        """The number of the stored pair of two families, or None."""
        fa, fb = self.family(a), self.family(b)
        row = self.db.execute(
            "select pair_id from intersections where (family_a = ? and family_b = ?) "
            "or (family_a = ? and family_b = ?) limit 1", (fa, fb, fb, fa)).fetchone()
        return row[0] if row else None

    # ---- the checks ---------------------------------------------------------

    def same(self, a, b):
        fa, fb = self.family(a), self.family(b)
        return fa is not None and fa == fb, f"{a} is in {fa}, {b} is in {fb}"

    def apart(self, a, b):
        fa, fb = self.family(a), self.family(b)
        return None not in (fa, fb) and fa != fb, f"{a} is in {fa}, {b} is in {fb}"

    def run(self, book, number, uses, by_chapter=""):
        row = self.db.execute("select uses, by_chapter, strong from runs where book = ? and family = ?",
                              (book, self.family(number))).fetchone()
        if not row:
            return False, "no such run"
        holds = row[2] == 1 and row[0] == int(uses) and (not by_chapter or row[1] == by_chapter)
        # the chapter list is shown only when it was asked for (it is long for a long book)
        chapters = f", {row[1]}" if by_chapter else ""
        return holds, f"{row[0]} uses{chapters}, {'strong' if row[2] else 'not strong'}"

    def core(self, book, number, start, end):
        row = self.db.execute("select core_from, core_to from runs where book = ? and family = ?",
                              (book, self.family(number))).fetchone()
        if not row:
            return False, "no such run"
        return row == (start, end), f"{row[0]} to {row[1]}"

    def meetings(self, a, b, count):
        pair = self.pair_id(a, b)
        if pair is None:
            return False, "the pair is not stored"
        n = self.db.execute("select count(*) from meetings where pair_id = ?", (pair,)).fetchone()[0]
        return n == int(count), f"{n} meetings"

    def meet(self, a, b, where, apart):
        pair = self.pair_id(a, b)
        if pair is None:
            return False, "the pair is not stored"
        book, ch, vs = self.verse(where)
        row = self.db.execute("select min(apart) from meetings where pair_id = ? and book = ? "
                              "and chapter = ? and verse = ?", (pair, book, ch, vs)).fetchone()
        if row[0] is None:
            return False, "they do not meet in that verse"
        return row[0] <= int(apart), f"{row[0]} apart"

    def link(self, first, second, shared):
        a, b = self.verse(first), self.verse(second)
        row = self.db.execute(
            "select shared from echo_links where (book_a = ? and chapter_a = ? and verse_a = ? "
            "and book_b = ? and chapter_b = ? and verse_b = ?) or (book_a = ? and chapter_a = ? "
            "and verse_a = ? and book_b = ? and chapter_b = ? and verse_b = ?)",
            (*a, *b, *b, *a)).fetchone()
        if not row:
            return False, "the two verses are not joined"
        return row[0] >= int(shared), f"{row[0]} words shared"

    def level(self, what, first, second, least):
        """A run, a pair or a verse is rated at least this level."""
        if what == "run":
            row = self.db.execute("select level from runs where book = ? and family = ?",
                                  (first, self.family(second))).fetchone()
        elif what == "pair":
            fa, fb = self.family(first), self.family(second)
            row = self.db.execute(
                "select max(level) from intersections where (family_a = ? and family_b = ?) "
                "or (family_a = ? and family_b = ?)", (fa, fb, fb, fa)).fetchone()
        elif what == "verse":
            book, ch, vs = self.verse(f"{first} {second}")
            row = self.db.execute("select level from verse_map where book = ? and chapter = ? "
                                  "and verse = ?", (book, ch, vs)).fetchone()
        else:
            return False, "the kind must be run, pair or verse"
        if not row or row[0] is None:
            return False, "not in the map, or the map has no levels yet"
        return row[0] >= int(least), f"level {row[0]}"

    def echo(self, where, number):
        book, ch, vs = self.verse(where)
        family = self.family(number)
        rows = self.db.execute(
            "select e.english from echoes e join echo_places p using (echo_id) where p.book = ? "
            "and p.chapter = ? and p.verse = ? and ' ' || e.families || ' ' like ?",
            (book, ch, vs, f"% {family} %")).fetchall()
        return bool(rows), (rows[0][0] if rows else "no echo with that family in the verse")


# how many columns each check takes before the note, least and most
COLUMNS = {"same": (2, 2), "apart": (2, 2), "run": (3, 4), "core": (4, 4),
           "meetings": (3, 3), "meet": (4, 4), "link": (3, 3), "echo": (2, 2), "level": (4, 4)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="the map database")
    ap.add_argument("--checks", default=os.path.join(HERE, "map_checks.tsv"), help="the list of cases")
    ap.add_argument("--quiet", action="store_true", help="print only the cases that fail")
    args = ap.parse_args()

    checker = Checker(args.map)
    passed = failed = 0
    with open(args.checks, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.split("\t")
            kind = cells[0].strip()
            if kind not in COLUMNS:
                print(f"line {line_no}: unknown check '{kind}'")
                failed += 1
                continue
            least, most = COLUMNS[kind]
            # the note is whatever follows the columns the check takes
            values = [c.strip() for c in cells[1:most + 1]]
            note = cells[most + 1].strip() if len(cells) > most + 1 else ""
            if len(values) < least:
                print(f"line {line_no}: '{kind}' needs {least} columns after it")
                failed += 1
                continue
            try:
                holds, found = getattr(checker, kind)(*values)
            except (ValueError, TypeError) as problem:
                holds, found = False, f"could not be read: {problem}"
            if holds:
                passed += 1
            else:
                failed += 1
            if not holds or not args.quiet:
                what = " ".join(v for v in values if v)
                print(f"{'ok  ' if holds else 'FAIL'}  {kind:<8} {what:<34} [{found}]  {note}")

    print(f"\n{passed} hold, {failed} fail")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
