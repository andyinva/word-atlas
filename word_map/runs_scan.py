#!/usr/bin/env python3
"""
runs_scan.py  -  find the runs of every book of the Hebrew Old Testament.

A RUN is a word family that one book uses far more than the rest of the
Old Testament would lead us to expect: redeem in Ruth, locust in Joel.
word_repeat_experiment.py found them for one or two books at a time and
printed them.  This script uses the very same measures (it imports them
from that script, so the two cannot drift apart), runs them on all 39
books, and STORES the result so later steps can build on it:

    word_map.db    table runs: one row for each book and family
    runs.tsv       the same rows as a plain file (opens in LibreOffice Calc)
    runs_report.txt  the strongest runs of each book, for reading

Nothing existing is changed.  lxx.db is only read.  words.db is
rebuilt, exactly as word_repeat_experiment.py rebuilds it, so the scan
always follows the families.tsv that family_check.py last wrote.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python runs_scan.py

    ../venv/bin/python runs_scan.py --books Rut Jol     only these books
    ../venv/bin/python runs_scan.py --show 20           20 runs a book in the report

WHAT COUNTS AS A RUN
  A family is stored when the book uses it at least MIN_USES times (3)
  and more often than the Old Testament rate.  Each row is then marked:

  strong = 1   G2 of 10.8 or more (under 1 chance in 1000 of being luck)
               AND a lift of 3 or more (three times the usual rate).
               These are the runs the map will be built from.
  strong = 0   used more than usual, but not enough to stand out.  They
               are kept so the threshold can be moved later without a
               new scan.

COLUMNS OF THE runs TABLE  (count, expected, lift, G2 and bunching are
explained at the top of word_repeat_experiment.py)
  book, book_no     TAHOT book code and its place in Bible order (1 to 39)
  family            the family's head number, as in families.tsv
  word, hebrew, english   the family's most-used member, for reading
  members           every member used anywhere, commonest first
  name_kind         person, place, people or title when the family is a name
  uses              times the family is used in this book
  ot_uses           times it is used in the whole Old Testament
  share_of_ot       uses / ot_uses: 0.50 means half of all its uses are here
  expected, lift, g2, bunching
  strong            1 or 0, as above
  first_ref, last_ref   the first and last verse where it is used
  by_chapter        uses in each chapter:  1:- 2:1 3:7 4:15
  peak_chapter, peak_uses   the chapter with the most uses
  core_from, core_to    WHERE IT RISES: the shortest stretch of the book
                    that holds half of the uses (first and last verse)
  core_share        how much of the book that stretch covers.  0.05 means
                    half the uses stand in one twentieth of the book: a
                    tight run.  Near 0.50 the uses are spread evenly.
  first_word, last_word   running word numbers (word_no in words.db)
                    of the first and last use, so every use can be traced.
"""

import argparse
import csv
import os
import sqlite3
from collections import Counter, defaultdict

# The measures come from the experiment script, unchanged: its word table,
# its G2, its bunching and its way of naming a family.
import word_repeat_experiment as wre
# the standard head every Word Atlas report carries (it lives in the main folder,
# which word_repeat_experiment has already put on the path)
import atlas_report_head as head

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)

MIN_USES = 3          # fewer uses than this is not a run
STRONG_G2 = 10.8      # G2 at which luck is under 1 in 1000
STRONG_LIFT = wre.MIN_LIFT   # 3.0: the same line the experiment draws

# The columns of the runs table, in order.  One list serves the database,
# the TSV file and the insert statement, so they always agree.
COLUMNS = [
    ("book", "text"), ("book_no", "integer"), ("family", "text"),
    ("word", "text"), ("hebrew", "text"), ("english", "text"), ("members", "text"),
    ("name_kind", "text"), ("uses", "integer"), ("ot_uses", "integer"),
    ("share_of_ot", "real"), ("expected", "real"), ("lift", "real"), ("g2", "real"),
    ("bunching", "real"), ("strong", "integer"),
    ("first_ref", "text"), ("last_ref", "text"), ("by_chapter", "text"),
    ("peak_chapter", "integer"), ("peak_uses", "integer"),
    ("core_from", "text"), ("core_to", "text"), ("core_share", "real"),
    ("first_word", "integer"), ("last_word", "integer"),
]


def core_stretch(places, book_words):
    """The shortest stretch of the book holding half of the uses.

    places is the list of (word_no, chapter, verse) of each use, in order.
    Returns (first place, last place, share of the book the stretch covers).
    """
    need = (len(places) + 1) // 2            # half the uses, rounded up
    best = None
    # slide a frame of 'need' uses along the list and keep the narrowest
    for i in range(len(places) - need + 1):
        width = places[i + need - 1][0] - places[i][0] + 1
        if best is None or width < best[0]:
            best = (width, places[i], places[i + need - 1])
    width, start, end = best
    return start, end, width / book_words


