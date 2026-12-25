# Schema of metadata.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** What is known about the books: their kind, dates, sections, named passages, sources.  Kept by hand through the program.
- **File:** `word_atlas/metadata.db` (inside the program folders)
- **Size:** 2.6 MB, last changed 2026-10-27 12:24
- **Written by:** create_metadata_db.py, atlas_metadata.py
- **Needed by:** Word Atlas
- **In git:** through its text backup, metadata_backup.sql

19 tables, 101 columns (0 with a note on their meaning), 1 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `books` | 66 | 6 |  |
| `context_names` | 30 | 6 |  |
| `corpora` | 5 | 4 |  |
| `feeling_words` | 865 | 4 |  |
| `hebrew_verse_map` | 2,032 | 6 |  |
| `lemma_corrections` | 1 | 4 |  |
| `lexicon_forms` | 14,285 | 9 |  |
| `lxx_books` | 59 | 9 |  |
| `lxx_chapter_map` | 7 | 4 |  |
| `lxx_verse_map` | 4,375 | 9 |  |
| `meta_info` | 4 | 2 |  |
| `passage_ranges` | 75 | 6 |  |
| `passages` | 13 | 4 |  |
| `root_equivalents` | 70 | 3 |  |
| `tradition_verse_map` | 8,148 | 7 |  |
| `translation_families` | 33 | 7 |  |
| `translation_spellings` | 0 | 2 |  |
| `verse_tags` | 0 | 6 |  |
| `word_lists` | 187 | 3 |  |

## Table `books`

66 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_num` | INTEGER | key |  |
| `name` | TEXT |  |  |
| `testament` | TEXT |  |  |
| `genre` | TEXT |  |  |
| `baseline_group` | TEXT |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE books (
    book_num       INTEGER PRIMARY KEY,     -- 1 = Genesis ... 66 = Revelation
    name           TEXT NOT NULL UNIQUE,
    testament      TEXT NOT NULL CHECK (testament IN ('OT', 'NT')),
    genre          TEXT NOT NULL,
    baseline_group TEXT NOT NULL,
    source_note    TEXT NOT NULL DEFAULT ''
)
```

## Table `context_names`

30 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `layer` | TEXT | key |  |
| `testament` | TEXT | key |  |
| `number` | INTEGER | key |  |
| `name` | TEXT |  |  |
| `words` | TEXT |  |  |
| `saved` | TEXT |  |  |

```sql
CREATE TABLE context_names (
    layer      TEXT NOT NULL,      -- content or orientation
    testament  TEXT NOT NULL,      -- Old or New
    number     INTEGER NOT NULL,   -- the context's number when it was named
    name       TEXT NOT NULL,      -- the reader's name for it
    words      TEXT NOT NULL,      -- its marking words then, comma separated
    saved      TEXT NOT NULL,      -- when it was stored
    PRIMARY KEY (layer, testament, number)
)
```

## Table `corpora`

5 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `corpus` | TEXT | key |  |
| `language` | TEXT |  |  |
| `description` | TEXT |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE corpora (
    corpus      TEXT PRIMARY KEY,
    language    TEXT NOT NULL CHECK (language IN ('Hebrew', 'Greek')),
    description TEXT NOT NULL DEFAULT '',
    source_note TEXT NOT NULL DEFAULT ''
)
```

## Table `feeling_words`

865 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `category` | TEXT |  |  |
| `family` | TEXT |  |  |
| `note` | TEXT |  |  |

```sql
CREATE TABLE feeling_words (
        root      TEXT PRIMARY KEY,   -- Strong's number, e.g. H2534
        category  TEXT NOT NULL,      -- anger, grief, ... (see atlas_feelings.py)
        family    TEXT NOT NULL,      -- emotion, senses, body, violence, wealth, harlotry
        note      TEXT                -- the gloss at review time, for reading the table
    )
