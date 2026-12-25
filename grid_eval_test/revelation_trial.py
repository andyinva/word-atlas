#!/usr/bin/env python3
"""
Word Atlas - Revelation trial: finding allusions to the Old Testament
=====================================================================

A one-off trial of one question: can the atlas's own data find the Old
Testament passages that a chapter of Revelation alludes to, and say
whether each allusion follows the Greek Old Testament (the Septuagint)
or the Hebrew?

Nothing is written into lxx.db or atlas.db.  The report goes to the
screen and to a text file in this folder.

Two routes
----------
Every verse of Revelation is searched for twice.

    the Greek route    Revelation's Greek (the Textus Receptus words, the
                       Greek behind the King James) against the
                       Septuagint, by the Strong's numbers they share.
                       The Apocrypha are kept in.
    the Hebrew route   Each Greek root of the verse is first read as the
                       Hebrew root or roots it usually translates (the
                       "equivalents", below), and the verse is then set
                       against the Hebrew text.

A passage found by both routes is marked "both".  One found only by the
Greek route is marked LXX, one found only by the Hebrew route HEB.  A
HEB find also says when the Greek Old Testament lacks those verses
altogether, which is the plainest sign that Revelation is following
the Hebrew: Greek Jeremiah, for one, does not have most of Jeremiah
51:44-49.

The equivalents: which Hebrew root a Greek root stands for
----------------------------------------------------------
No table of these is brought in from outside.  It is worked out here
from lxx.db itself.  Every Septuagint verse is tied to the King James
verse it answers to, and so is every Hebrew verse, which pairs the two
texts verse by verse.  It is done in two passes.

    First pass   Every Greek root and Hebrew root that turn up in the
                 same paired verses get a Dice score: twice the verses
                 holding both, over the verses holding either one.
    Second pass  Inside each paired verse the roots are LINKED one to
                 one: the pair with the best Dice score is linked first,
                 then the best pair among the roots still free, and so
                 on.  A root is linked once in a verse.

An equivalent is a Hebrew root that a Greek root was linked to in at
least one in ten of its verses.  The second pass matters.  Without it a
Greek root is also joined to the words that merely keep it company:
"cast" was read as "lot", because the two stand together in "cast
lots".  With it, "lot" is taken by its own Greek word and "cast" is
left to find the Hebrew verbs it really translates.  The table is
saved as greek_hebrew_equivalents.tsv so it can be read and judged.

How it differs from the passage grid
------------------------------------
The passage grid asks how alike two passages of ten verses are.  An
allusion is smaller: a phrase of two to five words, and one verse of
Revelation often joins two sources.  So here:

    a Revelation unit   is one verse
    an Old Testament    is a window of three verses, moved a verse at a time
    unit
    the score           asks how many of the Revelation verse's uncommon
                        roots turn up together in the window
    several finds       are kept for every verse, no more than two from
                        one book, so a second source can show
    names               are left in: Babylon, Gog and Balaam ARE the allusion

The score, in plain words
-------------------------
Each root has a rarity: the fewer windows hold it, the more it counts.
A root that Revelation itself uses in a great many verses (angel,
seven, throne) is turned down, since it would match everywhere.  For a
verse and a window, the rarities of the roots they share are added up
(each squared, so one rare root outweighs several common ones), and the
sum is divided by the window's own weight so that a wordy window gains
nothing by its length.

A find needs at least TWO UNCOMMON roots (roots in no more than 1
window in 20).  Common roots such as 'all', 'saying' and 'great' add a
little to a find but can never make one by themselves.

The two routes score on different scales, so they are compared by
place, not by score: where a passage came in each route's own list.

Checking against a list
-----------------------
revelation_allusions.tsv, beside this script, holds the 231 allusions
of the sheet "Revelation's allusions to the Old Testament".  For each
one listed for the chapter, the report says where the listed passage
came by each route.  The list is a working one and can be edited; a
different list can be passed with --key.

"all" runs every chapter and prints one line of counts for each, with
no finds, to see how the method does on chapters it was not tuned on.

The English route
-----------------
A third route sets the English of Revelation against the English of
the Old Testament, one translation against itself.  The translators met
every gap the other two routes fall into and closed many of them in
their English: 'seal' the noun and 'seal' the verb are two Strong's
numbers and one English word; two Greek words for a lamb are both
'lamb'; Greek, Hebrew and Aramaic all arrive as English; and a phrase
missing from one Greek edition ('ten thousand times ten thousand', Rev
5:11) stands in the King James.

It cannot say whether Revelation follows the Septuagint or the Hebrew,
since it sees neither.  It is marked on its own: "+E" after the mark
when the English route also found the passage within ten places, ENG
when it alone did.  And it errs the other way from the Greek: one
English word stands for several originals.

The King James comes from atlas.db.  Any other translation (--english
YLT, --english ERV, --english BST for Brenton's Septuagint) comes from
atlas_source.db, as it stands there: a translation that numbers its
verses another way (Brenton's Psalms and Jeremiah, the Jewish
Publication Society's Old Testament) is NOT renumbered here, so its
finds in those books point at the wrong King James verses.  Words are
brought to their stems by the table in translations_index.db and the
atlas's own stop list is used; without them words are compared as
written.

Three states for a word: counted, shown, left out
-------------------------------------------------
Names and number words get in the way.  Any list of the tribes matches
Revelation 7; 'eleventh, twelfth' matches the priestly courses of
1 Chronicles.  Yet a name is often the allusion itself: Balaam, Jezebel,
Sodom.  So a word of the English route is in one of three states.

    counted     adds to the score, as any word does
    shown       printed among the shared words in [brackets], but adds
                nothing to the score and cannot help make a find
    left out    not counted and not printed

The words are put in GROUPS, and a switch puts a whole group in a
state.  Two groups so far:

    names      a word the King James always prints with a capital
               inside a sentence (Reuben, Babylon, Euphrates).  The
               divine names are not in the group.
    numbers    the counting words and the ordinals (seven, twelve,
               thousand, third, twelfth).  'first' is not in the group:
               "the first and the last" is more than a count.

    --names on | kept | shown | off      (kept is the default)
    --numbers on | shown | off           (shown is the default)

"kept" is the middle ground for names: a name that is more than a name
is counted, the others are shown.  The rule: a name is counted unless
it stands in a LIST of names, and a list is a verse of Revelation with
five names or more, or one with three or more whose neighbouring verse
also has three or more.  Jezebel (2:20), Sodom and Egypt (11:8) and
Balaam, Balac and Israel (2:14) count; the tribes of 7:5-8 do not.  names_kept.tsv, beside this
script, overrides the rule name by name: "yes" in its keep column and
the name always counts, "no" and it never does.  The file is written
the first time with every name in Revelation and an empty keep column.

The switches act on the English route and the vote.  The Greek and
Hebrew routes still count every root, names among them.

The vote of the translations
----------------------------
One translation finding a passage may be luck: its translators happened
to use the same two uncommon words in both places.  Twenty-one
translations are twenty-one tries, so "some translation finds it" is
too easy a test.  The vote turns that round.  For every verse of
Revelation, each translation's English route names its ten best
passages; a passage is then counted by how many translations name it,
and by how many FAMILIES of translations, since the King James and its
revisions agreeing with one another is one witness and not nine.  The
families are the ones atlas_translations.py measured and stored in
translations_index.db.

A passage many families name is not luck.  "vote all" shows it: of the
passages named by one family alone, few are on the list of known
allusions; of those named by most families, many are.  The vote also
works on passages that are on no list, which the score against the
list cannot do.

"vote list" writes the reading list: every passage named by eight
families or more, in Revelation's order and numbered, with its vote,
its place by the Greek and Hebrew routes, the mark those give it (LXX,
HEB, both, or ENG when neither found it), whether it is on the list of
known allusions, and the King James of both passages with the shared
words in capitals.  It is a list to be READ and judged; eight families
was chosen to miss little, so some rows share a subject and no more.
It is written twice: revelation_reading_list.txt to read, and
revelation_reading_list.tsv with empty Verdict and Note columns to fill
in.  Verdicts already in the .tsv are carried over when the list is
made again.

The first vote reads every translation and takes a minute or two.  The
finds are kept in revelation_votes_cache.json, so the next vote is
quick; --rebuild makes the file afresh.

The Aramaic chapters
--------------------
Daniel 2:4 to 7:28 and parts of Ezra are in Aramaic, and Aramaic words
have Strong's numbers of their own: 'throne' is H3678 in Hebrew and
H3764 in Aramaic.  The equivalents are Hebrew roots, so without help
the Hebrew route cannot see Daniel 7 at all.  The passage grid met the
same gap and mended it with aramaic_pairs.tsv (written by
passage_eval.py build), which pairs each Aramaic root with its Hebrew
counterpart.  When that file is in this folder, the pairs marked as
joined are used here too: an Aramaic root is read as its Hebrew
counterpart before anything is counted.

Asking why
----------
--why takes a listed allusion that was not found and shows the working:
the best window on the listed verses by each route, the roots it shares
with the verse of Revelation, which of those are uncommon, and where it
would come if ONE uncommon root were enough.  Then it prints what was
not shared on each side, word beside number, so that a near miss can be
seen, and the words of the verse that were never counted (stop words,
and words that are not in the Textus Receptus as lxx.db has it): 'seal' the noun in Revelation against 'seal' the verb in Isaiah
are two Strong's numbers, and the count takes them for two words.

Usage (from the grid_eval_test folder)
--------------------------------------
    python3 revelation_trial.py                 Revelation 18
    python3 revelation_trial.py 1               another chapter
    python3 revelation_trial.py 18 --top 8      more finds per verse (default 6)
    python3 revelation_trial.py 18 --window 5   wider windows (default 3)
    python3 revelation_trial.py all             every chapter, the counts only
    python3 revelation_trial.py 1 --key other_list.tsv  check against another list
    python3 revelation_trial.py --equivalents G906      the Hebrew roots one Greek root stands for
    python3 revelation_trial.py --why 5                 why each listed allusion of a chapter was missed
    python3 revelation_trial.py --why "5:11 = Dan 7:10" why one verse did or did not find one passage
    python3 revelation_trial.py --why all               every chapter: the misses counted by kind
    python3 revelation_trial.py all --english YLT       the English route by another translation
    python3 revelation_trial.py all --english off       the Greek and Hebrew routes alone, as before
    python3 revelation_trial.py versions                the English route by every translation in turn
    python3 revelation_trial.py versions KJV,YLT,ERV    by a few of them
    python3 revelation_trial.py vote 5                  chapter 5: the passages the translations agree on
    python3 revelation_trial.py vote all                every chapter: does the vote tell true from chance?
    python3 revelation_trial.py vote 5 --families 1     show passages named by one family too (default 2)
    python3 revelation_trial.py vote all --rebuild      read the translations again
    python3 revelation_trial.py vote list               the reading list: every passage 8 families name
    python3 revelation_trial.py vote list --families 10 a shorter, surer list
    python3 revelation_trial.py vote list --names on    names counted like any word (also kept, shown, off)
    python3 revelation_trial.py vote list --numbers on  number words counted (also shown, off)

Fixed vocabulary used here
--------------------------
    unit        one verse of Revelation, or one window of an Old Testament text
    route       the Greek route, the Hebrew route or the English route (above)
    equivalent  a Hebrew root that a Greek root usually translates
    linked      paired one to one with a root of the other text inside a verse
    rarity      how uncommon a root is among the windows of its text
    uncommon    in no more than 1 window in 20; a find needs two such roots
    turned down counted for less because Revelation uses it in many verses
    place       where a passage came in a route's list for a verse (1 = first)
    mark        both, LXX or HEB: which route or routes found the passage
                within the first ten places; +E when the English route did
                too, ENG when the English route alone did
    order       3/4: of 4 shared roots, 3 come in the same order in both
    listed      named for that verse in the list being checked against
    counted     a word that adds to the score
    shown       a word printed among the shared words in [brackets] that
                adds nothing to the score
    group       a set of words a switch puts in one state: names, numbers
    kept        the state of the names group in which a name is counted
                unless it stands in a list of names, where it is shown
    family      translations close enough to count as one witness (the
                King James and its revisions are one family)
    vote        how many translations, and how many families, name a
                passage among their ten best for a verse

Only the Python standard library is used, so no venv is needed.

Author: Andrew Hopkins (with Claude)
"""

import bisect
import csv
import json
import math
import os
import re
import sqlite3
import sys
import textwrap
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ATLAS_DIR = os.path.dirname(HERE)
LXX_DB = os.path.join(ATLAS_DIR, "lxx.db")
# The list the finds are checked against
LISTED_TSV = os.path.join(HERE, "revelation_allusions.tsv")
ATLAS_DB = os.path.join(ATLAS_DIR, "atlas.db")
# Written by passage_eval.py build: each Aramaic root and its Hebrew counterpart
ARAMAIC_TSV = os.path.join(HERE, "aramaic_pairs.tsv")
# The English route: where the other translations' text is, and the
# table that brings an English word to its stem
SOURCE_DBS = [os.path.join(ATLAS_DIR, "atlas_source.db"), os.path.join(ATLAS_DIR, "translations.db")]
TRANSLATIONS_INDEX = os.path.join(ATLAS_DIR, "translations_index.db")
# The vote: each translation's finds, kept so they are read only once
VOTES_CACHE = os.path.join(HERE, "revelation_votes_cache.json")
# The reading list: to read, and to mark
READING_TXT = os.path.join(HERE, "revelation_reading_list.txt")
READING_TSV = os.path.join(HERE, "revelation_reading_list.tsv")
READING_FAMILIES = 8        # a passage is on the reading list when this many families name it
# The three states: which names count when the names group is "kept"
KEPT_MAX_NAMES = 2          # more names than this in a verse, and in a neighbouring verse, make a list
NAMES_KEPT_TSV = os.path.join(HERE, "names_kept.tsv")
NUMBER_WORDS = set("""two three four five six seven eight nine ten eleven twelve thirteen fourteen
    fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety
    threescore fourscore score hundred thousand twice thrice second third fourth fifth sixth seventh
    eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth twentieth""".split())
