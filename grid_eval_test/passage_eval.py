#!/usr/bin/env python3
"""
Word Atlas - passage evaluation test (step 2 of the grid experiment)
====================================================================

grid_eval.py compares whole chapters.  A chapter is a coarse unit: Joel 2
holds both the locust army and the pouring out of the spirit, and the
two pull in different directions.  This script does the same job with a
smaller unit, the PASSAGE: a window of verses that slides through each
book.

    window   how many verses a passage holds          (default 10)
    step     how far the window moves each time       (default 5)

With the defaults every verse sits in two passages, so a thought that is
cut in half by one window is whole in the next.  A window never crosses
from one book into another, but it does cross chapter lines.

What this script does
---------------------
1. Reads the Strong's roots of every Old Testament verse.
2. Joins the Aramaic roots to their Hebrew cousins (the same bridge and
   the same aramaic_overrides.tsv as grid_eval.py).
3. Cuts the text into passages and gives each a fingerprint, exactly as
   grid_eval.py does for chapters.
4. Compares every passage with every other passage (about 10 million
   pairs) and keeps each passage's closest ones.
5. Works out the order measure for each passage's 40 closest passages.
6. Stores the result in passages.db.

Step 3 additions
----------------
THEMES.  Every theme file in ../themes (the same JSON files the atlas
loads) is read.  A passage holding verses of a theme gets a theme
marker in its fingerprint, as if the theme were one more root.  Two
passages that both sit in "Land and inheritance" then gain score even
when their wording differs.  Core verses count 1, borderline verses
count a half, excluded verses count nothing.  Only the Old Testament
verses of a theme are used here.

ORDER.  For a pair of passages, take the rare roots they share and ask
how many of them come in the same order in both.  Shared roots in the
same order point to one text following another; the same roots in a
jumbled order point only to a shared subject.

FOLDING.  Overlapping windows of one book that all match are shown as
one line (the best of them), so a single echo cannot fill the list.

SETTING ASIDE.  Some roots get in the way: they are exact and fairly
rare, so they score well, but they say little about whether one
passage draws on another.  They are kept in named groups (names,
numbers, divine, speech, calendar, themes) in set_aside.tsv, which can
be edited.  --without names,numbers leaves those groups out of a
lookup: the part of each score they earned is taken away and the list
is ranked by what is left.  Nothing is removed from the data.  The
"common" command lists the roots found in most of a chapter's links,
which is how the next group worth setting aside is found.

NAMES.  Proper names (persons, places and peoples: Pekah, Zion, Egypt)
are told from ordinary words by Strong's dictionary: an entry whose
King James renderings all begin with a capital letter is a name.  The
divine names and titles are not counted as names.  A name is marked
with a star in the lists.  Names are rare and exact, so where two
passages share them they outweigh everything else; --no-names sets
them aside and ranks by what is left.

CHAPTER STARTS.  Besides the sliding windows, a window is begun at the
first verse of every chapter, so that something which opens a chapter
(the vision of Isaiah 6) is not only seen joined to the end of the
chapter before.

SHADOW.  The number in square brackets after each shared root is its
Bible-scale shadow from atlas.db.  It is shown, not scored: a link that
rests on large-shadow words ('king', 'house') is a weaker sign than one
that rests on small-shadow words ('cankerworm').

Nothing in atlas.db is changed.  All output goes into this folder.

Handing it to other people
--------------------------
"pack" makes dist/PassageBrowser.zip.  It holds one program, one data
file and a short README:

    passage_browser.py   the window, with the reading code copied into it
    passages.db          the data, without its indexes (they are bulky)
    README.txt           how to start it

The program makes the indexes itself the first time it is started.

Usage (from the grid_eval_test folder)
--------------------------------------
    python3 passage_eval.py build                      from ../atlas.db, window 10, step 5
    python3 passage_eval.py build --window 8 --step 4
    python3 passage_eval.py build --source ../strongs_export.tsv.gz
    python3 passage_eval.py show "Joel 2:28"           passages closest to the one around that verse
    python3 passage_eval.py show "Joel 2:28" --outside   only passages in other books
    python3 passage_eval.py show "Joel 2:28" --adjusted  ranked by the adjusted score
    python3 passage_eval.py show "Joel 2:28" --ordered   ranked by the score with the order bonus
    python3 passage_eval.py show "Isaiah 7:1" --without names   set proper names aside
    python3 passage_eval.py chapter "Isaiah 6" --without names,numbers,speech
    python3 passage_eval.py common "Isaiah 6"          the roots found in most of its links
    python3 passage_eval.py groups                     the groups and how many roots each holds
    python3 passage_eval.py pack                       make dist/PassageBrowser.zip to hand out
    python3 passage_eval.py to-results FILE            write the passage data into a copy of a
                                                       Word Atlas results file, as grid_ tables
    python3 passage_eval.py show "Joel 2:28" --text    print the verses of each passage found
    python3 passage_eval.py chapter "Joel 2"           each passage of a chapter with its best links
    python3 passage_eval.py pair "Joel 2:13" "Jonah 4:2"   every root two passages share
    python3 passage_eval.py build --themes off         leave the theme files out
    python3 passage_eval.py build --theme-weight 3     give themes more say (default 2)
    python3 passage_eval.py build --light 25           call the lightest 25 in 100 light
    python3 passage_eval.py build --chapter-starts off   sliding windows only

Fixed vocabulary used here (the rest is in grid_eval.py)
--------------------------------------------------------
    passage    a window of verses, named by its first and last verse
    kept       how many of each passage's closest passages are stored (150)
    overlap    two passages of one book that share verses; never listed
               as each other's links, since they would always come first
    theme marker  a made-up root (T:land_inheritance) carried by every
               passage that holds verses of a theme
    rare root  a root found in no more than 1 passage in 20
    order      written 5/6: of 6 rare roots two passages share, 5 keep the
               same order in both (each root placed where it first appears)
    ordered    the score raised by up to a half when the order is better
               than chance; needs at least 5 shared rare roots
    name       a proper name of a person, place or people, marked *
    group      a named set of roots that can be set aside together
    set aside  left out of one lookup: the roots' part of each score is
               taken away, and they are not listed among the shared roots
    shadow     a root's Bible-scale shadow from atlas.db, shown in [ ]
    light      a root whose shadow is in the lightest third of the
               shadows as they are met in the text (each root counted once
               per passage holding it); the cutoff is printed by the build
    light count  written 4/6: of the 6 strongest shared roots, 4 are light.
               A link made mostly of light roots rests on uncommon words;
               one with few light roots rests on words found everywhere
               ('trumpet', 'wall') and is more likely a shared subject
               than an echo.  Shown, not scored.

One limit to know: only the 150 closest passages by score are kept for
each passage, so the --adjusted ranking is a re-ordering of those 150,
not of all 4,600.

Only the Python standard library is used, so no venv is needed.

Author: Andrew Hopkins (with Claude)
"""

