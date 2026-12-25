#!/usr/bin/env python3
"""
Word Atlas - Passage Browser (a window on the passage experiment)
=================================================================

Pick a book, a chapter and, if you wish, a verse.  The window lists the
passages elsewhere in the Old Testament that are closest to what you
picked.  A row of filters across the top then narrows the list: tick or
change any of them, in any mix, and the list below shrinks at once.  A
bar shows how many finds are left out of how many there were.

This program only reads passages.db.  It works nothing out for itself,
so every change of a filter is answered at once.

THE DATA FILE.  The program reads one data file, and it can be either
of two kinds.  "Open data file" on the title band chooses it, and the
choice is remembered:

    passages.db      the experiment's own file (the one in the packed zip)
    a .wadb file     a Word Atlas dataset, the file the Reader opens, once
                     it carries the passage data.  It is a zip, so it is
                     unpacked the first time into the folder "datasets"
                     beside this program and read from there.
    a results .db    an unpacked Word Atlas results file, read where it is

It needs two things beside it: passages.db, and the reading code.  In
the Word Atlas folder the reading code is the file passage_reader.py.
In the copy packed for other people it is part of this file, so they
have one program and one data file.

The first time a packed data file is opened, the program prepares it
for quick lookups (it makes the indexes).  That is done once.

The window, top to bottom
-------------------------
    the title    the name of the program on a light blue band, with the
                 Help and Save buttons
    Search       the present search written in shorthand, with a number;
                 the drop-down holds past searches, newest first, and
                 picking one brings it back
    Look at      book, chapter, verse (or the whole chapter)
    Set aside    groups of roots that get in the way (names, numbers ...);
                 a ticked group is left out of the scores and the lists
    Look in      the parts of the Old Testament to search; other books only
    At least     a lowest score, a lowest count of roots in order, a
                 lowest count of light roots; how to rank; how many to show
    the bar      finds left after the filters, out of finds before them
    the list     one find per row; click a row to read both passages
    the texts    the passage picked and the passage found, side by side,
                 with the words they share in bold

The shorthand for a search
--------------------------
One line that says everything a search was made of.  Parts that are at
their starting value are left out, so a plain search is short:

    Isaiah 6
    Isaiah 6:3 | -names -numbers | in Law+Poetry | order>=3 light>=2 | by score

    Isaiah 6, Isaiah 6:3   what was picked (a chapter, or the passage round a verse)
    -names -numbers        groups set aside
    in Law+Poetry          the only parts of the Old Testament looked in
    not History            the parts left out, when that is shorter to say
    same book too          passages of the same book were let in
    score>=0.10            the lowest score let in
    order>=3               the fewest roots in order let in
    light>=2               the fewest light roots let in
    by score               the ranking, when it is not "ordered"

Past searches are kept in search_history.json beside this program, so
they are still there the next time it is opened.

Run it (from the grid_eval_test folder) with a Python that has PyQt6,
for example the Word Atlas venv:

    ~/projects/word_atlas/venv/bin/python passage_browser.py

Author: Andrew Hopkins (with Claude)
"""

import html
import json
import os
import re
import sqlite3
import sys
import time
import zipfile

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog,
                             QDoubleSpinBox, QFileDialog, QFrame, QHBoxLayout, QHeaderView, QLabel,
                             QMainWindow, QMessageBox, QProgressBar, QPushButton, QSpinBox,
                             QSplitter, QTableWidget, QTableWidgetItem, QTextBrowser, QTextEdit,
                             QVBoxLayout, QWidget)

# The reading side: this window only asks it questions.  In the copy
# packed for other people, the code of passage_reader.py stands here
# in place of this import, so the program is a single file.
# --- the reading code: begin ---
from passage_reader import THEME_PREFIX, DataProblem, PassageReader
# --- the reading code: end ---

# The fine line drawn round the outer edge of the window, so it stands
# out from other windows behind it.  Width is in pixels.
BORDER_WIDTH = 2
BORDER_COLOR = "#000000"

# The band behind the title: a light tint of the blue used for the
# chosen row and the narrowing bar, with dark blue lettering
TITLE_BACKGROUND = "#d6e9f7"
TITLE_TEXT = "#12344d"

# Where things are kept, beside this program
HERE = os.path.dirname(os.path.abspath(__file__))
PASSAGES_DB = os.path.join(HERE, "passages.db")
# Where a .wadb dataset is unpacked, and where the last choice is kept
DATASETS_FOLDER = os.path.join(HERE, "datasets")
CHOICE_FILE = os.path.join(HERE, "passage_browser.json")
# The windows now open; kept here so a new one is not thrown away when
# the data file is changed
WINDOWS = []
HISTORY_FILE = os.path.join(HERE, "search_history.json")
SAVED_FOLDER = os.path.join(HERE, "saved_searches")
# How many past searches are remembered
HISTORY_KEPT = 300
# Changes made within this many seconds of each other count as one search
SAME_SEARCH_SECONDS = 2.5
# The most finds written to a text file
SAVE_LIMIT = 2000

# What the verse chooser says when no single verse is picked
WHOLE_CHAPTER = "whole chapter"

# A short explanation shown when the mouse rests on each filter
TIPS = {
    "names": "Proper names of persons, places and peoples (Pekah, Zion, Egypt).",
    "numbers": "Numbers and measures (two, seventh, cubit, shekel).",
    "divine": "The divine names and titles (the LORD, God, Almighty).",
    "speech": "Words of speaking (say, speak, saith, call, answer, behold).",
    "calendar": "Words of time (day, night, morning, month, year).",
    "themes": "The hand-made theme markers (Land and inheritance ...).",
}


