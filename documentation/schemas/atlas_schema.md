# Schema of atlas.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** The atlas itself: every count the pages are made from (words, books, chapters, neighbors, echoes, shadows, themes).
- **File:** `word_atlas/atlas.db` (inside the program folders)
- **Size:** 189.8 MB, last changed 2026-12-25 19:58
- **Written by:** build_atlas.py
- **Needed by:** Word Atlas
- **In git:** no, built

18 tables, 129 columns (0 with a note on their meaning), 10 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `books` | 66 | 6 |  |
| `echoes` | 84,560 | 6 |  |
| `focus_windows` | 73,206 | 4 |  |
| `lexicon` | 14,197 | 5 |  |
| `ngram_book` | 260,748 | 4 |  |
| `ngrams` | 106,402 | 5 |  |
| `pairs` | 704,352 | 5 |  |
| `settings` | 19 | 2 |  |
| `theme` | 2 | 16 |  |
| `theme_problem` | 0 | 3 |  |
| `theme_strip` | 2,378 | 16 |  |
| `theme_term` | 0 | 4 |  |
| `theme_verse` | 277 | 13 |  |
| `tokens` | 789,814 | 7 |  |
| `verses` | 31,102 | 9 |  |
| `word_book` | 58,464 | 9 |  |
| `word_chapter` | 155,578 | 5 |  |
| `words` | 14,742 | 10 |  |

## Table `books`

66 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT | key |  |
| `order_index` | INTEGER |  |  |
| `testament` | TEXT |  |  |
| `chapters` | INTEGER |  |  |
| `verses` | INTEGER |  |  |
| `words` | INTEGER |  |  |

```sql
CREATE TABLE books         (book TEXT PRIMARY KEY, order_index INTEGER, testament TEXT,
                            chapters INTEGER, verses INTEGER, words INTEGER)
```

## Table `echoes`

84,560 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `phrase` | TEXT |  |  |
| `n` | INTEGER |  |  |
| `verse_id` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `reference` | TEXT |  |  |
| `display` | TEXT |  |  |

Indexes: `idx_echoes_book`, `idx_echoes_phrase`.

```sql
CREATE TABLE echoes        (phrase TEXT, n INTEGER, verse_id INTEGER, book TEXT, reference TEXT,
                            display TEXT)
```

## Table `focus_windows`

73,206 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `scope` | TEXT | key |  |
| `focus` | TEXT | key |  |
| `occurrences` | INTEGER |  |  |
| `window_tokens` | INTEGER |  |  |

```sql
CREATE TABLE focus_windows (scope TEXT, focus TEXT, occurrences INTEGER, window_tokens INTEGER,
                            PRIMARY KEY (scope, focus))
```

## Table `lexicon`

14,197 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `number` | TEXT | key |  |
| `word` | TEXT |  |  |
| `kjv_def` | TEXT |  |  |
| `strongs_def` | TEXT |  |  |
| `derivation` | TEXT |  |  |

```sql
CREATE TABLE lexicon       (number TEXT PRIMARY KEY, word TEXT, kjv_def TEXT, strongs_def TEXT,
                            derivation TEXT)
```

## Table `ngram_book`

260,748 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `phrase` | TEXT | key |  |
| `book` | TEXT | key |  |
| `verses` | INTEGER |  |  |
| `times` | INTEGER |  |  |

Indexes: `idx_ngram_book_book`.

```sql
CREATE TABLE ngram_book    (phrase TEXT, book TEXT, verses INTEGER, times INTEGER,
                            PRIMARY KEY (phrase, book))
```

## Table `ngrams`

106,402 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `phrase` | TEXT | key |  |
| `n` | INTEGER |  |  |
| `verses_total` | INTEGER |  |  |
| `books_total` | INTEGER |  |  |
| `display` | TEXT |  |  |

```sql
CREATE TABLE ngrams        (phrase TEXT PRIMARY KEY, n INTEGER, verses_total INTEGER,
                            books_total INTEGER, display TEXT)
```

## Table `pairs`

704,352 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `scope` | TEXT | key |  |
| `focus` | TEXT | key |  |
| `companion` | TEXT | key |  |
| `count` | INTEGER |  |  |
| `pull` | REAL |  |  |

Indexes: `idx_pairs_focus`.

```sql
CREATE TABLE pairs         (scope TEXT, focus TEXT, companion TEXT, count INTEGER, pull REAL,
                            PRIMARY KEY (scope, focus, companion))
```

## Table `settings`