import bisect
import csv
import shutil
import zipfile
import glob
import gzip
import heapq
import json
import math
import os
import re
import sqlite3
import sys
import time
from array import array
from collections import Counter, defaultdict

# The chapter script supplies the shared parts: the corpus, the Aramaic
# bridge, the fingerprints and the reading of Strong's numbers
# The reading side lives in its own file so the browser can be handed
# out without the build code
from passage_reader import (CHAPTER_LINKS, CHAPTER_REFERENCE, INDEXES, REFERENCE, THEME_PREFIX,
                            DataProblem, Find, PassageReader)
from grid_eval import (DEFAULT_SOURCE, OLD_TESTAMENT_BOOKS, STRONGS_CSV, STRONGS_PATTERN,
                       AtlasDbLoader, Corpus, Fingerprinter, GridEvalApp)

HERE = os.path.dirname(os.path.abspath(__file__))
PASSAGES_DB = os.path.join(HERE, "passages.db")
# Where the packed copy for other people is put
DIST_FOLDER = os.path.join(HERE, "dist")
PACK_NAME = "PassageBrowser"
ATTRIBUTION = os.path.join(os.path.dirname(HERE), "ATTRIBUTION.md")
SET_ASIDE_TSV = os.path.join(HERE, "set_aside.tsv")
THEMES_DIR = os.path.join(os.path.dirname(HERE), "themes")

# What each role of a theme verse counts for
ROLE_WEIGHT = {"core": 1.0, "borderline": 0.5}

# The book codes theme files use, Old Testament only, in Bible order.
# A code is matched to a book name by its place in this list.
BOOK_CODES = ["Gen", "Exo", "Lev", "Num", "Deu", "Jos", "Jdg", "Rut", "1Sa", "2Sa", "1Ki", "2Ki",
              "1Ch", "2Ch", "Ezr", "Neh", "Est", "Job", "Psa", "Pro", "Ecc", "Son", "Isa", "Jer",
              "Lam", "Ezk", "Dan", "Hos", "Joe", "Amo", "Oba", "Jon", "Mic", "Nah", "Hab", "Zep",
              "Hag", "Zec", "Mal"]
BOOK_ALIASES = {"Sng": "Son", "Sos": "Son", "Sol": "Son", "Eze": "Ezk", "Zph": "Zep", "Jol": "Joe"}

# Divine names and titles: capitalised in the dictionary, but not
# counted as proper names here
DIVINE = {"H136", "H410", "H426", "H430", "H433", "H3050", "H3068", "H3069", "H5945", "H7706"}

# A theme marker's rarity is capped at this, the rarity of a root found
# in about 1 passage in 20
THEME_RARITY_CAP = 3.0

# A root is "light" when its shadow falls in the lightest part of the
# shadows as they are met in the text: each root is counted once for
# every passage that holds it, so a common root weighs more in the
# ranking than a root found twice.  33 = the lightest third.
LIGHT_PERCENTILE = 33

# The parts of the Old Testament, by the place of the last book in each
SECTIONS = [(5, "Law"), (17, "History"), (22, "Poetry"), (27, "Major prophets"),
            (39, "Minor prophets")]


def section_of(order_index):
    """The part of the Old Testament a book belongs to, by its place."""
    for last, name in SECTIONS:
        if order_index <= last:
            return name
    return ""


# The order measure
ORDER_TOP = 40              # worked out for each passage's 40 closest passages
ORDER_RARE_SHARE = 0.05     # a rare root is in no more than this share of passages
ORDER_MIN_ROOTS = 5         # fewer shared rare roots than this earn no bonus
ORDER_BONUS = 0.5           # the most the order can add to a score
# How many of n things keep their order by pure chance (the average
# longest rising run of a shuffled list), for n = 0..8
CHANCE_RUN = [0, 1.0, 1.5, 2.0, 2.42, 2.79, 3.14, 3.47, 3.77]

# How many of each passage's closest passages are stored
KEPT = 150



# =============================================================================
# Reading the verses
# =============================================================================

class Verse:
    """One verse: where it is, its text, and its roots with their English."""

    def __init__(self, book, chapter, number, text=""):
        self.book = book
        self.chapter = chapter
        self.number = number
        self.text = text
        self.roots = []             # [(strongs number, english word)] in order

    @property
    def reference(self):
        return f"{self.book} {self.chapter}:{self.number}"


class AtlasVerseLoader:
    """Reads every Old Testament verse and its roots from atlas.db."""

    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.shadows = {}           # root -> shadow, filled by load()

    def load(self):
        # Read-only, so the experiment can never alter the atlas
        db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True)
        verses, by_id = [], {}
        for verse_id, book, chapter, number, text in db.execute("""
                SELECT v.verse_id, v.book, v.chapter, v.verse, v.text
                FROM verses v JOIN books b ON b.book = v.book
                WHERE b.testament = 'Old'
                ORDER BY b.order_index, v.chapter, v.verse"""):
            verse = Verse(book, chapter, number, text or "")
            verses.append(verse)
            by_id[verse_id] = verse
        for verse_id, surface, root, strongs in db.execute("""
                SELECT t.verse_id, t.surface, t.root, t.strongs
                FROM tokens t WHERE t.is_stop = 0
                ORDER BY t.verse_id, t.position"""):
            verse = by_id.get(verse_id)
            if verse is None:
                continue            # a New Testament verse
            number = AtlasDbLoader.strongs_number(root, strongs)
            if number:
                verse.roots.append((number, surface))
        # Each root's Bible-scale shadow, for display beside shared roots
        try:
            self.shadows = {root: shadow for root, shadow in
                            db.execute("SELECT root, shadow FROM words") if shadow is not None}
        except sqlite3.Error:
            self.shadows = {}
        db.close()
        return verses


class ExportVerseLoader:
    """Reads every Old Testament verse and its roots from strongs_export.tsv.gz."""

    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.shadows = {}           # the export file carries no shadows

    def load(self):
        verses, by_key, book_order = [], {}, []
        with gzip.open(self.path, "rt", encoding="utf-8") as lines:
            for line in lines:
                parts = line.rstrip("\n").split("\t")
                if parts[0] == "T":
                    # A text line: one per verse, in Bible order
                    if parts[1] not in book_order:
                        book_order.append(parts[1])
                    if len(book_order) <= OLD_TESTAMENT_BOOKS:
                        verse = Verse(parts[1], int(parts[2]), int(parts[3]), parts[4])
                        verses.append(verse)
                        by_key[(verse.book, verse.chapter, verse.number)] = verse
                elif parts[0] == "S" and len(parts) >= 6:
                    # A tag line: one Strong's number placed on a word
                    verse = by_key.get((parts[1], int(parts[2]), int(parts[3])))
                    if verse is not None and STRONGS_PATTERN.fullmatch(parts[5]):
                        verse.roots.append((parts[5], parts[7] if len(parts) > 7 else ""))
        return verses