# The documentation shown by the Help button
HELP_HTML = """
<h2>Passage Browser</h2>
<p>This program answers one question: <b>which other parts of the Old Testament are most
like the part I am looking at?</b>  It does not judge what a likeness means.  It finds
the candidates quickly so that you can read them and decide.</p>

<h3>How it works, in a few lines</h3>
<p>The Old Testament was cut into <b>passages</b> of ten verses.  A new passage starts
every five verses, and one also starts at the first verse of every chapter, so every
verse sits in at least two passages.  Each passage was given a <b>fingerprint</b>: the
Hebrew roots in it, by Strong's number, where an uncommon root counts for more than a
common one.  Every passage was then compared with every other, once, ahead of time.
The window only looks the answers up, which is why it is quick.</p>
<p>The Aramaic chapters of Ezra and Daniel are joined to the Hebrew by counting each
Aramaic root as its Hebrew cousin.</p>

<h3>Making a search</h3>
<ol>
<li><b>Look at.</b>  Choose a book and a chapter.  Leave Verse at "whole chapter" to
see the finds for every passage of the chapter together, or choose a verse to see the
finds for the one passage round that verse.</li>
<li><b>Narrow it.</b>  Tick or change anything in the three filter rows.  The list
below changes at once.  The filters can be mixed in any way.</li>
<li><b>Read a find.</b>  Click a row.  The passage you picked and the passage found
appear side by side, with the words they share in <b><u>bold and underlined</u></b>.</li>
</ol>

<h3>The filters</h3>
<p><b>Set aside</b> leaves a group of roots out of the search.  Some words get in the
way: they are exact and fairly rare, so they score well, but they say little about
whether one passage draws on another.  Two chapters that both name Pekah and Ahaz will
always match, and that match hides everything else they share.  Tick a group and the
part of each score that those roots earned is taken away.</p>
<table cellpadding="3">
<tr><td><b>Names</b></td><td>persons, places and peoples (Pekah, Zion, Egypt)</td></tr>
<tr><td><b>Numbers</b></td><td>numbers and measures (two, seventh, cubit)</td></tr>
<tr><td><b>Divine</b></td><td>the divine names and titles</td></tr>
<tr><td><b>Speech</b></td><td>say, speak, saith, call, answer, behold</td></tr>
<tr><td><b>Calendar</b></td><td>day, night, morning, month, year</td></tr>
<tr><td><b>Themes</b></td><td>the hand-made theme markers</td></tr>
</table>
<p><b>Look in</b> chooses the parts of the Old Testament to search.  "Other books
only" leaves out the book you are looking at, since a book is always most like
itself.</p>
<p><b>At least</b> sets lowest values.  A find must reach each one to stay in the
list.  "Rank by" chooses which score puts the list in order, and "Show" how many rows
to list.</p>

<h3>The columns</h3>
<table cellpadding="3">
<tr><td><b>From</b></td><td>the passage you picked</td></tr>
<tr><td><b>Found</b></td><td>the passage found for it</td></tr>
<tr><td><b>Part</b></td><td>the part of the Old Testament the found passage is in</td></tr>
<tr><td><b>Score</b></td><td>how alike the two fingerprints are, from 0 to 1</td></tr>
<tr><td><b>Order</b></td><td>5/6 means: of 6 rare roots the two share, 5 come in the
same order in both.  Roots in the same order point to one text following another.
The same roots in a jumbled order point only to a shared subject.</td></tr>
<tr><td><b>Light</b></td><td>4/6 means: of the 6 strongest shared roots, 4 have a small
shadow.  It tells you what kind of link this is, not how good it is.  A high count
rests on uncommon words; a low count rests on common words in an uncommon mix.  Both
kinds can be real.</td></tr>
<tr><td><b>Strongest shared roots</b></td><td>the roots that earned most of the score,
strongest first: the English word, the Strong's number, and the root's shadow in
square brackets.  A star marks a proper name.  A theme is shown in angle
brackets.</td></tr>
</table>

<h3>Words used here</h3>
<table cellpadding="3">
<tr><td><b>score</b></td><td>the plain likeness of two fingerprints</td></tr>
<tr><td><b>ordered</b></td><td>the score, raised by up to a half when five or more
shared rare roots keep their order better than chance would</td></tr>
<tr><td><b>adjusted</b></td><td>the score with each passage's own average taken away,
so a passage that is a little like everything does not crowd the list</td></tr>
<tr><td><b>shadow</b></td><td>the Word Atlas measure of how strongly a root pulls on
the words round it, over the whole Bible</td></tr>
<tr><td><b>light</b></td><td>having a shadow in the lightest third</td></tr>
<tr><td><b>folding</b></td><td>overlapping passages of one book that all match are
shown as one row, the best of them</td></tr>
</table>

<h3>The search line and past searches</h3>
<p>The <b>Search</b> line shows the present search in shorthand, with a number.  Every
search you make is numbered and kept.  Open the drop-down to see past searches, newest
first, and pick one to bring it back exactly.  Changes made within a couple of seconds
of each other count as one search.  The list is kept between sessions.</p>
<p>The shorthand leaves out anything at its starting value:</p>
<pre>Isaiah 6
Isaiah 6:3 | -names -numbers | in Law+Poetry | order&gt;=3 light&gt;=2 | by score</pre>
<table cellpadding="3">
<tr><td>Isaiah 6, Isaiah 6:3</td><td>what was picked</td></tr>
<tr><td>-names</td><td>a group set aside</td></tr>
<tr><td>in Law+Poetry</td><td>the only parts looked in</td></tr>
<tr><td>not History</td><td>the parts left out, when that is shorter to say</td></tr>
<tr><td>same book too</td><td>"Other books only" was not ticked</td></tr>
<tr><td>score&gt;=0.10, order&gt;=3, light&gt;=2</td><td>the lowest values asked for</td></tr>
<tr><td>by score</td><td>the ranking, when it is not "ordered"</td></tr>
</table>

<h3>Saving a search</h3>
<p><b>Save to text file</b> writes the present search to a plain text file: its
number and shorthand, the filters in words, and every find that passed the filters
(not only the rows on screen).  You are asked whether to add the verses of each
passage.  Files go in the folder <i>saved_searches</i> beside the program unless you
choose another place.</p>

<h3>The data file</h3>
<p>The program reads one data file.  <b>Open data file</b> chooses another, and the
choice is remembered.  It can be a <i>passages.db</i>, or a Word Atlas dataset
(a <i>.wadb</i> file, the one the Word Atlas Reader opens) once that carries the
passage data.  A .wadb is unpacked the first time into the folder <i>datasets</i>
beside the program.  The name of the file in use is at the bottom of the window.</p>

<h3>Finding what gets in the way</h3>
<p><b>What gets in the way?</b> lists the roots found in most of the links for what
you picked.  A root in nearly every link, with a large shadow, is a candidate for a
new group.  The groups live in the file <i>set_aside.tsv</i>, one root to a line.  Add
lines or make up a new group name, then rebuild, and a new tick box appears.</p>

<h3>Limits to keep in mind</h3>
<ul>
<li>It finds shared wording.  Two passages on one subject in different words will not
be found, unless a theme joins them.</li>
<li>It shows that two passages are alike, not which was written first.</li>
<li>Each passage keeps its 150 closest passages.  Setting a group aside re-ranks those
150; it does not search again for others.</li>
<li>The words in bold are matched by spelling within each verse, so now and then a
word is marked twice when only one of them carries the shared root.</li>
<li>Only the Old Testament is covered.</li>
</ul>
"""


