# Schema of results.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** The Reader's dataset opened out of its pack: the results as the Reader reads them.
- **File:** `word_atlas_reader/datasets/results.db` (inside the program folders)
- **Size:** 823.2 MB, last changed 2026-10-24 15:21
- **Written by:** the Reader, from a .wadb pack
- **Needed by:** the Reader
- **In git:** no

16 tables, 128 columns (128 with a note on their meaning), 7 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `cells` | 6,448,287 | 6 | Every cell of every table, one row per cell. |
| `footers` | 46,333 | 3 | The lines printed under a table. |
| `heat_spots` | 37,644 | 17 | The hot and cool spots of each strip: runs of windows past a line, joined when they share half a window, as the heat report lists them. |
| `heat_strips` | 98 | 6 | One row per heat strip and testament: what the strip measures, written by atlas_heat.py. |
| `heat_windows` | 2,980,678 | 11 | Every window's score on every strip a heat run drew: the numbers behind the strip charts. |
| `pages` | 4,536 | 6 | One row per page a run wrote: a book page, a chapter page, a word page and so on. |
| `refs` | 1,784,654 | 3 | The verses behind a table row, as a click in the window opens them. |
| `runs` | 3 | 5 | One row per run of the program that wrote pages into this file. |
| `schema_notes` | 173 | 4 | This table: what every table and column of the file holds, in plain words. |
| `sections` | 51,441 | 9 | One row per table on a page. |
| `sources` | 9 | 6 | The outside datasets the figures rest on, with the license and the credit each asks for, copied from the table at the end of ATTRIBUTION.md in the Word Atlas folder. |
| `theme` | 1 | 16 | One row per theme: a hand-made set of verses that belong together (themes/*.json), copied from atlas.db, where atlas_themes.py loaded it. |
| `theme_problem` | 0 | 3 | References of a theme file the atlas could not place: reported, not counted. |
| `theme_strip` | 1,189 | 16 | Every theme's strip: one row per chapter of the canon in order, with the counts, the lift per chapter and the colour to draw, all worked out by the main program. |
| `theme_term` | 0 | 4 | A theme's companion terms, by Strong's number and root; not searched yet. |
| `theme_verse` | 225 | 13 | Every verse of every theme with its role, in canonical order. |

## Table `cells`

Every cell of every table, one row per cell.

6,448,287 rows.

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

## Table `footers`

The lines printed under a table.

46,333 rows.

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

37,644 rows.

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

98 rows.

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

2,980,678 rows.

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

## Table `pages`

One row per page a run wrote: a book page, a chapter page, a word page and so on.

4,536 rows.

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

## Table `refs`

The verses behind a table row, as a click in the window opens them.

1,784,654 rows.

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

## Table `runs`

One row per run of the program that wrote pages into this file.

3 rows.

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

173 rows.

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

51,441 rows.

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