# =============================================================================
# Cutting the text into passages
# =============================================================================

class Passage:
    """A window of verses inside one book."""

    def __init__(self, position, verses, first_index):
        self.position = position            # its number in Bible order
        self.verses = verses                # the Verse objects it holds
        self.first_index = first_index      # where its first verse sits in the book
        self.book = verses[0].book

    @property
    def label(self):
        """Named by first and last verse, e.g. 'Joel 2:26-3:3' or 'Joel 2:1-10'."""
        first, last = self.verses[0], self.verses[-1]
        if first.chapter == last.chapter:
            return f"{self.book} {first.chapter}:{first.number}-{last.number}"
        return f"{self.book} {first.chapter}:{first.number}-{last.chapter}:{last.number}"


class PassageCutter:
    """Slides a window through each book and returns the passages."""

    def __init__(self, window, step, chapter_starts=True):
        self.window = window
        self.step = step
        self.chapter_starts = chapter_starts

    def starts(self, book_verses):
        """Where in a book each passage begins."""
        count = len(book_verses)
        last = max(0, count - self.window)      # the latest place a full window fits
        # The sliding windows, and one flush with the end of the book so
        # the last verses are never left out
        found = set(range(0, last + 1, self.step))
        found.add(last)
        if self.chapter_starts:
            # A window from the first verse of every chapter.  Near the
            # end of a book it is pulled back so it is still a full window.
            for index, verse in enumerate(book_verses):
                if verse.number == 1 or (index and book_verses[index - 1].chapter != verse.chapter):
                    found.add(min(index, last))
        return sorted(found)

    def cut(self, verses):
        # Group the verses by book, keeping Bible order
        books = defaultdict(list)
        for verse in verses:
            books[verse.book].append(verse)
        passages = []
        for book_verses in books.values():
            for start in self.starts(book_verses):
                passages.append(Passage(len(passages), book_verses[start:start + self.window],
                                        start))
        return passages

    def overlap(self, a, b):
        """True when two passages share at least one verse."""
        return a.book == b.book and abs(a.first_index - b.first_index) < self.window


# =============================================================================
# Proper names
# =============================================================================

class NameFinder:
    """
    Says which Strong's numbers are proper names, by reading the King
    James renderings in Strong's dictionary: Pekah's entry reads
    "Pekah." while a common word's reads "chief, father, principal."
    """

    # Notes inside a rendering that are not part of the wording
    NOTES = re.compile(r"\[[^\]]*\]|\([^)]*\)|Compare .*$")

    def __init__(self):
        self.names = set()

    def load(self, source):
        """Read the renderings from atlas.db's lexicon table if it is
        there, otherwise from the strongs.csv file."""
        rows = []
        if not source.endswith(".gz"):
            db = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
            try:
                rows = db.execute("SELECT number, kjv_def FROM lexicon "
                                  "WHERE number LIKE 'H%'").fetchall()
            except sqlite3.Error:
                rows = []
            db.close()
        if not rows and os.path.exists(STRONGS_CSV):
            with open(STRONGS_CSV, encoding="utf-8", newline="") as f:
                rows = [(r["lemma"], r["kjv_def"]) for r in csv.DictReader(f)
                        if r["lemma"].startswith("H")]
        self.names = {number for number, renderings in rows
                      if number not in DIVINE and self.is_name(renderings)}
        return self

    @classmethod
    def is_name(cls, renderings):
        """True when every rendering begins with a capital letter."""
        cleaned = cls.NOTES.sub("", renderings or "")
        parts = [part.strip(" .;:") for part in re.split(r"[,;]", cleaned)]
        parts = [part for part in parts if part]
        return bool(parts) and all(part[0].isupper() for part in parts)


# =============================================================================
# Groups of roots that can be set aside
# =============================================================================

class SetAside:
    """
    Puts each root in at most one group.  The hand-made groups come
    from set_aside.tsv, the names from Strong's dictionary, and the
    theme markers form a group of their own.
    """

    def __init__(self, path):
        self.path = path
        self.group_of = {}          # root -> group name

    def load(self, names):
        # The names first, so that a line in the file can overrule them
        for root in names:
            self.group_of[root] = "names"
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for line in f:
                    parts = line.rstrip("\n").split("\t")
                    # Skip comments, the heading line and anything malformed
                    if line.startswith("#") or len(parts) < 2:
                        continue
                    group, root = parts[0].strip().lower(), parts[1].strip()
                    if not group or not STRONGS_PATTERN.fullmatch(root):
                        continue
                    if group == "keep":
                        self.group_of.pop(root, None)   # never set this root aside
                    else:
                        self.group_of[root] = group
        return self

    def group(self, root):
        """The group a root belongs to, or '' when it belongs to none."""
        if root.startswith(THEME_PREFIX):
            return "themes"
        return self.group_of.get(root, "")


# =============================================================================
# Themes: hand-made verse sets as extra weight
# =============================================================================

class ThemeLoader:
    """
    Reads the theme files (themes/*.json, schema version 1) and says
    which verses of the text each theme holds, and how much each counts.
    """

    def __init__(self, folder):
        self.folder = folder
        self.themes = {}            # theme id -> (name, {verse index: weight})
        self.skipped = Counter()    # theme id -> verses not in the Old Testament text

    def load(self, verses):
        # Book names in Bible order, so a code can be matched by place
        names = []
        for verse in verses:
            if not names or names[-1] != verse.book:
                names.append(verse.book)
        name_of = dict(zip(BOOK_CODES, names))
        index_of = {(v.book, v.chapter, v.number): i for i, v in enumerate(verses)}
        for path in sorted(glob.glob(os.path.join(self.folder, "*.json"))):
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                theme_id = data["theme"]["id"]
                name = data["theme"].get("name") or theme_id
            except (OSError, ValueError, KeyError, TypeError):
                print(f"  could not read {os.path.basename(path)}; left out")
                continue
            weights = {}
            for row in data.get("verses", []):
                weight = ROLE_WEIGHT.get(row.get("role"))
                if weight is None:
                    continue        # an excluded verse never counts
                code = BOOK_ALIASES.get(row.get("book"), row.get("book"))
                index = index_of.get((name_of.get(code), row.get("chapter"), row.get("verse")))
                if index is None:
                    self.skipped[theme_id] += 1     # New Testament, or not matched
                else:
                    weights[index] = weight
            self.themes[theme_id] = (name, weights)
        return self

    def mark(self, passages, verse_index, corpus):
        """Add each theme's marker to the passages that hold its verses."""
        for theme_id, (name, weights) in self.themes.items():
            marker = THEME_PREFIX + theme_id
            touched = 0
            for passage in passages:
                total = sum(weights.get(verse_index[id(v)], 0.0) for v in passage.verses)
                if total > 0:
                    corpus.counts[passage.position][marker] = total
                    touched += 1
            corpus.gloss_votes[marker]["theme: " + name.lower()] += 1
            print(f"  {theme_id}: {len(weights)} Old Testament verses in {touched} passages"
                  + (f" ({self.skipped[theme_id]} verses outside the Old Testament left out)"
                     if self.skipped[theme_id] else ""))