# Always capitalised in the King James, and not names of persons or places
NOT_NAMES = set("""almighty amen selah alleluia hallelujah jehovah jah christ jesus messiah messias
    highest sabaoth emmanuel immanuel""".split())
# Used only when the atlas's own stop list cannot be brought in
PLAIN_STOPS = set("""a an and are as at be but by for from had has hast hath have he her him his i in
    is it its me my no not of on or our shall she that the thee their them then there these they thine
    this thou thy to unto upon us was we were which who whom will with ye you your""".split())

# Septuagint texts left out, as the atlas's own Septuagint pages leave
# them out: second copies of a book, and the Odes, which are songs
# copied from elsewhere and would list every find twice
LEFT_OUT = {"TobS", "BelOG", "SusOG", "Odes"}

# A find needs this many uncommon roots shared by the verse and the window
MIN_UNCOMMON = 2
# A root is uncommon when it is in no more than this share of the windows
UNCOMMON_SHARE = 0.05
# A passage counts as found by a route when it is within this many places
MARK_DEPTH = 10
# Equivalents: a Greek and a Hebrew root must be linked in this many
# paired verses, and in this share of the Greek root's linked verses;
# a link needs this Dice score; each Greek root keeps this many
EQUIVALENT_MIN_VERSES = 3
EQUIVALENT_MIN_SHARE = 0.10
LINK_MIN_DICE = 0.02
EQUIVALENTS_KEPT = 4
EQUIVALENTS_TSV = os.path.join(HERE, "greek_hebrew_equivalents.tsv")
# A root in more than this share of Revelation's verses is turned down
# in proportion (a root in 1 verse in 12 or fewer counts in full)
FULL_COUNT_RARITY = 2.5
# No more than this many finds from one Septuagint book for one verse
PER_BOOK = 2
# How far down a route's list a passage is looked for
LOOK_DOWN = 30

# The King James book abbreviations used in the list, in Bible order;
# a book's number is its place here, counting from 1
BOOKS = ["Gen", "Exod", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1 Sam", "2 Sam", "1 Kgs",
         "2 Kgs", "1 Chr", "2 Chr", "Ezra", "Neh", "Esth", "Job", "Ps", "Prov", "Eccl", "Song",
         "Isa", "Jer", "Lam", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah",
         "Hab", "Zeph", "Hag", "Zech", "Mal"]
BOOK_NUMBER = {name: number for number, name in enumerate(BOOKS, start=1)}

# The allusions listed for Revelation 18: (Revelation verses, Old Testament passages)
LISTED_18 = [
    ("18:2", "Isa 21:9; 13:21-22; 34:11-15; Jer 50:39; 51:37"),
    ("18:3", "Jer 51:7; 25:15-16, 27"),
    ("18:4", "Jer 51:6, 9, 45; 50:8; Isa 48:20; 52:11"),
    ("18:5", "Jer 51:9"),
    ("18:6", "Jer 50:15, 29; 16:18; Ps 137:8"),
    ("18:7", "Isa 47:7-8"),
    ("18:8", "Isa 47:9; Jer 50:31, 34"),
    ("18:9-19", "Ezek 26:16-18; 27:1-36"),
    ("18:12-13", "Ezek 27:12-24"),
    ("18:18", "Ezek 27:32"),
    ("18:19", "Ezek 27:30"),
    ("18:20", "Jer 51:48; Deut 32:43"),
    ("18:21", "Jer 51:63-64"),
    ("18:22", "Ezek 26:13; Isa 24:8"),
    ("18:22-23", "Jer 25:10; 7:34; 16:9"),
    ("18:23", "Isa 23:8; 47:9; Nah 3:4"),
    ("18:24", "Jer 51:49"),
]


# =============================================================================
# The list being checked against
# =============================================================================

class ListedAllusions:
    """
    The allusions someone has listed for a chapter: for each, the verses
    of Revelation and the Old Testament verses they are said to echo.
    """

    def __init__(self):
        self.rows = []      # [(revelation text, old testament text, {rev verses}, {(book, ch, v)})]

    def load_builtin(self, chapter):
        """The list carried in this file (Revelation 18 only)."""
        if chapter == 18:
            for revelation, old in LISTED_18:
                self.add(revelation, old, chapter)
        return self

    def load_csv(self, path, chapter):
        """A list in a file with the columns Revelation and Old Testament,
        separated by tabs or by commas.  Lines starting with # are notes."""
        with open(path, encoding="utf-8-sig", newline="") as f:
            lines = [line for line in f if not line.startswith("#")]
        separator = "\t" if lines and "\t" in lines[0] else ","
        for row in csv.DictReader(lines, delimiter=separator):
            if True:
                revelation = (row.get("Revelation") or "").replace("Rev", "").strip()
                if revelation.split(":")[0].strip() == str(chapter):
                    self.add(revelation, row.get("Old Testament") or "", chapter)
        return self

    def add(self, revelation, old, chapter):
        verses = self.revelation_verses(revelation, chapter)
        targets = self.old_testament_verses(old)
        if verses and targets:
            self.rows.append((revelation, old, verses, targets))

    @staticmethod
    def revelation_verses(text, chapter):
        """'18:9-19' or '18:1, 6' as a set of verse numbers of that chapter."""
        verses = set()
        text = text.split(":", 1)[1] if ":" in text else text
        for part in text.split(","):
            numbers = [int(n) for n in re.findall(r"\d+", part)]
            if len(numbers) == 1:
                verses.add(numbers[0])
            elif len(numbers) >= 2:
                verses.update(range(numbers[0], numbers[1] + 1))
        return verses

    @staticmethod
    def old_testament_verses(text):
        """
        'Jer 51:6, 9, 45; 50:8; Isa 48:20' as a set of (book number,
        chapter, verse).  A part with no book name keeps the book of the
        part before it.  A range that crosses chapters ('2:8-3:3') is
        taken as its first and last chapters, every verse to 200.
        """
        found, book = set(), None
        for part in text.split(";"):
            part = part.strip()
            for name in sorted(BOOK_NUMBER, key=len, reverse=True):
                if part.startswith(name + " "):
                    book, part = BOOK_NUMBER[name], part[len(name):].strip()
                    break
            if book is None or ":" not in part:
                continue
            chapter_text, verse_text = part.split(":", 1)
            chapter = int(re.findall(r"\d+", chapter_text)[0])
            crossing = re.match(r"\s*(\d+)-(\d+):(\d+)\s*$", verse_text)
            if crossing:
                first, next_chapter, last = (int(n) for n in crossing.groups())
                found.update((book, chapter, v) for v in range(first, 201))
                found.update((book, next_chapter, v) for v in range(1, last + 1))
                continue
            for piece in verse_text.split(","):
                numbers = [int(n) for n in re.findall(r"\d+", piece)]
                if len(numbers) == 1:
                    found.add((book, chapter, numbers[0]))
                elif len(numbers) >= 2:
                    found.update((book, chapter, v) for v in range(numbers[0], numbers[1] + 1))
        return found


# =============================================================================
# The texts
# =============================================================================

class Unit:
    """One verse of Revelation, or one window of an Old Testament text."""

    def __init__(self, code, label, roots, english):
        self.code = code            # the book code in lxx.db (Rev, Jer, DanTh ...)
        self.label = label          # its own reference, e.g. Jer 28:6-8
        self.roots = roots          # its content roots in reading order
        self.english = english      # the King James verses it answers to: {(book, ch, v)}
        self.first_seen = {}        # root -> place of first appearance
        for place, root in enumerate(roots):
            self.first_seen.setdefault(root, place)
        self.span = (0, 0)          # a window's first and last verse, as places in its book
        self.weight = 1.0           # a window's own weight, filled once rarities are known


class Texts:
    """Reads Revelation, the Septuagint and the Hebrew out of lxx.db."""

    def __init__(self, path):
        if not os.path.exists(path):
            sys.exit(f"lxx.db not found at {path}")
        # Read-only, so the trial can never alter the Septuagint layer
        self.db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        if "in_tr" not in self.columns("tokens") or "corpus" not in self.columns("verses"):
            sys.exit("lxx.db has no Greek New Testament yet. Run build_gnt.py first.")
        self.lemma = {}             # root -> its dictionary form, for the report
        self.gloss = {}             # Greek root -> an English word, from the New Testament
        for root, lemma in self.db.execute("SELECT root, lemma FROM roots"):
            self.lemma[root] = lemma or ""

    def columns(self, table):
        return {row[1] for row in self.db.execute(f"PRAGMA table_info({table})")}

    def revelation(self):
        """Every verse of Revelation as a unit: {(chapter, verse): Unit}."""
        gloss = "t.gloss" if "gloss" in self.columns("tokens") else "''"
        votes, roots = defaultdict(Counter), defaultdict(list)
        for chapter, verse, root, word in self.db.execute(f"""
                SELECT v.chapter, v.verse, t.root, {gloss}
                FROM verses v JOIN tokens t ON t.verse_id = v.verse_id
                WHERE v.corpus = 'GNT' AND v.code = 'Rev' AND t.is_stop = 0 AND t.in_tr = 1
                  AND t.root LIKE 'G%'
                ORDER BY v.verse_id, t.position"""):
            key = (int(chapter), int(re.findall(r"\d+", str(verse))[0]))
            roots[key].append(root)
            if word:
                votes[root][word.strip().lower()] += 1
        # The commonest English gloss of each root, to make the report readable
        self.gloss = {root: words.most_common(1)[0][0] for root, words in votes.items()}
        return {key: Unit("Rev", f"Rev {key[0]}:{key[1]}", sequence, {(66,) + key})
                for key, sequence in roots.items()}

    @staticmethod
    def aramaic_pairs(path):
        """
        {Aramaic root: its Hebrew counterpart} from aramaic_pairs.tsv,
        the pairs marked as joined.  Empty when the file is not there.
        """
        pairs = {}
        if not os.path.exists(path):
            return pairs
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                aramaic, hebrew = (row.get("aramaic") or "").strip(), (row.get("hebrew") or "").strip()
                if aramaic and hebrew and (row.get("joined") or "").strip().lower() == "yes":
                    pairs[aramaic] = hebrew
        return pairs

    def left_out(self, chapter, verse):
        """
        The words of one verse of Revelation that are never counted, and
        why: [(the word as written, its root, the reason)].
        """
        found = []
        for surface, root, is_stop, in_tr in self.db.execute("""
                SELECT t.surface, t.root, t.is_stop, t.in_tr
                FROM verses v JOIN tokens t ON t.verse_id = v.verse_id
                WHERE v.corpus = 'GNT' AND v.code = 'Rev' AND CAST(v.chapter AS INTEGER) = ?
                  AND CAST(v.verse AS INTEGER) = ?
                ORDER BY t.position""", (chapter, verse)):
            reason = ("not in the Textus Receptus" if not in_tr else
                      "a stop word" if is_stop else
                      "no Greek root number" if not (root or "").startswith("G") else "")
            if reason:
                found.append((surface or "", root or "", reason))
        return found

    def verses_of(self, corpus, prefix, read_as=None):
        """
        Every verse of one text, book by book, in order:
        {code: [(chapter, verse, english key or None, [roots])]}.
        Only roots whose number starts with the prefix are kept (G for
        Greek, H for Hebrew); the Hebrew affixes, numbered H9000 and
        up, are left out with the stop words.  `read_as` renames roots
        as they are read: the Aramaic roots to their Hebrew counterparts.
        """
        read_as = read_as or {}
        verses, current = defaultdict(list), None
        for verse_id, code, chapter, verse, book, eng_chapter, eng_verse, root in self.db.execute("""
                SELECT v.verse_id, v.code, v.chapter, v.verse, v.eng_book, v.eng_chapter,
                       v.eng_verse, t.root
                FROM verses v LEFT JOIN tokens t ON t.verse_id = v.verse_id AND t.is_stop = 0
                WHERE v.corpus = ?
                ORDER BY v.verse_id, t.position""", (corpus,)):
            if code in LEFT_OUT:
                continue
            if verse_id != current:
                current = verse_id
                english = (book, eng_chapter, eng_verse) if book and eng_chapter and eng_verse else None
                verses[code].append((chapter, verse, english, []))
            if root and root.startswith(prefix) and not re.fullmatch(r"H9\d{3}", root):
                verses[code][-1][3].append(read_as.get(root, root))
        return verses

    @staticmethod
    def windows(verses, size):
        """Cut a text into windows of `size` verses, moved one verse at a time."""
        found = []
        for code, book_verses in verses.items():
            last_start = max(0, len(book_verses) - size)
            for start in range(last_start + 1):
                chunk = book_verses[start:start + size]
                roots = [root for _, _, _, sequence in chunk for root in sequence]
                if not roots:
                    continue
                first, last = chunk[0], chunk[-1]
                label = (f"{code} {first[0]}:{first[1]}" if len(chunk) == 1 else
                         f"{code} {first[0]}:{first[1]}-{last[1]}" if first[0] == last[0] else
                         f"{code} {first[0]}:{first[1]}-{last[0]}:{last[1]}")
                window = Unit(code, label, roots, {c[2] for c in chunk if c[2]})
                window.span = (start, start + len(chunk) - 1)
                found.append(window)
        return found


