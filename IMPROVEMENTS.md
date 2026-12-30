# Word Atlas: Improvements

The one list of what is proposed, decided and waiting. Each entry says
what it is, where it came from, and its standing: **doing**, **next**,
**waiting**, **on hold** or **idea**. Entries move to DONE at the bottom
with the version that carried them. Add to it whenever a review or a
conversation raises something; the manual's version history records
what shipped, this records what has not.

Last updated 2026-12-30, at version 0.10.119.

## Standing work

**Book-by-book review (doing).** Every book's dossier read against the
text and the literature, with the fixes it asks for, before anything
larger is started. Done so far: Joel, Malachi, Ezekiel, Revelation,
Mark, Matthew, Luke, Job, Genesis, Leviticus, Exodus, Psalms, Isaiah,
Jeremiah, 1 and 2 Kings, 1 and 2 Chronicles, Daniel, Numbers,
Deuteronomy, Joshua, Judges, Ruth, 1 and 2 Samuel, Ezra, Esther,
Nehemiah, and the Poetry group against each other (Psalms, Proverbs,
Ecclesiastes, Song of Solomon, Job), Lamentations, and the Twelve
(Hosea, Amos, Obadiah, Micah, Nahum, Habakkuk, Zephaniah, Haggai,
Zechariah, Malachi, Jonah; Joel and Malachi were read earlier), John,
Acts, Romans, 1 and 2 Corinthians, Galatians, Ephesians, Philippians,
Colossians, 1 and 2 Thessalonians, Hebrews, James, 1 and 2 Peter,
1, 2 and 3 John, Jude: the Epistles group complete. Revelation's regenerated page read.
Still to read: the Pastorals and Philemon as pages of their own. The three dossiers
the Revelation reviewer asked for (Isaiah, Hebrews, Mark) are to be
regenerated with the fixed 1b and read.

