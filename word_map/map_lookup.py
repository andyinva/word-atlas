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
    ../venv/bin/python map_lookup.py --book Rut
    ../venv/bin/python map_lookup.py --book Rut --level 3
    ../venv/bin/python map_lookup.py --about

  --verse BOOK CH:VS   the words of the verse that are in the map, the runs
                       passing through it, the pairs that meet in it and
                       where else they meet, and the verses it echoes
  --word NUMBER        a Strong's number (any member of a family): the books
                       where the family is a run, the words it meets most,
                       and the echoes it stands in
  --pair A B           two Strong's numbers: every place the two families
                       stand close, book by book, closest first
  --book BOOK          a book at one level: its runs, its intersections and
                       its crossroads verses (level 4 and up unless --level
                       says otherwise)
  --level N            show only what is rated N or higher (5 = key ... 1 =
                       everything).  The levels come from map_rate.py, and
                       your own marks in map_marks.tsv win over them.
  --about              when the map was built and how big it is
  --more               longer lists
  --report             also save the answer as a report file, to the Word Atlas
                       report standard: map_book_Rut_report.txt,
                       map_verse_Hos_13_14_report.txt, map_word_H1350_report.txt,
                       map_pair_H1350_H4191_report.txt

Every line that has a level begins with it, as L5 or L3.  A level followed
by * is your own mark.