class EnglishText:
    """
    One English translation as a text to search: Revelation as units,
    and the Old Testament book by book for cutting into windows.
    """

    WORD = re.compile(r"[a-z]+(?:['-][a-z]+)*")

    def __init__(self, version):
        self.version = version.upper()
        self.name = "King James Bible" if self.version == "KJV" else self.version
        self.source = ""            # the file the text came from
        self.problem = ""           # why there is no text, when there is none
        self.stems = {}             # word -> stem, from translations_index.db
        self.group = {}             # stem -> "names" or "numbers", filled as the text is read
        self.stops = set(PLAIN_STOPS)
        if os.path.exists(TRANSLATIONS_INDEX):
            try:
                db = sqlite3.connect(f"file:{TRANSLATIONS_INDEX}?mode=ro", uri=True)
                self.stems = dict(db.execute("SELECT word, root FROM roots"))
                db.close()
            except sqlite3.Error:
                pass                # words are then compared as written
        try:
            # The atlas's own English stop list, from the folder above
            if ATLAS_DIR not in sys.path:
                sys.path.insert(0, ATLAS_DIR)
            from atlas_text import STOPLIST
            self.stops = set(STOPLIST)
        except Exception:
            pass                    # the short list above is used

    KJV_NAMES = None            # worked out once: the words the King James always capitalises

    @classmethod
    def names(cls):
        """
        The names: words the King James prints with a capital inside a
        sentence and never without one.  A word that only ever opens a
        sentence tells nothing either way and is not taken.
        """
        if cls.KJV_NAMES is None:
            capital, plain = Counter(), Counter()
            if os.path.exists(ATLAS_DB):
                try:
                    db = sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True)
                    for (text,) in db.execute("SELECT text FROM verses"):
                        for match in re.finditer(r"[A-Za-z]+(?:['-][A-Za-z]+)*", text):
                            word = match.group(0)
                            lower = word.lower()
                            if lower.endswith("'s"):
                                lower = lower[:-2]
                            before = text[match.start() - 1] if match.start() else " "
                            if not word[0].isupper():
                                # The tail of a joined name (Dibon-gad, Hamon-gog) is
                                # not the word in small letters
                                if before.isspace() or before in "([":
                                    plain[lower] += 1
                            elif text[:match.start()].rstrip()[-1:] not in ("", ".", "?", "!"):
                                capital[lower] += 1     # a capital inside a sentence
                    db.close()
                except sqlite3.Error:
                    pass
            cls.KJV_NAMES = {word for word in capital
                             if not plain[word] and word not in NOT_NAMES and len(word) > 1}
        return cls.KJV_NAMES

    @staticmethod
    def available():
        """[(abbreviation, name)] of the translations in the source database."""
        for path in SOURCE_DBS:
            if os.path.exists(path):
                try:
                    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
                    found = db.execute("SELECT abbreviation, name FROM translations ORDER BY id").fetchall()
                    db.close()
                    if found:
                        return found
                except sqlite3.Error:
                    continue
        return []

    def roots_of(self, text):
        """The content words of a verse, each brought to its stem, in order."""
        found, names = [], self.names()
        for word in self.WORD.findall(text.lower().replace("\u2019", "'")):
            if word.endswith("'s"):
                word = word[:-2]
            stem = self.stems.get(word, word)
            if word in self.stops or stem in self.stops or len(stem) < 2:
                continue
            # Which group the word belongs to, if any
            if word in NUMBER_WORDS or stem in NUMBER_WORDS:
                self.group[stem] = "numbers"
            elif word in names and stem not in NOT_NAMES:
                self.group[stem] = "names"
            found.append(stem)
        return found

    def rows(self):
        """Every verse as (book number, chapter, verse, text), in order."""
        number = {}                 # book name -> its number, 1 to 66
        if os.path.exists(ATLAS_DB):
            try:
                db = sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True)
                number = {name: order for order, name in db.execute("SELECT order_index, book FROM books")}
                if self.version == "KJV":
                    rows = [(number[book], chapter, verse, text) for book, chapter, verse, text in
                            db.execute("SELECT book, chapter, verse, text FROM verses") if book in number]
                    db.close()
                    self.source = "atlas.db"
                    return sorted(rows)
                db.close()
            except sqlite3.Error:
                pass
        for path in SOURCE_DBS:
            if not os.path.exists(path):
                continue
            try:
                db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
                found = db.execute("SELECT id, name FROM translations WHERE upper(abbreviation) = ?",
                                   (self.version,)).fetchone()
                if not found:
                    have = ", ".join(row[0] for row in db.execute(
                        "SELECT abbreviation FROM translations ORDER BY id"))
                    self.problem = f"{os.path.basename(path)} has no translation {self.version}. It has: {have}"
                    db.close()
                    continue
                self.name = found[1]
                rows = []
                for name, order, chapter, verse, text in db.execute("""
                        SELECT b.name, b.order_index, v.chapter, v.verse_number, vt.text
                        FROM verse_texts vt
                        JOIN verses v ON vt.verse_id = v.id
                        JOIN books b ON v.book_id = b.id
                        WHERE vt.translation_id = ? AND vt.text IS NOT NULL AND vt.text != ''""",
                        (found[0],)):
                    book = number.get(name) if number else order
                    if book and 1 <= book <= 66:
                        rows.append((book, int(chapter), int(verse), text))
                db.close()
                self.source = os.path.basename(path)
                self.problem = ""
                return sorted(rows)
            except sqlite3.Error as error:
                self.problem = f"{os.path.basename(path)} could not be read: {error}"
        if not self.problem:
            self.problem = ("atlas.db was not found" if self.version == "KJV" else
                            "neither atlas_source.db nor translations.db was found beside the atlas")
        return []

    def load(self):
        """
        (Revelation as {(chapter, verse): Unit}, the Old Testament as
        {book code: [(chapter, verse, (book, chapter, verse), [roots])]}).
        The verses are taken as the King James numbers them.
        """
        revelation, old = {}, defaultdict(list)
        for book, chapter, verse, text in self.rows():
            roots = self.roots_of(text)
            if book == 66:
                revelation[(chapter, verse)] = Unit("Rev", f"Rev {chapter}:{verse}", roots,
                                                    {(66, chapter, verse)})
            elif book <= 39:
                old[BOOKS[book - 1]].append((chapter, verse, (book, chapter, verse), roots))
        return revelation, old


class EnglishNames:
    """King James book names and verse text from atlas.db, when it is there."""

    def __init__(self, path):
        self.names, self.text = {}, {}
        if not os.path.exists(path):
            return
        try:
            db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            self.names = dict(db.execute("SELECT order_index, book FROM books"))
            number = {name: order for order, name in self.names.items()}
            # Every verse: Revelation for the reports, the rest for the reading list
            for book, chapter, verse, text in db.execute(
                    "SELECT book, chapter, verse, text FROM verses"):
                self.text[(number.get(book), chapter, verse)] = text
            db.close()
        except sqlite3.Error:
            pass                        # the report simply goes without the English

    def reference(self, english):
        """A set of (book, chapter, verse) as 'Jeremiah 51:6-8'."""
        if not english:
            return "(no King James verse)"
        # Split the verses into runs: a window of the Greek can end one
        # chapter of the King James and begin a far one (Greek Jeremiah
        # runs 51:64 straight into 47:1), and that is two pieces
        runs = []
        for book, chapter, verse in sorted(english):
            last = runs[-1][-1] if runs else None
            if last and last[0] == book and (
                    (last[1] == chapter and verse - last[2] <= 6) or
                    (chapter == last[1] + 1 and verse <= 3)):
                runs[-1].append((book, chapter, verse))
            else:
                runs.append([(book, chapter, verse)])
        pieces, named = [], None
        for run in runs:
            book, chapter, verse = run[0]
            _, last_chapter, last_verse = run[-1]
            name = self.names.get(book, BOOKS[book - 1] if 1 <= book <= len(BOOKS) else f"book {book}")
            text = (f"{chapter}:{verse}" if (chapter, verse) == (last_chapter, last_verse) else
                    f"{chapter}:{verse}-{last_verse}" if chapter == last_chapter else
                    f"{chapter}:{verse}-{last_chapter}:{last_verse}")
            pieces.append(text if name == named else f"{name} {text}")
            named = name
        return "; ".join(pieces)


# =============================================================================
# The equivalents: which Hebrew root a Greek root stands for
# =============================================================================