def scan_book(code, book_no, words, ot_count, n_ot, book_length, is_name, lex):
    """The rows of the runs table for one book."""
    in_book = [w for w in words if w[1] == code]
    n_book = len(in_book)                    # content words in the book

    # where each family stands: running word number, chapter and verse
    places = defaultdict(list)
    for word_no, _, ch, vs, family, _ in in_book:
        places[family].append((word_no, ch, vs))
    chapters = sorted({w[2] for w in in_book})

    rows = []
    for family, here in places.items():
        a = len(here)
        if a < MIN_USES:
            continue
        expected = ot_count[family] * n_book / n_ot
        if a <= expected:
            continue                         # used less than usual: not a run
        b = ot_count[family] - a             # uses in the rest of the Old Testament
        score = wre.g2(a, b, n_book, n_ot - n_book)
        lift = a / expected
        bunch = wre.bunching([p[0] for p in here])

        # uses chapter by chapter, and the chapter with the most
        per_ch = Counter(ch for _, ch, _ in here)
        by_ch = " ".join(f"{ch}:{per_ch[ch]}" if per_ch[ch] else f"{ch}:-" for ch in chapters)
        peak_ch, peak_n = max(per_ch.items(), key=lambda item: (item[1], -item[0]))

        # where it rises: the shortest stretch holding half the uses
        start, end, share = core_stretch(here, book_length)

        # the family's most-used member gives the name it is read by
        head = lex.members[family].most_common(1)[0][0]
        rows.append({
            "book": code, "book_no": book_no, "family": family,
            "word": lex.translit(head), "hebrew": lex.lemma.get(head, ""),
            "english": lex.gloss.get(head, ""), "members": lex.member_list(family),
            "name_kind": is_name.get(family, ""),
            "uses": a, "ot_uses": ot_count[family],
            "share_of_ot": round(a / ot_count[family], 3),
            "expected": round(expected, 2), "lift": round(lift, 2), "g2": round(score, 1),
            "bunching": None if bunch is None else round(bunch, 2),
            "strong": 1 if (score >= STRONG_G2 and lift >= STRONG_LIFT) else 0,
            "first_ref": f"{here[0][1]}:{here[0][2]}", "last_ref": f"{here[-1][1]}:{here[-1][2]}",
            "by_chapter": by_ch, "peak_chapter": peak_ch, "peak_uses": peak_n,
            "core_from": f"{start[1]}:{start[2]}", "core_to": f"{end[1]}:{end[2]}",
            "core_share": round(share, 3),
            "first_word": here[0][0], "last_word": here[-1][0],
        })
    rows.sort(key=lambda r: -r["g2"])        # the most surprising first
    return rows, n_book


def write_table(path, rows):
    """Put the rows in word_map.db, table runs (the table is made afresh)."""
    db = sqlite3.connect(path)
    db.execute("drop table if exists runs")
    db.execute("create table runs (" + ", ".join(f"{n} {t}" for n, t in COLUMNS) + ")")
    marks = ",".join("?" * len(COLUMNS))
    db.executemany(f"insert into runs values ({marks})",
                   [[r[n] for n, _ in COLUMNS] for r in rows])
    # the two ways the table will be asked: by book, and by family across books
    db.execute("create index runs_book on runs(book_no, g2)")
    db.execute("create index runs_family on runs(family)")
    db.commit()
    db.close()