**The canon-wide rerun (done 2026-10-03; again 2026-10-20 on
0.10.101).** All 66 dossiers on 0.10.50 read through: no traceback, NaN
or None, every refusal as designed, Job's eight parts and the
Psalter's five Books right. Four things fixed in 0.10.52 (a declined
table's header, duplicate phrase rows, "ch None", 1d's run supply) and
one footer added (1b's Aramaic baseline). The second rerun, `dossier
all --results` on 0.10.101 (2,191 pages: 66 book, 1,189 chapter, 134
section, 201 compare, 535 word and 66 testament pages), checked by
machine rather than read through: no traceback; every table without
rows carries its reason; no cell reads None or nan except six cells of
section 5 (Reach and depth), "deepest at" printing "Nahum None" for a
word spread evenly through a short book (Obadiah, Nahum twice,
Habakkuk, Haggai, 2 Thessalonians). Fixed in 0.10.101 ('.' for a word
with no deepest chapter). The new 7v and 7p are on every book page.
Rerun the dossiers after the next change that touches a table.

**Check the poetry flag against a printed BHS (standing).**
atlas_morph.py's POETRY_LAYOUT decides which verses count as poetry
for the half-verse table (verse_cola.poetic) and so for section 7p of
the book page. It covers Psalms, Proverbs, Song and Lamentations
throughout, Job without its prose frame and 32:1-5, Joel without 1:1
and 3:4-8, and Amos without 1:1, 7:1-17 and 8:1-2, all from memory of
the BHS layout. Check each range page by page against a printed BHS,
and add the other prophets the same way, book by book, as they are
read. Until a book is added its 7p says "Not measured". (From the
structure trial, 2026-10-19.)

**The manual's own review (next).** Read one part of the manual against
the program with a book open and note where a table's description does
not match the screen. The manual has not had this yet.

## Reporting

**A reporting module (half done 0.10.68).** atlas_report.py holds
Report and Section, the text layout, trimming, saving, the dossier's
head and a results writer, and atlas_pages.py and atlas_query.py read
them from it. Still outside it: the window's own layout
(word_atlas.py draws tables from the same Report objects with its
own code), and atlas_lift.py's printed head. Bringing those under
the module is the other half.

**A description of how reports should look (done 0.10.68).** Manual
section 11a: what every report opens with, how sections are numbered
and titled, what a note and a footer say, how numbers are rounded,
how a verse is written, when a table declines, how a trimmed report
is marked, and how the results database stores it.

**The results database (done 0.10.68; its first questions 0.10.69).**
`dossier all --results` writes every page of the canon as rows of
reports/results.db in one run; atlas_results.py asks it the first
questions (shares, deltas, seams, declined, section, diff, sql) and
saves each answer as text under reports/. Next: `diff` as the test
script's "dossier against a kept copy", run before a commit against
the last canon run; and more questions as reviews raise them (the
1d rates by book against their runs; every 4a partner table in one
list; the declined tables by reason).

**The Septuagint's spellings of names (next, by hand).** The
Septuagint spells some names its own way and the tagging leaves them
without a Strong's number, so a Greek run breaks on a name the two
texts share: 'the wisdom of Solomon' (Matthew 12:42 against 2
Chronicles 9:3) stops at two words because Σαλωμων is L:σαλωμων and
Σολομῶνος is G4672. The equivalents table mends each: `python3
atlas_lxx.py equivalents add L:σαλωμων G4672 --note "Solomon"`, and
the same for L:ηλιου G2243 (Elijah), L:ελισαιε G1666 (Elisha),
L:ασαφ G760 (Asaph), L:ισσαχαρ G2466 (Issachar); and one
between the two taggings rather than a spelling, G1638 (the Mount of
Olives as a grove, the New Testament's tag) against G1636 (olives,
the Septuagint's), which breaks 'upon the mount of olives' (Matthew
24:3 against Zechariah 14:4): `equivalents add G1638 G1636`; the survey of
untagged capitalised Septuagint lemmas (343 Solomon, 208 Jonathan,
170 Moab ...) is mostly names the New Testament never uses, which
need nothing.

**Graded quotation lists beside the cross references (waiting).** The
cross references (0.10.75) say which verses readers linked, not why.
A graded list of Old Testament quotations in the New (quotation,
allusion, possible allusion) would let `atlas_results.py listed`
score 4e by grade, which is the honest measure of the Septuagint
layer. Blue Letter Bible's list is the candidate; permission asked
2026-10-07, since it is over their 500-word limit. The table in
atlas_listed.py takes a source column when one arrives.

**The Word Atlas Reader (first version 0.10.73).** A separate program
in its own repository for readers who have the dataset and not the
program: atlas_pack.py zips results.db with a manifest into one .wadb
file, and the Reader opens it with no Bible build or main program
behind it (pages as text by the shared layout, tables as sortable
grids, search, the results questions, a Claude panel that answers
through a read-only SQL tool with the reader's own key). Next: a
PyInstaller build for Windows and Ubuntu so the reader installs
nothing; the Reader's own tests kept in step when atlas_report.py or
atlas_results.py change (it carries copies of both); a cross-book
Section page's section list, which the stored page cannot mark (the
Reader lists sections on any Section page with more than six tables).

**Trimmed pages (done 0.10.28).** --top N, --only 1,2,4a and --quiet on
every command-line page, so a report can be read at a glance. The lab
appendix uses them.

## The pages

**Buttons cut off in the top bar (done 0.10.106; Reader 0.3.17).** On
the Word page the bar holds a book, a word and Any book, and at a
1,272-pixel window four buttons showed "ıny boo", "ve as te", "ve doss"
and "build atl". The style sheet's `min-width: 50px` for every button
replaced Qt's own least width (the label's), so a crowded bar could
squeeze a button to 50 pixels whatever its text. The rule is gone;
fit_buttons gives every button (top bar, Ask row, Workbench) a least
width of its label, at least 56 pixels; Rebuild atlas moved to the Ask
row beside the Build box; the ?, back and forward buttons are 40 pixels.
At an 11-point font the Word page now needs 1,193 pixels and nothing
is cut; a narrower window stops at that width rather than squeezing.
The Reader had the same fault in another form: its Run box sized itself
to its longest entry (a run's note lists every book) and the Ask
Claude tab's opening sentence was one unwrapped line, which together
held the window's least width at 1,052 pixels (1,239 at 12 points);
the boxes now take the room the row gives them (the drop-down still
shows each entry whole) and the long labels wrap, for a least width of
about 770. One guard in each program's tests.

**Notes cut off at the right edge (done 0.10.105).** On the Atlas tab
the notes under the title (the book facts, the roots line, the
languages line), the note above each table and the footers below it
were already set to wrap, but a page that a fixed-width picture (the
heat maps, the scatter) or a wide table made wider than the pane
wrapped them to the page's width: Genesis's book page was 3,298 pixels
wide in a pane of 968, and 83 notes ran off the edge, at any window
width. They are now held to the pane's visible width (PageView.
note_label and fit_notes, re-fitted when the pane is resized), as the
Reader's Page and Table tabs show them. The text, the verse pane and
the tables are unchanged; the page still scrolls sideways for a wide
picture or table. A window guard opens Revelation's book page at 1,000
pixels and checks that no note passes the pane's edge.

**A section that crosses a book boundary (done 0.10.64).** CROSS_SECTIONS
in atlas_sections.py, book-qualified chapter lists; the Succession
Narrative and the Elijah and Elisha cycles as its first entries; a
Section page of their own with 7 and 7d against the rest of the
touched books ("the rest" decided as the books the division touches,
less the section). Findings: the Succession Narrative's Delta from
its frame 0.52; the cycles' 0.95 and 0.87 from the frame of Kings
with 0.67 between them, which the control (0.10.65: other story
against the same frame, the Jehu revolt as a third section) showed
to be story against annal, not a northern hand; the lesson, that a
part cut from a book of mixed kinds measures first the kind, is in
manual section 33. The Ark Narrative is the second Samuel entry.
Not done, and open: the book-against-itself tables (6, 6c, 6d) across
books; 7a (the echo map by section) for a cross-book division; a
cross-book Compare (the Succession Narrative against 1 Chronicles
chapter by chapter); more entries (Luke and Acts as one text is the
New Testament case, and the Chronicler's Ezra and Nehemiah).

**A section-level 1d (idea).** Vocabulary richness by part, with the
run figures for the part's size, so that 1 Timothy's hapax rate can
be split between the qualification and vice lists and the rest, and
the Pastorals' subject answered as their size now is.

**The Compare page cap (idea).** A dossier takes five Compare pages;
Deuteronomy's 2 Kings and Jeremiah's Deuteronomy fall off. Either raise
the cap to six or let one section's "later" partner in.

**Heat in the pages (idea).** atlas_heat.py as a Heat page kind in the
window and a section of the dossier, its strip chart a fourth picture
beside the echo map, the shadow map and the reach-and-depth chart. It
reads the same tables and the same catalogue, so the join is mostly
plumbing.

**Delta in the pages, and a function-word table by section (done
0.10.40 for the New Testament, 0.10.55 for the Old from the TAHOT).** atlas_delta.py (Burrows' Delta, style by the
common words) for the questions the vocabulary tables cannot settle:
Isaiah 1 to 39 against 40 to 66, the Succession Narrative against its
frame, Luke against Acts. The 2 Corinthians review (2026-10-03) made
the case exact: 7b cannot tell a change of subject from a change of
letter, since a block on another subject shares little phrasing with
its neighbours either way (the collection, 8 to 9, shares 3 and 4 and
is nobody's separate letter). What separates them is the vocabulary
no subject drives, the particles, conjunctions and pronouns (gar, de,
oun, ouk, the first-person plural), measured a section at a time: a
7c table of function-word rates per section, with Delta between the
sections. The same measurement is what Word Vault's writing-DNA idea
needs, so it pays twice.

**One voice-formula list (idea).** atlas_heat.py skips VOICE_ROOTS for
hammer and atlas_text.py sets aside VOICE_TAGS for echoes; two lists of
one idea, and one should read the other.

**1b and a baseline across a language (idea).** The guard on 1b tests
the testament. If a section of Daniel's Aramaic chapters were ever set
against a Hebrew baseline, 1b would need a language test too, and the
English bridge to carry it, as the echoes have.

## The translations layer (resumed 2026-10-10)

**Where it stands (2026-10-10, 0.10.83).** Built and in use. The
survey measures word-share distance (one changed word counts as
nearly the same; the first measure, whole-verse identity, was
useless); families join by single linkage below 0.15, which gives the
lineages and leaves the independent translations alone (about twenty
families from 33 translations: the King James line with the Revised,
the American Standard, A Conservative Version, the JPS, Darby, the
World English and the New Heart editions; Douay with Challoner; the
two Genevas; the two Tyndales; the Open English pair with the
Twentieth Century; the rest alone), written to metadata.db's
translation_families for hand edits. The six under copyright (JUB,
LEB, NET, LIT, MKJ, BBE) are excluded from the index altogether
(`EXCLUDED`, or a family of 'excluded'). `maps` builds the Hebrew,
Latin and Greek numberings from TVTMS (metadata.db's
tradition_verse_map) and the survey and build renumber a book by
whichever map fits best: Challoner, Wycliffe and the CPD's Psalms by
the Latin, Brenton's by the Greek, the JPS's by the Hebrew, and
smaller seams in Daniel, Jonah, Haggai, Ecclesiastes and the Song;
the survey's Psalms column, which flagged those five, shows them in
step. The index is built on Andrew's machine from Bible Search Lite's
bibles.db directly (no export needed there) and the second
translations guard runs.

**Open.** (0) The within-book 'cited, N roots' case (haker-na,
Genesis 37:32 with 38:25): table 6 is a chapter map, so a 6c-style
list of cited pairs within the book is the place; not built. (a) The
spelling folds do not reach sixteenth-century
spelling, so the Bishops' (0.385 from the King James, though the King
James descends from it), Coverdale (0.529) and Wycliffe (0.640)
undercount what they keep; metadata.db's translation_spellings table
takes folds by hand, and a read of what the index says of the
Bishops' on a few echoes would show whether the work is worth it. (b)
The first canon read of `idiom` (2026-10-10): 376 of 819 rows kept by
the King James family alone, most of them Luke and Acts, the King James
rendering Luke's Septuagintal Greek in its Old Testament English; one
echo kept by every family (Psalm 22:1 in Matthew and Mark). The
reviewer's prediction held; the layer's finding is about the
translation, and could be written up as such (a results question or
a manual section on the King James's Luke).
(c) The index holds the 'rare runs across the seams' the union phase
below needs; the New Testament-only translations have none, as they
should.

**The union of the bridges (idea, after the above).** The index holds
more than the King James echoes: for every translation, every run of
three to five words it has in at most six verses across a language
seam (the `rare` table of `translations_index.db`). Read the other
way, that finds the quotations the King James wording never pairs
because the evangelist's English differs from the prophet's
(Matthew's Micah 5:2, Hosea 11:1, Isaiah 53:4): an echo any
translation finds between a New Testament verse and an Old Testament
one, counted by how many translations and families find it, offered
on 4f as rows the King James bridge missed, with the Greek test run on
them as on the others. Union, not intersection, so one translation's
good wording is enough to raise the pair; the counts then say how many
agree. From the reviewer's comments on the 0.10.79 read.

## The Sefaria layer (idea, 2026-10-10)

Sefaria (sefaria.org) is an open library of Jewish texts: the
Masoretic Tanakh, the Targumim (Onkelos on the Torah, Jonathan on the
Prophets), Mishnah, both Talmuds, the Midrash and the medieval
commentators, each version under its own licence (public domain,
Creative Commons, some non-commercial), with an API that needs no key
and a monthly export of the whole library and its links to public
Google Cloud Storage buckets. What it adds that the atlas lacks is
its links: every place the rabbinic library quotes or comments on a
Bible verse, and the commentators' own cross references between
Tanakh verses. Andrew's order of interest, which sets the order here:
relationships between Hebrew Old Testament passages first; then Greek
New Testament against Septuagint against Old Testament; then the Old
Testament against the Aramaic; then the links to the Greek New
Testament.

**Phase 1, Hebrew against Hebrew (done at 0.10.81, with follow-ups).**
Built: `sefaria_links.py` (hebrew, import, pairs, survey, treasury),
the `cited` column and footers on the Old Testament pages' tables 4
and 6, `atlas_results.py cited`, the Reader's menu item. The first
survey of the full export (2026-10-10): 1.2 million links touch a
Tanakh verse, 5,834 join two Tanakh verses directly (mostly the
Chronicles parallels), 527,000 pairs when derived through
commentaries and by co-citation, 93,000 of them in two or more
passages; the most cited pairs share wording (the two Decalogues, the
kid in its mother's milk, Isaiah 6:3 with Ezekiel 3:12), the rabbinic
gezerah shavah doing by hand what the echo tables do by root, so this
web tests the method on its own ground where the Treasury tests it on
theme; the overlap between the two webs is 1 to 3 percent of
Sefaria's pairs and 7 to 35 percent of the Treasury's. Follow-ups:
(a) the licence of Sefaria's links as a set is not stated on the
pages read so far; confirm it before a dataset with cited counts is
distributed (the texts are licensed one by one, the links are
Sefaria's metadata; counts only travel). (b) The raw citation count
of a verse is the lectionary (the most cited verses are the openings
of the weekly portions), so a per-verse `cited` figure on Word or
Chapter pages would need the commentary-on-its-own-verse links left
out; not built. (c) A results question setting the two webs against
each other and the atlas's echoes (both list, one lists, neither) on
the rows of 4 and 6, now that both columns stand on the page. (f)
The 'cited, N roots' rows (0.10.82) are on table 4 only; the
reviewer asked for the same within a book, where 6 is a chapter map
and not a list of verse pairs, so haker-na (Genesis 37:32 with 38:25)
has no row yet; a 6-side list, or 6c run on cited pairs, is the
place. (d) The
co-citation floor of two passages and the list ceiling of twelve
verses are first guesses; `sefaria_links.py treasury` is the place
to try others. (e) `survey` could report the hand-made against the
automatically detected links by type, which the export's type column
allows.

**Phase 2, Greek New Testament, Septuagint, Old Testament.** Sefaria
holds no New Testament and no Septuagint, so it adds nothing here
directly; this is the atlas's own 4e and 4f, and the translations
layer's union of the bridges (above) is the next step for it.

**Phase 3, the Old Testament against the Aramaic.** The Targumim are
the Old Testament's counterpart to the Septuagint layer: a second
ancient rendering, in a language the atlas already meets in Daniel
and Ezra. The obstacle is tagging: Sefaria's Targum text carries no
Strong's numbers, so matching it to the Hebrew would rest on the
atlas's own stemming of Aramaic, which is thin, or on a Targum
tagged elsewhere. Worth a survey of what tagged Targum text exists
before any design.

**Phase 4, the links to the Greek New Testament.** Where a New
Testament quotation agrees with the Targum against both the Hebrew
and the Septuagint (Mark 4:12 on Isaiah 6:9-10, 'and it should be
forgiven them', is the classic case), the Targum is the witness 4f
lacks when it says 'departs'. This needs phase 3 first.

**Practical note.** The export is large; the way in is to download
the links file (and later a Targum) on Andrew's machine into the
project folder and stage it, as cross_references.db was, rather than
calling the API verse by verse.

## Parts of speech from the Hebrew and Greek (trial, 2026-10-13)

The question raised 2026-10-13: could one packed binary number carry a
word's language, its grammar and its place in the Bible? Tried in
word_code_experiment.py (report in reports/word_code_joel.txt) and
shelved as a possible export format for a published word list. Every
field fits, but packing does not speed the heat work (the counting pass
takes a fraction of a second either way, and plain Python is no faster
on packed numbers), and the atlas's own flags (stop word, feeling,
rare) do not belong in a number meant to be published. What the trial
turned up is worth having without the packing: the Hebrew and Greek
texts in lxx.db tag every word with a part of speech and every proper
name with what it names, and the atlas reads neither.

**The pos and name_kind columns (trial).** atlas_pos.py adds two plain
columns to the tokens of lxx.db, worked out from the morph tags of the
TAHOT and the GNT: pos (verb, noun, adjective, number, adverb, pronoun,
article, preposition, conjunction, particle, interjection, suffix) and
name_kind (person, place, people, title). Run `python3 atlas_pos.py`
once; `--check` counts without writing. No page reads the columns, and
build_tahot.py and build_gnt.py do not call it, so after either is
rebuilt it must be run again (pos_experiment.py refuses to run on
empty rows and says so). Its own readings, set out in its docstring:
an Aramaic word's tag has an A in front that must come off first; the
TAHOT's cardinal-number tag also sits on after, yet, between and
exceedingly, so numbers are known by a checked list of number words;
the Greek numbers that decline are on a like list.

**Thirteen trial measures (trial, eighth round; four of them strips
since 0.10.96, see the strip decision below).** pos_experiment.py scores description, persons, home,
other places, peoples and numbers as shares of content words in a
10-verse window, on the heat script's g2 scale, reading an Old
Testament book in the Hebrew and a New Testament book in the Textus
Receptus Greek. Reports for Joel, Ezekiel and Revelation are in
reports/ (pos_joel.txt and so on). Changed after an outside review of
the first round. Description counts the different adjectives in a
window and leaves out the quantity words (many, other, great; in Greek
also all, whole, each, no one): counted by every adjective, its
strongest spot was the refrain of Ezekiel 32 (slain 14 times,
uncircumcised 10), which hammer already finds. Numbers leave out "one",
a seventh of the Old Testament's number words and, in Ezekiel 37, a
theme of unity and not a count. Places are split into home (Israel,
Judah, Jerusalem, Zion) and other places, and Ammon and Edom, which the
Hebrew source tags as persons in every use, count as other places.

What the second round shows. Ezekiel: other places at the lovers of
Aholah and Aholibah (23), the oracles against the nations (25, 27, 29
to 30), Gog (38) and the borders (47 to 48); numbers at the living
creatures (1) and the temple (40 to 48); persons far below ordinary
throughout (0.6 percent against 6.5). Joel: home is hot from 2:31 to
the end (Zion, Jerusalem, Judah), other places and persons are low,
and there is one number in the book. Revelation: numbers through most
of the book, other places only at the seven churches. Description is the
weak one: once a refrain cannot carry it, Ezekiel has a single hot spot
(17:20 to 18:8, the high and the low tree) and sits exactly at the
ordinary rate, and Revelation has none. It may not earn a strip.

A third round, the same day, on the reviewer's suggestions. A warm
tier: a run of windows at G2 3.84 or beyond that never reaches 10.83
and stands clear of every hot spot, listed under the hot spots, so
that a short passage is not lost. Ezekiel 4, the 390 days and the 40,
comes back at G2 10.7, and Joel 2:11 to 22 shows for description. Each
measure's heading now says what share of ordinary windows is hot and
what share warm (for persons 10 and 8 percent, for home 3 and 7), which
is the weight to give a warm spot: a lead to read, not a finding.
Places are named as the source names them, with the King James's word
in square brackets where it differs (Thebes [No], Migdol [Tower], Tyre
[Tyrus]). Spots of one kind whose verses overlap are joined into one
line: the three Egypt spots of Ezekiel 29 to 31 are one, and in
Revelation the numbers of the seals and trumpets run together from
3:19 to 10:1, which may be more joining than is wanted. And a fault of
the first two rounds is mended: a Hebrew name written as two words
(Beth-el, Hazar-enan) is tagged on both and was counted twice; 491 of
the Old Testament's place words were such second halves.

A fourth round, the same day. Joining was too free, so two spots are
now joined only when they share at least half a window of verses:
Revelation's numbers from 3:19 to 10:1 are four spots where they were
one (the elders and the first seals, the 144,000, the trumpets, the
sixth trumpet), and Ezekiel's Egypt is two (29:5 to 19 and 29:17 to
31:4). And under each measure's heading a line sets the book's own
share of hot and of warm windows beside the ordinary share, because
warm windows are common everywhere. It settles what a list of warm
spots is worth. Ezekiel's fourteen warm home spots are under the
ordinary share (4.9 percent of its windows warm against 6.8), so they
are the ordinary run of "house of Israel" and no finding. Joel's home
is well over it (6.2 percent hot and 17.2 warm against 2.6 and 6.8).
Revelation's numbers are hot in 39 percent of its windows against 3 in
ordinary text. And Ezekiel's other places, though every hot spot is a
passage one would name, are hot in 6.6 percent of its windows against
an ordinary 6.3: the book has no more of them than the Old Testament
at large, and it is where they fall that is of use.

A fifth round, the same day, on the reviewer's recommendations. Two
options. `--ordinary group` measures an Old Testament book against the
other books of its own kind, its baseline group in the catalogue, with
the book itself left out and the whole testament kept beside it in the
first table. A New Testament book stays against the whole New
Testament: Revelation has no other book of its kind there and cannot
be set against Hebrew. `--passage` takes a named passage, or references
written out, and sets its parts side by side, each read in its own
language against its own ordinary. And the Aramaic quantity words
(saggi, rab, rabrab, ochori, ochoran) joined the list left out of
description, which they had inflated in Daniel.

What the yardstick shows. Against the whole Old Testament Ezekiel's
numbers are a little over ordinary (G2 +7); against the other prophets
they are its mark (3.0 percent against 0.7, G2 +411, hot in 17 percent
of its windows against 3). Jeremiah is the prophet of persons (4.0
percent against 1.3 for the others, hot in 23 percent of its windows),
the reverse of Ezekiel. Isaiah is the one with description above its
kind (2.9 percent against 1.9). Zechariah has home and numbers (each
hot in 10 percent of its windows, against 1 and 5). Daniel's kind in
the catalogue is the Persian period (Ezra, Nehemiah, Esther), whose
lists of names and numbers make a poor yardstick for its visions;
against the whole Old Testament its numbers come out at the seventy
weeks (hot, 9:22 to 10:5), the four beasts and ten horns (warm, 7:15 to
8:1) and the days of chapter 12 (warm). Whether Daniel should be read
with the prophets for this purpose is open.

What the passages show. Jeremiah 50 to 51 names Babylon 55 times and
is far over its kind for other places (6.8 percent, G2 +69). Revelation
17 to 18 names it 4 times and is ordinary for places, and shows
instead in numbers (seven heads and ten horns, hot at 17:1 to 18) and
in the merchandise (warm for description at 18:12 to 21): a city spoken
of as "the great city" cannot be seen by a measure of names. Ezekiel 16
and 23 name Jerusalem three times in 112 verses, well under their kind
for home, and are told through other names: Sodom and Samaria, Egypt,
Assyria, the Chaldeans, the Amorite and the Hittite. Among the Gentile
cities, Tyre in Isaiah 23 and Ezekiel 26 to 28 and Babylon in Jeremiah
pile up place names; Babylon in Isaiah 13 to 14 and 47, and Nineveh in
Nahum 3, do not. Reports: pos_<book>_<group>.txt for Daniel, Jeremiah,
Isaiah, Zechariah, Ezekiel and Joel, and pos_passage_<name>_group.txt
for Harlot city, Gentile cities, Israel harlot and "Ezek 16; Ezek 23;
Jer 50-51; Rev 17-18".

A sixth round, the same day, on the reviewer's recommendations. Three
additions. `--ordinary group:Prophecy` names the yardstick group, so
Daniel can be set against the prophets without a change to the
catalogue, where it stays under Persian period. A dates measure, split
out of numbers: a number within two words of "year" or "month" in its
verse, with "day" kept out of the test so the 1,290 days stay with
numbers. It takes the dating formulas of Ezekiel's and Jeremiah's
oracles out of numbers, and with them the spans of years and months,
which the rule cannot tell from dates: in Revelation, which has no
dates, it holds the forty-two months, the five months and the thousand
years. And a wealth measure, in passage reports only: the wealth words
of the feeling list, whatever their part of speech.

What it showed. Daniel against the prophets: numbers hot at the four
beasts and the ten horns (6:26 to 8:1, two spots), the ram and the goat
(8:13 to 23), the seventy weeks (9:21 to 10:6) and the days of chapter
12; persons hot through the court tales and gone from the visions (one
personal name in the 510 content words of chapter 11). Wealth sets
cargo list beside cargo list: Ezekiel 27 at 9.6 percent of its content
words (G2 +161) and Revelation 18 at 5.8 (G2 +86), where description,
which sees adjectives only, had Revelation 18 as a warm lead; and
Ezekiel 16's adorned bride (verses 10 to 13: ornaments, silk, gold,
silver, bracelets, earrings) comes out at 2.0 percent (G2 +21) where
Ezekiel 23 has next to none. The feeling list's wealth words are the
precious goods (gold, silver, pearls, silk, ivory, merchandise) and not
the spices, grain, cattle and slaves of a cargo list, so the measure
sees part of each list; a trade list of its own would see it all.
Reports: pos_daniel_prophecy.txt and pos_passage_ezek_27_rev_18_group.txt
beside the earlier ones, and every earlier report rerun, since numbers
changed.

A seventh round, the same day, at Andrew's asking. Three word-list
measures, in book reports and passage reports alike, each a list of
Strong's numbers kept in the script and counted whatever the part of
speech: feasts (passover, unleavened bread, sabbath, Pentecost,
firstfruits, atonement, booths, jubilee, new moon, the appointed feasts,
the month names; 29 Hebrew and 9 Greek words), landscape (mountain,
hill, river, brook, sea, wilderness, plain, valley, island, rock,
spring, forest, field as common nouns; named rivers and mountains stay
under other places) and character (righteous and wicked, upright,
faithful and true, deceitful, wise and foolish, proud and humble,
merciful, patient; 37 Hebrew and 44 Greek words). Where one Strong's
number carries two meanings the source's gloss decides which uses count
(GLOSS_RULES): moed counts as an appointed feast and not as the tent of
meeting nor Daniel's appointed time of the end; chodesh as the new moon
and not the month; yam as the sea and not the west; tamim as a blameless
man and not an unblemished lamb. Shabua "week" is left out, being the
seventy weeks of Daniel far more often than the Feast of Weeks. The
words of these three are printed by the list's own word, not the King
James's usual word in the book, which misled (Ezekiel's usual word for
yam is "west"). And a "where" line under every measure with no more
than 40 words in the book or part lists each one by its verse, because
in a study of prophecy a feast word or a mountain is worth finding
wherever it stands; a spot list cannot show one verse.

An eighth round, the same day, on the reviewer's read of the seventh.
Character had mixed God's character with the people's: gracious
(chanun) is said of no one but God in the Old Testament, merciful
(rachum) of hardly anyone else, and mercy (chesed) and truth (emeth)
are mostly his, so Joel 2:13 ("gracious and merciful, slow to anger")
scored as character while describing God. Those words, with compassion
and faithfulness and the Greek mercy and compassion, are now a measure
of their own, divine, and character keeps what people are. Two Greek
measures from Galatians 5, shown for Greek texts only: fruit, the nine
of 5:22 to 23 (faith only where the source glosses pistis
"faithfulness", three uses, not where it is belief), and flesh, the
seventeen works of 5:19 to 21. A word may count under one of these and
under character or a feeling list too. "Field" came out of landscape:
the reviewer asked whether it was steering the measure, and it was not
(6 of Joel's 27 landscape words, 26 of Ezekiel's 223), but it is
farmland and the beast of the field far more than a feature of the
land, and Genesis had 49 of its 121 from it. And the guard test went
into test_atlas.py as 0.10.95. In Galatians, fruit is hot at 5:13 to
6:5 (G2 +54) and flesh at 5:10 to 6:4 (+125); in Romans fruit is hot
at 14:10 to 15:1 (peace, love, joy) and flesh at 1:20 to 2:6 and 13:4
to 14:8; divine is hot in Isaiah at 54 and 62 to 63 (mercy and
compassion) and in Romans at 11:28 to 12:4. Not done: the reviewer's
third point, that Revelation's feast language is imagery (palm
branches, trumpets, harvest) and not calendar words, which the feast
list cannot see; the motif lists of Scripture Motifs are the place
that is kept, and reading them from here is the crosswalk still to be
designed.

What it showed. Feasts are rare in the prophets and fall where a reader
would want them: Isaiah 1:13 to 14 and 66:23 (new moon and sabbath),
Isaiah 56 and 58 (sabbath), Jeremiah 17 (sabbath, seven times),
Ezekiel 20 (the sabbaths in the wilderness) and 45 to 46 (the prince's
feasts, passover and unleavened bread), Zechariah 14:16 to 19 (the
feast of booths, G2 +52) and Zechariah's two month names; Daniel has
none, and Revelation one word, the firstfruits of 14:4. Landscape is
Joel's (3.5 percent against 1.4 for the prophets), Isaiah's (G2 +25
against its kind) and Revelation's (hot at the sixth seal, the trumpets,
the dragon and the sea beast, the bowls; 6.6 percent of its windows hot
against 1.2); Daniel has ten such words in the book, and the river of
chapter 12 is the Nile word yeor. Character is Isaiah's above its kind
(G2 +24; righteousness through 5, 11, 26, 33, 58 to 59, pride at Moab
in 16 and Babylon in 13), Ezekiel's at 3, 18 and 33 (the righteous and
the wicked, G2 +35, +53, +66) and 28 (the wisdom of Tyre), and in
Jeremiah it is falsehood (sheqer) through 7 to 10, 14, 23 and 27, the
word of the false prophets. Reports: every report rerun; the seven
earlier measures are unchanged.

Known limits: "other places" holds towns of the land (Bethel, Hebron,
the Jordan) as well as foreign cities, so a strip of foreign places
needs a reviewed list; the sources tag the tribes as persons; titles
(Yahweh, God, Lord, Christ, Pharaoh) are in no measure; one Strong's
number is one entry.

**The strip decision (done 0.10.96).** On the reviewer's evaluation of
the ranking. Two things were settled first. The Hebrew verses already
carry the King James numbering (build_tahot.py files them so, and a
guard now checks it: all 23,145 Old Testament verses match one for
one), so the strips line up without a second map. The own-kind
yardstick moved into atlas_heat.py as `--norm group` and `--norm
group:NAME`. Then, strip by strip: nations (other places and peoples
as one strip, since the source is inconsistent about which a name is,
and peoples alone was too thin), persons, home and numbers became
strips behind their own switch, `--names`, off by default so the
screens stay uncluttered; dates and feasts became marks under the
strips rather than strips, being points and not stretches; description
was dropped (variety and rare do its work); action was left as it is
(the two taggings agree on 94 to 98 percent of verbs); landscape waits;
and character, divine, fruit and flesh went into metadata.db as word
lists beside the feeling words (a separate table, word_lists, because
a word may be in a list and a category both and feeling_words holds
one category per word), drawn with `--families`. The counting rules
(home names, "one", the date words, the feast list, the gloss rules)
moved from the trial script into atlas_pos.py, which the two builders
now call at the end of their run, and the trial script reads them from
there; its reports came out byte for byte the same. "Field" was
checked and taken out of landscape (6 of Joel's 27 landscape words, 26
of Ezekiel's 223, but 49 of Genesis's 121). Two things the trial has
that the strips do not: the warm tier and the "where" lines, which the
trial keeps for reading. (0.10.96 had counted the four lists on the
King James words, without the gloss rules, so the majesty of God
counted as pride on the Isaiah page; 0.10.97 counts them from lxx.db
as the names strips are counted, with the rules, and the page now
agrees with the trial spot for spot. Isaiah 13:3, where the King James
has "my highness", still counts: the source itself glosses ga'avah
"pride" there, and no rule can see past the gloss. The half-window
join rule moved to the pages at the same time. 0.10.98 labelled the
numbers by whole words, counted the Hebrew teens once, and renamed
divine "mercy and truth" after Zechariah 8:16 showed the strip counting
what people are told to speak.) heat_explore.py, the same
day, asks questions of reports/heat_reports.json, every book's four
reports gathered into one file: summary, book, strip, word, compare,
chapters, csv; it is for the reading and writes nothing but the csv.
Still open: landscape
as a strip once its list is read against the text; the feast imagery
of Revelation, which is Scripture Motifs' to hold; the warm tier on
the pages.

**If the measures earn their keep (idea, the rest).** The tags are a
third signal for the nouns layer's reviewed lists beside the Strong's
idioms and the capitals rule, and a stronger one (3,164 roots tagged as
a person, a place or a people, token by token). The King James tokens
can borrow a part of speech by verse and Strong's number where a page
needs it: 96.6 percent of Old Testament pairs and 88.9 percent of New
Testament pairs find their word in the original of the same verse (the
New Testament misses are mostly the separate Strong's numbers the King
James tagging gives to forms of the pronouns and of "to be", which the
Greek text files under one headword; few are content words).

## The nouns layer (next after the reviews)

The question raised 2026-10-02: can the atlas see persons, places and
times the way it now sees feelings? Yes, in three parts, in this order.

**The time-phrase rule.** "Three days", "the seventh month", "forty
years", "the fourteenth day of the first month": a number root within
two positions of a time-unit root (day, night, month, year, sabbath,
week, hour, watch), found on the unit keys the atlas already stores
(the formula "the H7637 H2320" is "the seventh month"). A page-time
rule, no list and no review, printed as a table of a book's time
scheme with the verses behind each row. Exodus 12, Leviticus 23,
Ezekiel 40 to 48 and Revelation are the test cases.

**Reviewed lists of persons, places, peoples, times and numbers.** The
feeling-word layer's shape: a table in the catalogue (root, category,
family, note), drafted by a script from two signals the project has,
the Strong's definitions' fixed idiom ("Samuel, an Israelite", "Salim,
a place in Palestine", "a primitive cardinal number", "a son of", "a
city", "a mountain"; about 1,500 entries carry one) and the atlas's own
names rule (a word printed with a capital inside verses more often than
not); feasts and months (Passover, sabbath, Pentecost, tabernacles,
Abib, Nisan, Adar) by hand, as the harlotry family was. Reviewed in a
spreadsheet and imported, as atlas_feelings.py does. Decide whether the
draft script is a new atlas_nouns.py beside atlas_feelings.py or a
general atlas_wordlists.py both share.

**Where it shows.** In the heat script, three more strips (persons,
places, time), so narrative stretches, itineraries and calendar law
show as bands beside action and feeling. In the pages, a cast-and-
setting table per chapter (who, where, when) and a book-level version;
the time-phrase table; and a Compare map restricted to persons and
places, a map of shared setting (Chronicles against Kings, Acts against
the letters). The refrains table's "names" mark and the kin refrains of
Kings are the cast list by accident; this makes it on purpose.

**Its limits, to be printed.** "Day" H3117 is a unit, an idiom and "the
day of the LORD" at once; "son" H1121 makes patronymics and "children
of Israel". A person list from Strong's is a list of roots, so Zechariah
the prophet and Zechariah the king are one entry, and the table should
say so.

## The Greek New Testament, then the Septuagint (next after the reviews)

Decided 2026-10-02: finish the book-by-book review, then import a
Greek New Testament tagged with Strong's numbers, and only then take up
the Septuagint pages.

**Done 0.10.57: the Septuagint layer, part one (atlas_septuagint.py;
manual 28d).** The decision recorded below is taken: the Septuagint
stays a separate database the pages reach through lxx.db and the
catalogue, not a second translation in atlas.db, so the King James
tagging remains the measured text and the Greek stands beside it as
the function-word layer does. Three tables: 1e the New Testament
book's Greek by keyness against the Septuagint (the kind's books in
Greek for Revelation, the whole otherwise), 1f its Septuagint words
and every New Testament book's share of them (Revelation 26.9%,
Hebrews 24.0%, Acts 20.4% ... John 8.3%, 1 John 5.9%), 4e the echoes
across the testaments in Greek, both directions, with the quotation
grade, the Rahlfs numbering and the synoptic parallels, on book,
chapter and section pages. One key for both texts (lemma repair for
the Septuagint's unnumbered words, the equivalents followed as a
chain, pronouns folded to a person, stop words by the vote of both
texts); the Odes left out.

**Next for the layer.** (1) Done 2026-10-04: L:οιδα entered against
G6063. A second candidate from Hebrews 8:8: Judah is G2455 in the
TAGNT and G2448 in the Septuagint's Jeremiah 38:31 (the person's
number against the land's), and the split breaks the run at "the house
of Judah"; `tags check` should show whether it is general before an
entry is made. (2) Jeremiah's verse map (28b) is now visible on the
pages: 4e prints "Jeremiah (Rahlfs 30:12, no English verse mapped)"
for English 49:18, and the chapters 25 to 51 want finishing by hand;
the first canon-wide `declined` list added Nehemiah to it, whose
fourteen 4e declines mean 2 Esdras 11 to 23 (Rahlfs' Nehemiah) is not
mapped to English Nehemiah either. (3) Done 0.10.61: a run bridged across one
word (changed or added on either side) when three shared words
follow, marked "one word apart" with the gap in brackets; a bracket
with the same word on both sides is a seam between the taggings, and
4e's footer lists them since 0.10.62. They sort into two lists to
act on differently: two legitimate numbers for one word ([μήποτε |
μήποτε] at Matthew 13:15), an equivalents row; and one tagging's slip
([ἕξει | ἕξει] at Matthew 1:23, the Septuagint reading the future of
echo as the noun hexis), a lemma repair on the Septuagint side, which
wants a small table of corrections read by build_lxx.py or by the
layer rather than an equivalence between two real keys. Done 0.10.70: the canon-wide run found three seams, sorted into one
equivalents row (μήποτε G3379 to G3361) and two lemma repairs
(LEMMA_REPAIRS in atlas_septuagint.py); the `seams` question of
atlas_results.py does the listing for later runs. (4) The Old Testament side of 1e: a book's Septuagint
vocabulary against the rest of the Septuagint measures the translator;
decide whether that is wanted. (4b) Done 0.10.60: 4f, the quotations the English echoes find that
4e does not confirm in Greek, as a table with the Greek the two
verses share and a test column. What would carry it further is a
quotation list (the standard catalogue of Old Testament quotations
in the New), which the atlas does not have and the King James
wording cannot supply for Micah 5:2, Hosea 11:1 or Isaiah 53:4 in
Matthew. (5) Pages for the Septuagint-only books
(Sirach, Wisdom, Judith, the Maccabees), which 4e already echoes but
which have no page. (6) 1e and 1f on the Passage page.

**Done 0.10.51: the import.** build_gnt.py reads STEPBible's TAGNT
(CC BY 4.0; the two files downloaded into data/tagnt/, not kept in
git) into lxx.db beside the Septuagint: 7,958 verses, 142,096 words
of every major edition with in_tr and in_na marks, every word keyed
by a Strong's number, parsed and glossed; corpora row greek-nt-tagnt.
Text form decided: amalgamated, with the Textus Receptus (the KJV's
Greek) selectable by in_tr = 1 and Nestle-Aland by in_na = 1. 'tags
splits' reads the splits off the text (47 rows at five verses or
more) and 'equivalents import' takes the kept rows into the table.

**Next: review the splits draft.** `python atlas_lxx.py tags splits
--out splits_draft.tsv`, mark keep = y, `equivalents import`. The
content-word pairs to decide: G756/G757, G1492/G6063, G4412/G4413,
G680/G681, G3440/G3441, G3765/G3756, and the four lemma splits
(G2909/G2908, G5531/G5530, G3117/G3112, G4240/G4236). After that the
root equivalents table is as complete as the two taggings allow, and
the Septuagint pages can start.

**Done 0.10.55: the TAHOT.** build_tahot.py imports STEPBible's tagged
Hebrew Old Testament (four files into data/tahot/) into lxx.db as
corpus TAHOT, element by element, and the function-word layer measures
every Old Testament book from it: 1c and 7d on Isaiah (1 to 39 against
40 to 66: 0.94 with pronouns, 0.69 without), the Psalter's five Books,
Daniel's Hebrew chapters. Aramaic chapters left out. Open from it: the
Succession Narrative and the Elijah cycles still wait for the
cross-book section; a vocabulary-richness (1d) and signature-words
(1b) reading of the Hebrew elements themselves is possible now but not
built, the KJV tagging remaining the atlas's measured text.

**Why the Greek New Testament first (the reasoning, kept).** The root equivalents table (51
rows) is small because the two taggings mostly agree, and it cannot be
finished from the side the atlas has: the Septuagint tokens carry Greek
forms, lemmas and numbers, the New Testament tokens carry English words
and numbers, so a split can only be guessed from rates and dictionary
prose. With a tagged Greek New Testament in lxx.db beside the
Septuagint, a split is a lemma that carries number A in one text and B
in the other, found completely in one query with its counts, and the
review is of a whole list. The same import gives the pages the Greek
behind the New Testament's quotations, which the Septuagint work needs
anyway. Open sources: STEPBible's TAGNT (CC BY, the family the TVTMS
versification already credits) or the OpenScriptures Byzantine text
with numbers. Decide the text form (Byzantine or critical) and record
it in the corpora table.

**Rows found meanwhile, to check before adding.** Two drafts run
against lxx.db and the atlas on 2026-10-02 (Strong's own
cross-references "used only in certain tenses", "a prolonged form of",
"the same as", paired with opposite rate skews) found the known rows
and three probable splits: archo G757 against archomai G756 ("began":
199 Septuagint uses under one number, 90 New Testament under the
other, with G757 also "rule"); Iakob G2384 against Iakobos G2385 and
Saoul G4549 against Saulos G4569, one name in two spellings, a
judgment call. Hiereus G2409 against archiereus G749 is not a split and
will show on every rate list; worth a note saying so. An "equivalents
draft" command in the feeling-word pattern (TSV with counts and the
lexicon's sentence as the note, keep column, import) is a small
addition if wanted before the import; after it, unnecessary.

**The Septuagint pages (the reasoning, kept; part one done in 0.10.57 above).** What was ready: lxx.db
(Rahlfs, Theodotion's Daniel preferred, local only), the verse map and
root equivalents in the catalogue, the corpora language rule, and
atlas_lift.py --text lxx. What it would give the pages: Revelation and
the Gospels against the Greek Old Testament by shared roots rather than
by English wording; the Greek behind the New Testament's quotations;
and the comparison the 1b note on Revelation points to. What it needs:
a decision on whether the Septuagint is a second translation in
atlas.db (build_atlas.py --translation) or stays a separate database
the pages reach through the catalogue; the 12 percent of its content
words with no Strong's number, keyed by lemma; and Jeremiah 49's
numbering, still to be set by hand.

**A pack that may be sold (note, 2026-10-21).** The Septuagint layer is
CC BY-NC-SA 4.0, so a pack carrying it is non-commercial as a whole
(the head of ATTRIBUTION.md says so). A freely saleable pack would need
the Septuagint layer rebuilt from a public-domain text, such as a
digitization of Swete's edition (The Old Testament in Greek, 1887 to
1894).

## The quotation readings (reviewer's notes, 2026-10-17)

**Where it stands.** Two reports outside the dossier ask which text
the New Testament quoted. quotation_readings.py judged through the
King James English and its verdicts were often wrong (1 Peter 1:16
against Leviticus 19:2, 2 Corinthians 13:1 against Deuteronomy 19:15
called Septuagint readings where the two texts agree).
hebrew_readings.py replaced it with a word map learned from the
23,145 verses the Hebrew and the Septuagint share, and judges every
content word of a quotation: in the Septuagint's verse, a usual
rendering of a word in the Hebrew verse, or both. Its headline on
358 quotations (251 all agree, 71 Septuagint, 16 Hebrew, 20 free)
agrees in shape with Archer and Chirichigno, and its "against the
English method" table shows 45 of the English method's Septuagint
verdicts are now all agree. The famous cases came out unprompted
(Zechariah 12:10 'pierced', Amos 9:12, Psalm 40:6, Deuteronomy 32:43,
Isaiah 40:13, Psalm 2:9). The reviewer's read of 0.10.100's
hebrew_readings.pdf asked for the following.

**(a) A floor on the verdicts.** Many "Hebrew, not the Old Greek" rows
rest on one common word (Proverbs 4:24 'good', Psalm 27:1 'light',
2 Chronicles 15:7 'work', Revelation 21:3 'tent'), and many
Septuagint rows likewise (Romans 12:2 'perfect', 1 Timothy 6:10
'evil', 2 Corinthians 9:6 'sow'). A verdict should need at least two
content words on its side, or one word plus a citation marker; rows
below that go in a weak tier the headline does not count. The
homonym cases the limits page names (Revelation 6:16 'wrath' against
Hosea 10:7's 'twig'; Revelation 5:5 'tribe' against Genesis 49:10's
'sceptre', the same Hebrew word) fall out under this floor.

**(b) The word map read both ways.** The map stores, for each Hebrew
word, the share of its occurrences each Greek word translates, so a
rare rendering of a common Hebrew word falls under the threshold:
Galatians 3:8's ἐνευλογέω is shown Septuagint-only though the
Septuagint uses it for the Hebrew 'bless' in Genesis 12:3, 18:18,
22:18, 26:4 and 28:14; 'Adam' in 1 Corinthians 15:22 and 1 Timothy
2:14 is shown Septuagint-only because 'the man' is usually ἄνθρωπος.
Store the reverse share too (for each Greek word, the share of its
occurrences that render a given Hebrew word) and count a pairing
that passes either direction, or that occurs in two shared verses.

**(c) Leave the judged verse out of the map.** Acts 7:43 against Amos
5:27 shows 'Rephan' in the shared column because the pairing Kiyyun
to Rephan was learned from that one verse, so the Septuagint's own
peculiar rendering counts as rendering the Hebrew. Learn the map
leaving out the verse being judged, or require a pairing to occur in
two verses before it counts. With that, Rephan becomes
Septuagint-only, which is the right verdict.

**(d) Wording against text.** "Septuagint reading" covers two things:
quoting the Septuagint's wording where it fairly renders the Hebrew
(ἐνευλογέω, 2 Corinthians 6:16's ἐμπεριπατέω, Romans 13:9's
ψευδομαρτυρέω) and quoting it where it differs from the Hebrew in
substance (Acts 15:17, Romans 11:34, Romans 10:18, Hebrews 1:6, Acts
13:34, Romans 15:12). Only the second is a finding about texts. Print
the Hebrew gloss beside every Septuagint-only word, as the Hebrew-only
words already have, so a reader can split the two by eye; then try
the split automatically (a Septuagint-only word whose Hebrew
counterpart in the verse has a gloss of the same sense is wording;
one with no counterpart, or a counterpart of another sense, is text)
and give the two their own counts.

**(e) The deuterocanon list.** Three things are mixed. Stock phrases
('for ever and ever, amen' from 4 Maccabees 18:24 nine times, 'heaven
and earth and the sea', 'your father and your mother', 'his wife and
his children', 'the law and the prophets'): apply 4f's common-stock
grade. Runs with a canonical source in a Hebrew-backed book (Matthew
22:37 is Deuteronomy 6:5 before Tobit 13:6; Luke 24:44 is Daniel 9:13
before Baruch 2:2; Romans 11:10 is Psalm 69:23 before Susanna 1:9;
Hebrews 8:10 is Jeremiah 31:33 before Baruch 2:35; Hebrews 11:12 is
Genesis 22:17; Romans 3:20 is Psalm 143:2): show a deuterocanonical
pair only when no Hebrew-backed verse carries the same run.
Versification gaps that are not deuterocanon at all ('1 Kings (Rahlfs
5:14, no English verse mapped)' is 1 Kings 4:34; 'Psalms (Rahlfs
62:1)' is the heading of Psalm 63): map them through TVTMS into the
main tables. The Septuagint additions inside Hebrew books (Proverbs
20:9a, Joshua 9:2b, Daniel 3:25) deserve their own small heading.
And the list restarts its order at Hebrews 8:10 on page 23 with no
heading between; the second list needs a title.

**(f) A scholar-chosen population.** A pair becomes a quotation by
sharing a run of five Greek words with the Septuagint, which is
itself the Septuagint test, so a quotation that renders the Hebrew
freshly cannot get in, and the 16 is a floor. Run the judging step
over the Archer and Chirichigno 312 pairs (or Ellis's list) as a
fixed population and report its verdicts beside the run-based ones;
the difference is the size of the blind spot.

**(g) One verse, two writers.** A table of every Old Testament verse
that two or more New Testament books use with different verdicts
(Deuteronomy 32:43 in Hebrews 1:6 and Revelation 19:2; Isaiah 25:8 in
1 Corinthians 15:54 and Revelation 21:4; Leviticus 26:11 with Ezekiel
37:27 in 2 Corinthians 6:16 and Revelation 21:3; Zechariah 12:10 in
John 19:37, Revelation 1:7 and Matthew 24:30). The same verse was
open to both writers, so this is where the question of choice can be
answered; and a non-Old-Greek reading shared by two or more writers
is probably the church's fixed form of the verse rather than either
writer's choice, which the table would make visible.

**(h) Two notes for the limits page.** Name Matthew 8:17 against
Isaiah 53:4 as the standard example of a Hebrew-following quotation
the map cannot see (Matthew renders the Hebrew with words the
Septuagint never used, so it lands in 'free'). And note that 'the
Almighty' (Revelation 4:8, 19:6, and nine times in the book) is the
Greek Bible's own word for 'Lord of hosts' in the Twelve and for
Shaddai in Job, synagogue diction rather than a Hebrew reading.

**Done 2026-10-17 (hebrew_readings.py, hebrew_greek_map.py,
revelation_readings.py).** (a) The floor: a Septuagint or Hebrew
verdict needs two words on its side, or one and a citation marker in
the verse or the two before it (Acts 15:15 for 15:17); the rest are a
weak tier, listed and not counted (18 of the quotations). (b) and (c)
The map read both ways, with the verses that make each pairing: a
pairing counts when made in two verses, or in one with a clear
majority; a Greek word that renders a Hebrew word 30% of its uses is a
main rendering (Galatians 3:8 and 1 Corinthians 15:22 now all agree,
Rephan now Septuagint-only); where the map has no data, a word glossed
as a Hebrew word of the verse is in both, never a Hebrew reading
(Immanuel). (d) Every differing word shows the Hebrew behind it, and
the Septuagint readings are split into text (47) and wording (14),
wording meaning the Septuagint pairs the two words elsewhere; the
split is approximate where the map is thin (polites for 'neighbour').
(g) "One verse, two writers": 37 Old Testament verses, verdicts above
the floor only. (h) Both notes on the limits page; pantokrator and the
adverbs of place now cannot decide a verdict. Also from the second
Revelation review: Hebrew senses told apart by TAHOT's glosses (Hosea
10:7, Genesis 49:10), Greek word families (biblos and biblion), the
listed verse shown beside the scored one, mixed verdicts possible,
Daniel labelled as Theodotion's. Quotations now: 248 agree, 61
Septuagint, 15 Hebrew, 1 mixed, 14 free, 18 weak. Revelation:
confirmed 2 Septuagint, 4 Hebrew, 1 mixed; one word 6 and 5.
Later the same day, from the reviewer's read of those two reports: a
proper name cannot stand behind a common Greek word, nor a common
Hebrew word behind a Greek name, and a rare Greek word with only a
stray pairing is "unaligned", counted as neither text nor wording
(Hebrews 5:6 and 7:21 taxis, Hebrews 11:5, Matthew 24:21 and Mark
13:19 hoios, Revelation 1:16 distomos); TAHOT's split glosses joined
("re-" and "-lease" is "release", Isaiah 61:1); a Hebrew word glossed
as the New Testament word is its counterpart first. Septuagint
readings among the quotations: 37 text, 15 wording, 9 unaligned. (e)
done in part: a deuterocanonical run is left out when a Hebrew-backed
verse carries it or a linked one holds all its content words (Matthew
22:37, Hebrews 8:10 gone); the language's common stock and phrases
many verses share are one list ("for ever and ever, amen" one row for
12 verses; 333 stock rows, 40 printed); additions and unnumbered
verses inside Hebrew books have their own heading; the list has
strength bands. The list is 61 rows. Still open: mapping the
unnumbered verses through TVTMS into the main tables. In
revelation_readings: Septuagint-only words carry the text, wording or
unaligned tag, and wording-only rows are listed apart, not counted
(Deuteronomy 32:4's alethinos and hosios now fall there: worth a
second look, since the first review called them strong); Daniel rows
say "Theodotion reading"; each Revelation verse counted once at its
strongest tier (21:3 once), with a note that hebrew_readings counts
pairs. Still open here: (f), and TVTMS for the unnumbered verses.
(This paragraph was restored by the reviewer on 2026-10-17 after the
file on disk was found to have lost it; it is the assistant's own
record, copied back word for word.)

**What the counts showed (for the write-ups; corrected 2026-10-17
after the floor).** Revelation is the one book with more Hebrew
readings than Septuagint: 5 to 2 by the strict count, 9 to 8 with the
one-word tier, down from 21 to 13 before the floor. The strong Hebrew
cases (1:7, 3:7, 7:17 and 21:4, 19:2, 21:3, 22:2) are prophetic vision
material; 3:9, listed as Hebrew in the first read, agrees with both
texts at Isaiah 49:23 and was the wrong verse. The Septuagint
readings sit in the hymns (Psalm 2:9 three times; the Song of Moses
in 15:3 to 4, now wording rather than text, which is right, and the
hymn point stands on Psalm 2:9 alone). The by-book trend of the first
read (the Twelve, Daniel and Jeremiah to the Hebrew) dissolved under
the floor; only Zechariah (1 to 4) and Ezekiel (0 to 3) still lean to
the Hebrew, and the write-up says so. Written up in
reports/Analysis/EARLY_VERSIONS_PLAIN.md and
reports/Analysis/REVELATION_IN_WORD_ATLAS.md.

## Runs and scatters in Revelation (reviewer's notes, 2026-10-17)

**The distinction.** Revelation uses its sources two ways. A run keeps
a stretch of the source, several words together in the source's
order (2:23 is Jeremiah 17:10 nearly word for word; 10:9 to 10 carries
Ezekiel 3:1 to 3 in order; 1:14 has eight words of Daniel 7:9). A
scatter drops two or three words of a source into a sentence of
John's ("the key of David", "the second death", "every eye shall see
him"). The natural reading is that a run is written with the source
open and a scatter from memory, but memory holds long runs of songs
and a man with a scroll can take one word, so the report should name
what the text does (run, scatter, block) and leave "copied" and
"remembered" to the reader. A third kind is kept apart from both:
phrases shared with many verses at once ("a great voice", "heaven
and earth and the sea"), the common stock the deuterocanon list
already folds.

**(a) Run length.** The Revelation report counts shared words as a
bag. Beside that count give the longest run of them standing in the
same order in both texts, with the one-word gaps 4e already bridges.
A longest run of four or more content words is a run; three or more
shared words with no run over two is a scatter. Apply the
common-stock fold first so stock phrases are not scatters.

**(b) Order.** For each source book, list the Revelation verses that
use it in Revelation's order with the source chapter beside each;
count how many consecutive uses rise with the source (reading
through) and how many jump (recalling). Vanhoye's Ezekiel sequence
(Ezekiel 1 in Revelation 4, 2 to 3 in 10, 9 in 7, 26 to 27 in 18, 38
to 39 in 19 to 20, 40 to 48 in 21 to 22) and Jeremiah 50 to 51 in
Revelation 18 are the expected in-order sources; Daniel 7 (chapters
1, 13, 20) and Zechariah 4 (1, 5, 11) the expected out-of-order
anchors.

**(c) Clustering.** A chapter of Revelation that uses one chapter of
a source three or more times is a block; a block of runs in order is
the strongest sign the source was open. The six Ezekiel blocks should
come out of (a) to (c) without being told where they are; if they do,
the test is calibrated.

**(d) The hypothesis to test: visions against voices.** A first sort
of the current report's 231 agreeing pairs by chapter and shared-word
count puts every pair of five or more words in a set-piece vision
(chapters 1, 4, 5, 10, 13, 20: Daniel 7, Ezekiel 1 and 3 and 10,
Isaiah 6, Zechariah 3 and 4) and finds no run at all in the letters,
the hymns of 7 and 19, or the new Jerusalem of 21 (twenty-one pairs,
thirteen of them single Isaiah 60 to 65 phrases). The one exception
is the song of 15:3 to 4 (five runs, nine words of Psalm 86), a hymn
made of hymns. So: when the book shows, it reads a prophet in a
block; when heaven speaks or sings, it uses scattered phrases. The
run-length test should confirm or break this; a chapter table
(chapter, pairs, runs, scatters, leading source, mode: letter, vision,
hymn, speech) is the output wanted.

**(e) Cross-check with 7d.** The one seam the function words find in
Revelation is the letters (1 to 3) against the visions (thou, I, ye
high; Delta 0.78 against the rest, the three vision parts within the
halves yardstick of each other). That is the same line, speaking
against seeing, drawn by another measure; the chapter table in (d)
could carry 7d's Delta per part so the two sit together.

**(f) Beyond Revelation.** The same three measures apply to any book
that uses another without citing it: Matthew's and Luke's use of Mark
(blocks in order), Chronicles' use of Samuel and Kings, Jude in
2 Peter, and the Gospel of John's use of the Psalms. Once calibrated
on Revelation and Ezekiel, run them on the Synoptic pairs, where the
answer is known, as a second calibration.

## Ransom and rest: two strips and a passage for the Abraham paper (2026-10-17)

**What.** reports/Analysis/ABRAM_ABRAHAM_ATLAS_QUERIES.md lists the
pages the paper "Abram and Abraham" wants. Its thread (Sarah taken
and returned under a covering, the ark taken and returned with its
offering, the ransom silver and the sockets, the cave and the
threshing floor bought after being offered, the barren women visited,
rest in the house of the husband and the house of rest for the ark,
the freewill and whole offering, Moriah) is a word list as much as a
reading, and ransom_rest_lists.py in the project folder holds it in
atlas_feelings.py's WORD_LISTS form: two lists, "ransom" (37 roots:
silver, kaphar and its nouns, padah and ga'al, restitution, trespass,
plague, barren, covering) and "rest" (33 roots: nuach and its nouns,
visited, married with Baal the god excluded, the freewill and burnt
offering, whole and perfect, covenant, circumcision, inheritance,
Shaddai, Moriah, ark, foundation), and one named passage, "Ransom and
rest", of 43 ranges, the stations of the thread from Genesis 12 to
Revelation 21. `python3 ransom_rest_lists.py` adds them to metadata.db
beside the four lists there; `--remove` takes them out. Tested on a
copy of metadata.db 2026-10-17 (add, read back, remove).

**(a) Run the strips.** atlas_heat.py --families on Genesis, Exodus,
Numbers, Ruth, 1 and 2 Samuel, 1 Chronicles, Isaiah, Jeremiah, Hosea
and Revelation, with the two new strips beside the content strips.
The test: "ransom" should run hot at Genesis 12 and 20, Exodus 30 and
38, Leviticus 5, Numbers 3 and 18, 1 Samuel 5 to 6, 2 Samuel 24,
Jeremiah 32 and Hosea 3; "rest" at Genesis 17, 21 to 23, Exodus 25
and 35 to 36, Numbers 10, Deuteronomy 12, Ruth, 1 Samuel 1 to 2, 2
Samuel 6 to 7, 1 Kings 8, 1 Chronicles 21 to 29, Psalm 132, Isaiah 54
and 62. Windows the strips light that are not on that list are the
paper's discoveries (expected: Leviticus 25, Numbers 35, Psalm 49,
Isaiah 43:3, Job 33:24, Zechariah 11, Hosea 13:14, Mark 10:45, Acts
1:18 to 19). Report both the hits and the misses.

**(b) The Passage page.** Open "Ransom and rest" as a Passage page:
its signature words against the rest of the testament are the check
on the lists (a root the page finds key that the lists lack belongs
in them; a list root the page does not find is a weak link), and its
echo table and "who reads whom" give the paper its cross-references.

**(c) The stations table.** The events of the thread (offered, then
bought; struck while held; returned with a payment; rest) are not
countable and belong in a hand-made table in the paper: one row per
station with who held the holy thing, what struck the holder, what
was paid and to whom, what was covered, where rest came, and the
strip words present in that chapter. The last column can be filled
from the Passage page's chapter tables.

**(d) Two cautions on the lists.** H3724 kofer is also 'pitch',
'camphire' and 'village' (five stray uses); H6485 paqad is also
'number', 'appoint' and 'punish' (one root, so kept, but a hot window
in Numbers 1 is the census, not a visitation); H5081 nadib is also
'prince'. If a strip lights for those senses, split the root out and
note it. The Greek side is thin by design (the New Testament has few
of these events); read the Greek strips as confirmation, not as a
test.

**Done 2026-10-18: (a) and (b), and the last column of (c).** Written
up in reports/Analysis/RANSOM_AND_REST_STRIPS.md, with the strip
charts reports/heat_<book>_ransom_rest.svg for Genesis, Exodus,
Leviticus, Numbers, Ruth, 1 and 2 Samuel and 1 Chronicles, and the
Passage page reports/passage_ransom_and_rest.txt. atlas_heat.py has a
new `--lists` option (`--families --lists ransom,rest`, or `all`):
before it, only the four lists named in LIST_NAMES were drawn, so the
two new lists would have been stored and never seen. Results: ransom
9 hits, 1 near, 3 misses of 13 predicted chapters (misses Genesis 20,
2 Samuel 24, Hosea 3: David's and Hosea's buying is qanah and karah,
in neither list); rest 16 hits, 3 near, 10 misses of 29 (Ruth, Hannah,
Genesis 23 and the registers of 1 Chronicles 24 to 27 miss; Ruth 3 to
4 is instead the fifth-hottest ransom window, through the kinsman);
8 of the 9 expected discoveries light (Acts 1 misses: Acts says
"reward", and Matthew 26 to 27, Judas's silver, is the second-hottest
ransom window). Second senses light the strips more than the cautions
said: nega' as leprosy (Leviticus 13 to 14), paqad as census (Numbers
1 to 4 and 26, and Exodus 30 and 38 inside the stations), ba'al as an
ox's owner (Exodus 21 to 22), Shaddai as Job's diction, arown as
Joseph's coffin, agorazo as ordinary buying. The Passage page finds
the stations carried by silver, shekels, bought (qanah, miqnah), the
kinsman's redeem, the trespass offering and the threshing floor, and
the kaphar family weak there: the ransom words and the ransom stories
meet in a few places, not throughout. Proposed list changes (qanah,
miqnah, karah and shekels into ransom; nega' split; a census gloss
rule for paqad) are in the write-up, not applied. Seen on the page:
it labels H727 "coffin", the rarest spelling, though the passage
spells it "ark" 63 times.

**Done later 2026-10-18: the queries document's new entries.** Its
section 7 addition ('touch' and 'sprinkle'), section 8 (Genesis 15
against Genesis 17) and section 9 (the Levites; the camp and the
chariot) were run and written up in
reports/Analysis/ABRAM_ABRAHAM_SECTIONS_8_9.md. ransom_rest_lists.py
now also stores the named passages "Genesis 15" and "Genesis 17", and
adds Numbers 8:5-22 to "Ransom and rest" (44 ranges). With 'touch' in
the ransom list, Genesis 12 lights (z 2.59) and the ransom strip has
10 hits of 13; RANSOM_AND_REST_STRIPS.md was regenerated. Section 8
comes out as the paper expects: Genesis 15 is read with the exodus
(Exodus 12 to 14, 226 rabbinic co-citations; the Mekhilta six times)
and by the New Testament's faith verses (James 2:23, Galatians 3:6,
Romans 4:3), Genesis 17 with the rite and the heart (Leviticus 12:3,
Joshua 5, Jeremiah 9, Deuteronomy 10:16; Pirkei de-Rabbi Eliezer 29
with Leviticus 16 or 23); the New Testament reads Genesis 17 for the
covenant formula more than for circumcision. Section 9's camp and
chariot claim is not in the shared phrasing (Numbers meets Ezekiel 40
to 48, not 1 and 10), except Numbers 7:89 against Ezekiel 2:2 and 10:5,
the voice from the mercy seat; Revelation 7 against Numbers 1 is. The
word, Passage and Compare pages the sections name are in reports/.

**Done later still, 2026-10-18: the strips' proposals applied, and
what changed.** In ransom_rest_lists.py the buying words qanah H7069,
miqnah H4736, karah H3739 and shekel H8255 joined "ransom" (43 roots);
Numbers 31:48-54 (the captains' ransom) and Deuteronomy 10:1-9 (Levi's
inheritance with the second tables) joined the passage (46 ranges).
In atlas_pos.py a new CHAPTER_RULES keeps nega' H5061 from counting in
a chapter that speaks of leprosy (tsara'at H6883: Leviticus 13 and 14,
Deuteronomy 24), since TAHOT glosses it "plague" in both senses; and
GLOSS_RULES now keeps paqad H6485 from counting when glossed
"enrolled" or "mustered" (the census), and karah H3739 when glossed
"gave a feast". In atlas_pages.py the Passage page takes a root's
commonest spelling in the passage itself, not in its first book, and
its words-behind table counts the passage's own spellings: H727 reads
"ark" (68), not "coffin". The strips were rerun with `--lists
ransom,rest` over the same 22 books as before. What changed: ransom
11 hits of 13 (was 10; 2 Samuel 24 now lights, z 3.50, on "buy" 4;
Jeremiah 32 rises from 2.75 to 9.21), misses Genesis 20 and Hosea 3
(karah is one verse); rest unchanged at 16 hits, with 1 Chronicles 27
moving from miss to near (4 near, 9 misses); of the expected
discoveries Zechariah 11 now lights (z 2.09) and Job 33 drops just
under the line (1.86). Windows gone: the leprosy windows of Leviticus
12 to 14 and the census windows of Numbers 1, 3, 4 and 26. New:
Leviticus 16 (atonement), Genesis 17 (servants bought with money),
Jeremiah 12 and Job 41 (buying). Still not applied: discounting
Shaddai in Job, and goren and terumah for "rest". test_atlas.py 46 of
46. RANSOM_AND_REST_STRIPS.md regenerated.

**From the reviewer's read of the regenerated strips (2026-10-18).**
Two gloss rules added in atlas_pos.py: kofer H3724 does not count when
glossed "pitch", "henna" or "village" (1 Samuel 6:18 had shown as
"ransom" in the stations table), and mul H4135 does not count when
glossed "fended off", "withers" or "cut off" (Psalm 118:10-12, a rest
window at z 5.4, now gone; Psalm 90:6; Psalm 58:7). The hit and miss
counts are unchanged; the write-up now gives windows as well as
chapters, since a window across a chapter line is credited to both:
ransom 11 hits in 10 windows, rest 16 hits in 12 windows. Left to the
paper: Numbers 16:46-48 (Aaron between the dead and the living) and
Genesis 44 (Judah in Benjamin's place) as stations, if the Levite
section takes them as ransoms in person; discounting Shaddai in Job;
goren and terumah for "rest". test_atlas.py 46 of 46.

**Two stations added (2026-10-18).** Numbers 16:41-50 (Aaron between
the dead and the living, the plague stayed) and Genesis 42:25-44:34
(Joseph's silver in the sacks, Judah offering himself for Benjamin)
joined "Ransom and rest" as ransoms in person (48 ranges; 796 verses,
22,436 words, 54 chapters). Their rows in the stations table: Genesis
42:25-44:34 'silver' 19, the most of any station; Numbers 16:41-50
'plague' 5, 'atonement' 2. The Passage page now ranks 'sacks' H572
fourth among its signature words. The strips are unchanged (they do
not read the passage).

**The write-up can be rebuilt (2026-10-18).**
`python3 Eval_data/ransom_rest_report.py` runs the two strips over the
22 books, scores them against the predicted chapters and expected
discoveries, writes the Passage page, counts the strip words of every
station, and rewrites reports/Analysis/RANSOM_AND_REST_STRIPS.md, with a
"Since the last run" section saying which results and windows moved
(each run is kept in Eval_data/results/ransom_rest_spots.json, the one
before in ransom_rest_spots_previous.json). `--svg` also draws the
eight strip charts; `--skip-run` rewrites the write-up from the last
run. The reading notes are hand-written in Eval_data/ransom_rest_notes.md
and go into the write-up word for word under "Reading notes"; every
table is counted afresh. Run `python3 ransom_rest_lists.py` first after
any change to the lists or stations.

**goren and terumah added (2026-10-18).** goren H1637, the threshing
floor, joined "rest" (34 roots), and terumah H8641, the heave offering,
joined "ransom" (44 roots: the half-shekel is a terumah in Exodus
30:13-15, and so is the captains' gold in Numbers 31:52; TAHOT glosses
it "contribution"). Shaddai stays as it is, with a line in the reading
notes that its 31 uses in Job are to be discounted and Jacob's in
Genesis 43:14 counts; the notes also have the three station formulas
of the Passage page ("she is my sister", "the lad", "an offering").
What the two roots moved, from ransom_rest_report.py's "Since the last
run": rest 17 hits in 13 windows (was 16 in 12), with Ruth 3 now a hit
on the threshing floor (z 2.98, Ruth 2:20-3:10); new rest windows at 2
Samuel 24:15-25 (z 3.4) and Hosea 8:7-9:3 (z 2.2); ransom unchanged at
11 hits in 10 windows, but terumah raises Exodus 30 from z 8.8 to 10.4
and Exodus 35 from 2.5 to 4.3. Six weak windows (z 2.0 to 2.1) fell under
the line as the ordinary rate rose: Exodus 12:18-28 and 31:7-16, Job
19, Psalms 44, 73 and 129 to 130.

## Structure trial: morphology, cola, inclusio and chiasm (2026-10-19)

**What.** A trial on Joel and Amos, before anything touches atlas.db.
Reports: reports/Analysis/STRUCTURE_TRIAL_JOEL_AMOS.md (first test),
reports/Analysis/STRUCTURE_TRIAL_V2.md (second test) and
reports/Analysis/STRUCTURE_TRIAL_FINAL.md (third test; the finished
note, revised after the reviewer's reading). **Trial closed
2026-10-19.** The reviewer's reading:
- Psalm 8 is found in substance and fails only on the rotation null's
  floor (1/18). Inclusio needs an instrument of its own.
- Babel was mis-chosen as an easy case, since its structure is partly
  sound-play. Its useful finding is that the Strong's families must
  not pool a root with far more frequent children.
- The flood passed the book-level window null in the third test
  (0.043, both bounds) and came close in the second (0.055 and 0.066),
  centre at 8:2. The rotation null is unsuited to framed passages.
- Amos 5 stays open: three of de Waard's pairs are in the words, the
  fourth is a pair of form.

**(a) Morphology columns (done; in the build since 2026-10-19).**
atlas_morph.py (which replaces the trial script
Eval_data/morph_accents_import.py) spells out the morphology codes
already in tokens.morph into seven columns of lxx.db beside pos: stem
(Hebrew and Aramaic binyan), voice (Greek), tense (Hebrew form or
Greek tense), mood, person, gender, number. TAHOT and GNT only; the
Septuagint is left alone. build_tahot.py and build_gnt.py run it at
the end of their run, after atlas_pos.py; `python3 atlas_morph.py`
runs it alone, `--check` counts without writing.

**(b) Accents and half-verses (done; in the build).** build_tahot.py
strips the cantillation marks; the TAHOT source files keep them.
atlas_morph.py reads data/tahot again and fills a new table verse_cola: for
every verse the word with the atnach, the ole of the ole we-yored in
Job, Psalms and Proverbs, and split_word, the last word of the first
half-verse (ole, else atnach, else the tipcha or revia mugrash of a
short verse). The poetry flag comes from a layout table in the script
(POETRY_LAYOUT), not from the accents; it covers the poetic books and
Joel and Amos and should be checked against a printed BHS. Open: 153
Psalm rows and 46 Job rows have no divider found (mostly titles; the
dechi of the three books is not yet read).

**(b2) Check the poetry flag against a printed BHS (to do; now on the standing list at the top).**
POETRY_LAYOUT in atlas_morph.py marks Psalms, Proverbs, Song and
Lamentations as poetry throughout, Job without 1:1-2:13, 32:1-5 and
42:7-17, Joel without 1:1 and 3:4-8, and Amos without 1:1, 7:1-17 and
8:1-2. Each range is from memory of the usual BHS layout; check them
page by page, and add the other prophets the same way when they are
wanted.

**(b3) Root families (done; in the build).** atlas_morph.py also fills
root_families in lxx.db: every Strong's number with the number its
"from H..." links in atlas.db's lexicon lead to (read only), so that
tsedaqah H6666 and tsaddiq H6662 are both tsadaq H6663. 14,059
numbers, 4,984 linked, 9,092 families. Names keep their own number.
These are Strong's etymologies (YHWH is filed under hayah). This is
the derivational-families item below, done for the Hebrew and Greek
texts of lxx.db; the echo matcher does not use it yet.
**(c) Eval_data/structure_experiment.py (written).** Three parts for a
named book or passage: verbs by chapter (imperatives, cohortative and
jussive, first person, second singular against plural); the two cola
of each poetic verse (shared lexeme, part-of-speech likeness, against a
baseline of halves from different verses); inclusio and chiasm,
scored against 1000 verse shuffles. `--tests` runs the frames part on
the published cases.

**(d) Result: the published structures are not found.** Amos 5:1-17
(de Waard): 2 of 4 pairs, centre 5:5-6 not 5:8, p 0.91. Genesis
6:10-9:19 (Wenham): 3 of 14 pairs (the outer frame: the sons, the
flood to destroy all flesh, the covenant), centre 8:11 not 8:1, p
0.60. As asked, the trial stopped there: Joel and Amos as whole books
have not been run. Two causes: the inner pairs are bound by root and
form, not by one Strong's number; and the verse shuffle favours the
shuffled orders, because real texts repeat words in neighbouring
verses (mean pair weight 4.4 near against 1.1 far in Amos 5).

**(e) Second test (done 2026-10-19): still not found.** The reviewer's
changes, fixed before the run, are now the default (`--chiasm v2`;
`--chiasm v1` keeps the first test):
- half-verse units;
- root families;
- participle and imperative openings as a form weight;
- no pairs closer than three units;
- a symmetry score around each candidate centre, with a one-unit tolerance;
- a rotation null and a same-book window null.

Results:
- Amos 5:1-17: 3 of 4 pairs (lament, seek and live, and justice by
  tsedaqah/tsaddiq), centre between 5:9b and 5:10a, rotation p 0.32,
  windows p 0.50.
- Genesis 6-9: centre at 8:2, next to Wenham's 8:1, rotation p 0.026,
  windows p 0.055, 4 of 14 pairs.
- Genesis 6:10-9:19: p 0.16 and 0.066.

The trial stopped again; Joel and Amos as whole books have not been
run. Report: reports/Analysis/STRUCTURE_TRIAL_V2.md; tables:
reports/Analysis/structure_tests_v2.md.

**(f) Decided after the second run (the reviewer's answers).** Three causes found in the second run:
- The three-unit minimum, counted in half-verses, excludes Amos
  5:8a / 5:9a, the participle pair the form weight was meant to catch.
  Count the gap in verses, or waive it for form pairs.
- Without the first test's theme rule, "land", "ark", "water" and
  "Noah" carry most of the Genesis mirror pairs. Set a testament-wide
  ceiling on a family's frequency, or a passage rule applied the same
  way to every null window.
- The one-unit tolerance is too tight for the flood's uneven
  paragraphs.

The answers were a gap of two units, the theme rule applied inside
every stretch alike, and a tolerance of 1 under 50 units and 2 above.

**(g) Third and final test (done 2026-10-19): none of the five found.**
`--chiasm v3`, now the default (v2 and v1 keep the earlier tests).

Rules, fixed before the run:
- minimum gap 2 units;
- theme families (more than a third of a stretch's units) set aside
  in the passage and in each null window alike;
- tolerance 1 under 50 units, 2 from there on;
- the report says whether the same centre wins without the form
  weight.

Easy cases added: Genesis 11:1-9 (centre 11:5) and Psalm 8 (refrain
at 8:1 and 8:9).

Results:
- Babel: centre 11:6, 0 of 4 pairs, rotation p 1.00, windows p 0.64.
- Psalm 8: the refrain found as the outer pair and the centre inside
  it. The centre beats all 17 rotations, but 1/18 = 0.056 is the
  lowest p an 18-unit rotation null can give. Windows p 0.12.
- Amos 5:1-17: 3 of 4 pairs, rotation p 0.35, windows p 0.61.
- Genesis 6-9 and 6:10-9:19: centre 8:2a, windows p 0.043, rotation
  p 0.14 and 0.27.

Since Babel and Psalm 8 are not found, the Amos result is not a result
about Amos: the method needs rethinking, not tuning.

The causes, from the finished note:
- the rarity floor drops kol "all";
- the Strong's families pool banah "build" with ben "son" and bayit
  "house" (family idf 1.44), so "build" drops out of Babel;
- a rotation null cannot reach 0.05 under 20 units;
- neighbouring centres score within a point or two;
- the theme rule sets nothing aside at half-verse scale.

Form never decided a centre in any of the five. The verb counts and
the half-verse measure were run on Joel and Amos whole
(reports/Analysis/structure_joel_amos.md): the two halves of a poetic
verse share a word 33% (Joel) and 30% (Amos) of the time, against 13%
and 12% for halves paired at random.

**(h) If the chiasm work is taken up again (idea, not scheduled).**
- Separate instruments for inclusio and chiasm: the inclusio test
  scores the frame alone against the frames of other windows, not the
  whole mirror.
- Inclusio found without a hypothesis (0.10.111). The constellation
  search (atlas_sets.py) flags a set whose every stretch lies in the
  first or last 15% of a book: Revelation's beginning, John, word and end
  gather in chapter 1, 20 to 21 and 22, the frame this trial looked for
  with chiasm scoring and could not find. Deuteronomy's frame (1 to 4 and
  29 to 34) and Isaiah's (1 and 65 to 66) are flagged the same way. Read
  those before taking the chiasm work up again: the frame alone may be
  what was worth finding.
- The same-book window null without the rotation null, which cannot
  reach 0.05 under 20 units and builds symmetry out of a frame by
  pairing its two ends across the seam.
- Frequency-aware root families: a family does not pool a root with
  children far more frequent than itself (a frequency cap on pooling,
  or pooling only when both members are below the rarity floor). That
  keeps tsedaqah with tsaddiq and keeps banah "build" out of the
  family of ben "son".
- A vocabulary that keeps "all" (kol) and "build".
- A centre scored by its distance from the published one instead of
  in or out.

**(i) The verb table and the half-verse table on every book page
(done 2026-10-19).** atlas_grammar.py adds two sections to the book
page, and so to every dossier, after section 7 and 7x:
- **7v, verbs by chapter:** imperatives, cohortative or jussive
  (Hebrew), first person, and second person singular against plural
  with the singular share. Old and New Testaments.
- **7p, the two halves of the poetic verses:** by chapter, the share
  that repeat a word across the dividing accent and the part-of-speech
  likeness, with a baseline row of halves from different verses (all
  pairings, or a fixed sample of 40,000 in a long book). Old Testament
  books with a poetry layout only; the others print "Not measured".

Both read the grammar layer of lxx.db and print "Not measured" without
it. On Joel and Amos they give the same figures as the experiment
script. Rerun the dossiers to bring them in.

## Reviewer's open items from the dossier and links reviews (2026-10-17)

**A chapter-against-chapter page across books.** The Ezekiel 7 with
Matthew 24 comparison (the field and the city, 7:15 to 16 against
24:16 to 18 and Luke 21:21) had to be done by hand from two book
pages and the Compare page, because no page sets one chapter of one
book against one chapter of another with the echo, Greek, listed,
cited and translations columns together. The 4e miss there was
πεδίον against ἀγρός and πέρας against τέλος, which a derivational or
sense fold would catch.

**Lower floors for 'cited' and 'listed' on small books.** The Twelve
and the short letters get few or no witnesses at the present floors;
a floor that scales with the book, as 1b's does, would give them
rows.

**Derivational families in the echo matcher.** Compound and simple
forms of one root (ἐνευλογέω and εὐλογέω, ἐμπεριπατέω and περιπατέω,
βίβλος and βιβλίον) do not match; a fold by root, or a stem table
beside the equivalents table, would raise the Greek-confirmed count
and remove a class of false 'departs'.

**Normalise 'leans to' by book size.** In validate_links and
cross_links the lean goes to the long books (Psalms, Isaiah) more
than their share warrants; divide the companion count by the
partner's window count before naming the lean, and keep the raw
count beside it.

**A New Testament baseline for Revelation in cross_links.** The
cross-testament validation measures Revelation's crossing share
(49%) against the Old Testament only; a within-New-Testament
baseline would say whether Revelation's companions are unusual among
the New Testament books or only unusual against the Old.

## One file for the Reader (2026-10-20)

**What.** The Reader should need one file and nothing else from the
atlas: the pages, the heat strips, the named passages and the King
James text, all in the `.wadb`, described inside itself. Three steps:
the atlas side (done 0.10.101), the Reader's heat page (next), and a
test of the built Reader on Windows from the stick (after that).

**Step 1, the atlas side (done 0.10.101).**
- **The heat tables.** atlas_heat.py writes three tables to
  reports/results.db on every run (schema in atlas_report.HEAT_SCHEMA):
  - `heat_strips`: strip; testament; kind (measure, feeling, feeling
    family, word list, names, context or voice); one sentence saying
    what it measures; and for a word list its roots with their plain
    words, copied from metadata.db's word_lists at run time.
  - `heat_windows`: book, scale, norm, window size, strip, the window's
    place, its first and last verse, and its z.
  - `heat_spots`: book, strip, the verse range, the peak (as a number
    and as printed), the peak's verse, and the words that lit it with
    their counts, exactly as the text report prints them (both read
    one method, HeatReport.spot_words). Kept at the run's threshold
    ('spot') and at three quarters of it ('near', z 1.5), with hot and
    cool marked.
  - Scale, norm and window size are in the keys beside book and strip,
    since one strip has different figures in each of run_heat.py's
    reports. A run replaces its own rows (its book, its strips, its
    scale, norm and window) and leaves the rest. The text reports are
    unchanged (four compared byte for byte).
- **run_heat.py --all fills them** for every book and every strip. The
  runs with the families take `--lists all` (ransom and rest included),
  and a fifth report, `heat_<book>_contexts`, draws every context and
  voice (`--contexts both --all-contexts`). The run of 2026-10-20:
  98 strips by testament, 2,980,678 window rows, 37,644 spot rows,
  every book for every strip of its testament; about 20 minutes on
  this machine.
- **Eval_data/ransom_rest_report.py reads the rows.** Its hit, near and
  miss tables and its tables of windows nobody named come from
  heat_spots (z, bible, 10-verse windows), not from parsing fresh
  atlas_heat.py runs. `--run` writes the rows for its books first;
  `--recount` keeps the old way, to check against. Checked against the
  run of 2026-10-18: the 217 hot and 285 near windows are identical,
  item for item, and the write-up's tables are the same line for line
  (only the date and the two sentences saying where the tables come
  from differ).
- **schema_notes** (table, column, what it holds in plain words, its
  units): 109 lines covering the three heat tables, the tables the
  Reader already reads (runs, pages, sections, cells, refs, footers),
  the pack's tables and itself. Written whenever a program opens the
  file (atlas_report.ensure_results_schema). The run table asked for
  is the existing `runs` (version, the build line with its date, when
  the run began), so none was added.
- **The pack carries the rest.** atlas_pack.py packs a copy of
  results.db with `passages` and `passage_ranges` (metadata.db) and
  `kjv_books`, `kjv_verses` and `kjv_tags` (the King James text with
  its Strong's tags, from atlas_source.db) added to the copy only, and
  nothing else: no SVG or other file. It refuses a results.db without
  schema_notes. `--allow-old-schema` packs one anyway, only to give the
  Reader an old file to test against; its manifest says so.
- **Two guards in test_atlas.py:** every strip in heat_strips has rows
  in heat_windows for every book of its testament (skipped when there
  are no heat rows yet), and atlas_pack.py refuses a results.db without
  schema_notes and packs only results.db and the manifest.
- **Two packs for the Reader step**, in word_atlas_reader/datasets:
  - `word_atlas_0.10.101_2026-10-20.wadb`: this run, 146.5 MB, from a
    484 MB file.
  - `word_atlas_0.10.87_2026-10-10_old_schema.wadb`: the 0.10.87
    results file packed with --allow-old-schema, 114.5 MB, no heat
    tables.
  - Both copied in parts (the copy limit is 30 MB a file); join them
    with cat. The 0.10.87 pack itself stays beside them.
- **The dossier sections** asked for here (the verb table and the
  half-verse table) were already on every book page as 7v and 7p
  (atlas_grammar.py, 2026-10-19). They sit after section 7 and 7x,
  since 7d is on the division and section pages, not the book page.
- **The poetry flag against a printed BHS: not done.** There is no
  printed BHS here and no open digital source of its layout: the
  Leningrad Codex lays out only a few songs, and the BHS line breaks
  are editorial. It stays on the standing list for a check by hand,
  page by page.

**Step 2, the Reader's heat page (done, Reader 0.3.12, 2026-10-20).**
A Heat tab in the Reader (reader_heat.py), before Tools.
- **The strips.** A painted strip chart draws a book's strips from
  heat_windows, in the main program's colours, with chapter numbers
  along the top. Point at a cell for its verses and z; point at a
  strip's name for heat_strips' sentence and, for a word list, its
  words. The tab chooses by book (choosing a book's page brings it
  up), by view (z against the language, percentile against the book,
  G2 against the language or the book's kind) and by kind of strip.
- **The spots.** Clicking a strip lists its spots from heat_spots, at
  the report's line or the near line, with the words that lit them;
  clicking a spot outlines it on the strip.
- **The text.** A cell, a spot, a named passage (`passages`) or a
  typed reference (Genesis 23:7-16, Ruth 3, John 1:1) shows its King
  James verses from the kjv tables, with Strong's numbers on request.
- **Old files.** The old-schema pack and the 0.10.69 sample open as
  before. The tab says the file was made before 0.10.101 and which
  file to open; the old-schema pack still reads its passages and text.
- **Around the tab.** Dataset details lists the new tables; the Claude
  panel is told about them and about schema_notes; atlas_report.py and
  atlas_pack.py copied over (the Reader's atlas_pages.py is an unused
  leftover from 0.10.69).
- **Checked.** Three new tests, 20 of 20 passing. Driven offscreen
  against the 0.10.101 pack: 66 books, Genesis 47 strips at 1,524
  windows, the ransom spots of Genesis, the Ruth rest spot. The first
  opening unpacks the 484 MB file in about 15 seconds; later openings
  are under a second.

**Step 2, the Reader's heat page (done, Reader 0.3.12).**

**Step 3, the Windows test (done 2026-10-20).** The built Reader
installed from the stick on Windows 11 with the 0.10.101 pack: no
problems, the strips drawn correctly, no slowness.

**Step 4, updates and the install report (done 0.10.102, Reader
0.3.13).**
- **Updates from GitHub.** reader_update.py and an "Updates from
  GitHub" group on the Reader's Tools tab. Check for a newer Reader
  reads VERSION from word_atlas_reader.py on the main branch; a newer
  one replaces this copy's program files (a backup of the old ones in
  the Reader's backups folder; datasets, settings and key untouched)
  or goes into another folder. The download tries the codeload zip,
  then github.com's archive zip, then the files one by one from
  raw.githubusercontent.com. Check for a newer dataset reads the
  releases of the repository and takes the newest .wadb asset, with a
  box to remove the older datasets. A built copy cannot replace
  itself and says so. The repository can be changed in settings.json
  (update_repo).
- **Publishing a dataset.** A release on andyinva/word-atlas-reader
  with the .wadb attached (tag such as dataset-2026-10-20). The
  steps are in reader_update.py and the Reader's README.
- **The install report.** usb_install.py writes install_report.txt
  and installed_files.json (size and sha256 of every file copied),
  checking the computer, the program files, the datasets, PyQt6
  (loads; a window opens on Linux), the starters and the shortcuts,
  with a "What to do" under each problem. `--check` checks again
  without the drive; the Reader's Check the install button shows it.
  An update from GitHub records its files there, so the report does
  not take an update for damage.
- **The built copy and the drive.** atlas_usb.source_of_build(): a
  built Reader finds its source two folders up; the build's datasets
  folder is pruned from the drive.
- **Checked.** 25 of 25 Reader tests, the Word Atlas drive guard.
  The live GitHub download could not be tried from the workspace the
  code was written in (its network refuses those addresses); the
  version check against GitHub worked there. First real test: Check
  for a newer Reader on the user's computer after 0.3.13 is pushed.
- **Next (idea).** Updates for Word Atlas itself the same way, and a
  checksum for each released dataset in the release notes.

**Step 5, the sources table (done 0.10.103, Reader 0.3.14).**
- **The table.** `sources` in results.db (atlas_report.SOURCES_SCHEMA):
  position, name, supplies, license, credit, adapted. Filled from the
  Markdown table under "## The sources table" at the end of
  ATTRIBUTION.md (atlas_report.read_attribution) whenever the results
  file is opened for writing, and described in schema_notes (seven
  lines). Nine rows: the King James, Strong's, the older English
  translations, TAHOT, TAGNT, TVTMS, the Septuagint, OpenBible,
  Sefaria. "adapted" begins yes or no and says what was made, or why
  not; a malformed row raises an error naming the line.
- **The pack.** atlas_pack.py reads ATTRIBUTION.md again into the
  packed copy, counts the rows in the manifest, and refuses to pack
  with no sources to carry.
- **The footers.** atlas_listed.CREDIT and CITED_CREDIT end "the counts
  are Word Atlas's adaptation of it, under CC BY". They print on the
  next dossier run; the 0.10.101 run's rows keep the old wording until
  the pages are written again.
- **ATTRIBUTION.md.** The Septuagint confirmed: lxx.db records "LXX
  Rahlfs 1935 (Eliran Wong, CC BY-NC-SA 4.0; CCAT data)" in its
  settings table, and build_lxx.py says the same. There is no corpora
  table in lxx.db: the corpora table is metadata.db's, and its
  greek-lxx row names the edition (Rahlfs 1935) but not the license.
  Strong's numbers and the strongs3 dictionary (MIT), which the file
  did not list, added. The USB drive's README.txt points to it.
- **The Reader.** The About box shows the open dataset's sources in a
  table (or says the dataset was packed before 0.10.103); the credits
  page adds "As this dataset records them"; Dataset details counts the
  table; the Claude panel is told to give a source's credit line with
  an answer resting on it. Its OpenBible and Sefaria credits name CC BY
  and the adaptation.
- **Checked.** One new guard (sources read, written, packed, refused
  without; footers' wording), 50 of 50; one new Reader test, 26 of 26.
- **Open (idea).** metadata.db's greek-lxx corpora row could carry the
  license as the TAGNT and TAHOT rows do.

**Step 6, one run per pack (done 0.10.104).** The 0.10.103 pack came to
257 MB because results.db held two full dossier runs (run 1 of 0.10.101
and run 2 of 0.10.103) and the pack carried both, though the Reader
opens on the newest. `--latest-only` is now the default: the packed copy
keeps only the newest run's pages, sections, cells, refs and footers,
drops the others' rows and is compacted (results.db itself keeps every
run, for `atlas_results.py diff`); a pack never carries more than one
run unless `--all-runs` is given, and the manifest lists the runs left
out. The heat windows are left as they are: about 40 MB of the pack,
acceptable on the stick (the size note below says what to do if not).
One guard. Packing the newest run and saying what was left out was
kept over refusing a file with two runs: a second run cannot reach the
pack by accident with this default, so a routine pack need not fail.
- **results.db itself.** 811 MB after the 0.10.103 rerun: two full
  dossier runs, and each canon-wide rerun adds another of the same
  size. `atlas_results.py prune` keeps the newest N runs (two by
  default, the pair `diff` compares), deletes the rest with their
  pages, sections, cells, refs and footers, and vacuums so the file
  shrinks; it lists what goes and asks first (`--yes` skips the
  question). The heat rows and sources belong to no run and stay. The
  canon-wide rerun prints the suggestion when a third run is present.
  The deletion is atlas_report.delete_runs, which the one-run pack uses
  too. One guard.
- **The repack (2026-10-21).** The 0.10.103 run packed alone:
  477.9 MB of database into a 128.1 MB `word_atlas_0.10.103_2026-10-20.wadb`
  (2,191 pages, 2,980,678 heat windows, 9 sources), against 811.6 MB
  into 256.8 MB with both runs: half the size, and below the 146.5 MB of
  the 0.10.101 pack, since the one-run copy is compacted after the
  older run is taken out. The two-run file was deleted. The first step
  of "One file for the Reader" is closed.

**Size (note).** heat_windows is most of the new weight: about 190 MB
of the 484 MB file, compressing to about 40 MB of the pack. If the
stick or the Reader finds it heavy, keep only the views the Reader
draws, or store the windows once per book and view with the scores
beside them.

## The Reader catches up with 0.10.119 (plan, 2026-12-30)

Where it stands. The Reader is at 0.3.26 (last commit 27 Oct 2026,
matching GitHub). Its newest dataset is 0.10.117 (canon run 7, 27 Oct);
none of December's work has reached it. Since then: the constellations
in results.db were rewritten under run 7 with the overlap correction
(35,831 sets, was 56,371), so run 7's pages and its sets now come from
two different versions; the word map is in Word Atlas but not in
results.db (the dossier keeps its map page out: to_results=False); and
the Reader's copies of atlas_report.py, atlas_pages.py and atlas_usb.py
are older than Word Atlas's (atlas_pack.py and atlas_results.py are the
same). Its help still says keyness is "at least 10.8". An untracked
exports/ folder (hebrew_echoes.py and .tsv) sits in its folder.

Three stages, each ending in something Andrew can open.

*A. A 0.10.119 dataset, with the map pages in it (Word Atlas only).*
1. The map page's kind. The results writer takes a page's kind from the
   first word of its title, and the map page's title is "Word map
   [Ruth], level 3 and up", so it would be filed as a Word page. Give
   the writer the kind "Map" for a page named map_... (or a kind on the
   Report), and let the dossier write it (to_results=True). Level 3,
   as in the dossier: Isaiah's page has 1,054 rows in 4 sections and
   takes 1.4 s, so the 39 pages add a few MB and under a minute.
2. The canon run, under 0.10.119 (run 8): atlas_query.py dossier all
   --results. It writes the constellations too. Time it; then
   atlas_results.py prune (keeps the newest two runs).
3. What moved: atlas_results.py diff 7 8. Expected: the sets and the
   new Map pages, no book page changed. Anything else is looked at
   before packing.
4. The pack: atlas_pack.py, which makes word_atlas_0.10.119_<date>.wadb.
   Open it in the Reader as it is: the Map pages should appear in the
   page list after the known kinds (it lists any kind it does not
   know), and the Constellations tab shows the new sets.

*Stage A done (30 Dec 2026).* A Report may name its own kind
(atlas_report.Report.kind; the writer falls back on the title's first
word), and atlas_map.book_page names "Map"; the dossier now writes the
map page to results.db. Ruth's map page, tried in a scratch file, has
4 sections and 562 verse links. Canon run 8 under 0.10.119: 33 minutes
11 seconds, 66 dossiers, 35,831 sets. diff 7 8: 0 cells changed; the
only new sections are the 156 tables of the 39 map pages; 5 rows in
one run only are echo rows whose words are listed in another order
(bowls, covers, dishes, spoons against covers, bowls ...; glean,
vineyard, stranger), the same figures: a tie in the order of a
"cited" row's words, not a change. Pack:
reports/word_atlas_0.10.119_2026-12-30.wadb, 152.2 MB (2,230 pages, run
8 only). Opened with the Reader's own reader_data: 39 Map pages, and
Revelation's beginning, John and end first among its sets against the
book. results.db holds runs 6, 7 and 8 (1,231 MB); prune is Andrew's
call. Not yet looked at in the Reader's window.

*B. Reader 0.3.27 (the Reader's repository).*
5. Decide exports/: commit it as a Reader tool, or move it to Word
   Atlas (Eval_data/), where the other results questions live.
6. The shared modules from Word Atlas 0.10.119: atlas_report.py with
   atlas_report_head.py (it now imports it), so a page saved from the
   Reader carries the standard head; atlas_pages.py (the head prints
   the version it reads there, now 0.10.74); atlas_usb.py (the drive
   carries documentation/). Check what each brings in before copying.
7. "Map" in the Reader's list of kinds, after Testament; the
   Constellations help: keyness worked on the windows' overlap, at
   least 10.8 over a testament and 3.84 in a book.
8. test_reader.py on the new dataset; README's datasets list; version
   0.3.27. Andrew commits, and puts the dataset on a GitHub release so
   the Reader's start-up notice offers it.

*Stage B done (30 Dec 2026), Reader 0.3.27, not committed.* Andrew
opened the 0.10.119 pack in the Reader 0.3.26 window: the Map pages and
the constellations show as they should. Then: atlas_report.py with
atlas_report_head.py, atlas_pages.py and atlas_usb.py copied from Word
Atlas 0.10.119 (atlas_results, atlas_pack, atlas_listed and the other
USB files were already the same); Map in KINDS after Testament; the
Constellations help gives keyness on the overlap, 10.8 over a
testament and 3.84 in a book; a testament's count line says "against
itself", as its norm box does; a newer dataset is named on a label of
its own at the right of the status bar (it stays until one at least as
new is opened), where before the next status message covered it.
README: 0.10.119 in the examples, Map in the page kinds, the
keyness floors, atlas_report_head.py in the files, dataset-0.10.119 in
the list published, and a 0.3.27 entry. test_reader.py 35 of 35 (a new
test for Map's place and the label). The 0.10.119 pack opened in the
window, offscreen: groups Book, Chapter, Section, Word, Testament, Map
(39), Compare. exports/ (hebrew_echoes.py and .tsv, 14 Dec) moved to the trash at
Andrew's word. Left: the commit and the GitHub release.

*C. Later: the map as the Reader's own.* A map page at another level,
for a verse, a word or a pair, and the pictures (book bands, the 39 by
39 grid) need the map's own tables in the pack (word_map.db is 51 MB;
runs, intersections, meetings, echoes, echo links and levels), and a
Word map tab in the Reader. Not before A and B are in use.

## 1.0

**A test script (done 0.10.63).** test_atlas.py: smoke test of every
page kind on a few books, determinism under two hash seeds, guards for
the mistakes the reviews found (names test, build_gnt verse filing,
equivalents lemma keys, pronouns), and version and em-dash
housekeeping; run before every commit, exit 1 on a failure. To add
to it as mistakes are found: a guard is a dozen lines, and the point
is that each mistake is caught once by a person and ever after by the
program. Not yet in it: a comparison of a dossier against a kept
copy (the reviewer's diff as a test), which wants the reporting
module's canon-wide run to be quick enough.

**The repository (done 2026-10-03).** andyinva/word-atlas is public,
with everything through 0.10.37 pushed. The catalogue goes as
metadata_backup.sql; lxx.db, atlas.db, bibles.db, atlas_source.db and
strongs.csv never go, and the README says what a visitor must supply.

## Themes (0.10.109, 2026-10-24)

The theme layer is in: `atlas_themes.py`, `themes/land_inheritance.json`,
the Theme page with its strip, the Workbench's Themes menu, and the
themes kept with a labelled build. What is left:

**The Reader side (done, Reader 0.3.20).** The theme tables go into
`results.db` with every canon run and into every `.wadb`; the Reader's
Themes tab draws the strip from the stored colours and figures only.

**A search by Strong's root for more theme verses (idea).** The
companion terms have a home (`theme_term`, keyed by Strong's number and
root) but nothing searches them yet. For land and inheritance:
H3423 (yarash, possess or inherit), H5159 (nachalah, inheritance),
H5157 (nachal, to inherit), H776 (erets, land), G2816 (kleronomeo),
G2817 (kleronomia), G2819 (kleros). A later step would list the verses
holding these roots that the theme does not yet hold, as candidates to
add by hand, never added on their own. It would also find the verses a
translation-mixed list misses: 149 of the 221 kept verses do not hold
both "land" and an "inherit" word in the King James wording, since the
list was gathered across translations.

**A strip by verse (idea).** The strip is per chapter now; a strip of
one cell per verse inside a book (the heat strips' scale) would show
where in Deuteronomy 4 the theme sits. Wait until a theme asks for it.

**Absence as a finding (idea).** A chapter with none of the theme is
drawn plain, since with the cushion its lift is only a little under 1.
A large theme could make a long empty chapter worth marking blue; decide
when there is a second theme to compare.

**Conflicting roles (waiting).** Two themes may give one verse
different roles, or two lists one verse twice under two numberings (as
Zec 2:12 and 2:16 were). Within one file the first entry is kept and the
second reported; across themes each theme keeps its own roles, which is
as it should be. Revisit if a theme ever needs to borrow another's.

## Constellations: sets of words that travel together (2026-10-26)

**What (done in 0.10.110; see Done below).** A new module, `atlas_sets.py`, finds sets of two to
five roots that occur together in the same window of ten verses far
more often than their separate rates predict, over each testament and
within each book, by the standard frequent itemset search (Apriori):
a set is kept when it clears a support floor and a lift floor, and a
set of size n is tried only when every subset of size n minus 1 was
kept, which is where the search stops. Sets whose roots all stand
inside one formula in most of their windows are marked `phrase` and
listed apart, so the result is the constellations that are not
phrases (covenant, keep, commandments, statutes across a chapter), not
the formula table again. Keyness (G2 of observed against expected) is
the sort order. Three tables through `atlas_report`'s schema so they
pack: `word_sets`, `word_set_members`, `word_set_windows`; the windows
keep the one-click rule. The full request, with the settings and the
order of work, is `reports/Analysis/CONSTELLATIONS_REQUEST.md`.

**Where it came from.** Andrew's proposal of walking the priority
list of `import_priority.py` from the top and gathering the
associations of the first word, then the first two, then the first
three, until the associations lose value. The reviewer's rough trial
at the verse scale (0.10.103 dataset, 300 Hebrew roots, support 15,
lift 3) found 979 pairs, 92 triples and 7 fours in a few minutes, the
fours being the regnal formula of Kings and the census of Numbers:
the method works, the diminishing value is visible in the falling
counts, and at the verse scale it rediscovers phrases, which is why
the window scale and the phrase filter are in the request.

**After the tables are read (idea).** A strip per set on the heat chart,
and a Constellations page in the main program, once the Reader's tab
(0.3.22, which also carries the word association view through its root
box) has been used for a while. The reviewer will write the manual's
section on constellations once the tab exists.

**Done (0.10.110, 2026-10-26).** `atlas_sets.py` with its settings at
the head, the Apriori search on bit masks of the units, the phrase rule
and the three tables (`word_sets`, `word_set_members`,
`word_set_windows`, with their schema_notes). `python3 atlas_sets.py
Old`, `Genesis`, `--scale verse|chapter`, `--places N`, `--all`; the
canon run (`dossier all --results`) calls `--all` under its own run, and
the pack carries the tables with that run. The verse scale reproduces
the reviewer's trial (300 roots, support 15, lift 3: 954 pairs, 174
triples, 28 fours against the trial's 979, 92 and 7, with Lord GOD,
tabernacle and congregation, written and book, silver and gold, and the
regnal four marked phrases). Two changes from the request, both
reported: the phrase rule joins overlapping formulas into one formula
run, since no formula is longer than five units and the regnal four
could otherwise never be a phrase; and a floor on separate places
(MIN_PLACES: 6 over a testament, 3 in a book), since overlapping windows
let one passage carry any set (with the request's floors alone Leviticus
kept 3,479 pairs, 7,547 triples, 11,362 fours and 14,199 fives). With the
floor, at the window scale: Genesis 665, 132, 18, 2; Leviticus 331, 81,
4, 0; Deuteronomy 520, 117, 26, 6; Isaiah 1,019, 61, 0; Romans 42, 1;
Revelation 60, 10, 2. `--all` writes 37,982 sets (13,340 of them the Old
Testament's) in about 30 seconds, some 20 MB. Tests in test_atlas.py:
Esther's 127 provinces, the regnal formula a phrase, the tables written
and replaced and deleted with their run.

**The reviewer's four decisions, done in 0.10.111 (2026-10-26).**
(1) The places floor stays at 6 over a testament and 3 in a book. (2)
Nominated roots: every root of the stored word lists (metadata.db
word_lists: ransom, rest, character, mercy and truth, fruit, flesh) and
of the themes' companion terms is admitted whatever its frequency, and
the report names them (56 Hebrew roots came in so, among them redeem
H6299, ransom H3724 and redemption H6306). The named passages hold verse
ranges and no roots, so the Ransom and rest passage's study enters
through its two word lists; the feeling words (865 roots) are left out.
(3) A book is measured against its testament as well as against itself,
with a norm column (book or testament) and the report printing both.
Against the testament the book takes the testament's own sets and keeps
those it holds at least three times as often as the testament does
(expected = the book's units times the set's testament rate): the
product of the testament's single-root shares was tried first and every
combination of a book's own words cleared it (Deuteronomy kept 43,849
triples before it was stopped). Deuteronomy now shows statutes,
commandments and keep (lift 7.0 in 6 places) and keep with statutes,
heart with commandments, possess with destroyed. (4) A third kind,
frame: not a phrase, and the roots in one same order within 12 content
words in more than half the units. The span is counted in content words,
not all words, because "the rest of the acts of ... are they not written
in the book" runs 15 to 25 words; so counted, rest and written are a
frame in 43 of their 44 verses. Added beside them: closed sets (no
larger kept set with the same support), printed with the smaller sets
folded under them and counted apart; span (chapters from first stretch
to last); and the inclusio flag. `--all` writes 56,371 sets in about a
minute, some 30 MB; the six-book report with both norms is
reports/sets_six_books_two_norms_closed.txt.

**Done (0.10.112 and Reader 0.3.22, 2026-10-26): step two.** The
reviewer accepted the six changes of 0.10.111. A frame now needs three
roots or more; a pair that keeps its order stays a constellation, its
in-order share shown. Frames over the canon fell from 4,147 to 737
against the book (430 closed) and to 798 against the testament (537
closed); in the six books, against the book and against the testament:
Genesis 22 and 3, Leviticus 13 and 97, Deuteronomy 20 and 13, Isaiah 5
and 2, Romans 0 and 0, Revelation 0 and 1. Under a book's testament
counts the report prints a home line when the book holds more than half
of its testament's closed sets of a size (in the six books: Revelation,
64% of the New Testament's closed sets of 3); Leviticus holds about a
third of the Old Testament's closed sets of 4 and 5, so it gets no line,
and no floor was added. word_sets gained in_order, folds and parent so
the Reader lists a set's folded sets and its in-order share without
working anything out; tables of an earlier version are made afresh.
atlas_pack.py leaves the place for a cap (SET_CAP_MB = 40: above it the
closed sets only, 300 per book, norm and size) and records the sets in
the manifest; not built, since the tables are some 31 MB before
compression. The Reader's Constellations tab (reader_constellations.py):
scope, norm, kind, size, closed only and a root box (a word or a Strong's
number: every set it belongs to); the grid, sortable, cut at 500 rows;
the chosen set's strip along the book, its places with their King James
text, and the sets folded under it; save as text and copy; help notes
for every control and column; the Claude panel told of the three tables,
with three starter questions. The Reader's sample was remade with the
constellations of the New Testament, Ezra, 1 Kings and Revelation and the
King James text they need (3.9 MB); the tests that ask how an old file
looks open the sample stripped to its pages.

**Open after 0.10.111 (waiting, for Andrew and the reviewer).**
(1) Leviticus against its testament keeps sets of every size (true, and
to stay so: the reviewer asked for a home line, not a floor) (599, 1,293,
1,382, 703): the Old Testament's own cultic sets are nearly all at home
in Leviticus, so the counts do not fall there; the closed counts (498,
931, 973, 703) barely help. A higher concentration floor for the larger
sizes, or listing only the closed sets of five, are the choices. (2)
Frames are many in the books: done in 0.10.112 (three roots or more). (3) The
inclusio rule (every stretch in the first or last 15%, one at each end)
flags 30 sets in Deuteronomy and 21 in Isaiah, most of them right; read
them before the rule is trusted for the structure trial.

## Renderings: the English translations aligned and compared (2026-10-26)

**What (done in 0.10.113, below).** A layer, `atlas_renderings.py`, that aligns each public
domain translation in `atlas_source.db` with the King James verse by
verse (the word map code of `hebrew_readings.py`, made a shared
function) and through the King James tags gives every translation an
approximate Strong's tagging; from it, a `renderings` table of how
each translator rendered each root and how often, which is the
companion of the translation workbench's priority list; and from the
same alignment a disagreement measure per verse (mean Jaccard
distance on content tokens across the translations present, with the
share of translations lacking the verse as a second measure), drawn
as two heat strips, `disagreement` and `missing`, in the standard heat
run, and a `disagreement_verses` table whose top is the list of
cruxes. Counts and alignments only, never text; the six copyrighted
translations never take part. The full request, with the settings,
the first tests (the name of God, kaphar and hilasterion, almah at
Isaiah 7:14, the known cruxes) and the order of work, is
`reports/Analysis/RENDERINGS_REQUEST.md`.

**Where it came from.** Andrew's question whether `bibles.db` could be
mined for relations among its translations. Four were proposed: the
family tree of the translations by shared wording, the disagreement
map, the renderings per root, and the drift of words by translation
date. The second and third are in the request because the map falls
out of the alignment; the tree and the drift wait (idea) until the
alignment has been read.

**After the tables are read (idea).** A Renderings tab in the Reader
(a root typed, its spread across the translations in date order); the
family tree with each translation's departures from its parent; word
rates by date.

**Done (0.10.113, 2026-10-26).** The word map of the quotation
readings is now `atlas_align.py` (WordMap, and TwoWayMap for the three
rules: both ways at a share of 0.05, two verses, no name behind a
common word); `Eval_data/hebrew_greek_map.py` uses it and prints the
same as before. `atlas_renderings.py align` aligned the 32 public
domain translations with the King James in 38 minutes: 33 rows with the
King James itself (97%, its own tags). The King James's words are keyed
word and root together ("lord|H136", "lord|H3068"), so "Lord GOD" goes
to "Lord Jehovah" word by word. Tagged shares, in date order: Wycliffe
41%, Tyndale 52% (both), Coverdale 47%, Geneva 1560 59%, Bishops' 54%,
Geneva 1599 59%, Douay-Rheims 62% (both), Haweis 64%, Brenton 59%,
Anderson 66%, Emphatic Diaglott 64%, Noyes 64%, Smith 67%, Revised 74%, Darby
71%, Young 67%, American Standard 74%, Rotherham 63%, Weymouth 44%,
Twentieth Century 44%, JPS 77%, ACV 71%, WEB 69%, Catholic Public
Domain 55%, the three NHEB 68 to 69%, OEB 45% (both), Berean Standard
57%. The main nineteenth and twentieth century translations sit in the
expected 60 to 80%; Middle English and the free modern renderings fall
below it, which is what the share is printed for. Trusted pairings run
from 3,731 (Twentieth Century NT) to 11,667 (Revised); roots kept per
translation from 655 to 2,532; the renderings table holds 160,110 rows
and renderings_summary 62,356. `strips` measures 31,102 verses in about 40 seconds and writes 267
spots at z 2.

Two changes to the request, both for the reviewer to confirm. (1)
Compared on spellings, every top crux was a verse where Wycliffe or
Coverdale spells otherwise; the words are now compared through the
alignment (a word paired with a tagged King James word counts as the
root), and even so Wycliffe stands far from everyone on every verse. So
the cruxes are sorted by **excess**: each pair's distance less that
pair's mean distance over the Bible, a pair of which one has the verse
and the other lacks it counted as sharing nothing. mean_distance is
kept as asked; excess and the outlier (the translation furthest beyond
its usual distance from the rest) are two added columns. (2) A root too
rare for the table (hilasterion, almah) is counted afresh from the
learned pairings kept in renderings_cache.db, with a word paired under
another root accepted when its own key never met the two-verse rule.

The first tests (reports/renderings_*.txt). H3068: LORD in most;
Jehovah in Darby, Young, the American Standard, Smith, the ACV, the NHEB
Jehovah edition and three quarters of Noyes; Yahweh in Rotherham and
the WEB; the JPS text in atlas_source.db reads HaShem, not LORD or the
Eternal. H3722: atonement in nearly all; pray in the Douay and the
Catholic Public Domain, expiate in Smith, propitiatory-covering in
Rotherham; reconcile in Tyndale and Coverdale. G2434: propitiation
through the American Standard, atoning in Weymouth, the WEB and after;
G2435: propitiation or atoning at Romans 3:25, while the mercy seat of
Hebrews 9:5 pairs in none (two words, "mercy seat", against the King
James's one). Isaiah 7:14: virgin in every translation but Noyes
(damsel) and the JPS (young woman), shown as the words unpaired in the
verse. The cruxes: the verses the critical text leaves out come high
(Luke 17:36 sixth of 31,102, Acts 15:34 45th, Acts 24:7, Acts 28:29,
Mark 15:28 within the top 200, Matthew 17:21, Mark 9:44, Mark 11:26,
Luke 23:17 within the top 520, Acts 8:37 at 1,637), with the American
Standard the outlier on most and the Revised on Luke 17:36 and Acts
8:37; Psalm 22:16 (2,356, the JPS the outlier) and John 7:53 (2,584)
are in the top tenth; 1 John 5:7 is at 4,259. Missed: Isaiah 7:14
(15,092: one word of twelve differs, which a Jaccard distance barely
feels; the verse report is the instrument there), Romans 16:24 (10,982:
the verse is short and the translations having it agree), and Mark
16:9-20 and John 7:53-8:11 as passages (median ranks about 10,000 and
12,000): every translation here prints them, the Revised and American
Standard in brackets, and brackets and notes are not words. The top of
the list is otherwise the obscure Hebrew of Job, the finery of Isaiah
3, Proverbs and Hosea 5:2, where translators truly part.

Fixed on the way. (a) atlas_translations.align_texts sampled the head
of each book when choosing a tradition's numbering, so a seam late in a
book was missed (Job 40:25 is the King James's 41:1 in the JPS and the
Geneva); it now tries the maps only on the verses they renumber, spread
over the book. Every Vulgate, Septuagint and Hebrew numbered
translation came closer to the King James: the JPS from 0.849 to 0.899
mean closeness and 22,999 to 23,022 verses, Brenton 0.612 to 0.671,
the Challoner Douay 0.709 to 0.745. The translations column built by
atlas_translations.py gains from it at its next build. (b) A verse
whose words are all stop words ("For he that is not against us is for
us", Mark 9:40) counted as missing; it is present.

**Waiting (for the reviewer).** (1) Accept excess as the crux order, or
ask for another normalisation. (2) Whether a missing verse should weigh
more than the pairs that have it agree (Romans 16:24, Matthew 18:11
rank low because the translations keeping them agree on them). (3)
Hebrews 9:5: let the cache pair two words with one ("mercy seat" with
"mercyseat"). (4) The numbering edges still seen in the missing list
(Daniel 4:1-3, Job 40:1-5, Exodus 40:14 and others in a fifth of the
Old Testament translations) are verses joined or dropped by a
tradition's map; read them against the texts. (5) The pack copies results.db
whole, so it now carries the four tables and the two strips: about 27
MB more before compression, most of it the renderings table (160,110
rows). Keep them, or leave renderings out until the Reader has its
tab. (6) metadata.db dates GN2 to 1560 while
atlas_source.db titles it "Geneva Bible (1599)", and GEN to 1599: one
of the two Geneva rows needs its title or its date put right.

**Done (0.10.114 and Reader 0.3.23, 2026-10-26): step two.** The
reviewer confirmed the two changes of 0.10.113 (the cruxes sorted by
excess; a rare root counted from the saved pairings). Four refinements:

(1) Proper names are set aside from the distance on the alignment's
rule, with a word used once and capitalised; `disagreement_verses.names`
counts the King James's names in the verse (18,798 verses have one,
God and the LORD among them, since they are capitalised). A verse left
with fewer than three King James words once its names are gone, and
lacking in no translation, gets no excess (MIN_CRUX_WORDS; 1,278
verses): without that floor Genesis 26:35 ("a grief of mind unto Isaac
and to Rebekah") and Isaiah 45:15 headed the list on two words each.
Genesis's top ten lost 10:14 and 15:19 (now unranked; they were 613th
and 234th), and Job, Proverbs and Isaiah 3 stay at the top.

(2) Merged against lacking: a verse a translation lacks is merged when
more than half of the King James verse's content words stand in that
translation's verse before or after it, and more there than in the
King James's own neighbour. 137 verses, 200 translation-verses, most
in Wycliffe (60), the Challoner Douay (25), the 1599 Geneva (24) and
the Catholic Public Domain (20); `merged` and `merged_with` record them,
the missing strip and report count only the lacking, and
reports/renderings_merged.txt (sent to Andrew) lists them by book with
whether a TVTMS map names the verse. Daniel 4:1 is merged into 3:30 in
the Geneva; Psalm 13:6 into 13:5 in the JPS and Brenton. Still lacking,
and not division: Daniel 4:1-3 in the JPS (atlas_source.db's JPS has no
Hebrew 3:31-33: an import loss), Song of Solomon 1:1 in the Latin
family (the Vulgate has no title verse), and the Old Testament verses
whose neighbour shares too few words to pass the half.

(3) Two-word units: the King James's absorbed words are joined to the
word beside them that carries the same number ("mercy seat", "burnt
offering", "right hand", "thus saith") and aligned whole; a translation
word that goes to the unit takes the word beside it when the unit
renders to it with a share of 0.05 or more. 4,323 renderings rows are
two words. Before and after (reports/renderings_units_before_after.txt):
H5930 in the WEB went from offering 46%, burnt 39% to burnt offering
54%; H5439 round about 64 to 75% where it was split as about and round;
H3225 right hand 75 to 86% in place of right alone; the Geneva's
burnt offring 40%. Hebrews 9:5 pairs G2435 with mercy seat in every
translation that prints it (Coverdale's mercyseate, the Bishops' mercie
seate, the American Standard's mercy-seat, the WEB's mercy seat), a
word or two adjacent words that spell the King James word counting as
its rendering in the live count.

(4) Variety by word: renderings_summary.renderings_folded counts the
renderings with endings and spellings folded (the atlas's spelling table
and stemmer, a short table of irregular past forms, the early final e),
and the translation report leads with it: the Geneva now opens with
H6213 (32 words, 50 as printed), H3318, H559, H6965, where it opened
with dwell's 28 spellings.

Part 2: the JPS in atlas_source.db reads HaShem (5,523 verses), G-d and
L-rd: a later edition of the 1917 translation prepared for Orthodox
use, publisher not named. The two Genevas both carry the Tomson New
Testament ("The booke of the generation", Matthew 1:1), so neither is
the 1560 text; the database labels GN2 1599 and GEN 1587 and cannot say
more, so both print "edition unverified". metadata.db's
translation_families gains an edition column (`atlas_renderings.py
editions`; GN2's year 1560 is now 1599 and GEN's 1599 is 1587), and
ATTRIBUTION.md says the same. Part 3: renderings_cruxes.txt is headed
as the map of the hard Hebrew and Greek and ends with the table by book
(Job 7.5 times its share of the top 500, Proverbs 3.3, 2 Corinthians
3.2, Lamentations 2.3, Hosea 2.2, Psalms 2.0, Isaiah 1.9; books expected
to hold fewer than two listed apart). Part 4: the Reader's strip notes
and the Claude panel's guide, with two starter questions.

**Waiting (for the reviewer), step two.** (1) God, the LORD and the
Saviour are names by the capital rule, so they leave the distance;
keep that, or exempt the divine names. (2) Romans 16:24 now ranks low
(19,842): with its names gone the translations keeping it agree on
"grace" and "amen", and that agreement outweighs those lacking it.
Weighting a lacking verse more is still the open question (4 of
0.10.113). (3) The JPS's missing Daniel 3:31-33 is a gap in the
source; a fresh import of that text would mend it. (4) Isaiah 7:14 and
Mark 16:9-20 are missed as before (one word; brackets).

**Done (0.10.115, 2026-10-27): four notes from the reviewer's reading.**
(1) The divine names stay in the disagreement distance:
DIVINE_EXEMPT keeps LORD, GOD, JEHOVAH and JAH (atlas_text's
DIVINE_CAPITALS), God, Lord and Saviour, and the other spellings the
translations print (Yahweh, YHWH, HaShem, G-d, L-rd, Savior) out of the
name ban for the distance only; the alignment's ban is unchanged, so
LORD still pairs with Jehovah. The top of the crux list barely moves.
(2) Lost in import: a verse a translation's numbering tradition has
(the TVTMS map its book was numbered by names it) and its source
lacks is marked lost, not lacking (`lost`, `lost_in`; `python3
atlas_renderings.py lost`, reports/renderings_lost.txt). The check finds
139 verses, 188 translation-verses: the JPS 105 (Daniel 4:1-3 as the
reviewer said, and Joel 3, 1 Kings 5:5-18, 1 Chronicles 6:1-15,
Nehemiah 4:1-6 and the last verse of most psalms with a title),
Wycliffe 22, the 1599 Geneva 18, the two Catholic texts 16 each,
Brenton 11. The cause is in the source: atlas_source.db (and Bible
Search Lite's bibles.db before it) stores verse texts against the King
James's verse table, so a verse numbered past the King James's count in
its chapter (the Hebrew's Joel 4, Psalm 12:9) had nowhere to go. They
can be restored only from the original files. (3) Brenton is described
in the catalogue (translation_families.note) as a translation of the
Septuagint, and the reports print "1851, from the Greek" in place of its
year; the Diaglott is Wilson's interlinear, and the text held is its
word-for-word English in the Greek's order (John 1:14 "And the Word
flesh became"), not the running translation, which the catalogue now
says. (4) Commits stay with Andrew; the next canon run under 0.10.115.

## The original word beside the number (2026-10-27)

**Done (0.10.115 and Reader 0.3.24, 2026-10-27).** `atlas_translit.py`
builds `lexicon_forms` (metadata.db and results.db; the pack refreshes
it): 14,285 numbers, the word from TAHOT (8,521), the Greek New
Testament (5,417), the Septuagint (86) or Strong's dictionary (261),
with a plain transliteration and a long-marked one, by the SBL general
purpose rules named in the module (Hebrew 7,637, Aramaic 1,045, Greek
5,603). The test words come out as asked but for two, both because the
tagged text's form is preferred: H922 is בֹּהוּ bohu (its dagesh is the
dictionary form's; Genesis 1:2's own pointing, read word by word, gives
"tohu vavohu"), and H3725 is TAHOT's plural כִּפֻּרִים kippurim (the
lexicon's כִּפֻּר would give kippur). Printed beside every number by
`atlas_pages.Atlas.form` and `number` (the word column of every table,
the titles, the gloss lines, the lexicon tables with the transliteration
beside the word, the Theme page's companion terms), the heat reports'
hammered words and spots, the set reports, and the renderings reports,
in the order word, number, script, transliteration;
`atlas_translit.SHOW_ORIGINAL` turns it off. Tables now pad by shown
width, the points not counted. The Reader: View > Show Hebrew and Greek
(on by default) shows or hides them in every page cell, title, note and
footer, the spots, the theme terms and the constellations grid, and puts
them into an older dataset's pages when the dataset has the table; its
search and the constellations' word box find a number by its
transliteration (khesed finds H2617, berit H1285).

**Done (0.10.117 and Reader 0.3.25, 2026-10-27): the form the text has.**
Beside a number the pages now print the word as the text has it, its
prefixes removed, when that differs from the dictionary form: H922 is
בֹהוּ vohu, not בֹּהוּ bohu (its three words, Genesis 1:2, Jeremiah 4:23
and Isaiah 34:11, all follow a vowel, so the Bible holds no bohu).
`lexicon_forms` gains `translit_text` and `script_text` (what is printed)
and `attested_share` (the share of the number's words that form holds)
and keeps `script` and `translit`, the dictionary form; the pages,
reports, grids, brief and pack print the first two, the Reader's cell
tooltip reads "H922 בֹהוּ vohu (dictionary בֹּהוּ bohu)", and its search
finds the number by either form. The rule is
`atlas_translit.attested_forms` and `choose_attested`: each Hebrew and
Aramaic number's words are counted in TAHOT (the root element, so the
attached prefixes are already off), each transliterated with the dagesh
the text gives it; the dictionary form is kept when it occurs at least
once and holds a fifth of the contest, otherwise the commonest form is
shown, a tie going to the dictionary form. The reviewer's decisions of
2026-10-27, all built: (1) **Constructs** (bet, pene, bene) and words
whose suffix the tagging marks count as the dictionary form, so bayit,
berit, kohen and ben stay and panim (H6440, 2 percent of its 2,127
words) is what prints, not pene. (2) **A floor:** a form that would hold
under a tenth of the word's words does not replace the dictionary form
(amarim and amarot stay emer and imra); twelve numbers are kept so.
(3) **Nouns, adjectives and names only:** a verb, a particle and a
pronoun keep the dictionary form (H3722 prints kipper); the verse brief
prints the verse's own form beside each word. (4) **The script follows
the spelling:** the Hebrew letters beside vohu are the commonest spelling
of its words, without the dagesh (the article's leftover dagesh on a
first letter that is no begadkefat is taken off, so מַיִם and not מַּיִם),
the dictionary pointing on the hover. (5) **Lemma corrections:** a table
`lemma_corrections` in the catalogue (metadata.db, kept by hand, in
metadata_backup.sql), read before the lexicon form is made, with H1419
gadol as its first row (TAHOT's lemma field reads גַּל on 512 of its 526
words); ATTRIBUTION.md says the correction is Word Atlas's; more go in
the same table, and the list can be sent to STEPBible. The candidates
are the dictionary form, its dagesh variants and, for a noun, its plurals
and duals, and a number whose commonest form is another shape of vowels
keeps its dictionary form (H996 bayin). 8,511 numbers counted, 508 print
a form other than the dictionary's; the first-written rule would have
changed 1,441 more. The divine name, Adonai, Greek and a number the text
lacks are unchanged. Found on the way: TAHOT marks a qamets chatuf in its
dictionary forms but never in its words, so a number whose dictionary
form carries the mark has its words read with the qatan rule on
(khokhma, korban); Aramaic morphology opens with A and a capital part of
speech (AVqp3ms), told from a Hebrew adjective (Aampa), and the language
column had called 363 Hebrew adjectives and numerals Aramaic since
0.10.115 (Hebrew now 8,000, Aramaic 682).

**Waiting (0.10.117).** (1) The floor is waived for a form standing in
twenty words or more (`ATTESTED_FLOOR_WORDS`), because panim holds 2
percent of H6440 but 51 words and the reviewer's two decisions (panim
stays; under a tenth keeps the dictionary form) meet there; the reviewer
to confirm the twenty. (2) More lemma corrections may turn up (any
number whose dictionary form is not its commonest shape: the report's
"another shape of vowels" cases are the place to look). (3) The pages
carry the form only after the next canon run, which also refreshes
book_ruth.txt and the other saved pages; until then the Reader puts it in
from lexicon_forms once a pack carries it.

**Waiting.** (1) H922 and H3725: keep the rule (the tagged form), or let
the lexicon's singular win where TAHOT's lemma is a plural. (H922 is now
settled: vohu.) (2) A
two-letter consonant under a dagesh forte is written once (hashamayim,
not hashshamayim): DOUBLE_DIGRAPHS turns doubling on if wanted. (3) The
pronunciation guide in the manual, which the reviewer will write.
(4) The pages carry the originals only after the next canon run; until
then the Reader puts them in from lexicon_forms once a pack carries it.

## The verse brief (2026-10-27)

**Done (0.10.116, 2026-10-27).** `atlas_brief.py verse REF` and `root
NUMBER`, as text (`--text`, the default) or one JSON object (`--json`,
its shape described in schema_notes under "brief", version 1), with
`--workbench PATH` (the workbench's project.db, read only: the root's
rank in word_priority, its glossary renderings, the newest draft of each
verse) and `--results PATH`. Blocks 1 to 9 as asked: the verse and its
place on the disagreement strip; for each original word its form in the
verse (from TAHOT or the Greek New Testament, transliterated by
atlas_translit's rules: וָבֹהוּ vavohu), parsing in plain words, lexicon,
the King James's word, each translation's rendering here, the spread
across the Bible, the Septuagint's renderings by the Hebrew to Greek map
and the Greek word used in this verse (scored both ways, so a common
word of the verse does not take a rare one's place), the senses (the
tagged text's glosses folded to senses), the company in the book and the
Bible and the sets whose places hold the verse, rarity, home and weight;
then the echoes, the quotation study's verdict and the formulas. A
function word gets a line, not blocks. A root too rare for the
renderings table (almah, hilasterion) is counted afresh over its verses.
The first briefs (Genesis 1:2, Genesis 15:6, Leviticus 16:30, Psalm
22:16, Isaiah 7:14, Romans 3:25; H3722, H3724, H5117, G2435) are in
reports/brief_*.txt, each made in about two seconds. Two changes
beside the module: the renderings cache now keeps each translation's
numbering tradition per book and the books it holds (written by `align`;
an older cache gets them once, in about a minute, the first time a brief
needs them), so one verse is found in every translation without loading
them all; and the live count of a rare root accepts a word spelled as
the King James spells the root anywhere (Romans 3:25's mercy-seat under
G2435, Coverdale's mercyseate, the early voyde as void). From a packed
results.db alone the brief gives the header, the words from the King
James's tags and the renderings blocks, and says what it could not read.

**Waiting (for the reviewer).** (1) In this verse, a rare word renders
only when the alignment paired it or a translation spells it as the King
James does; elsewhere the brief lists the translation's unpaired words
(Genesis 1:2's tohu: waste, formless, unformed), which a reader can
read but a program cannot count. (2) The Greek-confirmed mark on an echo
is the longest run of shared Greek content words (two or more), simpler
than section 4e's classification. (3) A verse brief does not show the
workbench's glossary rendering for each word; the root brief does. (4)
The request was marked "after the attested-form request"; that request
has since arrived (0.10.117, above) and concerns the form printed beside
a number (vohu), which the brief's labels now print. The form of a word
as it stands in a verse (vavohu) still comes from TAHOT's own pointing
through atlas_translit.py.

## The evidence file (2026-10-27)

**Done (0.10.118, 2026-10-27).** `atlas_evidence.py DATASET evidence.db`
writes the whole of the verse brief and the root brief, for every verse
(31,102) and every root (14,320) of the Bible, as rows in one SQLite file
the translation workbench opens read only. It reads the dataset's
results.db (the disagreement strip, renderings, word sets, forms,
sources) and, from the program's folder, what the brief reads besides
(atlas.db, lxx.db, renderings_cache.db, atlas_source.db, the Hebrew to
Greek map, the quotation readings), through atlas_brief.py's own methods:
each verse's brief is made by the brief and shredded into rows, so the
two cannot disagree. Tables: manifest, books, translations, verses,
verse_words, word_renderings_here, roots, root_renderings, root_kjv,
root_septuagint, verse_septuagint, root_senses, root_company, sets,
set_members, set_windows (with the view verse_sets, which holds no five
million rows), root_counts, root_verses, verse_echoes, verse_quotations,
verse_formulas, sources and schema_notes (232 rows: every table and
column, written into the file). `word_renderings_here` is one row per
content word with the thirty-two renderings in one JSON array, in the
order of manifest.translation_order; no priority rank. `EvidenceBrief`
(in the same module) puts the briefs back together from the file alone,
and `atlas_brief.py ... --evidence PATH` prints them; the test
(`test_atlas.py evidence`) writes a file for Genesis 1:2 and Romans 3:25
and checks those verses and the root briefs of H922 and G2435 against the
dataset's, dict and text; the full file was checked on 503 verses and 405
roots across the Bible with no difference. Two small changes to the
brief beside it: each echo carries `words` (the phrase's length, the
grade in verse_echoes), and the sets of a word are ordered by keyness and
then set number, so a tie cannot change a brief; and translation_verses
keeps its setup (the source database, the maps) between verses, which
makes a brief faster. The first file, from word_atlas_0.10.117_2026-10-27.wadb
(canon run 7): 466.8 MB, written in 2,073 s (34.5 minutes, two
processes); 7.7 million rendering rows would have made it 499.7 MB, and
without word_renderings_here it is 291.0 MB. By table: word_renderings_here
155.7 MB, verse_words 113.9, verse_echoes 47.5, verse_formulas 19.0,
verses 17.8, root_renderings 14.8, verse_septuagint 14.7, root_verses
13.5, root_company 10.9, the sets tables about 22 with their indexes.

**Waiting (for the reviewer).** (1) The file is 466.8 MB, over the 300 MB
mark. What could be thinned, with the text it holds (raw bytes, before
the database's own overhead): verse_words.elements (41 MB: the parts of
each word as JSON, with each part's root and gloss; half of it, 20.8 MB, is
words of one part, which the brief prints no line for and which the form
already gives); verse_echoes
here and there (32.7 MB: the King James text of both verses with the
shared words marked, which can be marked again when the verse is read);
the unpaired words in word_renderings_here (about 4.9 MB in 25 MB of
JSON, 20 per cent: the brief prints only the first eight, the file keeps
all); verse_words.parsing (14 MB, a few thousand different phrases
repeated) and label (7.3 MB, which roots.label already holds);
verse_formulas.others (10.4 MB, up to twelve other verses of each phrase,
which could go and leave the count); and
verse_septuagint's Greek (3.7 MB). Together about 115 MB, which brings
the file near 350 MB; to go below 300 MB something larger has to go, for
example the other occurrences of formulas or the echoes' texts as a
whole. The reviewer chooses. (2) Per testament, the company of a root is
not in the file: the atlas keeps neighbours per book and for the Bible,
and the sets by scope (Old, New or a book) are all there. The request
asked for neighbours per testament; computing them is a new measure, not
a copy. (3) The echoes table has one kind (a shared phrase) and its grade
is the phrase's length in words; the request spoke of a kind and a grade
as if the brief held more. (4) The file is made from the program's folder
and a dataset together, and the dataset's version is recorded; if the two
are of different versions the manifest shows it and nothing else
checks it. (5) A line for TRANSLATION_WORKFLOW.md's last section, which is
in no folder this session reaches: "The atlas's whole contribution is one
file, evidence.db (python3 atlas_evidence.py DATASET evidence.db, about
35 minutes, 467 MB at first); the workbench opens it read only, records
its manifest with every decision, and never asks Word Atlas for a brief."

## The meter: a reading of one number against its kind (idea, 2026-10-28)

Andrew's idea, written up by the reviewer. Not yet a request: it waits
until the manual is finished.

The tables give numbers, the manual gives the ranges a reader should
expect for each, and the heat strips picture whole books, but nothing in
either window answers the question a reader has at the moment of looking
at one cell: is this a lot? The meter answers it at a glance. It is a
narrow strip the width of the window, docked below the grid in both
programs, drawn like the face of an analogue voltmeter laid on its side:
a scale running left to right, needles standing on it, and one line of
text beneath.

What it shows. When the pointer rests on a number in a grid, the cell
takes a thin red outline and the meter wakes. Its scale is the spread
of that column across the table on show, lowest at the left and highest
at the right, with a tick at the median, so that the needle for the cell
under the pointer shows where this value falls among its own kind. A
second needle, in a paler red, stands at the same root's value for the
same measure one scale up: a word on a chapter page against its value in
the book, a word on a book page against its value in the testament. A
third, paler still, stands at the scale above that, Bible or testament.
Where a row has no root (a formula, a section, a pair) the meter shows
the first needle alone. For a percentage or share column the scale is
0 to 100 and does not move. For the measures that run on a long tail,
keyness, pull, lift and weight above all, the scale is logarithmic,
or every needle would crowd the left end; the manual's bands for each
measure (typical, high, very high) are shaded faintly behind the
needles, read from the same help notes the columns carry, so that the
meter and the book say the same thing about the same number.

The line of text beneath reads the needles aloud, one line only:
"keyness 48, high for a word in a book; this root in the Old Testament
31, in the Bible 12", or "share 61%, the highest in this table". When
the pointer leaves the grid the meter keeps its last reading rather
than going blank, so that a reader can look down at leisure.

Why a meter and not another column. The information exists already:
the same measure at the enclosing scales is on the enclosing pages, and
the ranges are in the manual. What is missing is the comparison at the
moment of looking, without turning a page, and a picture does that where
a fourth and fifth column would not.

Where to build it first. The Reader, because its grids are plainer and
its hover already knows the row and the root; then the main program,
whose Table tab shows the same grids. The needle values for the
enclosing scales are a read of the pages table for the root's Word page
at that scale, which the dataset holds; no counting is needed. The
logarithmic scale and the bands are the only design work, and the
first build can carry one needle and the text line, with the paler
needles following once the reading of the enclosing pages is quick.

## Placement corrections: a table for the cases the placing rules get wrong (request, waits for the manual; 2026-10-30)

From an outside reviewer's reading of the data preparation notes, 2026-10-30.
The lexicon has `lemma_corrections`, which is how H1419 was set to gadol
and which survives every rebuild. The placing rules of the first
normalization, absorption by gloss, absorption by company and inference
by spelling, have nothing like it. When a bare English word is folded
into the wrong neighbor in one verse, or a supplied word is inferred as
a number it should not carry, the only remedy today is to change the
rule for every verse.

Add `placement_corrections` to atlas_source.db: book, chapter, verse,
the word's position in the verse, the number to place (or NULL to leave
the word bare), who set it and why, and the date. The build reads it
after the three rules have run, so a row overrides the rules for that
one token and nothing else, and the token is marked with its own sign
on the pages (a plus, say) so that a reader can tell a hand-placed word
from a placed, inferred or absorbed one. Print the table's rows in the
build's log. A test with one row that moves a known absorption. The
rows are the audit trail: a reader who finds a wrong fold reports the
verse, the row is added, and the rules stay as they are. Schema notes,
the chapter 6 help note, a line in the manual's chapter 6.

## Sense-roots: measuring by meaning as well as by number (idea; 2026-10-30)

From the same reading. Every measure counts at the level of the Strong's
number, so ruach is one root whether a verse means wind, breath or
spirit by it. The program knows the senses: TAHOT and TAGNT give a gloss
for every occurrence, the verse brief counts them per root, and the
evidence file has `root_senses`. A later layer could split a root into
sense-roots where its glosses divide cleanly (ruach: wind / breath /
spirit; qetseph: wrath / twig) and run keyness, pull and the heat strips
on the sense-roots as well, so that a book's preference for spirit over
wind becomes measurable. Two cautions before it is built. The glosses are
a translator's choices, so a sense layer puts back a little of the
English judgment the tags were chosen to remove, and the pages would
have to say so. And most roots do not divide cleanly; the layer should
run only on a list of roots whose senses a reader has approved, kept as
an editable table like the sections, never on every root. The manual
now says in chapter 3 that nothing is measured by sense; that sentence
would change when this is built.

## The USB drive (0.10.88)

**The window's fresh pack (fixed 0.10.108; Reader 0.3.19).** The first
drive made with Bible Search Lite ticked (2026-10-22, from the Reader)
carried all three programs, but its dataset was 250 MB, two runs and
4,382 pages, without passages, King James text or sources: the "Pack a
fresh dataset first" box was ticked, and atlas_usb.pack_dataset was the
0.10.73-era copy that zipped results.db whole. It also wrote over
reports/word_atlas_0.10.103_2026-10-20.wadb, the 128 MB one-run pack.
pack_dataset now runs atlas_dir's atlas_pack.py as its own process (a
built Reader refuses, having no Python), with --results and --out, and
logs its lines. The box was offered because results.db was dated later
than the pack; it had been written to (the sources table refreshed)
with no new run. results_newer_than now compares the newest run's start
with the runs the dataset's manifest lists. One guard. To put right:
python3 atlas_pack.py, then Update the drive.

**Bible Search Lite on the drive (done 0.10.107; Reader 0.3.18).** A
third box in the USB window, unticked at first. atlas_usb finds the
program as bible-search-lite beside this program's folder
(find_bsl_dir; Find... or --bsl-dir otherwise) and carries the files its
own updater keeps (update_files.txt), with LICENSE, README.md,
requirements.txt, VERSION.txt and its icons, under
programs/bible_search_lite/, and database/bibles.db in a group of its
own (bsl_data). Never carried: subjects.db, user_data.db, the settings
file, the venv, the tests, the backups of bibles.db. The installer's
menu lists the programs the drive holds and "All of them" (--app bsl,
--app all; --app both still means the Reader and Word Atlas); Bible
Search Lite goes into bible_search_lite/ with a starter (which runs it
from its own folder, where it looks for database/bibles.db), and menu
or Start menu and Desktop entries with its png or ico icon. The install
report checks that bibles.db opens and counts its translations. A
subjects.db of the user's own is never replaced. bibles.db holds
translations still under copyright, so the box's note says it is for
your own computers. One guard (a stand-in Bible Search Lite carried,
installed, started, and installed again over a subjects.db of its own).
Tried 2026-10-23: a drive made on a blank Lexar stick carried all
three programs and the 128 MB one-run dataset, and installed and ran
on another Windows 11 computer without trouble.

**The Windows side, untried (next).** `Install-Windows.bat`, the
Start menu and Desktop shortcuts, and the PyQt6 unpacked from the
drive were written on Linux and checked there by reading, not by
running. The first drive plugged into the Windows side is the test:
note what the installer prints and whether "Word Atlas Reader"
starts from the Desktop.

**A built Reader on the drive (idea).** The drive carries a
PyInstaller build of the Reader when `dist/WordAtlasReader` stands in
the Reader's folder on the system the drive is made on, for a Windows
computer with no Python. Nothing builds it yet: `pyinstaller
word_atlas_reader.spec` on the Windows side, then Update the drive
from there.

**Other processors (idea).** The PyQt6 on the drive is for 64-bit
Intel and AMD computers. A Windows-on-ARM or Raspberry Pi install
falls back to pip; `WHEEL_SYSTEMS` in `atlas_usb.py` is where another
system would be added.

## The passage grid and the Passage Browser (trial, 2026-11-13)

**What it is (trial; built and running, kept apart from the atlas).**
A one-day experiment that began from one question: can every part of
the Old Testament be compared with every other part once, ahead of
time, so that looking up what a passage is like is instant? It can.
All of it lives in `grid_eval_test/` and reads `atlas.db` without
changing it. Nothing here is in `atlas.db`, the results file or the
Reader yet.

**The files.**

| File | What it does |
|---|---|
| `grid_eval.py` | the first step: 929 chapters against each other (431,056 pairs, 3.5 seconds), `grid.db` and the picture `grid.html` |
| `passage_eval.py` | the build and the command line for passages: `build`, `show`, `chapter`, `pair`, `common`, `groups`, `pack` |
| `passage_reader.py` | everything that reads `passages.db`; loaded by the other two, not run by itself |
| `passage_browser.py` | the PyQt6 window |
| `aramaic_overrides.tsv` | hand-made Aramaic to Hebrew pairs (12) |
| `set_aside.tsv` | the hand-made groups of roots that get in the way |
| `passages.db` | the data, about 75 MB, rebuilt in 15 seconds |
| `dist/PassageBrowser.zip` | the copy to hand out, about 26 MB: one program, one data file, a README |

**How it works.** The text is cut into passages of ten verses, a new
one every five verses and one more at the first verse of every
chapter: 5,308 passages. Each gets a fingerprint, its Strong's roots
weighted so that a rare root counts for more than a common one and a
root hammered in one place counts only a little more than one used
once. Every passage is compared with every other (14 million pairs,
ten seconds) and each keeps its 150 closest. The window and the
command line only read the result, so a lookup takes a few
milliseconds. This keeps the Reader's rule: the user's program
queries and never computes.

**The settings chosen, and why.**

- *The Aramaic bridge.* Ezra 4-7 and Daniel 2-7 linked to nothing,
  because Strong gave each Aramaic word its own number. Strong's own
  notes ("corresponding to H4428") pair 443 of the 636 Aramaic roots
  in the text with a Hebrew cousin. Only the direct grade is used; the
  looser "from a root corresponding to" grade gave poor pairs ('den'
  with 'husbandmen'). Twelve pairs are set by hand, the chief one
  Aramaic 'God' H426 to H430 where the dictionary gives H433.
- *The order bonus needs five shared rare roots.* At four, chance
  runs rewarded topic matches (Joshua 6 for Joel 2:1-10). At six, the
  Jonah parallel to Joel 2:13 lost its bonus. Five keeps Jonah first.
- *Light is the lightest third of shadows, counted as the roots are
  met in the text* (a cutoff of 421 on the present build). The
  lightest quarter (263) shut out 'gracious', 'merciful' and 'slow'.
- *Small themes are capped.* A theme in 14 passages acted as an
  extremely rare root and took over every list it touched, so a theme
  marker's rarity is capped at that of a root in 1 passage in 20, and
  then doubled (theme weight 2).
- *Windows also start at chapter starts,* so what opens a chapter is
  not only seen joined to the end of the chapter before.

**What was learned.**

- *Shadow measures bonding, not commonness.* 'gracious' [382],
  'merciful' [384] and 'slow' [397] have large and nearly equal
  shadows though they occur in only 27 passages, because they nearly
  always travel together. Nearly equal shadows on roots that share a
  passage may be a cheap sign of a set phrase.
- *The light count says what kind of link it is, not how good it is.*
  Real links resting on common words in an uncommon mix score low on
  light: Isaiah 66:13-22 with Ezekiel 36:21-30, Isaiah 66:1 with
  1 Chronicles 17, Genesis 1 with Leviticus 11 and with the sabbath
  command. Light was therefore kept as a column and left out of the
  score.
- *Shadow as the weight would be wrong here.* The grid works because
  rare roots count most; shadow is largest for words of wide reach.
  Shadow is shown beside each shared root and not scored.
- *A very rare root has a shadow of 0* ('damsel' H3207, 'fears'
  H4035), because Bible-scale pairs below the count floor are not
  stored. By design, not a fault.
- *Finds worth a second look:* Isaiah 6:11-7:7 with 2 Kings 18:15-24
  on 'conduit', 'pool', 'highway', six of six in order, hidden until
  the names were set aside; Joel 2:1-10 with Habakkuk 3:4-13, six of
  seven in order; Genesis 1 with Ezekiel 38:20-39:6 (the creation
  list in a judgment setting); Joel 2:13 with Jonah 4:2 and Psalm 86.

**What gets in the way: three kinds.**

1. *Whole classes of exact words.* Proper names above all (Isaiah 7
   with 2 Kings 15-16 scores 0.49 on Pekah, Remaliah, Ahaz and Rezin
   and hides everything else), then numbers and measures, the divine
   names, speech words and calendar words. Answered by the set-aside
   groups: names found from the dictionary (2,581 roots), the rest
   listed by hand in `set_aside.tsv`. A group is left out per lookup;
   nothing is removed from the data.
2. *Topic without echo.* Joel 2:1-10 with Joshua 6 and Nehemiah 4 on
   'trumpet', 'wall', 'blow': the same subject, not one text drawing
   on another. The order column and the light column help a reader
   tell these apart; no setting removes them.
3. *Two rare words by chance.* Isaiah 6:13 with 2 Samuel 18 on
   'pillar' H4678 and 'oak' H424. No group can filter this. The tool
   should show it and leave the judgment to the reader.

**Limits found.**

- *It finds wording, not scenes.* For the throne vision of Isaiah
  6:1-10 the list never showed Ezekiel 1 and 10, 1 Kings 22, Exodus 40
  or 1 Kings 8, because those share a scene told in ordinary words.
  Setting groups aside removes noise; it cannot add a signal the
  wording does not carry.
- *Each passage keeps 150 links.* Setting a group aside re-ranks
  those 150 and does not search again.
- *Fixed windows straddle natural breaks.* Isaiah 5:26-6:5 joins the
  lion verses to the vision.
- *Old Testament only.* Theme verses outside it are left out (31 of
  the 43 in "Judgment, flight").
- *The settings were tuned on Joel 2 and checked on Isaiah 6, Isaiah
  66 and Genesis 1.* Four chapters is a thin base.

**Open items.**

- **Test the zip on Windows 11 (next).** It has run from an empty
  folder on Linux only.
- **A "throne visions" theme (idea).** A few dozen verses, to test
  whether a theme can supply the links that wording misses.
- **Windows cut at the section layer (idea).** The atlas already has
  named divisions and sections; cutting passages at them would end
  the straddling. Chapter starts were the quick first step.
- **Search again when a group is set aside (idea).** Either keep more
  than 150 links, or store a second ranking with the names left out,
  since names are the group most often set aside.
- **More chapters read before any more tuning (next).** Ezekiel 7 was
  named and not yet read; Daniel 7 would test the Aramaic bridge.
- **The next groups (idea).** The "What gets in the way?" list for
  Genesis 1 pointed at 'land' H776 (in 80 of 100 links), 'do' H6213,
  'before' H6440, 'see' H7200 and 'give' H5414.
- **Place names apart from persons (decided against, 2026-11-13).**
  Names stay as one group.
- **The Hebrew word and transliteration beside each number (waiting).**
  Left off these lists to keep the lines short; the `pair` report and
  the browser's shared-roots column are where they would go.
- **A typed shorthand for a search (decided against for now).** The
  shorthand is written by the program and read by people; past
  searches are brought back from the drop-down.
- **Python and PyQt6 still needed by the user (idea).** A PyInstaller
  build, as planned for the Reader, would remove that.
- **Whether this joins the atlas (decided 2026-11-13: both).** The
  passage data goes into the results file so the Reader gains a
  passage page, and the Passage Browser stays a separate program that
  can open the same file. One data file, two programs. The plan is
  the next entry.

**Into the results file: the plan (doing, 2026-11-13).**

What reading `atlas_pack.py` showed. The packed file already has
tables called `passages` and `passage_ranges` (the named passages), so
the grid's tables carry the prefix `grid_`. It already has the King
James text with its tags (`kjv_books`, `kjv_verses`, `kjv_tags`) and
`lexicon_forms`, so the grid's own copy of the verses and their words
is left out and the text is read from the tables that are there. The
results file does not carry the cross-reference pairs, only the listed
counts in the echo tables' footers, so a "listed" column needs a count
worked out per link at build time from `cross_references.db`.

| Step | What | Standing |
|---|---|---|
| 1 | `passage_reader.py` reads both layouts: `passages.db`, or the `grid_` tables of a results file (temporary views give them the plain names) | done, on stand-in data |
| 2 | The browser's "Open data file" takes a `passages.db`, a results `.db` or a `.wadb` (unpacked once into `datasets/`), and remembers the choice | done, on stand-in data |
| 3 | `GridResultsWriter` in `passage_eval.py` writes the nine `grid_` tables, their indexes and their `schema_notes` rows into an open results file; `python3 passage_eval.py to-results FILE` runs it on a copy | done, on stand-in data |
| 4 | One call in `atlas_pack.py`, beside the themes call, on the packed copy only; the manifest lists the tables by itself | next; `test_atlas.py` before the commit |
| 5 | A passage page in the Reader | next; needs the Reader's repository |
| 6 | The "listed" count per link from `cross_references.db`; the Hebrew and transliteration beside each root from `lexicon_forms` | idea |
| 7 | The New Testament side, once Greek and Hebrew roots are joined (the join lives in `lxx.db`, which is not in the pack) | idea; the largest gain and the largest job |

Choices made. The indexes go in at pack time for a `.wadb`, so a
program reading it never writes to it; the standalone zip still makes
its own on first start. Both ways of handing it out stay: the small
`PassageBrowser.zip`, and the `.wadb` for someone who has the Reader.
The verses are matched between the two files by book, chapter and
verse, never by verse number, and the write is refused if any verse
has no match.

Measured on stand-in data only: the nine tables with their indexes
add about 46 MB to the results file before compression, and the same
finds, texts and marked words come back from both layouts for Joel 2,
Isaiah 6, Daniel 7, Genesis 1 and Psalm 119. Not yet run on a real
results file or a real `.wadb`.

## Revelation's allusions to the Old Testament: a trial (trial, 2026-11-14)

**What it is (trial; one script, kept apart from the atlas).** A test
of one question: can the atlas's own data find the Old Testament
passages a chapter of Revelation alludes to, and say whether each
follows the Septuagint or the Hebrew? This is the numbered Revelation
list wanted since 27 September, approached from the data. Everything
is in `grid_eval_test/` and reads `lxx.db` without changing it.

| File | What it is |
|---|---|
| `revelation_trial.py` | the trial: `python3 revelation_trial.py 18`, `all`, `--equivalents G906` |
| `revelation_allusions.tsv` | 231 allusions to check against, a copy of the Claude sheet "Revelation's allusions to the Old Testament". A working list from general knowledge of the commentaries, not verified row by row, with no LXX or HEB marks |
| `greek_hebrew_equivalents.tsv` | written by each run: which Hebrew roots each Greek root stands for |
| `revelation_18_trial.txt`, `revelation_all_trial.txt` | the reports |
| `revelation_why_5.txt`, `revelation_why_all.txt` | the working of the misses (`--why 5`, `--why "5:11 = Dan 7:10"`, `--why all`) |
| `revelation_versions_trial.txt` | the English route by every translation in turn (`versions`) |
| `revelation_vote_all.txt`, `revelation_vote_5.txt` | the vote of the translations (`vote all`, `vote 5`) |
| `revelation_reading_list.txt`, `revelation_reading_list.tsv` | the reading list (`vote list`): to read, and to mark with verdicts |
| `names_kept.tsv` | every name in Revelation with an empty keep column: yes (always counted) or no (never) overrules the rule for `--names kept` |
| `revelation_votes_cache_<names>_<numbers>.json`, formerly `revelation_votes_cache.json` | every translation's ten best passages for every verse, kept so the vote is quick (not in git; `--rebuild` makes it afresh) |

**How it works.** Each verse of Revelation (the Textus Receptus
words) is searched for twice, against windows of three verses moved a
verse at a time.

- *The Greek route* sets it against the Septuagint by shared Strong's
  numbers. The Apocrypha are kept in (decided 2026-11-14); the Odes
  and the second copies of books are left out, as on the Septuagint
  pages.
- *The Hebrew route* first reads each Greek root as the Hebrew roots
  it usually translates, then sets the verse against the Hebrew text.
- *The mark* is "both", LXX or HEB: which route found the passage
  within ten places. The routes score on different scales, so they
  are compared by place. A HEB find also says when the Greek lacks
  those verses.
- *The score* adds the squared rarities of the shared roots and
  divides by the window's own weight. A root Revelation uses in many
  verses (angel, seven) is turned down. A find needs two uncommon
  roots (in no more than 1 window in 20); names are left in, since
  Babylon and Gog are the allusion.

**The equivalents (worth keeping whatever becomes of the trial).**
No Greek to Hebrew table existed; the catalogue's equivalents table
joins two Greek numbers for one word, a different job. This one is
worked out from `lxx.db` alone. Every Septuagint verse and every
Hebrew verse is already tied to its King James verse, which pairs
22,644 verses. Pass one gives every Greek and Hebrew root sharing
verses a Dice score. Pass two links the roots one to one inside each
verse, best score first. An equivalent is a Hebrew root a Greek root
was linked to in at least one in ten of its verses: 2,115 Greek roots
have them. The second pass is what makes it sound. Without it "cast"
(G906) was read as "lot", because the two keep company in "cast
lots", and bronze was read as iron; with it G906 reads as H5307 and
H7993.

**Three runs on Revelation 18, against the 17 allusions listed for it.**

| | Greek route only | two routes | equivalents linked |
|---|---|---|---|
| came first | 3 | 4 | 4 |
| in the first five | 5 | 7 | 7 |
| in the first thirty | 7 | 10 | 11 |
| not found | 10 | 7 | 6 |

In the last run, within ten places: 7 by the Greek route, 7 by the
Hebrew route, 3 by each alone.

**Every chapter, against all 231 listed (run 2026-11-14, 9 seconds).**

| | all 22 chapters | chapter 18 | the other 21 |
|---|---|---|---|
| listed | 231 | 17 | 214 |
| came first | 51 (22 in 100) | 4 (24) | 47 (22) |
| in the first five | 93 (40) | 7 (41) | 86 (40) |
| in the first thirty | 144 (62) | 11 (65) | 133 (62) |
| not found | 87 (38) | 6 (35) | 81 (38) |

Within ten places: 116 of 231 by one route or the other. 63 by both,
24 by the Greek route alone, 29 by the Hebrew route alone. The Greek
route by itself reaches 87; the Hebrew route adds a third again.

- *The settings were not fitted to chapter 18.* The 21 chapters the
  settings never saw score the same as the one they were tuned on.
- *The Hebrew route earns its place.* 29 listed allusions come within
  ten places by it and not by the Greek. That is a count of where the
  routes differ, not yet a count of where John follows the Hebrew:
  each of the 29 has to be read.
- *Best chapters:* 15 (6 of 6 found), 4 (6 of 7, five of them first),
  6 and 9 (6 of 7 each). *Worst:* 5 (2 of 9), 8 (3 of 7), 19 (6 of
  13), 20 (4 of 9). Chapter 5 has not been read yet to see why.
- *A row counts as found if any one of its passages is found,* and
  most rows name two to four passages. The count is generous to that
  degree.
- *No count of chance yet.* Nothing here says how often a passage
  picked blind would land within ten places, so 116 of 231 has
  nothing to stand against.

Read in full so far: chapters 15, 16 and 18. From 15 and 16:

- *Firm by both routes:* 15:4 with Psalm 86:8-10 (first by both, five
  of eight in order); 16:21 with Exodus 9:22-24 (first by both);
  16:19 with Jeremiah 25:15-17 (Hebrew 1, Greek 3).
- *Hebrew route alone:* 15:8 with Isaiah 6:3-5 (Hebrew 3, Greek 16);
  16:1 with Jeremiah 10:25 (Hebrew 2, Greek 11); 16:21 with Joshua
  10:9-11 (Hebrew 3, no Greek find).
- *Found and not on the list, known to the commentaries:* 16:13 with
  Zechariah 12:14-13:2 ('false prophet', 'unclean', 'spirit': Greek
  1, three of three in order) and with 1 Kings 22:21-23; 16:18 with
  Isaiah 29:4-6; 16:5 with Psalm 145:17. The list is short of true
  allusions, so a find off the list is not thereby a false one.
- *One rare word is not enough, by the rule, and that costs finds.*
  The frogs of 16:13 did not find Exodus 8: 'frogs' is the only
  uncommon root shared, and the rule wants two.
- *A name given in Hebrew letters is invisible.* Armageddon (16:16)
  is not the Greek word for Megiddo, so nothing joins them.
- *An equivalent can carry a rare sense.* 15:1 found Numbers 25:1-3
  because 'completed' (G5055) was read as H6775, 'joined' to Baal
  Peor. The Septuagint does render it so there, once.

**Finds to read against the texts.**

- *Leaning Hebrew.* Revelation 18:6 with Jeremiah 25:13-15: Hebrew
  place 1, three of three in order ('give back', 'works', 'cup'), no
  Greek find, and the Greek lacks one of the three verses (believed to
  be 25:14; to be confirmed). The list had other passages for this
  verse. Revelation 18:3 with Jeremiah 25:15-17: Hebrew place 2, Greek
  place 26 ('wrath', 'wine', 'drink', 'nations'). Revelation 18:21
  with Jeremiah 51:61-64: Hebrew place 10, Greek place 23.
- *Leaning Septuagint.* Revelation 18:22 with Ezekiel 26:13: Greek
  place 2, no Hebrew find; the shared word is 'musicians'.
- *Firm by both routes.* Isaiah 47:6-9 for 18:7, Ezekiel 27:29-32 for
  18:19, Jeremiah 25:10-12 for 18:23, each first by both.
- *Not on the list.* The cargo of 18:12-13 and 18:16 finds the
  tabernacle and temple by both routes (Exodus 25, 26 and 30,
  1 Chronicles 9:28-30, 2 Chronicles 2:13-15 and 3:5-7), with Ezekiel
  27 lower. Revelation 18:3, 18:9 and 18:24 find Ezekiel 16 and 23 and
  Hosea 4 on the fornication words: single words, not phrases.

**What was learned.**

- *Greek Jeremiah lacks most of 51:44-49,* and the data shows it: a
  three-verse Greek window runs 51:44 to 51:50. Revelation 18:4, 18:20
  and 18:24 are listed against verses in that gap.
- *The Hebrew route did not find those three all the same.* "Come out
  of her, my people" is two very common roots; "slain" in 18:24 is a
  different word from Jeremiah's. The prediction that the gap would
  show as three HEB finds was wrong.
- *Some allusions are beyond counting shared words in either
  language:* a short phrase of common words, or the same thing said
  with another word. Six of the 17 are of this kind (18:4, 18:5, 18:8,
  18:18, 18:20, 18:24). This is the passage grid's lesson again: a
  real link can be common words in an uncommon combination.
- *Common words made finds by themselves* until two uncommon roots
  were required ('all', 'saying', 'great', 'voice').
- *The "Greek lacks" note is a prompt, not proof.* It is right for
  Jeremiah. For Exodus 36-39 the Greek has the verses in another
  order, and the note misleads.

**Why chapter 5 fails (the `--why` report, 2026-11-14).** `--why`
shows the working of a miss: the best window on the listed verses by
each route, the roots shared, which are uncommon, its place as the
rule stands and if one uncommon root were enough, and what was not
shared on either side. Run on chapter 5 it gave five causes, not one.

- *One uncommon root is seldom the cure.* The guess had been that
  chapter 5's allusions are titles of a word or two, shut out by the
  rule of two. Tested on every miss, letting one root count brings in
  only Exodus 19:6 (5:10, kings and priests: Hebrew place 2). The Lion
  of Judah and the Root of David stay out of the first 200 either way.
- *A word family is split across Strong's numbers.* Seal the noun
  (G4973) and 'sealed' (G2696) in 5:1 against seal the verb (G4972)
  in Isaiah 29:11 and Daniel 12:4. Kingdom and priests (G932, G2409)
  against royal and priesthood (G934, G2406) in Greek Exodus 19:6.
  Slain (G4969) against slaughter (G4967) in Isaiah 53:7.
- *The two Greek texts do not agree on what a stop word is.*
  `build_gnt.py` decides by the grammar code, `build_lxx.py` by its
  own list. 'On the backside' (G3693) in 5:1 is a stop word in
  Revelation and a counted word in Ezekiel 2:10, so the one word that
  marks the allusion is never set against itself. The other way
  round, the Septuagint counts pronouns ('of me', 'to you') that
  Revelation drops.
- *The Hebrew route could not see Aramaic.* Daniel 7:10 shared no
  root at all with 5:11. Mended: see below.
- *A true match can come far down.* 5:8 and Psalm 141:2 share
  'incense' and 'prayers', both uncommon: Hebrew place 15, Greek 54.
  5:1 and Ezekiel 2:9-10 share 'book' and 'written': places 64 and
  111. The verse is long and joins several sources, and windows that
  share more of its other words come first.

**The Aramaic read as Hebrew (2026-11-14).** The Hebrew route now
reads each Aramaic root as its Hebrew counterpart, from the passage
grid's `aramaic_pairs.tsv` (443 roots). It works: Daniel 7:9-11 now
shares 'throne', 'book' and 'sitting' with 5:1. It is worth almost
nothing on the count:

| | before | Aramaic read as Hebrew |
|---|---|---|
| came first | 51 | 50 |
| in the first five | 93 | 92 |
| in the first thirty | 144 | 142 |
| within ten, Greek route | 87 | 87 |
| within ten, Hebrew route | 92 | 94 |
| within ten, either route | 116 | 115 |

The prediction that the Daniel chapters (1, 13, 17, 20) would rise
was wrong: two rows gained by the Hebrew route, and a few elsewhere
slipped a place or two as the rarities shifted. The lesson: each
mend of this size moves a row or two. Before the next one, count
what kind of miss each miss is (`--why all`).

**The misses counted by kind (`--why all`, 2026-11-14).** Of the 116
listed allusions that neither route brought within ten places: 59
share two or more uncommon roots with a window on the listed verses
and still came lower (the words are there; the score put other
windows first, and about half of these sit between places 11 and
30); 43 share one uncommon root; 14 share none. Letting one uncommon
root count would bring in 7 of the 116. That settles it: the rule of
two stays.

**The English route (Andrew's idea, 2026-11-14).** His question: have
past translators bridged in English some of the gaps we keep meeting?
They have. A third route sets one translation's Revelation against
its own Old Testament, with the same score and the same rule of two.
Words are brought to their stems by the table already in
`translations_index.db` (81,407 words), and the atlas's English stop
list is used. The King James comes from `atlas.db`, any other
translation from `atlas_source.db` (`--english YLT`; `--english off`
for the two routes alone). A find gains "+E" on its mark when the
English route found it too, and is marked ENG when it alone did. The
English route cannot say Septuagint or Hebrew: it sees neither.

What it bridges, each seen in the reports: a word family split
across Strong's numbers (seal, sealed, to seal); two Greek words for
one thing; Greek against Hebrew against Aramaic; the stop lists that
disagree; and words missing from the Greek edition in `lxx.db`.
Revelation 5:1 finds Ezekiel 2:9-3:1 first by the English ('book',
'written', 'within'), where the Greek route had it 111th. Revelation
5:11 finds Daniel 7:9-11 first ('ten', 'thousand', 'throne'), where
the Greek had it 56th: the words for 'ten thousand times ten
thousand' are marked as not in the Textus Receptus in `lxx.db`,
though the King James has them.

With the King James as the third route, of 231 listed:

| | Greek and Hebrew | with the King James |
|---|---|---|
| within ten places | 114 | 129 |
| found by the English route alone | | 15 |
| came first | 50 | 63 |
| in the first five | 92 | 104 |
| in the first thirty | 142 | 168 |

(A fault was mended on the way: a route used to be credited when a
find of another route, joined to its own, lay on the listed verses.
Each route is now credited only for its own window. The two routes
alone read 114 within ten by the corrected count, 115 or 116 before.)

**Every translation in turn (`versions`, 1 minute 32 seconds).** 21
translations have both Revelation and an Old Testament. The two other
editions of the New Heart English Bible score as it does and are left
out of the table.

| translation | English within ten | by English alone | any route within ten |
|---|---|---|---|
| Berean Standard (2016) | 117 | 28 | 142 |
| World English (2000) | 105 | 26 | 140 |
| New Heart English (2010) | 102 | 23 | 137 |
| English Revised (1885) | 105 | 21 | 135 |
| Young's Literal (1898) | 91 | 21 | 135 |
| American Standard (1901) | 102 | 20 | 134 |
| Coverdale (1535) | 73 | 20 | 134 |
| Wycliffe (1395) | 72 | 19 | 133 |
| Rotherham (1902) | 90 | 19 | 133 |
| Darby (1890) | 96 | 18 | 132 |
| Catholic Public Domain (2009) | 91 | 18 | 132 |
| Douay-Rheims (1750) | 101 | 17 | 131 |
| Smith's Literal (1876) | 93 | 17 | 131 |
| Bishops (1568) | 72 | 16 | 130 |
| Douay-Rheims Challoner | 93 | 16 | 130 |
| King James (1611) | 91 | 15 | 129 |
| A Conservative Version (1999) | 93 | 15 | 129 |
| Geneva (1599) | 91 | 13 | 127 |
| Geneva | 88 | 12 | 126 |

- *The King James is near the bottom as a bridge.* The revisions made
  to be consistent (the Revised, the American Standard) do better,
  and the modern ones best. The guess that Young's would beat the
  King James held only for the finds by English alone (21 against
  15).
- *Between them the translations reach 173 of the 231* within ten
  places by English, 62 of them found by neither the Greek nor the
  Hebrew route. With the two routes' 114 that is 176 of 231.
- *That 173 is too generous to quote.* Twenty-one translations are
  twenty-one tries at each row, and a row counts if any one succeeds.
  Chance has not been taken out. The honest use is a vote: how many
  translations, and how many families of them, find the same passage.
- *Not renumbered.* A translation numbered another way than the King
  James (the Douay, Wycliffe) loses a little in the Psalms.
  `atlas_translations.py` knows how to renumber; it is not wired in.
- *An English Septuagint is in the data:* Brenton's (BST), Old
  Testament only, so it has no Revelation to set against. It answers
  the open question below, and could serve as the Old Testament side
  of a fourth route.

**The vote of the translations (2026-11-14).** Each of the 21
translations names its ten best passages for a verse by its own
English. A passage is counted by how many translations name it and by
how many families, the families being those `atlas_translations.py`
measured (11 here: the King James with its eight revisions is one;
the two Douays one; the two Genevas one; Bishops, Berean, Coverdale,
Catholic Public Domain, Rotherham, Smith, Wycliffe and Young each
alone). Passages are joined by their peak: the Old Testament verse
most families' finds cover, with every find overlapping those.

The test it had to pass: every passage any translation named for any
verse, sorted by how many families named it. If agreement means
anything, the share on the list and the share the Greek or Hebrew
route also found (routes that never see the English, so a check that
does not lean on the list) should both climb.

| families | passages | on the list, in 100 | also by Greek or Hebrew, in 100 |
|---|---|---|---|
| 1 | 17,815 | 0.4 | 5.0 |
| 2 | 4,265 | 0.8 | 11.7 |
| 3 | 1,926 | 2.2 | 20.5 |
| 4 | 1,028 | 3.7 | 29.6 |
| 5 | 659 | 3.6 | 38.1 |
| 6 | 428 | 6.5 | 44.4 |
| 7 | 308 | 9.7 | 55.5 |
| 8 | 182 | 14.3 | 65.4 |
| 9 | 110 | 19.1 | 71.8 |
| 10 | 87 | 25.3 | 80.5 |
| 11 | 31 | 29.0 | 87.1 |

Both climb at every step but one. A passage one family names is
noise (1 in 20 confirmed by the other routes); one all eleven name is
confirmed 87 times in 100. This is the count of chance that was
wanted, and it is why "some translation or other finds 173" could
not be quoted: 17,815 of the passages behind it had one family.

The listed allusions: 149 of 231 are named by two families or more,
44 of them found by neither the Greek nor the Hebrew route. 90 are
named by six or more, 14 of them found by neither route. 58 are named
by no family at all.

What the vote does and does not do, from reading chapter 5:

- *It takes out the translator's luck, not a shared subject.*
  Revelation 5:7 with 1 Kings 2:17-20 has nine families ('throne',
  'sit', 'right', 'hand': Bathsheba at Solomon's right hand). The
  words truly stand in both; nobody alludes. Only reading settles
  that.
- *It finds true ones off the list.* Revelation 5:12 with
  1 Chronicles 29:10-14: ten families, nineteen translations,
  thirteen placing it first ('riches', 'honour', 'power', 'glory',
  'strength'). David's blessing behind the doxology, and missing from
  the 231. So "29 in 100 on the list" at eleven families understates
  what is true: the list is short.
- *It recovers what the Greek and Hebrew routes could not.* 5:1 with
  Isaiah 29:10-12 (7 families) and Ezekiel 2:8-3:2 (6 families, 15
  translations); 5:2 with Daniel 12:4-6 (6); 5:11 with Daniel 7:9-14
  (6). None was within thirty places by either route.
- *The old-spelling translations vote weakly.* Bishops, Coverdale,
  the Genevas and Wycliffe are not in the stemming table as they
  spell ('boke', 'seale', 'seuen'), so 'seale' and 'sealed' are two
  words to them. They still match themselves, so their votes are
  sound, only fewer. Four of the eleven families are of this kind.
- *A repeated passage is counted over and over.* The twelve princes'
  offerings of Numbers 7 fill a verse's whole list (5:8).

**The reading list (`vote list`, 2026-11-14).** Every passage eight
or more of the eleven families name, in Revelation's order, numbered:
its vote, its place by the Greek and Hebrew routes, the mark they
give it (both, LXX, HEB, or ENG when neither found it), whether it is
on the list of 231, and the King James of both passages with the
shared words in capitals. Eight was chosen to miss little. A repeated
passage is listed once with the others named beside it. The `.tsv`
has empty Verdict and Note columns; verdicts are carried over when
the list is made again, and a verdict on a row that drops off is kept
at the foot.

First making: 391 passages, 75 on the list and 316 not. By families:
30 at eleven, 83 at ten, 107 at nine, 171 at eight. Marks: 144 both,
37 LXX, 102 HEB, 108 ENG.

- *HEB outnumbers LXX nearly three to one, and that is the list's
  doing, not John's.* The passages were chosen by English, and the
  English Old Testaments were made from the Hebrew. So a passage the
  Hebrew wording carries is favoured to be on the list at all. The
  marks are fair row by row; the totals are not evidence.
- *True ones off the 231, at ten families or more, on a first look:*
  12:16 with Numbers 16:32-34 (the earth opened her mouth and
  swallowed); 16:13 with 1 Kings 22:21-23 (a spirit in the mouth of
  the prophets); 21:19 with Exodus 39:11-13 (the stones); 21:15 and
  21:17 with Ezekiel 41-42 (the reed and the measuring); 22:13 with
  Isaiah 41:4 (first and last); 5:12 with 1 Chronicles 29:10-12;
  18:12 and 18:16 with Exodus 25:2-4 and 1 Chronicles 29:1-3 (the
  cargo and the materials of the tabernacle and temple).
- *What gets in the way, at ten families or more:* lists of tribe
  names (chapter 7 has 37 rows: any list of the tribes matches);
  number words ('eleventh, twelfth, tenth' against the priestly
  courses of 1 Chronicles 24-25; 'fourth, third, second, first');
  and one all-purpose psalm (Psalm 148:2-4 for any verse with stars
  and angels, five times). Chapter 21 has 56 rows for these reasons.

**Three states for a word (Andrew's design, 2026-11-14).** Names and
number words crowded the first reading list, yet a name is often the
allusion. Andrew's ruling: turning names off must be a switch in the
user's hand, tried both ways; and there should be a middle ground
where a word is included without a value, shown in a colour and not
affecting the result. So a word of the English route is in one of
three states: *counted*; *shown* (printed among the shared words in
[brackets], adds nothing to the score, cannot help make a find); *left
out*. Words are in groups and a switch puts a group in a state:
`--names on | kept | shown | off` and `--numbers on | shown | off`.
One new state and one colour; a group is a label, not a category.

- *Names* are the words the King James always prints with a capital
  inside a sentence and never without one (3,250; the divine names
  kept out). *Numbers* are the counting words and ordinals; 'first'
  is left out of the group, since "the first and the last" is more
  than a count.
- *Kept*, the default for names, is the middle ground: a name counts
  unless it stands in a list of names. A list is a verse of
  Revelation with five names or more, or three or more beside a verse
  with three or more: 7:5-8 and 1:11, and nothing else. (A plain "no
  more than two names" failed at once: 2:14 has Balaam, Balac and
  Israel.) `names_kept.tsv` overrules the rule name by name.
- *Result.* The reading list fell from 391 passages to 326; chapter 7
  from 37 to 8, chapter 21 from 56 to 45. Listed allusions on it: 75
  to 72. On the King James alone the score against the list barely
  moved (78 within ten against 79 with everything counted).
- *Only the English route and the vote obey the switches.* The Greek
  and Hebrew routes still count every root.

**Limits.** Every setting was tuned on Revelation 18, one chapter; the
run of every chapter shows the others score the same. The list it is
checked against is unverified and is the same hand's work as the
tuning. The equivalents are worked out by verse, so a Greek
root with several senses still has only its commonest Hebrew roots.
The reports print no Hebrew word or transliteration beside the
numbers, and no English of the Septuagint.

**Open items.**

- **Run every chapter (done 2026-11-14).** Counts above. Chapter 13
  (8 of 10 found) has still to be read for Theodotion against the
  older Greek.
- **Read chapter 5 (done 2026-11-14).** Above.
- **Let one very rare root count alone (tested, mostly no).** One
  row of chapter 5 gains. `--why all` gives the count for the book.
- **Count the misses by kind (done 2026-11-14).** Above.
- **A vote of the translations (done 2026-11-14).** Above. It
  passed its test.
- **The reading list (done 2026-11-14; the reading is Andrew's).**
  Above. The first draft of the numbered Revelation list wanted since
  27 September, to be read and judged row by row.
- **The three states in the trial (done 2026-11-14).** Above.
- **The three states in the Passage Browser, then in Word Atlas
  (next, when the trial has been lived with).** A three-way control
  beside each set-aside group; the shown words in one new colour in
  the two text panes; in Word Atlas a new category between counted
  and stop word.
- **Fold Revelation's own refrains (idea).** "He that hath an ear"
  brings Ezekiel 3:10-12 and Zechariah 7:11-13 four times each; Psalm
  148:2-4 comes ten times for stars and angels. List each once with
  the other verses named.
- **Show an old-spelling voter's words in modern spelling (idea).**
  When the King James did not vote, the shared words are printed as
  Wycliffe or Coverdale spell them ('sikil, repe, corn, thi').
- **Fold the old spellings (idea).** So that Bishops, Coverdale,
  Geneva and Wycliffe vote at full strength.
- **Count a repeated passage once (idea).** Numbers 7 and the like.
- **Renumber the translations that need it (idea).** With the maps
  `atlas_translations.py` already has.
- **Brenton as a fourth route (idea).** The King James Revelation
  against Brenton's English of the Septuagint.
- **Join word families (idea).** Seal, sealed and to seal as one
  root, from the dictionary's "from G..." notes, the way the Aramaic
  pairs were made. Hebrew likewise (H2368 and H2856).
- **One stop list for both Greek texts (idea).** Belongs in the
  build scripts, not the trial.
- **Score by the phrase, not the verse (idea).** Shared roots that
  stand side by side in Revelation ('incense' and 'prayers') should
  count for more than the same number scattered through a long verse.
- **A count of chance (idea).** Shuffle the list against the verses
  and count again, to give 116 of 231 something to stand against.
- **Read the 29 found by the Hebrew route alone (idea).** A switch to
  print just those rows, with both texts, would make the list of
  candidates for "John follows the Hebrew here".
- **Verify the list (waiting).** 231 rows from memory of the
  commentaries. An outside list is still wanted (the Blue Letter
  Bible request of 7 October has had no reply).
- **Confirm the Hebrew-leaning finds against the texts (next):**
  Jeremiah 25:14 absent from the Greek, and whether Greek Jeremiah
  25:15 has the word for wrath.
- **The equivalents table into the atlas (idea).** It would give the
  Septuagint layer a Greek to Hebrew join, and it is what the Passage
  Browser needs before it can take a New Testament chapter (step 7 of
  the passage grid plan).
- **Phrases of common words (idea).** Needs more than shared roots:
  the form of the words (an imperative with "my people"), or short
  runs in order. The atlas's echo table already finds runs of four or
  more between the two Greek texts; nothing yet does it across the
  languages.
- **The numbered Revelation list with LXX and HEB marks (waiting on
  the above).** The trial shows the marks can come from the data for
  part of the list.
- **The Hebrew and transliteration beside each number, and an English
  Septuagint beside the King James (waiting).** The English Septuagint
  is in the data: Brenton's, as BST in `atlas_source.db`.

## The proximity phase: repeated words and words near words, in Hebrew (trial, 2026-12-14)

Asked for 2026-12-14: verifiable statistics on how Hebrew words repeat
within each Old Testament book (ga'al "redeem" across Ruth) and how
words stand in relation to other words, by distance in words, verse,
chapter and book, so that patterns can be studied.  The example that
set the direction: Ruth's two great words, redeem and death, meet in
one verse elsewhere, Hosea 13:14, "from death I will redeem them".
Hebrew first; English (the King James, then the other translations)
later.  The work sits in proximity_test/, apart from the atlas, in the
way grid_eval_test was.

**The design.**  Store one thing: a table with a row for every Hebrew
word of the Old Testament in Hebrew word order, with its running number
(proximity_test.db, table words, built from the TAHOT text in lxx.db).
Every other figure is worked out from it, so every figure can be traced
to the words that made it.  Distances between any two words come from
each word family's sorted list of places, in a fraction of a second, so
nothing has to be stored for every pair.  Only pairs that pass a test
against chance would be stored, when there is a proximity.db.

**Done.**

- word_repeat_experiment.py: for each book asked for, A. guiding words
  (count, expected, lift, G2, a bunching figure, use by chapter);
  B. close pairs among them, with what chance would give; C. the book
  in miniature (places elsewhere where several of its guiding words
  meet); and --pair, every place two families meet across the Old
  Testament, closest first.  Run on Ruth and Joel with --pair
  H1350:H4191: ga'al and mut meet 20 times within 10 words against 7.7
  by chance; Hosea 13:14 is the closest (1 word apart), the rest mostly
  the avenger of blood (Numbers 35, Deuteronomy 19, Joshua 20) and
  Ruth 2:20 and 4:5-6.  Report: proximity_test/word_repeat_report.txt.
- family_check.py: the word families rebuilt automatically from Strong's
  dictionary and checked link by link (the letters of the parent must
  be in the word; a chain goes on only while the next word has the same
  three root letters or shares meaning with the word it started from,
  by a rarity-weighted score of Strong's English, gate 0.15).  Fixes
  the two faults the trial found in lxx.db's root_families: ge'ullah
  (H1353, "participle of" H1350) now joins ga'al, which gives Ruth 23
  uses of the redeem family, not 21; long chains such as Elohim to ul
  "strength" and ish to anash "sick" now stop.  Writes families.tsv and
  family_review.txt; family_overrides.tsv holds hand corrections, which
  always win.  word_repeat_experiment.py reads families.tsv when it is
  there.

**To do in this phase.**

1. **Read the family joins (doing; most of it done 2026-12-14).**
   family_check.py writes every join made on the letters alone to
   family_letters_only.tsv (773 at first). Claude sorted them against
   the lexicons (BDB and the rest) into family_sorted.tsv: 478 the same
   root, 160 two roots spelled alike, 135 unsure. The 160 "two roots"
   became 107 cuts in family_overrides.tsv, marked as Claude's, each
   keeping the good links below it (na'arah stays with na'ar "lad";
   na'ar "lad" no longer joins na'ar "yell").
   *The goal that sets the test (Andrew, 2026-12-14).* The aim is a map
   of runs (a family repeated through a book, as ga'al in Ruth), echoes
   and intersections (two families standing together, as redeem and
   death in Ruth and Hosea 13:14), across the whole Hebrew Old
   Testament, and then an easy tool to study it. So the families go to
   the finer grain: two words kept apart still show as an intersection
   where they stand together, while a false join makes a hub that links
   to everything. Rare words matter as much as common ones, since a word
   used twice is a strong echo.
   *The 135 unsure rows: done.* Claude read each one and Andrew agreed
   the readings: 82 split, 11 joined to a better family, 20 kept, 20
   that follow another row, 2 already cut. That made 96 lines in
   family_overrides.tsv (enosh from anash "be sick", elef "thousand"
   from elef "cattle", adamah from adam "be red", sheol from sha'al
   "ask", tsafon from tsafan "hide", devir from davar, olam from alam
   "hide" ...).
   *One family, one head: done.* The review showed a fault in the rules:
   156 family heads were themselves filed under another family, so one
   family was counted under two names (El apart from Elohim, kohen apart
   from kahan). family_check.py now has a step 6 that settles every head
   (a pair that name each other becomes one family; a head keeps its
   members where they outweigh it; otherwise they follow it up), listed
   in a new section 6 of family_review.txt. It settled 101 cases; Claude
   read them and Andrew agreed: 80 stand, and 38 more lines part 9 pairs
   (seven from swear, remember from male, rise early from shoulder, bone
   from mighty ...), keep 7 heads apart (ben from banah "build", dor
   from dur "dwell", kallah from kalal, panim from panah) and send 5 up
   (ma'aleh to alah, mitspeh to tsafah). family_overrides.tsv now holds
   241 lines, and the run gives 5,656 families with no head filed under
   another. The readings are in a Claude sheet, "Word families: the 135
   unsure rows" (two tabs).
   *The 110 dropped words: fixed.* Both scripts left out every number
   that starts with "H9", meant for the prefix and suffix codes (H9001
   and up), which also dropped the real words H9 to H999: 110 numbers,
   4,766 uses, among them bo "come" (2,573), bachar "choose", batach
   "trust", bin "understand" and bosh "be ashamed". They had no family
   and no rows in the word table. family_check.py and
   word_repeat_experiment.py now leave out only numbers above H8674, the
   last of Strong's Hebrew. A line in family_overrides.tsv may now also
   name a family that has a line of its own, and is followed through.
   *The near misses: done.* Claude read all 907 stopped chains and
   Andrew agreed the readings (third tab of the sheet, "Near misses"):
   738 rightly stopped, 169 joined, because the letter test cannot match
   weak roots (ma'aseh to asah, mo'ed and edah to ya'ad, chazon to
   chazah, kapporet to kafar, tiqvah to qavah, shod to shadad, the word
   of Joel 1:15). Seven were slips in Strong's data that pointed a word
   at the wrong number (shevi "captivity", shemu'ah "report", be'osh
   "stench", teshu'ah "salvation" ...). Six more cases were found on the
   way (nashah "lend" from nashah "forget", betsah "egg" from buts
   "linen", bo'r "cistern" moved to bor now that bor is back). That made
   175 more lines; family_overrides.tsv now holds 416, and the run gives
   5,553 families and 720 stopped chains. Torah was left apart from
   yarah, which holds throw, rain and teach in one number: Andrew's
   call.
   *Extended numbers: done.* Strong gave one number to some words the
   lexicons keep apart (yarah "shoot" and "teach", ba'ar "burn" and "be
   brutish"). STEPBible's extended numbers tell them apart, and
   build_tahot.py had kept them all along, in the tokens.strongs column
   of lxx.db (11,458 extended against 8,557 plain); the proximity
   scripts read only the plain number. Both scripts now take an extended
   number (H3384B) in family_overrides.tsv: naming a form makes its uses
   a word of their own, and nothing is split without a line.
   family_check.py writes family_extended.tsv, every number with two or
   more forms A to F. Claude read the 411 that are not names and Andrew
   agreed (fourth tab of the sheet, "Extended numbers"): 311 left whole,
   100 parted, in 161 lines. Torah now joins yarah "teach" alone; lun
   "grumble" leaves "lodge"; tsarar "be an adversary" leaves "be in
   distress"; pesach joins pasach "pass over" and not "limp". Four large
   false joins of plain numbers were found with them and cut: lechem
   "bread" (298) from lacham "fight" and milchamah "war", cherev "sword"
   (413) from charav "be dry", rea "friend" (188) from ra'ah "shepherd",
   boker "morning" (214) from baqar "inquire". family_overrides.tsv now
   holds 574 lines; the run gives 5,648 families.
   *The large families: done.* Claude read, member by member, every
   family with two or more members of three or more uses (821 families),
   and Andrew agreed the readings (fifth tab of the sheet, "Large
   families"). 66 needed a change, 84 lines, moving words of about 4,700
   uses: shanah "year" (877) from shanah "change", adam "man" (551) from
   adam "be red", kesef "silver" (403) from kasaf "long for", basar
   "flesh" (270) from basar "bring news", ammah "cubit" (247) from em
   "mother", beged "garment" (215) from bagad "deal treacherously",
   melakhah "work" from mal'akh "messenger", shulchan "table" from
   shalach "send". For the books in view: arbeh "locust" (Joel) from
   rabah "multiply", qaneh "reed" from qanah "buy" (Ruth), nachash
   "serpent" from nachash "divine". Qerev "midst" from qarav "draw near"
   and chodesh "month" from chadash "new" were parted too, though both
   are true derivations: a # before either line undoes it.
   family_overrides.tsv now holds 657 lines; the run gives 5,713
   families.
   *Switches (2026-12-15).* Andrew asked for a list of choices that can
   be switched on or off to see the impact, with the statistics kept
   beside each one. family_switches.tsv (hand-kept) lists them: name, on
   or off, what it does. A line of family_overrides.tsv with a fourth
   column belongs to the switch named there and counts only while that
   switch is on. family_impact.py NAME tries a switch the other way in a
   scratch folder and reports what moves (family_impact.txt);
   family_impact.py --all tries every one and writes the record,
   family_switches_report.txt and family_switches_stats.tsv (words and
   uses moved, family sizes both ways, top books, how often the two
   sides stand within 10 words). 20 switches so far: the open decisions
   (ish and isha apart from enosh, torah with teach, qerev, chodesh), 13
   true derivations parted for the map, and the three of the first 107
   cuts that Andrew undid (14, 67, 91). Andrew has marked 14 of the 107
   cuts (11 kept, 3 undone); the list is in
   Review_of_the_first_107_cuts.odt.
   *The 107 tried both ways (25 Dec 2026).* word_map/cuts_both_ways.py
   builds the families once as they stand and once for each of the 107
   with that one line turned round (about 30 seconds, eight builds at a
   time), and writes reports/word_map/cuts_both_ways_report.csv: the
   word's family both ways, the words and uses that change company (not
   merely the head), the other side, the meetings within 10 words, the
   top books, what Andrew decided and Claude's view from the review. The
   head is carried as "# " lines; atlas_report_head.check reads a .csv
   that way and map_build.py checks .csv reports too. First figures: 97
   cuts move words when turned round, 10 change nothing (the review's
   "no effect" entries and six whose words another line or rule keeps
   apart); 85 of the not-yet-read cuts move words; only 14 have the two
   sides standing within 10 words at all, most at midbar (28) and
   dever (6) with davar, both kept, and shever (6), undone. Entry 35
   (kharaf "reproach"), called "no effect now" in the review, moves 2
   words when undone.
   *Andrew's decisions of 25 Dec 2026.* Two more cuts undone by switch
   (39 moznayim "scales", 97 shamen "fat"), and six moved to a better
   family: 9 okhlah to akhal "eat", 29 chaluqqah to chalaq "divide", 58
   no'ar to na'ar "boy", 64 erom to arom "naked", 94 sho'er to sha'ar
   "gate", 106 ta'avah to ta'av "long for". Of the 107: 11 kept, 5
   undone, 6 changed, 85 not yet read. The map rebuilt: 13,383
   intersections (was 13,414), 229,978 meetings; 31 of 31 checks hold.
   Sho'er now meets sha'ar 9 times within 10 words and okhlah meets
   akhal 4 times, as one family's runs. The join Claude suggested at 69
   (atsav "idol" to atsav "fashion", H6087B) was declined: Andrew keeps
   atsav "idol" as cut, in a family of its own.
   *Still to do here.* Andrew to skim the first 107 cuts and put a #
   before any he disagrees with. Ish, isha and enosh are one family for
   now (anash "be sick" is cut away): keep or split? Families whose
   second member has only one or two uses have not been read member by
   member. The 110 restored words brought a few new letters-only joins
   and families that have had only a quick look. Numbers with no
   extended forms that still hold two senses (batsar "gather grapes" and
   "fortify", shava "swear") cannot be split. Halal: "shine" and "be
   mad" are parted from "praise"; "boast" was left with "praise".
   family_sorted.tsv is out of date; family_letters_only.tsv shows the
   letters-only joins that remain. The report names a family by its
   most-used member (kallah "daughter-in-law", not kalal "to complete").
   *The runs of every book (15 Dec 2026).* runs_scan.py runs the Ruth and
   Joel measures on all 39 books (it imports them from
   word_repeat_experiment.py, so the two cannot drift apart) and stores
   the result: word_map.db table runs, runs.tsv and runs_report.txt. One
   row for each book and family used at least 3 times and above the Old
   Testament rate: 9,760 rows. A row is marked strong at G2 10.8 or more
   and lift 3 or more: 3,033 strong runs, 1,853 of them not names; 426
   families are a strong run in more than one book. New columns say
   where a run rises: core_from, core_to and core_share give the
   shortest stretch holding half the uses. Check kept: Ruth's redeem is
   23 uses (1:- 2:1 3:7 4:15), half of them in 4:4 to 4:8. Redeem is
   also a strong run in Leviticus (25:24 to 25:49) and Isaiah (44:6 to
   52:9).
   *The intersections of every book (15 Dec 2026).* intersections_scan.py
   reads the runs and finds, for each book, where a strong run stands
   within 10 words of any other family (the partner need not be a run),
   at least 3 times in at least 2 verses. A pair is kept if it is
   surprising inside the book (seen_in book), across the Old Testament
   (seen_in OT), or both: 13,416 intersections, 11,554 different pairs.
   Every meeting of those pairs anywhere in the Old Testament is stored
   in the meetings table (230,153 rows), which is the trace from a book
   to its echoes. Files: word_map.db tables intersections and meetings,
   intersections.tsv, intersections_report.txt. Finding to keep in
   mind: redeem with death in Ruth is stored and traces to Hosea 13:14
   (1 apart), but inside Ruth the two meet only 4 times in 2 verses
   (2:20, 4:6), no more than chance for so small a book, and it ranks
   42nd of Ruth's 48 Old Testament pairs. The count finds it; it does
   not rank it. Half of the pair's 20 meetings are the avenger of blood
   in Numbers 35.
   *The echoes on the Hebrew (15 Dec 2026).* echoes_scan.py builds the
   echoes again by word family in Hebrew word order, keeping the atlas's
   rule (two or more books, no more than 6 verses). Two kinds: a phrase
   of 2 to 6 content words in a row in one verse (neighbours no more
   than 3 words apart, at least two not names; a two-word phrase must
   beat chance 5 times; a short phrase held by a longer one in the same
   verses is dropped), and a rare word (not a name, in 2 to 6 verses).
   Found: 11,865 phrases, 654 rare words, 34,217 places, and 24,844
   pairs of verses joined across books (table echo_links, the lines of
   the network). Checks: Joel 2:13 with Jonah 4:2 (9 words shared),
   Joel 3:16 with Amos 1:2, Joel 1:15 with Isaiah 13:6, Joel 2:31 with
   Malachi 4:5. Limits: a phrase must keep its order, so Joel 3:10
   (plowshares into swords) meets Isaiah 2:4 and Micah 4:3 only through
   the rare word "plowshare"; long parallels (Kings and Chronicles) give
   many overlapping six-word phrases; the Aramaic chapters are not
   bridged. --verse Jol 3:10 prints every echo of one verse.
   *One map (15 Dec 2026).* map_build.py runs the three scans in order
   and joins them, so word_map.db (about 48 MB) holds the whole map and
   needs no other file: tables runs, intersections, meetings, echoes,
   echo_places, echo_links, and four new ones: members (every root and
   its family), map_words (the Hebrew words with a place in the map,
   marked in_run, in_meeting, in_echo), verse_map (what each verse
   holds) and about. map_lookup.py asks it: --verse Hos 13:14, --word
   H1350, --pair H1350 H4191, --about. Finding: 180,267 of the 242,869
   content words (74%) have a place, in 22,926 verses: 50,952 in a run,
   68,268 in an echo, but 139,157 in a meeting, because pairs of common
   words (name with call) are stored with all their meetings. The map
   is wide, not select; narrowing the meetings is a choice still open.
   *The test list (15 Dec 2026).* map_checks.tsv is a hand-kept list of
   known cases; map_check.py tests each against word_map.db and prints
   ok or FAIL with what the map has instead. map_build.py now ends by
   running it. Eight kinds of check: same, apart (families), run, core
   (runs), meetings, meet (intersections), link, echo (echoes). 26
   cases to start: redeem in Ruth (23, half in 4:4 to 4:8), Leviticus
   and Isaiah; the two locust words in Joel; redeem with death (20
   meetings, Hosea 13:14 1 apart); Joel 2:13 with Jonah 4:2 and three
   more Joel echoes; torah with teach, sheol apart from ask. All hold.
   A FAIL after a switch turned on purpose means the line should be
   changed, not the map. Add a line whenever a study finds something
   the map should never lose.
   *Decisions of 15 Dec 2026 (Andrew).* (a) The map stays wide: every
   meeting of a stored pair is kept; the size is no problem. (b) The
   folder proximity_test is renamed word_map (git mv), and the word
   table proximity_test.db is now words.db; wherever these notes say
   proximity_test, read word_map. (c) The work is on the branch
   word-map; main was set back to what GitHub has. Pushed 25 Dec
   2026 (commits b47063b and 082ec5e), so the branch is public on
   GitHub; it is not yet merged into main. (d) No new programs: the map
   becomes a layer of Word Atlas, as the themes and the constellations
   are. A module atlas_map.py in the main folder will join it to the
   program: new sections in a book's dossier, the map's tables carried
   in the Reader's pack, a Word map menu on the Workbench (rebuild,
   switches, checks, rating). The map sections must say they count by
   the corrected families (Ruth's redeem is 23 there, 21 in the older
   pages) until item 2 below is settled. (e) A rating is wanted: a
   computed level 1 to 5 for every run, intersection, echo and verse,
   and Andrew's own mark, kept by hand, which wins; then views of a
   book, of the whole Old Testament and of a verse or word, each shown
   at a chosen level.
   *The rating (15 Dec 2026).* map_rate.py gives every part of the map
   three columns: computed (worked out), mark (Andrew's, from the
   hand-kept map_marks.tsv) and level (the mark if there is one, else
   computed). 5 is key, 1 slight, a mark of 0 hides. Runs are ranked
   within their own book by G2 (names among names); intersections
   within their book by G2 in the book, G2 across the Old Testament and
   verses; for both, level 5 is the top 5 in 100 of the book and at
   least its top two. Echoes are rated by rule from length and rarity;
   echo links across the Old Testament by weight. A verse has a
   crossroads score: the levels of the pairs meeting in it that belong
   to another book, plus twice the level of each echo link; verses are
   ranked within their book. map_build.py runs it before the checks.
   map_lookup.py shows the level on every line (L5, and L5* for a
   mark), takes --level N, and has --book Rut for a book at one level.
   First mark: redeem with death, 5. Result: 199 runs, 666
   intersections and 1,127 verses at level 5. Ruth's key runs are
   redeem and mother-in-law; Jonah 4:2 tops Jonah; Hosea 13:14 is
   level 4. Weak point: a verse's score can rest on echoes of common
   words (Ruth 1:1 with Exodus 18:6, "man, two, son"), so the verse
   level is rough and is where marks will matter most. map_check.py
   has a new check, level; 31 cases hold. Next: atlas_map.py, joining
   the map to the dossier, the pack and the Workbench.
   *The report standard (15 Dec 2026, Andrew).* Every report file: (1)
   has the word report in its name; (2) names at its head the program
   file that wrote it and explains what the file holds; (3) has a
   glossary of its terms; (4) lists examples of how to run it, with
   switches. Written down in REPORT_STANDARD.md. One module,
   atlas_report_head.py in the main folder, makes every head
   (ReportHead), holds the shared glossary (TERMS, so a term is worded
   once), makes the file name (report_path) and checks a file (check;
   also `python atlas_report_head.py FILES`). All the word map's
   reports now conform: runs, intersections, echoes, family review,
   family impact, switches, word repeat. Two were renamed:
   family_review.txt to family_review_report.txt and family_impact.txt
   to family_impact_report.txt. map_lookup.py --report saves an answer
   as a standard report (map_book_Rut_report.txt). map_build.py ends
   by counting the reports that conform. The main program was read
   but NOT changed: reports/ holds 837 files, one with report in its
   name; heads and names are made in few places (atlas_report.py
   render and save, atlas_query.py, run_heat.py, atlas_renderings.py,
   atlas_sets.py, atlas_brief.py), but dossier line numbers, the
   Reader's page names, 13 places in test_atlas.py and the manual all
   depend on them. Three questions for Andrew are at the end of
   REPORT_STANDARD.md. Also asked for: a fresh look at the interface
   of both programs when the map is joined to them.
   *The standard in the main program, first part (15 Dec 2026).*
   Andrew's answers: names end in _report; old files are deleted and
   built again; a dossier has one full head at the top only; one
   reports folder with a subfolder for each kind; the Reader follows
   the same rules. Done and checked on a copy: pages and dossiers.
   atlas_report.save writes reports/<kind>/<name>_report.txt with the
   standard head (standard_head, PAGE_KINDS, page_glossary; the
   glossary is the page terms plus the meaning of each column heading,
   read out of atlas_help.py's COLUMN_HELP without importing Qt);
   atlas_query.dossier puts the standard head before the dossier's own
   head, so the page list still points at the right lines; a page's
   name in results.db is unchanged, so the Reader's dataset is not
   touched. test_atlas.py's dossier test now looks for the page list
   in the first 600 lines, not 80. The word map's reports moved to
   reports/word_map. reports_tidy.py deletes old-named page and
   dossier files (it lists first). Not yet done: heat, renderings,
   constellations, results questions, briefs, and the Reader; see
   REPORT_STANDARD.md. The quick tests gave the same results before
   and after on the copy, which lacks atlas_source.db and results.db,
   so test_atlas.py must still be run on the real program. Also wanted
   (Andrew, 15 Dec): the Word Atlas window made more like the Reader,
   whose layout he prefers.
   *A documentation folder and a schema for every database (15 Dec
   2026, Andrew).* Wanted: a documentation folder beside reports, a
   schema for all databases, and every database the two programs need
   kept inside their own folders. document_databases.py (main folder,
   standard library only, opens every file read only) finds every
   database under word_atlas and word_atlas_reader, the newest .wadb
   pack included, and writes documentation/DATABASES.md (the list:
   what each holds, which program, what writes it, its size) and
   documentation/schemas/NAME_schema.md (tables with row counts,
   columns with type and meaning, indexes, the SQL). Meanings come
   from a database's own schema_notes table where it has one
   (results.db) and from TABLE_NOTES in the script otherwise; most
   columns of the other databases have no note yet. DATABASES.md ends
   with the databases the code names OUTSIDE the two folders: Bible
   Search Lite's bibles.db (needed only to make atlas_source.db) and
   the translation workbench's project.db (an optional line in a
   brief). Still to do: column notes for atlas.db, lxx.db, metadata.db
   and word_map.db, best kept as a schema_notes table in each.
   *The window on the Reader's layout, first step (15 Dec 2026).*
   Andrew prefers the Reader's screen. Added to the Atlas tab, with
   nothing removed: on the left a filter box and a list of pages by
   kind (Book, Chapter, Kin, Section, Passage, Theme, Testament; a
   kind or a book is filled when first opened; a click opens the
   page); on the right two tabs, Tables (the view the window always
   had, with the verse pane) and Page (the same page as text, with a
   Jump to section box and Wrap long lines, laid out when the tab is
   shown). Word and Compare stay with the top bar. New in
   word_atlas.py: fill_nav, fill_nav_item, nav_clicked, filter_nav,
   refresh_text_page, jump_to_section, set_text_wrap; six help notes
   in atlas_help.py. Seen off screen on a copy (pictures sent); the
   quick tests and the window tests gave the same results before and
   after there. Not yet: the top bars are unchanged (the maintenance
   buttons could move to a menu, as in the Reader), and Search,
   Results, Ask Claude, Heat, Themes and Constellations tabs.
   *Report head made compact; version on every report; manuals to
   documentation (15 Dec 2026, Andrew).* On his PC the quick tests
   passed 92 of 92 with the page list and the new report names, and
   document_databases.py documented 24 databases. Then asked: every
   report carries the date and time and the version of Word Atlas;
   the head fits one screen; all manuals live in documentation/ (not
   needed for the Reader). Done: the head is run together and folded
   to 118 columns, 32 lines at most (rule 5 of the standard); its
   second line gives report file, program file, Word Atlas version
   (read from atlas_pages.py without importing it) and date and time;
   the glossary gives each term's first sentence and, where it will
   not fit, stops and points to documentation/GLOSSARY.md, which
   document_databases.py now writes in full from TERMS and
   COLUMN_HELP. Heads measured on a copy: 24 to 31 lines for the word
   map's reports, 32 for a dossier. test_atlas.py finds the manual in
   documentation/ or beside the program, and the em dash test reads
   documentation/ too. The manuals are moved by git mv (Andrew's
   step): the two manuals, the cheat sheet, How Word Atlas Grew (both),
   the metadata, normalization and heat strip guides, and
   REPORT_STANDARD.md. README.md, IMPROVEMENTS.md, ATTRIBUTION.md and
   LICENSE stay beside the program (GitHub, the tests and
   atlas_report.py read them there). Open: atlas_usb.py carries only
   top-level files, so a USB drive will not carry the manuals from
   documentation/ until program_files is taught the folder. *Done 25
   Dec 2026:* atlas_files takes the files of ATLAS_PROGRAM_FOLDERS
   (documentation/, at any depth: the manuals and schemas/), and the
   drive's installer already copies subfolders; a drive carries 109
   files (was 74). The USB guard now checks that the manual and a
   schema reach the drive and that the manual is installed.
   *The word map in the window (15 Dec 2026).* atlas_map.py (main
   folder, reads word_map/word_map.db only) makes a page of the usual
   kind, a Report with Sections, for one book at one level: M1 Runs,
   M2 Intersections, M3 Crossroads verses, M4 Echoes to other books;
   every row carries its verses (King James references), so a click
   shows them in the verse pane. The page's notes say it counts the
   Hebrew by the corrected families, so a figure can differ from a
   book page. In the window: a new kind, Word map, at the foot of the
   page list with the 39 books under it, and a Word map level box
   above the list (5 key parts only ... 1 everything; opens at 4);
   changing the level shows the page again. Save as text writes
   reports/map/map_ruth_level4_report.txt to the standard. Command
   line: python atlas_map.py Ruth --level 3. A map page appears in
   about a second (a book page takes about 20). Word map is not in the
   top bar's Page box, so Go does not open one. Seen off screen on a
   copy: Ruth at level 4 gives 2 runs, 11 intersections, 12 crossroads
   verses, 3 echo links; the redeem and death row (5*) shows Ruth
   2:20, 4:6, then Hosea 13:14. Window and housekeeping tests as
   before. Not yet: the map in the Reader (it needs the map's tables
   in the pack), a map page for a verse, a word or a pair, and the
   pictures (book bands, the 39 by 39 grid).
   *The word map in the dossier (15 Dec 2026).* Andrew means to begin
   looking at complete sets, without rushing. atlas_query.dossier now
   adds the word map page of the book (atlas_map.book_page, level 3
   and up, DOSSIER_MAP_LEVEL) after the testament rows, for a book of
   the Hebrew Old Testament when the map is built; the Contents line
   says so and the page list points to it. It goes into the text only,
   not into results.db, since the Reader does not know this kind of
   page yet. New Testament dossiers are unchanged. On a copy: Ruth's
   brief dossier gains a page of 134 lines (5 runs, 26 intersections,
   29 crossroads verses, 34 echo links); the Jude dossier test passes.
   *The first 107 cuts settled (25 Dec 2026).* With cuts_both_ways.py's
   report in hand Claude went through all 107 again: 83 right as they
   stand, 11 with no effect either way (6, 33, 35, 43, 65, 66, 67, 80,
   85, 87, 96), 13 for a decision. Andrew accepted all eight changes,
   made in place in family_overrides.tsv with a dated note. Moved: 9
   okhlah "food" to akhal "eat" (H402 to H398); 29 chaluqqah
   "division" to chalaq "divide" (H2515 to H2505); 58 no'ar "youth" to
   na'ar "boy" (H5290 to H5288); 94 sho'er "gatekeeper" to sha'ar
   "gate" (H7778 to H8179); 106 ta'avah "longing" to ta'av "long for"
   (H8375 to H8373, new since the first look). Joined: 64 erom to arom,
   both "naked" (H5903 to H6174). Undone, as switches set off: 39
   moznayim "scales" back with azan "weigh" (cut-39-moznayim-scales),
   97 shamen "fat" back with shaman "grow fat" (cut-97-shamen-fat).
   On a copy: exactly 9 words change family (the eight and H3977, a
   second form of "scales"), 97 uses in all; total uses unchanged at
   299,592; no two-headed family; corrections 652, switches 16 on and
   6 off; the map's checks 31 of 31. Left as they are: 69 atsav "idol"
   and 77 par'ah "leaders; locks" (Andrew's call, none made). To look
   at: 53, why nechoshet "bronze" is not with nachush "bronze".
2. **Families for the whole atlas (waiting on 1).**  Whether families.tsv,
   once reviewed, should replace root_families in lxx.db (atlas_morph.py),
   since every page that counts by family would change.
3. **More books (next after 1).**  Hosea, Micah and Isaiah, to follow the
   "redeem from death" thread through the prophets; the pair padah
   "ransom" with mut (H6299:H4191), and ga'al with padah.
4. **Pairs found automatically.**  For every book, its strongest close
   pairs and where else they meet, as Ruth's ga'al and mut led to
   Hosea 13:14, without a pair having to be named.
5. **A proper test for pairs.**  Replace the plain "chance" figure with a
   test (Poisson or G2) and try several windows: 5 and 10 words, the
   verse, the chapter.  The G2 is in (map_rate, intersections_scan).
   *The windows compared (25 Dec 2026).* window_compare.py runs the
   map's pairs search on Ruth, Joel, Jonah, Hosea and Isaiah with word
   windows of 3, 5, 10, 15 and 20 words and with three units in place
   of a window (same verse, same chapter, a 10-verse stretch moving a
   verse at a time, the constellations' unit), on the same word table,
   families and rules. Report: reports/word_map/window_compare_report.txt;
   every pair and method in word_map/window_compare.tsv. Self-check: at
   10 words it gives the map's stored intersections exactly in all five
   books (a meeting is filed under the verse of the run's word, which
   decides the 2-verse floor). Pairs kept (Ruth / Isaiah): 3 words 15 /
   187, 5 words 26 / 274, 10 words 72 / 468, 15 words 101 / 673, 20 words
   125 / 934, verse 18 / 169, chapter 5 / 318, stretch 31 / 356. Each
   step of the window keeps about half to two thirds of the pairs of
   the next (agreement with 10 words 0.13 to 0.68); the units agree with
   10 words far less (0.00 to 0.32), so the two kinds find mostly
   different pairs. Word windows alone find tight sayings in one or two
   verses (Isaiah 28:10 line upon line, 12 meetings in 2 verses, which a
   unit floor of 3 units misses); units alone find words spread through
   a passage (Hosea: tirosh and yayin, rafa "heal" and chala "be sick").
   Redeem with death: kept at 10, 15 and 20 words (by the OT test: 20,
   33, 47 meetings against 7.7, 11.6, 15.5), never at 3 or 5 words or by
   any unit. The stretches overlap, so their G2 is worked on counts
   divided by 10; without that the stretch kept 9,316 pairs in Isaiah.
   The constellations' keyness is worked on the overlapping counts and
   is likely inflated in the same way: of Isaiah's 1,235 stored
   constellation pairs only 184 can be asked about here (1,027 have no
   strong run, 19 pair a run with a name, 5 fall in one family), and 64
   of those are found. Open: whether the map should keep 10 words, add a
   second window, or add the verse as a second test (to be settled by
   a blind reading sheet of pairs found only at 10 words, only by a
   unit, and by both, in Ruth, Hosea and Isaiah).
   *The constellations' keyness corrected (30 Dec 2026).* atlas_sets.py
   works G2 at the window scale on the counts divided by the windows'
   overlap (Units.overlap, how many windows hold an average verse: 9.46
   in Esther, about 10 in a long book). At the old floor of 10.8
   everywhere this left books almost bare (a book against itself 1,680
   of 25,677; Revelation and Hosea none; the Apriori rule drops every
   larger set whose pair fails), so Andrew chose MIN_KEYNESS by scope:
   10.8 (0.1%) over a testament, 3.84 (5%) in a book. Rerun into
   results.db under run 7: 35,831 sets (was 56,371): testament 11,273
   of 14,402, book against its testament 12,222 of 16,292, book
   against itself 12,336 of 25,677; of each scope's top 20 before, 67%
   are kept on average. Kept: Revelation's beginning, John and end (an
   inclusio; "word" no longer joins them), Deuteronomy's oxen, clean and
   unclean. Lost: Esther's 127 provinces (hundred, twenty; 17 windows in
   3 places, G2 2.4 against the book). The two tests that named them
   now ask for the triple at Revelation and for Esther's Jews with the
   kingdom against its testament. The Reader sees the new sets only
   with the next pack. The old results.db was backed up before the
   rerun (scratchpad, not kept).
6. **Common words.**  Section B leaves out words under a lift of 3 (amar
   "said" stood near everything).  Check whether a stop list or a
   weighting does better.
7. **Names.**  Use the three-state switch agreed 2026-11-14 (counted,
   shown but not counted, left out) in place of the present on/off.
8. **The Aramaic chapters** (Daniel 2-7, Ezra 4-7): count apart, or bridge
   to the Hebrew by the "corresponding to" links family_check.py reads.
9. **proximity.db.**  The word table, the family table and the pairs that
   pass the test, laid out so the Reader can show them without computing
   (the rule of 2026-10-20).
10. **English (later).**  The same measures on the King James and then the
    other translations, once the Hebrew is settled.
    *The translations as witnesses to the map's pairs: a trial (25 Dec
    2026).* variants_trial.py holds the stored intersections of Ruth and
    Hosea against the English translations, using Andrew's variant
    databases in ~/projects/echo_forward_translation (read only):
    variants_public.db for every difference from the King James (22
    translations, the Brenton Septuagint BST and the CPD among them) and
    database/variants.db for the Strong's number on each King James word
    (same word positions; all 10,139 replacements and deletions of the
    two books checked against them). Each meeting verse of each pair, in
    each translation that has the book (renderings_cache.db
    translation_books), is judged: holds (both words kept, or reworded
    with a known rendering: renderings_cache pairings, the variants'
    synonyms table, and renderings learned from the variants themselves,
    "the grave" to Sheol or Hades), unclear, loses (deleted), rewritten
    (80 in 100 of the verse replaced, usually other verse numbering);
    each word is judged in its own verse, since a meeting can cross a
    verse break. Report: reports/word_map/variants_trial_report.txt;
    every judgement in word_map/variants_trial.tsv. Result: 95 in 100 of
    the judgements hold in both books; 22 of Ruth's 72 pairs and 13 of
    Hosea's 52 hold in every translation and verse. The least firm are
    pairs in verses the translators recast (Ruth 2:16, glean and
    handfuls; Hosea 4:14). Redeem with death holds in all 23 at Hosea
    13:14 and in 20 of 22 at Ruth 4:5-6; Sheol with death in all 23 at
    Hosea 13:14 (BST: Hades). The Septuagint departs at a pair's words
    in 33 pair verses of Ruth and 75 of Hosea (50 of them whole verses,
    the Greek numbering), with real readings among them: BST has no
    "and dwelt with her mother in law" at Ruth 2:23, reads oil for corn
    at Hosea 7:14. Words added where the King James has none were traced
    to a likely family (225 suggested pairs in Ruth, 259 in Hosea), but
    most are translators' expansions ("new" beside new wine, "wounds"
    beside heal); those added by BST alone are worth a look, as they
    show the Septuagint's pluses (Ruth 1:14 Orpah "returned to her
    people", 1:6 "two" daughters-in-law, 2:21 "to her mother-in-law").
    Verdict so far: the translations confirm the Hebrew pairs and do not
    find new ones; the Septuagint is the one witness with readings of
    its own. Found on the way: the map's walk through the Old Testament
    does not stop at a book's end, so 2 meetings join the end of Ruth to
    1 Samuel 1:1 (left out here; to settle in intersections_scan.py).
    Andrew decided 25 Dec 2026 to pass on the English translations and
    the variants as a line of work; the Septuagint is to be translated
    afresh after the Echo-Forward Translation (notes:
    ~/projects/echo_forward_translation/LXX_TRANSLATION_NOTES.md).
    *Meetings kept within one book (25 Dec 2026).* The Old Testament
    walk of intersections_scan.py now stops at a book's end, and so do
    window_compare.py and word_repeat_experiment.py (close_meetings
    takes the book of each word). Words of two books stood side by side
    only in the word table's numbering: 59 of 230,153 meetings crossed a
    book (Ezekiel to Daniel 7, Judges to Ruth 6, Daniel to Hosea 4,
    Ecclesiastes to Proverbs 4 ...). Meetings across a chapter break
    (2,234) stay: a passage runs on across a chapter division. Map
    rebuilt: 13,414 intersections (was 13,416), 230,056 meetings. Two
    pairs passed only by the cross-book meetings and are gone: ohel
    "tent" with nasa "set out" in Numbers (OT G2 12.1 to under 10.8)
    and hevel "vanity" with asa "do" in Ecclesiastes (11.0). 73 pairs
    lost a meeting or a few; 12 intersection levels and 32 verse levels
    moved by a step; no run changed. All 31 checks hold; redeem with
    death still meets 20 times; window_compare.py's self-check still
    matches the map in all five books.
11. **Ties to earlier work.**  Constellations (sets of words that travel
    together), the structure trial (inclusio and chiasm), the Sense-roots
    idea, and Scripture Motifs: see what each can take from or give to
    this phase before building anything twice.

## Link check: testing a claimed link (added 2026-12-26)

These improvements have been added. They came out of checking the echo
tables of the Echo-Forward translation: some links rested on one common
word, and some lists left out verses that had both of the words claimed.
`echoes_scan.py` finds echoes; nothing tested one brought to it.

**Added:** `word_map/link_check.py` (needs `words.db`; changes nothing).

- Two verses in, a verdict out: NO SHARED WORDS, CLAIM NOT MET, COMMON
  WORDS ONLY, ONE WORD ONLY, RARE WORD, STRONG, FAIR or COMMON PHRASE.
- The shared word families, each with its Strong's number, Hebrew,
  transliteration and the number of verses it stands in.
- Whether the shared words stand together in the same order.
- Other verses that match as well or better, or that have all the
  claimed words.
- `--words` for the claimed words, `--file` for many links, `--report`
  for a report to the report standard (reports/word_map/).

**Limits:** Hebrew only; no Greek or New Testament links. The limits for
the verdicts (COMMON 1000, RARE 6, FAIR 30) are set at the top of the
script and are a first guess, to be tuned on more links.

**Open:** no test in test_atlas.py yet; not yet in the Word Atlas window.

## Future: link check in the word map and Word Atlas (noted 2026-12-26)

Not started. `map_build.py` does not run `link_check.py`; today it is run
by hand. Stages, in order:

1. **Use it by hand** on real links, and note each verdict you disagree
   with. `word_map/link_tests.txt` holds a first set.
2. **Tune the verdict rules** until they agree with your judgment on
   about 30 to 50 links. Known weakness: very common words (in over 1000
   verses) are ignored, even when several are shared and stand in order.
   Ruth 2:11 with Genesis 12:1 (father, land, kindred, go, say) rates
   only ONE WORD ONLY; Jonah 3:9 with Joel 2:14 (FAIR) may be rated low.
3. **Add it to `map_build.py`** after `echoes_scan.py`, so every echo
   link in word_map.db carries a verdict that can be filtered on. Not
   before stage 2: a weak rule would label every link in the map.
4. **Show the verdict in the Word Atlas window.**

**Separate, later:** stage 3 grades only links the map already has. The
map keeps rare words and phrases, so links made of common words are not
in it. Finding those needs a new scan, to be started once the rules are
trusted. Also open: a test for link_check.py in test_atlas.py.

## DONE

2026-10-03 the repository public with 0.10.37 pushed. 0.10.119 (2026-12-30) the word map joined to Word Atlas (word_map/: the corrected families, runs, intersections and echoes of the Hebrew, map pages in the window and in Hebrew dossiers, 31 known cases checked on every build), the report standard (atlas_report_head.py, reports/ by kind, .csv reports with their head as "# " lines), the manuals and database schemas in documentation/ and carried by the USB drive, cuts_both_ways.py (the first 107 family cuts tried kept and undone), and the constellations' keyness worked on the windows' overlap (5% floor in a book, 0.1% in a testament; 35,831 sets, was 56,371). 0.10.108 the USB window's fresh pack made by atlas_pack.py itself, and offered only for a newer run (Reader 0.3.19). 0.10.107 the USB drive carries Bible Search Lite and its bibles.db when ticked, and its installer installs it (Reader 0.3.18). 0.10.106 no button narrower than its label (the style's fixed minimum removed, fit_buttons), Rebuild atlas beside the Build box; the Reader's least width brought to about 770 pixels (Reader 0.3.17). 0.10.105 the Atlas tab's notes, section notes and footers wrap to the visible width of the page pane. 0.10.104 one run per pack (--latest-only the default, --all-runs to keep every run); atlas_results.py prune (keep the newest two runs, vacuum), suggested by the canon-wide rerun from the third run; ATTRIBUTION.md says the pack as a whole is non-commercial. 0.10.103 the sources table (results.db, the pack, schema_notes) from ATTRIBUTION.md, the adaptation wording in the OpenBible and Sefaria footers, the Septuagint's license confirmed; the Reader's About box shows the table (Reader 0.3.14). 0.10.102 the USB installer's install report (install_report.txt, installed_files.json, --check), a built Reader finding its source folder for the drive and its datasets kept off it; the Reader's updates from GitHub (Reader 0.3.13). 0.10.101 the heat strips in the results file: atlas_heat.py writes heat_strips, heat_windows and heat_spots on every run, run_heat.py --all draws every word list and a fifth report of every context and voice so it fills them for every book and strip, and Eval_data/ransom_rest_report.py reads its strip tables from them (the same windows as the run of 2026-10-18); schema_notes; atlas_pack.py carries the named passages and the King James text with its tags, packs no other file, and refuses a results file without schema_notes; book pages gain 7v and 7p from the grammar layer (atlas_morph.py, now run by the two builders; atlas_grammar.py); section 5's "deepest at" prints '.' for a word with no deepest chapter; two guards; the canon-wide rerun of the dossiers. 0.10.100 run_heat.py --all (every book). 0.10.99 run_heat.py --one (the four text reports in one file) and --no-svg. 0.10.98 run_heat.py's fourth report (heat_<book>_names); number labels by whole words and the Hebrew teens counted once; "divine" renamed "mercy and truth". 0.10.97 the word-list strips counted from lxx.db with the gloss rules (they agree with the trial spot for spot); spots sharing half a window joined. 0.10.96 atlas_heat.py --names (nations, persons, home, numbers; date and feast marks), --norm group and group:NAME, the four word-list strips with --families (atlas_feelings.py lists, metadata.db word_lists); the counting rules in atlas_pos.py, filled by the two builders; three guards. 0.10.95 test_atlas.py: a guard that pos_experiment.py's numbers and dates add up to the number words of every book (skipped when lxx.db has no filled pos column); no page changes. 0.10.94 build_tahot.py: the Aramaic function words that stand alone are stop words (825 tokens in Daniel 2 to 7, Ezra 4 to 7 and Jeremiah 10:11 had been stored as content words); no page reads the Hebrew text's stop flag yet, so no table changes (five book pages compared line for line); it takes `python3 build_tahot.py`, then `python3 atlas_pos.py`; the trial tools atlas_pos.py, pos_experiment.py and word_code_experiment.py came in beside it (see the parts of speech section). 0.10.93 the USB window's lines kept within the pane (the Choose button was pushed out of sight); bibles.db no longer offered for the drive. 0.10.92 atlas_source.py: Word Atlas's own Bible text taken out of bibles.db (the King James, its tags, the translations free of copyright), read first by every build and carried by the USB drive. 0.10.91 openbible_import.py, the cross references refreshed from the source (written in another session as 0.10.88 and joined to this line of work here). 0.10.90 a Reader bundle takes every program file in the Reader's folder, not a fixed list. 0.10.89 the drive's installer puts the Reader's dataset in the Reader's own datasets folder; the drive guard offline and without the disk flush. 0.10.88 the Workbench a tab of the window, the Reader's tools on its own Tools tab, and a USB drive that installs either program with its data on Windows or Linux (atlas_usb.py). 0.10.87 the idiom question sets the Greek-held rows apart and counts distinct echoes. 0.10.86 the divine name and shall folded in the translations matcher, the best pair named, the Greek-confirmed pairs out of the idiom tally, content words beside 'whole in Greek'. 0.10.85 atlas_dist.py and the Install menu: bundles for a new install of the Reader or of Word Atlas. 0.10.84 the Workbench, every command under one menu. 0.10.83 the translations numbered another way remapped by trial against TVTMS's Hebrew, Latin and Greek maps; the index built on 33 translations. 0.10.82 the reviewer's read of 0.10.81 (articles counted when shared, common-stock runs, 'cited, N roots' rows); the copyrighted translations excluded. 0.10.81 the rabbinic library's pairs as a second web (sefaria_links.py; the cited column and footers on 4 and 6; `atlas_results.py cited`). 0.10.80 the other English translations as witnesses to the English echoes (atlas_translations.py; translations and families columns on 4 and 4f; `atlas_results.py idiom`). 0.10.79 4f's 'whole in Greek', articles stepped over, root counts. 0.10.78 4f's three-way Greek test. 0.10.77 4f's listed four-word echoes; `atlas_results.py unlisted`, a results query that samples the unlisted echo rows for grading by hand. 0.10.76 listings counted once, 4 and 4e reconciled, three-word Greek runs on listed pairs. 0.10.75 the cross references as a check on the echo tables (listed column, footers, results question). 0.10.74 the packed file named after its run. 0.10.73 atlas_pack.py and the Word Atlas Reader (its own repository). 0.10.72 figure-like text columns right-aligned. 0.10.71 the window's double-click crash. 0.10.70 the results questions refined, the seams acted on, 7d's no-rest decline. 0.10.69 atlas_results.py. 0.10.68 the reporting module and the results database. 0.10.67 page lengths in the list, section list on cross-book pages. 0.10.66 contents by line in dossiers, section lists on book pages. 0.10.65 the cross-book control, the Rest-row Delta, five word counts mended. 0.10.64 cross-book sections. 0.10.63 test_atlas.py. 0.10.62 content-word grade, seams footer, lemma keys read in the tokens' form. 0.10.61 one-word gaps bridged in 4e. 0.10.60 4f. 0.10.59 build_gnt files words by King James verse; the unconfirmed footer from the echoes table. 0.10.58 the layer's first review (grade, unmapped Rahlfs verses, unconfirmed-by-Greek footer). 0.10.57 the Septuagint layer: 1e, 1f, 4e; the Compare page's refrains tie broken by the phrase. 0.10.56 the names test mended (first-word tail, en dash). 0.10.55 the TAHOT imported; 1c and 7d for the Old Testament. 0.10.54 the names test counted once; --time. 0.10.53 1d's run ceiling. 0.10.52 the canon-wide read's four fixes. 0.10.51 the Greek New Testament imported (build_gnt.py); tags
splits. 0.10.50 1d a language at a time for Daniel and Ezra. 0.10.49 a run figure for the once-here share. 0.10.48 1c and 1d refusals and the sibling caution. 0.10.47 nearest beyond the kind under 1c and 1d. 0.10.46 1d's run figures cached. 0.10.45 1d's run columns. 0.10.44 vocabulary richness (1d); Hebrews in parts. 0.10.43 the kind's own size yardsticks. 0.10.42 nine-in-ten yardsticks and a no-pronoun Delta. 0.10.41 cautions and a size yardstick on 1c and 7d; three more
letters in parts. 0.10.40 the function-word layer, 1c and 7d (New Testament). 0.10.39 section 7's leading words floored and ended early. 0.10.38 2 Corinthians, Galatians and Ephesians in parts. 0.10.37 Romans and 1 Corinthians in parts. 0.10.36 --quiet keeps a rowless section's note. 0.10.35 1b's occurrence floor scales with the book (one per 1,500
words, 3 to 5). 0.10.34 1b stops at a keyness floor (6.63); three occurrences for a
book under 2,000 words. 0.10.33 small book marked in 1 and 1b. 0.10.32 Job's parts and Elihu. 0.10.31 1b names unmeasured words apart. 0.10.30 a bilingual book measured a language at a time (1b, section
7); "(small kind)" on 1b. 2026-10-03 the Persian-period baseline group (Ezra, Nehemiah, Esther,
Daniel) in the catalogue's books table, with the reason in each row's
source note; History keeps nine books, Prophecy seventeen. 0.10.29 1b leaves Aramaic roots out of a Hebrew kind. 0.10.28 trimmed pages (--top, --only, --quiet); the lab appendix; this
list. 0.10.27 1b keeps its header with the reason when the baseline
cannot be measured. 0.10.26 dossier takes several books or all.
0.10.25 1b peers from the book's own testament; fallen words split
into common and displaced. 0.10.24 the Passage page. 0.10.23 section
1b from the catalogue's baseline groups. 0.10.22 Samuel's sections;
son-in-law. 0.10.21 joined in-law renderings. 0.10.20 Judges; 6b keeps
section-confined refrains. 0.10.19 Joshua and the Deuteronomistic
frame. 0.10.18 Exodus' sources. 0.10.17 Deuteronomy. 0.10.16 Numbers;
Compare pages from every division. 0.10.15 the English bridge between
languages (rebuild). 0.10.14 inference within the verse's language
(rebuild). 0.10.13 the Languages line; Language divisions for Daniel
and Ezra; Daniel dated to its setting. 0.10.12 and earlier: see the
manual's version history.