class ThemedFingerprinter(Fingerprinter):
    """The ordinary fingerprints, with theme markers given extra say."""

    def __init__(self, corpus, theme_weight):
        super().__init__(corpus)
        self.theme_weight = theme_weight

    def boost(self, root):
        """
        Ordinary roots are left alone.  A theme marker is multiplied by
        the theme weight, but its rarity is capped first: a theme found
        in only a dozen passages would otherwise count as an extremely
        rare root and swamp every real word the passages share.  With
        the cap, a small theme and a large one have about the same say.
        """
        if not root.startswith(THEME_PREFIX):
            return 1.0
        rarity = math.log(len(self.corpus.counts) / self.chapters_holding[root])
        return self.theme_weight * min(1.0, THEME_RARITY_CAP / rarity)


# =============================================================================
# The order measure
# =============================================================================

class OrderScorer:
    """
    For two passages: of the rare roots they share, how many come in the
    same order in both.  Each root is placed where it first appears.
    """

    def __init__(self, sequences, passages_holding, passage_count):
        # sequences: for each passage, its roots in reading order
        limit = max(2, int(passage_count * ORDER_RARE_SHARE))
        self.first_seen = []        # per passage: {rare root: place of first appearance}
        for sequence in sequences:
            places = {}
            for place, root in enumerate(sequence):
                if root not in places and 2 <= passages_holding.get(root, 0) <= limit:
                    places[root] = place
            self.first_seen.append(places)

    def measure(self, a, b):
        """Returns (shared rare roots, how many keep their order)."""
        places_a, places_b = self.first_seen[a], self.first_seen[b]
        if len(places_b) < len(places_a):
            places_a, places_b = places_b, places_a
        shared = [(place, places_b[root]) for root, place in places_a.items() if root in places_b]
        if len(shared) < 2:
            return len(shared), len(shared)
        # Put them in the first passage's order, then find the longest
        # run that also rises in the second passage's order
        shared.sort()
        tails = []
        for _, place_b in shared:
            spot = bisect.bisect_left(tails, place_b)
            if spot == len(tails):
                tails.append(place_b)
            else:
                tails[spot] = place_b
        return len(shared), len(tails)

    @staticmethod
    def bonus(count, run):
        """
        The share of the full bonus an order earns, 0 to 1: how far the
        run stands above what chance gives, out of how far it could.
        """
        if count < ORDER_MIN_ROOTS:
            return 0.0
        chance = CHANCE_RUN[count] if count < len(CHANCE_RUN) else 2 * math.sqrt(count) - 1.9
        return max(0.0, (run - chance) / (count - chance))


# =============================================================================
# Comparing every passage with every other
# =============================================================================

class PassageGrid:
    """
    The score of every passage against every other.  The full table is
    held only while it is being worked out; what is kept is each
    passage's average score and its closest passages.
    """

    def __init__(self, vectors, passages, cutter):
        self.vectors = vectors
        self.passages = passages
        self.cutter = cutter
        self.size = len(vectors)
        self.mean = [0.0] * self.size       # each passage's average score
        self.grand_mean = 0.0
        self.closest = []                   # per passage: [(score, other position)]
        self.order = {}                     # (a, b) -> (shared rare roots, kept order)

    def measure_order(self, scorer):
        """Work out the order measure for each passage's closest passages."""
        cache = {}
        for a, found in enumerate(self.closest):
            for _, b in found[:ORDER_TOP]:
                key = (a, b) if a < b else (b, a)
                if key not in cache:
                    cache[key] = scorer.measure(*key)
                self.order[(a, b)] = cache[key]
        return self

    def build(self):
        size = self.size
        # One row of single-precision numbers per passage (about 4 bytes a pair)
        rows = [array("f", bytes(4 * size)) for _ in range(size)]
        # For each root, the passages that hold it and their weights
        holders = defaultdict(list)
        for position, vector in enumerate(self.vectors):
            for root, weight in vector.items():
                holders[root].append((position, weight))
        # Every pair of passages sharing a root gains weight x weight.
        # Only the upper half is filled here (b after a).
        for entries in holders.values():
            for i, (a, weight_a) in enumerate(entries):
                row = rows[a]
                for b, weight_b in entries[i + 1:]:
                    row[b] += weight_a * weight_b
        # Mirror to the lower half so each row is complete
        for a in range(size):
            row = rows[a]
            for b in range(a + 1, size):
                rows[b][a] = row[b]
        # Averages, then each passage's closest passages (overlaps left out)
        for a in range(size):
            self.mean[a] = sum(rows[a]) / (size - 1)
        self.grand_mean = sum(self.mean) / size
        passages, overlap = self.passages, self.cutter.overlap
        for a in range(size):
            row = rows[a]
            best = heapq.nlargest(KEPT + 6, range(size), key=row.__getitem__)
            self.closest.append([(row[b], b) for b in best
                                 if b != a and row[b] > 0
                                 and not overlap(passages[a], passages[b])][:KEPT])
        return self

    def adjusted(self, a, b, score):
        """The score with both passages' own averages taken away."""
        return score - self.mean[a] - self.mean[b] + self.grand_mean


# =============================================================================
# Writing passages.db
# =============================================================================

