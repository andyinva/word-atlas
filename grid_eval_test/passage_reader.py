#!/usr/bin/env python3
"""
Word Atlas - the reading side of the passage experiment
=======================================================

Everything that looks things up in passages.db lives here, and nothing
else does.  This file never works anything out: every answer is a read
from tables that passage_eval.py filled ahead of time.

Two programs use it:

    passage_eval.py      the command line (build, show, chapter, pair ...)
    passage_browser.py   the window

When the browser is packed for other people (python3 passage_eval.py
pack), this file is copied into the browser so that they get one
program and one data file.

THE INDEXES.  An index is what lets the database find a row at once
instead of reading the whole table.  Indexes are bulky, so the data
file is handed out without them and this file makes them the first
time the data is opened.  That takes a little while, once.  If the
folder cannot be written to, the data is still read, only more slowly.

TWO LAYOUTS.  The same data can sit in two kinds of file, and this
file reads both without the rest of the program knowing which:

    passages.db           the experiment's own file; tables named
                          passages, links, fingerprints, verses ...
    a Word Atlas results  the file the Reader opens; the same tables
    file                  carry the prefix grid_ (grid_passages,
                          grid_links ...), because the results file
                          already has a table called "passages" for its
                          named passages.  The King James text is not
                          stored twice: it is read from the results
                          file's own kjv_verses and kjv_tags.

For a results file, a set of temporary views is made on opening so that
every query below can use the plain names.  A view is a saved query
that behaves like a table; a temporary one lives only while the file is
open and writes nothing to it.

Only the Python standard library is used.

Author: Andrew Hopkins (with Claude)
"""

import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict

# A theme marker is written like a root but starts with this
THEME_PREFIX = "T:"
# How many links the chapter view lists under each passage
CHAPTER_LINKS = 5

# A reference such as "Joel 2:28" or "1 Kings 8:22"
REFERENCE = re.compile(r"^\s*(.+?)\s+(\d+):(\d+)\s*$")
CHAPTER_REFERENCE = re.compile(r"^\s*(.+?)\s+(\d+)\s*$")

# The indexes the lookups need: (name, table and columns, what it is for)
INDEXES = [
    ("idx_links", "links (a, b)", "the links of each passage"),
    ("idx_fingerprints", "fingerprints (passage_id, root)", "the roots of each passage"),
    ("idx_roots", "roots (root)", "the facts about each root"),
    ("idx_span_book", "passage_span (book, first_index)", "where each passage lies"),
    ("idx_verses_ref", "verses (book, chapter, verse)", "verses by reference"),
    ("idx_verses_place", "verses (book, book_index)", "verses by place in the book"),
    ("idx_verse_words", "verse_words (book, book_index)", "the words of each verse"),
    ("idx_books", "books (book)", "the books"),
]


# In a Word Atlas results file the plain table names are made as
# temporary views over the grid_ tables and the King James tables.
# verses and verse_words are put together from the results file's own
# text; an Aramaic root is read as its Hebrew cousin, as in the build.
RESULTS_VIEWS = {
    "settings": "SELECT key, value FROM grid_settings",
    "passages": "SELECT id, book, label, mean_score FROM grid_passages",
    "passage_span": "SELECT passage_id, book, first_index, last_index FROM grid_span",
    "roots": "SELECT root, gloss, passages_holding, shadow, grp FROM grid_roots",
    "fingerprints": "SELECT passage_id, root, weight FROM grid_fingerprints",
    "links": "SELECT a, b, score, adjusted, order_roots, order_kept, ordered FROM grid_links",
    "books": "SELECT book, order_index, section FROM grid_books",
    "verses": """SELECT p.book, v.chapter, v.verse, p.book_index, v.text
                 FROM grid_verse_place p JOIN kjv_verses v ON v.verse_id = p.verse_id""",
    "verse_words": """SELECT p.book, p.book_index, COALESCE(m.hebrew, t.strongs) AS root,
                             t.word AS surface
                      FROM grid_verse_place p
                      JOIN kjv_tags t ON t.verse_id = p.verse_id
                      LEFT JOIN grid_aramaic m ON m.aramaic = t.strongs""",
}


class DataProblem(Exception):
    """The data file is missing, unreadable or from an older build."""


# =============================================================================
# Looking things up afterwards (reads passages.db only; computes nothing)
# =============================================================================