# =============================================================================
# One search, and the list of past searches
# =============================================================================

class Search:
    """Everything a search was made of, and its number."""

    # The values the filters start with; the shorthand leaves these out
    START = {"verse": "", "without": [], "sections": None, "outside": True,
             "score": 0.0, "order": 0, "light": 0, "rank": "ordered"}

    def __init__(self, number, state, total=0):
        self.number = number        # counts from 1, in the order the searches were made
        self.state = state          # a plain dictionary, so it can be saved as JSON
        self.total = total          # how many finds it gave
        self.made = time.time()     # when it was made or last changed

    @property
    def title(self):
        """What was picked: 'Isaiah 6' or 'Isaiah 6:3'."""
        s = self.state
        verse = f":{s['verse']}" if s["verse"] else ""
        return f"{s['book']} {s['chapter']}{verse}"

    @property
    def shorthand(self):
        """The search on one line, leaving out anything at its starting value."""
        s = self.state
        parts = [self.title]
        if s["without"]:
            parts.append(" ".join(f"-{group}" for group in sorted(s["without"])))
        where = []
        if s["sections"] is not None:
            left_out = s.get("left_out") or []
            # Say it the shorter way: the parts looked in, or the parts left out
            if left_out and len(left_out) < len(s["sections"]):
                where.append("not " + "+".join(left_out))
            else:
                where.append("in " + ("+".join(s["sections"]) if s["sections"] else "nothing"))
        if not s["outside"]:
            where.append("same book too")
        if where:
            parts.append(", ".join(where))
        least = []
        if s["score"] > 0:
            least.append(f"score>={s['score']:.2f}")
        if s["order"] > 0:
            least.append(f"order>={s['order']}")
        if s["light"] > 0:
            least.append(f"light>={s['light']}")
        if least:
            parts.append(" ".join(least))
        if s["rank"] != self.START["rank"]:
            parts.append(f"by {s['rank']}")
        return " | ".join(parts)

    @property
    def line(self):
        """The search as it reads in the drop-down."""
        return f"{self.number}.  {self.shorthand}     ({self.total:,} finds)"

    def in_words(self):
        """The filters spelled out, for a saved text file."""
        s = self.state
        lines = [f"Looked at:      {self.title}"
                 + ("" if s["verse"] else "  (every passage of the chapter)")]
        lines.append("Set aside:      " + (", ".join(sorted(s["without"])) or "nothing"))
        lines.append("Looked in:      " + ("every part of the Old Testament" if s["sections"] is None
                                           else ", ".join(s["sections"]) or "nothing"))
        lines.append("Same book:      " + ("left out" if s["outside"] else "let in"))
        lines.append(f"At least:       score {s['score']:.2f}, roots in order {s['order']}, "
                     f"light roots {s['light']}")
        lines.append(f"Ranked by:      {s['rank']}")
        return lines


class SearchHistory:
    """The numbered list of past searches, kept in a JSON file."""

    def __init__(self, path):
        self.path = path
        self.searches = []          # oldest first
        self.load()

    def load(self):
        """Read past searches; a missing or damaged file just means none."""
        try:
            with open(self.path, encoding="utf-8") as f:
                for row in json.load(f):
                    self.searches.append(Search(row["number"], row["state"], row.get("total", 0)))
        except (OSError, ValueError, KeyError, TypeError):
            self.searches = []
        # Loaded searches are old: a new change must never be folded into one
        for search in self.searches:
            search.made = 0

    def save(self):
        """Write the list back; a failure to write is not worth stopping for."""
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump([{"number": s.number, "state": s.state, "total": s.total}
                           for s in self.searches], f, indent=1)
        except OSError:
            pass

    @property
    def last(self):
        return self.searches[-1] if self.searches else None

    def record(self, state, total):
        """
        Note a search.  The same search again changes nothing.  A change
        made straight after the last one is folded into it, so that
        ticking three boxes in a row is one search and not three.
        Returns the search that now stands for this state.
        """
        last = self.last
        if last is not None and last.state == state:
            last.total = total
            return last
        if last is not None and time.time() - last.made < SAME_SEARCH_SECONDS:
            last.state, last.total, last.made = state, total, time.time()
        else:
            number = last.number + 1 if last is not None else 1
            self.searches.append(Search(number, state, total))
            del self.searches[:-HISTORY_KEPT]
        self.save()
        return self.last


# =============================================================================
# The Help window
# =============================================================================