class PassageStore:
    """Writes the passages, their fingerprints and their links to SQLite."""

    # No indexes are made here: passage_reader.py makes them the first
    # time the data is opened, so a packed copy can travel without them
    SCHEMA = """
    CREATE TABLE settings     (key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE passages     (id INTEGER PRIMARY KEY, book TEXT, label TEXT, mean_score REAL);
    CREATE TABLE verses       (book TEXT, chapter INTEGER, verse INTEGER, book_index INTEGER,
                               text TEXT);
    CREATE TABLE passage_span (passage_id INTEGER PRIMARY KEY, book TEXT,
                               first_index INTEGER, last_index INTEGER);
    CREATE TABLE roots        (root TEXT, gloss TEXT, passages_holding INTEGER,
                               shadow REAL, grp TEXT);
    CREATE TABLE books        (book TEXT, order_index INTEGER, section TEXT);
    CREATE TABLE verse_words  (book TEXT, book_index INTEGER, root TEXT, surface TEXT);
    CREATE TABLE aramaic      (aramaic TEXT, hebrew TEXT);
    CREATE TABLE fingerprints (passage_id INTEGER, root TEXT, weight REAL);
    CREATE TABLE links        (a INTEGER, b INTEGER, score REAL, adjusted REAL,
                               order_roots INTEGER, order_kept INTEGER, ordered REAL);
    """

    def __init__(self, path):
        self.path = path

    @staticmethod
    def percentile(weighted, share):
        """
        The shadow below which the given share (0-100) of the roots fall,
        where weighted is a list of (shadow, passages holding the root)
        and each root counts once per passage holding it.
        """
        ordered = sorted(weighted)
        if not ordered:
            return None
        target = sum(holding for _, holding in ordered) * share / 100
        running = 0
        for shadow, holding in ordered:
            running += holding
            if running >= target:
                return shadow
        return ordered[-1][0]

    def write(self, source_name, cutter, verses, passages, corpus, fingerprinter, grid,
              aramaic_note, themes_note, shadows, seconds, light_percentile=LIGHT_PERCENTILE,
              set_aside=None, aramaic=None):
        set_aside = set_aside or SetAside("")
        # The shadows of the roots that can link two passages, for the light cutoff
        used = [(shadows[root], holding)
                for root, holding in fingerprinter.chapters_holding.items()
                if holding >= 2 and root in shadows]
        cutoff = self.percentile(used, light_percentile)
        if cutoff is None:
            print("  no shadows in this source, so no light count")
        else:
            marks = ", ".join(f"{share}%: {self.percentile(used, share):.0f}"
                              for share in (10, 25, 50, 75))
            print(f"  shadows of {len(used):,} roots as met in the text ({marks})")
            print(f"  light = shadow of {cutoff:.0f} or less (lightest {light_percentile:g} in 100)")
        if os.path.exists(self.path):
            os.remove(self.path)
        db = sqlite3.connect(self.path)
        db.executescript(self.SCHEMA)
        db.executemany("INSERT INTO settings VALUES (?,?)", [
            ("source", source_name),
            ("built", time.strftime("%Y-%m-%d %H:%M:%S")),
            ("window", str(cutter.window)),
            ("step", str(cutter.step)),
            ("passages", str(len(passages))),
            ("kept", str(KEPT)),
            ("aramaic", aramaic_note),
            ("themes", themes_note),
            ("light_cutoff", "" if cutoff is None else f"{cutoff:.4f}"),
            ("light_percentile", f"{light_percentile:g}"),
            ("order_min_roots", str(ORDER_MIN_ROOTS)),
            ("chapter_starts", "on" if cutter.chapter_starts else "off"),
            ("groups", ",".join(sorted({set_aside.group(root)
                                        for root in fingerprinter.chapters_holding} - {""}))),
            ("build_seconds", f"{seconds:.1f}"),
        ])
        # Each verse with its place in its book, so a passage's verses
        # can be read back as a simple range
        counter = Counter()
        rows = []
        for verse in verses:
            rows.append((verse.book, verse.chapter, verse.number, counter[verse.book], verse.text))
            counter[verse.book] += 1
        db.executemany("INSERT INTO verses VALUES (?,?,?,?,?)", rows)
        # Every tagged word with its root, so the browser can mark the
        # words two passages share (rows and verses run side by side)
        db.executemany("INSERT INTO verse_words VALUES (?,?,?,?)", (
            (row[0], row[3], root, surface)
            for row, verse in zip(rows, verses) for root, surface in verse.roots if surface))
        # The Aramaic roots that were counted as Hebrew ones, so that a
        # results file can read its own untouched tags the same way
        db.executemany("INSERT INTO aramaic VALUES (?,?)", sorted((aramaic or {}).items()))
        # The books in Bible order, each with the section it belongs to
        order = []
        for verse in verses:
            if not order or order[-1] != verse.book:
                order.append(verse.book)
        db.executemany("INSERT INTO books VALUES (?,?,?)", [
            (book, index + 1, section_of(index + 1)) for index, book in enumerate(order)])
        db.executemany("INSERT INTO passages VALUES (?,?,?,?)", [
            (p.position, p.book, p.label, grid.mean[p.position]) for p in passages])
        db.executemany("INSERT INTO passage_span VALUES (?,?,?,?)", [
            (p.position, p.book, p.first_index, p.first_index + len(p.verses) - 1)
            for p in passages])
        db.executemany("INSERT INTO roots VALUES (?,?,?,?,?)", [
            (root, corpus.gloss(root), holding, shadows.get(root), set_aside.group(root))
            for root, holding in fingerprinter.chapters_holding.items()])
        db.executemany("INSERT INTO fingerprints VALUES (?,?,?)", (
            (position, root, weight)
            for position, vector in enumerate(fingerprinter.vectors)
            for root, weight in vector.items()))
        db.executemany("INSERT INTO links VALUES (?,?,?,?,?,?,?)", self.link_rows(grid))
        db.commit()
        db.close()


    @staticmethod
    def link_rows(grid):
        """One row per stored link, with the order measure where it was worked out."""
        for a, found in enumerate(grid.closest):
            for score, b in found:
                count, run = grid.order.get((a, b), (None, None))
                # Outside the closest 40 the order was not measured, so
                # the ordered score is simply the score
                ordered = score if count is None else \
                    score * (1 + ORDER_BONUS * OrderScorer.bonus(count, run))
                yield (a, b, score, grid.adjusted(a, b, score), count, run, ordered)


# =============================================================================
# Writing the passage data into a Word Atlas results file
# =============================================================================

