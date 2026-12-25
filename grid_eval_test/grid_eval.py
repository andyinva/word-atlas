#!/usr/bin/env python3
"""
Word Atlas - grid evaluation test (a one-off experiment)
========================================================

Question being tested: can every chapter of the Old Testament be
compared with every other chapter ONCE, ahead of time, so that looking
up "what relates to Joel 2" afterwards is instant?

What this script does
---------------------
1. Reads the Strong's roots of every Old Testament chapter (929 chapters).
2. Gives each chapter a "fingerprint": its roots, each with a weight.
   A root counts for more when it is rare across the Old Testament and
   for less when it is everywhere.  A root hammered many times in one
   chapter counts only a little more than one used once.
3. Compares every chapter with every other chapter (about 431,000
   pairs) and scores each pair from 0 (nothing shared) to 1 (same
   fingerprint).
4. Stores everything in grid.db and writes grid.html, a picture of the
   whole grid that can be opened in any web browser.

Nothing in atlas.db or any other Word Atlas file is changed.  All output
goes into the folder this script sits in.

Two places the roots can come from
----------------------------------
    atlas.db               the normal Word Atlas build (default)
    strongs_export.tsv.gz  the raw KJV Strong's tags written by export_strongs.py

Usage (from the grid_eval_test folder)
--------------------------------------
    python3 grid_eval.py build                     build grid.db and grid.html from ../atlas.db
    python3 grid_eval.py build --source ../strongs_export.tsv.gz
    python3 grid_eval.py build --aramaic off       leave the Aramaic roots as they are
    python3 grid_eval.py build --aramaic all       also join the looser "root" cousins
    python3 grid_eval.py show "Joel 2"             the 25 chapters closest to Joel 2
    python3 grid_eval.py show "Joel 2" --outside   only chapters in other books
    python3 grid_eval.py show "Joel 2" --adjusted  ranked by the adjusted score
    python3 grid_eval.py pair "Joel 2" "Isaiah 13" the roots two chapters share

The Aramaic bridge
------------------
Ezra 4-7, Daniel 2-7 and a few other verses are in Aramaic.  Strong
gave every Aramaic word its own number, so 'king' in Daniel 3 (H4430)
and 'king' in 1 Kings (H4428) looked like two unrelated roots and the
Aramaic chapters linked to almost nothing.  Strong's dictionary itself
says which Hebrew word each Aramaic word answers to ("corresponding to
H4428").  The bridge reads those notes and counts each Aramaic root as
its Hebrew cousin.  Two grades are kept apart:

    direct   the dictionary says the Aramaic word corresponds to, is the
             same as, or is a spelling of a Hebrew word      (used by default)
    root     the dictionary says only that it comes from a root that
             corresponds to a Hebrew word                    (used with --aramaic all)
    hand     a pair written by hand in aramaic_overrides.tsv, which wins
             over the dictionary                             (used by default)

Every pairing is written to aramaic_pairs.tsv so it can be checked by eye.

Fixed vocabulary used here
--------------------------
    fingerprint   a chapter's roots with their weights
    score         how alike two fingerprints are, 0 to 1 (the cosine measure)
    adjusted      the score with each chapter's own average taken away, so a
                  chapter that is a little like everything (law with law,
                  lists with lists) does not crowd out the real echoes
    shared roots  the roots that produced a score, strongest first

Only the Python standard library is used, so no venv is needed.

Author: Andrew Hopkins (with Claude)
"""

import base64
import csv
import gzip
import json
import math
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict

# The folder this script lives in; every output file is written here
HERE = os.path.dirname(os.path.abspath(__file__))
GRID_DB = os.path.join(HERE, "grid.db")
GRID_HTML = os.path.join(HERE, "grid.html")
PAIRS_TSV = os.path.join(HERE, "aramaic_pairs.tsv")
OVERRIDES_TSV = os.path.join(HERE, "aramaic_overrides.tsv")
DEFAULT_SOURCE = os.path.join(os.path.dirname(HERE), "atlas.db")
# Strong's dictionary as a file, used when the source has no lexicon table
STRONGS_CSV = os.path.join(os.path.dirname(HERE), "strongs3-master", "data_processed", "strongs.csv")

# A Strong's Hebrew number such as H7225 (the Old Testament uses H only)
STRONGS_PATTERN = re.compile(r"H\d+")

# The 39 Old Testament books in KJV order, used by the export-file loader
OLD_TESTAMENT_BOOKS = 39


# =============================================================================
# The chapters and their raw root counts
# =============================================================================

