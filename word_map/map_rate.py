#!/usr/bin/env python3
"""
map_rate.py  -  give every part of the word map a level from 1 to 5.

The map is wide: thousands of runs, intersections and echoes.  A level
lets it be seen a layer at a time: level 5 alone shows only the key
parts, level 3 and up a fuller picture, level 1 everything.

Each part gets THREE figures, stored in three new columns:

    computed   the level the program works out from the counts
    mark       your own mark from map_marks.tsv, when you have given one
    level      the one that is used: your mark if there is one, else computed

Your mark always wins.  The counts can find that redeem stands close to
death, but they cannot know it matters; a mark of 5 says so, and from
then on the pair shows at every level.

HOW THE COMPUTED LEVEL IS WORKED OUT
  run            Ranked WITHIN ITS OWN BOOK by G2 (how surprising the
                 count is), the same order the reports use.  So every
                 book has its key runs, and a short book such as Ruth is
                 not outweighed by Kings.  Names are ranked among names,
                 so Naomi does not crowd out redeem.  Only strong runs
                 are rated.
  intersection   Ranked within its own book by the average of where it
                 stands on three measures: G2 in the book, G2 across the
                 Old Testament, and the number of verses where the two
                 meet.
  For both, within a book:
      level 5   the top 5 in 100, and always at least the top two
      level 4   the top 15 in 100
      level 3   the top 35 in 100
      level 2   the top 65 in 100
      level 1   the rest

  echo           By rule, from its length and how few verses hold it:
                   6 words or more   5 (4 when in more than 3 verses)
                   5 words           4
                   4 words           4 when in only 2 verses, else 3
                   3 words           3 when in 3 verses or fewer, else 2
                   2 words           2 when in 3 verses or fewer, else 1
                   a rare word       3 in 2 verses, 2 in 3, else 1
                 Long parallels (Kings and Chronicles) give many
                 six-word echoes, so level 5 is crowded there.
  echo link      Ranked across the Old Testament by its weight (the words
                 two verses share, each counted more the rarer its echo):
                 level 5 the top 1 in 100, 4 the top 5, 3 the top 20,
                 2 the top half.
  verse          A CROSSROADS score, ranked within its own book like the
                 runs: the levels of the pairs that meet in the verse and
                 are an intersection of ANOTHER book, added up, plus twice
                 the level of each echo link to a verse of another book.
                 What a book says to itself is left out, so the score
                 measures how much of the rest of the Old Testament
                 passes through the verse.  It is worked out last, so a
                 pair or link you have marked lifts its verses.

It reads and changes only word_map.db.  map_build.py runs it after
joining the map, so there is seldom a need to run it alone; do so after
changing map_marks.tsv, since it takes two seconds and a build twenty:

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python map_rate.py
"""

import argparse
import os
import sqlite3
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

# share of the parts at or above each level: across the Old Testament, and within one book
LEVEL_SHARES = ((5, 0.01), (4, 0.05), (3, 0.20), (2, 0.50))
BOOK_SHARES = ((5, 0.05), (4, 0.15), (3, 0.35), (2, 0.65))
BOOK_TOP = 2          # at least this many parts of a book reach level 5


def standings(values):
    """Where each value stands among the others: 1.0 for the highest, toward 0 for the lowest.

    Equal values get the same standing (the middle of the places they share).
    """
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    n = len(values)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        place = ((i + j) / 2 + 1) / n            # the middle place of the tied group
        for k in range(i, j + 1):
            result[order[k]] = place
        i = j + 1
    return result


def levels(scores, shares=LEVEL_SHARES, top=1):
    """Levels 1 to 5 for a list of scores: the best 'top' are 5, the rest by the shares."""
    n = len(scores)
    order = sorted(range(n), key=lambda i: -scores[i])     # best first
    result = [1] * n
    for place, i in enumerate(order):
        if place < top:
            result[i] = 5
            continue
        share = (place + 1) / n
        for level, limit in shares:
            if share <= limit:
                result[i] = level
                break
    return result


def levels_by_book(rows, book_at, score_of):
    """Levels for rows ranked within their own book.  Returns {rowid: level}."""
    groups = defaultdict(list)
    for r in rows:
        groups[r[book_at]].append(r)
    result = {}
    for group in groups.values():
        given = levels([score_of(group, k) for k in range(len(group))], BOOK_SHARES, BOOK_TOP)
        for r, level in zip(group, given):
            result[r[0]] = level
    return result


