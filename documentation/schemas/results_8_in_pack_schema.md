# Schema of results.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** The results: every page of every run as rows, the heat tables, the constellations, and notes on its own schema.  The Reader's dataset is packed from it.
- **File:** `word_atlas/reports/word_atlas_0.10.117_2026-10-27.wadb > results.db` (inside the program folders, in the newest .wadb pack)
- **Size:** 149.4 MB, last changed 2026-12-30 14:07
- **Written by:** atlas_query.py dossier all --results, atlas_heat.py, atlas_sets.py
- **Needed by:** Word Atlas; the Reader, as a .wadb pack
- **In git:** no, built

29 tables, 237 columns (237 with a note on their meaning), 16 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `cells` | 3,079,699 | 6 | Every cell of every table, one row per cell. |
| `disagreement_verses` | 31,102 | 19 | How far the English translations stand apart on each verse; sorted by excess it is the list of cruxes. |
| `footers` | 22,205 | 3 | The lines printed under a table. |
| `heat_spots` | 38,435 | 17 | The hot and cool spots of each strip: runs of windows past a line, joined when they share half a window, as the heat report lists them. |
| `heat_strips` | 102 | 6 | One row per heat strip and testament: what the strip measures, written by atlas_heat.py. |
| `heat_windows` | 3,041,694 | 11 | Every window's score on every strip a heat run drew: the numbers behind the strip charts. |
| `kjv_books` | 66 | 4 | The books of the King James text, copied from atlas_source.db when the file is packed. |
| `kjv_tags` | 351,804 | 5 | The Strong's numbers tagged on the King James words. |
| `kjv_verses` | 31,102 | 5 | The King James text, one row per verse, as Word Atlas builds on it. |
| `lexicon_forms` | 14,285 | 9 | Every Strong's number with its Hebrew or Greek word and a transliteration that says how it sounds (atlas_translit.py), printed after the number on the pages: hosts H6635 צָבָא tsava. The word is printed as the text has it (translit_text); the dictionary form (translit) stays here and shows on hover in the Reader. |
| `pages` | 2,191 | 6 | One row per page a run wrote: a book page, a chapter page, a word page and so on. |
| `passage_ranges` | 75 | 6 | The verse ranges of each named passage. |
| `passages` | 13 | 4 | The named passages of the catalogue (metadata.db), copied in when the file is packed. |
| `refs` | 841,002 | 3 | The verses behind a table row, as a click in the window opens them. |
| `renderings` | 160,167 | 7 | How each public domain English translation renders each Hebrew and Greek root, learned by aligning it with the King James verse by verse (atlas_renderings.py, IBM Model 1 read both ways) and borrowing the King James's Strong's tags.  Approximate: see renderings_translations.share. |
| `renderings_summary` | 61,459 | 8 | One row per root and translation: its leading rendering and how many words render it, so a translation's most varied and most uniform renderings can be found. |
| `renderings_translations` | 33 | 9 | The translations aligned, with the share of their content words tagged: the measure of how far to trust their renderings rows. |
| `runs` | 1 | 5 | One row per run of the program that wrote pages into this file. |
| `schema_notes` | 279 | 4 | This table: what every table and column of the file holds, in plain words. |
| `sections` | 24,728 | 9 | One row per table on a page. |
| `sources` | 9 | 6 | The outside datasets the figures rest on, with the license and the credit each asks for, copied from the table at the end of ATTRIBUTION.md in the Word Atlas folder. |
| `theme` | 1 | 16 | One row per theme: a hand-made set of verses that belong together (themes/*.json), copied from atlas.db, where atlas_themes.py loaded it. |
| `theme_problem` | 0 | 3 | References of a theme file the atlas could not place: reported, not counted. |
| `theme_strip` | 1,189 | 16 | Every theme's strip: one row per chapter of the canon in order, with the counts, the lift per chapter and the colour to draw, all worked out by the main program. |
| `theme_term` | 0 | 4 | A theme's companion terms, by Strong's number and root; not searched yet. |
| `theme_verse` | 225 | 13 | Every verse of every theme with its role, in canonical order. |
| `word_set_members` | 169,626 | 4 | Each root of each set, so every set holding one root can be found. |
| `word_set_windows` | 301,861 | 6 | The stretches of text behind each set: its units, joined where they follow one another, each a verse range to open. |
| `word_sets` | 56,371 | 23 | The constellations (atlas_sets.py): sets of two to five roots that occur together in one stretch of text far more often than their separate rates predict, found by the frequent itemset search; a set whose roots stand inside one formula in most of its units is kept as a phrase instead. |

## Table `cells`

Every cell of every table, one row per cell.

3,079,699 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER | key | The table (sections.section_id). |
| `row` | INTEGER | key | The row, from 0. |
| `col` | INTEGER | key | The column, from 0. |
| `column` | TEXT |  | The column's name. |
| `value` | TEXT |  | The cell exactly as the page prints it. |
| `number` | REAL |  | The cell as a number when it is one, for sums and sorting; empty otherwise. |

Indexes: `idx_cells_section`.

```sql
CREATE TABLE cells (
    section_id  INTEGER NOT NULL REFERENCES sections(section_id),
    row         INTEGER NOT NULL,
    col         INTEGER NOT NULL,
    column      TEXT NOT NULL,
    value       TEXT NOT NULL,           -- the cell as the page prints it
    number      REAL,                    -- the cell as a number, when it is one
    PRIMARY KEY (section_id, row, col)
)
```

## Table `disagreement_verses`

How far the English translations stand apart on each verse; sorted by excess it is the list of cruxes.

31,102 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `reference` | TEXT | key | The verse, as the King James numbers it. |
| `book` | TEXT |  | The book. |
| `chapter` | INTEGER |  | The chapter. |
| `verse` | INTEGER |  | The verse. |
| `mean_distance` | REAL |  | The mean, over every pair of translations having the verse, of one minus the share of content words they share (words compared through the alignment). |
| `excess` | REAL |  | The mean, over the same pairs, of each pair's distance on the verse less its mean distance over every verse both have: how much further apart than usual the translations stand here.  The cruxes are sorted by it.  Empty when fewer than three King James content words remain once names are set aside and no translation lacks the verse. |
| `present` | INTEGER |  | Translations having the verse. |
| `expected` | INTEGER |  | Translations having the book (half its verses or more). |
| `missing` | REAL |  | The share of the translations having the book that lack the verse; a verse merged into a neighbour, or lost in import, is not counted as lacking. |
| `merged` | INTEGER |  | Translations that hold the verse inside the verse before or after it (more than half of the King James verse's content words stand there): a difference of verse division, not an omission. |
| `merged_with` | TEXT |  | Each merged translation and the neighbour holding the verse, as translation>chapter:verse, separated by spaces. |
| `lost` | INTEGER |  | Translations whose own numbering tradition has the verse but whose source in atlas_source.db does not: lost in import, not absent from the edition, and so neither lacking nor merged. |
| `lost_in` | TEXT |  | Those translations, separated by spaces. |
| `names` | INTEGER |  | The King James's distinct proper names in the verse; names are set aside from the distance on the rule that bars them from the alignment. |
| `far_a` | TEXT |  | One of the two translations furthest apart on the verse. |
| `far_b` | TEXT |  | The other. |
| `far_distance` | REAL |  | Their distance (the pair furthest beyond its usual distance). |
| `outlier` | TEXT |  | The translation whose distances from the others on the verse stand furthest beyond its usual distances from them (empty with fewer than three translations). |
| `unique_words` | TEXT |  | Content words no two translations share, separated by spaces. |

Indexes: `idx_disagreement`.

```sql
CREATE TABLE disagreement_verses (
    reference    TEXT PRIMARY KEY,
    book         TEXT NOT NULL,
    chapter      INTEGER NOT NULL,
    verse        INTEGER NOT NULL,
    mean_distance REAL,                   -- mean Jaccard distance over every pair of translations having the verse
    excess       REAL,                    -- the same less each pair's mean distance over the Bible: the crux order
    present      INTEGER NOT NULL,        -- translations having the verse
    expected     INTEGER NOT NULL,        -- translations having the book
    missing      REAL NOT NULL,           -- the share lacking the verse (merged ones not counted)
    merged       INTEGER NOT NULL,        -- translations holding the verse inside a neighbour (verse division)
    merged_with  TEXT NOT NULL,           -- each as translation>neighbour verse ("JPS>3:33"), space-separated
    lost         INTEGER NOT NULL,        -- translations whose source lost the verse in import
    lost_in      TEXT NOT NULL,           -- those translations, space-separated
    names        INTEGER NOT NULL,        -- the King James's proper names in the verse, set aside from the distance
    far_a        TEXT NOT NULL,           -- the two translations furthest apart on it
    far_b        TEXT NOT NULL,
    far_distance REAL,
    outlier      TEXT NOT NULL,           -- the translation furthest beyond its usual distance from the rest
    unique_words TEXT NOT NULL            -- content words no two translations share, space-separated
)
```

## Table `footers`

The lines printed under a table.

22,205 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER |  | The table (sections.section_id). |
| `position` | INTEGER |  | The line's place, from 0. |
| `text` | TEXT |  | The line as printed. |

```sql
CREATE TABLE footers (
    section_id  INTEGER NOT NULL REFERENCES sections(section_id),
    position    INTEGER NOT NULL,
    text        TEXT NOT NULL
)
```

## Table `heat_spots`

The hot and cool spots of each strip: runs of windows past a line, joined when they share half a window, as the heat report lists them.

38,435 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT |  | The book. |
| `scale` | TEXT |  | As in heat_windows. |
| `norm` | TEXT |  | As in heat_windows. |
| `window_size` | INTEGER |  | As in heat_windows. |
| `strip` | TEXT |  | The strip (heat_strips.strip). |
| `line` | TEXT |  | spot: past the run's threshold, as the report lists them; near: past three quarters of it (z 1.5 when the threshold is 2), for 'near miss' readings. |
| `threshold` | REAL |  | The line the windows had to pass. |
| `hot` | INTEGER |  | 1 for a hot spot (above), 0 for a cool one (below). |
| `span` | TEXT |  | The verses from the first window's start to the last window's end, as printed. |
| `start_chapter` | INTEGER |  | The chapter where the spot begins. |
| `start_verse` | INTEGER |  | The verse where the spot begins. |
| `end_chapter` | INTEGER |  | The chapter where the spot ends. |
| `end_verse` | INTEGER |  | The verse where the spot ends. |
| `peak_z` | REAL |  | The score of the spot's strongest window. |
| `peak_shown` | TEXT |  | The peak as the report prints it, with its scale's own figure. |
| `peak_at` | TEXT |  | The middle verse of the strongest window. |
| `words` | TEXT |  | The words that lit the spot with their counts, as the report prints them: the hammered word, a family's categories and words, or a names or word-list strip's words. |

Indexes: `idx_heat_spots`.

```sql
CREATE TABLE heat_spots (
    book          TEXT NOT NULL,
    scale         TEXT NOT NULL,
    norm          TEXT NOT NULL,
    window_size   INTEGER NOT NULL,
    strip         TEXT NOT NULL,
    line          TEXT NOT NULL,         -- 'spot' at the run's threshold, 'near' at three quarters of it
    threshold     REAL NOT NULL,         -- the line in z-like units
    hot           INTEGER NOT NULL,      -- 1 for a hot spot, 0 for a cool one
    span          TEXT NOT NULL,         -- the verse range as the report prints it: 'Genesis 23:7-24:2'
    start_chapter INTEGER NOT NULL,
    start_verse   INTEGER NOT NULL,
    end_chapter   INTEGER NOT NULL,
    end_verse     INTEGER NOT NULL,
    peak_z        REAL NOT NULL,         -- the highest (or, cool, the lowest) window's score
    peak_shown    TEXT NOT NULL,         -- the peak as the report prints it: 'z +3.29'
    peak_at       TEXT NOT NULL,         -- the middle verse of the peak window: '23:12'
    words         TEXT NOT NULL DEFAULT ''  -- the words that lit it, with their counts, as the report prints them
)
```

## Table `heat_strips`

One row per heat strip and testament: what the strip measures, written by atlas_heat.py.

102 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `strip` | TEXT | key | The strip's name as the heat report heads it. |
| `testament` | TEXT | key | The testament whose books the strip is drawn for: Old or New. |
| `kind` | TEXT |  | measure, feeling, feeling family, word list, names, context (what a passage is about) or voice (who speaks to whom). |
| `description` | TEXT |  | One sentence saying what the strip measures. |
| `roots` | TEXT |  | For a word-list strip, its roots with their plain words, one per line, copied from metadata.db's word_lists when the run was made; empty for other strips. |
| `updated` | TEXT |  | When a run last wrote the row. |

```sql
CREATE TABLE heat_strips (
    strip       TEXT NOT NULL,           -- the strip's name as the report heads it: density, emotion, ransom, persons
    testament   TEXT NOT NULL,           -- Old or New: the testament whose books it is drawn for
    kind        TEXT NOT NULL,           -- measure, feeling, feeling family, word list, names, context, voice
    description TEXT NOT NULL,           -- one sentence saying what it measures
    roots       TEXT NOT NULL DEFAULT '',-- a word list's roots with their plain words, one 'H3701 silver' per line
    updated     TEXT NOT NULL,           -- when a run last wrote it
    PRIMARY KEY (strip, testament)
)
```

## Table `heat_windows`

Every window's score on every strip a heat run drew: the numbers behind the strip charts.

3,041,694 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT | key | The book. |
| `scale` | TEXT | key | How the score was measured: z (distance from ordinary in spreads), percentile or g2 (log-likelihood); all three are stored in the same z-like units. |
| `norm` | TEXT | key | What 'ordinary' was: bible (every book of the same language), book (the book itself), group (the other books of its kind) or group:NAME. |
| `window_size` | INTEGER | key | Verses in each window. |
| `strip` | TEXT | key | The strip (heat_strips.strip). |
| `position` | INTEGER | key | The window's place in the book, from 0; the window moves one verse at a time. |
| `start_chapter` | INTEGER |  | The chapter of the window's first verse. |
| `start_verse` | INTEGER |  | The window's first verse. |
| `end_chapter` | INTEGER |  | The chapter of the window's last verse. |
| `end_verse` | INTEGER |  | The window's last verse. |
| `z` | REAL |  | The window's score: 0 is ordinary, +2 far above (about the top 2.3%), -2 far below. |

```sql
CREATE TABLE heat_windows (
    book          TEXT NOT NULL,
    scale         TEXT NOT NULL,         -- z, percentile or g2 (atlas_heat.py --scale)
    norm          TEXT NOT NULL,         -- what ordinary is: bible, book, group or group:NAME (--norm)
    window_size   INTEGER NOT NULL,      -- verses per window (--window)
    strip         TEXT NOT NULL,
    position      INTEGER NOT NULL,      -- the window's place in the book, from 0
    start_chapter INTEGER NOT NULL,
    start_verse   INTEGER NOT NULL,
    end_chapter   INTEGER NOT NULL,
    end_verse     INTEGER NOT NULL,
    z             REAL NOT NULL,         -- the window's score in z-like units
    PRIMARY KEY (book, scale, norm, window_size, strip, position)
) WITHOUT ROWID
```

## Table `kjv_books`

The books of the King James text, copied from atlas_source.db when the file is packed.

66 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_num` | INTEGER | key | The book's number: 1 is Genesis, 66 Revelation. |
| `name` | TEXT |  | The book's name. |
| `abbreviation` | TEXT |  | Its short name. |
| `testament` | TEXT |  | Old or New. |

```sql
CREATE TABLE kjv_books (
    book_num    INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    abbreviation TEXT NOT NULL,
    testament   TEXT NOT NULL
)
```

## Table `kjv_tags`

The Strong's numbers tagged on the King James words.

351,804 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER |  | The verse (kjv_verses.verse_id). |
| `position` | INTEGER |  | The word's place in the verse. |
| `strongs` | TEXT |  | The Strong's number: H3701, G3056. |
| `morphology` | TEXT |  | The tag's grammar code, where the source gives one. |
| `word` | TEXT |  | The English word or words the number is tagged on. |

Indexes: `idx_kjv_tags`.

```sql
CREATE TABLE kjv_tags (
    verse_id    INTEGER NOT NULL,
    position    INTEGER NOT NULL,
    strongs     TEXT NOT NULL,
    morphology  TEXT,
    word        TEXT
)
```

## Table `kjv_verses`

The King James text, one row per verse, as Word Atlas builds on it.

31,102 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER | key | The verse's number in atlas_source.db (kjv_tags.verse_id). |
| `book_num` | INTEGER |  | The book (kjv_books.book_num). |
| `chapter` | INTEGER |  | The chapter. |
| `verse` | INTEGER |  | The verse. |
| `text` | TEXT |  | The verse's text. |

Indexes: `idx_kjv_verses`.

```sql
CREATE TABLE kjv_verses (
    verse_id    INTEGER PRIMARY KEY,
    book_num    INTEGER NOT NULL,
    chapter     INTEGER NOT NULL,
    verse       INTEGER NOT NULL,
    text        TEXT NOT NULL
)
```

## Table `lexicon_forms`

Every Strong's number with its Hebrew or Greek word and a transliteration that says how it sounds (atlas_translit.py), printed after the number on the pages: hosts H6635 צָבָא tsava. The word is printed as the text has it (translit_text); the dictionary form (translit) stays here and shows on hover in the Reader.

14,285 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `strongs` | TEXT | key | The Strong's number. |
| `script` | TEXT |  | The word in its own script: the tagged text's dictionary form (TAHOT, the Greek New Testament or the Septuagint) where the number occurs in it, Strong's dictionary's otherwise; pointed or accented, cantillation off. |
| `translit` | TEXT |  | The dictionary form transliterated: the SBL general purpose scheme with modern pronunciation, made by rule from the pointed word (kh, ts, v without dagesh, silent alef and ayin); the divine name YHWH. For a word beginning with bet, kaf or pe it carries the dagesh and so begins with b, k or p (bohu for H922); see translit_text for the form the text has. |
| `translit_long` | TEXT |  | The dictionary form with the long vowels marked (ā ē ī ō ū). |
| `language` | TEXT |  | Hebrew, Aramaic or Greek. |
| `source` | TEXT |  | Where the word was taken from: TAHOT, GNT, LXX or lexicon. |
| `translit_text` | TEXT |  | The word as it stands in the text, its prefixes removed; a word that always follows a vowel may begin with v, kh or f where a dictionary gives b, k or p. The dictionary form is one hover away (translit). Only for nouns, adjectives and names, counted in TAHOT: the commonest form of the word, or the dictionary form where it occurs and holds a fifth of the contest; constructs and words whose suffix the tagging marks count as the dictionary form; it differs from the dictionary form only by the dagesh or a plural, and not when it would hold under a tenth of the word's words in fewer than 20. The same as translit for a verb, a particle, Greek, the divine name and a number the text lacks. |
| `attested_share` | REAL |  | The share of the number's occurrences that the printed form holds (constructs and suffixed stems counted with the dictionary form), so a reader can see how settled the form is; a low share (panim, 2 percent) means the text seldom has the word in that shape. Blank for Greek, a verb, the divine name and a number with no word to compare. |
| `script_text` | TEXT |  | The Hebrew letters that follow translit_text: the commonest spelling of the words that make the printed form (בֹהוּ without the dagesh beside vohu). Empty where the printed form is the dictionary's, whose letters are script. |

```sql
CREATE TABLE lexicon_forms (
    strongs       TEXT PRIMARY KEY,       -- the Strong's number, H6635
    script        TEXT NOT NULL,          -- the word in Hebrew or Greek, pointed or accented, cantillation off
    translit      TEXT NOT NULL,          -- the transliteration printed: tsava
    translit_long TEXT NOT NULL,          -- with the long vowels marked: tsāvā
    language      TEXT NOT NULL,          -- Hebrew, Aramaic or Greek
    source        TEXT NOT NULL,          -- TAHOT, GNT, LXX or lexicon
    translit_text TEXT NOT NULL,          -- the word as it stands in the text, prefixes removed: vohu (translit: bohu)
    attested_share REAL,                  -- the share of the occurrences the printed form holds; blank where not counted
    script_text   TEXT NOT NULL DEFAULT '' -- the Hebrew letters that follow translit_text: בֹהוּ (script: בֹּהוּ)
)
```

## Table `pages`

One row per page a run wrote: a book page, a chapter page, a word page and so on.

2,191 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `page_id` | INTEGER | key | The page's number. |
| `run_id` | INTEGER |  | The run that wrote it (runs.run_id). |
| `name` | TEXT |  | The page's file-safe name, as reports/<name>.txt would have it. |
| `title` | TEXT |  | The page's title as printed at its head. |
| `kind` | TEXT |  | Book, Chapter, Section, Passage, Word, Kin, Testament, Compare or Theme. |
| `notes` | TEXT |  | The lines printed under the title, one per line. |

Indexes: `idx_pages_run`.

```sql
CREATE TABLE pages (
    page_id     INTEGER PRIMARY KEY,
    run_id      INTEGER NOT NULL REFERENCES runs(run_id),
    name        TEXT NOT NULL,           -- the report's file-safe name
    title       TEXT NOT NULL,
    kind        TEXT NOT NULL,           -- Book, Chapter, Section, Passage, Word, Kin, Testament, Compare
    notes       TEXT NOT NULL DEFAULT ''
)
```

## Table `passage_ranges`

The verse ranges of each named passage.

75 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `passage_id` | INTEGER |  | The passage (passages.passage_id). |
| `book_num` | INTEGER |  | The book: 1 is Genesis, 66 Revelation. |
| `chapter_start` | INTEGER |  | The range's first chapter. |
| `verse_start` | INTEGER |  | The range's first verse. |
| `chapter_end` | INTEGER |  | The range's last chapter. |
| `verse_end` | INTEGER |  | The range's last verse. |

```sql
CREATE TABLE passage_ranges (
    passage_id    INTEGER NOT NULL REFERENCES passages(passage_id),
    book_num      INTEGER NOT NULL,
    chapter_start INTEGER NOT NULL,
    verse_start   INTEGER NOT NULL,
    chapter_end   INTEGER NOT NULL,
    verse_end     INTEGER NOT NULL
)
```

## Table `passages`

The named passages of the catalogue (metadata.db), copied in when the file is packed.

13 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `passage_id` | INTEGER | key | The passage's number. |
| `name` | TEXT |  | Its name: Harlot city, Ransom and rest. |
| `description` | TEXT |  | What it is. |
| `source_note` | TEXT |  | Where its ranges come from. |

```sql
CREATE TABLE passages (
    passage_id  INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT '',
    source_note TEXT NOT NULL DEFAULT ''
)
```

## Table `refs`

The verses behind a table row, as a click in the window opens them.

841,002 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER |  | The table (sections.section_id). |
| `row` | INTEGER |  | The row, from 0. |
| `reference` | TEXT |  | A verse reference: 'Genesis 23:7'. |

Indexes: `idx_refs_section`.

```sql
CREATE TABLE refs (
    section_id  INTEGER NOT NULL REFERENCES sections(section_id),
    row         INTEGER NOT NULL,
    reference   TEXT NOT NULL            -- a verse behind the row, as the page keeps it for the click
)
```

## Table `renderings`

How each public domain English translation renders each Hebrew and Greek root, learned by aligning it with the King James verse by verse (atlas_renderings.py, IBM Model 1 read both ways) and borrowing the King James's Strong's tags.  Approximate: see renderings_translations.share.

160,167 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT |  | The Strong's number. |
| `word` | TEXT |  | The King James's commonest spelling of the root, for reading. |
| `translation` | TEXT |  | The translation (renderings_translations.translation). |
| `rendering` | TEXT |  | A word the translation uses for the root, as it spells it; '(other)' holds the renderings used fewer than three times. |
| `count` | INTEGER |  | The root's tagged occurrences in the translation rendered so. |
| `share` | REAL |  | count over the root's tagged occurrences in the translation; a root's rows in one translation sum to one. |
| `testament` | TEXT |  | Old for a Hebrew root, New for a Greek one. |

Indexes: `idx_renderings_root`, `idx_renderings_word`.

```sql
CREATE TABLE renderings (
    root        TEXT NOT NULL,            -- the Strong's number
    word        TEXT NOT NULL,            -- the King James's commonest spelling of it, for reading
    translation TEXT NOT NULL,            -- the translation's abbreviation (ASV, YLT ...)
    rendering   TEXT NOT NULL,            -- the word the translation uses for it, as spelled; '(other)' for the rest
    count       INTEGER NOT NULL,         -- tagged occurrences of the root rendered so
    share       REAL NOT NULL,            -- count / the root's tagged occurrences in the translation
    testament   TEXT NOT NULL             -- Old (a Hebrew root) or New (a Greek root)
)
```

## Table `renderings_summary`

One row per root and translation: its leading rendering and how many words render it, so a translation's most varied and most uniform renderings can be found.

61,459 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT |  | The Strong's number. |
| `translation` | TEXT |  | The translation. |
| `leading` | TEXT |  | Its commonest rendering of the root. |
| `share` | REAL |  | The leading rendering's share of the root's tagged occurrences. |
| `distinct_renderings` | INTEGER |  | How many different renderings, as printed, render the root in it. |
| `renderings_folded` | INTEGER |  | The same with each rendering folded to its word by the atlas's spelling table and stemmer (dwelt, dwell and dwelleth one): how many different words render the root. |
| `tagged` | INTEGER |  | The root's tagged occurrences in the translation. |
| `testament` | TEXT |  | Old or New. |

Indexes: `idx_renderings_summary`.

```sql
CREATE TABLE renderings_summary (
    root        TEXT NOT NULL,
    translation TEXT NOT NULL,
    leading     TEXT NOT NULL,            -- the translation's commonest rendering of the root
    share       REAL NOT NULL,            -- its share
    distinct_renderings INTEGER NOT NULL, -- how many different spellings render the root
    renderings_folded INTEGER NOT NULL,   -- how many different words, endings and spellings folded
    tagged      INTEGER NOT NULL,         -- the root's tagged occurrences in the translation
    testament   TEXT NOT NULL
)
```

## Table `renderings_translations`

The translations aligned, with the share of their content words tagged: the measure of how far to trust their renderings rows.

33 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `translation` | TEXT | key | Its abbreviation. |
| `title` | TEXT |  | Its name. |
| `year` | INTEGER |  | Its date (metadata.db translation_families). |
| `verses` | INTEGER |  | The verses it has. |
| `words` | INTEGER |  | Its content words, the stop words set aside. |
| `tagged` | INTEGER |  | Of them, those given a Strong's number through the alignment. |
| `share` | REAL |  | tagged / words. |
| `pairs` | INTEGER |  | Its trusted pairings with the King James's words (both directions, two verses, no proper name with a common word). |
| `made` | TEXT |  | When it was aligned. |

```sql
CREATE TABLE renderings_translations (
    translation TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    year        INTEGER,
    verses      INTEGER NOT NULL,         -- verses it has
    words       INTEGER NOT NULL,         -- its content words (stop words set aside)
    tagged      INTEGER NOT NULL,         -- of them, those given a Strong's number through the alignment
    share       REAL NOT NULL,            -- tagged / words: how far to trust its rows
    pairs       INTEGER NOT NULL,         -- trusted pairings with the King James's words
    made        TEXT NOT NULL
)
```

## Table `runs`

One row per run of the program that wrote pages into this file.

1 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `run_id` | INTEGER | key | The run's number. |
| `version` | TEXT |  | The Word Atlas version that made the run. |
| `build` | TEXT |  | The atlas's build line: its label, when it was built, how roots were counted. |
| `started` | TEXT |  | When the run began. |
| `note` | TEXT |  | What the run was, as given when it began (dossier all, a test). |

```sql
CREATE TABLE runs (
    run_id      INTEGER PRIMARY KEY,
    version     TEXT NOT NULL,           -- the program version
    build       TEXT NOT NULL,           -- the atlas's build line
    started     TEXT NOT NULL,           -- when the run began
    note        TEXT NOT NULL DEFAULT ''
)
```

## Table `schema_notes`

This table: what every table and column of the file holds, in plain words.

279 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `table_name` | TEXT | key | The table. |
| `column_name` | TEXT | key | The column, or empty for the table as a whole. |
| `meaning` | TEXT |  | What it holds. |
| `units` | TEXT |  | Its units. |

```sql
CREATE TABLE schema_notes (
    table_name  TEXT NOT NULL,
    column_name TEXT NOT NULL,           -- '' for a line about the table as a whole
    meaning     TEXT NOT NULL,           -- what it holds, in plain words
    units       TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (table_name, column_name)
)
```

## Table `sections`

One row per table on a page.

24,728 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `section_id` | INTEGER | key | The table's number. |
| `page_id` | INTEGER |  | The page it is on (pages.page_id). |
| `position` | INTEGER |  | Its place on the page, from 0. |
| `number` | TEXT |  | The section number as printed: 1, 1a, 4e, 7.2d, 7v. |
| `title` | TEXT |  | The section's title as printed. |
| `note` | TEXT |  | The note under the title: what the table is and how to read it, or why it declined. |
| `kind` | TEXT |  | How a display draws it: table, heatmap, bars, scatter or strip (a theme's strip). |
| `columns` | TEXT |  | The column names, separated by tabs. |
| `n_rows` | INTEGER |  | How many rows the table has. |

Indexes: `idx_sections_page`.

```sql
CREATE TABLE sections (
    section_id  INTEGER PRIMARY KEY,
    page_id     INTEGER NOT NULL REFERENCES pages(page_id),
    position    INTEGER NOT NULL,        -- the section's place on the page
    number      TEXT NOT NULL,           -- 1, 1a, 4e, 7.2d
    title       TEXT NOT NULL,
    note        TEXT NOT NULL DEFAULT '',
    kind        TEXT NOT NULL DEFAULT 'table',
    columns     TEXT NOT NULL,           -- the column names, tab-separated
    n_rows      INTEGER NOT NULL
)
```

## Table `sources`

The outside datasets the figures rest on, with the license and the credit each asks for, copied from the table at the end of ATTRIBUTION.md in the Word Atlas folder.

9 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `position` | INTEGER | key | The row's place in that table. |
| `name` | TEXT |  | The dataset. |
| `supplies` | TEXT |  | What it supplies to the atlas: a text, a column, a table, a footer. |
| `license` | TEXT |  | The license it is used under. |
| `credit` | TEXT |  | The credit line it asks for, to be given with any figure resting on it. |
| `adapted` | TEXT |  | Whether the atlas's figures are an adaptation of it (counts, reduced tables, derived pairs or maps): 'yes' and what was made, or 'no' and why not. |

```sql
CREATE TABLE sources (
    position    INTEGER PRIMARY KEY,     -- the row's place in ATTRIBUTION.md's table
    name        TEXT NOT NULL,           -- the dataset
    supplies    TEXT NOT NULL,           -- what it supplies to the atlas
    license     TEXT NOT NULL,           -- the license it is used under
    credit      TEXT NOT NULL,           -- the credit line it asks for
    adapted     TEXT NOT NULL            -- 'yes: what was made' or 'no: why not'
)
```

## Table `theme`

One row per theme: a hand-made set of verses that belong together (themes/*.json), copied from atlas.db, where atlas_themes.py loaded it.

1 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT |  | The theme's short id (land_inheritance). |
| `name` | TEXT |  | The name the pages show (Land and inheritance). |
| `created` | TEXT |  | When the theme file was made. |
| `source_file` | TEXT |  | The verse list the theme was imported from. |
| `require_patterns` | TEXT |  | The patterns every core verse holds, as a JSON list of regular expressions. |
| `home` | TEXT |  | The home range as the file gives it: empty for the whole Bible, Old, New, books or passage:NAME. |
| `home_label` | TEXT |  | The home range in words. |
| `cushion` | REAL |  | The cushion of the lift per chapter (2, as atlas_lift.py). |
| `notes` | TEXT |  | The theme's own notes. |
| `file` | TEXT |  | The theme file in themes/. |
| `loaded` | TEXT |  | When it was loaded into atlas.db. |
| `build` | TEXT |  | The build it was loaded into: its label and date. |
| `n_core` | INT |  | Its core verses. |
| `n_borderline` | INT |  | Its borderline verses. |
| `n_excluded` | INT |  | Its excluded verses. |
| `n_chapters` | INT |  | The chapters holding a counted verse. |

```sql
CREATE TABLE theme(
  theme_id TEXT,
  name TEXT,
  created TEXT,
  source_file TEXT,
  require_patterns TEXT,
  home TEXT,
  home_label TEXT,
  cushion REAL,
  notes TEXT,
  file TEXT,
  loaded TEXT,
  build TEXT,
  n_core INT,
  n_borderline INT,
  n_excluded INT,
  n_chapters INT
)
```

## Table `theme_problem`

References of a theme file the atlas could not place: reported, not counted.

0 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT |  | The theme. |
| `reference` | TEXT |  | The reference as the theme file has it. |
| `problem` | TEXT |  | Why it could not be placed. |

```sql
CREATE TABLE theme_problem(
  theme_id TEXT,
  reference TEXT,
  problem TEXT
)
```

## Table `theme_strip`

Every theme's strip: one row per chapter of the canon in order, with the counts, the lift per chapter and the colour to draw, all worked out by the main program.

1,189 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT |  | The theme (theme.theme_id). |
| `position` | INT |  | The chapter's place in canonical order: 0 is Genesis 1, 1188 Revelation 22. |
| `book` | TEXT |  | The book. |
| `chapter` | INT |  | The chapter. |
| `chapter_verses` | INT |  | The verses of the chapter. |
| `in_home` | INT |  | 1 when the chapter is in the theme's home range, 0 when not (drawn grey). |
| `core` | INT |  | The theme's core verses in the chapter. |
| `all_verses` | INT |  | Core plus borderline verses in the chapter. |
| `expected_core` | REAL |  | The core verses the chapter would hold by chance: the theme's core verses in the home range times the chapter's share of its verses. |
| `expected_all` | REAL |  | The same for core plus borderline. |
| `lift_core` | REAL |  | The lift per chapter: (core + cushion) / (expected_core + cushion); 1.0 is ordinary. |
| `lift_all` | REAL |  | The same for core plus borderline. |
| `section` | TEXT |  | The chapter's section of its book (atlas_sections.py); empty when the book has none. |
| `section_start` | INT |  | 1 when a section of the book begins at this chapter. |
| `colour_core` | TEXT |  | The cell's colour for core verses, ready to draw: grey outside the home range, plain for none, else blue through grey to red by the lift. |
| `colour_all` | TEXT |  | The same for core plus borderline. |

Indexes: `idx_theme_strip`.

```sql
CREATE TABLE theme_strip(
  theme_id TEXT,
  position INT,
  book TEXT,
  chapter INT,
  chapter_verses INT,
  in_home INT,
  core INT,
  all_verses INT,
  expected_core REAL,
  expected_all REAL,
  lift_core REAL,
  lift_all REAL,
  section TEXT,
  section_start INT,
  colour_core TEXT,
  colour_all TEXT
)
```

## Table `theme_term`

A theme's companion terms, by Strong's number and root; not searched yet.

0 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT |  | The theme. |
| `strongs` | TEXT |  | The Strong's number (H5159, G2817). |
| `root` | TEXT |  | The root, where it is not a Strong's number. |
| `note` | TEXT |  | A note on the term. |

```sql
CREATE TABLE theme_term(
  theme_id TEXT,
  strongs TEXT,
  root TEXT,
  note TEXT
)
```

## Table `theme_verse`

Every verse of every theme with its role, in canonical order.

225 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT |  | The theme (theme.theme_id). |
| `book` | TEXT |  | The book. |
| `chapter` | INT |  | The chapter. |
| `verse` | INT |  | The verse. |
| `reference` | TEXT |  | The reference as the theme file has it (Deu 4:1). |
| `verse_id` | INT |  | The atlas verse it was matched to; empty when the atlas does not hold it. |
| `role` | TEXT |  | core (the theme is about it), borderline (matches but stands apart) or excluded (a false match, never counted). |
| `reason` | TEXT |  | Why a verse is borderline or excluded. |
| `source_refs` | TEXT |  | The references as the verse list wrote them, a JSON list. |
| `texts` | TEXT |  | The texts the verse list gave, a JSON list. |
| `position` | INT |  | The verse's place in canonical order within its theme, from 0. |
| `text` | TEXT |  | The King James text of the verse as the atlas holds it. |
| `as_written` | TEXT |  | The references as written, when the list used another numbering. |

Indexes: `idx_theme_verse`.

```sql
CREATE TABLE theme_verse(
  theme_id TEXT,
  book TEXT,
  chapter INT,
  verse INT,
  reference TEXT,
  verse_id INT,
  role TEXT,
  reason TEXT,
  source_refs TEXT,
  texts TEXT,
  position INT,
  text TEXT,
  as_written TEXT
)
```

## Table `word_set_members`

Each root of each set, so every set holding one root can be found.

169,626 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `set_id` | INTEGER |  | The set (word_sets.set_id). |
| `root` | TEXT |  | The Strong's number. |
| `word` | TEXT |  | Its commonest King James spelling. |
| `position` | INTEGER |  | Its place in the set, from 0, in canonical order. |

Indexes: `idx_word_set_members_root`.

```sql
CREATE TABLE word_set_members (
    set_id   INTEGER NOT NULL REFERENCES word_sets(set_id),
    root     TEXT NOT NULL,
    word     TEXT NOT NULL,
    position INTEGER NOT NULL
)
```

## Table `word_set_windows`

The stretches of text behind each set: its units, joined where they follow one another, each a verse range to open.

301,861 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `set_id` | INTEGER |  | The set (word_sets.set_id). |
| `book` | TEXT |  | The book. |
| `start_chapter` | INTEGER |  | The chapter of the stretch's first verse. |
| `start_verse` | INTEGER |  | The stretch's first verse. |
| `end_chapter` | INTEGER |  | The chapter of its last verse. |
| `end_verse` | INTEGER |  | Its last verse. |

Indexes: `idx_word_set_windows_set`.

```sql
CREATE TABLE word_set_windows (
    set_id        INTEGER NOT NULL REFERENCES word_sets(set_id),
    book          TEXT NOT NULL,
    start_chapter INTEGER NOT NULL,
    start_verse   INTEGER NOT NULL,
    end_chapter   INTEGER NOT NULL,
    end_verse     INTEGER NOT NULL
)
```

## Table `word_sets`

The constellations (atlas_sets.py): sets of two to five roots that occur together in one stretch of text far more often than their separate rates predict, found by the frequent itemset search; a set whose roots stand inside one formula in most of its units is kept as a phrase instead.

56,371 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `set_id` | INTEGER | key | The set's number. |
| `run_id` | INTEGER |  | The run it was written under (runs.run_id). |
| `scope` | TEXT |  | Where it was searched: Old, New, or a book. |
| `norm` | TEXT |  | What the expected count is measured against: book (the book's own windows) or testament (the testament's rates, so a book's pervasive words can stand out); a testament's own sets have norm testament. |
| `scale` | TEXT |  | The unit of co-occurrence: window (verses moving one at a time inside a book), verse or chapter. |
| `window_size` | INTEGER |  | Verses per window; 1 at the verse scale, 0 at the chapter scale. |
| `size` | INTEGER |  | How many roots the set holds. |
| `roots` | TEXT |  | Its Strong's numbers in canonical order, separated by spaces. |
| `words` | TEXT |  | Their commonest King James spellings, for reading. |
| `support` | INTEGER |  | The units the set occurs in: every one of its roots has a token there. |
| `stretches` | INTEGER |  | Those units joined where they follow one another or overlap: the separate places the set gathers (a ten-verse window moving a verse at a time counts one place up to ten times in support). |
| `expected` | REAL |  | The support if the roots fell independently: units times the product of each root's share of the units. |
| `lift` | REAL |  | support / expected.  Against the book itself the expected count is the units times the product of each root's share; the floor grows with the size: 3 for pairs, 10 for triples, 30 for four and five.  Against the testament it is the set's concentration in the book (expected = the book's units times the set's testament rate), at least 3. |
| `keyness` | REAL |  | Dunning's G2 of support against expected; at least 10.8. |
| `phrase_units` | INTEGER |  | Units in which all the roots stand inside one formula run. |
| `frame_units` | INTEGER |  | Units in which the roots come in one same order within twelve content words (stop words not counted). |
| `in_order` | REAL |  | frame_units / support: the share of the set's units in which its roots keep one order. |
| `kind` | TEXT |  | phrase (inside one formula run in more than half its units), frame (three roots or more, not a phrase, and in one same order within twelve content words in more than half: a formula with gaps), or constellation (a pair in order stays one). |
| `closed` | INTEGER |  | 1 when no larger kept set has the same support; a set with 0 says nothing its larger set does not. |
| `folds` | INTEGER |  | For a closed set, how many smaller sets of the same support fold under it. |
| `parent` | INTEGER |  | For a set that is not closed, the closed set it folds under (word_sets.set_id); empty for a closed set. |
| `span` | INTEGER |  | Chapters from the start of the set's first stretch to the end of its last. |
| `inclusio` | INTEGER |  | 1 when, in a book, every stretch lies in the first or last 15% of its chapters, with one at each end: a frame found by counting. |

Indexes: `idx_word_sets_scope`.

```sql
CREATE TABLE word_sets (
    set_id       INTEGER PRIMARY KEY,
    run_id       INTEGER,                 -- the run it was written under (runs.run_id)
    scope        TEXT NOT NULL,           -- Old, New, or a book name
    norm         TEXT NOT NULL,           -- book (against the book itself) or testament (against its testament)
    scale        TEXT NOT NULL,           -- window, verse or chapter
    window_size  INTEGER NOT NULL,        -- verses per window; 1 for verse, 0 for chapter
    size         INTEGER NOT NULL,        -- roots in the set, 2 to 5
    roots        TEXT NOT NULL,           -- the Strong's numbers in canonical order, space-separated
    words        TEXT NOT NULL,           -- their commonest King James spellings, for reading
    support      INTEGER NOT NULL,        -- units the set occurs in
    stretches    INTEGER NOT NULL,        -- those units joined where they follow one another
    expected     REAL NOT NULL,           -- the support if the roots fell independently
    lift         REAL NOT NULL,           -- support / expected
    keyness      REAL NOT NULL,           -- Dunning's G2 of support against expected
    phrase_units INTEGER NOT NULL,        -- units in which the roots stand inside one formula run
    frame_units  INTEGER NOT NULL,        -- units in which they come in one order within twelve content words
    in_order     REAL NOT NULL,           -- frame_units / support: the share of units in that order
    kind         TEXT NOT NULL,           -- constellation, frame (three roots or more) or phrase
    closed       INTEGER NOT NULL,        -- 1 when no larger kept set has the same support
    folds        INTEGER NOT NULL,        -- for a closed set: how many smaller sets fold under it
    parent       INTEGER,                 -- for a set that is not closed: the closed set it folds under
    span         INTEGER NOT NULL,        -- chapters from the first stretch to the last
    inclusio     INTEGER NOT NULL         -- 1 when every stretch lies at the two ends of the book
)
```
