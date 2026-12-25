#!/usr/bin/env python3
"""
echoes_scan.py  -  find the echoes of the Hebrew Old Testament.

An ECHO is a rare thing said in one book and said again in another:
"they shall beat their swords into plowshares" in Isaiah 2:4, Micah 4:3
and, turned round, in Joel 3:10.

The atlas already has an echoes table, but it is built on the English
of the King James in English word order.  This script builds the echoes
again on the Hebrew: on WORD FAMILIES (so redeemer echoes redeem) and
in HEBREW WORD ORDER.  It keeps the atlas's rule for what an echo is:
found in two or more books, and in no more than 6 verses of the whole
Old Testament.  More than 6 and it is a formula, not an echo.

Two kinds are stored:

  phrase   2 to 6 content words in a row, by family, in one verse.
           Function words between them are passed over, but two
           neighbours may stand no more than MAX_GAP (3) Hebrew words
           apart.  At least two of the words must not be names.
  word     one family, not a name, used in only 2 to 6 verses, in two
           or more books.  A word used twice is a strong echo.

It reads words.db (written by runs_scan.py) and adds to
word_map.db:

    table echoes        one row for each echo
    table echo_places   every verse where each echo stands
    table echo_links    one row for each pair of verses, in different
                        books, joined by one or more echoes: the lines
                        of the network
    echoes.tsv, echo_links.tsv   the same as plain files
    echoes_report.txt   the verse pairs joined most strongly, by book

Nothing else is changed.  Run runs_scan.py first, whenever the families
have changed.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python echoes_scan.py

    ../venv/bin/python echoes_scan.py --verse Jol 3:10     every echo of one verse

HOW A PHRASE IS KEPT
  1. Every run of 2 to 6 content words in a verse is counted, with the
     verses and books it stands in.
  2. It is kept when it stands in 2 to 6 verses and in 2 or more books.
  3. A phrase of two words must also pass a test against chance, since
     two common words can fall side by side by accident:
       chance = (uses of one) x (uses of the other) / (content words)
     and it is kept only when it is found PAIR_LIFT (5) times as often.
     Three words or more in a row need no test: chance is next to nothing.
  4. A short phrase is dropped when a longer kept phrase holds it and
     stands in exactly the same verses, so "swords into plowshares" is
     listed once, not again as each of its halves.

COLUMNS OF THE echoes TABLE
  echo_id      number of the echo; the other tables use it
  kind         phrase or word
  n            how many words
  families     the family numbers, in Hebrew order
  words, english   the same, as they are read
  verses, books    how many verses and books it stands in
  chance, lift     for a phrase of two words (see above)
  refs         the verses

COLUMNS OF THE echo_places TABLE
  echo_id, book, book_no, chapter, verse
  first_word, last_word   running word numbers (word_no in words.db)

COLUMNS OF THE echo_links TABLE  (verse A always stands earlier in the Bible)
  book_a, chapter_a, verse_a, book_b, chapter_b, verse_b
  echoes       how many echoes join the two verses
  longest      the longest of them, in words
  shared       how many different families the two verses share in those echoes
  weight       shared words, each counted more the rarer its echo:
               the sum over the echoes of n x (7 - verses) / 5,
               so a phrase found in only 2 verses counts in full and one
               found in 6 counts a fifth
  echo_ids     the echoes, for tracing
  english      the longest echo, as it is read
"""

import argparse
import csv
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

