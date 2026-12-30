#!/usr/bin/env python3
"""
link_check.py  -  test a link between two verses.

echoes_scan.py FINDS echoes.  This script TESTS one that you bring to it:
"Haggai 1:14 echoes Ezra 1:5".  It says which Hebrew words the two verses
really share, how rare they are, whether they stand in the same order, how
strong the link looks, and which other verses match as well or better.

It reads words.db (written by runs_scan.py) and changes nothing.  Chapter
and verse are the English numbers.  It covers the Hebrew Old Testament only.

Usage (run from the word_map folder, with the Word Atlas venv):

    cd ~/projects/word_atlas/word_map
    ../venv/bin/python link_check.py Hag 1:14 Ezr 1:5
    ../venv/bin/python link_check.py Hag 1:14 Zec 4:6 --words H5782 H7307
    ../venv/bin/python link_check.py --file links.txt --report

  BOOK CH:VS BOOK CH:VS   the two verses, by book code (Gen Exo ... Mal)
  --words NUMBER ...      the words the link is claimed to rest on, by
                          Strong's number; the verdict then judges those
  --file FILE             test many links, one to a line:
                              Hag 1:14 | Zec 4:6 | H5782 H7307
                          (the words are optional; # starts a comment)
  --report                also save the answer as a report file

VERDICTS (a guide to the wording only; the meaning is yours to judge)
  NO SHARED WORDS      nothing in Hebrew; a theme link at most
  CLAIM NOT MET        a claimed word is missing from one of the verses
  COMMON WORDS ONLY    only very common words, such as Yahweh and God
  ONE WORD ONLY        a single word, not a rare one; theme at most
  RARE WORD            a single word used in very few verses
  STRONG               the shared words stand together in 6 verses or fewer
  FAIR                 ... in 7 to 30 verses
  COMMON PHRASE        ... in more than 30 verses
"""

import argparse
import math
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# the report head and the Hebrew forms live in the main Word Atlas folder
sys.path.insert(0, os.path.dirname(HERE))
import atlas_report_head as head
import atlas_translit

# the limits behind the verdicts, kept here so they are easy to change
COMMON = 1000       # a family found in more verses than this tells us nothing
RARE = 6            # the echo rule of echoes_scan.py: 6 verses or fewer
FAIR = 30           # up to this many verses the link is still worth a look
BETTER_SHOWN = 5    # how many other verses are listed


class Words:
    """The word table of words.db, held in memory for quick counting."""

    def __init__(self, path):
        if not os.path.exists(path):
            sys.exit("words.db is missing: run runs_scan.py first")
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        self.verses = {}    # (book, ch, vs) -> [(family, root, gloss), ...] in Hebrew order
        self.places = {}    # family -> set of the verses it stands in
        self.family = {}    # Strong's number -> family
        for book, ch, vs, root, family, stop, gloss in db.execute(
                "select book, chapter, verse, root, family, is_stop, gloss from words "
                "order by word_no"):
            self.family[root] = family
            if stop:        # function words (and, the, to ...) are passed over
                continue
            self.verses.setdefault((book, ch, vs), []).append((family, root, gloss or ""))
            self.places.setdefault(family, set()).add((book, ch, vs))
        db.close()
        self.books = {key[0] for key in self.verses}

    def count(self, family):
        return len(self.places.get(family, ()))

    def weight(self, family):
        """A rare family weighs more than a common one."""
        return math.log(len(self.verses) / self.count(family))

    def together(self, families):
        """The verses that hold every one of the families."""
        sets = [self.places.get(f, set()) for f in families]
        return set.intersection(*sets) if sets else set()

    def find_verse(self, book, cv):
        """'Hag', '1:14' -> the key of the verse, or stop with a plain message."""
        try:
            chapter, verse = (int(x) for x in cv.split(":"))
        except ValueError:
            sys.exit(f"give the verse as chapter:verse, not {cv!r}")
        if book not in self.books:
            sys.exit(f"{book!r} is not a book code; use Gen Exo ... Zec Mal")
        if (book, chapter, verse) not in self.verses:
            sys.exit(f"there is no verse {book} {cv} in the Hebrew text")
        return (book, chapter, verse)

    def find_family(self, number):
        """The family of a Strong's number; H5128 also finds H5128G."""
        number = number.upper()
        if number in self.family:
            return self.family[number]
        for root, family in sorted(self.family.items()):
            if root.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ") == number:
                return family
        sys.exit(f"{number} is not a word of the Hebrew Old Testament")


