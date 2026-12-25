# Schema of renderings_cache.db

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

- **What it holds:** The learned pairings of each translation's words with the King James.
- **File:** `word_atlas/renderings_cache.db` (inside the program folders)
- **Size:** 19.2 MB, last changed 2026-12-15 16:15
- **Written by:** atlas_renderings.py align
- **Needed by:** Word Atlas
- **In git:** no, built

3 tables, 10 columns (0 with a note on their meaning), 1 indexes, 0 views.

## Tables

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `pairs` | 274,081 | 4 |  |
| `traditions` | 113 | 3 |  |
| `translation_books` | 1,742 | 3 |  |

## Table `pairs`

274,081 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `translation` | TEXT |  |  |
| `kjv` | TEXT |  |  |
| `word` | TEXT |  |  |
| `score` | REAL |  |  |

Indexes: `idx_pairs`.

```sql
CREATE TABLE pairs (translation TEXT, kjv TEXT, word TEXT, score REAL)
```

## Table `traditions`

113 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `translation` | TEXT |  |  |
| `book` | TEXT |  |  |
| `tradition` | TEXT |  |  |

```sql
CREATE TABLE traditions (translation TEXT, book TEXT, tradition TEXT)
```

## Table `translation_books`

1,742 rows.

| Column | Type | Key | Meaning |
|---|---|---|---|
| `translation` | TEXT |  |  |
| `book` | TEXT |  |  |
| `verses` | INTEGER |  |  |

```sql
CREATE TABLE translation_books (translation TEXT, book TEXT, verses INTEGER)
```
