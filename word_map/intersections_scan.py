#!/usr/bin/env python3
"""
intersections_scan.py  -  find where the runs of each book cross other words.

runs_scan.py found the RUNS: redeem in Ruth.  This script finds the
INTERSECTIONS: redeem standing close to death in Ruth, again and again,
more often than the two would meet by accident.  Then, for every such
pair, it lists every place in the whole Old Testament where the same two
families stand close, so the meeting in Ruth can be followed to Hosea
13:14, "I will redeem them from death".

One side of an intersection is always a strong run of the book (from the
runs table).  The other side may be ANY word family used in the book,
whether or not it is a run there.  Death is too common a word to be a
run in Ruth, yet its crossing with redeem is the point of the book, so
the partner is not required to be a run.

It reads words.db (the word table) and the runs table in
word_map.db, both written by runs_scan.py, and adds to word_map.db:

    table intersections   one row for each book and pair
    table meetings        every place in the Old Testament where a
                          stored pair stands close: the trace to the text
    intersections.tsv     the intersections table as a plain file
    intersections_report.txt   the strongest of each book, for reading

Nothing else is changed.  Run runs_scan.py first, whenever the families
have changed.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python intersections_scan.py

    ../venv/bin/python intersections_scan.py --books Rut Hos    only these books
    ../venv/bin/python intersections_scan.py --window 5         a tighter meaning of "close"
    ../venv/bin/python intersections_scan.py --names            let names be partners too

TERMS
  close       two words standing no more than WINDOW Hebrew words apart
              (10 unless --window says otherwise), counted in whole
              Hebrew words, function words included.  The same rule as
              word_repeat_experiment.py.
  meeting     one use of the first family close to one use of the second.
              A verse with redeem three times and death twice can hold
              several meetings, so the number of different verses is
              stored beside it.
  expected    how many meetings the book would hold if its uses of the two
              families fell anywhere in the book at random:
              (uses of one) x (uses of the other) x 2 x window / (words in
              the book).
  lift        meetings divided by expected.
  G2          how surprising the number of meetings is against expected:
              2 x (meetings x ln(meetings / expected) - (meetings - expected)).
              10.8 or more is under 1 chance in 1000.

WHAT IS STORED
  A pair is stored for a book when it meets there at least MIN_MEETINGS
  times (3), in at least MIN_VERSES different verses (2), so that one
  crowded verse alone does not make an intersection: an intersection is
  a meeting that RECURS.  It must then pass one of two tests, and the
  column seen_in says which:

  book   the meetings in the book are more than the book's own uses of
         the two families would give by chance (G2 10.8 or more).
  OT     the two families stand close across the whole Old Testament
         more than chance would give (ot_g2 10.8 or more).
  both   both tests.

  Both tests are needed.  Redeem and death in Ruth pass only the second:
  Ruth uses both words so often in so small a space that four meetings
  are no more than chance inside the book.  It is across the Old
  Testament (20 meetings against about 8) that the pair stands out.

COLUMNS OF THE intersections TABLE
  pair_id           number of the pair; the meetings table uses it
  book, book_no     the book where this intersection was found
  family_a, word_a, english_a   the run
  family_b, word_b, english_b   the partner
  b_is_run          1 when the partner is also a strong run of this book
  uses_a, uses_b    uses of each family in this book
  meetings, verses  meetings in this book, and the different verses they stand in
  expected, lift, g2
  closest           the fewest words between the two in this book
  first_ref, last_ref   first and last verse where they meet in this book
  refs              the verses where they meet (up to 12)
  seen_in           book, OT or both: which test the pair passed (see above)
  ot_meetings       meetings in the whole Old Testament
  ot_chance         meetings the whole Old Testament would hold by chance
  ot_g2             G2 of ot_meetings against ot_chance
  elsewhere         meetings outside this book
  books_elsewhere   how many other books hold a meeting
  closest_elsewhere the closest meetings outside this book (up to 5)

COLUMNS OF THE meetings TABLE
  pair_id, book, book_no, chapter, verse   where the first family stands
  word_a, word_b    running word numbers (word_no in words.db)
  apart             words between the two
"""