def echo_level(kind, n, verses):
    """The level of an echo, by rule (see the top of this file)."""
    if kind == "word":
        return 3 if verses == 2 else 2 if verses == 3 else 1
    if n >= 6:
        return 5 if verses <= 3 else 4
    if n == 5:
        return 4
    if n == 4:
        return 4 if verses == 2 else 3
    if n == 3:
        return 3 if verses <= 3 else 2
    return 2 if verses <= 3 else 1


def read_marks(path):
    """The hand-kept marks: {kind: {(first, second): mark}}."""
    marks = defaultdict(dict)
    if not os.path.exists(path):
        return marks
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            cells = [c.strip() for c in line.split("\t")]
            if len(cells) < 4 or cells[0] not in ("run", "pair", "link", "verse") \
                    or not cells[3].isdigit() or not 0 <= int(cells[3]) <= 5:
                print(f"map_marks.tsv line {line_no}: not understood, passed over")
                continue
            marks[cells[0]][(cells[1], cells[2])] = int(cells[3])
    return marks


def verse_key(text):
    """'Hos 13:14' -> ('Hos', 13, 14)"""
    book, cv = text.split()
    ch, vs = cv.split(":")
    return book, int(ch), int(vs)


def add_columns(db, table):
    """Make sure the table has the three rating columns (a fresh build has none)."""
    have = {r[1] for r in db.execute(f"pragma table_info({table})")}
    for column in ("computed", "mark", "level"):
        if column not in have:
            db.execute(f"alter table {table} add column {column} integer")