```

## Table `hebrew_verse_map`

2,032 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT | key |  |
| `heb_chapter` | INTEGER | key |  |
| `heb_verse` | INTEGER | key |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `note` | TEXT |  |  |

```sql
CREATE TABLE hebrew_verse_map (book TEXT, heb_chapter INTEGER, heb_verse INTEGER, chapter INTEGER, verse INTEGER, note TEXT, PRIMARY KEY (book, heb_chapter, heb_verse))
```

## Table `lemma_corrections`

1 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `strongs` | TEXT | key |  |
| `lemma` | TEXT |  |  |
| `reason` | TEXT |  |  |
| `added` | TEXT |  |  |

```sql
CREATE TABLE lemma_corrections (
    strongs TEXT PRIMARY KEY,      -- the Strong's number, H1419
    lemma   TEXT NOT NULL,         -- the dictionary form it should have, pointed
    reason  TEXT NOT NULL,         -- what the tagged text has, and why it is wrong
    added   TEXT NOT NULL          -- the date the row was added
)
```

## Table `lexicon_forms`

14,285 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `strongs` | TEXT | key |  |
| `script` | TEXT |  |  |
| `translit` | TEXT |  |  |
| `translit_long` | TEXT |  |  |
| `language` | TEXT |  |  |
| `source` | TEXT |  |  |
| `translit_text` | TEXT |  |  |
| `attested_share` | REAL |  |  |
| `script_text` | TEXT |  |  |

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

## Table `lxx_books`

59 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `code` | TEXT | key |  |
| `name` | TEXT |  |  |
| `book_num` | INTEGER |  |  |
| `variant` | TEXT |  |  |
| `preferred` | INTEGER |  |  |
| `canon_order` | INTEGER |  |  |
| `chapters` | INTEGER |  |  |
| `verses` | INTEGER |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE lxx_books (
    code        TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    book_num    INTEGER REFERENCES books(book_num),
    variant     TEXT NOT NULL DEFAULT '',
    preferred   INTEGER NOT NULL DEFAULT 0 CHECK (preferred IN (0, 1)),
    canon_order INTEGER NOT NULL DEFAULT 0,
    chapters    INTEGER NOT NULL DEFAULT 0,
    verses      INTEGER NOT NULL DEFAULT 0,
    source_note TEXT NOT NULL DEFAULT ''
)
```

## Table `lxx_chapter_map`

7 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_num` | INTEGER | key |  |
| `eng_chapter` | INTEGER | key |  |
| `lxx_chapter` | INTEGER |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE lxx_chapter_map (
    book_num    INTEGER NOT NULL REFERENCES books(book_num),
    eng_chapter INTEGER NOT NULL,
    lxx_chapter INTEGER NOT NULL,
    source_note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (book_num, eng_chapter)
)
```

## Table `lxx_verse_map`

4,375 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_num` | INTEGER | key |  |
| `eng_chapter` | INTEGER | key |  |
| `eng_verse` | INTEGER | key |  |
| `lxx_code` | TEXT |  |  |
| `lxx_chapter` | INTEGER |  |  |
| `lxx_verse` | INTEGER |  |  |
| `origin` | TEXT |  |  |
| `review` | INTEGER |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE lxx_verse_map (
    book_num    INTEGER NOT NULL REFERENCES books(book_num),
    eng_chapter INTEGER NOT NULL,
    eng_verse   INTEGER NOT NULL,
    lxx_code    TEXT NOT NULL,
    lxx_chapter INTEGER,
    lxx_verse   INTEGER,
    origin      TEXT NOT NULL CHECK (origin IN ('tvtms', 'manual')),
    review      INTEGER NOT NULL DEFAULT 0 CHECK (review IN (0, 1)),
    source_note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (book_num, eng_chapter, eng_verse)
)
```

## Table `meta_info`