class Equivalents:
    """
    Works out, from the two Old Testament texts paired verse by verse,
    which Hebrew roots each Greek root usually translates.
    """

    def __init__(self):
        self.of = {}                # Greek root -> [(Hebrew root, strength 0-1, share, verses)]
        self.paired = 0             # how many verse pairs it was worked out from

    def build(self, greek_verses, hebrew_verses):
        """Pair the verses by the King James verse both answer to, score
        every pair of roots, then link the roots one to one in each verse."""
        hebrew_at = {}
        for book_verses in hebrew_verses.values():
            for _, _, english, roots in book_verses:
                if english and roots:
                    hebrew_at.setdefault(english, set()).update(roots)
        pairs = []                  # every paired verse: (its Greek roots, its Hebrew roots)
        for book_verses in greek_verses.values():
            for _, _, english, roots in book_verses:
                hebrew = hebrew_at.get(english)
                if hebrew and roots:
                    pairs.append((set(roots), hebrew))
        self.paired = len(pairs)

        # First pass: how often each Greek and Hebrew root share a verse
        greek_count, hebrew_count, together = Counter(), Counter(), Counter()
        for greek, hebrew in pairs:
            greek_count.update(greek)
            hebrew_count.update(hebrew)
            for g in greek:
                for h in hebrew:
                    together[(g, h)] += 1
        dice = {pair: 2 * verses / (greek_count[pair[0]] + hebrew_count[pair[1]])
                for pair, verses in together.items() if verses >= 2}
        del together

        # Second pass: inside each verse, link the roots one to one,
        # best Dice first, so a root's company cannot pass for its meaning
        links, linked = Counter(), Counter()
        for greek, hebrew in pairs:
            choices = sorted(((dice.get((g, h), 0.0), g, h) for g in greek for h in hebrew),
                             reverse=True)
            used_greek, used_hebrew = set(), set()
            for score, g, h in choices:
                if score < LINK_MIN_DICE:
                    break
                if g in used_greek or h in used_hebrew:
                    continue
                used_greek.add(g)
                used_hebrew.add(h)
                links[(g, h)] += 1
                linked[g] += 1

        # A Greek root keeps the Hebrew roots it was linked to often enough
        candidates = defaultdict(list)
        for (g, h), verses in links.items():
            share = verses / linked[g]
            if verses >= EQUIVALENT_MIN_VERSES and share >= EQUIVALENT_MIN_SHARE:
                candidates[g].append((share, verses, h))
        for g, found in candidates.items():
            found.sort(reverse=True)
            best = found[0][0]
            # Strength is each equivalent's share beside the best one's
            self.of[g] = [(h, share / best, share, verses)
                          for share, verses, h in found[:EQUIVALENTS_KEPT]]
        return self

    def save(self, path, texts):
        """Write the table out so it can be read and judged."""
        with open(path, "w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, delimiter="\t")
            writer.writerow(["greek", "greek_word", "english", "hebrew", "hebrew_word",
                             "share_of_links", "linked_verses", "strength"])
            for g in sorted(self.of, key=lambda root: int(re.sub(r"\D", "", root) or 0)):
                for h, strength, share, verses in self.of[g]:
                    writer.writerow([g, texts.lemma.get(g, ""), texts.gloss.get(g, ""), h,
                                     texts.lemma.get(h, ""), f"{share:.2f}", verses, f"{strength:.2f}"])


# =============================================================================
# Scoring: one finder serves both routes
# =============================================================================

class Find:
    """One Old Testament window found for one verse of Revelation, by one route."""

    def __init__(self, window, score, shared, kept):
        self.window = window
        self.score = score
        self.shared = shared        # [(part of the score, Greek root, root matched in the window)]
        self.kept = kept            # how many shared roots keep their order
        self.shown = set()          # the shared roots that are shown and not counted


class RouteFinder:
    """
    Scores the windows of one Old Testament text against a verse of
    Revelation.  `reading` says how a Greek root of Revelation is read
    in that text: as itself for the Septuagint, as its Hebrew
    equivalents for the Hebrew.
    """

    def __init__(self, name, revelation, windows, reading):
        self.name = name
        self.windows = windows
        self.reading = reading          # Greek root -> [(root in this text, strength)]
        # How rare each root is among this text's windows
        holding = Counter()
        for window in windows:
            holding.update(set(window.first_seen))     # each root once per window
        total = len(windows)
        self.rarity = {root: math.log(total / count) for root, count in holding.items()}
        self.uncommon_from = math.log(1 / UNCOMMON_SHARE)
        # Which windows hold each root, so a verse is only set against
        # the windows that share something with it
        self.holders = defaultdict(list)
        for index, window in enumerate(windows):
            for root in window.first_seen:
                self.holders[root].append(index)
            window.weight = math.sqrt(sum(self.rarity[root] ** 2 for root in window.first_seen)) or 1.0
        # How much each root counts on Revelation's side: turned down
        # when Revelation uses it in a great many of its verses
        in_revelation = Counter()
        for unit in revelation.values():
            in_revelation.update(set(unit.first_seen))  # each root once per verse
        verses = len(revelation)
        self.count_for = {root: min(1.0, math.log(verses / count) / FULL_COUNT_RARITY)
                          for root, count in in_revelation.items()}

    def matched(self, verse):
        """Every window sharing a root with the verse:
        {window index: {Greek root: (part of the score, root matched)}}."""
        best = defaultdict(dict)
        for g in verse.first_seen:
            for target, strength in self.reading(g):
                rarity = self.rarity.get(target)
                if rarity is None:
                    continue            # a root this text does not have
                part = rarity * rarity * strength * self.count_for.get(g, 1.0)
                for index in self.holders[target]:
                    # A Greek root counts once in a window: by its best equivalent there
                    if part > best[index].get(g, (0.0, ""))[0]:
                        best[index][g] = (part, target)
        return best

    def is_uncommon(self, root):
        """In no more than 1 window in 20 of this text."""
        return self.rarity.get(root, 0.0) >= self.uncommon_from

    def finds(self, verse, limit, need=MIN_UNCOMMON, shown=(), left_out=()):
        """
        The best windows for one verse, overlapping ones folded.
        `need` is how many uncommon roots a find must share.  Roots of
        the verse in `shown` are printed with a find but add nothing to
        its score and cannot help make it; roots in `left_out` are not
        counted and not printed.
        """
        shown, left_out = set(shown), set(left_out)
        quiet = shown | left_out
        scored = []
        for index, matched in self.matched(verse).items():
            uncommon = sum(1 for g, (_, target) in matched.items()
                           if g not in quiet and self.is_uncommon(target))
            if uncommon >= need:
                window = self.windows[index]
                scored.append((sum(part for g, (part, _) in matched.items() if g not in quiet)
                               / window.weight, index, matched))
        scored.sort(key=lambda row: (-row[0], row[1]))

        kept, spans = [], []
        for score, index, matched in scored:
            window = self.windows[index]
            # Skip a window that shares verses with a better one already kept
            if any(code == window.code and window.span[0] <= last and first <= window.span[1]
                   for code, first, last in spans):
                continue
            spans.append((window.code,) + window.span)
            shared = sorted(((0.0 if g in shown else part, g, target)
                             for g, (part, target) in matched.items() if g not in left_out), reverse=True)
            counted = [row for row in shared if row[1] not in shown]
            find = Find(window, score, shared, self.kept_order(verse, window, counted))
            find.shown = {g for _, g, _ in shared if g in shown}
            kept.append(find)
            if len(kept) == limit:
                break
        return kept

    @staticmethod
    def kept_order(verse, window, shared):
        """How many of the shared roots come in the same order in both."""
        pairs = sorted((verse.first_seen[g], window.first_seen[target]) for _, g, target in shared)
        tails = []
        for _, place in pairs:
            spot = bisect.bisect_left(tails, place)
            if spot == len(tails):
                tails.append(place)
            else:
                tails[spot] = place
        return len(tails)


class Passage:
    """One Old Testament passage found for a verse, by either route or both."""

    def __init__(self):
        self.greek = None           # the Greek route's Find, if it found the passage
        self.hebrew = None          # the Hebrew route's Find
        self.greek_place = None     # its place in the Greek route's list
        self.hebrew_place = None
        self.eng = None             # the English route's Find
        self.eng_place = None
        self.english = set()        # the King James verses the passage covers

    @property
    def best_place(self):
        return min(place for place in (self.greek_place, self.hebrew_place, self.eng_place) if place)

    @property
    def mark(self):
        """both, LXX or HEB: which route found it within the first ten
        places; +E when the English route did too, ENG when it alone did."""
        greek = self.greek_place is not None and self.greek_place <= MARK_DEPTH
        hebrew = self.hebrew_place is not None and self.hebrew_place <= MARK_DEPTH
        english = self.eng_place is not None and self.eng_place <= MARK_DEPTH
        mark = "both" if greek and hebrew else "LXX" if greek else "HEB" if hebrew else "-"
        if english:
            return "ENG" if mark == "-" else mark + "+E"
        return mark

    @property
    def book(self):
        """What counts as one book when no more than two finds may come
        from one: the King James book, or the Greek book code."""
        return min(self.english)[0] if self.english else (self.greek or self.hebrew).window.code

    @staticmethod
    def merge(greek_finds, hebrew_finds, english_finds=()):
        """Join the routes' lists: finds whose King James verses
        overlap are one passage.  Best place first."""
        passages = []
        for place, find in enumerate(greek_finds, start=1):
            passage = Passage()
            passage.greek, passage.greek_place = find, place
            passage.english = set(find.window.english)
            passages.append(passage)
        for place, find in enumerate(hebrew_finds, start=1):
            home = next((p for p in passages if p.hebrew is None and p.english & find.window.english),
                        None)
            if home is None:
                home = Passage()
                passages.append(home)
            home.hebrew, home.hebrew_place = find, place
            home.english |= find.window.english
        for place, find in enumerate(english_finds, start=1):
            home = next((p for p in passages if p.eng is None and p.english & find.window.english),
                        None)
            if home is None:
                home = Passage()
                passages.append(home)
            home.eng, home.eng_place = find, place
            home.english |= find.window.english
        passages.sort(key=lambda p: (p.best_place, (p.greek_place or 99) + (p.hebrew_place or 99)
                                     + (p.eng_place or 99)))
        return passages


# =============================================================================
# The three states of a word: counted, shown, left out
# =============================================================================

class WordStates:
    """
    Which state each group of words is in, and so which words of a
    verse of Revelation are shown without being counted, and which are
    left out.  One of these is made from the --names and --numbers
    switches and handed to everything that runs the English route.
    """

    NAMES = ("on", "kept", "shown", "off")
    NUMBERS = ("on", "shown", "off")

    def __init__(self, names="kept", numbers="shown"):
        self.names = names.lower()
        self.numbers = numbers.lower()
        if self.names not in self.NAMES:
            sys.exit(f"--names takes one of: {', '.join(self.NAMES)}")
        if self.numbers not in self.NUMBERS:
            sys.exit(f"--numbers takes one of: {', '.join(self.NUMBERS)}")
        self.overrides = {}         # name -> "yes" or "no", from names_kept.tsv
        if os.path.exists(NAMES_KEPT_TSV):
            with open(NAMES_KEPT_TSV, encoding="utf-8-sig", newline="") as f:
                lines = [line for line in f if not line.startswith("#")]
            for row in csv.DictReader(lines, delimiter="\t"):
                choice = (row.get("keep") or "").strip().lower()
                if choice in ("yes", "no") and (row.get("name") or "").strip():
                    self.overrides[row["name"].strip().lower()] = choice

    def label(self):
        """The switches as one phrase for a report."""
        names = {"on": "names counted", "shown": "names shown, not counted", "off": "names left out",
                 "kept": f"names kept (counted unless in a list; {len(self.overrides)} set by hand in "
                         f"{os.path.basename(NAMES_KEPT_TSV)})"}[self.names]
        numbers = {"on": "number words counted", "shown": "number words shown, not counted",
                   "off": "number words left out"}[self.numbers]
        return f"{names}; {numbers}"

    def tag(self):
        """A short tag for file names: the kept finds differ with the switches."""
        return f"{self.names}_{self.numbers}"

    @staticmethod
    def of_group(text, unit, group):
        """The roots of a verse that belong to one group, in order."""
        return [root for root in unit.first_seen if text.group.get(root) == group]

    def in_list(self, text, revelation, key):
        """
        True when the names of a verse are a list: five names or more,
        or three or more with a neighbouring verse that also holds
        three or more.  The tribes of Revelation 7:5-8 are a list;
        Balaam, Balac and Israel in 2:14 are not.
        """
        count = lambda k: len(self.of_group(text, revelation[k], "names")) if k in revelation else 0
        here = count(key)
        if here >= 5:
            return True
        chapter, verse = key
        return here > KEPT_MAX_NAMES and (count((chapter, verse - 1)) > KEPT_MAX_NAMES or
                                          count((chapter, verse + 1)) > KEPT_MAX_NAMES)

    def quiet(self, text, revelation, key):
        """(the roots of the verse that are shown and not counted, the roots left out)."""
        shown, left_out = set(), set()
        unit = revelation[key]
        numbers = self.of_group(text, unit, "numbers")
        if self.numbers == "shown":
            shown.update(numbers)
        elif self.numbers == "off":
            left_out.update(numbers)
        names = self.of_group(text, unit, "names")
        if self.names == "shown":
            shown.update(names)
        elif self.names == "off":
            left_out.update(names)
        elif self.names == "kept" and names:
            listed = self.in_list(text, revelation, key)
            for name in names:
                choice = self.overrides.get(name)
                if choice == "no" or (listed and choice != "yes"):
                    shown.add(name)
        return shown, left_out

    def write_draft(self, text, revelation):
        """
        Write names_kept.tsv the first time: every name in the King
        James of Revelation, where it stands, and an empty keep column
        for the user to fill with yes or no.
        """
        if os.path.exists(NAMES_KEPT_TSV) or text.version != "KJV" or not revelation:
            return
        places, in_lists = defaultdict(list), Counter()
        for key in sorted(revelation):
            listed = self.in_list(text, revelation, key)
            for name in self.of_group(text, revelation[key], "names"):
                places[name].append(f"{key[0]}:{key[1]}")
                in_lists[name] += listed
        with open(NAMES_KEPT_TSV, "w", encoding="utf-8", newline="") as f:
            f.write("# Names in Revelation, for --names kept.  A name is counted unless it stands in a\n")
            f.write("# list of names (a verse with five names or more, or three or more beside a verse\n")
            f.write("# with three or more), where it is shown without being counted.  To overrule that\n")
            f.write("# for a name, put yes (always counted) or no (never counted) in its keep column.\n")
            f.write("# Leave it empty to let the rule decide.\n")
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(["name", "keep", "verses", "of them in a list", "where"])
            for name in sorted(places):
                where = ", ".join(places[name][:8]) + (" ..." if len(places[name]) > 8 else "")
                writer.writerow([name, "", len(places[name]), in_lists[name], where])


# =============================================================================
# The vote of the translations
# =============================================================================

class Votes:
    """
    Each translation's ten best passages for every verse of Revelation,
    and the vote taken from them: which passages many translations, and
    many families of translations, agree on.
    """

    def __init__(self, window, states=None):
        self.window = window
        self.states = states or WordStates()
        # The finds differ with the switches, so each setting keeps its own file
        self.path = VOTES_CACHE.replace(".json", f"_{self.states.tag()}.json")
        self.names = {}             # abbreviation -> the translation's name
        self.finds = {}             # abbreviation -> {"5:1": [[place, [[book, ch, v]...], [words]]...]}
        self.family = {}            # abbreviation -> its family

    # -- the families -----------------------------------------------------

    def read_families(self):
        """The families atlas_translations.py measured; a translation
        with none is a family of its own."""
        stored = {}
        if os.path.exists(TRANSLATIONS_INDEX):
            try:
                db = sqlite3.connect(f"file:{TRANSLATIONS_INDEX}?mode=ro", uri=True)
                stored = {abbreviation.upper(): family for abbreviation, family in
                          db.execute("SELECT abbreviation, family FROM translations") if family}
                db.close()
            except sqlite3.Error:
                pass
        self.family = {version: stored.get(version, f"{version} family") for version in self.finds}

    @property
    def family_count(self):
        return len(set(self.family.values()))

    # -- reading the translations, once -------------------------------------

    def settings(self):
        return {"window": self.window, "uncommon": MIN_UNCOMMON, "depth": MARK_DEPTH,
                "names": self.states.names, "numbers": self.states.numbers,
                "by hand": sorted(self.states.overrides.items())}

    def load(self, rebuild=False, log=print):
        """The kept finds if they fit these settings, else read every translation."""
        if not rebuild and os.path.exists(self.path):
            try:
                with open(self.path, encoding="utf-8") as f:
                    kept = json.load(f)
                if kept.get("settings") == json.loads(json.dumps(self.settings())) and kept.get("finds"):
                    self.names, self.finds = kept["names"], kept["finds"]
                    self.read_families()
                    return self
            except (OSError, ValueError):
                pass                # an unreadable file is simply made again
        self.build(log)
        return self

    def build(self, log=print):
        """Run the English route by every translation that has both
        Revelation and an Old Testament, and keep its ten best passages
        for every verse."""
        started = time.perf_counter()
        available = dict(EnglishText.available())
        chosen = ["KJV"] + [a.upper() for a in available if a.upper() != "KJV"]
        self.names, self.finds = {}, {}
        for version in chosen:
            text = EnglishText(version)
            revelation, old = text.load()
            if len(revelation) < 300 or len(old) < 30:
                continue            # no Revelation, or no Old Testament
            route = RouteFinder("English", revelation, Texts.windows(old, self.window),
                                lambda word: [(word, 1.0)])
            self.states.write_draft(text, revelation)
            kept = {}
            for (chapter, verse), unit in revelation.items():
                shown, left_out = self.states.quiet(text, revelation, (chapter, verse))
                # A word shown and not counted is kept in [brackets]
                rows = [[place, sorted(find.window.english),
                         [f"[{word}]" if word in find.shown else word for _, word, _ in find.shared[:6]]]
                        for place, find in enumerate(
                            route.finds(unit, MARK_DEPTH, MIN_UNCOMMON, shown, left_out), start=1)]
                if rows:
                    kept[f"{chapter}:{verse}"] = rows
            self.finds[version] = kept
            self.names[version] = available.get(version) or text.name
            log(f"  read {version:<5} {self.names[version]}")
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"settings": self.settings(), "names": self.names, "finds": self.finds}, f)
        self.read_families()
        log(f"  {len(self.finds)} translations read in {time.perf_counter() - started:.0f} seconds; "
            f"kept in {os.path.basename(self.path)}")

    # -- the vote -----------------------------------------------------------

    def passages(self, chapter, verse):
        """
        The passages named for one verse, most agreed on first.  Each is
        a dict: verses (the King James verses it covers), voters
        ({translation: (place, [words], its own window's verses)}),
        families (a set), peak (the one verse most translations cover).

        The passages are found by their peak.  The Old Testament verse
        covered by the most families' finds is taken first; every find
        covering it, and every find overlapping those, is one passage
        and is set aside; then the next peak among what is left.
        """
        left = []                   # [(translation, place, verses, words)]
        for version, kept in self.finds.items():
            for place, verses, words in kept.get(f"{chapter}:{verse}", []):
                left.append((version, place, frozenset(tuple(v) for v in verses), words))
        found = []
        while left:
            # How many families, and translations, cover each verse
            covering = defaultdict(set)
            for version, _, verses, _ in left:
                for old_verse in verses:
                    covering[old_verse].add(version)
            peak = max(covering, key=lambda v: (len({self.family[t] for t in covering[v]}),
                                                len(covering[v]), [-n for n in v]))
            core = set()
            for version, _, verses, _ in left:
                if peak in verses:
                    core |= verses
            members = [row for row in left if row[2] & core]
            left = [row for row in left if not row[2] & core]
            voters = {}
            for version, place, verses, words in members:
                if version not in voters or place < voters[version][0]:
                    voters[version] = (place, words, verses)
            found.append({"peak": peak, "verses": set().union(*[row[2] for row in members]),
                          "voters": voters, "families": {self.family[t] for t in voters}})
        # Most families first, then most translations, then the better average place
        found.sort(key=lambda p: (-len(p["families"]), -len(p["voters"]),
                                  sum(v[0] for v in p["voters"].values()) / len(p["voters"])))
        return found


