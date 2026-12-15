#!/usr/bin/env python3
"""
map_lookup.py  -  ask the word map a question.

It reads word_map.db (built by map_build.py) and nothing else, and
prints what the map knows about a verse, a word, or a pair of words.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python map_lookup.py --verse Hos 13:14
    ../venv/bin/python map_lookup.py --word H1350
    ../venv/bin/python map_lookup.py --pair H1350 H4191
    ../venv/bin/python map_lookup.py --about

  --verse BOOK CH:VS   the words of the verse that are in the map, the runs
                       passing through it, the pairs that meet in it and
                       where else they meet, and the verses it echoes
  --word NUMBER        a Strong's number (any member of a family): the books
                       where the family is a run, the words it meets most,
                       and the echoes it stands in
  --pair A B           two Strong's numbers: every place the two families
                       stand close, book by book, closest first
  --about              when the map was built and how big it is
  --more               longer lists

Book codes: Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh
Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab
Zep Hag Zec Mal.
"""

import argparse
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Book codes in Bible order, with the names printed (the same list the scans use)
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
BOOK_NAME = dict(BOOKS)


class WordMap:
    """The map database and the questions it can answer."""

    def __init__(self, path):
        if not os.path.exists(path):
            sys.exit("word_map.db is missing: run map_build.py first")
        self.db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        # how each family is read: the name of its most-used member
        self.name = {}
        best = {}
        for root, family, word, hebrew, english, uses in self.db.execute(
                "select root, family, word, hebrew, english, ot_uses from members"):
            if family not in best or uses > best[family]:
                best[family] = uses
                self.name[family] = (word, hebrew, english)

    # ---- small helpers ------------------------------------------------------

    def label(self, family):
        """'ga'al גָּאַל (redeem)' for a family."""
        word, hebrew, english = self.name.get(family, ("", "", ""))
        return f"{word} {hebrew} ({english})".strip()

    def family_of(self, number):
        """The family a Strong's number belongs to (stops if the number is unknown)."""
        number = number.upper()
        row = self.db.execute("select family from members where root = ?", (number,)).fetchone()
        if not row:
            sys.exit(f"{number} is not a word of the Hebrew Old Testament in the map")
        return row[0]

    def members_of(self, family):
        rows = self.db.execute("select root, word, english, ot_uses from members where family = ? "
                               "order by ot_uses desc", (family,)).fetchall()
        return ", ".join(f"{w or r} {r} ({e}) {n}" for r, w, e, n in rows)

    @staticmethod
    def ref(book, ch, vs):
        return f"{BOOK_NAME.get(book, book)} {ch}:{vs}"

    # ---- the questions ------------------------------------------------------

    def about(self):
        print("THE WORD MAP")
        for item, value in self.db.execute("select item, value from about"):
            print(f"  {item:<36} {value}")

    def verse(self, book, ch, vs, limit):
        print(f"{'=' * 78}\n{self.ref(book, ch, vs)}\n{'=' * 78}")
        words = self.db.execute(
            "select word_no, root, family, surface, gloss, in_run, in_meeting, in_echo from map_words "
            "where book = ? and chapter = ? and verse = ? order by word_no, in_verse",
            (book, ch, vs)).fetchall()
        if not words:
            print("  no word of this verse has a place in the map (check the book code and the verse)")
            return

        # the words of the verse that are in the map
        print("\nWORDS OF THE VERSE IN THE MAP  (R = in a run of this book, M = in a meeting, E = in an echo)")
        for word_no, root, family, surface, gloss, r, m, e in words:
            marks = ("R" if r else "-") + ("M" if m else "-") + ("E" if e else "-")
            print(f"  {marks}  {surface:<12} {root:<7} {gloss or '':<28} family {self.label(family)}")

        # the runs passing through
        print("\nRUNS OF THE BOOK PASSING THROUGH THIS VERSE")
        families = {w[2] for w in words if w[5]}
        rows = self.db.execute(
            f"select family, uses, lift, by_chapter, core_from, core_to, core_share from runs "
            f"where book = ? and strong = 1 and family in ({','.join('?' * len(families))}) "
            f"order by g2 desc", (book, *families)).fetchall() if families else []
        if not rows:
            print("  none")
        for family, uses, lift, by_chapter, core_from, core_to, share in rows:
            print(f"  {self.label(family)}: {uses} uses in the book, {lift:.1f} times the usual rate")
            print(f"       half of them in {core_from} to {core_to} ({share * 100:.0f}% of the book)")
            if len(by_chapter) <= 90:
                print(f"       by chapter: {by_chapter}")

        # the pairs that meet here, and where else they meet
        print("\nPAIRS THAT MEET IN THIS VERSE  (pairs stored as an intersection of some book)")
        pairs = self.db.execute(
            "select pair_id, count(*), min(apart) from meetings where book = ? and chapter = ? "
            "and verse = ? group by pair_id order by min(apart)", (book, ch, vs)).fetchall()
        if not pairs:
            print("  none")
        for pair_id, n, apart in pairs[:limit]:
            fa, fb, ot_meetings, ot_chance = self.db.execute(
                "select family_a, family_b, ot_meetings, ot_chance from intersections "
                "where pair_id = ? limit 1", (pair_id,)).fetchone()
            homes = [b for (b,) in self.db.execute(
                "select book from intersections where pair_id = ? order by book_no", (pair_id,))]
            print(f"  {self.label(fa)}  +  {self.label(fb)}   {apart} apart here")
            print(f"       an intersection of: {', '.join(BOOK_NAME[b] for b in homes)};  "
                  f"{ot_meetings} meetings in the Old Testament (chance {ot_chance})")
            # the closest meetings in other books, one for each verse
            others = self.db.execute(
                "select book, chapter, verse, min(apart) from meetings where pair_id = ? and book != ? "
                "group by book, chapter, verse order by min(apart), book_no limit 5",
                (pair_id, book)).fetchall()
            if others:
                print("       elsewhere: " + "; ".join(
                    f"{self.ref(b, c, v)} ({d} apart)" for b, c, v, d in others))
        if len(pairs) > limit:
            print(f"  ... and {len(pairs) - limit} more (add --more)")

        # the echoes
        print("\nECHOES OF THIS VERSE  (a rare phrase or word shared with another book)")
        rows = self.db.execute(
            "select e.kind, e.words, e.english, e.refs from echoes e join echo_places p using (echo_id) "
            "where p.book = ? and p.chapter = ? and p.verse = ? order by e.n desc, e.verses",
            (book, ch, vs)).fetchall()
        if not rows:
            print("  none")
        for kind, words_, english, refs in rows[:limit]:
            print(f"  {kind:<6} {words_}  ({english})\n         {refs}")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more (add --more)")

    def word(self, number, limit):
        family = self.family_of(number)
        print(f"{'=' * 78}\n{self.label(family)}   family {family}\n{'=' * 78}")
        print(f"members (uses in the Old Testament): {self.members_of(family)}")

        print("\nBOOKS WHERE IT IS A STRONG RUN")
        rows = self.db.execute(
            "select book, uses, lift, share_of_ot, core_from, core_to, core_share from runs "
            "where family = ? and strong = 1 order by g2 desc", (family,)).fetchall()
        if not rows:
            print("  none")
        for book, uses, lift, of_ot, core_from, core_to, share in rows:
            print(f"  {BOOK_NAME[book]:<16} {uses:>4} uses, {lift:>5.1f} times the usual rate, "
                  f"{of_ot * 100:.0f}% of all its uses;  half in {core_from} to {core_to} "
                  f"({share * 100:.0f}% of the book)")

        print("\nWORDS IT MEETS  (intersections it takes part in, strongest first)")
        rows = self.db.execute(
            "select book, family_a, family_b, meetings, verses, seen_in, refs, g2, ot_g2 "
            "from intersections where family_a = ? or family_b = ? "
            "order by max(g2, ot_g2) desc", (family, family)).fetchall()
        if not rows:
            print("  none")
        for book, fa, fb, meetings, verses, seen_in, refs, _, _ in rows[:limit]:
            other = fb if fa == family else fa
            print(f"  {BOOK_NAME[book]:<16} + {self.label(other)}: {meetings} meetings in {verses} "
                  f"verses (seen in: {seen_in})\n       {refs}")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more (add --more)")

        print("\nECHOES IT STANDS IN")
        rows = self.db.execute(
            "select kind, words, english, refs from echoes where ' ' || families || ' ' like ? "
            "order by n desc, verses", (f"% {family} %",)).fetchall()
        if not rows:
            print("  none")
        for kind, words_, english, refs in rows[:limit]:
            print(f"  {kind:<6} {words_}  ({english})\n         {refs}")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more (add --more)")

    def pair(self, number_a, number_b, limit):
        fa, fb = self.family_of(number_a), self.family_of(number_b)
        print(f"{'=' * 78}\n{self.label(fa)}  +  {self.label(fb)}\n{'=' * 78}")
        row = self.db.execute(
            "select pair_id, ot_meetings, ot_chance, ot_g2 from intersections where "
            "(family_a = ? and family_b = ?) or (family_a = ? and family_b = ?) limit 1",
            (fa, fb, fb, fa)).fetchone()
        if not row:
            print("  This pair is not stored: in no book do the two meet often enough, with one of\n"
                  "  them a run of that book.  word_repeat_experiment.py --pair lists any pair at all.")
            return
        pair_id, ot_meetings, ot_chance, ot_g2 = row
        print(f"{ot_meetings} meetings in the Old Testament; chance would give about {ot_chance} "
              f"(G2 {ot_g2})")
        print("\nAN INTERSECTION OF THESE BOOKS")
        for book, meetings, verses, expected, seen_in, refs in self.db.execute(
                "select book, meetings, verses, expected, seen_in, refs from intersections "
                "where pair_id = ? order by book_no", (pair_id,)):
            print(f"  {BOOK_NAME[book]:<16} {meetings} meetings in {verses} verses "
                  f"(chance in the book {expected}); seen in: {seen_in}\n       {refs}")
        print("\nEVERY PLACE THEY MEET, CLOSEST FIRST")
        rows = self.db.execute(
            "select book, chapter, verse, min(apart) from meetings where pair_id = ? "
            "group by book, chapter, verse order by min(apart), book_no, chapter, verse",
            (pair_id,)).fetchall()
        for book, ch, vs, apart in rows[:limit * 4]:
            print(f"  {apart:>2} apart   {self.ref(book, ch, vs)}")
        if len(rows) > limit * 4:
            print(f"  ... and {len(rows) - limit * 4} more verses (add --more)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="the map database")
    ap.add_argument("--verse", nargs=2, metavar=("BOOK", "CH:VS"), help="e.g. --verse Hos 13:14")
    ap.add_argument("--word", metavar="NUMBER", help="a Strong's number, e.g. --word H1350")
    ap.add_argument("--pair", nargs=2, metavar=("A", "B"), help="two Strong's numbers")
    ap.add_argument("--about", action="store_true", help="when the map was built and its size")
    ap.add_argument("--more", action="store_true", help="longer lists")
    args = ap.parse_args()

    the_map = WordMap(args.map)
    limit = 60 if args.more else 12
    if args.about or not (args.verse or args.word or args.pair):
        the_map.about()
    if args.verse:
        book, cv = args.verse
        if book not in BOOK_NAME or ":" not in cv:
            sys.exit("give the verse as a book code and chapter:verse, e.g. --verse Hos 13:14")
        ch, vs = (int(x) for x in cv.split(":"))
        the_map.verse(book, ch, vs, limit)
    if args.word:
        the_map.word(args.word, limit)
    if args.pair:
        the_map.pair(args.pair[0], args.pair[1], limit)


if __name__ == "__main__":
    main()
