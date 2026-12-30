#!/usr/bin/env python3
"""
map_build.py  -  build the whole word map with one command.

The map has three parts, each found by its own script:

    runs_scan.py           the RUNS: a family one book uses far more than usual
    intersections_scan.py  the INTERSECTIONS: a run standing close to another word
    echoes_scan.py         the ECHOES: a rare phrase or word shared between books

This script runs the three in order and then joins their results, so
that word_map.db holds the whole map and can be read WITHOUT any other
file.  It adds four tables:

    members     every Strong's number and the family it belongs to, so a
                question can start from any word
    map_words   the Hebrew words that have a place in the map, and only
                those: each with its verse, its spelling and which part
                of the map it belongs to.  This is the trace from every
                figure back to the text.
    verse_map   one row for each verse that has a place in the map: how
                many runs pass through it, how many intersections meet
                in it and how many echoes it holds
    about       when the map was built and how big each part is

It then runs map_rate.py, which gives every part of the map a level from
1 to 5 and lays your own marks (map_marks.tsv) over them.

It ends by running map_check.py, which tests the new map against the
known cases in map_checks.tsv and lists any that no longer hold.

Nothing outside the word_map folder is changed.  lxx.db is only read.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python map_build.py

    ../venv/bin/python map_build.py --join-only    skip the three scans, join only

To ask the map a question, use map_lookup.py.

COLUMNS OF THE members TABLE
  root, family     a Strong's number (or extended number) and its family head
  word, hebrew, english   how the root is read
  ot_uses          times the root is used in the Old Testament
  name_kind        person, place, people or title when it is a name

COLUMNS OF THE map_words TABLE
  word_no          running number of the Hebrew word in the Old Testament
  book, book_no, chapter, verse, in_verse   where it stands
  root, family, lemma, surface, gloss       what it is
  in_run           1 when its family is a strong run of this book
  in_meeting       1 when it is one side of a stored meeting of two families
  in_echo          1 when it stands in an echo

COLUMNS OF THE verse_map TABLE
  book, book_no, chapter, verse
  runs             different strong runs of the book with a word in the verse
  meetings         stored meetings that stand in the verse
  echoes           echoes the verse holds
  links            verses of other books joined to it by an echo
  map_words        words of the verse that have a place in the map
"""

import argparse
import datetime
import os
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict

import word_repeat_experiment as wre
# the Word Atlas report standard (in the main folder, which the line above put on the path)
import atlas_report_head as head

HERE = os.path.dirname(os.path.abspath(__file__))

# the three scans, in the order they must run
SCANS = ["runs_scan.py", "intersections_scan.py", "echoes_scan.py"]