class GridResultsWriter:
    """
    Copies the passage data from passages.db into a Word Atlas results
    file (the file the Reader opens), as tables with the prefix grid_.

    The results file already has a table called "passages" (the named
    passages), hence the prefix.  It also already has the King James
    text with its Strong's tags (kjv_books, kjv_verses, kjv_tags), so
    the verses and their words are NOT copied: grid_verse_place only
    says where each of those verses sits, and passage_reader.py reads
    the text from the tables that are there.

    The indexes are made here, at once, so that a program reading the
    file never has to write to it.

    write() takes an open connection, so atlas_pack.py can call it on
    the copy it is packing, the same way it writes the themes.
    """

    SCHEMA = """
    CREATE TABLE grid_settings     (key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE grid_passages     (id INTEGER PRIMARY KEY, book TEXT, label TEXT, mean_score REAL);
    CREATE TABLE grid_span         (passage_id INTEGER PRIMARY KEY, book TEXT,
                                    first_index INTEGER, last_index INTEGER);
    CREATE TABLE grid_roots        (root TEXT PRIMARY KEY, gloss TEXT, passages_holding INTEGER,
                                    shadow REAL, grp TEXT);
    CREATE TABLE grid_books        (book TEXT PRIMARY KEY, order_index INTEGER, section TEXT);
    CREATE TABLE grid_fingerprints (passage_id INTEGER, root TEXT, weight REAL,
                                    PRIMARY KEY (passage_id, root)) WITHOUT ROWID;
    CREATE TABLE grid_links        (a INTEGER, b INTEGER, score REAL, adjusted REAL,
                                    order_roots INTEGER, order_kept INTEGER, ordered REAL,
                                    PRIMARY KEY (a, b)) WITHOUT ROWID;
    CREATE TABLE grid_verse_place  (verse_id INTEGER PRIMARY KEY, book TEXT, book_index INTEGER);
    CREATE TABLE grid_aramaic      (aramaic TEXT PRIMARY KEY, hebrew TEXT);
    CREATE INDEX idx_grid_span_book   ON grid_span (book, first_index);
    CREATE INDEX idx_grid_verse_place ON grid_verse_place (book, book_index);
    """

    # What each table and column holds, in plain words, for the results
    # file's schema_notes table: (table, column, meaning, units)
    NOTES = [
        ("grid_settings", "", "The passage grid: how it was built (window, step, groups, light cutoff).", ""),
        ("grid_settings", "key", "The setting's name.", "text"),
        ("grid_settings", "value", "Its value.", "text"),
        ("grid_passages", "", "The passage grid: one row per passage, a window of verses inside one book.", ""),
        ("grid_passages", "id", "The passage's number, in Bible order.", "integer"),
        ("grid_passages", "book", "The book it lies in.", "book name"),
        ("grid_passages", "label", "Its first and last verse, as a reader writes it (Joel 2:1-10).", "text"),
        ("grid_passages", "mean_score", "Its average score against every other passage.", "0 to 1"),
        ("grid_span", "", "The passage grid: where each passage lies in its book.", ""),
        ("grid_span", "passage_id", "The passage (grid_passages.id).", "integer"),
        ("grid_span", "book", "The book.", "book name"),
        ("grid_span", "first_index", "The place in the book of its first verse (grid_verse_place.book_index).", "integer"),
        ("grid_span", "last_index", "The place in the book of its last verse.", "integer"),
        ("grid_roots", "", "The passage grid: one row per root that can link two passages.", ""),
        ("grid_roots", "root", "The Strong's number, or T:name for a theme marker.", "text"),
        ("grid_roots", "gloss", "The commonest King James word for it.", "text"),
        ("grid_roots", "passages_holding", "How many passages hold it.", "count"),
        ("grid_roots", "shadow", "Its Bible-scale shadow from the atlas; empty for a very rare root.", "number"),
        ("grid_roots", "grp", "The group it can be set aside with (names, numbers ...), or empty.", "text"),
        ("grid_books", "", "The passage grid: the books it covers, in order, with their part of the Old Testament.", ""),
        ("grid_books", "book", "The book.", "book name"),
        ("grid_books", "order_index", "Its place in the canon (kjv_books.book_num).", "book number"),
        ("grid_books", "section", "Law, History, Poetry, Major prophets or Minor prophets.", "text"),
        ("grid_fingerprints", "", "The passage grid: each passage's roots with their weights.", ""),
        ("grid_fingerprints", "passage_id", "The passage (grid_passages.id).", "integer"),
        ("grid_fingerprints", "root", "The root (grid_roots.root).", "text"),
        ("grid_fingerprints", "weight", "Its weight in the passage; rare roots weigh more. Each passage's weights have length 1.", "number"),
        ("grid_links", "", "The passage grid: each passage's closest passages, worked out ahead of time.", ""),
        ("grid_links", "a", "The passage looked at (grid_passages.id).", "integer"),
        ("grid_links", "b", "A passage close to it.", "integer"),
        ("grid_links", "score", "How alike the two fingerprints are.", "0 to 1"),
        ("grid_links", "adjusted", "The score with each passage's own average taken away.", "number"),
        ("grid_links", "order_roots", "The rare roots the two share; empty where order was not measured.", "count"),
        ("grid_links", "order_kept", "How many of those come in the same order in both.", "count"),
        ("grid_links", "ordered", "The score raised by up to a half for order better than chance.", "number"),
        ("grid_verse_place", "", "The passage grid: where each Old Testament verse sits in its book.", ""),
        ("grid_verse_place", "verse_id", "The verse (kjv_verses.verse_id).", "integer"),
        ("grid_verse_place", "book", "The book.", "book name"),
        ("grid_verse_place", "book_index", "Its place in the book, counting from 0.", "integer"),
        ("grid_aramaic", "", "The passage grid: Aramaic roots counted as their Hebrew cousins.", ""),
        ("grid_aramaic", "aramaic", "The Aramaic Strong's number.", "text"),
        ("grid_aramaic", "hebrew", "The Hebrew number it is counted as.", "text"),
    ]

    TABLES = ["grid_settings", "grid_passages", "grid_span", "grid_roots", "grid_books",
              "grid_fingerprints", "grid_links", "grid_verse_place", "grid_aramaic"]

    def __init__(self, passages_path):
        self.passages_path = passages_path

    @staticmethod
    def has_table(db, name):
        return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                               (name,)).fetchone())

    def write(self, db):
        """Write the grid_ tables into the open results file.  Returns {table: rows}."""
        for needed in ("kjv_books", "kjv_verses", "kjv_tags"):
            if not self.has_table(db, needed):
                raise DataProblem(f"The results file has no {needed} table: the passage data reads "
                                  f"the King James text from it, so it goes into a packed copy only.")
        source = sqlite3.connect("file:" + self.passages_path.replace("\\", "/") + "?mode=ro", uri=True)
        try:
            if not self.has_table(source, "aramaic"):
                raise DataProblem("passages.db is from an older build. Run:  python3 passage_eval.py build")
            # Replace whatever an earlier pack left
            for table in self.TABLES:
                db.execute(f"DROP TABLE IF EXISTS {table}")
            db.executescript(self.SCHEMA)
            # The tables that are copied as they stand
            for target, query in (
                    ("grid_settings", "SELECT key, value FROM settings"),
                    ("grid_passages", "SELECT id, book, label, mean_score FROM passages"),
                    ("grid_span", "SELECT passage_id, book, first_index, last_index FROM passage_span"),
                    ("grid_roots", "SELECT root, gloss, passages_holding, shadow, grp FROM roots"),
                    ("grid_books", "SELECT book, order_index, section FROM books"),
                    ("grid_fingerprints", "SELECT passage_id, root, weight FROM fingerprints "
                                          "ORDER BY passage_id, root"),
                    ("grid_links", "SELECT a, b, score, adjusted, order_roots, order_kept, ordered "
                                   "FROM links ORDER BY a, b"),
                    ("grid_aramaic", "SELECT aramaic, hebrew FROM aramaic")):
                rows = source.execute(query)
                marks = ",".join("?" * len(rows.description))
                db.executemany(f"INSERT INTO {target} VALUES ({marks})", rows)
            self.place_verses(source, db)
        finally:
            source.close()
        # Say in the results file's own notes what the new tables hold
        if self.has_table(db, "schema_notes"):
            db.executemany("INSERT OR REPLACE INTO schema_notes VALUES (?, ?, ?, ?)", self.NOTES)
        db.commit()
        return {table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in self.TABLES}

    @staticmethod
    def place_verses(source, db):
        """
        Fill grid_verse_place: for each verse of the passage data, the
        verse of the results file that is the same book, chapter and
        verse.  The two files number their verses separately, so they
        are matched by reference, never by number.
        """
        number_of = {(book_num, chapter, verse): verse_id for verse_id, book_num, chapter, verse
                     in db.execute("SELECT verse_id, book_num, chapter, verse FROM kjv_verses")}
        rows, missing = [], []
        for book, order_index, chapter, verse, book_index in source.execute("""
                SELECT v.book, b.order_index, v.chapter, v.verse, v.book_index
                FROM verses v JOIN books b ON b.book = v.book"""):
            verse_id = number_of.get((order_index, chapter, verse))
            if verse_id is None:
                missing.append(f"{book} {chapter}:{verse}")
            else:
                rows.append((verse_id, book, book_index))
        if missing:
            raise DataProblem(f"{len(missing)} verses of the passage data are not in the results "
                              f"file's King James text (the first: {missing[0]}). The two were "
                              f"built from different texts.")
        db.executemany("INSERT INTO grid_verse_place VALUES (?,?,?)", rows)