def ref(key):
    return f"{key[0]} {key[1]}:{key[2]}"


def label(root):
    """'H5782 עוּר ur' for a Strong's number, extended letter and all."""
    plain = root[0] + root[1:].rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    original = atlas_translit.original(plain)
    return f"{root} {original}" if original else root


def longest_run(a, b):
    """The most shared words standing together in the same order in both verses."""
    best, where = 0, []
    previous = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        row = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                row[j] = previous[j - 1] + 1
                if row[j] > best:
                    best, where = row[j], a[i - row[j]:i]
        previous = row
    return best, where


def judge(words, shared, telling, claim):
    """(verdict, the line that explains it) for one link."""
    if claim:
        missing = [f for f in claim if f not in shared]
        if missing:
            return ("CLAIM NOT MET",
                    f"{len(claim) - len(missing)} of {len(claim)} claimed words are in both verses")
        judged = claim
    else:
        judged = telling
    if not shared:
        return "NO SHARED WORDS", "a theme link at most"
    if not judged or all(words.count(f) > COMMON for f in judged):
        return "COMMON WORDS ONLY", f"every shared word stands in more than {COMMON} verses"
    if len(judged) == 1:
        n = words.count(judged[0])
        if n <= RARE:
            return "RARE WORD", f"one word, found in only {n} verses"
        return "ONE WORD ONLY", f"one word, found in {n} verses; theme at most"
    n = len(words.together(judged))
    why = f"these {len(judged)} words stand together in {n} verse{'s' if n != 1 else ''}"
    if n <= RARE:
        return "STRONG", why
    if n <= FAIR:
        return "FAIR", why
    return "COMMON PHRASE", why


def check(words, a, b, numbers=()):
    """Test one link and return the answer as a list of text lines."""
    in_a, in_b = words.verses[a], words.verses[b]
    # one row for each family: the number and English it has in each verse
    first_a, first_b = {}, {}
    for family, root, gloss in in_a:
        first_a.setdefault(family, (root, gloss))
    for family, root, gloss in in_b:
        first_b.setdefault(family, (root, gloss))
    shared = [f for f in first_a if f in first_b]
    telling = [f for f in shared if words.count(f) <= COMMON]
    claim = list(dict.fromkeys(words.find_family(n) for n in numbers))

    verdict, why = judge(words, shared, telling, claim)
    lines = ["", f"{ref(a)}  and  {ref(b)}", f"  VERDICT: {verdict}  ({why})"]

    run, which = longest_run([w[0] for w in in_a], [w[0] for w in in_b])
    if run >= 2:
        lines.append("  Order: " + ", ".join(label(first_a[f][0]) for f in which)
                     + f"  stand together in both ({run} words in a row)")
    elif len(shared) >= 2:
        lines.append("  Order: the shared words are scattered, not one phrase")

    lines.append("  Shared words (verses in the Old Testament):" if shared else "  Shared words: none")
    for f in sorted(shared, key=words.count):
        common = "   very common" if words.count(f) > COMMON else ""
        lines.append(f"    {label(first_a[f][0])}: {words.count(f)}{common}")
        lines.append(f"        {ref(a)} '{first_a[f][1]}'   {ref(b)} '{first_b[f][1]}'")
    for number, f in zip(numbers, claim):
        if f not in shared:
            lacking = [ref(k) for k, v in ((a, first_a), (b, first_b)) if f not in v]
            lines.append(f"    claimed {number.upper()} is missing from {' and '.join(lacking)}")

    lines += better_matches(words, a, b, telling, claim)
    return lines