import argparse
import csv
import math
import os
import sqlite3
import sys
from collections import Counter, defaultdict

# the word table, the names of families and the book list come from the
# experiment script, unchanged
import word_repeat_experiment as wre
# the standard head every Word Atlas report carries (it lives in the main folder,
# which word_repeat_experiment has already put on the path)
import atlas_report_head as head

HERE = os.path.dirname(os.path.abspath(__file__))

MIN_MEETINGS = 3      # fewer meetings than this is not an intersection
MIN_VERSES = 2        # ... and they must stand in at least two verses
STRONG_G2 = 10.8      # G2 at which luck is under 1 in 1000

# The columns of the intersections table, in order: one list serves the
# database, the TSV file and the insert statement.
COLUMNS = [
    ("pair_id", "integer"), ("book", "text"), ("book_no", "integer"),
    ("family_a", "text"), ("word_a", "text"), ("english_a", "text"),
    ("family_b", "text"), ("word_b", "text"), ("english_b", "text"),
    ("b_is_run", "integer"), ("uses_a", "integer"), ("uses_b", "integer"),
    ("meetings", "integer"), ("verses", "integer"),
    ("expected", "real"), ("lift", "real"), ("g2", "real"), ("closest", "integer"),
    ("first_ref", "text"), ("last_ref", "text"), ("refs", "text"),
    ("seen_in", "text"), ("ot_meetings", "integer"), ("ot_chance", "real"), ("ot_g2", "real"),
    ("elsewhere", "integer"), ("books_elsewhere", "integer"), ("closest_elsewhere", "text"),
]


def surprise(seen, expected):
    """G2 for a count against the count expected by chance (0 when not above it)."""
    if seen <= expected:
        return 0.0
    return 2 * (seen * math.log(seen / expected) - (seen - expected))