class Find:
    """One passage found for a chosen passage, with its measures."""

    def __init__(self, a, a_label, b, b_label, book, section, score, adjusted, ordered,
                 order_roots, order_kept, span):
        self.a = a                      # the chosen passage
        self.a_label = a_label
        self.b = b                      # the passage found
        self.b_label = b_label
        self.book = book                # the found passage's book
        self.section = section          # ... and its part of the Old Testament
        self.score = score
        self.adjusted = adjusted
        self.ordered = ordered
        self.order_roots = order_roots  # shared rare roots (None = not measured)
        self.order_kept = order_kept    # ... and how many keep their order
        self.span = span                # (first verse, last verse) as places in the book
        self.roots = None               # the strongest shared roots, filled when needed
        self.light = None               # (light roots, roots counted), filled with roots

    @property
    def order_text(self):
        """The order measure as printed: 5/6, or a dash when not measured."""
        if self.order_roots is None or self.order_roots < 2:
            return "-"
        return f"{self.order_kept}/{self.order_roots}"

    @property
    def light_text(self):
        """The light count as printed: 4/6, or a dash when there are no shadows."""
        return "-" if self.light is None else f"{self.light[0]}/{self.light[1]}"


class PassageReader:
    """Answers questions from passages.db.  Every answer is an indexed read."""

    # The ways a list can be ranked
    RANKINGS = ("score", "adjusted", "ordered")

    def __init__(self, path, progress=None):
        """
        Open the data.  progress, if given, is called with a line of
        text before each index is made, so a window can show what is
        happening the first time the data is opened.
        """
        if not os.path.exists(path):
            raise DataProblem(f"{os.path.basename(path)} was not found.")
        self.path = path
        name = os.path.basename(path)
        try:
            # A results file comes with its indexes; passages.db may need them made
            self.in_results = self.is_results_file(path)
            self.slow = False if self.in_results else not self.ensure_indexes(path, progress)
            # From here on the data is only read
            self.db = sqlite3.connect("file:" + path.replace("\\", "/") + "?mode=ro", uri=True)
            if self.in_results:
                for view, query in RESULTS_VIEWS.items():
                    self.db.execute(f"CREATE TEMP VIEW {view} AS {query}")
            self.settings = dict(self.db.execute("SELECT key, value FROM settings"))
        except sqlite3.Error as problem:
            raise DataProblem(f"{name} could not be read as passage data ({problem}).")
        if "groups" not in self.settings:
            raise DataProblem(f"{name} is from an older build and must be made again.")
        # The shadow at or below which a root is called light (None = no shadows)
        text = self.settings["light_cutoff"]
        self.light_cutoff = float(text) if text else None

    @staticmethod
    def is_results_file(path):
        """True when the file is a Word Atlas results file carrying the
        passage data in grid_ tables."""
        db = sqlite3.connect("file:" + path.replace("\\", "/") + "?mode=ro", uri=True)
        try:
            return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' "
                                   "AND name = 'grid_settings'").fetchone())
        finally:
            db.close()

    @classmethod
    def missing_indexes(cls, path):
        """The indexes the data does not yet have.  A results file is
        packed with its indexes, so it never has any to make."""
        if cls.is_results_file(path):
            return []
        db = sqlite3.connect("file:" + path.replace("\\", "/") + "?mode=ro", uri=True)
        try:
            have = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'index'")}
        finally:
            db.close()
        return [index for index in INDEXES if index[0] not in have]

    @classmethod
    def ensure_indexes(cls, path, progress=None):
        """
        Make any index that is missing.  Returns True when every index
        is in place, False when they could not be made (a folder that
        cannot be written to); the data can still be read then, slowly.
        """
        missing = cls.missing_indexes(path)
        if not missing:
            return True
        try:
            db = sqlite3.connect(path)
            for step, (name, columns, purpose) in enumerate(missing, start=1):
                if progress:
                    progress(f"Preparing the data for first use: {purpose} "
                             f"({step} of {len(missing)})")
                db.execute(f"CREATE INDEX IF NOT EXISTS {name} ON {columns}")
                db.commit()
            db.close()
            return True
        except sqlite3.Error:
            return False

    # -- what there is to choose from ---------------------------------------------

    def header_lines(self):
        """Two or three lines saying which build is being read."""
        s = self.settings
        where = "  (read from a Word Atlas results file)" if self.in_results else ""
        lines = [f"Passages built {s['built']} from {s['source']}{where}: window {s['window']} verses, "
                 f"step {s['step']}, chapter starts {s['chapter_starts']}, {s['passages']} passages",
                 f"Aramaic bridge: {s['aramaic']}.  Themes: {s['themes']}"]
        if self.light_cutoff is not None:
            lines.append(f"Light = shadow of {self.light_cutoff:.0f} or less.  "
                         f"Order bonus needs {s['order_min_roots']} shared rare roots.")
        return lines

    def header(self):
        print("\n".join(self.header_lines()))

    def books(self):
        """Every book in Bible order."""
        return [row[0] for row in self.db.execute("SELECT book FROM books ORDER BY order_index")]

    def sections(self):
        """The parts of the Old Testament, in order."""
        return [row[0] for row in self.db.execute(
            "SELECT section FROM books GROUP BY section ORDER BY MIN(order_index)")]

    def chapters(self, book):
        """The chapter numbers of a book."""
        return [row[0] for row in self.db.execute(
            "SELECT DISTINCT chapter FROM verses WHERE book = ? ORDER BY chapter", (book,))]

    def verse_numbers(self, book, chapter):
        """The verse numbers of a chapter."""
        return [row[0] for row in self.db.execute(
            "SELECT verse FROM verses WHERE book = ? AND chapter = ? ORDER BY verse",
            (book, chapter))]

    def groups(self):
        """The groups that can be set aside: [(name, roots in it)]."""
        return self.db.execute("SELECT grp, COUNT(*) FROM roots WHERE grp <> '' "
                               "GROUP BY grp ORDER BY grp").fetchall()

    def book_name(self, typed):
        """The book as the database spells it, ignoring capitals."""
        row = self.db.execute("SELECT book FROM books WHERE book = ? COLLATE NOCASE",
                              (typed,)).fetchone()
        if row is None:
            raise LookupError(f'No Old Testament book called "{typed}".')
        return row[0]

    # -- finding the chosen passage or passages -----------------------------------

    def passage_at(self, book, chapter, verse):
        """The passage in which a verse sits nearest the middle."""
        row = self.db.execute("SELECT book_index FROM verses WHERE book = ? AND chapter = ? "
                              "AND verse = ?", (book, chapter, verse)).fetchone()
        if row is None:
            raise LookupError(f"{book} {chapter}:{verse} is not in the text.")
        index = row[0]
        # Of the passages holding the verse, take the one centred closest to it
        return self.db.execute("""
            SELECT passage_id FROM passage_span
            WHERE book = ? AND first_index <= ? AND last_index >= ?
            ORDER BY ABS((first_index + last_index) / 2.0 - ?) LIMIT 1""",
                               (book, index, index, index)).fetchone()[0]

    def passage_around(self, reference):
        """The same, from a reference typed as 'Joel 2:28'."""
        found = REFERENCE.match(reference)
        if not found:
            raise LookupError('Write the verse like "Joel 2:28" or "1 Kings 8:22".')
        return self.passage_at(self.book_name(found.group(1)), int(found.group(2)),
                               int(found.group(3)))

    def passages_of_chapter(self, book, chapter):
        """Every passage that holds at least one verse of a chapter, in order."""
        span = self.db.execute("SELECT MIN(book_index), MAX(book_index) FROM verses "
                               "WHERE book = ? AND chapter = ?", (book, chapter)).fetchone()
        if span[0] is None:
            raise LookupError(f"{book} {chapter} is not in the text.")
        return [row[0] for row in self.db.execute(
            "SELECT passage_id FROM passage_span WHERE book = ? AND last_index >= ? "
            "AND first_index <= ? ORDER BY first_index", (book, span[0], span[1]))]

    def chapter_from(self, reference):
        """Book and chapter from a reference typed as 'Joel 2'."""
        found = CHAPTER_REFERENCE.match(reference)
        if not found:
            raise LookupError('Write the chapter like "Joel 2".')
        return self.book_name(found.group(1)), int(found.group(2))

    def label(self, passage_id):
        return self.db.execute("SELECT label FROM passages WHERE id = ?", (passage_id,)).fetchone()[0]

    def passage_text(self, passage_id):
        """The verses of a passage: [(chapter, verse, text)]."""
        book, first, last = self.db.execute(
            "SELECT book, first_index, last_index FROM passage_span WHERE passage_id = ?",
            (passage_id,)).fetchone()
        return self.db.execute(
            "SELECT chapter, verse, text FROM verses WHERE book = ? AND book_index BETWEEN ? AND ? "
            "ORDER BY book_index", (book, first, last)).fetchall()

    def passage_words(self, passage_id):
        """The tagged words of a passage: {(chapter, verse): [(root, word)]}."""
        book, first, last = self.db.execute(
            "SELECT book, first_index, last_index FROM passage_span WHERE passage_id = ?",
            (passage_id,)).fetchone()
        words = defaultdict(list)
        for chapter, verse, root, surface in self.db.execute("""
                SELECT v.chapter, v.verse, w.root, w.surface
                FROM verse_words w
                JOIN verses v ON v.book = w.book AND v.book_index = w.book_index
                WHERE w.book = ? AND w.book_index BETWEEN ? AND ?""", (book, first, last)):
            words[(chapter, verse)].append((root, surface))
        return words

    # -- the roots two passages share -----------------------------------------------

    @staticmethod
    def marks(count):
        """Question marks for an SQL IN list."""
        return ",".join("?" * count)

    def shared_roots(self, a, b, limit=6, without=()):
        """
        The roots two passages share, strongest first, read by a join:
        [(gloss, root, part of the score, shadow, passages holding, group)].
        Roots in the groups named by without are left out.
        """
        without = tuple(without)
        return self.db.execute(f"""
            SELECT r.gloss, f1.root, f1.weight * f2.weight AS part, r.shadow, r.passages_holding,
                   r.grp
            FROM fingerprints f1
            JOIN fingerprints f2 ON f2.root = f1.root AND f2.passage_id = ?
            JOIN roots r ON r.root = f1.root
            WHERE f1.passage_id = ? AND r.grp NOT IN ({self.marks(len(without))})
            ORDER BY part DESC LIMIT ?""", (b, a) + without + (limit,)).fetchall()

    def aside_parts(self, a, without):
        """For every stored link of a passage, the part of its score
        that is owed to roots in the groups being set aside."""
        without = tuple(without)
        if not without:
            return {}
        return dict(self.db.execute(f"""
            SELECT l.b, SUM(f1.weight * f2.weight)
            FROM links l
            JOIN fingerprints f2 ON f2.passage_id = l.b
            JOIN fingerprints f1 ON f1.passage_id = l.a AND f1.root = f2.root
            JOIN roots r ON r.root = f2.root
            WHERE l.a = ? AND r.grp IN ({self.marks(len(without))})
            GROUP BY l.b""", (a,) + without))

    def light_of(self, roots):
        """(light roots, roots counted) among shared roots; theme markers
        are not words and are left out.  None when there are no shadows."""
        shadows = [shadow for _, root, _, shadow, _, _ in roots
                   if not root.startswith(THEME_PREFIX) and shadow is not None]
        if self.light_cutoff is None or not shadows:
            return None
        return sum(1 for shadow in shadows if shadow <= self.light_cutoff), len(shadows)

    # -- the finds: one method serves the command line and the browser -------------

    def finds(self, passage_ids, without=(), outside=False, ranking="score", sections=None,
              min_score=0.0, min_order=0, min_light=0, limit=25):
        """
        The passages closest to the chosen passage or passages, narrowed
        by whatever filters are given.  Returns (finds to show, how many
        finds passed the filters in all).

        without     groups of roots to set aside
        outside     only passages in other books
        ranking     score, adjusted or ordered
        sections    only passages in these parts of the Old Testament
        min_score   only links scoring at least this
        min_order   only links with at least this many rare roots in order
        min_light   only links with at least this many light roots

        Overlapping windows of one book are folded into their best one.
        """
        chosen = set(passage_ids)
        candidates = []
        for a in passage_ids:
            a_label, a_book = self.db.execute(
                "SELECT label, book FROM passages WHERE id = ?", (a,)).fetchone()
            parts = self.aside_parts(a, without)
            for (b, b_label, score, adjusted, order_roots, order_kept, ordered,
                 book, first, last, section) in self.db.execute("""
                    SELECT p.id, p.label, l.score, l.adjusted, l.order_roots, l.order_kept,
                           l.ordered, s.book, s.first_index, s.last_index, k.section
                    FROM links l
                    JOIN passages p ON p.id = l.b
                    JOIN passage_span s ON s.passage_id = l.b
                    JOIN books k ON k.book = s.book
                    WHERE l.a = ?""", (a,)):
                if b in chosen or (outside and book == a_book):
                    continue
                if sections is not None and section not in sections:
                    continue
                if (order_kept or 0) < min_order:
                    continue
                # Take away what the set-aside roots earned.  The score and
                # the ordered score shrink in proportion; the adjusted
                # score loses the same amount as the score.
                if parts and score:
                    keep = max(0.0, score - parts.get(b, 0.0)) / score
                    adjusted -= score * (1 - keep)
                    score *= keep
                    ordered *= keep
                if score < min_score or score <= 0:
                    continue
                candidates.append(Find(a, a_label, b, b_label, book, section, score, adjusted,
                                       ordered, order_roots, order_kept, (first, last)))
        candidates.sort(key=lambda find: -getattr(find, ranking))

        shown, spans, total = [], [], 0
        for find in candidates:
            # Skip a window that shares verses with a better one already kept
            if any(find.book == book and find.span[0] <= last and first <= find.span[1]
                   for book, first, last in spans):
                continue
            # The shared roots are only read where they are needed: for
            # the rows to be shown, and for all rows when light is a filter
            if min_light or len(shown) < limit:
                find.roots = self.shared_roots(find.a, find.b, 6, without)
                find.light = self.light_of(find.roots)
                if min_light and find.light is not None and find.light[0] < min_light:
                    continue
            spans.append((find.book,) + find.span)
            total += 1
            if len(shown) < limit:
                shown.append(find)
        return shown, total

    def common_roots(self, passage_ids, without=(), outside=True, per_passage=25):
        """
        The roots found in most of the links of the chosen passages:
        (links looked at, [(links holding the root, gloss, root, shadow,
        passages holding, group)]).  A root that turns up in nearly every
        link is a candidate for setting aside.
        """
        counts, facts, links = Counter(), {}, 0
        for a in passage_ids:
            shown, _ = self.finds([a], without, outside, "score", limit=per_passage)
            for find in shown:
                links += 1
                for gloss, root, _, shadow, holding, group in \
                        self.shared_roots(find.a, find.b, 200, without):
                    counts[root] += 1
                    facts[root] = (gloss, root, shadow, holding, group)
        return links, [(count,) + facts[root] for root, count in counts.most_common()]

    # -- printing, for the command line ----------------------------------------------

    @staticmethod
    def root_text(gloss, root, shadow, group=""):
        """One shared root as it is printed: 'fast' H6685 [12].  A
        proper name carries a star after its number."""
        if root.startswith(THEME_PREFIX):
            return f"<{gloss}>"                 # a theme marker, not a word
        tail = "" if shadow is None else f" [{shadow:.0f}]"
        return f"'{gloss}' {root}{'*' if group == 'names' else ''}{tail}"

    def words_text(self, roots, limit=6):
        """A run of shared roots as printed, strongest first."""
        return ", ".join(self.root_text(g, r, s, grp) for g, r, _, s, _, grp in roots[:limit])

    @staticmethod
    def aside_text(without):
        return f", set aside: {', '.join(sorted(without))}" if without else ""

    def print_text(self, passage_id, indent="      "):
        for chapter, verse, text in self.passage_text(passage_id):
            print(f"{indent}{chapter}:{verse} {text}")

    def show(self, reference, outside=False, ranking="score", text=False, limit=25, without=()):
        """Print the passages closest to the one around a verse."""
        started = time.perf_counter()
        a = self.passage_around(reference)
        shown, total = self.finds([a], without, outside, ranking, limit=8 if text else limit)
        took = (time.perf_counter() - started) * 1000
        self.header()
        print(f"Passages closest to {self.label(a)} (the passage around {reference})"
              f"{', other books only' if outside else ''}, ranked by {ranking}"
              f"{self.aside_text(without)}")
        print("Overlapping windows are folded into their best one.  order = shared rare roots "
              "that keep their order.\nlight = how many of the strongest shared roots have a "
              "small shadow.  [ ] = shadow.  * = proper name.\n")
        if text:
            self.print_text(a, indent="  ")
            print()
        print(f"{'':>3} {'passage':<26} {'score':>6} {'adjusted':>9} {'ordered':>8} {'order':>6} "
              f"{'light':>5}  strongest shared roots")
        for rank, find in enumerate(shown, start=1):
            print(f"{rank:>3} {find.b_label:<26} {find.score:>6.3f} {find.adjusted:>9.3f} "
                  f"{find.ordered:>8.3f} {find.order_text:>6} {find.light_text:>5}  "
                  f"{self.words_text(find.roots)}")
            if text:
                self.print_text(find.b)
                print()
        print(f"\n{total} finds in all.  Lookup took {took:.0f} milliseconds.")

    def chapter(self, reference, outside=True, without=()):
        """Walk through a chapter passage by passage, with each one's best links."""
        book, chapter = self.chapter_from(reference)
        self.header()
        print(f"The passages of {book} {chapter}, each with its {CHAPTER_LINKS} closest passages "
              f"in other books (ranked by ordered{self.aside_text(without)})")
        print("Columns: passage, ordered score, order, light, strongest shared roots "
              "(* = proper name)\n")
        for a in self.passages_of_chapter(book, chapter):
            print(self.label(a))
            shown, _ = self.finds([a], without, outside, "ordered", limit=CHAPTER_LINKS)
            for find in shown:
                print(f"    {find.b_label:<26} {find.ordered:>6.3f} {find.order_text:>6} "
                      f"{find.light_text:>5}  {self.words_text(find.roots, 5)}")
            print()

    def pair(self, first, second):
        """Print everything two passages share, root by root."""
        a, b = self.passage_around(first), self.passage_around(second)
        self.header()
        print(f"{self.label(a)}  with  {self.label(b)}\n")
        row = self.db.execute("SELECT score, adjusted, order_roots, order_kept, ordered FROM links "
                              "WHERE a = ? AND b = ?", (a, b)).fetchone()
        roots = self.shared_roots(a, b, 60)
        total = sum(part for _, _, part, _, _, _ in roots)
        if not roots:
            print("These two passages share no weighted roots.")
            return
        if row is None:
            print(f"score {total:.3f} (not among each other's closest {self.settings['kept']}, "
                  f"so no adjusted score or order was stored)\n")
        else:
            order = "-" if row[2] is None or row[2] < 2 else f"{row[3]}/{row[2]}"
            print(f"score {row[0]:.3f}, adjusted {row[1]:.3f}, ordered {row[4]:.3f}, "
                  f"order {order}\n")
        print(f"{'share':>6}  {'root':<22} {'shadow':>7} {'passages':>9}  {'group':<9} English")
        for gloss, root, part, shadow, holding, group in roots:
            shadow_text = "" if shadow is None else f"{shadow:.0f}"
            print(f"{100 * part / total:>5.1f}%  {root:<22} {shadow_text:>7} {holding:>9}  "
                  f"{group:<9} {gloss}")
        print("\nshare = this root's part of the score.  "
              "passages = how many passages hold the root.")

    def common(self, reference, without=()):
        """Print the roots found in most of a chapter's links."""
        book, chapter = self.chapter_from(reference)
        links, rows = self.common_roots(self.passages_of_chapter(book, chapter), without)
        self.header()
        print(f"The roots found most often in the links of {book} {chapter} "
              f"({links} links looked at{self.aside_text(without)})")
        print("A root in nearly every link, with a large shadow, is a candidate for "
              "setting aside.\n")
        print(f"{'links':>6} {'share':>6}  {'root':<8} {'shadow':>7} {'passages':>9}  "
              f"{'group':<9} English")
        for count, gloss, root, shadow, holding, group in rows[:30]:
            if root.startswith(THEME_PREFIX):
                continue
            shadow_text = "" if shadow is None else f"{shadow:.0f}"
            print(f"{count:>6} {100 * count / links:>5.0f}%  {root:<8} {shadow_text:>7} "
                  f"{holding:>9}  {group:<9} {gloss}")

    def print_groups(self):
        """Print the groups that can be set aside."""
        self.header()
        print("\nGroups that can be set aside with --without (edit set_aside.tsv to change them):\n")
        for group, count in self.groups():
            print(f"  {group:<10} {count:>5} roots")