def better_matches(words, a, b, telling, claim):
    """Verses of other books that match the first verse as well as, or better than, the second."""
    if len(claim) >= 2:
        found = sorted(k for k in words.together(claim) if k[0] != a[0] and k != b)
        lines = [f"  Other books with all the claimed words: {len(found)} verses"]
        return lines + ["    " + ", ".join(ref(k) for k in found[:20])] if found else lines

    wanted = {w[0] for w in words.verses[a] if words.count(w[0]) <= COMMON}
    # the score of a verse: the rarity of each word it shares with the first verse
    def score(families):
        return sum(words.weight(f) for f in families)

    candidates = {}
    for f in wanted:
        for key in words.places[f]:
            if key[0] != a[0] and key != b:
                candidates.setdefault(key, []).append(f)
    floor = score(telling)
    better = sorted(((score(fs), key, len(fs)) for key, fs in candidates.items()
                     if len(fs) >= 2 and score(fs) >= floor), key=lambda x: (-x[0], x[1]))
    if not better:
        return ["  No other verse with two or more of these words matches as well."]
    lines = [f"  Verses that match {ref(a)} as well or better ({len(better)}):"]
    for _, key, n in better[:BETTER_SHOWN]:
        lines.append(f"    {ref(key)}  ({n} words shared)")
    return lines


def read_links(path):
    """The links of a --file: (book, ch:vs, book, ch:vs, numbers)."""
    links = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.split("#")[0].strip()
            if not line:
                continue
            parts = [p.split() for p in line.split("|")]
            if len(parts) < 2 or len(parts[0]) != 2 or len(parts[1]) != 2:
                sys.exit(f"{path} line {line_no}: write it as  Hag 1:14 | Zec 4:6 | H5782 H7307")
            links.append((*parts[0], *parts[1], parts[2] if len(parts) > 2 else []))
    return links


def save_report(stem, lines):
    """Save the answer with the standard Word Atlas report head."""
    top = head.ReportHead(
        title="A link between two verses, tested", script=__file__,
        holds="For each pair of verses: a verdict, the Hebrew word families the two share with the "
              "number of verses each stands in, whether they stand in the same order, and other "
              "verses that match as well or better.  The verdict judges wording, not meaning.",
        terms=["family", "content word", "rare word"],
        more_terms=[("STRONG, FAIR, COMMON PHRASE",
                     f"the shared words stand together in {RARE} verses or fewer, in {RARE + 1} to "
                     f"{FAIR}, or in more.  COMMON WORDS ONLY: each is in over {COMMON} verses.")],
        examples=[("link_check.py Hag 1:14 Ezr 1:5 --report", "one link"),
                  ("link_check.py Hag 1:14 Zec 4:6 --words H5782 H7307", "test the claimed words"),
                  ("link_check.py --file links.txt --report", "many links")],
        switches=[("--words NUMBER ...", "the words the link is claimed to rest on"),
                  ("--file FILE", "one link to a line:  Hag 1:14 | Zec 4:6 | H5782 H7307"),
                  ("--report", "save the answer as a report file as well as printing it")],
        built_from=["words.db (TAHOT Hebrew text, written by runs_scan.py)"])
    path = head.report_file(stem, subfolder="word_map")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(top.lines(path) + lines) + "\n")
    print(f"\n(saved as {path})")


def main():
    ap = argparse.ArgumentParser(description="test a link between two verses of the Hebrew Bible")
    ap.add_argument("verses", nargs="*", metavar="BOOK CH:VS", help="e.g. Hag 1:14 Ezr 1:5")
    ap.add_argument("--words", nargs="+", default=[], metavar="NUMBER", help="the claimed Strong's numbers")
    ap.add_argument("--file", help="a file of links, one to a line")
    ap.add_argument("--db", default=os.path.join(HERE, "words.db"), help="the word database")
    ap.add_argument("--report", action="store_true", help="also save the answer as a report file")
    args = ap.parse_args()

    if args.file:
        links = read_links(args.file)
        stem = "map_link_" + os.path.splitext(os.path.basename(args.file))[0]
    elif len(args.verses) == 4:
        links = [(*args.verses, args.words)]
        stem = "map_link_" + "_".join(args.verses).replace(":", "_")
    else:
        ap.error("give two verses (BOOK CH:VS BOOK CH:VS) or --file FILE")

    words = Words(args.db)
    lines = []
    for book_a, cv_a, book_b, cv_b, numbers in links:
        a, b = words.find_verse(book_a, cv_a), words.find_verse(book_b, cv_b)
        lines += check(words, a, b, numbers)
    print("\n".join(lines))
    if args.report:
        save_report(stem, lines)


if __name__ == "__main__":
    main()
