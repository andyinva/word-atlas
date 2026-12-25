#!/usr/bin/env python3
"""
word_repeat_experiment.py  -  a one-off trial of repetition and proximity
measures on the Hebrew text of single Old Testament books.

This is an experiment, kept apart from Word Atlas proper (in the
word_map folder), in the same way grid_eval_test was.  It reads
lxx.db (the TAHOT Hebrew Old Testament that build_tahot.py imported),
never writes to it, and does three things:

  1. Builds words.db: one row for every Hebrew word of the Old
     Testament, in Hebrew word order, with its running number.  Every
     figure in the report can be checked against this one table.

  2. For each book asked for, writes a report of
       A. guiding words: roots used in this book far more than the rest
          of the Old Testament would lead us to expect, with where they
          fall and whether they crowd together or spread out;
       B. close pairs: two of those guiding words falling within a few
          words of each other, in the book and elsewhere;
       C. the book in miniature: places outside the book where several
          of its guiding words come together in a small space.

  3. For any pair asked for with --pair, lists every place in the Old
     Testament where the two word families stand within the window of
     each other, closest first.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python word_repeat_experiment.py --books Rut Jol --pair H1350:H4191

Book codes are the TAHOT ones: Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa
1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos
Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal.

TERMS USED IN THE REPORT
  family     a root together with the words Strong's numbers apart but
             made from it (mut "die" with mavet "death"), from families.tsv
             when family_check.py has made it, else from the root_families
             table in lxx.db.  Counting by family means
             "redeem" and "redeemer" and "redemption" are one word here.
  count      how many times the family is used in the book.
  expected   how many times it would be used if the book used it at the
             same rate as the whole Old Testament: (family's Old
             Testament count) x (book's content words) / (Old Testament's
             content words).
  lift       count divided by expected.  1.0 is ordinary; 50 means fifty
             times the usual rate.
  G2         Dunning's log-likelihood, the same test the atlas uses: how
             surprising the count is, allowing for how much text there is.
             Above 10.8 the chance of it being luck is under 1 in 1000.
             Ranking by G2 rather than by lift keeps a word used twice
             from outranking a word used twenty times.
  bunching   how the uses fall along the book, from the gaps (in words)
             between one use and the next: (spread of the gaps - average
             gap) / (spread + average).  Near -1 the uses are evenly
             spaced, like a refrain; near 0 they fall at random; toward +1
             they come in bursts, crowded into one place.
  window     two words are "close" when they stand no more than this many
             Hebrew words apart (default 10).  Distance is counted in whole
             Hebrew words, prefixes and suffixes being part of their word.
"""

import argparse
import math
import os
import re
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict

# The project folder is one level up; its atlas_translit gives the
# transliteration the atlas prints everywhere else.
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
sys.path.insert(0, PROJECT)
try:
    import atlas_translit
except ImportError:          # the report still works without it, just without sound
    atlas_translit = None

# Book codes in Bible order, with the names printed in the report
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

# A guiding word must be used at least this many times its usual rate to
# take part in the pairs (section B) and the miniatures (section C)
MIN_LIFT = 3.0


# ---------------------------------------------------------------------------
# Step 1: the word table
# ---------------------------------------------------------------------------

FAMILY_SOURCE = "lxx.db root_families"


def load_families(src):
    """{root: family}: from families.tsv (family_check.py, with your corrections)
    when it is in this folder, else from lxx.db's root_families."""
    global FAMILY_SOURCE
    path = os.path.join(HERE, "families.tsv")
    if os.path.exists(path):
        FAMILY_SOURCE = "families.tsv (family_check.py)"
        with open(path, encoding="utf-8") as f:
            next(f)                                   # the heading
            return {cells[0]: cells[1] for cells in (line.split("\t") for line in f)}
    return dict(src.execute("select root, family from root_families"))