19 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE settings      (key TEXT PRIMARY KEY, value TEXT)
```

## Table `theme`

2 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT | key |  |
| `name` | TEXT |  |  |
| `created` | TEXT |  |  |
| `source_file` | TEXT |  |  |
| `require_patterns` | TEXT |  |  |
| `home` | TEXT |  |  |
| `home_label` | TEXT |  |  |
| `cushion` | REAL |  |  |
| `notes` | TEXT |  |  |
| `file` | TEXT |  |  |
| `loaded` | TEXT |  |  |
| `build` | TEXT |  |  |
| `n_core` | INTEGER |  |  |
| `n_borderline` | INTEGER |  |  |
| `n_excluded` | INTEGER |  |  |
| `n_chapters` | INTEGER |  |  |

```sql
CREATE TABLE theme (
    theme_id         TEXT PRIMARY KEY,
    name             TEXT NOT NULL,
    created          TEXT NOT NULL DEFAULT '',
    source_file      TEXT NOT NULL DEFAULT '',
    require_patterns TEXT NOT NULL DEFAULT '[]',   -- JSON list of the patterns every verse must hold
    home             TEXT NOT NULL DEFAULT '',     -- '' (the Bible), Old, New, a JSON list of books, passage:NAME
    home_label       TEXT NOT NULL DEFAULT '',     -- the home range in words
    cushion          REAL NOT NULL,
    notes            TEXT NOT NULL DEFAULT '',
    file             TEXT NOT NULL DEFAULT '',     -- the theme file it was loaded from
    loaded           TEXT NOT NULL DEFAULT '',
    build            TEXT NOT NULL DEFAULT '',     -- the build it was loaded into: label and date
    n_core           INTEGER NOT NULL DEFAULT 0,   -- verses by role, ready for a reader
    n_borderline     INTEGER NOT NULL DEFAULT 0,
    n_excluded       INTEGER NOT NULL DEFAULT 0,
    n_chapters       INTEGER NOT NULL DEFAULT 0    -- chapters holding a counted verse
)
```

## Table `theme_problem`

0 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT |  |  |
| `reference` | TEXT |  |  |
| `problem` | TEXT |  |  |

```sql
CREATE TABLE theme_problem (
    theme_id  TEXT NOT NULL,
    reference TEXT NOT NULL,
    problem   TEXT NOT NULL
)
```

## Table `theme_strip`

2,378 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT | key |  |
| `position` | INTEGER | key |  |
| `book` | TEXT |  |  |
| `chapter` | INTEGER |  |  |
| `chapter_verses` | INTEGER |  |  |
| `in_home` | INTEGER |  |  |
| `core` | INTEGER |  |  |
| `all_verses` | INTEGER |  |  |
| `expected_core` | REAL |  |  |
| `expected_all` | REAL |  |  |
| `lift_core` | REAL |  |  |
| `lift_all` | REAL |  |  |
| `section` | TEXT |  |  |
| `section_start` | INTEGER |  |  |
| `colour_core` | TEXT |  |  |
| `colour_all` | TEXT |  |  |

```sql
CREATE TABLE theme_strip (
    theme_id       TEXT NOT NULL,
    position       INTEGER NOT NULL,               -- 0 .. 1188, the chapter's place in canonical order
    book           TEXT NOT NULL,
    chapter        INTEGER NOT NULL,
    chapter_verses INTEGER NOT NULL,               -- verses of the chapter in the home range
    in_home        INTEGER NOT NULL,               -- 1 inside the home range, 0 outside
    core           INTEGER NOT NULL,               -- core verses in the chapter
    all_verses     INTEGER NOT NULL,               -- core plus borderline
    expected_core  REAL,                           -- what the chapter would hold by chance
    expected_all   REAL,
    lift_core      REAL,                           -- (core + cushion) / (expected_core + cushion)
    lift_all       REAL,
    section        TEXT NOT NULL DEFAULT '',       -- the chapter's section (atlas_sections.py), '' when none
    section_start  INTEGER NOT NULL DEFAULT 0,     -- 1 when a section of the book begins at this chapter
    colour_core    TEXT NOT NULL DEFAULT '',       -- the cell's colour for core verses, #rrggbb, ready to draw
    colour_all     TEXT NOT NULL DEFAULT '',       -- the same for core plus borderline
    PRIMARY KEY (theme_id, position)
)
```

## Table `theme_term`

0 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT | key |  |
| `strongs` | TEXT | key |  |
| `root` | TEXT | key |  |
| `note` | TEXT |  |  |

```sql
CREATE TABLE theme_term (
    theme_id TEXT NOT NULL,
    strongs  TEXT NOT NULL DEFAULT '',             -- H5159, G2817
    root     TEXT NOT NULL DEFAULT '',             -- the atlas's root where it is not a Strong's number
    note     TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (theme_id, strongs, root)
)
```

## Table `theme_verse`

277 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `theme_id` | TEXT | key |  |
| `book` | TEXT | key |  |
| `chapter` | INTEGER | key |  |
| `verse` | INTEGER | key |  |
| `reference` | TEXT |  |  |
| `verse_id` | INTEGER |  |  |
| `role` | TEXT |  |  |
| `reason` | TEXT |  |  |
| `source_refs` | TEXT |  |  |
| `texts` | TEXT |  |  |
| `position` | INTEGER |  |  |
| `text` | TEXT |  |  |
| `as_written` | TEXT |  |  |

Indexes: `idx_theme_verse_book`.

```sql
CREATE TABLE theme_verse (
    theme_id    TEXT NOT NULL,
    book        TEXT NOT NULL,                     -- the atlas's book name (Deuteronomy)
    chapter     INTEGER NOT NULL,
    verse       INTEGER NOT NULL,
    reference   TEXT NOT NULL,                     -- the theme's own reference (Deu 4:1)
    verse_id    INTEGER,                           -- the atlas verse; NULL when not found (see theme_problem)
    role        TEXT NOT NULL,                     -- core, borderline, excluded
    reason      TEXT NOT NULL DEFAULT '',
    source_refs TEXT NOT NULL DEFAULT '[]',        -- JSON: the references as written in the list
    texts       TEXT NOT NULL DEFAULT '[]',        -- JSON: the texts the list gave
    position    INTEGER NOT NULL DEFAULT 0,        -- the verse's place in canonical order within the theme
    text        TEXT NOT NULL DEFAULT '',          -- the atlas's text of the verse (the list's own when not found)
    as_written  TEXT NOT NULL DEFAULT '',          -- the references as written, when another numbering was turned
    PRIMARY KEY (theme_id, book, chapter, verse)
)
```

## Table `tokens`

789,814 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER |  |  |
| `position` | INTEGER |  |  |
| `surface` | TEXT |  |  |
| `root` | TEXT |  |  |
| `is_stop` | INTEGER |  |  |
| `strongs` | TEXT |  |  |
| `morph` | TEXT |  |  |

Indexes: `idx_tokens_root`, `idx_tokens_verse`.

```sql
CREATE TABLE tokens        (verse_id INTEGER, position INTEGER, surface TEXT, root TEXT,
                            is_stop INTEGER, strongs TEXT, morph TEXT)