# =============================================================================
# Packing the browser for other people
# =============================================================================

README_TEXT = """Word Atlas - Passage Browser
============================

Which other parts of the Old Testament are most like the part you are
looking at?  Pick a book and a chapter, and the window lists the
passages elsewhere that share the most uncommon Hebrew roots with it.
Filters across the top narrow the list.

What is in this folder
----------------------
    passage_browser.py   the program
    passages.db          the data (the King James text, the roots and
                         every comparison, worked out ahead of time)

You need
--------
    Python 3.9 or later       https://www.python.org
    PyQt6                     installed with:   pip install PyQt6

Starting it
-----------
Linux, in a terminal opened in this folder:
    python3 passage_browser.py

Windows, in a Command Prompt opened in this folder:
    python passage_browser.py

The first start takes a little longer, because the program prepares
the data file for quick lookups.  It does this once.  Keep the two
files together in a folder you are allowed to write to.

Using it
--------
Click Help at the top right of the window.  It explains every filter
and every column.

The program makes two things of its own beside it as you work:
    search_history.json   your past searches
    saved_searches        the text files you save

Built {built} from {source}.
{passages} passages, window {window} verses, step {step}.
"""


class PackMaker:
    """
    Makes dist/PassageBrowser.zip: one program, one data file and a
    README, so the browser can be handed to someone who has none of
    the Word Atlas files.
    """

    # The lines in passage_browser.py between which the reader is copied in
    BEGIN = "# --- the reading code: begin ---"
    END = "# --- the reading code: end ---"

    def make(self):
        if not os.path.exists(PASSAGES_DB):
            sys.exit("passages.db not found. Run:  python3 passage_eval.py build")
        started = time.perf_counter()
        folder = os.path.join(DIST_FOLDER, PACK_NAME)
        # Start from an empty folder so nothing stale is packed
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)

        print("Writing the one-file program")
        with open(os.path.join(folder, "passage_browser.py"), "w", encoding="utf-8") as out:
            out.write(self.one_file_program())

        print("Copying the data without its indexes")
        data = os.path.join(folder, "passages.db")
        self.slim_copy(PASSAGES_DB, data)

        settings = dict(sqlite3.connect(data).execute("SELECT key, value FROM settings"))
        with open(os.path.join(folder, "README.txt"), "w", encoding="utf-8") as out:
            out.write(README_TEXT.format(**settings))
        # The credits for the texts and tools, when Word Atlas has them
        if os.path.exists(ATTRIBUTION):
            shutil.copy(ATTRIBUTION, os.path.join(folder, "ATTRIBUTION.md"))

        print("Zipping")
        archive = os.path.join(DIST_FOLDER, PACK_NAME + ".zip")
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zipped:
            for name in sorted(os.listdir(folder)):
                # Inside the zip everything sits in one folder named PassageBrowser
                zipped.write(os.path.join(folder, name), f"{PACK_NAME}/{name}")

        megabytes = lambda path: os.path.getsize(path) / 1_000_000
        print(f"  passages.db here, with indexes:   {megabytes(PASSAGES_DB):6.1f} MB")
        print(f"  passages.db packed, without them: {megabytes(data):6.1f} MB")
        print(f"  {PACK_NAME}.zip:                {megabytes(archive):6.1f} MB")
        print(f"Done in {time.perf_counter() - started:.1f} seconds.")
        print(f"Hand out:  {archive}")

    def one_file_program(self):
        """passage_browser.py with passage_reader.py copied in where it
        was imported, so the two travel as one file."""
        with open(os.path.join(HERE, "passage_browser.py"), encoding="utf-8") as f:
            browser = f.read()
        with open(os.path.join(HERE, "passage_reader.py"), encoding="utf-8") as f:
            reader = f.read()
        if self.BEGIN not in browser or self.END not in browser:
            sys.exit("passage_browser.py has lost its markers for the reading code.")
        # Leave out the reader's own first lines (the #! line and its
        # opening description); the browser's description stands for both
        reader = reader[reader.index('"""', reader.index('"""') + 3) + 3:].lstrip("\n")
        before = browser[:browser.index(self.BEGIN)]
        after = browser[browser.index(self.END) + len(self.END):]
        return (before + "# The reading code, copied in from passage_reader.py when this file was packed\n"
                + reader.rstrip("\n") + "\n" + after)

    @staticmethod
    def slim_copy(source, target):
        """Copy the data, drop every index and squeeze out the freed room."""
        shutil.copy(source, target)
        db = sqlite3.connect(target)
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'index' "
                                  "AND name NOT LIKE 'sqlite_%'").fetchall():
            db.execute(f"DROP INDEX {name}")
        db.commit()
        db.execute("VACUUM")
        db.close()


# =============================================================================
# The command line
# =============================================================================