class HelpDialog(QDialog):
    """Shows the documentation.  It is not modal, so it can stay open
    beside the main window while you work."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Passage Browser - Help")
        self.resize(760, 720)
        layout = QVBoxLayout(self)
        browser = QTextBrowser()
        browser.setHtml(HELP_HTML)
        layout.addWidget(browser)
        close = QPushButton("Close")
        close.clicked.connect(self.close)
        layout.addWidget(close, alignment=Qt.AlignmentFlag.AlignRight)


# =============================================================================
# The dialog that lists what gets in the way
# =============================================================================

class CommonRootsDialog(QDialog):
    """
    Lists the roots found in most of the links of what is picked.  A
    root that sits in nearly every link is a candidate for a new group
    in set_aside.tsv.
    """

    def __init__(self, parent, title, links, rows):
        super().__init__(parent)
        self.setWindowTitle("What gets in the way")
        self.resize(640, 560)
        layout = QVBoxLayout(self)
        note = QLabel(f"The roots found most often in the links of {title} "
                      f"({links} links looked at).\nA root in nearly every link, with a large "
                      f"shadow, is a candidate for setting aside.  To set one aside, add a line "
                      f"for it to set_aside.tsv and rebuild.")
        note.setWordWrap(True)
        layout.addWidget(note)

        heads = ["Links", "Share", "Root", "Shadow", "Passages", "Group", "English"]
        table = QTableWidget(0, len(heads))
        table.setHorizontalHeaderLabels(heads)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        for count, gloss, root, shadow, holding, group in rows[:60]:
            if root.startswith(THEME_PREFIX):
                continue                    # a theme marker is not a word
            line = table.rowCount()
            table.insertRow(line)
            cells = [str(count), f"{100 * count / links:.0f}%", root,
                     "" if shadow is None else f"{shadow:.0f}", str(holding), group, gloss]
            for column, text in enumerate(cells):
                item = QTableWidgetItem(text)
                if column in (0, 1, 3, 4):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                table.setItem(line, column, item)
        table.resizeColumnsToContents()
        table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(table)

        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        layout.addWidget(close, alignment=Qt.AlignmentFlag.AlignRight)


# =============================================================================
# The main window
# =============================================================================

class PassageBrowser(QMainWindow):
    """The window: choosers, filters, the narrowing bar, the list and the texts."""

    def __init__(self, reader):
        super().__init__()
        self.reader = reader
        self.finds = []                 # the finds now in the list
        self.base_total = 0             # finds before any filter, for what is picked
        self.base_key = None            # what base_total was counted for
        self.loading = False            # True while the choosers are being filled
        self.history = SearchHistory(HISTORY_FILE)
        self.search = None              # the search now on screen
        self.help_window = None         # the Help window, once it has been opened

        self.setWindowTitle("Word Atlas - Passage Browser")
        self.resize(1320, 880)
        # Leave a thin strip free at the edge; paintEvent draws the line in it
        self.setContentsMargins(BORDER_WIDTH, BORDER_WIDTH, BORDER_WIDTH, BORDER_WIDTH)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addWidget(self.build_title_band())
        layout.addLayout(self.build_search_row())
        layout.addLayout(self.build_look_at_row())
        layout.addLayout(self.build_set_aside_row())
        layout.addLayout(self.build_look_in_row())
        layout.addLayout(self.build_at_least_row())
        layout.addLayout(self.build_narrowing_row())
        layout.addWidget(self.build_body(), stretch=1)

        self.statusBar().showMessage(f"Data file: {reader.path}     "
                                     + reader.header_lines()[0])
        # Open on the last search made, if there is one; otherwise on the
        # first chapter of the first book
        if self.history.last is not None:
            self.loading = True
            self.book_box.addItems(self.reader.books())
            self.loading = False
            self.restore(self.history.last)
        if self.search is None:
            self.fill_books()
        self.fill_history_box()

    def paintEvent(self, event):
        """Draw the line round the outer edge of the whole window."""
        super().paintEvent(event)
        painter = QPainter(self)
        pen = QPen(QColor(BORDER_COLOR))
        pen.setWidth(BORDER_WIDTH)
        pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)     # square corners
        painter.setPen(pen)
        # Half the width in from each edge, so the full line is inside the window
        inset = BORDER_WIDTH // 2
        painter.drawRect(inset, inset, self.width() - BORDER_WIDTH, self.height() - BORDER_WIDTH)
        painter.end()

    # -- building the rows ------------------------------------------------------------

    @staticmethod
    def row_label(text):
        """The name at the left of each row of controls, all the same width."""
        label = QLabel(f"<b>{text}</b>")
        label.setFixedWidth(84)
        return label

    def build_title_band(self):
        """The name of the program on a light blue band, with Help and Save."""
        band = QFrame()
        band.setObjectName("titleBand")
        band.setStyleSheet(f"#titleBand {{ background-color: {TITLE_BACKGROUND}; "
                           f"border-radius: 4px; }}")
        row = QHBoxLayout(band)
        row.setContentsMargins(12, 6, 8, 6)
        title = QLabel("Word Atlas  -  Passage Browser")
        title.setStyleSheet(f"color: {TITLE_TEXT}; font-size: 17px; font-weight: bold; "
                            f"background: transparent;")
        row.addWidget(title)
        hint = QLabel("which other parts of the Old Testament are most like this one?")
        hint.setStyleSheet(f"color: {TITLE_TEXT}; background: transparent;")
        row.addSpacing(16)
        row.addWidget(hint)
        row.addStretch(1)
        open_button = QPushButton("Open data file")
        open_button.setToolTip("Read another data file: a passages.db, or a Word Atlas "
                               "dataset (.wadb) that carries the passage data.")
        open_button.clicked.connect(self.open_data_file)
        row.addWidget(open_button)
        save = QPushButton("Save to text file")
        save.setToolTip("Write the present search, with every find that passed the filters, "
                        "to a plain text file.")
        save.clicked.connect(self.save_search)
        row.addWidget(save)
        help_button = QPushButton("Help")
        help_button.setToolTip("Open the documentation.")
        help_button.clicked.connect(self.show_help)
        row.addWidget(help_button)
        return band

    def build_search_row(self):
        """The present search in shorthand; the drop-down holds past searches."""
        row = QHBoxLayout()
        row.addWidget(self.row_label("Search"))
        self.history_box = QComboBox()
        self.history_box.setToolTip("The present search in shorthand.  Open the list to bring "
                                    "back a past search; the newest is at the top.")
        self.history_box.setMaxVisibleItems(18)
        self.history_box.activated.connect(self.history_chosen)
        row.addWidget(self.history_box, stretch=1)
        return row

    def build_look_at_row(self):
        """Book, chapter and verse."""
        row = QHBoxLayout()
        row.addWidget(self.row_label("Look at"))
        self.book_box = QComboBox()
        self.book_box.setMinimumWidth(170)
        self.chapter_box = QComboBox()
        self.chapter_box.setMinimumWidth(70)
        self.verse_box = QComboBox()
        self.verse_box.setMinimumWidth(130)
        self.book_box.currentIndexChanged.connect(self.book_changed)
        self.chapter_box.currentIndexChanged.connect(self.chapter_changed)
        self.verse_box.currentIndexChanged.connect(self.refresh)
        for caption, box in (("Book", self.book_box), ("Chapter", self.chapter_box),
                             ("Verse", self.verse_box)):
            row.addWidget(QLabel(caption))
            row.addWidget(box)
            row.addSpacing(10)
        row.addStretch(1)
        common = QPushButton("What gets in the way?")
        common.setToolTip("List the roots found in most of these links, to find the next "
                          "group worth setting aside.")
        common.clicked.connect(self.show_common_roots)
        row.addWidget(common)
        reset = QPushButton("Clear filters")
        reset.clicked.connect(self.clear_filters)
        row.addWidget(reset)
        return row

    def build_set_aside_row(self):
        """One tick box for each group of roots that can be set aside."""
        row = QHBoxLayout()
        row.addWidget(self.row_label("Set aside"))
        self.group_boxes = {}
        for group, count in self.reader.groups():
            box = QCheckBox(f"{group.capitalize()} ({count:,})")
            box.setToolTip(TIPS.get(group, f"The group '{group}' from set_aside.tsv."))
            box.stateChanged.connect(self.refresh)
            self.group_boxes[group] = box
            row.addWidget(box)
            row.addSpacing(6)
        row.addStretch(1)
        return row

    def build_look_in_row(self):
        """The parts of the Old Testament to search, and other books only."""
        row = QHBoxLayout()
        row.addWidget(self.row_label("Look in"))
        self.section_boxes = {}
        for section in self.reader.sections():
            box = QCheckBox(section)
            box.setChecked(True)
            box.stateChanged.connect(self.refresh)
            self.section_boxes[section] = box
            row.addWidget(box)
            row.addSpacing(6)
        row.addSpacing(20)
        self.outside_box = QCheckBox("Other books only")
        self.outside_box.setChecked(True)
        self.outside_box.setToolTip("Leave out passages in the same book as the one picked.")
        self.outside_box.stateChanged.connect(self.refresh)
        row.addWidget(self.outside_box)
        row.addStretch(1)
        return row

    def build_at_least_row(self):
        """Lowest score, order and light; ranking; how many to show."""
        row = QHBoxLayout()
        row.addWidget(self.row_label("At least"))

        self.score_spin = QDoubleSpinBox()
        self.score_spin.setRange(0.0, 1.0)
        self.score_spin.setSingleStep(0.01)
        self.score_spin.setDecimals(2)
        self.score_spin.setToolTip("Only finds scoring at least this.")

        self.order_spin = QSpinBox()
        self.order_spin.setRange(0, 20)
        self.order_spin.setToolTip("Only finds where at least this many shared rare roots "
                                   "come in the same order in both passages.")

        self.light_spin = QSpinBox()
        self.light_spin.setRange(0, 6)
        self.light_spin.setToolTip("Only finds where at least this many of the six strongest "
                                   "shared roots are light (have a small shadow).")

        self.rank_box = QComboBox()
        self.rank_box.addItems(["ordered", "score", "adjusted"])
        self.rank_box.setToolTip("ordered = the score raised when shared roots keep their order.\n"
                                 "score = the plain score.\n"
                                 "adjusted = the score with each passage's own average taken away.")

        self.limit_box = QComboBox()
        self.limit_box.addItems(["25", "50", "100", "200"])

        for caption, widget in (("Score", self.score_spin), ("Roots in order", self.order_spin),
                                ("Light roots", self.light_spin)):
            row.addWidget(QLabel(caption))
            row.addWidget(widget)
            row.addSpacing(10)
            widget.valueChanged.connect(self.refresh)
        row.addSpacing(20)
        for caption, widget in (("Rank by", self.rank_box), ("Show", self.limit_box)):
            row.addWidget(QLabel(caption))
            row.addWidget(widget)
            row.addSpacing(10)
            widget.currentIndexChanged.connect(self.refresh)
        row.addStretch(1)
        return row

    def build_narrowing_row(self):
        """The bar that shows how far the filters have narrowed the finds."""
        row = QHBoxLayout()
        row.addWidget(self.row_label("Finds"))
        self.narrow_bar = QProgressBar()
        self.narrow_bar.setTextVisible(False)
        self.narrow_bar.setFixedHeight(14)
        row.addWidget(self.narrow_bar, stretch=1)
        self.narrow_label = QLabel("")
        self.narrow_label.setMinimumWidth(330)
        row.addWidget(self.narrow_label)
        return row

    def build_body(self):
        """The list of finds above, the two passages side by side below."""
        heads = ["From", "Found", "Part", "Score", "Order", "Light", "Strongest shared roots"]
        self.table = QTableWidget(0, len(heads))
        self.table.setHorizontalHeaderLabels(heads)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        header = self.table.horizontalHeader()
        for column in range(len(heads) - 1):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)
        self.table.itemSelectionChanged.connect(self.row_chosen)

        self.left_text = QTextEdit()
        self.left_text.setReadOnly(True)
        self.right_text = QTextEdit()
        self.right_text.setReadOnly(True)
        texts = QSplitter(Qt.Orientation.Horizontal)
        texts.addWidget(self.left_text)
        texts.addWidget(self.right_text)

        body = QSplitter(Qt.Orientation.Vertical)
        body.addWidget(self.table)
        body.addWidget(texts)
        body.setStretchFactor(0, 3)
        body.setStretchFactor(1, 2)
        return body

    # -- the choosers ---------------------------------------------------------------

    def fill_books(self):
        """List the books and show the first chapter of the first one."""
        self.loading = True
        self.book_box.clear()
        self.book_box.addItems(self.reader.books())
        self.loading = False
        self.book_changed()

    def book_changed(self):
        """A new book: list its chapters."""
        if self.loading:
            return
        self.loading = True
        self.chapter_box.clear()
        self.chapter_box.addItems([str(n) for n in self.reader.chapters(self.book_box.currentText())])
        self.loading = False
        self.chapter_changed()

    def chapter_changed(self):
        """A new chapter: list its verses, with 'whole chapter' first."""
        if self.loading or not self.chapter_box.currentText():
            return
        self.loading = True
        self.verse_box.clear()
        self.verse_box.addItem(WHOLE_CHAPTER)
        self.verse_box.addItems([str(n) for n in self.reader.verse_numbers(
            self.book_box.currentText(), int(self.chapter_box.currentText()))])
        self.loading = False
        self.refresh()

    def picked(self):
        """What is picked: (a title for it, the ids of its passages)."""
        book = self.book_box.currentText()
        chapter = int(self.chapter_box.currentText())
        verse = self.verse_box.currentText()
        if verse == WHOLE_CHAPTER or not verse:
            return f"{book} {chapter}", self.reader.passages_of_chapter(book, chapter)
        passage = self.reader.passage_at(book, chapter, int(verse))
        return f"{book} {chapter}:{verse}", [passage]

    # -- the filters -----------------------------------------------------------------

    def without(self):
        """The groups ticked to be set aside."""
        return {group for group, box in self.group_boxes.items() if box.isChecked()}

    def sections(self):
        """The parts of the Old Testament ticked, or None when all are."""
        ticked = {section for section, box in self.section_boxes.items() if box.isChecked()}
        return None if len(ticked) == len(self.section_boxes) else ticked

    def clear_filters(self):
        """Put every filter back to where it started."""
        self.loading = True
        for box in self.group_boxes.values():
            box.setChecked(False)
        for box in self.section_boxes.values():
            box.setChecked(True)
        self.outside_box.setChecked(True)
        self.score_spin.setValue(0.0)
        self.order_spin.setValue(0)
        self.light_spin.setValue(0)
        self.loading = False
        self.refresh()

    # -- the search as a whole: reading it off the window and putting it back -------

    def state(self):
        """Everything the present search is made of, as a plain dictionary."""
        verse = self.verse_box.currentText()
        sections = self.sections()
        return {"book": self.book_box.currentText(),
                "chapter": int(self.chapter_box.currentText()),
                "verse": "" if verse == WHOLE_CHAPTER else verse,
                "without": sorted(self.without()),
                # kept in Bible order so the shorthand always reads the same way
                "sections": None if sections is None else
                            [name for name in self.section_boxes if name in sections],
                "left_out": [] if sections is None else
                            [name for name in self.section_boxes if name not in sections],
                "outside": self.outside_box.isChecked(),
                "score": round(self.score_spin.value(), 2),
                "order": self.order_spin.value(),
                "light": self.light_spin.value(),
                "rank": self.rank_box.currentText()}

    def restore(self, search):
        """Set every chooser and filter to what a past search had, then run it."""
        s = search.state
        if self.book_box.findText(s["book"]) < 0:
            return                      # a search from a database with other books
        self.loading = True
        self.book_box.setCurrentText(s["book"])
        self.chapter_box.clear()
        self.chapter_box.addItems([str(n) for n in self.reader.chapters(s["book"])])
        self.chapter_box.setCurrentText(str(s["chapter"]))
        self.verse_box.clear()
        self.verse_box.addItem(WHOLE_CHAPTER)
        self.verse_box.addItems([str(n) for n in self.reader.verse_numbers(
            s["book"], int(self.chapter_box.currentText()))])
        self.verse_box.setCurrentText(s["verse"] or WHOLE_CHAPTER)
        # A group or part that no longer exists is simply passed over
        for group, box in self.group_boxes.items():
            box.setChecked(group in s["without"])
        for section, box in self.section_boxes.items():
            box.setChecked(s["sections"] is None or section in s["sections"])
        self.outside_box.setChecked(s["outside"])
        self.score_spin.setValue(s["score"])
        self.order_spin.setValue(s["order"])
        self.light_spin.setValue(s["light"])
        self.rank_box.setCurrentText(s["rank"])
        self.loading = False
        # Running it must not count as a new search, so it is moved to
        # the end of the list first; record() then sees the same search
        self.history.searches.remove(search)
        self.history.searches.append(search)
        self.history.save()
        self.refresh()

    def fill_history_box(self):
        """List the searches in the drop-down, newest first."""
        self.history_box.blockSignals(True)
        self.history_box.clear()
        for search in reversed(self.history.searches):
            self.history_box.addItem(search.line, search.number)
        self.history_box.setCurrentIndex(0)
        self.history_box.blockSignals(False)

    def history_chosen(self, index):
        """A past search was picked from the drop-down: bring it back."""
        number = self.history_box.itemData(index)
        for search in self.history.searches:
            if search.number == number:
                if search is not self.history.last:
                    self.restore(search)
                return

    # -- saving a search to a text file ---------------------------------------------------

    def save_search(self):
        """Write the present search and all its finds to a plain text file."""
        if self.search is None:
            return
        answer = QMessageBox.question(
            self, "Save to text file",
            "Add the verses of each passage to the file?\n\n"
            "Yes gives a longer file you can read on its own.\n"
            "No gives the list of finds only.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            | QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Cancel:
            return
        with_text = answer == QMessageBox.StandardButton.Yes
        os.makedirs(SAVED_FOLDER, exist_ok=True)
        name = re.sub(r"[^A-Za-z0-9]+", "_", self.search.title).strip("_")
        suggested = os.path.join(SAVED_FOLDER, f"search_{self.search.number:03d}_{name}.txt")
        path, _ = QFileDialog.getSaveFileName(self, "Save to text file", suggested,
                                              "Text files (*.txt)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as out:
                out.write(self.search_report(with_text))
        except OSError as problem:
            QMessageBox.warning(self, "Save to text file", f"The file could not be written.\n{problem}")
            return
        self.statusBar().showMessage(f"Saved search {self.search.number} to {path}", 15000)

    def search_report(self, with_text):
        """The present search as plain text: what was asked, then every find."""
        _, passage_ids = self.picked()
        finds, total = self.reader.finds(
            passage_ids, self.without(), self.outside_box.isChecked(),
            self.rank_box.currentText(), self.sections(), self.score_spin.value(),
            self.order_spin.value(), self.light_spin.value(), SAVE_LIMIT)
        rank = self.rank_box.currentText()
        lines = ["Word Atlas - Passage Browser", "=" * 28, "",
                 f"Search {self.search.number}:  {self.search.shorthand}",
                 f"Saved:          {time.strftime('%Y-%m-%d %H:%M')}", ""]
        lines += self.search.in_words()
        lines += ["", f"Finds:          {total:,} of {self.base_total:,} before the filters", ""]
        lines += self.reader.header_lines()
        lines += ["",
                  "order = shared rare roots that keep their order (kept/shared).",
                  "light = how many of the six strongest shared roots have a small shadow.",
                  "[ ] = a root's shadow.  * = a proper name.  < > = a theme.", ""]
        if len(finds) < total:
            lines += [f"Only the first {len(finds):,} finds are listed.", ""]
        lines.append(f"{'':>4} {'from':<26} {'found':<26} {'part':<15} {rank:>8} {'order':>6} "
                     f"{'light':>5}  strongest shared roots")
        for place, find in enumerate(finds, start=1):
            lines.append(f"{place:>4} {find.a_label:<26} {find.b_label:<26} {find.section:<15} "
                         f"{getattr(find, rank):>8.3f} {find.order_text:>6} {find.light_text:>5}  "
                         f"{self.reader.words_text(find.roots or [])}")
        if with_text:
            lines += ["", "", "THE PASSAGES", "=" * 12]
            for place, find in enumerate(finds, start=1):
                lines += ["", f"{place}.  {find.a_label}  with  {find.b_label}", ""]
                for label, passage in ((find.a_label, find.a), (find.b_label, find.b)):
                    lines.append(f"  {label}")
                    lines += [f"    {chapter}:{verse} {text}"
                              for chapter, verse, text in self.reader.passage_text(passage)]
                    lines.append("")
        return "\n".join(lines) + "\n"

    # -- changing the data file ---------------------------------------------------------

    def open_data_file(self):
        """Choose another data file and open a fresh window on it."""
        path, _ = QFileDialog.getOpenFileName(
            self, "Open data file", os.path.dirname(self.reader.path),
            "Passage data (*.db *.wadb);;All files (*)")
        if not path:
            return
        reader = open_reader(QApplication.instance(), path)
        if reader is None:
            return                      # the reason has been shown; keep this window
        remember_choice(path)
        # The filter rows are made from the data, so a new window is
        # simpler and surer than refitting this one
        window = PassageBrowser(reader)
        WINDOWS.append(window)
        window.show()
        WINDOWS.remove(self)
        self.close()

    # -- help ------------------------------------------------------------------------------

    def show_help(self):
        """Open the documentation, or bring it to the front if it is open."""
        if self.help_window is None:
            self.help_window = HelpDialog(self)
        self.help_window.show()
        self.help_window.raise_()
        self.help_window.activateWindow()

    # -- filling the list ------------------------------------------------------------

    def refresh(self):
        """Ask the reader for the finds under the present filters and show them."""
        if self.loading or not self.chapter_box.currentText():
            return
        try:
            title, passage_ids = self.picked()
        except LookupError as problem:
            self.statusBar().showMessage(str(problem))
            return
        outside = self.outside_box.isChecked()
        # The count before any filter is taken once for each thing picked
        # (and for each ranking, since which overlapping window is kept
        # depends on the ranking)
        ranking = self.rank_box.currentText()
        key = (tuple(passage_ids), outside, ranking)
        if key != self.base_key:
            self.base_total = self.reader.finds(passage_ids, outside=outside, ranking=ranking,
                                                limit=0)[1]
            self.base_key = key
        self.finds, total = self.reader.finds(
            passage_ids, self.without(), outside, self.rank_box.currentText(), self.sections(),
            self.score_spin.value(), self.order_spin.value(), self.light_spin.value(),
            int(self.limit_box.currentText()))
        self.show_narrowing(title, total)
        self.fill_table()
        # Number the search and put it at the top of the list of searches
        self.search = self.history.record(self.state(), total)
        self.fill_history_box()

    def show_narrowing(self, title, total):
        """Set the bar and the words beside it."""
        self.narrow_bar.setRange(0, max(1, self.base_total))
        self.narrow_bar.setValue(min(total, self.base_total))
        shown = len(self.finds)
        words = f"{total:,} of {self.base_total:,} finds for {title}"
        if shown < total:
            words += f"  (showing the first {shown})"
        self.narrow_label.setText(words)

    def fill_table(self):
        """Write the finds into the list, one row each."""
        self.table.setRowCount(0)
        self.left_text.clear()
        self.right_text.clear()
        for find in self.finds:
            line = self.table.rowCount()
            self.table.insertRow(line)
            score = getattr(find, self.rank_box.currentText())
            cells = [find.a_label, find.b_label, find.section, f"{score:.3f}",
                     find.order_text, find.light_text, self.reader.words_text(find.roots or [])]
            for column, text in enumerate(cells):
                item = QTableWidgetItem(text)
                if column in (3, 4, 5):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(line, column, item)
        if self.finds:
            self.table.selectRow(0)

    # -- reading a find ----------------------------------------------------------------

    def row_chosen(self):
        """A row was clicked: show both passages with their shared words in bold."""
        rows = self.table.selectionModel().selectedRows()
        if not rows or rows[0].row() >= len(self.finds):
            return
        find = self.finds[rows[0].row()]
        # Every root the two share, less the groups set aside
        shared = {root for _, root, _, _, _, _ in
                  self.reader.shared_roots(find.a, find.b, 500, self.without())}
        self.left_text.setHtml(self.passage_html(find.a, find.a_label, shared))
        self.right_text.setHtml(self.passage_html(find.b, find.b_label, shared))

    def passage_html(self, passage_id, label, shared):
        """A passage as HTML, with the words of shared roots in bold."""
        words = self.reader.passage_words(passage_id)
        lines = [f"<h3>{html.escape(label)}</h3>"]
        for chapter, verse, text in self.reader.passage_text(passage_id):
            marked = {word.lower() for root, word in words.get((chapter, verse), ())
                      if root in shared}
            lines.append(f"<p><b>{chapter}:{verse}</b> {self.mark_words(text, marked)}</p>")
        return "".join(lines)

    @staticmethod
    def mark_words(text, marked):
        """Put the marked words of a verse in bold and underline."""
        safe = html.escape(text)
        if not marked:
            return safe
        # Longest first, so "threshingfloor" is not broken by "floor"
        pattern = "|".join(re.escape(html.escape(word))
                           for word in sorted(marked, key=len, reverse=True))
        return re.sub(rf"\b({pattern})\b", r"<b><u>\1</u></b>", safe, flags=re.IGNORECASE)

    # -- what gets in the way ------------------------------------------------------------

    def show_common_roots(self):
        try:
            title, passage_ids = self.picked()
        except LookupError as problem:
            QMessageBox.information(self, "Passage Browser", str(problem))
            return
        links, rows = self.reader.common_roots(passage_ids, self.without(),
                                               self.outside_box.isChecked())
        if not links:
            QMessageBox.information(self, "Passage Browser", "There are no links to look at.")
            return
        CommonRootsDialog(self, title, links, rows).exec()


# =============================================================================
# Starting the program
# =============================================================================

def remembered_choice():
    """The data file chosen last time, or passages.db beside the program."""
    try:
        with open(CHOICE_FILE, encoding="utf-8") as f:
            path = json.load(f).get("data_file", "")
        if path and os.path.exists(path):
            return path
    except (OSError, ValueError, AttributeError):
        pass
    return PASSAGES_DB


def remember_choice(path):
    """Keep the choice of data file for next time."""
    try:
        with open(CHOICE_FILE, "w", encoding="utf-8") as f:
            json.dump({"data_file": path}, f, indent=1)
    except OSError:
        pass                            # not worth stopping for


def unpack_dataset(path, say):
    """
    A .wadb is a zip holding results.db.  Unpack that once into the
    datasets folder and return where it was put.  Any other file is
    returned as it is.  say(text) shows what is going on.
    """
    if not zipfile.is_zipfile(path):
        return path
    with zipfile.ZipFile(path) as archive:
        try:
            inside = archive.getinfo("results.db")
        except KeyError:
            raise DataProblem(f"{os.path.basename(path)} is not a Word Atlas dataset "
                              f"(it holds no results.db).")
        folder = os.path.join(DATASETS_FOLDER, os.path.splitext(os.path.basename(path))[0])
        target = os.path.join(folder, "results.db")
        # Unpacked before, and still the same size: use it as it is
        if os.path.exists(target) and os.path.getsize(target) == inside.file_size:
            return target
        say(f"Unpacking {os.path.basename(path)} "
            f"({inside.file_size / 1_000_000:,.0f} MB) ...")
        os.makedirs(folder, exist_ok=True)
        archive.extract(inside, folder)
    return target


def open_reader(app, path):
    """
    Open a data file.  Unpacking a dataset, or making the indexes of a
    freshly packed passages.db, takes a little while the first time, so
    a small notice says what is happening.  Returns None when the data
    cannot be used, after saying why.
    """
    if not os.path.exists(path):
        QMessageBox.critical(None, "Passage Browser",
                             f"The data file was not found:\n{path}\n\n"
                             "passages.db should sit in the same folder as this program, or "
                             "use Open data file to choose another.")
        return None
    notice = QLabel("")
    notice.setWindowTitle("Passage Browser")
    notice.setAlignment(Qt.AlignmentFlag.AlignCenter)
    notice.setMinimumSize(560, 110)
    notice.setStyleSheet(f"background-color: {TITLE_BACKGROUND}; color: {TITLE_TEXT}; "
                         f"font-size: 14px; border: {BORDER_WIDTH}px solid {BORDER_COLOR};")

    def say(line):
        """Show a step in the notice."""
        notice.setText(line + "\n\nThis is done once.")
        notice.show()
        app.processEvents()

    try:
        data = unpack_dataset(path, say)
        reader = PassageReader(data, say)
    except (DataProblem, sqlite3.Error, OSError, zipfile.BadZipFile) as problem:
        notice.close()
        QMessageBox.critical(None, "Passage Browser",
                             f"The data could not be opened.\n\n{problem}\n\n"
                             "A Word Atlas dataset can be read only once it carries the "
                             "passage data.")
        return None
    notice.close()
    if reader.slow:
        QMessageBox.information(
            None, "Passage Browser",
            "This folder cannot be written to, so the data could not be prepared for quick "
            "lookups.\n\nThe program will work, but slowly.  Copy the folder to a place you "
            "can write to (not a read-only drive or a zip file) and start it from there.")
    return reader


def main():
    app = QApplication(sys.argv)
    reader = open_reader(app, remembered_choice())
    if reader is None:
        return 1
    window = PassageBrowser(reader)
    WINDOWS.append(window)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