def build_word_table(lxx_path, out_path):
    """Write words.db: one row per root element of every Hebrew word.

    word_no counts every Hebrew word of the Old Testament from 1 in the
    order the books stand in lxx.db, function words included, so the
    difference between two word_no values is the true distance in words.
    """
    src = sqlite3.connect(f"file:{lxx_path}?mode=ro", uri=True)
    families = load_families(src)

    rows = []
    word_no = 0
    last_key = None
    query = """
        select v.code, v.eng_chapter, v.eng_verse, v.verse_id, t.word_no,
               t.root, t.lemma, t.is_stop, t.pos, t.name_kind, t.gloss, t.surface, t.strongs
        from tokens t join verses v using(verse_id)
        where v.corpus = 'TAHOT'
        order by v.verse_id, t.position
    """
    for (code, ch, vs, verse_id, w_in_verse, root, lemma, is_stop, pos, name_kind, gloss, surface,
         tag) in src.execute(query):
        key = (verse_id, w_in_verse)
        if key != last_key:            # a new Hebrew word: move the running number on
            word_no += 1
            last_key = key
        # Prefixes and suffixes (H9001 to H9049) are not words.  Strong's Hebrew
        # ends at H8674, so only numbers above that are left out.  (The test
        # used to be "starts with H9", which also dropped the real words H9 to
        # H999: bo "come" H935, bachar "choose" H977, bosh "be ashamed" H954 ...)
        if root[1:].isdigit() and int(root[1:]) > 8674:
            continue
        # STEPBible's extended number (H3384B "teach" apart from H3384A "shoot")
        # is used in place of the plain one when families.tsv has a row for it,
        # which it has only when a line in family_overrides.tsv names that form.
        m = re.match(r"H0*(\d+)([A-Za-z])$", tag or "")
        if m and f"H{m.group(1)}{m.group(2)}" in families:
            root = f"H{m.group(1)}{m.group(2)}"
        rows.append((word_no, code, ch, vs, w_in_verse, root, families.get(root, root),
                     lemma, is_stop, pos, name_kind, gloss, surface))
    src.close()

    if os.path.exists(out_path):
        os.remove(out_path)
    db = sqlite3.connect(out_path)
    db.executescript("""
        create table words (
            word_no    integer not null,  -- running number of the Hebrew word in the Old Testament
            book       text not null,     -- TAHOT book code: Gen, Rut, Jol ...
            chapter    integer not null,  -- English chapter and verse numbering
            verse      integer not null,
            in_verse   integer not null,  -- the word's place in its verse (Hebrew order)
            root       text not null,     -- Strong's number of the root element
            family     text not null,     -- the family the root belongs to (root_families)
            lemma      text not null,     -- dictionary form
            is_stop    integer not null,  -- 1 for function words (prepositions, particles ...)
            pos        text,              -- part of speech
            name_kind  text,              -- person, place, people, title, or null
            gloss      text,              -- STEPBible's English for this element
            surface    text not null      -- the root element as the text spells it
        );
    """)
    db.executemany("insert into words values (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    db.execute("create index words_family on words(family)")
    db.execute("create index words_book on words(book, chapter, verse)")
    db.commit()
    return db, word_no


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def g2(a, b, n1, n2):
    """Dunning's log-likelihood for a count a in n1 words against b in n2 words."""
    e1 = n1 * (a + b) / (n1 + n2)
    e2 = n2 * (a + b) / (n1 + n2)
    total = 0.0
    if a:
        total += a * math.log(a / e1)
    if b:
        total += b * math.log(b / e2)
    return 2 * total


def bunching(positions):
    """Burstiness of the gaps between successive uses (None for fewer than 3 uses)."""
    if len(positions) < 3:
        return None
    gaps = [b - a for a, b in zip(positions, positions[1:])]
    mean = statistics.mean(gaps)
    spread = statistics.pstdev(gaps)
    if spread + mean == 0:
        return None
    return (spread - mean) / (spread + mean)


class Lexicon:
    """Display forms for a family: Hebrew lemma, transliteration and a short gloss."""

    def __init__(self, db):
        self.lemma = {}
        self.gloss = {}
        self.members = defaultdict(Counter)
        # the commonest lemma and gloss of each root, and the roots in each family
        by_root_lemma = defaultdict(Counter)
        by_root_gloss = defaultdict(Counter)
        for root, family, lemma, gloss in db.execute("select root, family, lemma, gloss from words"):
            by_root_lemma[root][lemma] += 1
            if gloss:
                # STEPBible marks supplied words with [ ]: drop the marks, keep the words
                clean = gloss.replace("[", "").replace("]", "").strip("?!.,;: ").lower()
                by_root_gloss[root][clean] += 1
            self.members[family][root] += 1
        for root, c in by_root_lemma.items():
            self.lemma[root] = c.most_common(1)[0][0]
        for root, c in by_root_gloss.items():
            self.gloss[root] = c.most_common(1)[0][0]

    def translit(self, root):
        if root == "H922":           # the text has vohu; bohu is never printed
            return "vohu"
        if atlas_translit is None:
            return ""
        try:
            return atlas_translit.hebrew(self.lemma.get(root, ""))[0]
        except Exception:
            return ""

    def label(self, family):
        """'ga'al גָּאַל (redeem)' for the family's most-used member.

        The most-used member names the family, not the head the links end
        at: Ruth's daughter-in-law is kallah, though Strong's files it under
        kalal "to complete"."""
        head = self.members[family].most_common(1)[0][0] if self.members[family] else family
        return f"{self.translit(head)} {self.lemma.get(head, '')} ({self.gloss.get(head, '')})"

    def member_list(self, family):
        """The roots of the family, commonest first: 'mut H4191, mavet H4194'."""
        return ", ".join(f"{self.translit(r)} {r}" for r, _ in self.members[family].most_common())


def ref(book, ch, vs):
    return f"{BOOK_NAME.get(book, book)} {ch}:{vs}"


# ---------------------------------------------------------------------------
# Step 2: the book report
# ---------------------------------------------------------------------------

def load_content(db, keep_names):
    """All content words (function words left out), as lists ready for counting."""
    sql = "select word_no, book, chapter, verse, family, name_kind from words where is_stop = 0"
    words = []
    for word_no, book, ch, vs, family, name_kind in db.execute(sql):
        if name_kind and not keep_names:
            continue
        words.append((word_no, book, ch, vs, family, name_kind))
    return words


def book_report(code, words, lex, window, top, out, keep_names=False):
    """Sections A, B and C for one book.  Returns the book's guiding families."""
    in_book = [w for w in words if w[1] == code]
    n_book = len(in_book)
    n_ot = len(words)
    ot_count = Counter(w[4] for w in words)
    book_count = Counter(w[4] for w in in_book)
    is_name = {w[4]: w[5] for w in words if w[5]}

    # where each family stands in the book (running word numbers and verses)
    positions = defaultdict(list)
    verses = defaultdict(list)
    for word_no, book, ch, vs, family, _ in in_book:
        positions[family].append(word_no)
        verses[family].append((ch, vs))
    chapters = sorted({(w[2]) for w in in_book})

    out.append(f"\n{'=' * 78}\n{BOOK_NAME[code].upper()}  ({n_book} content words; "
               f"Old Testament {n_ot})\n{'=' * 78}")

    # ---- A. guiding words ---------------------------------------------------
    rows = []
    for family, a in book_count.items():
        if a < 3:
            continue
        b = ot_count[family] - a
        expected = ot_count[family] * n_book / n_ot
        if a <= expected:
            continue                    # used less than usual: not a guiding word
        rows.append((g2(a, b, n_book, n_ot - n_book), family, a, expected))
    rows.sort(reverse=True)
    # the guiding words used for sections B and C: names left out unless --names
    # and common words (lift under 3, such as amar "said") left out too, since they
    # stand near everything and would crowd the pairs
    guiding = [r[1] for r in rows
               if (keep_names or r[1] not in is_name) and r[2] / r[3] >= MIN_LIFT][:top]

    out.append(f"\nA. GUIDING WORDS  (used here more than the Old Testament rate; "
               f"at least 3 uses; ranked by G2)\n")
    out.append(f"{'#':>3}  {'family':<34} {'count':>5} {'expect':>6} {'lift':>6} {'G2':>7} "
               f"{'bunch':>6}  by chapter")
    for i, (score, family, a, expected) in enumerate(rows[:40], 1):
        per_ch = Counter(ch for ch, vs in verses[family])
        by_ch = " ".join(f"{ch}:{per_ch[ch]}" if per_ch[ch] else f"{ch}:-" for ch in chapters)
        bunch = bunching(positions[family])
        bunch_s = f"{bunch:+.2f}" if bunch is not None else "   -"
        mark = f" [{is_name[family]}]" if family in is_name else ""
        out.append(f"{i:>3}  {(lex.label(family) + mark)[:34]:<34} {a:>5} {expected:>6.1f} "
                   f"{a / expected:>6.1f} {score:>7.1f} {bunch_s:>6}  {by_ch}")
    out.append("\n  Family members and verses of the top ten:")
    for family in guiding[:10]:
        vs_list = ", ".join(f"{c}:{v}" for c, v in verses[family])
        out.append(f"   {lex.label(family)}  =  {lex.member_list(family)}\n      {vs_list}")

    # ---- B. close pairs -----------------------------------------------------
    out.append(f"\nB. CLOSE PAIRS AMONG THE TOP {len(guiding)} GUIDING WORDS  "
               f"(within {window} words of each other;\n   names and words with a lift under "
               f"{MIN_LIFT:.0f} left out)\n")
    out.append("   'here' is how often the two stand close in this book; 'OT' how often anywhere;\n"
               "   'chance' how often they would stand close across the Old Testament if words\n"
               "   fell at random: (uses of one) x (uses of the other) x 2 x window / OT words.\n")
    all_pos = defaultdict(list)          # every family's positions across the Old Testament
    where = {}
    for word_no, book, ch, vs, family, _ in words:
        all_pos[family].append(word_no)
        where[word_no] = (book, ch, vs)
    total_words = max(where)

    pair_rows = []
    for i, fa in enumerate(guiding):
        for fb in guiding[i + 1:]:
            meets = close_meetings(all_pos[fa], all_pos[fb], window, book_of=where)
            here = [m for m in meets if where[m[0]][0] == code]
            if not here:
                continue
            chance = len(all_pos[fa]) * len(all_pos[fb]) * 2 * window / total_words
            elsewhere = [m for m in meets if where[m[0]][0] != code]
            pair_rows.append((len(here), fa, fb, len(meets), chance, here, elsewhere))
    pair_rows.sort(key=lambda r: (-r[0], -(r[3] / max(r[4], 0.01))))
    for n_here, fa, fb, n_ot_meet, chance, here, elsewhere in pair_rows[:15]:
        out.append(f"   {lex.label(fa)}  +  {lex.label(fb)}")
        out.append(f"      here {n_here}, OT {n_ot_meet}, chance {chance:.1f}")
        out.append("      in the book: " + ", ".join(f"{where[a][1]}:{where[a][2]}" for a, _, _ in here[:12]))
        if elsewhere:
            closest = sorted(elsewhere, key=lambda m: m[2])[:6]
            out.append("      closest elsewhere: " + "; ".join(
                f"{ref(*where[a])} ({d} apart)" for a, _, d in closest))

    # ---- C. the book in miniature -------------------------------------------
    out.append(f"\nC. THE BOOK IN MINIATURE  (places outside {BOOK_NAME[code]} where 3 or more of "
               f"its top {len(guiding)} guiding words\n   stand within {window * 2} words; "
               f"weighted by each word's G2 share)\n")
    weight = {r[1]: r[0] for r in rows}
    guiding_set = set(guiding)
    hits = [(w[0], w[4]) for w in words if w[4] in guiding_set and w[1] != code]
    best = {}
    for i, (start, fam) in enumerate(hits):
        fams = {fam}
        end = start
        for j in range(i + 1, len(hits)):
            if hits[j][0] - start > window * 2 or where[hits[j][0]][0] != where[start][0]:
                break
            fams.add(hits[j][1])
            end = hits[j][0]
        if len(fams) >= 3:
            score = sum(weight[f] for f in fams)
            key = where[start]
            if key not in best or score > best[key][0]:
                best[key] = (score, sorted(fams, key=lambda f: -weight[f]), end - start + 1)
    ranked = sorted(best.items(), key=lambda kv: -kv[1][0])
    seen_verses = set()
    shown = 0
    for (book, ch, vs), (score, fams, span) in ranked:
        if (book, ch, vs) in seen_verses:
            continue
        seen_verses.add((book, ch, vs))
        out.append(f"   {ref(book, ch, vs):<22} {len(fams)} words in {span:>2}:  "
                   + ", ".join(lex.translit(f) or f for f in fams) + f"   (score {score:.0f})")
        shown += 1
        if shown >= 25:
            break
    if not shown:
        out.append("   none")
    return guiding


def close_meetings(pos_a, pos_b, window, book_of=None):
    """Every (position of a, position of b, distance) with the two within the window.

    Both lists are sorted, so this walks them together rather than trying
    every pair: the quick way any proximity question can be answered from
    the word table without storing all pairs in advance.  book_of, a
    {word_no: book} (or {word_no: (book, ...)}), keeps the two in one book:
    words of two books stand side by side only in the word table's numbering.
    """
    meets = []
    j = 0
    for a in pos_a:
        while j < len(pos_b) and pos_b[j] < a - window:
            j += 1
        k = j
        while k < len(pos_b) and pos_b[k] <= a + window:
            if pos_b[k] != a and (book_of is None or same_book(book_of, a, pos_b[k])):
                meets.append((a, pos_b[k], abs(pos_b[k] - a)))
            k += 1
    return meets


def same_book(book_of, a, b):
    """Whether two word numbers stand in one book; book_of maps a word number to its book,
    or to a tuple that starts with the book."""
    x, y = book_of[a], book_of[b]
    return (x[0] if isinstance(x, tuple) else x) == (y[0] if isinstance(y, tuple) else y)


# ---------------------------------------------------------------------------
# Step 3: one pair across the whole Old Testament
# ---------------------------------------------------------------------------

def pair_report(db, lex, root_a, root_b, window, out):
    """Every place the families of two roots stand within the window, closest first."""
    fam = dict(db.execute("select root, family from words group by root"))
    fa, fb = fam.get(root_a, root_a), fam.get(root_b, root_b)
    pos = defaultdict(list)
    where = {}
    for word_no, book, ch, vs, family in db.execute(
            "select word_no, book, chapter, verse, family from words where family in (?, ?) order by word_no",
            (fa, fb)):
        pos[family].append(word_no)
        where[word_no] = (book, ch, vs)
    total = db.execute("select max(word_no) from words").fetchone()[0]
    meets = close_meetings(pos[fa], pos[fb], window, book_of=where)
    # one line per verse pair, keeping the closest meeting
    best = {}
    for a, b, d in meets:
        key = (where[a], where[b])
        if key not in best or d < best[key]:
            best[key] = d
    chance = len(pos[fa]) * len(pos[fb]) * 2 * window / total

    out.append(f"\n{'=' * 78}\nPAIR  {lex.label(fa)}  +  {lex.label(fb)}\n{'=' * 78}")
    out.append(f"   families: {lex.member_list(fa)}  |  {lex.member_list(fb)}")
    out.append(f"   uses in the Old Testament: {len(pos[fa])} and {len(pos[fb])}; "
               f"meetings within {window} words: {len(meets)}; by chance about {chance:.1f}\n")
    per_book = Counter(k[0][0] for k in best)
    out.append("   by book: " + ", ".join(f"{BOOK_NAME[b]} {n}" for b, n in
                                         sorted(per_book.items(), key=lambda kv: -kv[1])))
    out.append("")
    for (wa, wb), d in sorted(best.items(), key=lambda kv: (kv[1], kv[0][0])):
        place = ref(*wa) if wa == wb else f"{ref(*wa)} / {wb[1]}:{wb[2]}"
        out.append(f"   {d:>2} apart   {place}")


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lxx", default=os.path.join(PROJECT, "lxx.db"), help="lxx.db with the TAHOT text")
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="word table to write")
    ap.add_argument("--out", default=os.path.join(PROJECT, "reports", "word_map", "word_repeat_report.txt"),
                    help="report file (reports/word_map/word_repeat_report.txt in the program folder)")
    ap.add_argument("--books", nargs="+", default=["Rut", "Jol"], help="TAHOT book codes")
    ap.add_argument("--window", type=int, default=10, help="words apart that still count as close")
    ap.add_argument("--top", type=int, default=15, help="guiding words used for sections B and C")
    ap.add_argument("--names", action="store_true", help="keep names of persons and places in the counts")
    ap.add_argument("--pair", action="append", default=[], help="two Strong's numbers, e.g. H1350:H4191")
    args = ap.parse_args()

    print("building the word table ...")
    db, n_words = build_word_table(args.lxx, args.db)
    lex = Lexicon(db)
    words = load_content(db, keep_names=True)

    # the standard head every Word Atlas report carries
    import atlas_report_head as head
    top = head.ReportHead(
        title="Word repetition and proximity: one or two books looked at closely",
        script=__file__,
        holds=["The experiment the word map grew from.  For each book asked for it prints three "
               "sections.  A: the guiding words, the word families the book uses far more than "
               "usual.  B: the close pairs, guiding words that stand near each other.  C: the book "
               "in miniature, chapter by chapter.  With --pair it also lists every place in the "
               "Old Testament where two families stand close.",
               "runs_scan.py and intersections_scan.py make the same measures for all 39 books "
               "and store them; this report is for looking hard at one book or one pair.  Every "
               "figure can be checked in words.db, table words."],
        terms=["family", "content word", "name", "uses", "expected", "lift", "G2", "bunching",
               "window", "meeting", "chance", "apart"],
        more_terms=[("guiding word", "A family the book uses at 3 or more times the usual rate, "
                                     "with G2 of 10.8 or more: what the map calls a strong run.")],
        examples=[("word_repeat_experiment.py", "Ruth and Joel"),
                  ("word_repeat_experiment.py --books Jon Hos", "other books"),
                  ("word_repeat_experiment.py --pair H1350:H4191", "where redeem and death stand close"),
                  ("word_repeat_experiment.py --books Rut --window 5 --names",
                   "a tighter window, names kept")],
        switches=[("--books CODE ...", "the books to report, by TAHOT code (Rut Jol)"),
                  ("--pair A:B", "two Strong's numbers; may be given more than once"),
                  ("--window N", "words apart that still count as close (10)"),
                  ("--top N", "guiding words used for sections B and C (15)"),
                  ("--names", "keep names of persons and places in the counts"),
                  ("--out FILE", "where to write this report"),
                  ("--lxx FILE, --db FILE", "the Hebrew text to read and the word table to write")],
        built_from=[f"{os.path.basename(args.lxx)} (TAHOT, the Hebrew text)",
                    f"word families from {FAMILY_SOURCE}"])
    out = top.lines(args.out) + [
        f"{n_words} Hebrew words; {len(words)} content words; window {args.window} words"]
    for code in args.books:
        if code not in BOOK_NAME:
            print(f"unknown book code {code}")
            continue
        # names are marked in section A; they are left out of B and C unless --names
        book_report(code, words, lex, args.window, args.top, out, keep_names=args.names)
    for p in args.pair:
        a, b = p.split(":")
        pair_report(db, lex, a, b, args.window, out)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)   # reports/word_map may not exist yet
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"report written to {args.out}")


if __name__ == "__main__":
    main()
