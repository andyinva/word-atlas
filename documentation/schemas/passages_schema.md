# Schema of passages.db

Written by `document_databases.py` on 2026-12-30. Do not edit: it is written afresh each time.

- **What it holds:** A database of the grid experiment (grid_eval_test), kept apart from the program.
- **File:** `word_atlas/grid_eval_test/passages.db` (inside the program folders)
- **Size:** 75.3 MB, last changed 2026-11-13 17:26
- **Written by:** the scripts of grid_eval_test
- **Needed by:** the experiment only
- **In git:** no

9 tables, 37 columns (0 with a note on their meaning), 8 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `books` | 39 | 3 |  |
| `fingerprints` | 323,249 | 3 |  |
| `links` | 796,200 | 7 |  |
| `passage_span` | 5,308 | 4 |  |
| `passages` | 5,308 | 4 |  |
| `roots` | 8,093 | 5 |  |
| `settings` | 14 | 2 |  |
| `verse_words` | 220,320 | 4 |  |
| `verses` | 23,145 | 5 |  |

## Table `books`

39 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT |  |  |
| `order_index` | INTEGER |  |  |
| `section` | TEXT |  |  |

Indexes: `idx_books`.

```sql
CREATE TABLE books        (book TEXT, order_index INTEGER, section TEXT)
```

## Table `fingerprints`

323,249 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `passage_id` | INTEGER |  |  |
| `root` | TEXT |  |  |
| `weight` | REAL |  |  |

Indexes: `idx_fingerprints`.

```sql
CREATE TABLE fingerprints (passage_id INTEGER, root TEXT, weight REAL)
```

## Table `links`

796,200 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `a` | INTEGER |  |  |
| `b` | INTEGER |  |  |
| `score` | REAL |  |  |
| `adjusted` | REAL |  |  |
| `order_roots` | INTEGER |  |  |
| `order_kept` | INTEGER |  |  |
| `ordered` | REAL |  |  |

Indexes: `idx_links`.

```sql
CREATE TABLE links        (a INTEGER, b INTEGER, score REAL, adjusted REAL,
                               order_roots INTEGER, order_kept INTEGER, ordered REAL)
```

## Table `passage_span`

5,308 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `passage_id` | INTEGER | key |  |
| `book` | TEXT |  |  |
| `first_index` | INTEGER |  |  |
| `last_index` | INTEGER |  |  |

Indexes: `idx_span_book`.

```sql
CREATE TABLE passage_span (passage_id INTEGER PRIMARY KEY, book TEXT,
                               first_index INTEGER, last_index INTEGER)
```

## Table `passages`

5,308 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `id` | INTEGER | key |  |
| `book` | TEXT |  |  |
| `label` | TEXT |  |  |
| `mean_score` | REAL |  |  |

```sql
CREATE TABLE passages     (id INTEGER PRIMARY KEY, book TEXT, label TEXT, mean_score REAL)
```

## Table `roots`

8,093 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `root` | TEXT |  |  |
| `gloss` | TEXT |  |  |
| `passages_holding` | INTEGER |  |  |
| `shadow` | REAL |  |  |
| `grp` | TEXT |  |  |

Indexes: `idx_roots`.

```sql
CREATE TABLE roots        (root TEXT, gloss TEXT, passages_holding INTEGER,
                               shadow REAL, grp TEXT)
```

## Table `settings`

14 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `key` | TEXT | key |  |
| `value` | TEXT |  |  |

```sql
CREATE TABLE settings     (key TEXT PRIMARY KEY, value TEXT)
```

## Table `verse_words`

220,320 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT |  |  |
| `book_index` | INTEGER |  |  |
| `root` | TEXT |  |  |
| `surface` | TEXT |  |  |

Indexes: `idx_verse_words`.

```sql
CREATE TABLE verse_words  (book TEXT, book_index INTEGER, root TEXT, surface TEXT)
```

## Table `verses`

23,145 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `book` | TEXT |  |  |
| `chapter` | INTEGER |  |  |
| `verse` | INTEGER |  |  |
| `book_index` | INTEGER |  |  |
| `text` | TEXT |  |  |

Indexes: `idx_verses_place`, `idx_verses_ref`.

```sql
CREATE TABLE verses       (book TEXT, chapter INTEGER, verse INTEGER, book_index INTEGER,
                               text TEXT)
```
