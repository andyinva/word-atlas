#!/usr/bin/env python3
"""
window_compare.py  -  the pairs search by different meanings of "close".

The word map finds its intersections (redeem with death in Ruth) with a
sliding window of 10 Hebrew words: each content word looks forward up to
10 words for a partner, across verse and chapter breaks.  This script asks
how much the list of pairs depends on that choice.  It runs the same
search, on the same word table and the same corrected families, in two
ways:

  WORD WINDOWS   the map's own count: meetings of two families within
                 3, 5, 10, 15 or 20 Hebrew words (function words counted
                 in the distance, as in the map).
  SAME UNIT      no window in words: two families count as together when
                 they share a unit, and each unit counts once however
                 often they stand in it.  Three units: the verse, the
                 chapter, and a stretch of 10 verses moving one verse at a
                 time inside a book (the constellations' unit).  The
                 stretches overlap, so one passage is counted in up to 10
                 of them: their G2 is worked on the counts divided by 10,
                 or it would be about ten times too large.

Every method uses the map's rules, so only the meaning of "close" changes:
one side of a pair is a strong run of the book (the runs table), the other
any family; names are left out; a pair must recur (3 meetings in 2 verses
for a word window; 3 units, and for the 10-verse stretch 2 separate
places, for a unit); and it is kept when it is surprising inside the book
OR across the Old Testament (G2 10.8 or more), as the map keeps it.

For a word window the chance figure is the map's:
(uses of one) x (uses of the other) x 2 x window / (words in the book).
For a unit it is (units holding one) x (units holding the other) / units.

The run at 10 words must give back the map's stored intersections exactly;
the report says whether it does (the self-check).

As a side check it reads the stored constellation pairs (reports/results.db,
table word_sets, sets of two) for the books asked for, where there are any,
turns their Strong's numbers into the map's families, and says how many the
map's methods find.  The constellations count plain numbers, by the older
families, and only common roots, so they differ from the map for reasons
other than the window; the side check says how much.

It reads words.db and word_map.db (tables runs and intersections) and,
when it is there, ../reports/results.db; it changes none of them.  It
writes:

    window_compare.tsv     one row for each book and pair found by any
                           method, with every method's figures
    reports/word_map/window_compare_report.txt   the comparison, for reading

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python window_compare.py                       Ruth, Joel, Jonah, Hosea, Isaiah
    ../venv/bin/python window_compare.py --books Rut Mic       other books
    ../venv/bin/python window_compare.py --windows 5 10 30     other word windows
"""

import argparse
import csv
import os
import sqlite3
import sys
from collections import Counter, defaultdict

import word_repeat_experiment as wre        # the word table's readers, the book list
import atlas_report_head as head            # the standard head (main folder, put on the path by wre)

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(wre.PROJECT, "reports", "results.db")

# The map's rules, the same figures as intersections_scan.py
MIN_MEETINGS = 3        # a word-window pair must meet at least this often ...
MIN_VERSES = 2          # ... in at least this many verses
MIN_UNITS = 3           # a unit pair must share at least this many units ...
MIN_PLACES = 2          # ... and, for the moving stretch, stand in this many separate places
STRONG_G2 = 10.8        # G2 at which luck is under 1 in 1000
SPAN = 10               # verses in the moving stretch (the constellations' unit)

DEFAULT_BOOKS = ["Rut", "Jol", "Jon", "Hos", "Isa"]
DEFAULT_WINDOWS = [3, 5, 10, 15, 20]
UNITS = ["verse", "chapter", "span10"]
UNIT_LABEL = {"verse": "same verse", "chapter": "same chapter", "span10": f"{SPAN}-verse stretch"}
SHORT = {"verse": "V", "chapter": "C", "span10": "S"}

# The known pairs, from map_checks.tsv's meetings and meet lines, followed
# under every method
CHECKS_PATH = os.path.join(HERE, "map_checks.tsv")

surprise = None          # set in main() from intersections_scan, so the G2 is the map's own