def store(db, table, ids, computed, marked):
    """Write computed, mark and level for the rows with these rowids."""
    rows = []
    for rowid, c in zip(ids, computed):
        m = marked.get(rowid)
        rows.append((c, m, c if m is None else m, rowid))
    db.executemany(f"update {table} set computed = ?, mark = ?, level = ? where rowid = ?", rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="the map database")
    ap.add_argument("--marks", default=os.path.join(HERE, "map_marks.tsv"), help="your own marks")
    args = ap.parse_args()
    if not os.path.exists(args.map):
        sys.exit("word_map.db is missing: run map_build.py first")

    db = sqlite3.connect(args.map)
    marks = read_marks(args.marks)
    family = dict(db.execute("select root, family from members"))
    used = Counter()                         # marks that found their part, by kind
    for table in ("runs", "intersections", "echoes", "echo_links", "verse_map"):
        add_columns(db, table)

    # ---- runs ---------------------------------------------------------------
    db.execute("update runs set computed = 0, mark = null, level = 0")   # not strong: no level
    run_marks = {(book, family.get(number.upper())): m for (book, number), m in marks["run"].items()}
    for names in (0, 1):                     # words that are not names, then names
        test = "name_kind != ''" if names else "name_kind = ''"
        rows = db.execute(f"select rowid, book, family, g2, lift, share_of_ot from runs "
                          f"where strong = 1 and {test}").fetchall()
        if not rows:
            continue
        # within each book, by G2
        given = levels_by_book(rows, 1, lambda group, k: group[k][3])
        marked = {r[0]: run_marks[(r[1], r[2])] for r in rows if (r[1], r[2]) in run_marks}
        used["run"] += len(marked)
        store(db, "runs", [r[0] for r in rows], [given[r[0]] for r in rows], marked)

    # ---- intersections ------------------------------------------------------
    rows = db.execute("select rowid, family_a, family_b, g2, ot_g2, verses, book "
                      "from intersections").fetchall()

    def meeting_score(group, k, cache={}):
        """Average standing of row k of a book's rows on the three measures."""
        key = id(group)
        if key not in cache:
            cache[key] = [standings([r[i] for r in group]) for i in (3, 4, 5)]
        return round(sum(p[k] for p in cache[key]) / 3, 6)
    given = levels_by_book(rows, 6, meeting_score)
    pair_marks = {}
    for (a, b), m in marks["pair"].items():
        pair_marks[frozenset((family.get(a.upper()), family.get(b.upper())))] = m
    marked = {r[0]: pair_marks[frozenset((r[1], r[2]))] for r in rows
              if frozenset((r[1], r[2])) in pair_marks}
    used["pair"] += len({frozenset((r[1], r[2])) for r in rows if r[0] in marked})
    store(db, "intersections", [r[0] for r in rows], [given[r[0]] for r in rows], marked)

    # ---- echoes -------------------------------------------------------------
    rows = db.execute("select rowid, kind, n, verses from echoes").fetchall()
    store(db, "echoes", [r[0] for r in rows], [echo_level(r[1], r[2], r[3]) for r in rows], {})

    # ---- echo links ---------------------------------------------------------
    rows = db.execute("select rowid, book_a, chapter_a, verse_a, book_b, chapter_b, verse_b, weight "
                      "from echo_links").fetchall()
    link_marks = {}
    for (a, b), m in marks["link"].items():
        link_marks[frozenset((verse_key(a), verse_key(b)))] = m
    marked = {r[0]: link_marks[frozenset((r[1:4], r[4:7]))] for r in rows
              if frozenset((r[1:4], r[4:7])) in link_marks}
    used["link"] += len(marked)
    store(db, "echo_links", [r[0] for r in rows], levels([r[7] for r in rows]), marked)

    # ---- verses: the crossroads ----------------------------------------------
    # the level each pair has in each book where it is an intersection
    homes = defaultdict(list)                # pair_id -> [(book, level)]
    for pair, book, level in db.execute("select pair_id, book, level from intersections"):
        homes[pair].append((book, level))
    score = Counter()
    for book, ch, vs, pair in db.execute("select distinct book, chapter, verse, pair_id from meetings"):
        # only a pair that belongs to ANOTHER book counts: what the book says to itself is left out
        elsewhere = [level for home, level in homes[pair] if home != book]
        if elsewhere:
            score[(book, ch, vs)] += max(elsewhere)
    # each verse of another book joined to this one by an echo counts twice its link's level
    for a, ca, va, b, cb, vb, level in db.execute(
            "select book_a, chapter_a, verse_a, book_b, chapter_b, verse_b, level from echo_links"):
        score[(a, ca, va)] += 2 * level
        score[(b, cb, vb)] += 2 * level
    rows = db.execute("select rowid, book, chapter, verse from verse_map").fetchall()
    verse_marks = {verse_key(a): m for (a, _), m in marks["verse"].items()}
    marked = {r[0]: verse_marks[r[1:4]] for r in rows if r[1:4] in verse_marks}
    used["verse"] += len(marked)
    have = {r[1] for r in db.execute("pragma table_info(verse_map)")}
    if "crossroads" not in have:
        db.execute("alter table verse_map add column crossroads integer")
    db.executemany("update verse_map set crossroads = ? where rowid = ?",
                   [(score[r[1:4]], r[0]) for r in rows])
    given = levels_by_book(rows, 1, lambda group, k: score[group[k][1:4]])
    store(db, "verse_map", [r[0] for r in rows], [given[r[0]] for r in rows], marked)

    db.executescript("""
        create index if not exists runs_level on runs(level);
        create index if not exists intersections_level on intersections(level);
        create index if not exists verse_map_level on verse_map(level);
    """)
    db.commit()

    # ---- say what was done --------------------------------------------------
    print("levels given (5 = key ... 1 = slight; your marks counted in):")
    for table, where, label in (("runs", "strong = 1", "runs"), ("intersections", "1", "intersections"),
                                ("echoes", "1", "echoes"), ("echo_links", "1", "echo links"),
                                ("verse_map", "1", "verses")):
        counts = dict(db.execute(f"select level, count(*) from {table} where {where} group by level"))
        print(f"  {label:<14}" + "".join(f"  {level}: {counts.get(level, 0):>6}" for level in (5, 4, 3, 2, 1))
              + (f"  hidden: {counts[0]}" if counts.get(0) else ""))
    given = sum(len(v) for v in marks.values())
    found = sum(used.values())
    print(f"your marks: {given} in map_marks.tsv, {found} found their place in the map")
    if found < given:
        print("  (a mark that found no place names a run, pair, link or verse the map does not hold)")
    db.close()


if __name__ == "__main__":
    main()