def run_scans():
    """Run the three scans one after another, stopping if one fails."""
    for script in SCANS:
        print(f"--- {script}")
        done = subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=HERE)
        if done.returncode != 0:
            sys.exit(f"{script} stopped with an error; the map was not joined")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="the word table")
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="the map database")
    ap.add_argument("--join-only", action="store_true", help="do not run the three scans first")
    args = ap.parse_args()

    if not args.join_only:
        run_scans()
    if not (os.path.exists(args.db) and os.path.exists(args.map)):
        sys.exit("words.db or word_map.db is missing: run without --join-only")

    print("--- joining the map")
    order = {code: i for i, (code, _) in enumerate(wre.BOOKS, 1)}
    src = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    lex = wre.Lexicon(src)
    mapdb = sqlite3.connect(args.map)
    have = {r[0] for r in mapdb.execute("select name from sqlite_master where type = 'table'")}
    for needed in ("runs", "intersections", "meetings", "echoes", "echo_places", "echo_links"):
        if needed not in have:
            sys.exit(f"table {needed} is missing from word_map.db: run without --join-only")

    # ---- members: every root and its family ---------------------------------
    member_rows = []
    for root, family, name_kind, n in src.execute(
            "select root, family, max(name_kind), count(*) from words where is_stop = 0 group by root"):
        member_rows.append((root, family, lex.translit(root), lex.lemma.get(root, ""),
                            lex.gloss.get(root, ""), n, name_kind or ""))

    # ---- which words have a place in the map --------------------------------
    # 1. words of a strong run, inside the book where it is a run
    run_of = defaultdict(set)                 # book -> families that are strong runs there
    for book, family in mapdb.execute("select book, family from runs where strong = 1"):
        run_of[book].add(family)
    # 2. words that are one side of a stored meeting
    meeting_words = set()
    for a, b in mapdb.execute("select word_a, word_b from meetings"):
        meeting_words.add(a)
        meeting_words.add(b)
    # 3. words standing in an echo: between its first and last word, and of its families
    echo_families = {e: set(f.split()) for e, f in mapdb.execute("select echo_id, families from echoes")}
    echo_spans = defaultdict(list)            # (book, chapter, verse) -> [(first, last, families)]
    for e, book, ch, vs, first, last in mapdb.execute(
            "select echo_id, book, chapter, verse, first_word, last_word from echo_places"):
        echo_spans[(book, ch, vs)].append((first, last, echo_families[e]))

    word_rows = []
    verse_words = Counter()                   # verse -> words of the map in it
    verse_runs = defaultdict(set)             # verse -> strong runs with a word in it
    for (word_no, book, ch, vs, in_verse, root, family, lemma, surface, gloss) in src.execute(
            "select word_no, book, chapter, verse, in_verse, root, family, lemma, surface, gloss "
            "from words where is_stop = 0 order by word_no, in_verse"):
        in_run = 1 if family in run_of[book] else 0
        in_meeting = 1 if word_no in meeting_words else 0
        in_echo = 0
        for first, last, families in echo_spans.get((book, ch, vs), ()):
            if first <= word_no <= last and family in families:
                in_echo = 1
                break
        if not (in_run or in_meeting or in_echo):
            continue                          # no place in the map: left out
        word_rows.append((word_no, book, order[book], ch, vs, in_verse, root, family, lemma,
                          surface, gloss, in_run, in_meeting, in_echo))
        verse_words[(book, ch, vs)] += 1
        if in_run:
            verse_runs[(book, ch, vs)].add(family)
    total_content = src.execute("select count(*) from words where is_stop = 0").fetchone()[0]
    src.close()

    # ---- verse_map: what each verse holds -----------------------------------
    verse_meet = Counter()
    for book, ch, vs, n in mapdb.execute(
            "select book, chapter, verse, count(*) from meetings group by book, chapter, verse"):
        verse_meet[(book, ch, vs)] = n
    verse_echo = Counter()
    for book, ch, vs, n in mapdb.execute(
            "select book, chapter, verse, count(*) from echo_places group by book, chapter, verse"):
        verse_echo[(book, ch, vs)] = n
    verse_link = Counter()
    for a, ca, va, b, cb, vb in mapdb.execute(
            "select book_a, chapter_a, verse_a, book_b, chapter_b, verse_b from echo_links"):
        verse_link[(a, ca, va)] += 1
        verse_link[(b, cb, vb)] += 1
    verse_rows = []
    for key in set(verse_words) | set(verse_meet) | set(verse_echo):
        book, ch, vs = key
        verse_rows.append((book, order[book], ch, vs, len(verse_runs[key]), verse_meet[key],
                           verse_echo[key], verse_link[key], verse_words[key]))
    verse_rows.sort(key=lambda r: (r[1], r[2], r[3]))

    # ---- write --------------------------------------------------------------
    mapdb.executescript("""
        drop table if exists members;
        drop table if exists map_words;
        drop table if exists verse_map;
        drop table if exists about;
        create table members (root text, family text, word text, hebrew text, english text,
            ot_uses integer, name_kind text);
        create table map_words (word_no integer, book text, book_no integer, chapter integer,
            verse integer, in_verse integer, root text, family text, lemma text, surface text,
            gloss text, in_run integer, in_meeting integer, in_echo integer);
        create table verse_map (book text, book_no integer, chapter integer, verse integer,
            runs integer, meetings integer, echoes integer, links integer, map_words integer);
        create table about (item text, value text);
    """)
    mapdb.executemany("insert into members values (?,?,?,?,?,?,?)", member_rows)
    mapdb.executemany("insert into map_words values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", word_rows)
    mapdb.executemany("insert into verse_map values (?,?,?,?,?,?,?,?,?)", verse_rows)

    def count(sql):
        return mapdb.execute(sql).fetchone()[0]
    about = [
        ("built", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("word families from", "families.tsv (family_check.py)"
            if os.path.exists(os.path.join(HERE, "families.tsv")) else "lxx.db root_families"),
        ("families", len({r[1] for r in member_rows})),
        ("content words in the Old Testament", total_content),
        ("runs (rows)", count("select count(*) from runs")),
        ("strong runs", count("select count(*) from runs where strong = 1")),
        ("intersections", count("select count(*) from intersections")),
        ("different pairs", count("select count(distinct pair_id) from intersections")),
        ("meetings", count("select count(*) from meetings")),
        ("echoes", count("select count(*) from echoes")),
        ("echo links between verses", count("select count(*) from echo_links")),
        ("words with a place in the map", len(word_rows)),
        ("verses with a place in the map", len(verse_rows)),
    ]
    mapdb.executemany("insert into about values (?,?)", [(a, str(b)) for a, b in about])
    mapdb.executescript("""
        create index members_root on members(root);
        create index members_family on members(family);
        create index map_words_verse on map_words(book_no, chapter, verse);
        create index map_words_family on map_words(family);
        create index map_words_no on map_words(word_no);
        create index verse_map_verse on verse_map(book_no, chapter, verse);
        create index if not exists meetings_verse on meetings(book_no, chapter, verse);
    """)
    mapdb.commit()
    mapdb.close()

    share = 100 * len(word_rows) / total_content
    print(f"words with a place in the map: {len(word_rows)} of {total_content} content words ({share:.0f}%)")
    print(f"   in a run: {sum(r[11] for r in word_rows)}   in a meeting: {sum(r[12] for r in word_rows)}"
          f"   in an echo: {sum(r[13] for r in word_rows)}")
    print(f"verses with a place in the map: {len(verse_rows)}")
    print(f"the map is in {args.map}")

    # ---- the levels -----------------------------------------------------------------
    # map_rate.py gives every run, intersection, echo and verse a level from 1 to 5,
    # and lays your own marks (map_marks.tsv) over them
    if os.path.exists(os.path.join(HERE, "map_rate.py")):
        print("--- map_rate.py")
        subprocess.run([sys.executable, os.path.join(HERE, "map_rate.py"), "--map", args.map])

    # ---- last: the known cases --------------------------------------------------
    # map_check.py tests the map against the hand-kept list map_checks.tsv,
    # so every rebuild ends by saying whether anything known was lost
    if os.path.exists(os.path.join(HERE, "map_check.py")):
        print("--- map_check.py (only the cases that fail are listed)")
        subprocess.run([sys.executable, os.path.join(HERE, "map_check.py"), "--quiet", "--map", args.map])

    # ---- and the reports against the report standard ---------------------------------
    folder = os.path.join(head.REPORTS_DIR, "word_map")      # where every word map report is written
    reports = sorted(n for n in os.listdir(folder) if n.endswith((".txt", ".csv"))) if os.path.isdir(folder) else []
    lacking = {n: head.check(os.path.join(folder, n)) for n in reports}
    lacking = {n: p for n, p in lacking.items() if p}
    print(f"--- report standard: {len(reports) - len(lacking)} of {len(reports)} report files conform")
    for name, problems in lacking.items():
        print(f"    {name}: " + "; ".join(problems))


if __name__ == "__main__":
    main()