# =============================================================================
# The report
# =============================================================================

class Trial:
    """Runs the trial for one chapter and writes the report."""

    def __init__(self, chapter, top, window, key_path, version="KJV", states=None):
        self.chapter = chapter
        self.top = top
        self.window = window
        self.key_path = key_path
        self.version = version.upper()      # the English route's translation, or OFF
        self.states = states or WordStates()    # which groups of words are counted, shown, left out
        self.lines = []

    def say(self, text=""):
        # A long report goes to its file only: self.quiet is set for it
        if not getattr(self, "quiet", False):
            print(text)
        self.lines.append(text)

    def prepare(self):
        """Read the texts, work out the equivalents, set up both routes."""
        started = time.perf_counter()
        self.texts = Texts(LXX_DB)
        self.english = EnglishNames(ATLAS_DB)
        self.revelation = self.texts.revelation()
        greek_verses = self.texts.verses_of("LXX", "G")
        # The Aramaic chapters read as Hebrew, so the Hebrew route can see them
        self.aramaic = Texts.aramaic_pairs(ARAMAIC_TSV)
        hebrew_verses = self.texts.verses_of("TAHOT", "H", self.aramaic)
        if not hebrew_verses:
            sys.exit("lxx.db has no Hebrew text yet. Run build_tahot.py first.")
        self.equivalents = Equivalents().build(greek_verses, hebrew_verses)
        self.equivalents.save(EQUIVALENTS_TSV, self.texts)
        # The King James verses the Septuagint has, to tell when a
        # Hebrew find lies in verses the Greek lacks
        self.in_greek = {english for book_verses in greek_verses.values()
                         for _, _, english, roots in book_verses if english and roots}
        greek_windows = Texts.windows(greek_verses, self.window)
        hebrew_windows = Texts.windows(hebrew_verses, self.window)
        self.greek_route = RouteFinder("Greek", self.revelation, greek_windows,
                                       lambda g: [(g, 1.0)])
        self.hebrew_route = RouteFinder(
            "Hebrew", self.revelation, hebrew_windows,
            lambda g: [(h, strength) for h, strength, _, _ in self.equivalents.of.get(g, ())])
        # The English route: one translation's Revelation against its own Old Testament
        self.english_route, self.revelation_english, self.english_text = None, {}, None
        if self.version != "OFF":
            self.english_text = EnglishText(self.version)
            self.revelation_english, english_verses = self.english_text.load()
            self.states.write_draft(self.english_text, self.revelation_english)
            if self.revelation_english and english_verses:
                self.english_route = RouteFinder("English", self.revelation_english,
                                                 Texts.windows(english_verses, self.window),
                                                 lambda word: [(word, 1.0)])
        self.read_seconds = time.perf_counter() - started
        self.counts = (len(greek_windows), len(hebrew_windows))

    def english_line(self):
        """One line of the report: what the English route is reading."""
        if self.version == "OFF":
            return "English: the English route is turned off (--english off)"
        if self.english_route is None:
            return f"English: no English route. {self.english_text.problem}"
        text = self.english_text
        stems = "words stemmed by translations_index.db" if text.stems else "words compared as written"
        caution = "" if text.version == "KJV" else "; verses taken as that translation numbers them"
        return (f"English: {text.name} from {text.source}, {len(self.english_route.windows):,} "
                f"windows; {stems}{caution}\n         {self.states.label()}")

    def quiet_of(self, route, key):
        """(shown, left out) for one verse by one route: the switches
        act on the English route only."""
        if route is self.english_route and key in self.revelation_english:
            return self.states.quiet(self.english_text, self.revelation_english, key)
        return set(), set()

    def routes(self):
        """The routes in use: [(route, True for the Hebrew route)]."""
        found = [(self.greek_route, False), (self.hebrew_route, True)]
        if self.english_route is not None:
            found.append((self.english_route, False))
        return found

    def verse_of(self, route, chapter, number):
        """A verse of Revelation as that route reads it: Greek roots, or English words."""
        verses = self.revelation_english if route is self.english_route else self.revelation
        return verses.get((chapter, number))

    def passages_for(self, key):
        """Every route's finds for one verse of Revelation, joined."""
        english = []
        if self.english_route is not None and key in self.revelation_english:
            english = self.english_route.finds(self.revelation_english[key], LOOK_DOWN, MIN_UNCOMMON,
                                               *self.quiet_of(self.english_route, key))
        greek, hebrew = self.two_routes(key)
        return Passage.merge(greek, hebrew, english)

    def two_routes(self, key):
        """(the Greek route's finds, the Hebrew route's) for one verse, worked once and kept."""
        if not hasattr(self, "kept_finds"):
            self.kept_finds = {}
        if key not in self.kept_finds:
            self.kept_finds[key] = (self.greek_route.finds(self.revelation[key], LOOK_DOWN),
                                    self.hebrew_route.finds(self.revelation[key], LOOK_DOWN))
        return self.kept_finds[key]

    def aramaic_line(self):
        """One line of the report: whether the Aramaic was read as Hebrew."""
        if self.aramaic:
            return (f"Aramaic: {len(self.aramaic):,} Aramaic roots read as their Hebrew counterparts "
                    f"(aramaic_pairs.tsv)")
        return ("Aramaic: aramaic_pairs.tsv is not in this folder, so the Hebrew route cannot see "
                "Daniel 2-7 (python3 passage_eval.py build writes it)")

    def listed_for(self, chapter):
        """The allusions listed for a chapter: from the file given with
        --key, else the list beside this script, else the few carried here."""
        listed = ListedAllusions()
        path = self.key_path or (LISTED_TSV if os.path.exists(LISTED_TSV) else "")
        if path:
            listed.load_csv(path, chapter)
        else:
            listed.load_builtin(chapter)
        return listed

    def merged_for(self, chapter):
        """Both routes' finds for every verse of a chapter: {verse number: [Passage]}."""
        return {key[1]: self.passages_for(key)
                for key in sorted(self.revelation) if key[0] == chapter}

    def run_all(self):
        """Every chapter, the counts only: how the method does on
        chapters it was not tuned on."""
        self.prepare()
        self.say("Revelation against the Old Testament: every chapter checked against the list")
        self.say(f"first = the listed passage came first by one route or the other; five = within "
                 f"five places; found = within {LOOK_DOWN}")
        self.say(f"Greek, Hebrew = found within {MARK_DEPTH} places by that route; G only, H only "
                 f"= by that route and not the other")
        self.say(self.aramaic_line())
        self.say(self.english_line())
        if self.english_route is not None:
            self.say(f"English = within {MARK_DEPTH} places by the English route; E only = by the English "
                     f"route and by neither of the others")
            self.say("first, five and found count all three routes; the last line gives them without the English")
        self.say()
        self.say(f"{'chapter':>7} {'listed':>7} {'first':>6} {'five':>5} {'found':>6} {'missed':>7} "
                 f"{'Greek':>6} {'Hebrew':>7} {'G only':>7} {'H only':>7}"
                 + (f" {'English':>8} {'E only':>7}" if self.english_route is not None else ""))
        total = Counter()
        for chapter in sorted({key[0] for key in self.revelation}):
            listed = self.listed_for(chapter)
            if not listed.rows:
                continue
            tally, _ = self.tally(listed, self.merged_for(chapter))
            tally["listed"] = len(listed.rows)
            total.update(tally)
            self.count_line(str(chapter), tally)
        self.say()
        self.count_line("all", total)
        if total["listed"]:
            self.say()
            self.say(f"Of {total['listed']} listed allusions: {100 * total['five'] / total['listed']:.0f} "
                     f"in 100 within five places, {100 * total['found'] / total['listed']:.0f} in 100 "
                     f"within {LOOK_DOWN}, {100 * total['not found'] / total['listed']:.0f} in 100 missed.")
            self.say("Chapter 18 is the one the settings were tuned on; the others are the fair test.")
            if self.english_route is not None:
                self.say(f"Within {MARK_DEPTH} places: {total['ten two']} by the Greek or Hebrew route, "
                         f"{total['ten any']} with the English route added.")
                self.say(f"By the Greek and Hebrew routes alone: {total['first two']} first, "
                         f"{total['five two']} within five, {total['found two']} within {LOOK_DOWN}.")
        name = "revelation_all_trial.txt" if self.version in ("KJV", "OFF") else \
            f"revelation_all_trial_{self.version}.txt"
        path = os.path.join(HERE, name)
        with open(path, "w", encoding="utf-8") as out:
            out.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {path}")

    def run_versions(self, wanted):
        """
        The English route by one translation after another, each
        against the same Greek and Hebrew finds: which English bridges
        the most gaps?  `wanted` is a list of abbreviations, or empty
        for every translation that has both Revelation and an Old
        Testament.
        """
        self.version = "OFF"
        self.prepare()
        names = dict(EnglishText.available())
        chosen = [v.upper() for v in wanted] or ["KJV"] + [a for a in names if a.upper() != "KJV"]
        self.say("Revelation against the Old Testament: the English route by one translation after another")
        self.say(f"English = listed allusions the English route brought within {MARK_DEPTH} places; "
                 f"E only = of those, the ones")
        self.say("neither the Greek nor the Hebrew route did; any = within ten places by any of the three routes.")
        self.say("first, five and found count all three routes.  A translation that numbers its verses")
        self.say("another way than the King James (the Douay, Wycliffe) is not renumbered, and loses by it.")
        self.say(self.aramaic_line())
        self.say()
        self.say(f"{'':<5} {'translation':<34} {'English':>8} {'E only':>7} {'any':>5} {'first':>6} "
                 f"{'five':>5} {'found':>6}")
        chapters = sorted({key[0] for key in self.revelation})
        every, skipped, two = set(), [], set()
        for version in chosen:
            text = EnglishText(version)
            self.revelation_english, english_verses = text.load()
            self.states.write_draft(text, self.revelation_english)
            # Wanted: all of Revelation, and an Old Testament to set it against
            if len(self.revelation_english) < 300 or len(english_verses) < 30:
                skipped.append(version if not text.problem else f"{version} ({text.problem})")
                continue
            self.english_text = text
            self.english_route = RouteFinder("English", self.revelation_english,
                                             Texts.windows(english_verses, self.window),
                                             lambda word: [(word, 1.0)])
            total, reached = Counter(), {"english": set(), "two": set()}
            for chapter in chapters:
                listed = self.listed_for(chapter)
                if listed.rows:
                    tally, _ = self.tally(listed, self.merged_for(chapter), reached)
                    total.update(tally)
            every |= reached["english"]
            two = reached["two"]
            self.say(f"{version:<5} {(names.get(version) or text.name)[:34]:<34} {total['english']:>8} "
                     f"{total['english only']:>7} {total['ten any']:>5} {total['first']:>6} "
                     f"{total['five']:>5} {total['found']:>6}")
        self.say()
        self.say(f"The Greek or Hebrew route alone brings {len(two)} within {MARK_DEPTH} places.")
        self.say(f"Some translation or other brings {len(every)} within {MARK_DEPTH} places by its English; "
                 f"{len(every - two)} of those are found by neither the Greek nor the Hebrew route.")
        if skipped:
            self.say("Left out (no Revelation, or no Old Testament): " + ", ".join(skipped))
        path = os.path.join(HERE, "revelation_versions_trial.txt")
        with open(path, "w", encoding="utf-8") as out:
            out.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {path}")

    # -------------------------------------------------------------------------
    # The vote of the translations
    # -------------------------------------------------------------------------

    def run_vote(self, what, min_families, rebuild):
        """vote 5, or vote all."""
        self.version = "OFF"            # the vote reads the translations itself
        self.prepare()
        self.votes = Votes(self.window, self.states)
        if rebuild or not os.path.exists(self.votes.path):
            print("Reading every translation (a minute or two; kept for next time) ...")
        self.votes.load(rebuild)
        if not self.votes.finds:
            sys.exit("No translation with both Revelation and an Old Testament was found "
                     "(atlas_source.db should be beside the atlas).")
        if what.lower() == "all":
            self.vote_all()
        elif what.lower() == "list":
            self.vote_list(min_families if min_families else READING_FAMILIES)
        else:
            min_families = min_families or 2
            self.chapter = int(what)
            self.vote_chapter(min_families)

    def vote_header(self):
        votes = self.votes
        groups = defaultdict(list)
        for version, family in sorted(votes.family.items()):
            groups[family].append(version)
        self.say(f"{len(votes.finds)} translations in {votes.family_count} families, each naming its "
                 f"{MARK_DEPTH} best passages for a verse by its own English")
        self.say("Families: " + "; ".join(", ".join(members) for _, members in sorted(
            groups.items(), key=lambda item: (-len(item[1]), item[0]))))
        self.say(f"Words: {self.states.label()}.  A word in [brackets] is shown, not counted.")

    def targets_for(self, listed, number):
        """The Old Testament verses listed for one verse of Revelation."""
        return set().union(*[row[3] for row in listed.rows if number in row[2]] or [set()])

    @staticmethod
    def place_on(finds, verses):
        """The place of the first find whose window lies on the verses, or None."""
        return next((place for place, find in enumerate(finds, start=1)
                     if find.window.english & verses), None)

    def vote_chapter(self, min_families):
        """One chapter: for every verse, the passages the translations agree on."""
        votes = self.votes
        keys = sorted(key for key in self.revelation if key[0] == self.chapter)
        if not keys:
            sys.exit(f"Revelation {self.chapter} was not found in lxx.db.")
        listed = self.listed_for(self.chapter)
        self.say(f"Revelation {self.chapter} against the Old Testament: the vote of the translations")
        self.vote_header()
        self.say(f"Shown: passages named by {min_families} families or more, the most agreed on first, "
                 f"{self.top} to a verse.")
        self.say("Columns: fam = families naming it; tr = translations naming it; 1st = translations "
                 "placing it first;")
        self.say("G, H = its place by the Greek route and the Hebrew route (- = not in the first "
                 f"{LOOK_DOWN}); the passage;")
        self.say("the shared words, by the King James when it is among the voters.  A star = listed "
                 "for that verse.")
        self.say()
        for key in keys:
            targets = self.targets_for(listed, key[1])
            greek, hebrew = self.two_routes(key)
            self.say(f"Rev {key[0]}:{key[1]}  {self.english.text.get((66, key[0], key[1]), '')}")
            shown = 0
            for passage in votes.passages(*key):
                if len(passage["families"]) < min_families or shown == self.top:
                    break
                self.say(self.vote_line(passage, targets, greek, hebrew))
                shown += 1
            if not shown:
                self.say(f"      (no passage named by {min_families} families)")
            self.say()

        # The listed allusions of the chapter, and how they fared
        if listed.rows:
            self.say("=" * 78)
            self.say(f"Checked against the list: {len(listed.rows)} allusions listed for this chapter")
            self.say("For each: the most families naming a passage on the listed verses, and its "
                     "place by the two routes")
            self.say()
            agreed = 0
            for revelation, old, verses, targets in listed.rows:
                best = self.best_vote(verses, targets)
                agreed += best["families"] >= 2
                place = lambda value: str(value) if value else "-"
                self.say(f"  fam {best['families']:>2}  tr {best['translations']:>2}   "
                         f"Greek {place(best['greek']):<3} Hebrew {place(best['hebrew']):<3} "
                         f"Rev {revelation:<10} {old}")
            self.say()
            self.say(f"Of {len(listed.rows)} listed: {agreed} are named by two families or more.")
        path = os.path.join(HERE, f"revelation_vote_{self.chapter}.txt")
        with open(path, "w", encoding="utf-8") as out:
            out.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {path}")

    @staticmethod
    def lead_voter(passage):
        """The voter whose words and window are shown: the King James
        when it voted, else the best-placed translation."""
        voters = passage["voters"]
        return voters["KJV"] if "KJV" in voters else min(voters.values(), key=lambda v: v[0])

    def capitals(self, text, words):
        """A King James verse with the shared words in capitals, and
        the words shown without being counted in [brackets]."""
        if not hasattr(self, "stemmer"):
            self.stemmer = EnglishText("KJV")       # for its table of stems only
        wanted = {word for word in words if not word.startswith("[")}
        shown = {word.strip("[]") for word in words if word.startswith("[")}

        def mark(match):
            word = match.group(0)
            plain = word.lower()
            if plain.endswith("'s"):
                plain = plain[:-2]
            stem = self.stemmer.stems.get(plain, plain)
            return word.upper() if stem in wanted else f"[{word}]" if stem in shown else word
        return re.sub(r"[A-Za-z]+(?:['-][A-Za-z]+)*", mark, text)

    def vote_list(self, min_families):
        """
        The reading list: every passage named by `min_families` families
        or more, in Revelation's order, numbered, written to a text file
        for reading and a .tsv for marking.
        """
        votes = self.votes
        rows = []
        for chapter in sorted({key[0] for key in self.revelation}):
            self.chapter = chapter
            listed = self.listed_for(chapter)
            for key in sorted(k for k in self.revelation if k[0] == chapter):
                targets = self.targets_for(listed, key[1])
                greek, hebrew = self.two_routes(key)
                seen = {}                   # (book, the shared words) -> the row already made
                for passage in votes.passages(*key):
                    if len(passage["families"]) < min_families:
                        break
                    place, words, window = self.lead_voter(passage)
                    # A repeated passage (the twelve offerings of Numbers 7)
                    # is listed once, the others named beside it
                    same = (min(window)[0], frozenset(words))
                    if same in seen:
                        seen[same]["like"].append(self.english.reference(set(window)))
                        continue
                    g = self.place_on(greek, passage["verses"])
                    h = self.place_on(hebrew, passage["verses"])
                    by_g, by_h = bool(g and g <= MARK_DEPTH), bool(h and h <= MARK_DEPTH)
                    row = {"key": key, "window": sorted(window), "words": words,
                           "families": len(passage["families"]), "translations": len(passage["voters"]),
                           "first": sum(1 for voter in passage["voters"].values() if voter[0] == 1),
                           "greek": g, "hebrew": h,
                           "mark": "both" if by_g and by_h else "LXX" if by_g else "HEB" if by_h else "ENG",
                           "listed": bool(passage["verses"] & targets), "like": []}
                    seen[same] = row
                    rows.append(row)

        # -- the text to read ---------------------------------------------------
        marks = Counter(row["mark"] for row in rows)
        on_list = sum(row["listed"] for row in rows)
        self.say("Revelation's allusions to the Old Testament: a reading list")
        self.say(f"Every Old Testament passage that {min_families} or more of the {votes.family_count} "
                 f"families of English translations name")
        self.say("among their ten best for a verse of Revelation, each by its own English.  In "
                 "Revelation's order.")
        self.vote_header()
        self.say()
        self.say(f"{len(rows)} passages.  {on_list} are on the list of known allusions; "
                 f"{len(rows) - on_list} are not, and are to be judged by reading.")
        self.say(f"By the Greek and Hebrew routes: {marks['both']} found by both, {marks['LXX']} by the "
                 f"Greek alone (LXX), {marks['HEB']} by the Hebrew alone (HEB),")
        self.say(f"{marks['ENG']} by neither (ENG: the English alone).  LXX and HEB are prompts to look, "
                 "not verdicts.")
        self.say("A high vote shows the words truly stand in both passages.  It does not show that "
                 "Revelation alludes:")
        self.say("two passages on one subject share words too.  That is what the reading is for.")
        self.say("The shared words are in CAPITALS; a word in [brackets] is shared but was not counted.")
        self.say(f"Mark your verdicts in {os.path.basename(READING_TSV)}.")
        wrap = lambda label, text: textwrap.fill(text, width=100, initial_indent=label,
                                                 subsequent_indent=" " * len(label))
        place = lambda value: str(value) if value else "-"
        chapter_now = None
        self.quiet = True                   # the rows go to the file, not the screen
        for number, row in enumerate(rows, start=1):
            chapter, verse = row["key"]
            if chapter != chapter_now:
                chapter_now = chapter
                self.say()
                self.say("=" * 100)
                self.say(f"REVELATION {chapter}")
            reference = self.english.reference(set(row["window"]))
            self.say()
            self.say(f"{number}.  Rev {chapter}:{verse}   with   {reference}"
                     + ("     * on the list" if row["listed"] else ""))
            self.say(f"      {row['families']} families, {row['translations']} translations "
                     f"({row['first']} place it first)   Greek {place(row['greek'])}, Hebrew "
                     f"{place(row['hebrew'])}   mark: {row['mark']}")
            self.say(wrap("      Rev  ", self.capitals(
                self.english.text.get((66, chapter, verse), ""), row["words"])))
            old = "  ".join(f"[{c}:{v}] " + self.capitals(self.english.text.get((b, c, v), ""), row["words"])
                            for b, c, v in row["window"])
            self.say(wrap("      OT   ", old))
            if row["like"]:
                more = "; ".join(row["like"][:6]) + (" ..." if len(row["like"]) > 6 else "")
                self.say(wrap("      and the same words in:  ", more))
        self.quiet = False
        with open(READING_TXT, "w", encoding="utf-8") as out:
            out.write("\n".join(self.lines) + "\n")

        # -- the table to mark, verdicts already made carried over ---------------------
        verdicts = {}
        if os.path.exists(READING_TSV):
            with open(READING_TSV, encoding="utf-8-sig", newline="") as f:
                for old_row in csv.DictReader(f, delimiter="\t"):
                    if (old_row.get("Verdict") or "").strip() or (old_row.get("Note") or "").strip():
                        verdicts[(old_row.get("Revelation"), old_row.get("Old Testament"))] = (
                            old_row.get("Verdict") or "", old_row.get("Note") or "")
        carried = 0
        with open(READING_TSV, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(["No", "Revelation", "Old Testament", "Families", "Translations", "First",
                             "Greek", "Hebrew", "Mark", "Listed", "Shared words", "Verdict", "Note"])
            for number, row in enumerate(rows, start=1):
                revelation = f"{row['key'][0]}:{row['key'][1]}"
                reference = self.english.reference(set(row["window"]))
                verdict, note = verdicts.pop((revelation, reference), ("", ""))
                carried += bool(verdict or note)
                writer.writerow([number, revelation, reference, row["families"], row["translations"],
                                 row["first"], place(row["greek"]), place(row["hebrew"]), row["mark"],
                                 "yes" if row["listed"] else "", ", ".join(row["words"]), verdict, note])
            # A verdict on a row that is no longer on the list is not thrown away
            for (revelation, reference), (verdict, note) in verdicts.items():
                writer.writerow(["", revelation, reference, "", "", "", "", "", "", "",
                                 "(no longer on the list)", verdict, note])
        print(f"\nSaved to {READING_TXT}")
        print(f"     and {READING_TSV}" + (f" ({carried} verdicts carried over)" if carried else ""))

    def vote_line(self, passage, targets, greek, hebrew):
        """One voted passage as a line of the report."""
        voters = passage["voters"]
        star = "*" if passage["verses"] & targets else " "
        first = sum(1 for voter in voters.values() if voter[0] == 1)
        words = self.lead_voter(passage)[1]
        g, h = self.place_on(greek, passage["verses"]), self.place_on(hebrew, passage["verses"])
        return (f"  {star} fam {len(passage['families']):>2}  tr {len(voters):>2}  1st {first:>2}   "
                f"G{g if g else '-':<3}H{h if h else '-':<3} "
                f"{self.english.reference(passage['verses']):<30} {', '.join(words)}")

    def best_vote(self, verses, targets):
        """For a listed allusion: the most families naming a passage on
        its verses, and the best place the two routes gave those verses."""
        best = {"families": 0, "translations": 0, "greek": None, "hebrew": None}
        for number in sorted(verses):
            key = (self.chapter, number)
            if key not in self.revelation:
                continue
            for passage in self.votes.passages(*key):
                if passage["verses"] & targets:
                    size = (len(passage["families"]), len(passage["voters"]))
                    if size > (best["families"], best["translations"]):
                        best["families"], best["translations"] = size
            greek, hebrew = self.two_routes(key)
            for name, finds in (("greek", greek), ("hebrew", hebrew)):
                place = self.place_on(finds, targets)
                if place and (best[name] is None or place < best[name]):
                    best[name] = place
        return best

    def vote_all(self):
        """
        Every chapter.  Two tables.  The first asks whether the vote
        tells true from chance: of the passages named by one family, by
        two, and so on, how many are on the list, and how many did the
        Greek or Hebrew route find too.  The second asks how the listed
        allusions fared.
        """
        votes = self.votes
        total_families = votes.family_count
        self.say("Revelation against the Old Testament: the vote of the translations, every chapter")
        self.vote_header()
        self.say(self.aramaic_line())
        self.say()
        by_count = defaultdict(Counter)     # families naming it -> counts
        rows_by = defaultdict(Counter)      # the listed rows, by their best vote
        for chapter in sorted({key[0] for key in self.revelation}):
            self.chapter = chapter
            listed = self.listed_for(chapter)
            for key in sorted(k for k in self.revelation if k[0] == chapter):
                targets = self.targets_for(listed, key[1])
                greek, hebrew = self.two_routes(key)
                for passage in votes.passages(*key):
                    n = len(passage["families"])
                    g = self.place_on(greek, passage["verses"])
                    h = self.place_on(hebrew, passage["verses"])
                    by_count[n]["passages"] += 1
                    by_count[n]["listed"] += bool(passage["verses"] & targets)
                    by_count[n]["two"] += bool((g and g <= MARK_DEPTH) or (h and h <= MARK_DEPTH))
            for revelation, old, verses, targets in listed.rows:
                best = self.best_vote(verses, targets)
                two = any(place and place <= MARK_DEPTH for place in (best["greek"], best["hebrew"]))
                rows_by[best["families"]]["rows"] += 1
                rows_by[best["families"]]["two"] += two

        self.say("1. Does the vote tell true from chance?")
        self.say("   Every passage any translation named for any verse, by how many families named it.")
        self.say("   listed = on the list for that verse; G or H = also within ten places by the Greek or")
        self.say("   Hebrew route, which never see the English.  If the vote means anything, both shares")
        self.say("   should climb as the families do.")
        self.say()
        self.say(f"   {'families':>8} {'passages':>9} {'listed':>7} {'in 100':>7} {'G or H':>7} {'in 100':>7}")
        for n in sorted(by_count):
            c = by_count[n]
            self.say(f"   {n:>8} {c['passages']:>9,} {c['listed']:>7} {100 * c['listed'] / c['passages']:>7.1f} "
                     f"{c['two']:>7} {100 * c['two'] / c['passages']:>7.1f}")
        self.say()
        self.say("2. How the listed allusions fared")
        self.say("   Each listed allusion by the most families naming a passage on its verses.")
        self.say("   G or H = of those, the ones the Greek or Hebrew route also brought within ten places.")
        self.say()
        self.say(f"   {'families':>8} {'listed':>7} {'G or H':>7} {'neither':>8}")
        listed_total = sum(c["rows"] for c in rows_by.values())
        for n in sorted(rows_by, reverse=True):
            c = rows_by[n]
            self.say(f"   {n:>8} {c['rows']:>7} {c['two']:>7} {c['rows'] - c['two']:>8}")
        half = (total_families + 1) // 2
        by_two = sum(c["rows"] for n, c in rows_by.items() if n >= 2)
        by_half = sum(c["rows"] for n, c in rows_by.items() if n >= half)
        new_half = sum(c["rows"] - c["two"] for n, c in rows_by.items() if n >= half)
        new_two = sum(c["rows"] - c["two"] for n, c in rows_by.items() if n >= 2)
        by_routes = sum(c["two"] for c in rows_by.values())
        self.say()
        self.say(f"Of {listed_total} listed allusions: {by_routes} are within ten places by the Greek or "
                 f"Hebrew route.")
        self.say(f"{by_two} are named by two families or more ({new_two} of them found by neither route); "
                 f"{by_half} by {half} families or more, half of the {total_families} "
                 f"({new_half} of them found by neither route).")
        path = os.path.join(HERE, "revelation_vote_all.txt")
        with open(path, "w", encoding="utf-8") as out:
            out.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {path}")

    def count_line(self, name, tally):
        self.say(f"{name:>7} {tally['listed']:>7} {tally['first']:>6} {tally['five']:>5} "
                 f"{tally['found']:>6} {tally['not found']:>7} {tally['greek']:>6} "
                 f"{tally['hebrew']:>7} {tally['greek only']:>7} {tally['hebrew only']:>7}"
                 + (f" {tally['english']:>8} {tally['english only']:>7}"
                    if self.english_route is not None else ""))

    def root_text(self, find, hebrew):
        """The shared roots of a find as printed, strongest first."""
        shown = []
        for _, g, target in find.shared[:6]:
            gloss = self.texts.gloss.get(g, "")
            word = f"'{gloss}' " if gloss else ""
            shown.append(f"{word}{g}>{target}" if hebrew else f"{word}{self.texts.lemma.get(g, '')} {g}")
        return ", ".join(shown)

    def passage_line(self, passage, targets):
        """One passage as a line of the report."""
        star = "*" if passage.english & targets else " "
        places = (f"G{passage.greek_place if passage.greek_place else '-':<3}"
                  f"H{passage.hebrew_place if passage.hebrew_place else '-':<3}")
        if self.english_route is not None:
            places += f"E{passage.eng_place if passage.eng_place else '-':<3}"
        # Show the route that placed it best; Greek, then Hebrew, on a tie
        ranked = sorted((place, order, find) for order, (place, find) in enumerate((
            (passage.greek_place, passage.greek), (passage.hebrew_place, passage.hebrew),
            (passage.eng_place, passage.eng))) if find is not None)
        _, order, find = ranked[0]
        by_hebrew = order == 1
        note = ""
        if passage.hebrew is not None:
            lacking = sum(1 for verse in passage.hebrew.window.english if verse not in self.in_greek)
            if lacking:
                note = f"   [the Greek lacks {lacking} of these {len(passage.hebrew.window.english)} verses]"
        shared = (", ".join(f"[{word}]" if word in find.shown else word
                            for _, word, _ in find.shared[:6]) if order == 2
                  else self.root_text(find, by_hebrew))
        return (f"  {star} {passage.mark:<6} {places} {find.kept}/{len(find.shared):<3} "
                f"{self.english.reference(passage.english):<28} {find.window.label:<22} "
                f"{shared}{note}")

    def run(self):
        self.prepare()
        chapter_verses = sorted(key for key in self.revelation if key[0] == self.chapter)
        if not chapter_verses:
            sys.exit(f"Revelation {self.chapter} was not found in lxx.db.")
        listed = self.listed_for(self.chapter)

        self.say(f"Revelation {self.chapter} against the Old Testament, by the Greek route and the "
                 f"Hebrew route" + (" and the English route" if self.english_route is not None else ""))
        self.say(f"{len(self.revelation)} verses of Revelation; {self.counts[0]:,} Septuagint windows "
                 f"and {self.counts[1]:,} Hebrew windows of {self.window} verses; read in "
                 f"{self.read_seconds:.1f} seconds")
        self.say(self.aramaic_line())
        self.say(self.english_line())
        self.say(f"Equivalents: {len(self.equivalents.of):,} Greek roots given Hebrew roots, from "
                 f"{self.equivalents.paired:,} paired verses (saved as "
                 f"{os.path.basename(EQUIVALENTS_TSV)})")
        self.say("Columns: mark; place by the Greek route (G) and the Hebrew route (H); order "
                 "(kept/shared); the King James passage;")
        self.say("the passage in its own text; shared roots (for the Hebrew route, the Greek root "
                 ">the Hebrew root it was read as)")
        self.say(f"mark = which route found it within {MARK_DEPTH} places.  A star marks a find "
                 f"listed for that verse.")
        if self.english_route is not None:
            self.say("E = place by the English route; +E = the English route found it too, ENG = it alone "
                     "did; an English find shows its shared English words")
        self.say()

        merged = {}
        for key in chapter_verses:
            verse = self.revelation[key]
            targets = set().union(*[row[3] for row in listed.rows if key[1] in row[2]] or [set()])
            passages = self.passages_for(key)
            merged[key[1]] = passages
            self.say(f"Rev {key[0]}:{key[1]}  {self.english.text.get((66, key[0], key[1]), '')}")
            shown, per_book = 0, Counter()
            for passage in passages:
                if passage.mark == "-" or per_book[passage.book] >= PER_BOOK:
                    continue
                per_book[passage.book] += 1
                self.say(self.passage_line(passage, targets))
                shown += 1
                if shown == self.top:
                    break
            if not shown:
                self.say("      (no find with two uncommon roots)")
            self.say()

        self.check(listed, merged)
        path = os.path.join(HERE, f"revelation_{self.chapter}_trial.txt")
        with open(path, "w", encoding="utf-8") as out:
            out.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {path}")

    def tally(self, listed, merged, reached_by=None):
        """
        For each listed allusion, the best place its passage reached by
        each route.  Returns (the counts, the lines that say so).  When
        `reached_by` is given, the rows the English route brought within
        ten places are added to reached_by["english"], and those the
        Greek or Hebrew route did to reached_by["two"].
        """
        tally, lines = Counter(), []
        for revelation, old, verses, targets in listed.rows:
            best = {"G": None, "H": None, "E": None}   # route -> (place, verse number, passage)
            for number in sorted(verses):
                for passage in merged.get(number, []):
                    # A route is credited only when its own window lies on
                    # the listed verses, not when a joined find of another
                    # route does
                    for route, place, find in (("G", passage.greek_place, passage.greek),
                                               ("H", passage.hebrew_place, passage.hebrew),
                                               ("E", passage.eng_place, passage.eng)):
                        if place and find.window.english & targets and (
                                best[route] is None or place < best[route][0]):
                            best[route] = (place, number, passage)
            greek, hebrew, english = best["G"], best["H"], best["E"]
            reached = [b[0] for b in (greek, hebrew, english) if b]
            # The same counts without the English route, to compare with earlier runs
            reached_two = [b[0] for b in (greek, hebrew) if b]
            if reached_two:
                tally["found two"] += 1
                tally["first two"] += min(reached_two) == 1
                tally["five two"] += min(reached_two) <= 5
            if not reached:
                tally["not found"] += 1
                lines.append(f"  not found            Rev {revelation:<10} {old}")
                continue
            place = min(reached)
            by_greek = bool(greek and greek[0] <= MARK_DEPTH)
            by_hebrew = bool(hebrew and hebrew[0] <= MARK_DEPTH)
            by_english = bool(english and english[0] <= MARK_DEPTH)
            tally["found"] += 1
            tally["first"] += place == 1
            tally["five"] += place <= 5
            tally["greek"] += by_greek
            tally["hebrew"] += by_hebrew
            tally["greek only"] += by_greek and not by_hebrew
            tally["hebrew only"] += by_hebrew and not by_greek
            tally["english"] += by_english
            tally["english only"] += by_english and not by_greek and not by_hebrew
            tally["ten two"] += by_greek or by_hebrew
            tally["ten any"] += by_greek or by_hebrew or by_english
            if reached_by is not None:
                if by_english:
                    reached_by["english"].add((revelation, old))
                if by_greek or by_hebrew:
                    reached_by["two"].add((revelation, old))
            with_english = (f"English {english[0] if english else '-':<3} "
                            if self.english_route is not None else "")
            lines.append(f"  Greek {greek[0] if greek else '-':<3} Hebrew {hebrew[0] if hebrew else '-':<3} "
                         f"{with_english}Rev {revelation:<10} {old}")
            winner = min((b for b in (greek, hebrew, english) if b), key=lambda b: b[0])
            lines.append(f"                       at verse {winner[1]}: "
                         f"{self.english.reference(winner[2].english)}")
        return tally, lines

    def check(self, listed, merged):
        """Print, for each listed allusion, where its passage came by each route."""
        if not listed.rows:
            self.say("Nothing is listed for this chapter in the list being checked against.")
            return
        self.say("=" * 78)
        self.say(f"Checked against the list: {len(listed.rows)} allusions listed for this chapter")
        self.say(f"For each: the best place the listed passage reached by the Greek route and by "
                 f"the Hebrew route, looking down {LOOK_DOWN}")
        self.say()
        tally, lines = self.tally(listed, merged)
        for line in lines:
            self.say(line)
        count = len(listed.rows)
        self.say()
        self.say(f"Of {count} listed: {tally['first']} came first by one route or the other, "
                 f"{tally['five']} in the first five, {tally['found']} in the first {LOOK_DOWN}, "
                 f"{tally['not found']} not found.")
        self.say(f"Within {MARK_DEPTH} places: {tally['greek']} by the Greek route, {tally['hebrew']} "
                 f"by the Hebrew route; {tally['greek only']} by the Greek route alone, "
                 f"{tally['hebrew only']} by the Hebrew route alone.")
        if self.english_route is not None:
            self.say(f"The English route: {tally['english']} within {MARK_DEPTH} places, "
                     f"{tally['english only']} of them found by neither other route.")

    # -------------------------------------------------------------------------
    # Asking why a listed allusion was not found
    # -------------------------------------------------------------------------

    def why(self, text):
        """
        --why 5                  every allusion listed for chapter 5 that
                                 no route brought within ten places
        --why "5:11 = Dan 7:10"  one verse (or run of verses) and one passage
        """
        text = text.strip().rstrip(".")
        if text.lower() == "all":
            return self.why_all()
        self.prepare()
        if "=" in text:
            revelation, old = (part.strip() for part in text.split("=", 1))
            revelation = revelation.replace("Rev", "").strip()
            self.chapter = int(revelation.split(":")[0])
            listed = ListedAllusions()
            listed.add(revelation, old, self.chapter)
            if not listed.rows:
                sys.exit(f'Could not read "{text}". Write it like "5:11 = Dan 7:10".')
            rows = listed.rows
        else:
            self.chapter = int(text)
            rows = self.missed_rows(self.listed_for(self.chapter), self.merged_for(self.chapter))
            self.say(f"Revelation {self.chapter}: the listed allusions that no route brought "
                     f"within {MARK_DEPTH} places ({len(rows)})")
        self.say("For each route: the best window on the listed verses, what it shares with the verse,")
        self.say(f"and its place as the rule stands (two uncommon roots) and if one were enough.")
        self.say("u = an uncommon root (in no more than 1 window in 20).  The places look down 200.")
        self.say(self.aramaic_line())
        self.say(self.english_line())
        for revelation, old, verses, _ in rows:
            # A row often names several passages; each is worked by itself
            for passage in self.passages_of(old):
                targets = ListedAllusions.old_testament_verses(passage)
                if not targets:
                    continue
                self.say()
                self.say("=" * 78)
                self.say(f"Rev {revelation}   listed against   {passage}")
                self.say_left_out(verses)
                for route, hebrew in self.routes():
                    self.why_route(route, verses, targets, hebrew)
        name = f"revelation_why_{re.sub(r'[^0-9A-Za-z]+', '_', text).strip('_')}.txt"
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {os.path.join(HERE, name)}")

    @staticmethod
    def passages_of(old):
        """'Ps 33:3; 96:1; Isa 42:10' as ['Ps 33:3', 'Ps 96:1', 'Isa 42:10']:
        a part with no book name is given the book of the part before it."""
        passages, book = [], ""
        for part in old.split(";"):
            part = part.strip()
            named = next((name for name in sorted(BOOK_NUMBER, key=len, reverse=True)
                          if part.startswith(name + " ")), None)
            if named:
                book = named
                passages.append(part)
            elif part and book:
                passages.append(f"{book} {part}")
        return passages

    def why_all(self):
        """
        Every chapter: each listed allusion that no route brought
        within ten places, sorted by the kind of miss it is.

            two    a window on the listed verses shares two or more
                   uncommon roots, yet came lower than ten: the words
                   are there and the SCORE put other windows first
            one    the best window shares one uncommon root: shut out
                   by the rule of two
            none   no uncommon root shared: common words, other words,
                   or a word family split between Strong's numbers
            gone   neither text has a window on those verses
        """
        self.prepare()
        self.say("Revelation against the Old Testament: the misses of every chapter, by kind")
        self.say(f"A miss = a listed allusion that no route brought within {MARK_DEPTH} places.")
        self.say("two = two or more uncommon roots shared, yet placed lower; one = one uncommon root shared;")
        self.say("none = no uncommon root shared; gone = no window on those verses in either text.")
        self.say("if one = how many would come within ten places if one uncommon root were enough.")
        self.say(self.aramaic_line())
        self.say(self.english_line())
        self.say()
        self.say(f"{'chapter':>7} {'listed':>7} {'missed':>7} {'two':>5} {'one':>5} {'none':>5} "
                 f"{'gone':>5} {'if one':>7}")
        total, detail = Counter(), []
        for chapter in sorted({key[0] for key in self.revelation}):
            self.chapter = chapter
            listed = self.listed_for(chapter)
            counts = Counter(listed=len(listed.rows))
            for revelation, old, verses, targets in self.missed_rows(listed, self.merged_for(chapter)):
                case = self.miss_case(verses, targets)
                counts["missed"] += 1
                counts[case["kind"]] += 1
                counts["if one"] += bool(case["place one"] and case["place one"] <= MARK_DEPTH)
                place = lambda value: str(value) if value else "-"
                detail.append(f"  {case['kind']:<5} rule {place(case['place rule']):>4}  one {place(case['place one']):>4}"
                              f"  Rev {revelation:<10} {old}")
                if case["shared"]:
                    detail.append(f"        {case['shared']}")
            self.say(f"{chapter:>7} {counts['listed']:>7} {counts['missed']:>7} {counts['two']:>5} "
                     f"{counts['one']:>5} {counts['none']:>5} {counts['gone']:>5} {counts['if one']:>7}")
            total.update(counts)
        self.say()
        self.say(f"{'all':>7} {total['listed']:>7} {total['missed']:>7} {total['two']:>5} "
                 f"{total['one']:>5} {total['none']:>5} {total['gone']:>5} {total['if one']:>7}")
        self.say()
        self.say("Every miss: its kind, its best place as the rule stands and if one root were enough")
        self.say("(looking down 200), and the uncommon roots its best window shares.")
        for line in detail:
            self.say(line)
        path = os.path.join(HERE, "revelation_why_all.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.lines) + "\n")
        print(f"\nSaved to {path}")

    def windows_on(self, route, targets):
        """The windows of a route's text that lie on the given King James verses."""
        if not hasattr(route, "by_english"):
            # Made once for each route: King James verse -> the windows holding it
            route.by_english = defaultdict(set)
            for index, window in enumerate(route.windows):
                for verse in window.english:
                    route.by_english[verse].add(index)
        found = set()
        for verse in targets:
            found |= route.by_english.get(verse, set())
        return found

    def miss_case(self, verses, targets):
        """
        What kind of miss a listed allusion is: the most uncommon roots
        any window on its verses shares with any of its verses of
        Revelation, by either route, and the best place it reaches as
        the rule stands and with one uncommon root enough.
        """
        case = {"kind": "gone", "place rule": None, "place one": None, "shared": ""}
        most = -1
        for route, hebrew in self.routes():
            on_target = self.windows_on(route, targets)
            if not on_target:
                continue
            for number in sorted(verses):
                verse = self.verse_of(route, self.chapter, number)
                if verse is None:
                    continue
                # The most uncommon roots shared with any window on the verses
                shown_roots, left_out = self.quiet_of(route, (self.chapter, number))
                quiet = shown_roots | left_out
                matched_all = route.matched(verse)
                for index in on_target:
                    matched = matched_all.get(index, {})
                    shared = [(g, target) for g, (_, target) in matched.items()
                              if route.is_uncommon(target) and g not in quiet]
                    if len(shared) > most:
                        most = len(shared)
                        case["shared"] = (f"{route.name}, Rev {self.chapter}:{number} with "
                                          f"{route.windows[index].label}: " + ", ".join(
                                              (f"'{g}'" if route is self.english_route else
                                               f"'{self.texts.gloss.get(g, '')}' {g}") +
                                              (f">{target}" if hebrew else "")
                                              for g, target in shared)) if shared else ""
                # Its place under each rule
                for need, key in ((MIN_UNCOMMON, "place rule"), (1, "place one")):
                    place = next((spot for spot, find in enumerate(
                        route.finds(verse, 200, need, shown_roots, left_out), start=1)
                        if find.window.english & targets), None)
                    if place and (case[key] is None or place < case[key]):
                        case[key] = place
        if most >= 0:
            case["kind"] = "two" if most >= 2 else "one" if most == 1 else "none"
        return case

    def missed_rows(self, listed, merged):
        """The listed rows that no route brought within ten places."""
        rows = []
        for row in listed.rows:
            _, _, verses, targets = row
            places = [place for number in verses for passage in merged.get(number, [])
                      for place, find in ((passage.greek_place, passage.greek),
                                          (passage.hebrew_place, passage.hebrew),
                                          (passage.eng_place, passage.eng))
                      if place and find.window.english & targets]
            if not places or min(places) > MARK_DEPTH:
                rows.append(row)
        return rows

    def say_left_out(self, verses):
        """The words of the verses that were never counted, stop words
        aside from the plain ones: what is not in the Textus Receptus,
        and any stop word with a root number, in case it matters."""
        for number in sorted(verses):
            dropped = self.texts.left_out(self.chapter, number)
            missing = [f"{surface} {root}".strip() for surface, root, reason in dropped
                       if reason == "not in the Textus Receptus"]
            stopped = [f"{surface} {root}".strip() for surface, root, reason in dropped
                       if reason == "a stop word"]
            other = [f"{surface} {root}".strip() for surface, root, reason in dropped
                     if reason == "no Greek root number"]
            if missing:
                self.say(f"  Rev {self.chapter}:{number} words not in the Textus Receptus, so not counted: "
                         + ", ".join(missing))
            if stopped:
                self.say(f"  Rev {self.chapter}:{number} stop words, not counted: " + ", ".join(stopped))
            if other:
                self.say(f"  Rev {self.chapter}:{number} words with no Greek root number: " + ", ".join(other))

    def shown(self, route, g):
        """A root of the verse as printed: its English gloss, dictionary
        form and number; for the English route the word alone."""
        if route is self.english_route:
            return f"'{g}'"
        return f"'{self.texts.gloss.get(g, '')}' {self.word(g)}"

    def word(self, root):
        """A root as printed: its dictionary form and its number."""
        return f"{self.texts.lemma.get(root, '')} {root}".strip()

    def why_route(self, route, verses, targets, hebrew):
        """The working of one route for one listed allusion."""
        self.say()
        self.say(f"  The {route.name} route")
        # Every window of this text that lies on the listed verses
        on_target = {index for index, window in enumerate(route.windows) if window.english & targets}
        if not on_target:
            self.say("    This text has no window on those verses" +
                     ("." if hebrew or route is self.english_route else
                      ": the Greek lacks them, or they are not tied to the King James."))
            return
        # The verse and window that score best together, the rule left aside
        best = None
        for number in sorted(verses):
            verse = self.verse_of(route, self.chapter, number)
            if verse is None:
                continue
            for index, matched in route.matched(verse).items():
                if index in on_target:
                    score = sum(part for part, _ in matched.values()) / route.windows[index].weight
                    if best is None or score > best[0]:
                        best = (score, number, verse, index, matched)
        if best is None:
            self.say("    No window on those verses shares a single root with the verse.")
            number = min(verses)
            verse = self.verse_of(route, self.chapter, number)
            if verse is not None:
                self.unshared(route, verse, None, {}, hebrew, sorted(on_target))
            return
        score, number, verse, index, matched = best
        window = route.windows[index]
        self.say(f"    Rev {self.chapter}:{number} with {window.label} "
                 f"({self.english.reference(window.english)})")
        # What they share, strongest first
        uncommon = 0
        shown_roots, left_out = self.quiet_of(route, (self.chapter, number))
        for part, g, target in sorted(((p, g, t) for g, (p, t) in matched.items()), reverse=True):
            quiet = g in shown_roots or g in left_out
            flag = "u" if route.is_uncommon(target) and not quiet else " "
            uncommon += flag == "u"
            turned = route.count_for.get(g, 1.0)
            note = f"   turned down to {turned:.2f}" if turned < 0.995 else ""
            if quiet:
                note = "   shown, not counted" if g in shown_roots else "   left out"
            read_as = f"  read as {self.word(target)}" if hebrew else ""
            self.say(f"      {flag} {self.shown(route, g)}{read_as}{note}")
        self.say(f"    Shared: {len(matched)} roots, {uncommon} of them uncommon.")
        # Its place as the rule stands, and with one uncommon root enough
        for need, wording in ((MIN_UNCOMMON, "As the rule stands"), (1, "If one uncommon root were enough")):
            if uncommon < need:
                self.say(f"    {wording}: shut out, it has {uncommon} uncommon and needs {need}.")
                continue
            place = next((spot for spot, find in enumerate(
                route.finds(verse, 200, need, shown_roots, left_out), start=1)
                if find.window.english & targets), None)
            self.say(f"    {wording}: " + (f"place {place}." if place else "not in the first 200."))
        self.unshared(route, verse, window, matched, hebrew, [])

    def unshared(self, route, verse, window, matched, hebrew, others):
        """What was not shared, on each side, so a near miss can be seen."""
        # Revelation's side: the roots of the verse that found nothing in the window
        left = [g for g in verse.first_seen if g not in matched]
        if left:
            self.say("    Not shared, in the verse of Revelation:")
            if route is self.english_route:
                # English words are short: several to a line
                for start in range(0, len(left), 8):
                    self.say("        " + "  ".join(left[start:start + 8]))
                left = []
            for g in left:
                if hebrew:
                    readings = [self.word(h) for h, _ in route.reading(g)]
                    tail = "  read as " + ", ".join(readings) if readings else "  no Hebrew equivalent"
                else:
                    tail = "" if g in route.rarity else "  not a word of the Septuagint"
                self.say(f"        {self.shown(route, g)}{tail}")
        # The Old Testament side: the uncommon roots of the window, or of
        # every window on the listed verses when none shared anything
        took = {target for _, target in matched.values()}
        indexes = [route.windows.index(window)] if window is not None else others
        seen = []
        for index in indexes:
            for root in route.windows[index].first_seen:
                if root not in took and root not in seen and route.is_uncommon(root):
                    seen.append(root)
        if seen:
            self.say("    Not shared, uncommon roots of the Old Testament passage:")
            step = 8 if route is self.english_route else 4
            for start in range(0, min(len(seen), 4 * step), step):
                self.say("        " + "   ".join(self.word(root) for root in seen[start:start + step]))

    def show_equivalents(self, root):
        """Print the Hebrew roots one Greek root is read as."""
        self.prepare()
        found = self.equivalents.of.get(root)
        print(f"{root}  {self.texts.lemma.get(root, '')}  '{self.texts.gloss.get(root, '')}'")
        if not found:
            print("  no Hebrew equivalent was found for this root")
            return
        print(f"  {'hebrew':<8} {'word':<14} {'share of links':>15} {'linked verses':>14} {'strength':>9}")
        for h, strength, share, verses in found:
            print(f"  {h:<8} {self.texts.lemma.get(h, ''):<14} {share:>15.2f} {verses:>14} {strength:>9.2f}")


# =============================================================================
# The command line
# =============================================================================

def option(arguments, name, default):
    """The value that follows an option such as --top, or the default."""
    if name in arguments and arguments.index(name) + 1 < len(arguments):
        return arguments[arguments.index(name) + 1]
    return default


def main(argv):
    arguments = argv[1:]
    if "--help" in arguments or "-h" in arguments:
        print(__doc__)
        return
    valued = ("--top", "--window", "--key", "--equivalents", "--why", "--english", "--families",
              "--names", "--numbers")
    plain = [a for i, a in enumerate(arguments)
             if not a.startswith("--") and (i == 0 or arguments[i - 1] not in valued)]
    every = bool(plain) and plain[0].lower() == "all"
    versions = bool(plain) and plain[0].lower() == "versions"
    vote = bool(plain) and plain[0].lower() == "vote"
    chapter = 18 if every or versions or vote or not plain else int(plain[0])
    trial = Trial(chapter, int(option(arguments, "--top", "6")),
                  int(option(arguments, "--window", "3")), option(arguments, "--key", ""),
                  option(arguments, "--english", "KJV"),
                  WordStates(option(arguments, "--names", "kept"), option(arguments, "--numbers", "shown")))
    if "--equivalents" in arguments:
        trial.show_equivalents(option(arguments, "--equivalents", ""))
    elif "--why" in arguments:
        trial.why(option(arguments, "--why", ""))
    elif vote:
        # "vote 5" for a chapter, "vote all" for the two tables
        trial.run_vote(plain[1] if len(plain) > 1 else "all",
                       int(option(arguments, "--families", "0")), "--rebuild" in arguments)
    elif versions:
        # "versions" for every translation, "versions KJV,YLT,ERV" for a few
        trial.run_versions([v for v in (plain[1].split(",") if len(plain) > 1 else []) if v.strip()])
    elif every:
        trial.run_all()
    else:
        trial.run()


if __name__ == "__main__":
    main(sys.argv)