```

## Table `verses`

31,102 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER | key |  |
| `book` | TEXT |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `reference` | TEXT |  |  |
| `text` | TEXT |  |  |
| `word_string` | TEXT |  |  |
| `phrase_string` | TEXT |  |  |
| `language` | TEXT |  |  |

Indexes: `idx_verses_book`.

```sql
CREATE TABLE verses        (verse_id INTEGER PRIMARY KEY, book TEXT, chapter INTEGER,
                            verse INTEGER, reference TEXT, text TEXT, word_string TEXT,
                            phrase_string TEXT, language TEXT)
```

## Table `word_book`

58,464 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `book` | TEXT | key |  |
| `weight` | INTEGER |  |  |
| `verses_reached` | INTEGER |  |  |
| `chapters_reached` | INTEGER |  |  |
| `keyness` | REAL |  |  |
| `shadow` | REAL |  |  |
| `depth` | REAL |  |  |
| `depth_chapter` | INTEGER |  |  |

Indexes: `idx_word_book_book`.

```sql
CREATE TABLE word_book     (root TEXT, book TEXT, weight INTEGER, verses_reached INTEGER,
                            chapters_reached INTEGER, keyness REAL, shadow REAL,
                            depth REAL, depth_chapter INTEGER,
                            PRIMARY KEY (root, book))
```

## Table `word_chapter`

155,578 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `book` | TEXT | key |  |
| `chapter` | INTEGER | key |  |
| `weight` | INTEGER |  |  |
| `keyness` | REAL |  |  |

Indexes: `idx_word_chapter_bc`.

```sql
CREATE TABLE word_chapter  (root TEXT, book TEXT, chapter INTEGER, weight INTEGER, keyness REAL,
                            PRIMARY KEY (root, book, chapter))
```

## Table `words`

14,742 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `form` | TEXT |  |  |
| `weight` | INTEGER |  |  |
| `verses_reached` | INTEGER |  |  |
| `chapters_reached` | INTEGER |  |  |
| `books_reached` | INTEGER |  |  |
| `shadow` | REAL |  |  |
| `depth` | REAL |  |  |
| `depth_book` | TEXT |  |  |
| `depth_chapter` | INTEGER |  |  |

```sql
CREATE TABLE words         (root TEXT PRIMARY KEY, form TEXT, weight INTEGER, verses_reached INTEGER,
                            chapters_reached INTEGER, books_reached INTEGER, shadow REAL,
                            depth REAL, depth_book TEXT, depth_chapter INTEGER)
```