4 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE meta_info (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
)
```

## Table `passage_ranges`

75 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `passage_id` | INTEGER |  |  |
| `book_num` | INTEGER |  |  |
| `chapter_start` | INTEGER |  |  |
| `verse_start` | INTEGER |  |  |
| `chapter_end` | INTEGER |  |  |
| `verse_end` | INTEGER |  |  |

```sql
CREATE TABLE passage_ranges (
    passage_id    INTEGER NOT NULL REFERENCES passages(passage_id) ON DELETE CASCADE,
    book_num      INTEGER NOT NULL REFERENCES books(book_num),
    chapter_start INTEGER NOT NULL,
    verse_start   INTEGER NOT NULL,
    chapter_end   INTEGER NOT NULL,
    verse_end     INTEGER NOT NULL,
    UNIQUE (passage_id, book_num, chapter_start, verse_start)
)
```

## Table `passages`

13 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `passage_id` | INTEGER | key |  |
| `name` | TEXT |  |  |
| `description` | TEXT |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE passages (
    passage_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT '',
    source_note TEXT NOT NULL DEFAULT ''
)
```

## Table `root_equivalents`

70 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `group_root` | TEXT |  |  |
| `source_note` | TEXT |  |  |

```sql
CREATE TABLE root_equivalents (
    root        TEXT PRIMARY KEY,
    group_root  TEXT NOT NULL,
    source_note TEXT NOT NULL DEFAULT ''
)
```

## Table `tradition_verse_map`

8,148 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `tradition` | TEXT | key |  |
| `book` | TEXT | key |  |
| `chapter` | INTEGER | key |  |
| `verse` | INTEGER | key |  |
| `kjv_chapter` | INTEGER |  |  |
| `kjv_verse` | INTEGER |  |  |
| `note` | TEXT |  |  |

```sql
CREATE TABLE tradition_verse_map (tradition TEXT, book TEXT, chapter INTEGER, verse INTEGER, kjv_chapter INTEGER, kjv_verse INTEGER, note TEXT, PRIMARY KEY (tradition, book, chapter, verse))
```

## Table `translation_families`

33 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `abbreviation` | TEXT | key |  |
| `name` | TEXT |  |  |
| `year` | INTEGER |  |  |
| `family` | TEXT |  |  |
| `distance_kjv` | REAL |  |  |
| `note` | TEXT |  |  |
| `edition` | TEXT |  |  |

```sql
CREATE TABLE translation_families (abbreviation TEXT PRIMARY KEY, name TEXT, year INTEGER, family TEXT, distance_kjv REAL, note TEXT, edition TEXT)
```

## Table `translation_spellings`

0 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `word` | TEXT | key |  |
| `spelled` | TEXT |  |  |

```sql
CREATE TABLE translation_spellings (word TEXT PRIMARY KEY, spelled TEXT)
```

## Table `verse_tags`

0 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book_num` | INTEGER | key |  |
| `chapter` | INTEGER | key |  |
| `verse` | INTEGER | key |  |
| `tag_type` | TEXT | key |  |
| `tag_value` | TEXT | key |  |
| `source_note` | TEXT |  |  |

Indexes: `idx_verse_tags_type_value`.

```sql
CREATE TABLE verse_tags (
    book_num    INTEGER NOT NULL REFERENCES books(book_num),
    chapter     INTEGER NOT NULL,
    verse       INTEGER NOT NULL,
    tag_type    TEXT NOT NULL,
    tag_value   TEXT NOT NULL,
    source_note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (book_num, chapter, verse, tag_type, tag_value)
)
```

## Table `word_lists`

187 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `list` | TEXT | key |  |
| `root` | TEXT | key |  |
| `note` | TEXT |  |  |

```sql
CREATE TABLE word_lists (
        list      TEXT NOT NULL,      -- character, divine, fruit, flesh (see atlas_feelings.py)
        root      TEXT NOT NULL,      -- Strong's number, e.g. H6662
        note      TEXT,               -- the plain word, for reading the table
        PRIMARY KEY (list, root)
    )
```