def scan_book(code, content, runs, book_length, window):
    """The pairs of one book that pass the test.

    content is the book's content words in order: (word_no, chapter, verse,
    family).  runs is the set of the book's strong run families.
    Returns a list of (run, partner, meetings) where meetings is a list of
    (word_no of run, word_no of partner, chapter, verse, apart).
    """
    uses = Counter(w[3] for w in content)
    met = defaultdict(list)
    # Walk the book once.  For each word look only FORWARD to the words
    # within the window, so each meeting is seen once.
    for i, (no_i, ch_i, vs_i, fam_i) in enumerate(content):
        j = i + 1
        while j < len(content) and content[j][0] - no_i <= window:
            no_j, ch_j, vs_j, fam_j = content[j]
            j += 1
            if fam_i == fam_j or no_i == no_j:
                continue
            i_run, j_run = fam_i in runs, fam_j in runs
            if not (i_run or j_run):
                continue                      # neither is a run: not our business
            # put the run first; when both are runs, keep one fixed order
            if i_run and (not j_run or fam_i < fam_j):
                met[(fam_i, fam_j)].append((no_i, no_j, ch_i, vs_i, no_j - no_i))
            else:
                met[(fam_j, fam_i)].append((no_j, no_i, ch_j, vs_j, no_j - no_i))

    kept = []
    for (fa, fb), places in met.items():
        verses = {(p[2], p[3]) for p in places}
        if len(places) < MIN_MEETINGS or len(verses) < MIN_VERSES:
            continue
        expected = uses[fa] * uses[fb] * 2 * window / book_length
        score = surprise(len(places), expected)
        # no test of the score here: main() keeps the pair if it is
        # surprising in the book OR across the whole Old Testament
        kept.append((fa, fb, places, expected, score, uses[fa], uses[fb]))
    return kept


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="word table (from runs_scan.py)")
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="database with the runs table")
    ap.add_argument("--tsv", default=os.path.join(HERE, "intersections.tsv"), help="the table as a plain file")
    ap.add_argument("--out", default=head.report_file("intersections", subfolder="word_map", make=False),
                    help="report file (reports/word_map/intersections_report.txt)")
    ap.add_argument("--books", nargs="+", default=[c for c, _ in wre.BOOKS], help="TAHOT book codes")
    ap.add_argument("--window", type=int, default=10, help="words apart that still count as close")
    ap.add_argument("--show", type=int, default=12, help="intersections printed for each book")
    ap.add_argument("--names", action="store_true", help="let names of persons and places be partners")
    args = ap.parse_args()

    if not (os.path.exists(args.db) and os.path.exists(args.map)):
        sys.exit("words.db or word_map.db is missing: run runs_scan.py first")

    # ---- read the word table and the runs ----------------------------------
    db = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    lex = wre.Lexicon(db)
    # every content word in order; names dropped unless --names
    words = wre.load_content(db, keep_names=args.names)
    total_words = db.execute("select max(word_no) from words").fetchone()[0]
    book_length = dict(db.execute("select book, max(word_no) - min(word_no) + 1 from words group by book"))
    db.close()

    mapdb = sqlite3.connect(args.map)
    runs = defaultdict(set)              # book -> its strong run families (names left out)
    for book, family in mapdb.execute("select book, family from runs where strong = 1 and name_kind = ''"):
        runs[book].add(family)

    by_book = defaultdict(list)          # book -> its content words in order
    ot_uses = Counter()
    where = {}                           # word_no -> (book, chapter, verse)
    for word_no, book, ch, vs, family, _ in words:
        by_book[book].append((word_no, ch, vs, family))
        ot_uses[family] += 1
        where[word_no] = (book, ch, vs)

    def name(family):
        """(pronunciation, English) of the family's most-used member."""
        head = lex.members[family].most_common(1)[0][0]
        return lex.translit(head), lex.gloss.get(head, "")

    # ---- 1. the intersections of each book ---------------------------------
    order = {code: i for i, (code, _) in enumerate(wre.BOOKS, 1)}
    found = []                           # (book, run, partner, places, expected, g2, uses_a, uses_b)
    for code in args.books:
        if code not in order:
            print(f"unknown book code {code}")
            continue
        for row in scan_book(code, by_book[code], runs[code], book_length[code], args.window):
            found.append((code,) + row)

    # one number for each pair of families, whichever book it was found in
    pair_id = {}
    for _, fa, fb, *_ in found:
        pair_id.setdefault(tuple(sorted((fa, fb))), len(pair_id) + 1)

    # ---- 2. every meeting of those pairs in the whole Old Testament ---------
    # One walk through the Old Testament, looking forward within the window,
    # keeping a meeting only when its pair is one of the stored pairs.  The
    # walk stops at a book's end: the last words of Judges and the first of
    # Ruth stand side by side only in the numbering of the word table.
    ot_meet = defaultdict(list)          # pair key -> [(word_no first family, word_no second, apart)]
    for i, (no_i, book_i, _, _, fam_i, _) in enumerate(words):
        j = i + 1
        while j < len(words) and words[j][0] - no_i <= args.window and words[j][1] == book_i:
            no_j, fam_j = words[j][0], words[j][4]
            j += 1
            if fam_i == fam_j or no_i == no_j:
                continue
            key = (fam_i, fam_j) if fam_i < fam_j else (fam_j, fam_i)
            if key in pair_id:
                # store the word numbers in the order of the key
                first, second = (no_i, no_j) if key[0] == fam_i else (no_j, no_i)
                ot_meet[key].append((first, second, no_j - no_i))

    # ---- 3. the rows of the intersections table -----------------------------
    rows = []
    kept_pairs = set()
    for code, fa, fb, places, expected, score, uses_a, uses_b in found:
        key = tuple(sorted((fa, fb)))
        everywhere = ot_meet[key]
        # the two tests: surprising inside this book, or across the Old Testament
        ot_chance = ot_uses[fa] * ot_uses[fb] * 2 * args.window / total_words
        ot_score = surprise(len(everywhere), ot_chance)
        in_book, in_ot = score >= STRONG_G2, ot_score >= STRONG_G2
        if not (in_book or in_ot):
            continue
        kept_pairs.add(key)
        outside = [m for m in everywhere if where[m[0]][0] != code]
        # the closest meetings outside the book, one for each verse
        seen, near = set(), []
        for first, second, apart in sorted(outside, key=lambda m: m[2]):
            place = where[first]
            if place not in seen:
                seen.add(place)
                near.append(f"{wre.ref(*place)} ({apart} apart)")
            if len(near) == 5:
                break
        verse_list = []
        for p in places:                 # the verses in the book, in order, each once
            v = f"{p[2]}:{p[3]}"
            if v not in verse_list:
                verse_list.append(v)
        word_a, english_a = name(fa)
        word_b, english_b = name(fb)
        rows.append({
            "pair_id": pair_id[key], "book": code, "book_no": order[code],
            "family_a": fa, "word_a": word_a, "english_a": english_a,
            "family_b": fb, "word_b": word_b, "english_b": english_b,
            "b_is_run": 1 if fb in runs[code] else 0,
            "uses_a": uses_a, "uses_b": uses_b,
            "meetings": len(places), "verses": len(verse_list),
            "expected": round(expected, 2), "lift": round(len(places) / expected, 1),
            "g2": round(score, 1), "closest": min(p[4] for p in places),
            "first_ref": verse_list[0], "last_ref": verse_list[-1],
            "refs": ", ".join(verse_list[:12]) + (" ..." if len(verse_list) > 12 else ""),
            "seen_in": "both" if (in_book and in_ot) else ("book" if in_book else "OT"),
            "ot_meetings": len(everywhere),
            "ot_chance": round(ot_chance, 1), "ot_g2": round(ot_score, 1),
            "elsewhere": len(outside),
            "books_elsewhere": len({where[m[0]][0] for m in outside}),
            "closest_elsewhere": "; ".join(near),
        })
    # within each book: the most surprising in the book first
    rows.sort(key=lambda r: (r["book_no"], -r["g2"], -r["ot_g2"]))
    # pairs that passed neither test are dropped, with their meetings
    pair_id = {key: number for key, number in pair_id.items() if key in kept_pairs}

    # ---- 4. write the tables ------------------------------------------------
    mapdb.execute("drop table if exists intersections")
    mapdb.execute("drop table if exists meetings")
    mapdb.execute("create table intersections (" + ", ".join(f"{n} {t}" for n, t in COLUMNS) + ")")
    marks = ",".join("?" * len(COLUMNS))
    mapdb.executemany(f"insert into intersections values ({marks})",
                      [[r[n] for n, _ in COLUMNS] for r in rows])
    mapdb.execute("""create table meetings (
        pair_id integer, book text, book_no integer, chapter integer, verse integer,
        word_a integer, word_b integer, apart integer)""")
    meeting_rows = []
    for key, number in pair_id.items():
        for first, second, apart in ot_meet[key]:
            book, ch, vs = where[first]
            meeting_rows.append((number, book, order[book], ch, vs, first, second, apart))
    mapdb.executemany("insert into meetings values (?,?,?,?,?,?,?,?)", meeting_rows)
    mapdb.execute("create index intersections_book on intersections(book_no, g2)")
    mapdb.execute("create index intersections_pair on intersections(pair_id)")
    mapdb.execute("create index meetings_pair on meetings(pair_id, book_no)")
    mapdb.commit()
    mapdb.close()

    with open(args.tsv, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow([n for n, _ in COLUMNS])
        for r in rows:
            out.writerow([r[n] for n, _ in COLUMNS])

    # ---- 5. the report ------------------------------------------------------
    top = head.ReportHead(
        title="The intersections of every book",
        script=__file__,
        holds=["For each book, the pairs of word families that stand close together in it again "
               "and again: redeem with death in Ruth.  One of the two is always a strong run of the "
               "book; the other may be any word family.  For each pair the report gives the verses "
               "where they meet in the book and the closest places they meet in other books.",
               "Each book has two lists.  A: pairs that stand out inside the book.  B: pairs that "
               "are ordinary inside the book but are a known pair across the Old Testament.  "
               "Only the strongest of each list are printed; every pair is in intersections.tsv "
               "and in word_map.db, table intersections, and every place they meet in table meetings.",
               "Names of persons and places are left out as partners unless --names is given."],
        terms=["family", "strong run", "window", "meeting", "intersection", "chance", "G2", "seen in", "apart"],
        more_terms=[("meet N in M verses", "N meetings in the book, standing in M different verses."),
                    ("expect", "The meetings chance would give inside the book."),
                    ("OT", "Meetings anywhere in the Old Testament, with the chance figure and its G2."),
                    ("*", "The partner is also a strong run of this book."),
                    ("here, elsewhere", "The verses of the book where the pair meets, and the closest "
                                        "meetings in other books.")],
        examples=[("intersections_scan.py", "all 39 books"),
                  ("intersections_scan.py --books Rut Hos", "only these books"),
                  ("intersections_scan.py --window 5", "a tighter meaning of close"),
                  ("intersections_scan.py --names", "let names be partners too")],
        switches=[("--books CODE ...", "the books to scan; all 39 unless given"),
                  ("--window N", "words apart that still count as close (10)"),
                  ("--names", "let names of persons and places be partners"),
                  ("--show N", "pairs printed for each list of each book (12)"),
                  ("--out FILE, --tsv FILE", "where to write this report and the table as a plain file"),
                  ("--db FILE, --map FILE", "the word table and the map database (run runs_scan.py first)")],
        built_from=["words.db (the word table) and word_map.db table runs, both from runs_scan.py"])
    out = top.lines(args.out) + [
        f"window {args.window} words; stored: at least {MIN_MEETINGS} meetings in at least "
        f"{MIN_VERSES} verses, and G2 {STRONG_G2} or more in the book, across the Old Testament, or both",
        f"{len(rows)} intersections; {len(pair_id)} different pairs; "
        f"{len(meeting_rows)} meetings of those pairs in the Old Testament"]
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["book"]].append(r)

    def show(r, i):
        """Three lines of the report for one intersection."""
        a = f"{r['word_a']} ({r['english_a']})".strip()
        b = f"{r['word_b']} ({r['english_b']})".strip() + ("*" if r["b_is_run"] else "")
        out.append(f"{i:>3}  {a}  +  {b}")
        out.append(f"       meet {r['meetings']} in {r['verses']} verses, expect {r['expected']:.1f}, "
                   f"G2 {r['g2']:.0f}, closest {r['closest']} apart;  OT {r['ot_meetings']} "
                   f"(chance {r['ot_chance']:.1f}, G2 {r['ot_g2']:.0f})")
        out.append(f"       here: {r['refs']}")
        if r["closest_elsewhere"]:
            out.append(f"       elsewhere ({r['elsewhere']} in {r['books_elsewhere']} books): "
                       f"{r['closest_elsewhere']}")

    for code, book_name in wre.BOOKS:
        if code not in grouped:
            continue
        # two lists: pairs that stand out inside the book, and pairs that are
        # ordinary inside the book but known across the Old Testament
        inside = [r for r in grouped[code] if r["seen_in"] != "OT"]
        across = sorted((r for r in grouped[code] if r["seen_in"] == "OT"), key=lambda r: -r["ot_g2"])
        out.append(f"\n{'=' * 100}\n{book_name.upper()}  ({len(grouped[code])} intersections: "
                   f"{len(inside)} stand out in the book, {len(across)} only across the Old Testament)"
                   f"\n{'=' * 100}")
        out.append("A. Standing out in the book")
        for i, r in enumerate(inside[:args.show], 1):
            show(r, i)
        out.append("\nB. Ordinary in the book, but a known pair across the Old Testament")
        for i, r in enumerate(across[:args.show], 1):
            show(r, i)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)   # reports/word_map may not exist yet
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"{len(order)} books in the list; {len({r['book'] for r in rows})} hold an intersection")
    print(f"intersections: {len(rows)}   different pairs: {len(pair_id)}   "
          f"meetings stored: {len(meeting_rows)}")
    print(f"tables 'intersections' and 'meetings' written to {args.map}")
    print(f"report written to {args.out}")


if __name__ == "__main__":
    main()