class Corpus:
    """
    The Old Testament as a list of chapters.  Each chapter keeps a count
    of how many times each root appears in it.  The loaders below fill
    one of these; everything after that works from the Corpus alone and
    does not care where the roots came from.
    """

    def __init__(self, source_name):
        self.source_name = source_name      # shown in reports so a run can be traced
        self.chapters = []                  # [(book, chapter_number)] in Bible order
        self.counts = []                    # one Counter of root -> times per chapter
        self.gloss_votes = defaultdict(Counter)   # root -> Counter of English words
        self._index = {}                    # (book, chapter_number) -> position

    def add(self, book, chapter, root, english):
        """Record one occurrence of a root in a chapter."""
        key = (book, chapter)
        position = self._index.get(key)
        if position is None:
            # First time this chapter is seen: give it the next position
            position = len(self.chapters)
            self._index[key] = position
            self.chapters.append(key)
            self.counts.append(Counter())
        self.counts[position][root] += 1
        if english:
            self.gloss_votes[root][english.lower()] += 1

    def rename(self, mapping):
        """
        Count every root in the mapping as the root it maps to.  Used by
        the Aramaic bridge.  Returns how many occurrences were moved.
        """
        moved = 0
        for counts in self.counts:
            for old in [root for root in counts if root in mapping]:
                times = counts.pop(old)
                counts[mapping[old]] += times
                moved += times
        # The English words follow the root they were moved to
        for old, new in mapping.items():
            if old in self.gloss_votes:
                self.gloss_votes[new].update(self.gloss_votes.pop(old))
        return moved

    def total_times(self, root):
        """How many times a root occurs in the whole Old Testament."""
        return sum(counts.get(root, 0) for counts in self.counts)

    def gloss(self, root):
        """The commonest English word the KJV uses for a root."""
        votes = self.gloss_votes.get(root)
        return votes.most_common(1)[0][0] if votes else ""

    def label(self, position):
        """A chapter's name as a reader writes it, e.g. 'Joel 2'."""
        book, chapter = self.chapters[position]
        return f"{book} {chapter}"


class AtlasDbLoader:
    """
    Reads the roots out of a Word Atlas build (atlas.db).  Uses the
    tokens, verses and books tables.  Stop words and words absorbed into
    a neighbour are left out, the same as on the atlas pages.
    """

    def __init__(self, path):
        self.path = path

    def load(self):
        corpus = Corpus(os.path.basename(self.path))
        # Open read-only so this experiment can never alter the atlas
        db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True)
        rows = db.execute("""
            SELECT v.book, v.chapter, t.surface, t.root, t.strongs
            FROM tokens t
            JOIN verses v ON v.verse_id = t.verse_id
            JOIN books  b ON b.book = v.book
            WHERE b.testament = 'Old' AND t.is_stop = 0
            ORDER BY b.order_index, v.chapter, v.verse, t.position
        """)
        for book, chapter, surface, root, strongs in rows:
            number = self.strongs_number(root, strongs)
            if number:
                corpus.add(book, chapter, number, surface)
        db.close()
        return corpus

    @staticmethod
    def strongs_number(root, strongs):
        """
        The Strong's number a token stands for, or '' when it has none.
        The root column normally IS the number.  If it is an English
        stem instead, fall back to the strongs column.  A strongs value
        that starts with '=' marks a word absorbed into its neighbour,
        which must not be counted twice.
        """
        if root and STRONGS_PATTERN.fullmatch(root):
            return root
        if strongs and not strongs.startswith("="):
            found = STRONGS_PATTERN.search(strongs)
            if found:
                return found.group(0)
        return ""


class ExportLoader:
    """
    Reads the roots out of strongs_export.tsv.gz, the raw KJV Strong's
    tags.  There is no stoplist in this file; the weighting takes care
    of that, because a root found in nearly every chapter gets a weight
    close to zero.
    """

    def __init__(self, path):
        self.path = path

    def load(self):
        corpus = Corpus(os.path.basename(self.path))
        book_order = []                     # books in the order first seen
        with gzip.open(self.path, "rt", encoding="utf-8") as lines:
            for line in lines:
                parts = line.rstrip("\n").split("\t")
                # T lines carry the verse text and fix the book order
                if parts[0] == "T":
                    if parts[1] not in book_order:
                        book_order.append(parts[1])
                    continue
                if parts[0] != "S" or len(parts) < 6:
                    continue
                book, chapter, number = parts[1], int(parts[2]), parts[5]
                # Keep the Old Testament only: the first 39 books, H numbers
                if book_order.index(book) >= OLD_TESTAMENT_BOOKS:
                    break
                if STRONGS_PATTERN.fullmatch(number):
                    english = parts[7] if len(parts) > 7 else ""
                    corpus.add(book, chapter, number, english)
        return corpus


# =============================================================================
# The Aramaic bridge
# =============================================================================