Book codes: Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh
Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab
Zep Hag Zec Mal.
"""

import argparse
import contextlib
import io
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# the standard head every Word Atlas report carries; the module lives in the main folder
sys.path.insert(0, os.path.dirname(HERE))
import atlas_report_head as head

# what each kind of saved answer holds, and the terms it uses: (title, explanation, terms)
REPORTS = {
    "book": ("A book in the word map",
             "One book at one level: its runs (the word families it uses far more than usual), its "
             "intersections (pairs of families that stand close again and again, with where else "
             "in the Old Testament they meet) and its crossroads verses (where most of the rest "
             "of the Old Testament passes through).  Only parts rated at the level asked for, or "
             "higher, are listed.",
             ["family", "run", "lift", "core", "intersection", "meeting", "echo link", "crossroads",
              "level", "apart"]),
    "verse": ("A verse in the word map",
              "Everything the map knows about one verse: its words that have a place in the map, "
              "the runs of the book that pass through it, the pairs of families that meet in it "
              "with where else they meet, and the verses of other books it echoes.",
              ["family", "run", "lift", "core", "intersection", "meeting", "chance", "echo", "phrase",
               "rare word", "crossroads", "level", "apart"]),
    "word": ("A word in the word map",
             "Everything the map knows about one word family: its members, the books where it is "
             "a strong run, the families it meets most, and the echoes it stands in.",
             ["family", "member", "strong run", "lift", "core", "intersection", "meeting", "seen in",
              "echo", "level"]),
    "pair": ("Two words in the word map",
             "Where two word families stand close together: the books in which the pair is an "
             "intersection, and every verse of the Old Testament where the two meet, closest first.",
             ["family", "intersection", "meeting", "chance", "G2", "seen in", "window", "apart"]),
}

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
        # the levels are added by map_rate.py; without them nothing can be shown by level
        if "level" not in {r[1] for r in self.db.execute("pragma table_info(runs)")}:
            sys.exit("the map has no levels yet: run map_build.py (or map_rate.py)")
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

    @staticmethod
    def lv(level, mark=None):
        """'L5 ' for a level, 'L5*' when it is your own mark."""
        return f"L{level}{'*' if mark is not None else ' '}"

    # ---- the questions ------------------------------------------------------

    def about(self):
        print("THE WORD MAP")
        for item, value in self.db.execute("select item, value from about"):
            print(f"  {item:<36} {value}")

    def verse(self, book, ch, vs, limit, floor):
        row = self.db.execute("select level, mark, crossroads from verse_map where book = ? and "
                              "chapter = ? and verse = ?", (book, ch, vs)).fetchone()
        rated = f"   {self.lv(row[0], row[1])} crossroads score {row[2]}" if row else ""
        print(f"{'=' * 78}\n{self.ref(book, ch, vs)}{rated}\n{'=' * 78}")
        if floor > 1:
            print(f"(showing level {floor} and up)")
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
            f"select family, uses, lift, by_chapter, core_from, core_to, core_share, level, mark from runs "
            f"where book = ? and strong = 1 and level >= ? and family in ({','.join('?' * len(families))}) "
            f"order by level desc, g2 desc", (book, floor, *families)).fetchall() if families else []
        if not rows:
            print("  none")
        for family, uses, lift, by_chapter, core_from, core_to, share, level, mark in rows:
            print(f"  {self.lv(level, mark)} {self.label(family)}: {uses} uses in the book, "
                  f"{lift:.1f} times the usual rate")
            print(f"       half of them in {core_from} to {core_to} ({share * 100:.0f}% of the book)")
            if len(by_chapter) <= 90:
                print(f"       by chapter: {by_chapter}")

        # the pairs that meet here, and where else they meet
        print("\nPAIRS THAT MEET IN THIS VERSE  (pairs stored as an intersection of some book)")
        # each pair with the best level it has in any book, the highest level first
        pairs = self.db.execute(
            "select m.pair_id, count(*), min(m.apart), "
            "(select max(level) from intersections i where i.pair_id = m.pair_id), "
            "(select max(mark) from intersections i where i.pair_id = m.pair_id) "
            "from meetings m where m.book = ? and m.chapter = ? and m.verse = ? group by m.pair_id "
            "order by 4 desc, min(m.apart)", (book, ch, vs)).fetchall()
        pairs = [p for p in pairs if p[3] >= floor]
        if not pairs:
            print("  none")
        for pair_id, n, apart, level, mark in pairs[:limit]:
            fa, fb, ot_meetings, ot_chance = self.db.execute(
                "select family_a, family_b, ot_meetings, ot_chance from intersections "
                "where pair_id = ? limit 1", (pair_id,)).fetchone()
            homes = [b for (b,) in self.db.execute(
                "select book from intersections where pair_id = ? order by book_no", (pair_id,))]
            print(f"  {self.lv(level, mark)} {self.label(fa)}  +  {self.label(fb)}   {apart} apart here")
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
            "select e.kind, e.words, e.english, e.refs, e.level from echoes e join echo_places p "
            "using (echo_id) where p.book = ? and p.chapter = ? and p.verse = ? and e.level >= ? "
            "order by e.level desc, e.n desc, e.verses", (book, ch, vs, floor)).fetchall()
        if not rows:
            print("  none")
        for kind, words_, english, refs, level in rows[:limit]:
            print(f"  {self.lv(level)} {kind:<6} {words_}  ({english})\n             {refs}")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more (add --more)")

    def word(self, number, limit, floor):
        family = self.family_of(number)
        print(f"{'=' * 78}\n{self.label(family)}   family {family}\n{'=' * 78}")
        print(f"members (uses in the Old Testament): {self.members_of(family)}")

        print("\nBOOKS WHERE IT IS A STRONG RUN")
        rows = self.db.execute(
            "select book, uses, lift, share_of_ot, core_from, core_to, core_share, level, mark from runs "
            "where family = ? and strong = 1 and level >= ? order by level desc, g2 desc",
            (family, floor)).fetchall()
        if not rows:
            print("  none")
        for book, uses, lift, of_ot, core_from, core_to, share, level, mark in rows:
            print(f"  {self.lv(level, mark)} {BOOK_NAME[book]:<16} {uses:>4} uses, {lift:>5.1f} times the usual rate, "
                  f"{of_ot * 100:.0f}% of all its uses;  half in {core_from} to {core_to} "
                  f"({share * 100:.0f}% of the book)")

        print("\nWORDS IT MEETS  (intersections it takes part in, the highest level first)")
        rows = self.db.execute(
            "select book, family_a, family_b, meetings, verses, seen_in, refs, level, mark "
            "from intersections where (family_a = ? or family_b = ?) and level >= ? "
            "order by level desc, max(g2, ot_g2) desc", (family, family, floor)).fetchall()
        if not rows:
            print("  none")
        for book, fa, fb, meetings, verses, seen_in, refs, level, mark in rows[:limit]:
            other = fb if fa == family else fa
            print(f"  {self.lv(level, mark)} {BOOK_NAME[book]:<16} + {self.label(other)}: {meetings} meetings in {verses} "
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

    def book(self, code, limit, floor):
        """One book at one level: its runs, its intersections and its crossroads verses."""
        print(f"{'=' * 78}\n{BOOK_NAME[code].upper()}   level {floor} and up\n{'=' * 78}")

        print("\nRUNS")
        rows = self.db.execute(
            "select family, uses, lift, core_from, core_to, core_share, level, mark from runs "
            "where book = ? and strong = 1 and name_kind = '' and level >= ? "
            "order by level desc, g2 desc", (code, floor)).fetchall()
        if not rows:
            print("  none")
        for family, uses, lift, core_from, core_to, share, level, mark in rows[:limit]:
            print(f"  {self.lv(level, mark)} {self.label(family):<40} {uses:>4} uses, {lift:>6.1f} times; "
                  f"half in {core_from} to {core_to} ({share * 100:.0f}%)")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more (add --more)")

        print("\nINTERSECTIONS")
        rows = self.db.execute(
            "select family_a, family_b, meetings, verses, refs, closest_elsewhere, level, mark "
            "from intersections where book = ? and level >= ? order by level desc, g2 desc",
            (code, floor)).fetchall()
        if not rows:
            print("  none")
        for fa, fb, meetings, verses, refs, elsewhere, level, mark in rows[:limit]:
            print(f"  {self.lv(level, mark)} {self.label(fa)}  +  {self.label(fb)}: "
                  f"{meetings} meetings in {verses} verses\n          here: {refs}")
            if elsewhere:
                print(f"          elsewhere: {elsewhere}")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more (add --more)")

        print("\nCROSSROADS VERSES  (where most of the rest of the Old Testament passes through)")
        rows = self.db.execute(
            "select chapter, verse, crossroads, meetings, links, level, mark from verse_map "
            "where book = ? and level >= ? order by level desc, crossroads desc",
            (code, floor)).fetchall()
        if not rows:
            print("  none")
        for ch, vs, score, meetings, links, level, mark in rows[:limit]:
            # the strongest echo link of the verse, to say what it is about
            best = self.db.execute(
                "select book_a, chapter_a, verse_a, book_b, chapter_b, verse_b, english from echo_links "
                "where (book_a = ? and chapter_a = ? and verse_a = ?) or (book_b = ? and chapter_b = ? "
                "and verse_b = ?) order by weight desc limit 1", (code, ch, vs, code, ch, vs)).fetchone()
            about = ""
            if best:
                other = best[3:6] if best[0:3] == (code, ch, vs) else best[0:3]
                about = f"  = {self.ref(*other)}: {best[6][:60]}"
            print(f"  {self.lv(level, mark)} {ch}:{vs:<4} score {score:>3}, {links} echo links{about}")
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
    ap.add_argument("--book", metavar="BOOK", help="a book code, e.g. --book Rut")
    ap.add_argument("--level", type=int, choices=(1, 2, 3, 4, 5), help="show only this level and up")
    ap.add_argument("--about", action="store_true", help="when the map was built and its size")
    ap.add_argument("--more", action="store_true", help="longer lists")
    ap.add_argument("--report", action="store_true", help="also save the answer as a report file")
    args = ap.parse_args()

    the_map = WordMap(args.map)
    limit = 60 if args.more else 12

    # with --report everything printed is also gathered, to be saved under the standard head
    kept = io.StringIO()
    if args.report:
        with contextlib.redirect_stdout(kept):
            answer(args, the_map, limit)
        text = kept.getvalue()
        print(text, end="")
        save_report(args, text)
    else:
        answer(args, the_map, limit)


def save_report(args, text):
    """Save an answer as a report file with the standard head, named after the question."""
    if args.book:
        kind, stem = "book", f"map_book_{args.book}"
    elif args.verse:
        kind, stem = "verse", f"map_verse_{args.verse[0]}_{args.verse[1].replace(':', '_')}"
    elif args.word:
        kind, stem = "word", f"map_word_{args.word.upper()}"
    elif args.pair:
        kind, stem = "pair", f"map_pair_{args.pair[0].upper()}_{args.pair[1].upper()}"
    else:
        print("(--report saves the answer to --book, --verse, --word or --pair)")
        return
    if args.level:
        stem += f"_level{args.level}"
    title, holds, terms = REPORTS[kind]
    top = head.ReportHead(
        title=title, script=__file__, holds=holds, terms=terms,
        more_terms=[("L5, L5*", "The level at the start of a line; a star means it is your own mark.")],
        examples=[("map_lookup.py --book Rut --report", "a book, level 4 and up"),
                  ("map_lookup.py --book Rut --level 3 --report", "the same book, a fuller picture"),
                  ("map_lookup.py --verse Hos 13:14 --report", "a verse"),
                  ("map_lookup.py --word H1350 --report", "a word, by any Strong's number of its family"),
                  ("map_lookup.py --pair H1350 H4191 --report", "two words")],
        switches=[("--book CODE", "a book, by TAHOT code (Gen Exo ... Mal)"),
                  ("--verse CODE CH:VS", "a verse"),
                  ("--word NUMBER", "a Strong's number"),
                  ("--pair A B", "two Strong's numbers"),
                  ("--level N", "only what is rated N or higher (5 = key ... 1 = everything)"),
                  ("--more", "longer lists"),
                  ("--report", "save the answer as a report file as well as printing it"),
                  ("--about", "when the map was built and how big it is")],
        built_from=["word_map.db (the word map, built by map_build.py)"])
    path = head.report_file(stem, subfolder="word_map")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(top.lines(path)) + "\n" + text)
    print(f"\n(saved as {path})")


def answer(args, the_map, limit):
    """Print the answers to whatever was asked."""
    floor = args.level or 1
    if args.about or not (args.verse or args.word or args.pair or args.book):
        the_map.about()
    if args.book:
        if args.book not in BOOK_NAME:
            sys.exit("give a book code, e.g. --book Rut (the codes are listed by --help)")
        the_map.book(args.book, limit, args.level or 4)
    if args.verse:
        book, cv = args.verse
        if book not in BOOK_NAME or ":" not in cv:
            sys.exit("give the verse as a book code and chapter:verse, e.g. --verse Hos 13:14")
        ch, vs = (int(x) for x in cv.split(":"))
        the_map.verse(book, ch, vs, limit, floor)
    if args.word:
        the_map.word(args.word, limit, floor)
    if args.pair:
        the_map.pair(args.pair[0], args.pair[1], limit)


if __name__ == "__main__":
    main()