class PassageEvalApp:
    """Reads the command line and runs the build or a lookup."""

    COMMANDS = ("build", "show", "chapter", "pair", "common", "groups", "pack", "to-results")
    # Options that are followed by a value
    VALUED = ("--source", "--aramaic", "--window", "--step", "--themes", "--theme-weight",
              "--light", "--chapter-starts", "--without")

    def run(self, argv):
        if len(argv) < 2 or argv[1] not in self.COMMANDS:
            print(__doc__)
            return
        command, rest = argv[1], argv[2:]
        option = GridEvalApp.option
        if command == "build":
            mode = option(rest, "--aramaic", "direct")
            if mode not in ("direct", "all", "off"):
                sys.exit("--aramaic must be direct, all or off")
            self.build(option(rest, "--source", DEFAULT_SOURCE), mode,
                       int(option(rest, "--window", "10")), int(option(rest, "--step", "5")),
                       option(rest, "--themes", "on") != "off",
                       float(option(rest, "--theme-weight", "2")),
                       float(option(rest, "--light", str(LIGHT_PERCENTILE))),
                       option(rest, "--chapter-starts", "on") != "off")
            return
        if command == "pack":
            PackMaker().make()
            return
        if command == "to-results":
            if not rest:
                sys.exit("Give the results file:  python3 passage_eval.py to-results FILE.db")
            if not os.path.exists(PASSAGES_DB):
                sys.exit("passages.db not found. Run:  python3 passage_eval.py build")
            if not os.path.exists(rest[0]):
                sys.exit(f"Not found: {rest[0]}")
            target = sqlite3.connect(rest[0])
            try:
                counts = GridResultsWriter(PASSAGES_DB).write(target)
            except DataProblem as problem:
                sys.exit(str(problem))
            finally:
                target.close()
            for table, rows in counts.items():
                print(f"  {table:<20} {rows:>9,} rows")
            print(f"The passage data is now in {rest[0]}")
            return
        try:
            reader = PassageReader(PASSAGES_DB, progress=print)
        except DataProblem as problem:
            sys.exit(f"{problem}  Run:  python3 passage_eval.py build")
        if command == "groups":
            reader.print_groups()
            return
        # The references are the arguments that are neither options nor option values
        names = [x for i, x in enumerate(rest)
                 if not x.startswith("--") and (i == 0 or rest[i - 1] not in self.VALUED)]
        if not names:
            sys.exit('Give a reference, for example:  python3 passage_eval.py show "Joel 2:28"')
        # The groups to set aside; --no-names is the short way to say --without names
        known = {group for group, _ in reader.groups()}
        without = {g.strip().lower() for g in option(rest, "--without", "").split(",") if g.strip()}
        if "--no-names" in rest:
            without.add("names")
        if without - known:
            sys.exit(f"No group called {', '.join(sorted(without - known))}. "
                     f"The groups are: {', '.join(sorted(known))}")
        try:
            if command == "show":
                ranking = "adjusted" if "--adjusted" in rest else \
                          "ordered" if "--ordered" in rest else "score"
                reader.show(names[0], outside="--outside" in rest, ranking=ranking,
                            text="--text" in rest, without=without)
            elif command == "chapter":
                reader.chapter(names[0], without=without)
            elif command == "common":
                reader.common(names[0], without=without)
            else:
                if len(names) != 2:
                    sys.exit('Give two verses:  python3 passage_eval.py pair "Joel 2:13" "Jonah 4:2"')
                reader.pair(names[0], names[1])
        except LookupError as problem:
            sys.exit(str(problem))

    def build(self, source, aramaic_mode, window, step, use_themes=True, theme_weight=2.0,
              light_percentile=LIGHT_PERCENTILE, chapter_starts=True):
        """The whole build: read, bridge, cut, mark themes, fingerprint, compare, order, store."""
        if not os.path.exists(source):
            sys.exit(f"Source not found: {source}")
        if not 1 <= step <= window:
            sys.exit("--step must be at least 1 and no larger than --window")
        started = time.perf_counter()
        loader = ExportVerseLoader(source) if source.endswith(".gz") else AtlasVerseLoader(source)
        print(f"Reading verses from {source}")
        verses = loader.load()
        print(f"  {len(verses):,} verses, {sum(len(v.roots) for v in verses):,} root occurrences")

        # The Aramaic bridge works on a corpus, so the verses are first put
        # into one with each verse as its own unit
        print(f"Bridging Aramaic to Hebrew ({aramaic_mode})")
        verse_corpus = Corpus(loader.name)
        for index, verse in enumerate(verses):
            for root, english in verse.roots:
                verse_corpus.add(verse.book, index, root, english)
        bridge_app = GridEvalApp()
        aramaic_note = bridge_app.bridge_aramaic(verse_corpus, source, aramaic_mode)
        # Rename the roots inside each verse too, so the order measure
        # and the counts both see the Hebrew cousins
        mapping = bridge_app.aramaic_mapping
        for verse in verses:
            verse.roots = [(mapping.get(root, root), english) for root, english in verse.roots]

        print(f"Cutting passages (window {window}, step {step}, "
              f"chapter starts {'on' if chapter_starts else 'off'})")
        cutter = PassageCutter(window, step, chapter_starts)
        passages = cutter.cut(verses)
        # A second corpus with each passage as a unit, for the fingerprints
        verse_index = {id(verse): index for index, verse in enumerate(verses)}
        corpus = Corpus(loader.name)
        corpus.gloss_votes = verse_corpus.gloss_votes
        sequences = []                  # each passage's roots in reading order
        for passage in passages:
            sequence = [root for verse in passage.verses for root, _ in verse.roots]
            sequences.append(sequence)
            corpus.chapters.append((passage.book, passage.position))
            corpus.counts.append(Counter(sequence))
        print(f"  {len(passages):,} passages")

        themes_note = "off"
        if use_themes:
            print(f"Marking themes from {THEMES_DIR} (weight {theme_weight:g})")
            themes = ThemeLoader(THEMES_DIR).load(verses)
            themes.mark(passages, verse_index, corpus)
            themes_note = (f"{', '.join(themes.themes)} at weight {theme_weight:g}"
                           if themes.themes else "none found")
            if not themes.themes:
                print("  no theme files found")

        print("Building fingerprints")
        fingerprinter = ThemedFingerprinter(corpus, theme_weight).build()
        # The groups of roots that a lookup may set aside
        set_aside = SetAside(SET_ASIDE_TSV).load(NameFinder().load(source).names)
        sizes = Counter(set_aside.group(root) for root in fingerprinter.chapters_holding)
        sizes.pop("", None)
        print("  groups that can be set aside: "
              + ", ".join(f"{group} {count:,}" for group, count in sorted(sizes.items())))

        pairs = len(passages) * (len(passages) - 1) // 2
        print(f"Comparing every passage with every other passage ({pairs:,} pairs)")
        compare_started = time.perf_counter()
        grid = PassageGrid(fingerprinter.vectors, passages, cutter).build()
        print(f"  done in {time.perf_counter() - compare_started:.1f} seconds")

        print(f"Measuring order for each passage's closest {ORDER_TOP}")
        scorer = OrderScorer(sequences, fingerprinter.chapters_holding, len(passages))
        grid.measure_order(scorer)
        print(f"  {len(grid.order):,} links measured")

        print("Writing passages.db")
        PassageStore(PASSAGES_DB).write(loader.name, cutter, verses, passages, corpus,
                                        fingerprinter, grid, aramaic_note, themes_note,
                                        loader.shadows, time.perf_counter() - started,
                                        light_percentile, set_aside, mapping)
        print("Making the indexes")
        PassageReader.ensure_indexes(PASSAGES_DB)
        print(f"Done in {time.perf_counter() - started:.1f} seconds.")
        print('Try:  python3 passage_eval.py show "Joel 2:28" --outside --ordered')
        print("Or open the browser:  python3 passage_browser.py")


if __name__ == "__main__":
    PassageEvalApp().run(sys.argv)