def write_tsv(path, rows):
    """The same rows as a tab-separated file."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow([n for n, _ in COLUMNS])
        for r in rows:
            out.writerow(["" if r[n] is None else r[n] for n, _ in COLUMNS])


def write_report(path, rows, sizes, show, family_source):
    """The strongest runs of each book, names apart, for reading."""
    strong = [r for r in rows if r["strong"]]
    top = head.ReportHead(
        title="The runs of every book",
        script=__file__,
        holds=["For each book of the Hebrew Old Testament, the word families the book uses far "
               "more than the rest of the Old Testament would lead us to expect: redeem in Ruth, "
               "locust in Joel.  Each book lists its strongest runs first, with how often the "
               "family is used, how far that is above the usual rate, and where in the book it rises.",
               "Names of persons and places are counted in the table but left out of this report.  "
               "Every row, names included, is in runs.tsv and in word_map.db, table runs."],
        terms=["family", "run", "strong run", "uses", "expected", "lift", "G2", "bunching", "core"],
        more_terms=[("of OT", "The share of all the family's Old Testament uses that stand in this book."),
                    ("peak", "The chapter with the most uses, and how many.")],
        examples=[("runs_scan.py", "all 39 books"),
                  ("runs_scan.py --books Rut Jol", "only these books"),
                  ("runs_scan.py --show 20", "20 runs a book in this report")],
        switches=[("--books CODE ...", "the books to scan, by TAHOT code (Gen Exo ... Mal); all 39 unless given"),
                  ("--show N", "runs printed for each book in this report (12)"),
                  ("--out FILE", "where to write this report"),
                  ("--tsv FILE, --map FILE", "where to write the table as a plain file and as a database"),
                  ("--lxx FILE, --db FILE", "the Hebrew text to read and the word table to rebuild")],
        built_from=["lxx.db (TAHOT, the Hebrew text)", f"word families from {family_source}"])
    out = top.lines(path) + [
        f"{len(rows)} rows stored; {len(strong)} strong runs "
        f"(G2 {STRONG_G2} or more and lift {STRONG_LIFT:.0f} or more); "
        f"{sum(1 for r in strong if not r['name_kind'])} of them not names"]
    by_book = defaultdict(list)
    for r in rows:
        by_book[r["book"]].append(r)
    for code, name in wre.BOOKS:
        if code not in by_book:
            continue
        mine = [r for r in by_book[code] if r["strong"] and not r["name_kind"]]
        out.append(f"\n{'=' * 100}\n{name.upper()}  ({sizes[code]} content words; "
                   f"{len(mine)} strong runs that are not names)\n{'=' * 100}")
        out.append(f"{'#':>3}  {'family':<32} {'uses':>4} {'expect':>6} {'lift':>6} {'G2':>7} "
                   f"{'bunch':>5} {'of OT':>5}  {'core':<17} peak")
        for i, r in enumerate(mine[:show], 1):
            label = f"{r['word']} {r['hebrew']} ({r['english']})"[:32]
            bunch = "    -" if r["bunching"] is None else f"{r['bunching']:+.2f}"
            core = f"{r['core_from']}-{r['core_to']} {r['core_share'] * 100:.0f}%"
            out.append(f"{i:>3}  {label:<32} {r['uses']:>4} {r['expected']:>6.1f} {r['lift']:>6.1f} "
                       f"{r['g2']:>7.1f} {bunch:>5} {r['share_of_ot'] * 100:>4.0f}%  {core:<17} "
                       f"ch {r['peak_chapter']} ({r['peak_uses']})")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lxx", default=os.path.join(PROJECT, "lxx.db"), help="lxx.db with the TAHOT text")
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="word table to (re)build")
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="database for the runs table")
    ap.add_argument("--tsv", default=os.path.join(HERE, "runs.tsv"), help="the runs as a plain file")
    ap.add_argument("--out", default=head.report_file("runs", subfolder="word_map", make=False),
                    help="report file (reports/word_map/runs_report.txt in the program folder)")
    ap.add_argument("--books", nargs="+", default=[c for c, _ in wre.BOOKS], help="TAHOT book codes")
    ap.add_argument("--show", type=int, default=12, help="runs printed for each book in the report")
    args = ap.parse_args()

    print("building the word table ...")
    db, n_words = wre.build_word_table(args.lxx, args.db)
    lex = wre.Lexicon(db)
    # every content word, names included (names are marked, not dropped)
    words = wre.load_content(db, keep_names=True)
    n_ot = len(words)
    ot_count = Counter(w[4] for w in words)
    is_name = {w[4]: w[5] for w in words if w[5]}
    # the length of each book in ALL its words, for the core stretch
    book_length = dict(db.execute("select book, max(word_no) - min(word_no) + 1 from words group by book"))

    order = {code: i for i, (code, _) in enumerate(wre.BOOKS, 1)}
    rows, sizes = [], {}
    for code in args.books:
        if code not in order:
            print(f"unknown book code {code}")
            continue
        found, sizes[code] = scan_book(code, order[code], words, ot_count, n_ot,
                                       book_length[code], is_name, lex)
        rows.extend(found)
    rows.sort(key=lambda r: (r["book_no"], -r["g2"]))

    write_table(args.map, rows)
    write_tsv(args.tsv, rows)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)   # reports/word_map may not exist yet
    write_report(args.out, rows, sizes, args.show, wre.FAMILY_SOURCE)

    strong = [r for r in rows if r["strong"]]
    print(f"{n_words} Hebrew words; {n_ot} content words; {len(sizes)} books scanned")
    print(f"rows stored: {len(rows)}   strong runs: {len(strong)}   "
          f"strong and not names: {sum(1 for r in strong if not r['name_kind'])}")
    print(f"table 'runs' written to {args.map}")
    print(f"report written to {args.out}")


if __name__ == "__main__":
    main()
