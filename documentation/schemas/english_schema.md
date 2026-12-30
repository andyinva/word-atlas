# Schema of english.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** A kept build of the atlas under a label: the same tables as atlas.db, kept so that two builds can be compared.
- **File:** `word_atlas/builds/english.db` (inside the program folders)
- **Size:** 215.3 MB, last changed 2026-09-24 15:32
- **Written by:** build_atlas.py, kept from the window's Build box
- **Needed by:** Word Atlas (optional)
- **In git:** no, built

13 tables, 68 columns (0 with a note on their meaning), 9 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `books` | 66 | 6 |  |
| `echoes` | 94,707 | 5 |  |
| `focus_windows` | 68,467 | 4 |  |
| `lexicon` | 14,197 | 5 |  |
| `ngram_book` | 312,510 | 4 |  |
| `ngrams` | 115,384 | 4 |  |
| `pairs` | 982,892 | 5 |  |
| `settings` | 12 | 2 |  |
| `tokens` | 789,814 | 7 |  |
| `verses` | 31,102 | 7 |  |
| `word_book` | 59,511 | 7 |  |
| `word_chapter` | 179,227 | 5 |  |
| `words` | 8,956 | 7 |  |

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

94,707 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `phrase` | TEXT |  |  |
| `n` | INTEGER |  |  |
| `verse_id` | INTEGER |  |  |
| `book` | TEXT |  |  |
| `reference` | TEXT |  |  |

Indexes: `idx_echoes_book`, `idx_echoes_phrase`.

```sql
CREATE TABLE echoes        (phrase TEXT, n INTEGER, verse_id INTEGER, book TEXT, reference TEXT)
```

## Table `focus_windows`

68,467 rows.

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

312,510 rows.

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

115,384 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `phrase` | TEXT | key |  |
| `n` | INTEGER |  |  |
| `verses_total` | INTEGER |  |  |
| `books_total` | INTEGER |  |  |

```sql
CREATE TABLE ngrams        (phrase TEXT PRIMARY KEY, n INTEGER, verses_total INTEGER,
                            books_total INTEGER)
```

## Table `pairs`

982,892 rows.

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

12 rows.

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

Indexes: `idx_verses_book`.

```sql
CREATE TABLE verses        (verse_id INTEGER PRIMARY KEY, book TEXT, chapter INTEGER,
                            verse INTEGER, reference TEXT, text TEXT, word_string TEXT)
```

## Table `word_book`

59,511 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `book` | TEXT | key |  |
| `weight` | INTEGER |  |  |
| `verses_reached` | INTEGER |  |  |
| `chapters_reached` | INTEGER |  |  |
| `keyness` | REAL |  |  |
| `shadow` | REAL |  |  |

Indexes: `idx_word_book_book`.

```sql
CREATE TABLE word_book     (root TEXT, book TEXT, weight INTEGER, verses_reached INTEGER,
                            chapters_reached INTEGER, keyness REAL, shadow REAL,
                            PRIMARY KEY (root, book))
```

## Table `word_chapter`

179,227 rows.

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

8,956 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT | key |  |
| `form` | TEXT |  |  |
| `weight` | INTEGER |  |  |
| `verses_reached` | INTEGER |  |  |
| `chapters_reached` | INTEGER |  |  |
| `books_reached` | INTEGER |  |  |
| `shadow` | REAL |  |  |

```sql
CREATE TABLE words         (root TEXT PRIMARY KEY, form TEXT, weight INTEGER, verses_reached INTEGER,
                            chapters_reached INTEGER, books_reached INTEGER, shadow REAL)
```