def bits(indices):
    """A set of small whole numbers as one Python integer, a bit for each."""
    if not indices:
        return 0
    buf = bytearray(max(indices) // 8 + 1)
    for i in indices:
        buf[i >> 3] |= 1 << (i & 7)
    return int.from_bytes(buf, "little")


def stretches(mask):
    """How many separate places a set of moving-stretch starts makes: runs of consecutive bits."""
    return (mask & ~(mask << 1)).bit_count()


def word_window_book(content, runs, book_length, window):
    """The map's walk (intersections_scan.scan_book), keeping every pair's meetings and verses.

    content is the book's content words in order: (word_no, chapter, verse, family).
    Returns {sorted pair: (meetings, set of verses, closest)} for the pairs that recur, and
    the uses of each family in the book."""
    uses = Counter(w[3] for w in content)
    met = defaultdict(list)
    for i, (no_i, ch_i, vs_i, fam_i) in enumerate(content):
        j = i + 1
        while j < len(content) and content[j][0] - no_i <= window:
            no_j, ch_j, vs_j, fam_j = content[j]
            j += 1
            if fam_i == fam_j or no_i == no_j:
                continue
            i_run, j_run = fam_i in runs, fam_j in runs
            if not (i_run or j_run):
                continue
            key = (fam_i, fam_j) if fam_i < fam_j else (fam_j, fam_i)
            # a meeting is filed under the verse of the run's word, as the map files it
            # (when both are runs, the word of the family that sorts first)
            if i_run and (not j_run or fam_i < fam_j):
                met[key].append(((ch_i, vs_i), no_j - no_i))
            else:
                met[key].append(((ch_j, vs_j), no_j - no_i))
    out = {}
    for key, places in met.items():
        verses = {p[0] for p in places}
        if len(places) >= MIN_MEETINGS and len(verses) >= MIN_VERSES:
            out[key] = (len(places), verses, min(p[1] for p in places))
    return out, uses


def word_window_ot(words, keys, window):
    """Meetings anywhere in the Old Testament for the pairs in keys, at this window."""
    count = Counter()
    for i, (no_i, book_i, _, _, fam_i, _) in enumerate(words):
        j = i + 1
        # within one book, as the map counts (intersections_scan.py)
        while j < len(words) and words[j][0] - no_i <= window and words[j][1] == book_i:
            no_j, fam_j = words[j][0], words[j][4]
            j += 1
            if fam_i == fam_j or no_i == no_j:
                continue
            key = (fam_i, fam_j) if fam_i < fam_j else (fam_j, fam_i)
            if key in keys:
                count[key] += 1
    return count


class Units:
    """The units of one kind (verse, chapter or 10-verse stretch) across the Old Testament.

    Each book's units are numbered from 0 within the book (for the book's own test) and
    from 0 across the Old Testament (for the OT test); a family's units are kept as bits."""

    def __init__(self, kind, verse_order, content):
        self.kind = kind
        # the verses of each book in order (every verse with a word, function words included)
        book_verses = defaultdict(list)
        for book, ch, vs in verse_order:
            book_verses[book].append((ch, vs))
        self.book_units = {}            # book -> units in the book
        offset = {}                     # book -> first OT unit number of the book
        unit_of = {}                    # (book, ch, vs) -> (first, last) unit number in the book
        total = 0
        for book, verses in book_verses.items():
            if kind == "verse":
                n = len(verses)
                for i, (ch, vs) in enumerate(verses):
                    unit_of[(book, ch, vs)] = (i, i)
            elif kind == "chapter":
                chapters = sorted({ch for ch, _ in verses}, key=[ch for ch, _ in verses].index)
                place = {ch: i for i, ch in enumerate(chapters)}
                n = len(chapters)
                for ch, vs in verses:
                    unit_of[(book, ch, vs)] = (place[ch], place[ch])
            else:
                # a stretch of SPAN verses starting at each verse that leaves room for it;
                # a verse lies in every stretch that starts at most SPAN-1 verses before it
                n = max(1, len(verses) - SPAN + 1)
                for i, (ch, vs) in enumerate(verses):
                    unit_of[(book, ch, vs)] = (max(0, i - SPAN + 1), min(i, n - 1))
            self.book_units[book] = n
            offset[book] = total
            total += n
        self.ot_units = total

        in_book = defaultdict(lambda: defaultdict(set))     # book -> family -> unit numbers
        in_ot = defaultdict(set)                            # family -> OT unit numbers
        for _, book, ch, vs, family, _ in content:
            lo, hi = unit_of[(book, ch, vs)]
            for u in range(lo, hi + 1):
                in_book[book][family].add(u)
                in_ot[family].add(offset[book] + u)
        self.book_bits = {b: {f: bits(sorted(s)) for f, s in fams.items()} for b, fams in in_book.items()}
        self.ot_bits = {f: bits(sorted(s)) for f, s in in_ot.items()}
        self.ot_count = {f: m.bit_count() for f, m in self.ot_bits.items()}

    def book_pairs(self, book, runs):
        """{sorted pair: (shared units, places)} for the book's pairs that recur."""
        fams = self.book_bits.get(book, {})
        out = {}
        for r in runs:
            if r not in fams:
                continue
            rb = fams[r]
            for f, fb in fams.items():
                if f == r or (f in runs and f < r):      # a pair of two runs is seen once
                    continue
                both = rb & fb
                shared = both.bit_count()
                if shared < MIN_UNITS:
                    continue
                places = stretches(both) if self.kind == "span10" else shared
                if self.kind == "span10" and places < MIN_PLACES:
                    continue
                key = (r, f) if r < f else (f, r)
                out[key] = (shared, places)
        return out

    def ot_shared(self, a, b):
        return (self.ot_bits.get(a, 0) & self.ot_bits.get(b, 0)).bit_count()


def known_pairs(root_family):
    """(family, family, note) for the pairs of map_checks.tsv's meetings and meet lines."""
    out, seen = [], set()
    if not os.path.exists(CHECKS_PATH):
        return out
    with open(CHECKS_PATH, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cells = line.rstrip("\n").split("\t")
            if cells[0] in ("meetings", "meet") and len(cells) >= 3:
                fa, fb = root_family.get(cells[1], cells[1]), root_family.get(cells[2], cells[2])
                key = tuple(sorted((fa, fb)))
                if key not in seen:
                    seen.add(key)
                    out.append((key[0], key[1], f"{cells[1]} with {cells[2]}: {cells[-1]}"))
    return out


def constellation_pairs(book_names):
    """{book name: [(root, root, words, norm, keyness)]}: the newest stored constellation pairs."""
    if not os.path.exists(RESULTS_PATH):
        return {}
    db = sqlite3.connect(f"file:{RESULTS_PATH}?mode=ro", uri=True)
    try:
        has = db.execute("select 1 from sqlite_master where name = 'word_sets'").fetchone()
        if not has:
            return {}
        out = defaultdict(list)
        for name in book_names:
            run = db.execute("select max(run_id) from word_sets where scope = ?", (name,)).fetchone()[0]
            if run is None:
                continue
            for roots, words, norm, keyness in db.execute(
                    "select roots, words, norm, keyness from word_sets "
                    "where scope = ? and run_id = ? and size = 2 order by keyness desc", (name, run)):
                a, b = roots.split()
                out[name].append((a, b, words, norm, keyness))
        return out
    finally:
        db.close()


def main():
    global surprise
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="word table (from runs_scan.py)")
    ap.add_argument("--map", default=os.path.join(HERE, "word_map.db"), help="the map (runs, intersections)")
    ap.add_argument("--books", nargs="+", default=DEFAULT_BOOKS, help="TAHOT book codes")
    ap.add_argument("--windows", nargs="+", type=int, default=DEFAULT_WINDOWS, help="word windows to try")
    ap.add_argument("--show", type=int, default=8, help="pairs printed in each list")
    ap.add_argument("--tsv", default=os.path.join(HERE, "window_compare.tsv"), help="every pair, every method")
    ap.add_argument("--out", default=head.report_file("window_compare", subfolder="word_map", make=False),
                    help="report file (reports/word_map/window_compare_report.txt)")
    args = ap.parse_args()

    import intersections_scan
    surprise = intersections_scan.surprise
    if not (os.path.exists(args.db) and os.path.exists(args.map)):
        sys.exit("words.db or word_map.db is missing: run map_build.py first")
    windows = sorted(set(args.windows))
    order = [c for c, _ in wre.BOOKS]
    books = [b for b in order if b in args.books]
    for b in args.books:
        if b not in order:
            print(f"unknown book code {b}")

    # ---- the word table, the runs and the map's own pairs -------------------
    db = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    lex = wre.Lexicon(db)
    words = wre.load_content(db, keep_names=False)
    total_words = db.execute("select max(word_no) from words").fetchone()[0]
    book_length = dict(db.execute("select book, max(word_no) - min(word_no) + 1 from words group by book"))
    verse_order = db.execute("select book, chapter, verse from words group by book, chapter, verse "
                             "order by min(word_no)").fetchall()
    # the roots the map counts as names (left out as partners, as in the map)
    name_roots = {r for (r,) in db.execute("select distinct root from words where name_kind is not null "
                                          "and name_kind != ''")}
    name_roots |= {r.rstrip("ABCDEFG") for r in name_roots}
    root_family = {}
    for root, family, n in db.execute("select root, family, count(*) from words group by root, family "
                                      "order by count(*)"):
        root_family[root] = family
        plain = root.rstrip("ABCDEFG")
        if plain != root:
            root_family.setdefault(plain, family)
    db.close()

    mapdb = sqlite3.connect(f"file:{args.map}?mode=ro", uri=True)
    runs = defaultdict(set)
    for book, family in mapdb.execute("select book, family from runs where strong = 1 and name_kind = ''"):
        runs[book].add(family)
    stored = defaultdict(set)
    for book, fa, fb in mapdb.execute("select book, family_a, family_b from intersections"):
        stored[book].add(tuple(sorted((fa, fb))))
    mapdb.close()

    by_book = defaultdict(list)
    ot_uses = Counter()
    for word_no, book, ch, vs, family, _ in words:
        by_book[book].append((word_no, ch, vs, family))
        ot_uses[family] += 1

    def name(family):
        top = lex.members[family].most_common(1)[0][0] if lex.members[family] else family
        return f"{lex.translit(top)} ({lex.gloss.get(top, '')})".strip()

    methods = [f"w{w}" for w in windows] + UNITS
    label = {**{f"w{w}": f"{w} words" for w in windows}, **UNIT_LABEL}
    short = {**{f"w{w}": str(w) for w in windows}, **SHORT}

    # result[book][method][pair] = dict(count, verses, expected, g2, ot, ot_chance, ot_g2, kept, seen_in)
    result = defaultdict(lambda: defaultdict(dict))

    def judge(book, method, key, count, expected, ot, ot_chance, extra, overlap=1):
        # overlap: how many units one place falls in.  The 10-verse stretches overlap, so one
        # passage holding both families is counted in up to SPAN of them; the G2 is worked on
        # the counts divided by the overlap, so that it is not some SPAN times too large
        g2_book = surprise(count / overlap, expected / overlap)
        g2_ot = surprise(ot / overlap, ot_chance / overlap)
        in_book, in_ot = g2_book >= STRONG_G2, g2_ot >= STRONG_G2
        result[book][method][key] = dict(
            count=count, expected=expected, g2=g2_book, ot=ot, ot_chance=ot_chance, ot_g2=g2_ot,
            kept=in_book or in_ot, seen_in="both" if in_book and in_ot else "book" if in_book else
            "OT" if in_ot else "", **extra)

    # ---- word windows ---------------------------------------------------------
    for w in windows:
        found, keys = {}, set()
        for book in books:
            pairs, uses = word_window_book(by_book[book], runs[book], book_length[book], w)
            found[book] = (pairs, uses)
            keys.update(pairs)
        ot = word_window_ot(words, keys, w)
        for book in books:
            pairs, uses = found[book]
            for key, (meetings, verses, closest) in pairs.items():
                a, b = key
                judge(book, f"w{w}", key, meetings, uses[a] * uses[b] * 2 * w / book_length[book],
                      ot[key], ot_uses[a] * ot_uses[b] * 2 * w / total_words,
                      dict(verses=len(verses), closest=closest))
        print(f"word window {w}: done")

    # ---- same unit ------------------------------------------------------------
    unit_sets = {}
    for kind in UNITS:
        u = Units(kind, verse_order, words)
        unit_sets[kind] = u
        for book in books:
            fams = u.book_bits.get(book, {})
            n = u.book_units[book]
            for key, (shared, places) in u.book_pairs(book, runs[book]).items():
                a, b = key
                judge(book, kind, key, shared, fams[a].bit_count() * fams[b].bit_count() / n,
                      u.ot_shared(a, b), u.ot_count[a] * u.ot_count[b] / u.ot_units,
                      dict(places=places), overlap=SPAN if kind == "span10" else 1)
        print(f"{UNIT_LABEL[kind]}: done")

    kept = {b: {m: {k for k, r in result[b][m].items() if r["kept"]} for m in methods} for b in books}

    # ---- the table of every pair ----------------------------------------------
    with open(args.tsv, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        heading = ["book", "family_a", "word_a", "family_b", "word_b", "a_is_run", "b_is_run",
                   "in_map", "kept_by"]
        for m in methods:
            heading += [f"{m}_count", f"{m}_g2", f"{m}_ot", f"{m}_ot_g2", f"{m}_kept"]
        out.writerow(heading)
        for book in books:
            every = set().union(*(set(result[book][m]) for m in methods))
            for key in sorted(every):
                a, b = key
                row = [book, a, name(a), b, name(b), int(a in runs[book]), int(b in runs[book]),
                       int(key in stored[book]),
                       " ".join(short[m] for m in methods if key in kept[book][m])]
                for m in methods:
                    r = result[book][m].get(key)
                    row += ([r["count"], round(r["g2"], 1), r["ot"], round(r["ot_g2"], 1), int(r["kept"])]
                            if r else ["", "", "", "", ""])
                out.writerow(row)

    # ---- the report -----------------------------------------------------------
    top = head.ReportHead(
        title="The pairs search by different meanings of close",
        script=__file__,
        holds=["The map's intersections are found with a sliding window of 10 Hebrew words.  This "
               "report runs the same search with word windows of other sizes, and with no window in "
               "words at all: two families counted as together when they share a verse, a chapter or "
               f"a stretch of {SPAN} verses.  Same word table, same corrected families, same rules "
               "(one side a strong run, recurring, surprising in the book or across the Old "
               "Testament); only the meaning of close changes.",
               "For each book: how many pairs each method keeps and how far they agree with the "
               "map; the strongest pairs of each method; the pairs only the units find and only the "
               "word windows find; the known pairs under every method; and, where stored, how the "
               "constellation pairs fare.  Every pair, with every method's figures, is in "
               "window_compare.tsv."],
        terms=["family", "strong run", "window", "meeting", "intersection", "chance", "G2", "seen in", "apart"],
        more_terms=[("unit", "A verse, a chapter, or a stretch of 10 verses moving one verse at a time; "
                             "two families share a unit when both stand in it, counted once however often."),
                    ("shared", "For a unit method: the units holding both families (for a word window, "
                               "the meetings)."),
                    ("kept by", "The methods that keep a pair: 3 5 10 15 20 for word windows, V, C, S "
                                "for verse, chapter and the 10-verse stretch."),
                    ("agree", "Pairs kept by both of two methods, as a share of the pairs kept by "
                              "either (Jaccard).")],
        examples=[("window_compare.py", "Ruth, Joel, Jonah, Hosea and Isaiah"),
                  ("window_compare.py --books Rut Mic", "other books"),
                  ("window_compare.py --windows 5 10 30", "other word windows")],
        switches=[("--books CODE ...", "the books (Rut Jol Jon Hos Isa)"),
                  ("--windows N ...", "the word windows (3 5 10 15 20)"),
                  ("--show N", "pairs printed in each list (8)"),
                  ("--out FILE, --tsv FILE", "where to write the report and the table"),
                  ("--db FILE, --map FILE", "the word table and the map")],
        built_from=["words.db; word_map.db tables runs and intersections; reports/results.db table "
                    "word_sets (the constellations, side check only)"])
    out = top.lines(args.out)
    out.append(f"word windows {', '.join(map(str, windows))}; units: verse, chapter, {SPAN}-verse "
               f"stretch; kept: G2 {STRONG_G2} or more in the book or across the Old Testament")

    def tag(book, key):
        return " ".join(short[m] if key in kept[book][m] else "." * len(short[m]) for m in methods)

    def pair_name(book, key):
        a, b = key
        if b in runs[book] and a not in runs[book]:
            a, b = b, a
        return f"{name(a)} + {name(b)}" + ("  (both runs)" if a in runs[book] and b in runs[book] else "")

    def figures(book, m, key):
        r = result[book][m].get(key)
        if not r:
            return "not counted (does not recur)"
        return (f"shared {r['count']} (chance {r['expected']:.1f}, G2 {r['g2']:.0f}); "
                f"OT {r['ot']} (chance {r['ot_chance']:.1f}, G2 {r['ot_g2']:.0f})"
                + (f"  kept: {r['seen_in']}" if r["kept"] else "  not kept"))

    # the summary across the books first
    out.append("\n" + "=" * 100 + "\nSUMMARY: pairs kept, by book and method\n" + "=" * 100)
    out.append(f"{'book':<10}" + "".join(f"{label[m]:>17}" for m in methods))
    for book in books:
        out.append(f"{wre.BOOK_NAME[book]:<10}" + "".join(f"{len(kept[book][m]):>17}" for m in methods))
    base = f"w10" if 10 in windows else None
    if base:
        out.append("\nagree with the 10-word window (Jaccard: kept by both / kept by either)")
        out.append(f"{'book':<10}" + "".join(f"{label[m]:>17}" for m in methods))
        for book in books:
            cells = []
            for m in methods:
                a, b = kept[book][m], kept[book][base]
                cells.append(f"{len(a & b) / len(a | b):>17.2f}" if a | b else f"{'.':>17}")
            out.append(f"{wre.BOOK_NAME[book]:<10}" + "".join(cells))
        out.append("\nself-check: the 10-word window against the map's stored intersections")
        for book in books:
            mine, theirs = kept[book][base], stored[book]
            ok = "same" if mine == theirs else f"DIFFER: {len(mine - theirs)} here only, {len(theirs - mine)} in map only"
            out.append(f"  {wre.BOOK_NAME[book]:<10} {len(mine)} here, {len(theirs)} in the map: {ok}")

    known = known_pairs(root_family)
    cons = constellation_pairs([wre.BOOK_NAME[b] for b in books])

    for book in books:
        bn = wre.BOOK_NAME[book]
        allk = set().union(*kept[book].values())
        words_k = set().union(*(kept[book][f"w{w}"] for w in windows))
        units_k = set().union(*(kept[book][u] for u in UNITS))
        out.append(f"\n{'=' * 100}\n{bn.upper()}  ({len(runs[book])} strong runs; "
                   f"{len(allk)} pairs kept by at least one method)\n{'=' * 100}")
        out.append(f"kept by every method: {len(set.intersection(*kept[book].values()))};  "
                   f"by every word window: {len(set.intersection(*(kept[book]['w%d' % w] for w in windows)))};  "
                   f"only by word windows: {len(words_k - units_k)};  only by units: {len(units_k - words_k)};  "
                   f"by both kinds: {len(words_k & units_k)}")
        out.append("columns of 'kept by': " + "  ".join(f"{short[m]} = {label[m]}" for m in methods))

        def listing(title, keys, method):
            out.append(f"\n{title}")
            # surprising in the book first, by G2; then the pairs known only across the OT
            ranked = sorted(keys, key=lambda k: (-result[book][method][k]["g2"],
                                                 -result[book][method][k]["ot_g2"]))
            if not ranked:
                out.append("   none")
            for i, k in enumerate(ranked[:args.show], 1):
                out.append(f"{i:>3}  [{tag(book, k)}]  {pair_name(book, k)}")
                out.append(f"       {label[method]}: {figures(book, method, k)}")

        for m in methods:
            listing(f"Strongest kept by {label[m]} (in the book first, then across the OT)",
                    kept[book][m], m)
        only_units = units_k - words_k
        out.append("\nFound only by a unit, never by a word window")
        if not only_units:
            out.append("   none")
        for i, k in enumerate(sorted(only_units, key=lambda k: -max(
                result[book][u][k]["g2"] for u in UNITS if k in result[book][u]))[:args.show], 1):
            out.append(f"{i:>3}  [{tag(book, k)}]  {pair_name(book, k)}")
            for u in UNITS:
                if k in kept[book][u]:
                    out.append(f"       {label[u]}: {figures(book, u, k)}")
        only_words = words_k - units_k
        out.append("\nFound only by a word window, never by a unit")
        if not only_words:
            out.append("   none")
        for i, k in enumerate(sorted(only_words, key=lambda k: -max(
                result[book][f"w{w}"][k]["g2"] for w in windows if k in result[book][f"w{w}"]))[:args.show], 1):
            out.append(f"{i:>3}  [{tag(book, k)}]  {pair_name(book, k)}")
            for w in windows:
                if k in kept[book][f"w{w}"]:
                    out.append(f"       {label['w%d' % w]}: {figures(book, 'w%d' % w, k)}")
                    break

        # the known pairs, under every method
        mine = [(a, b, note) for a, b, note in known if a in runs[book] or b in runs[book]]
        if mine:
            out.append("\nThe known pairs (map_checks.tsv) under every method")
            for a, b, note in mine:
                k = (a, b)
                out.append(f"   {pair_name(book, k)}   [{tag(book, k)}]   ({note})")
                for m in methods:
                    out.append(f"       {label[m]:<16} {figures(book, m, k)}")

        # the side check: the stored constellation pairs of this book
        if cons.get(bn):
            rows = cons[bn]
            same = named = eligible = by_s = by_any = 0
            missed = []
            for ra, rb, wds, norm, keyness in rows:
                fa, fb = root_family.get(ra, ra), root_family.get(rb, rb)
                if fa == fb:
                    same += 1
                    continue
                if fa not in runs[book] and fb not in runs[book]:
                    continue
                if ra in name_roots or rb in name_roots:
                    named += 1          # a run with a name: the map leaves names out as partners
                    continue
                eligible += 1
                k = tuple(sorted((fa, fb)))
                by_s += k in kept[book]["span10"]
                if k in allk:
                    by_any += 1
                else:
                    missed.append((wds, norm, keyness, k))
            out.append(f"\nSide check: the {len(rows)} stored constellation pairs of {bn} "
                       f"(results.db, {SPAN}-verse stretch, newest run)")
            out.append(f"   {same} fall inside one family by the corrected families; "
                       f"{len(rows) - same - named - eligible} have no strong run of the book on either "
                       f"side, so the map never asks about them; {named} pair a run with a name, which "
                       f"the map leaves out; {eligible} could be found here.")
            out.append(f"   Of those {eligible}: {by_s} kept by the {SPAN}-verse stretch here, "
                       f"{by_any} by at least one method, {eligible - by_any} by none.")
            for wds, norm, keyness, k in missed[:args.show]:
                out.append(f"   not found here: {wds} ({norm}, keyness {keyness:.0f}); "
                           f"here: {figures(book, 'span10', k)}")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"table written to {args.tsv}")
    print(f"report written to {args.out}")


if __name__ == "__main__":
    main()