class AramaicBridge:
    """
    Pairs each Aramaic Strong's number with its Hebrew cousin, reading
    the pairing out of the derivation notes in Strong's dictionary.
    """

    # "corresponding to H4428", and the two wordings Strong uses for an
    # Aramaic word that is simply the Hebrew word again
    CORRESPONDS = re.compile(r"corresponding to (?:that of )?(H\d+)")
    SAME_WORD = re.compile(r"(?:the same as|orthographical variation for|variation of) (H\d+)")
    # Wording before "corresponding to" that makes the tie a looser one:
    # the Aramaic word comes FROM something that corresponds
    LOOSE = re.compile(r"\b(from|root|form|word|verb|name|collateral)\b")

    def __init__(self):
        self.entries = {}       # number -> (word, derivation) for every H number
        self.pairs = {}         # aramaic number -> (hebrew number, grade)

    # -- reading the dictionary -------------------------------------------------

    def load(self, source):
        """Read the dictionary from atlas.db's lexicon table if it is
        there, otherwise from the strongs.csv file."""
        rows = []
        if not source.endswith(".gz"):
            db = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
            try:
                rows = db.execute("SELECT number, word, derivation FROM lexicon "
                                  "WHERE number LIKE 'H%'").fetchall()
            except sqlite3.Error:
                rows = []       # an older build with no lexicon table
            db.close()
        if not rows and os.path.exists(STRONGS_CSV):
            with open(STRONGS_CSV, encoding="utf-8", newline="") as f:
                rows = [(r["lemma"], r["word"], r["derivation"] or "")
                        for r in csv.DictReader(f) if r["lemma"].startswith("H")]
        self.entries = {number: (word or "", derivation or "") for number, word, derivation in rows}
        return self

    def is_aramaic(self, number):
        """Strong marks an Aramaic entry by starting its note '(Aramaic)'."""
        return self.entries.get(number, ("", ""))[1].startswith("(Aramaic)")

    # -- working out the pairs ---------------------------------------------------

    def build(self):
        """Find the Hebrew cousin of every Aramaic number that has one."""
        first = {}
        for number, (_, derivation) in self.entries.items():
            if not self.is_aramaic(number):
                continue
            found = self.CORRESPONDS.search(derivation)
            if found:
                # Loose when the words before "corresponding to" say it
                # only comes from a root, form or word that corresponds
                before = derivation[:found.start()]
                grade = "root" if self.LOOSE.search(before) else "direct"
                first[number] = (found.group(1), grade)
                continue
            found = self.SAME_WORD.search(derivation)
            if found:
                first[number] = (found.group(1), "direct")
        # Some notes point at another Aramaic word ("the same as H235").
        # Follow the chain until a Hebrew word is reached.
        for number, (target, grade) in first.items():
            seen = {number}
            while self.is_aramaic(target) and target in first and target not in seen:
                seen.add(target)
                next_target, next_grade = first[target]
                # one loose step makes the whole chain loose
                grade = "root" if "root" in (grade, next_grade) else "direct"
                target = next_target
            if not self.is_aramaic(target) and target in self.entries:
                self.pairs[number] = (target, grade)
        self.load_overrides()
        return self

    def load_overrides(self):
        """Read the hand-made pairs, if the file is there.  They replace
        whatever the dictionary gave for the same Aramaic number."""
        if not os.path.exists(OVERRIDES_TSV):
            return
        with open(OVERRIDES_TSV, encoding="utf-8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                # Skip comments, the heading line and anything malformed
                if line.startswith("#") or len(parts) < 2:
                    continue
                if STRONGS_PATTERN.fullmatch(parts[0]) and STRONGS_PATTERN.fullmatch(parts[1]):
                    self.pairs[parts[0]] = (parts[1], "hand")

    def mapping(self, mode):
        """The pairs to use: 'direct' for the sure ones and the hand-made
        ones, 'all' to add the looser root grade as well."""
        return {aramaic: hebrew for aramaic, (hebrew, grade) in self.pairs.items()
                if mode == "all" or grade in ("direct", "hand")}

    # -- the table for checking by eye ---------------------------------------------

    def write_table(self, path, corpus_before, mode):
        """
        Write aramaic_pairs.tsv: every Aramaic root found in the text,
        its Hebrew cousin if it has one, and whether this build joined
        them.  corpus_before must be read BEFORE the roots are renamed.
        """
        in_use = self.mapping(mode)
        rows = []
        for number in self.entries:
            if not self.is_aramaic(number):
                continue
            times = corpus_before.total_times(number)
            if times == 0:
                continue        # in the dictionary but never tagged in this text
            hebrew, grade = self.pairs.get(number, ("", "none"))
            rows.append((number, self.entries[number][0], corpus_before.gloss(number), times,
                         hebrew, self.entries.get(hebrew, ("", ""))[0],
                         corpus_before.gloss(hebrew) if hebrew else "",
                         grade, "yes" if number in in_use else "no"))
        # Most used first, so the pairs that matter most are read first
        rows.sort(key=lambda r: -r[3])
        with open(path, "w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, delimiter="\t")
            writer.writerow(["aramaic", "aramaic_word", "aramaic_english", "times",
                             "hebrew", "hebrew_word", "hebrew_english", "grade", "joined"])
            writer.writerows(rows)
        return rows


# =============================================================================
# Fingerprints and the grid of scores
# =============================================================================

class Fingerprinter:
    """
    Turns each chapter's root counts into a fingerprint.

    weight of a root in a chapter = (1 + log(times in the chapter))
                                    x log(chapters in all / chapters holding the root)

    The first part keeps a hammered word from running away with the
    score.  The second part makes rare roots count and common roots
    fade.  Each fingerprint is then scaled to length 1 so a long chapter
    and a short one can be compared fairly.
    """

    def __init__(self, corpus):
        self.corpus = corpus
        self.chapters_holding = Counter()   # root -> number of chapters it appears in
        self.vectors = []                   # one dict of root -> weight per chapter

    def boost(self, root):
        """
        A multiplier on a root's weight.  1 for every ordinary root.
        passage_eval.py overrides this to give theme markers more say.
        """
        return 1.0

    def build(self):
        total = len(self.corpus.counts)
        for counts in self.corpus.counts:
            self.chapters_holding.update(counts.keys())
        for counts in self.corpus.counts:
            vector = {}
            for root, times in counts.items():
                holding = self.chapters_holding[root]
                # A root found in one chapter only can never link two chapters
                if holding < 2:
                    continue
                weight = (1.0 + math.log(times)) * math.log(total / holding) * self.boost(root)
                if weight > 0:
                    vector[root] = weight
            # Scale to length 1
            length = math.sqrt(sum(w * w for w in vector.values())) or 1.0
            self.vectors.append({root: w / length for root, w in vector.items()})
        return self


class Grid:
    """
    The score of every chapter against every other chapter, held as a
    square table, plus the adjusted score worked out from it.
    """

    def __init__(self, vectors):
        self.vectors = vectors
        self.size = len(vectors)
        self.scores = [[0.0] * self.size for _ in range(self.size)]
        self.row_mean = [0.0] * self.size
        self.grand_mean = 0.0

    def build(self):
        """Compare all pairs.  Works root by root, which is much faster
        than taking the chapters two at a time."""
        # For each root, the chapters that hold it and their weights
        holders = defaultdict(list)
        for position, vector in enumerate(self.vectors):
            for root, weight in vector.items():
                holders[root].append((position, weight))
        # Every pair of chapters that share a root gains weight x weight
        scores = self.scores
        for entries in holders.values():
            for i, (a, weight_a) in enumerate(entries):
                row = scores[a]
                for b, weight_b in entries[i + 1:]:
                    row[b] += weight_a * weight_b
        # The loop above filled the upper half; mirror it to the lower half
        for a in range(self.size):
            for b in range(a + 1, self.size):
                scores[b][a] = scores[a][b]
        self._means()
        return self

    def _means(self):
        """Each chapter's average score against all the others."""
        others = self.size - 1
        for a in range(self.size):
            self.row_mean[a] = sum(self.scores[a]) / others
        self.grand_mean = sum(self.row_mean) / self.size

    def adjusted(self, a, b):
        """The score with both chapters' own averages taken away."""
        return self.scores[a][b] - self.row_mean[a] - self.row_mean[b] + self.grand_mean


# =============================================================================
# Writing the results
# =============================================================================

class GridStore:
    """Writes the grid and the fingerprints into grid.db (SQLite)."""

    SCHEMA = """
    CREATE TABLE settings     (key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE chapters     (id INTEGER PRIMARY KEY, book TEXT, chapter INTEGER,
                               label TEXT, mean_score REAL);
    CREATE TABLE roots        (root TEXT PRIMARY KEY, gloss TEXT, chapters_holding INTEGER);
    CREATE TABLE fingerprints (chapter_id INTEGER, root TEXT, weight REAL,
                               PRIMARY KEY (chapter_id, root));
    CREATE TABLE pairs        (a INTEGER, b INTEGER, score REAL, adjusted REAL,
                               PRIMARY KEY (a, b));
    CREATE INDEX idx_pairs_a_score    ON pairs (a, score);
    CREATE INDEX idx_pairs_a_adjusted ON pairs (a, adjusted);
    CREATE INDEX idx_chapters_label   ON chapters (label);
    """

    def __init__(self, path):
        self.path = path

    def write(self, corpus, fingerprinter, grid, seconds, aramaic_note):
        if os.path.exists(self.path):
            os.remove(self.path)
        db = sqlite3.connect(self.path)
        db.executescript(self.SCHEMA)
        db.executemany("INSERT INTO settings VALUES (?,?)", [
            ("source", corpus.source_name),
            ("built", time.strftime("%Y-%m-%d %H:%M:%S")),
            ("chapters", str(grid.size)),
            ("build_seconds", f"{seconds:.1f}"),
            ("aramaic", aramaic_note),
            ("weighting", "(1+log(times)) x log(chapters/chapters_holding), length 1"),
        ])
        db.executemany("INSERT INTO chapters VALUES (?,?,?,?,?)", [
            (i, book, chapter, f"{book} {chapter}", grid.row_mean[i])
            for i, (book, chapter) in enumerate(corpus.chapters)])
        db.executemany("INSERT INTO roots VALUES (?,?,?)", [
            (root, corpus.gloss(root), holding)
            for root, holding in fingerprinter.chapters_holding.items()])
        db.executemany("INSERT INTO fingerprints VALUES (?,?,?)", (
            (i, root, weight)
            for i, vector in enumerate(fingerprinter.vectors)
            for root, weight in vector.items()))
        # Every pair is stored in both directions so a lookup for one
        # chapter is a single indexed read
        db.executemany("INSERT INTO pairs VALUES (?,?,?,?)", (
            (a, b, grid.scores[a][b], grid.adjusted(a, b))
            for a in range(grid.size) for b in range(grid.size)
            if a != b and grid.scores[a][b] > 0))
        db.commit()
        db.close()


class HtmlWriter:
    """
    Writes grid.html: one self-contained page with the whole grid drawn
    as a picture.  Darker means a higher score.  Moving the mouse names
    the pair under it; clicking a square lists that chapter's closest
    chapters, draws its strip across the Old Testament, and shows the
    roots any two chapters share.  No internet connection is needed.
    """

    def __init__(self, path):
        self.path = path

    def write(self, corpus, fingerprinter, grid, aramaic_note):
        size = grid.size
        # The scores as one byte each.  The square root spreads out the
        # low end, where most of the scores sit.
        cells = bytearray(size * size)
        for a in range(size):
            row = grid.scores[a]
            for b in range(size):
                cells[a * size + b] = min(255, int(round(255 * math.sqrt(row[b]))))
        # Roots are numbered so the fingerprints take less room in the page
        root_list = sorted(r for r, n in fingerprinter.chapters_holding.items() if n >= 2)
        root_number = {root: i for i, root in enumerate(root_list)}
        data = {
            "source": corpus.source_name,
            "aramaic": aramaic_note,
            "built": time.strftime("%Y-%m-%d %H:%M"),
            "labels": [corpus.label(i) for i in range(size)],
            "books": [book for book, _ in corpus.chapters],
            "roots": root_list,
            "gloss": [corpus.gloss(root) for root in root_list],
            # each fingerprint as a flat list: root number, weight x 10000, ...
            "prints": [[x for root, w in vector.items()
                        for x in (root_number[root], int(round(w * 10000)))]
                       for vector in fingerprinter.vectors],
            "cells": base64.b64encode(bytes(cells)).decode("ascii"),
        }
        page = HTML_PAGE.replace("/*DATA*/", json.dumps(data, separators=(",", ":")))
        with open(self.path, "w", encoding="utf-8") as out:
            out.write(page)


# The page itself.  /*DATA*/ is replaced with the grid data when written.
HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Word Atlas - Old Testament chapter grid (test)</title>
<style>
  body { font-family: sans-serif; margin: 12px; color: #222; background: #fafafa; }
  h1 { font-size: 18px; margin: 0 0 4px 0; }
  #note { font-size: 13px; color: #555; margin-bottom: 8px; }
  #wrap { display: flex; gap: 16px; align-items: flex-start; }
  #grid { border: 1px solid #999; image-rendering: pixelated; cursor: crosshair; background: #fff; }
  #side { width: 430px; font-size: 13px; }
  #hover { height: 20px; font-weight: bold; margin: 6px 0; }
  #strip { border: 1px solid #999; background: #fff; width: 100%; height: 90px; }
  table { border-collapse: collapse; width: 100%; }
  td { padding: 2px 6px; border-bottom: 1px solid #e4e4e4; }
  tr.row:hover { background: #e8f0ff; cursor: pointer; }
  td.num { text-align: right; font-variant-numeric: tabular-nums; }
  #shared { margin-top: 8px; line-height: 1.5; }
  label { margin-right: 12px; }
  input[type=text] { width: 140px; }
</style></head><body>
<h1>Old Testament chapter grid (test)</h1>
<div id="note"></div>
<div>
  <label><input type="checkbox" id="adj"> adjusted score</label>
  <label><input type="checkbox" id="out"> other books only</label>
  <label><input type="checkbox" id="lines" checked> book lines</label>
  <label>go to <input type="text" id="goto" placeholder="Joel 2"></label>
</div>
<div id="hover">Move over the grid; click a square to pick its row chapter.</div>
<div id="wrap">
  <canvas id="grid"></canvas>
  <div id="side">
    <div id="picked"><b>No chapter picked yet.</b></div>
    <canvas id="strip" width="929" height="90"></canvas>
    <table id="list"></table>
    <div id="shared"></div>
  </div>
</div>
<script>
// ---- the data written by grid_eval.py ---------------------------------------
const D = /*DATA*/;
const N = D.labels.length;

// Decode the one-byte-per-pair scores back to numbers between 0 and 1
const raw = Uint8Array.from(atob(D.cells), c => c.charCodeAt(0));
const score = new Float32Array(N * N);
for (let i = 0; i < N * N; i++) { const v = raw[i] / 255; score[i] = v * v; }

// Each chapter's average score, needed for the adjusted score
const mean = new Float32Array(N); let grand = 0;
for (let a = 0; a < N; a++) {
  let s = 0; for (let b = 0; b < N; b++) if (a !== b) s += score[a * N + b];
  mean[a] = s / (N - 1); grand += mean[a] / N;
}
function value(a, b) {            // the score in the mode now chosen
  const s = score[a * N + b];
  return adj.checked ? s - mean[a] - mean[b] + grand : s;
}

// Where each book starts, for the book lines
const bookStart = []; for (let i = 0; i < N; i++) if (i === 0 || D.books[i] !== D.books[i-1]) bookStart.push(i);

const adj = document.getElementById('adj'), out = document.getElementById('out'),
      lines = document.getElementById('lines'), hover = document.getElementById('hover'),
      canvas = document.getElementById('grid'), ctx = canvas.getContext('2d');
canvas.width = N; canvas.height = N;
document.getElementById('note').textContent =
  N + ' chapters, ' + (N * (N - 1) / 2).toLocaleString() + ' pairs. Source: ' + D.source +
  ', built ' + D.built + '. Aramaic bridge: ' + D.aramaic + '. Darker = more alike. Rows and columns run Genesis to Malachi.';

let picked = -1, partner = -1;

// ---- drawing the grid --------------------------------------------------------
function drawGrid() {
  const img = ctx.createImageData(N, N);
  const top = adj.checked ? 0.25 : 0.45;       // the score drawn as full dark
  for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) {
    let v = a === b ? 1 : Math.max(0, value(a, b)) / top;
    v = Math.sqrt(Math.min(1, v));              // lift the faint end so it shows
    const p = (a * N + b) * 4;
    img.data[p] = 255 - 235 * v; img.data[p+1] = 255 - 200 * v; img.data[p+2] = 255 - 120 * v; img.data[p+3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  if (lines.checked) {                          // thin lines where each book begins
    ctx.strokeStyle = 'rgba(200,60,60,0.35)'; ctx.lineWidth = 1;
    for (const s of bookStart) { ctx.beginPath(); ctx.moveTo(s + .5, 0); ctx.lineTo(s + .5, N); ctx.moveTo(0, s + .5); ctx.lineTo(N, s + .5); ctx.stroke(); }
  }
  if (picked >= 0) { ctx.strokeStyle = 'rgba(230,120,0,0.9)'; ctx.beginPath(); ctx.moveTo(0, picked + .5); ctx.lineTo(N, picked + .5); ctx.stroke(); }
}

// ---- the side panel: closest chapters, the strip, the shared roots -----------
function pick(a) {
  picked = a; partner = -1; drawGrid();
  const order = [];
  for (let b = 0; b < N; b++) if (b !== a && !(out.checked && D.books[b] === D.books[a])) order.push(b);
  order.sort((x, y) => value(a, y) - value(a, x));
  document.getElementById('picked').innerHTML = '<b>' + D.labels[a] + '</b> - closest 25 chapters (click one for the shared roots)';
  let html = '<tr><td></td><td>chapter</td><td class="num">score</td><td class="num">adjusted</td></tr>';
  for (let i = 0; i < 25 && i < order.length; i++) {
    const b = order[i], s = score[a * N + b], j = s - mean[a] - mean[b] + grand;
    html += '<tr class="row" data-b="' + b + '"><td class="num">' + (i + 1) + '</td><td>' + D.labels[b] +
            '</td><td class="num">' + s.toFixed(3) + '</td><td class="num">' + j.toFixed(3) + '</td></tr>';
  }
  document.getElementById('list').innerHTML = html;
  document.getElementById('shared').innerHTML = '';
  drawStrip(a);
}
function drawStrip(a) {                         // one row of the grid as a bar chart
  const c = document.getElementById('strip'), x = c.getContext('2d');
  x.clearRect(0, 0, c.width, c.height);
  let top = 0; for (let b = 0; b < N; b++) if (b !== a) top = Math.max(top, value(a, b));
  x.fillStyle = '#2a4d9c';
  for (let b = 0; b < N; b++) { if (b === a) continue; const h = Math.max(0, value(a, b)) / top * 84; x.fillRect(b, 90 - h, 1, h); }
  x.fillStyle = 'rgba(200,60,60,0.5)'; for (const s of bookStart) x.fillRect(s, 0, 1, 6);
  x.fillStyle = 'rgba(230,120,0,0.9)'; x.fillRect(a, 0, 1, 90);
}
function shared(a, b) {                         // the roots two chapters share, strongest first
  const pa = D.prints[a], pb = D.prints[b], wa = new Map(), list = [];
  for (let i = 0; i < pa.length; i += 2) wa.set(pa[i], pa[i+1]);
  for (let i = 0; i < pb.length; i += 2) if (wa.has(pb[i])) list.push([wa.get(pb[i]) * pb[i+1] / 1e8, pb[i]]);
  list.sort((p, q) => q[0] - p[0]);
  const total = list.reduce((s, p) => s + p[0], 0) || 1;
  let html = '<b>' + D.labels[a] + ' with ' + D.labels[b] + '</b>: ' + list.length + ' shared roots. Strongest:<br>';
  html += list.slice(0, 20).map(p => "'" + D.gloss[p[1]] + "' " + D.roots[p[1]] + ' (' + Math.round(100 * p[0] / total) + '%)').join(', ');
  document.getElementById('shared').innerHTML = html;
}

// ---- mouse and controls --------------------------------------------------------
function cell(e) { const r = canvas.getBoundingClientRect(); return [Math.floor((e.clientY - r.top) * N / r.height), Math.floor((e.clientX - r.left) * N / r.width)]; }
canvas.addEventListener('mousemove', e => { const [a, b] = cell(e); if (a < 0 || b < 0 || a >= N || b >= N) return;
  hover.textContent = D.labels[a] + '  x  ' + D.labels[b] + '   score ' + score[a * N + b].toFixed(3); });
canvas.addEventListener('click', e => { const [a, b] = cell(e); pick(a); if (a !== b) shared(a, b); });
document.getElementById('list').addEventListener('click', e => { const tr = e.target.closest('tr.row'); if (tr) shared(picked, +tr.dataset.b); });
adj.addEventListener('change', () => { drawGrid(); if (picked >= 0) pick(picked); });
out.addEventListener('change', () => { if (picked >= 0) pick(picked); });
lines.addEventListener('change', drawGrid);
document.getElementById('goto').addEventListener('change', e => {
  const want = e.target.value.trim().toLowerCase(), i = D.labels.findIndex(l => l.toLowerCase() === want);
  if (i >= 0) pick(i); else hover.textContent = 'No chapter called "' + e.target.value + '"';
});
drawGrid();
</script></body></html>
"""


# =============================================================================
# Looking things up afterwards (reads grid.db only; computes nothing)
# =============================================================================

class GridReader:
    """Answers questions from grid.db.  Every answer is an indexed read."""

    def __init__(self, path):
        if not os.path.exists(path):
            sys.exit("grid.db not found. Run:  python3 grid_eval.py build")
        self.db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)

    def chapter_id(self, label):
        """Find a chapter by its name, ignoring capitals."""
        row = self.db.execute("SELECT id, book FROM chapters WHERE label = ? COLLATE NOCASE",
                              (label.strip(),)).fetchone()
        if row is None:
            sys.exit(f'No chapter called "{label}". Write it like "Joel 2" or "1 Kings 8".')
        return row

    def shared_roots(self, a, b, limit=8):
        """The roots two chapters share, strongest first, read by a join."""
        return self.db.execute("""
            SELECT r.gloss, f1.root, f1.weight * f2.weight AS part
            FROM fingerprints f1
            JOIN fingerprints f2 ON f2.root = f1.root AND f2.chapter_id = ?
            JOIN roots r ON r.root = f1.root
            WHERE f1.chapter_id = ?
            ORDER BY part DESC LIMIT ?""", (b, a, limit)).fetchall()

    def show(self, label, outside=False, adjusted=False, limit=25):
        """Print the chapters closest to one chapter."""
        started = time.perf_counter()
        a, book = self.chapter_id(label)
        column = "adjusted" if adjusted else "score"
        rows = self.db.execute(f"""
            SELECT c.id, c.label, p.score, p.adjusted
            FROM pairs p JOIN chapters c ON c.id = p.b
            WHERE p.a = ? AND (? = 0 OR c.book <> ?)
            ORDER BY p.{column} DESC LIMIT ?""", (a, int(outside), book, limit)).fetchall()
        settings = dict(self.db.execute("SELECT key, value FROM settings"))
        print(f"Grid built {settings['built']} from {settings['source']}"
              f" (Aramaic bridge: {settings.get('aramaic', 'off')})")
        print(f"Chapters closest to {label}"
              f"{' (other books only)' if outside else ''}, ranked by {column}\n")
        print(f"{'':>3} {'chapter':<20} {'score':>6} {'adjusted':>9}  strongest shared roots")
        for rank, (b, other, score, adjusted_score) in enumerate(rows, start=1):
            words = ", ".join(f"'{gloss}' {root}" for gloss, root, _ in self.shared_roots(a, b, 6))
            print(f"{rank:>3} {other:<20} {score:>6.3f} {adjusted_score:>9.3f}  {words}")
        print(f"\nLookup took {(time.perf_counter() - started) * 1000:.0f} milliseconds.")

    def pair(self, first, second):
        """Print the score of two chapters and every root behind it."""
        a, _ = self.chapter_id(first)
        b, _ = self.chapter_id(second)
        row = self.db.execute("SELECT score, adjusted FROM pairs WHERE a = ? AND b = ?", (a, b)).fetchone()
        if row is None:
            print(f"{first} and {second} share no weighted roots.")
            return
        print(f"{first} with {second}: score {row[0]:.3f}, adjusted {row[1]:.3f}\n")
        print(f"{'share':>6}  root    English")
        for gloss, root, part in self.shared_roots(a, b, 40):
            print(f"{100 * part / row[0]:>5.1f}%  {root:<7} '{gloss}'")


# =============================================================================
# The command line
# =============================================================================

class GridEvalApp:
    """Reads the command line and runs the build or a lookup."""

    def run(self, argv):
        if len(argv) < 2 or argv[1] not in ("build", "show", "pair"):
            print(__doc__)
            return
        command, rest = argv[1], argv[2:]
        if command == "build":
            mode = self.option(rest, "--aramaic", "direct")
            if mode not in ("direct", "all", "off"):
                sys.exit("--aramaic must be direct, all or off")
            self.build(self.option(rest, "--source", DEFAULT_SOURCE), mode)
        elif command == "show":
            names = [x for x in rest if not x.startswith("--")]
            if not names:
                sys.exit('Give a chapter, for example:  python3 grid_eval.py show "Joel 2"')
            GridReader(GRID_DB).show(names[0], outside="--outside" in rest,
                                     adjusted="--adjusted" in rest)
        elif command == "pair":
            names = [x for x in rest if not x.startswith("--")]
            if len(names) != 2:
                sys.exit('Give two chapters:  python3 grid_eval.py pair "Joel 2" "Isaiah 13"')
            GridReader(GRID_DB).pair(names[0], names[1])

    @staticmethod
    def option(arguments, name, default):
        """The value that follows an option such as --source, or the default."""
        if name in arguments and arguments.index(name) + 1 < len(arguments):
            return arguments[arguments.index(name) + 1]
        return default

    def bridge_aramaic(self, corpus, source, mode):
        """Join the Aramaic roots to their Hebrew cousins.  Returns a
        short note saying what was done, kept with the build."""
        # The pairs used are kept so a caller can rename root sequences too
        self.aramaic_mapping = {}
        if mode == "off":
            return "off"
        bridge = AramaicBridge().load(source)
        if not bridge.entries:
            print("  no Strong's dictionary found; the Aramaic roots stay as they are")
            return "off (no dictionary found)"
        bridge.build()
        # The table must be written before the roots are renamed
        rows = bridge.write_table(PAIRS_TSV, corpus, mode)
        mapping = bridge.mapping(mode)
        self.aramaic_mapping = mapping
        moved = corpus.rename(mapping)
        aramaic_times = sum(r[3] for r in rows)
        joined = sum(1 for r in rows if r[8] == "yes")
        print(f"  {len(rows)} Aramaic roots in the text, {joined} joined to a Hebrew cousin")
        print(f"  {moved:,} of {aramaic_times:,} Aramaic occurrences now count as Hebrew roots")
        print(f"  pairs written to {PAIRS_TSV}")
        return f"{mode}, {joined} of {len(rows)} roots joined"

    def build(self, source, aramaic_mode="direct"):
        """The whole build: read, bridge, fingerprint, compare, store, draw."""
        if not os.path.exists(source):
            sys.exit(f"Source not found: {source}")
        started = time.perf_counter()
        # Choose the loader by the kind of file given
        loader = ExportLoader(source) if source.endswith(".gz") else AtlasDbLoader(source)
        print(f"Reading roots from {source}")
        corpus = loader.load()
        if not corpus.chapters:
            sys.exit("No Old Testament Strong's roots were found in that source.")
        print(f"  {len(corpus.chapters)} chapters, "
              f"{sum(sum(c.values()) for c in corpus.counts):,} root occurrences")

        print(f"Bridging Aramaic to Hebrew ({aramaic_mode})")
        aramaic_note = self.bridge_aramaic(corpus, source, aramaic_mode)

        print("Building fingerprints")
        fingerprinter = Fingerprinter(corpus).build()
        print(f"  {len(fingerprinter.chapters_holding):,} different roots")

        print("Comparing every chapter with every other chapter")
        compare_started = time.perf_counter()
        grid = Grid(fingerprinter.vectors).build()
        pairs = grid.size * (grid.size - 1) // 2
        print(f"  {pairs:,} pairs in {time.perf_counter() - compare_started:.1f} seconds")

        seconds = time.perf_counter() - started
        print("Writing grid.db")
        GridStore(GRID_DB).write(corpus, fingerprinter, grid, seconds, aramaic_note)
        print("Writing grid.html")
        HtmlWriter(GRID_HTML).write(corpus, fingerprinter, grid, aramaic_note)
        print(f"Done in {time.perf_counter() - started:.1f} seconds.")
        print(f"Open {GRID_HTML} in a web browser to see the grid.")


if __name__ == "__main__":
    GridEvalApp().run(sys.argv)
