# Schema of strongs.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** A kept build of the atlas under a label: the same tables as atlas.db, kept so that two builds can be compared.
- **File:** `word_atlas/builds/strongs.db` (inside the program folders)
- **Size:** 189.2 MB, last changed 2026-10-03 15:17
- **Written by:** build_atlas.py, kept from the window's Build box
- **Needed by:** Word Atlas (optional)
- **In git:** no, built

13 tables, 77 columns (0 with a note on their meaning), 9 indexes, 0 views.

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
| `settings` | 18 | 2 |  |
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

18 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE settings      (key TEXT PRIMARY KEY, value TEXT)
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