LENGTHS = (2, 3, 4, 5, 6)   # words in a phrase
MAX_GAP = 3                 # neighbours in a phrase stand no more than this many words apart
MAX_VERSES = 6              # more verses than this and it is a formula, not an echo
MIN_BOOKS = 2               # an echo is between books
PAIR_LIFT = 5.0             # a two-word phrase must beat chance by this much


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="word table (from runs_scan.py)")
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="database to add the tables to")
    ap.add_argument("--out", default=head.report_file("echoes", subfolder="word_map", make=False),
                    help="report file (reports/word_map/echoes_report.txt)")
    ap.add_argument("--show", type=int, default=12, help="verse pairs printed for each book")
    ap.add_argument("--verse", nargs=2, metavar=("BOOK", "CH:VS"),
                    help="print every echo of one verse, e.g. --verse Jol 3:10")
    args = ap.parse_args()

    if not os.path.exists(args.db):
        sys.exit("words.db is missing: run runs_scan.py first")

    # ---- read the word table -----------------------------------------------
    db = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    lex = wre.Lexicon(db)
    # every content word in Hebrew order, names included (they may stand in a phrase)
    words = wre.load_content(db, keep_names=True)
    db.close()
    n_content = len(words)
    order = {code: i for i, (code, _) in enumerate(wre.BOOKS, 1)}
    uses = Counter(w[4] for w in words)
    is_name = {w[4] for w in words if w[5]}

    def read(family):
        """(pronunciation, English) of the family's most-used member."""
        head = lex.members[family].most_common(1)[0][0]
        return lex.translit(head) or head, lex.gloss.get(head, "")

    # the content words of each verse, in order
    by_verse = defaultdict(list)
    for word_no, book, ch, vs, family, _ in words:
        by_verse[(order[book], book, ch, vs)].append((word_no, family))

    # ---- 1. count every phrase ----------------------------------------------
    where = defaultdict(dict)        # phrase -> {verse: (first word_no, last word_no)}
    word_verses = defaultdict(set)   # family -> {verse}, for the rare words
    for verse, row in by_verse.items():
        for word_no, family in row:
            word_verses[family].add(verse)
        for n in LENGTHS:
            for i in range(len(row) - n + 1):
                part = row[i:i + n]
                # neighbours must stand close: no long stretch skipped
                if any(b[0] - a[0] > MAX_GAP for a, b in zip(part, part[1:])):
                    continue
                phrase = tuple(f for _, f in part)
                # substance: at least two words that are not names
                if sum(1 for f in phrase if f not in is_name) < 2:
                    continue
                # keep the first place in the verse
                where[phrase].setdefault(verse, (part[0][0], part[-1][0]))

    # ---- 2. keep the rare ones shared between books -------------------------
    kept = {}
    for phrase, places in where.items():
        if not (2 <= len(places) <= MAX_VERSES):
            continue
        if len({v[0] for v in places}) < MIN_BOOKS:
            continue
        chance = lift = None
        if len(phrase) == 2:
            # ---- 3. two words side by side: test against chance ---------------
            chance = uses[phrase[0]] * uses[phrase[1]] / n_content
            lift = len(places) / chance
            if lift < PAIR_LIFT:
                continue
        kept[phrase] = (places, chance, lift)
    del where

    # ---- 4. drop a short phrase held by a longer one in the same verses -------
    held = set()
    for phrase in sorted(kept, key=len, reverse=True):
        verses = set(kept[phrase][0])
        for part in (phrase[:-1], phrase[1:]):
            if part in kept and set(kept[part][0]) == verses:
                held.add(part)
    for phrase in held:
        del kept[phrase]

    # ---- the rare words -----------------------------------------------------
    rare = {}
    for family, verses in word_verses.items():
        if family in is_name or not (2 <= len(verses) <= MAX_VERSES):
            continue
        if len({v[0] for v in verses}) < MIN_BOOKS:
            continue
        rare[family] = verses
    first_place = {}                 # (family, verse) -> word_no of its first use there
    for word_no, book, ch, vs, family, _ in words:
        if family in rare:
            first_place.setdefault((family, (order[book], book, ch, vs)), word_no)

    # ---- 5. the rows --------------------------------------------------------
    def ref_of(verse):
        return wre.ref(verse[1], verse[2], verse[3])

    echo_rows, place_rows = [], []
    members = {}                     # echo_id -> (n, verses, families) for the links
    in_verse = defaultdict(list)     # verse -> [echo_id]
    echo_id = 0
    # longest first, then the rarest, then by where they first stand
    for phrase in sorted(kept, key=lambda p: (-len(p), len(kept[p][0]), min(kept[p][0]))):
        places, chance, lift = kept[phrase]
        echo_id += 1
        verses = sorted(places)
        names = [read(f) for f in phrase]
        echo_rows.append((echo_id, "phrase", len(phrase), " ".join(phrase),
                          " ".join(n[0] for n in names), " / ".join(n[1] for n in names),
                          len(verses), len({v[0] for v in verses}),
                          None if chance is None else round(chance, 3),
                          None if lift is None else round(lift, 1),
                          "; ".join(ref_of(v) for v in verses)))
        for v in verses:
            place_rows.append((echo_id, v[1], v[0], v[2], v[3], places[v][0], places[v][1]))
            in_verse[v].append(echo_id)
        members[echo_id] = (len(phrase), len(verses), set(phrase))
    n_phrases = echo_id
    for family in sorted(rare, key=lambda f: (len(rare[f]), min(rare[f]))):
        echo_id += 1
        verses = sorted(rare[family])
        word, english = read(family)
        echo_rows.append((echo_id, "word", 1, family, word, english, len(verses),
                          len({v[0] for v in verses}), None, None,
                          "; ".join(ref_of(v) for v in verses)))
        for v in verses:
            no = first_place[(family, v)]
            place_rows.append((echo_id, v[1], v[0], v[2], v[3], no, no))
            in_verse[v].append(echo_id)
        members[echo_id] = (1, len(verses), {family})

    # ---- 6. the links: pairs of verses in different books ---------------------
    verses_of = defaultdict(list)
    for v, ids in in_verse.items():
        for e in ids:
            verses_of[e].append(v)
    joined = defaultdict(list)       # (verse a, verse b) -> [echo_id]
    for e, verses in verses_of.items():
        verses.sort()
        for i, a in enumerate(verses):
            for b in verses[i + 1:]:
                if a[0] != b[0]:     # different books only
                    joined[(a, b)].append(e)
    english_of = {r[0]: r[5] for r in echo_rows}
    link_rows = []
    for (a, b), ids in joined.items():
        shared = set()
        weight = 0.0
        for e in ids:
            n, verses, families = members[e]
            new = families - shared  # a word is counted once however many echoes hold it
            weight += len(new) * (MAX_VERSES + 1 - verses) / (MAX_VERSES - 1)
            shared |= families
        longest = max(ids, key=lambda e: (members[e][0], -members[e][1]))
        link_rows.append((a[1], a[0], a[2], a[3], b[1], b[0], b[2], b[3], len(ids),
                          members[longest][0], len(shared), round(weight, 2),
                          " ".join(str(e) for e in sorted(ids)), english_of[longest]))
    link_rows.sort(key=lambda r: -r[11])

    # ---- 7. one verse asked for: print and stop --------------------------------
    if args.verse:
        book, cv = args.verse
        ch, vs = (int(x) for x in cv.split(":"))
        ids = in_verse.get((order.get(book, 0), book, ch, vs), [])
        print(f"{wre.ref(book, ch, vs)}: {len(ids)} echoes")
        for r in echo_rows:
            if r[0] in ids:
                print(f"  {r[1]:<6} {r[4]}  ({r[5]})\n         {r[10]}")
        return

    # ---- 8. write the tables --------------------------------------------------
    mapdb = sqlite3.connect(args.map)
    mapdb.executescript("""
        drop table if exists echoes;
        drop table if exists echo_places;
        drop table if exists echo_links;
        create table echoes (echo_id integer, kind text, n integer, families text, words text,
            english text, verses integer, books integer, chance real, lift real, refs text);
        create table echo_places (echo_id integer, book text, book_no integer, chapter integer,
            verse integer, first_word integer, last_word integer);
        create table echo_links (book_a text, book_no_a integer, chapter_a integer, verse_a integer,
            book_b text, book_no_b integer, chapter_b integer, verse_b integer,
            echoes integer, longest integer, shared integer, weight real, echo_ids text, english text);
    """)
    mapdb.executemany("insert into echoes values (?,?,?,?,?,?,?,?,?,?,?)", echo_rows)
    mapdb.executemany("insert into echo_places values (?,?,?,?,?,?,?)", place_rows)
    mapdb.executemany("insert into echo_links values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", link_rows)
    mapdb.executescript("""
        create index echo_places_verse on echo_places(book_no, chapter, verse);
        create index echo_places_echo on echo_places(echo_id);
        create index echo_links_a on echo_links(book_no_a, chapter_a, verse_a);
        create index echo_links_b on echo_links(book_no_b, chapter_b, verse_b);
    """)
    mapdb.commit()
    mapdb.close()

    def tsv(name, heading, rows):
        with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="") as f:
            out = csv.writer(f, delimiter="\t")
            out.writerow(heading)
            out.writerows([["" if c is None else c for c in r] for r in rows])
    tsv("echoes.tsv", ["echo_id", "kind", "n", "families", "words", "english", "verses", "books",
                       "chance", "lift", "refs"], echo_rows)
    tsv("echo_links.tsv", ["book_a", "book_no_a", "chapter_a", "verse_a", "book_b", "book_no_b",
                           "chapter_b", "verse_b", "echoes", "longest", "shared", "weight",
                           "echo_ids", "english"], link_rows)

    # ---- 9. the report --------------------------------------------------------
    by_len = Counter(r[2] for r in echo_rows)
    top = head.ReportHead(
        title="The echoes of the Hebrew Old Testament",
        script=__file__,
        holds=["For each book, the verses joined most strongly to a verse of another book by an "
               "echo: a rare phrase or a rare word that both verses hold.  Each line gives the "
               "verse, the verse it echoes, how many words the two share, and the wording of the "
               "longest echo between them, word by word in Hebrew order.",
               "A long parallel (Kings with Chronicles) would fill a book's list, so no more than "
               "three links to any one other book are printed.  Every echo is in echoes.tsv, every "
               "link in echo_links.tsv, and both in word_map.db (tables echoes, echo_places, echo_links).",
               "A phrase must keep its word order to be found.  An echo turned round (Joel 3:10 "
               "against Isaiah 2:4) is joined only through a rare word the two share."],
        terms=["family", "echo", "phrase", "rare word", "echo link", "shared"],
        more_terms=[("echoes", "How many echoes join the two verses."),
                    ("longest", "The number of words in the longest of them.")],
        examples=[("echoes_scan.py", "the whole Old Testament"),
                  ("echoes_scan.py --verse Jol 3:10", "print every echo of one verse (writes no file)"),
                  ("echoes_scan.py --show 20", "20 links a book in this report")],
        switches=[("--verse BOOK CH:VS", "print every echo of one verse and stop"),
                  ("--show N", "links printed for each book (12)"),
                  ("--out FILE", "where to write this report"),
                  ("--db FILE, --map FILE", "the word table and the map database (run runs_scan.py first)")],
        built_from=["words.db (the word table) from runs_scan.py"])
    out = top.lines(args.out) + [
        f"an echo: in {MIN_BOOKS} or more books and in no more than {MAX_VERSES} verses",
        f"{n_phrases} phrases (" + ", ".join(f"{by_len[n]} of {n} words" for n in LENGTHS) + ")",
        f"{len(rare)} rare words;  {len(link_rows)} pairs of verses joined across books"]
    per_book = defaultdict(list)
    for r in link_rows:              # already strongest first
        per_book[r[0]].append((r, 0))
        per_book[r[4]].append((r, 4))
    for code, name in wre.BOOKS:
        if code not in per_book:
            continue
        out.append(f"\n{'=' * 100}\n{name.upper()}  ({len(per_book[code])} links to other books)\n{'=' * 100}")
        seen_other = Counter()
        shown = 0
        for r, side in per_book[code]:
            mine, other = (r[0:4], r[4:8]) if side == 0 else (r[4:8], r[0:4])
            # a long parallel (Kings and Chronicles) would fill the list: three a book at most
            if seen_other[other[0]] >= 3:
                continue
            seen_other[other[0]] += 1
            out.append(f"  {mine[2]}:{mine[3]:<4} = {wre.ref(other[0], other[2], other[3]):<22} "
                       f"shared {r[10]:>2}, {r[8]} echoes, longest {r[9]}:  {r[13][:90]}")
            shown += 1
            if shown >= args.show:
                break
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)   # reports/word_map may not exist yet
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"phrases: {n_phrases}   rare words: {len(rare)}   echoes in all: {len(echo_rows)}")
    print(f"places: {len(place_rows)}   pairs of verses joined across books: {len(link_rows)}")
    print(f"tables 'echoes', 'echo_places' and 'echo_links' written to {args.map}")
    print(f"report written to {args.out}")


if __name__ == "__main__":
    main()
