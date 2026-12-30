# Schema of lxx.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** The original-language layer: the Septuagint, STEPBible's Greek New Testament (TAGNT) and Hebrew Old Testament (TAHOT), word by word, with the older word families.
- **File:** `word_atlas/lxx.db` (inside the program folders)
- **Size:** 184.7 MB, last changed 2026-10-19 18:40
- **Written by:** build_lxx.py, build_gnt.py, build_tahot.py
- **Needed by:** Word Atlas, the word map
- **In git:** no, built

6 tables, 52 columns (0 with a note on their meaning), 7 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `root_families` | 14,059 | 3 |  |
| `roots` | 23,926 | 5 |  |
| `settings` | 22 | 2 |  |
| `tokens` | 1,234,517 | 24 |  |
| `verse_cola` | 23,261 | 8 |  |
| `verses` | 61,810 | 10 |  |

## Table `root_families`

14,059 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `family` | TEXT |  |  |
| `steps` | INTEGER |  |  |

```sql
CREATE TABLE root_families (root TEXT PRIMARY KEY, family TEXT, steps INTEGER)
```

## Table `roots`

23,926 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `lemma` | TEXT |  |  |
| `weight` | INTEGER |  |  |
| `gnt_weight` | INTEGER |  |  |
| `tahot_weight` | INTEGER |  |  |

```sql
CREATE TABLE roots (root TEXT PRIMARY KEY, lemma TEXT, weight INTEGER, gnt_weight INTEGER DEFAULT 0, tahot_weight INTEGER DEFAULT 0)
```

## Table `settings`

22 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT)
```

## Table `tokens`

1,234,517 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER |  |  |
| `position` | INTEGER |  |  |
| `surface` | TEXT |  |  |
| `lemma` | TEXT |  |  |
| `root` | TEXT |  |  |
| `is_stop` | INTEGER |  |  |
| `strongs` | TEXT |  |  |
| `word_type` | TEXT |  |  |
| `editions` | TEXT |  |  |
| `morph` | TEXT |  |  |
| `gloss` | TEXT |  |  |
| `in_tr` | INTEGER |  |  |
| `in_na` | INTEGER |  |  |
| `element` | TEXT |  |  |
| `word_no` | INTEGER |  |  |
| `pos` | TEXT |  |  |
| `name_kind` | TEXT |  |  |
| `stem` | TEXT |  |  |
| `voice` | TEXT |  |  |
| `tense` | TEXT |  |  |
| `mood` | TEXT |  |  |
| `person` | INTEGER |  |  |
| `gender` | TEXT |  |  |
| `number` | TEXT |  |  |

Indexes: `idx_tokens_lemma`, `idx_tokens_name_kind`, `idx_tokens_root`, `idx_tokens_verse`.

```sql
CREATE TABLE tokens (
    verse_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    surface  TEXT NOT NULL,
    lemma    TEXT NOT NULL,
    root     TEXT NOT NULL,
    is_stop  INTEGER NOT NULL,
    strongs  TEXT NOT NULL
, word_type TEXT, editions TEXT, morph TEXT, gloss TEXT, in_tr INTEGER, in_na INTEGER, element TEXT, word_no INTEGER, pos TEXT, name_kind TEXT, stem TEXT, voice TEXT, tense TEXT, mood TEXT, person INTEGER, gender TEXT, number TEXT)
```

## Table `verse_cola`

23,261 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER | key |  |
| `words` | INTEGER |  |  |
| `atnach_word` | INTEGER |  |  |
| `ole_word` | INTEGER |  |  |
| `split_word` | INTEGER |  |  |
| `split_accent` | TEXT |  |  |
| `accent_system` | TEXT |  |  |
| `poetic` | INTEGER |  |  |

```sql
CREATE TABLE verse_cola (verse_id INTEGER PRIMARY KEY, words INTEGER, atnach_word INTEGER, ole_word INTEGER, split_word INTEGER, split_accent TEXT, accent_system TEXT, poetic INTEGER)
```

## Table `verses`

61,810 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `verse_id` | INTEGER | key |  |
| `code` | TEXT |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | TEXT |  |  |
| `ref` | TEXT |  |  |
| `eng_book` | INTEGER |  |  |
| `eng_chapter` | INTEGER |  |  |
| `eng_verse` | INTEGER |  |  |
| `text` | TEXT |  |  |
| `corpus` | TEXT |  |  |

Indexes: `idx_verses_code`, `idx_verses_corpus`, `idx_verses_eng`.

```sql
CREATE TABLE verses (
    verse_id    INTEGER PRIMARY KEY,
    code        TEXT NOT NULL,       -- Rahlfs book code, e.g. Jer, DanTh
    chapter     INTEGER NOT NULL,
    verse       TEXT NOT NULL,       -- text: Rahlfs has lettered verses (28:29a)
    ref         TEXT NOT NULL,       -- Rahlfs reference, e.g. Jer.28.7
    eng_book    INTEGER,             -- the English verse it corresponds to
    eng_chapter INTEGER,
    eng_verse   INTEGER,
    text        TEXT NOT NULL
, corpus TEXT DEFAULT 'LXX')
```
